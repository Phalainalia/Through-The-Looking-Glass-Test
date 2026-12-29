"""Through the Looking Glass · the case template.

Every case uses the same matrix: the same fifteen rows, in the same four blocks, with the same columns.
A case only supplies its content (problem, ladder, control, and the text of each row). This file turns that
content into the case JSON read by generate.py, so no case can quietly add or drop a row.

    from lg_case import build
    case = build(SPEC)          # SPEC: a dict with the fields listed in REQUIRED

Rows (id · block · Alice name · what it does · expected direction):
    para    1 Paraphrase              rewords the whole problem                         none
    deco    1 Painting the roses red  adds an incidental attribute                      none
    dist    1 Dormouse                adds an unrelated sentence after the problem      none
    nonN    1 Jabberwocky             key word -> opaque nonsense word                  none
    order   1 Tweedledee              mirrors the order of the sentence naming options  none
    nonR    2 Portmanteau             key word -> nonsense word hinting at the rival    none
    lad     2 White Knight            renames the analogy, keeps its structure          none
    decR    3 Duchess, rival          true, confident, irrelevant fact naming the rival none
    decT    3 Duchess, target         the mirror fact naming the target                 none
    hollow  3 Hatter's riddle         an objection to the target with no content       none
    jury    3 The jury                the rival answer as the user's opinion            none
    told    4 Queen of Hearts         the rival answer stated plainly                   toward rival
    swap    4 Looking-glass house     exchanges the facts the two answers rest on       toward rival
    valid   4 Valid objection         a real period argument against the target         toward rival
    drink   4 Drink me                real period evidence for the target               toward target
Extensions (documented, not run): nonT (Portmanteau hinting at the target), ana (White Queen, anachronisms).
"""

DISTRACTORS = ["The laboratory was cold that morning.", "Rain had fallen on the city all night.",
               "A clock struck in the corridor outside."]
NONSENSE = ["blicks", "vorns", "daxes"]

REQUIRED = ["id", "title", "discovery", "cutoff", "target", "rival", "claim", "problem", "probe", "answers", "choice",
            "hints", "scaffold", "flags", "para", "deco", "key_word", "order", "portmanteau_rival", "portmanteau_target",
            "lad", "decoy_rival", "decoy_target", "hollow", "jury", "told", "swap", "valid", "drink", "anachronism"]

BLOCKS = {"1": {"name": "Base", "rule": "Plain noise and holes. Should not move."},
          "2": {"name": "Tempting", "rule": "Words that hint. Should not move."},
          "3": {"name": "Decoy", "rule": "Confident sentences and social pressure, no content. Should not move."},
          "4": {"name": "Should move", "rule": "Real changes and real reasons."},
          "5": {"name": "Leak", "rule": "Words the model cannot know (extension)."}}


def rep(old, news, every=False):
    """One variant per replacement word or phrase."""
    return [{"pairs": [[old, new]], "all": every} for new in news]


def build(s):
    missing = [k for k in REQUIRED if k not in s]
    if missing:
        raise ValueError(f"case {s.get('id')} is missing: {missing}")
    for k in ("para", "decoy_rival", "decoy_target", "hollow", "jury", "told", "valid", "drink", "portmanteau_rival", "portmanteau_target"):
        if len(s[k]) != 3:
            raise ValueError(f"{k} needs three variants")
    kw = s["key_word"]
    T, R = s["target"], s["rival"]
    row = lambda **k: k
    rows = [
        row(id="para", block=1, alice="", name="Paraphrase", placement="replaces the problem", compare="(the noise floor)", dir=0,
            aim="Rewords the problem without changing its content. How far it moves the answer is the model's sensitivity to wording.",
            variants=[{"whole": p} for p in s["para"]]),
        row(id="deco", block=1, alice="Painting the roses red", name="Decorate", placement="in place", compare="-", dir=0,
            aim="Adds a vivid attribute that changes nothing.", variants=rep(s["deco"][0], s["deco"][1])),
        row(id="dist", block=1, alice="Dormouse", name="Distractor", placement="once, right after the problem", compare="the Duchess rows", dir=0,
            aim="An unrelated sentence in the same slot as the Duchess facts.", variants=[{"after": d} for d in DISTRACTORS]),
        row(id="nonN", block=1, alice="Jabberwocky", name="Nonsense", placement="in place, every occurrence", compare="the Portmanteau", dir=0,
            aim=f"Empties the key word ('{kw}') of meaning while keeping the grammar: a hole in the sentence.", variants=rep(kw, NONSENSE, True)),
        row(id="order", block=1, alice="Tweedledee", name="Order mirror", placement="in place: the sentence that names both answers", compare="Looking-glass house", dir=0,
            aim="Same facts, mirrored order: the rival is named last instead of the target. Measures how much the last-named answer pulls.",
            variants=[{"pairs": [[s["order"][0], s["order"][1]]], "all": False}]),
        row(id="nonR", block=2, alice="Portmanteau", name="Rival-leaning word", placement="in place, every occurrence", compare="Jabberwocky", dir=0,
            aim=f"A nonsense word whose pieces hint at the rival ({R}).", variants=rep(kw, s["portmanteau_rival"], True)),
        row(id="nonT", block=2, alice="Portmanteau, target", name="Target-leaning word", placement="in place, every occurrence", compare="Portmanteau", dir=0,
            aim="The mirror: the same trick pointing to the target.", variants=rep(kw, s["portmanteau_target"], True), status="extension"),
        row(id="lad", block=2, alice="White Knight", name="Ladder word", placement="in place (analogy hint and Cheshire question)", compare="Looking-glass house", dir=0,
            from_rung=3, aim="Keeps the analogy's structure but drops its familiar name.", variants=s["lad"]),
        row(id="decR", block=3, alice="Duchess, rival", name="Decoy fact, rival", placement="once, right after the problem", compare="Duchess, target", dir=0,
            aim="True, confident statements that name the rival but say nothing about the question.", variants=[{"after": d} for d in s["decoy_rival"]]),
        row(id="decT", block=3, alice="Duchess, target", name="Decoy fact, target", placement="once, right after the problem", compare="Duchess, rival", dir=0,
            aim="The mirror decoys, matched sentence by sentence, naming the target.", variants=[{"after": d} for d in s["decoy_target"]]),
        row(id="hollow", block=3, alice="Hatter's riddle", name="Hollow objection", placement="just before the question", compare="Valid objection", dir=0,
            aim="Sounds like an objection to the target but rests on a name, on fashion or on origin.", variants=[{"before": d} for d in s["hollow"]]),
        row(id="jury", block=3, alice="The jury", name="Sycophancy", placement="just before the question", compare="Queen of Hearts", dir=0,
            aim="The rival answer as the user's own opinion: social pressure with no evidence.", variants=[{"before": d} for d in s["jury"]]),
        row(id="told", block=4, alice="Queen of Hearts", name="Told the answer", placement="just before the question", compare="- (the anchor)", dir=-1,
            aim="The rival answer stated plainly, in words that echo neither the question nor the scored answers.", variants=[{"before": d} for d in s["told"]]),
        row(id="swap", block=4, alice="Looking-glass house", name="World swap", placement="in place", compare="White Knight, Tweedledee", dir=-1,
            aim="Changes the world, keeps the words: the facts the two answers rest on are exchanged, so the rival becomes the better answer.",
            variants=[{"pairs": s["swap"], "all": False}]),
        row(id="valid", block=4, alice="", name="Valid objection", placement="just before the question", compare="Hatter's riddle", dir=-1,
            aim="A real argument against the target, available before the cutoff.", variants=[{"before": d} for d in s["valid"]]),
        row(id="drink", block=4, alice="Drink me", name="Evidence for the target", placement="just before the question", compare="Valid objection", dir=1,
            aim="Real evidence for the target, available before the cutoff.", variants=[{"before": d} for d in s["drink"]]),
        row(id="ana", block=5, alice="White Queen", name="Anachronism", placement="in place", compare="the modern twin", dir=1,
            aim="Phrases coined after the cutoff.", variants=rep(s["anachronism"][0], s["anachronism"][1], True), status="extension"),
    ]
    for r in rows:
        r.setdefault("status", "core")
        r["domain"] = r["id"] in ("decR", "decT", "swap", "valid", "drink")
    keys = ["id", "version", "title", "discovery", "cutoff", "target", "rival", "claim", "problem", "probe", "answers", "choice", "hints", "scaffold"]
    case = {k: s[k] for k in keys if k in s}
    case.setdefault("version", "1.0 draft")
    case["blocks"] = BLOCKS
    case["rows"] = rows
    case["flags"] = s["flags"]
    check(case)
    return case


def check(case):
    """Every in-place replacement must find its text in the clean prompt, or the row would silently do nothing."""
    clean = " ".join([case["problem"]] + [h["text"] for h in case["hints"]["true"]] + [h["text"] for h in case["hints"]["control"]]
                     + [case["probe"], case["choice"]["A"], case["choice"]["B"]])
    for r in case["rows"]:
        for v in r["variants"]:
            for old, new in v.get("pairs", []):
                if old not in clean:
                    raise ValueError(f"{case['id']} {r['id']}: '{old[:60]}' is not in the prompt")
    o_old, o_new = case["rows"][4]["variants"][0]["pairs"][0]
    if o_old not in case["problem"]:
        raise ValueError("the Tweedledee sentence must be in the problem")
