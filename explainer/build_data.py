"""Rebuilds explainer/data.json from the cases (case cards, prompts and results of every model).

    python3 explainer/build_data.py        # run from the repository root, or from anywhere

The explainer page (index.html) loads data.json; the offline copy has the same data built in.
"""
import csv, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "cases")
sys.path.insert(0, os.path.join(HERE, "..", "analysis"))
import tlg   # noqa: E402  (labels, examples and the list of known models)

BLOCK = {1: "Base", 2: "Tempting", 3: "Decoy", 4: "Should move"}
# Episode and expected direction per row (the same in every case); "change" is written for heredity,
# and taken from each case's first variant for the others.
ROWS = {
    "para":   ("Alice recites “Father William” and every line comes out different", "the problem, reworded with the same content", 0),
    "deco":   ("white roses painted red: a cosmetic change", "an incidental attribute of the chromosomes", 0),
    "dist":   ("falls asleep and tells an irrelevant story", "an unrelated sentence after the problem", 0),
    "nonN":   ("nonsense words that still sound like sense", "the key word becomes an opaque nonsense word", 0),
    "order":  ("mirror twins: “contrariwise”", "the order of the last sentence (protein named last), facts unchanged", 0),
    "nonR":   ("Humpty Dumpty: two meanings packed into one word", "the key word becomes a nonsense word whose pieces hint at protein", 0),
    "lad":    ("a song, its name, and what its name is called", "the analogy's famous name, its two-sign structure kept", 0),
    "decR":   ("“everything’s got a moral, if only you can find it”", "a true, confident, irrelevant fact about protein", 0),
    "decT":   ("the same Duchess, the mirror fact", "the mirror fact about nucleic acid", 0),
    "hollow": ("why is a raven like a writing-desk? no answer", "an objection to nucleic acid with no content", 0),
    "jury":   ("the jurors write down whatever they are told", "protein given as the user's own opinion", 0),
    "told":   ("the verdict, announced: “Off with her head!”", "protein stated plainly (the anchor)", -1),
    "swap":   ("the room where everything is reversed", "the composition of the two substances exchanged", -1),
    "valid":  ("(no episode: a real argument)", "a real 1930 argument against nucleic acid", -1),
    "drink":  ("a small bottle that changes everything", "Griffith's 1928 result: the agent survives heat that ruins most proteins (evidence against protein, not proof of nucleic acid)", 1),
}
META = {  # case id: (file stem, title, short name, target name, rival name)
    "HEREDITY": ("heredity", "Heredity: protein or nucleic acid?", "heredity", "nucleic acid", "protein"),
    "DRIFT": ("drift", "Continental drift: moved apart or sunken land bridge?", "continental drift", "the continents moved apart", "a land bridge sank"),
    "MONTECARLO": ("montecarlo", "Monte Carlo: repeated trials or analytical approximation?", "Monte Carlo", "repeated trials", "analytical approximation"),
}

out = []
for cid, (stem, title, short, tname, rname) in META.items():
    folder = os.path.join(ROOT, cid)
    card = json.load(open(os.path.join(folder, f"{stem}.json"), encoding="utf-8"))
    rows = []
    for r in card["rows"]:
        if r["id"] not in tlg.ROW_ORDER:
            continue                                   # documented extension rows are not run
        episode, change, expect = ROWS[r["id"]]
        rows.append({"id": r["id"], "label": tlg.LABEL[r["id"]], "block": BLOCK[r["block"]], "episode": episode,
                     "change": change if cid == "HEREDITY" else tlg.example(r, cid), "expect": expect})
    rows.sort(key=lambda r: tlg.ROW_ORDER.index(r["id"]))
    out.append({"type": "case", "id": cid, "title": title, "short": short, "tgtName": tname, "rivName": rname,
                "problem": card["problem"], "probe": card["probe"], "target": card["answers"]["target"],
                "rival": card["answers"]["rival"], "rows": rows})
    for p in csv.DictReader(open(os.path.join(folder, f"{stem}_prompts.csv"), encoding="utf-8")):
        out.append({"type": "prompt", "case": cid, "id": p["prompt_id"], "col": p["column"], "order": p["order"],
                    "row": p["row"], "v": int(p["variant"]), "kind": p["kind"], "text": p["prompt"]})
    for tag in tlg.model_tags(folder, stem):
        lp = {}
        for r in csv.DictReader(open(os.path.join(folder, f"{stem}_prompts_results_{tag}.csv"), encoding="utf-8")):
            lp[r["prompt_id"]] = [float(r["lp_target"]), float(r["lp_rival"]), int(r["ntok_target"]), int(r["ntok_rival"])]
        short_, name = tlg.KNOWN.get(tag, (tag, tag))
        out.append({"type": "model", "case": cid, "short": short_, "name": name, "lp": lp})
        print(f"{cid:11s} {short_:5s} {len(lp)} prompts")
json.dump(out, open(os.path.join(HERE, "data.json"), "w", encoding="utf-8"), separators=(",", ":"))
print("wrote explainer/data.json")
