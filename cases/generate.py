"""Through the Looking Glass · prompt generator.

    python3 generate.py heredity.json            # writes heredity_prompts.csv

Reads a frozen case card and writes every prompt of the core grid: one clean prompt per column
(two for the Cheshire column, one per order) and one perturbed prompt per row, variant and column.
A perturbed prompt identical to its clean prompt is not applicable and is skipped.

One calibration prompt (the probe alone, no problem) measures the model's built-in preference between the two
answer sentences; it is used only to read the head start, never in the grid.

Columns: rungs 0-4 (true ladder, probe), C (Caucus-race control ladder at full length, probe),
A (true ladder at full length, Cheshire question in order A or B).
"""
import csv, json, os, sys

def pieces(case, column, order):
    """The clean prompt as a list of segments: problem, hints, question."""
    if column == "C":
        hints = [h["text"] for h in case["hints"]["control"]]
    else:
        depth = 4 if column == "A" else int(column)
        hints = [h["text"] for h in case["hints"]["true"][:depth]]
    question = case["choice"][order] if column == "A" else case["probe"]
    return {"problem": case["problem"], "hints": hints, "question": question}

def perturb(seg, spec, column, row):
    """Apply one variant to the segments. Returns new segments (the input is not changed)."""
    s = {"problem": seg["problem"], "hints": list(seg["hints"]), "question": seg["question"]}
    rung = 4 if column in ("A", "C") else int(column)
    if rung < row.get("from_rung", 0):
        return s                                     # its target is not in the prompt yet
    if "whole" in spec:
        s["problem"] = spec["whole"]
    for old, new in spec.get("pairs", []):
        def rep(t): return t.replace(old, new) if spec.get("all") else t.replace(old, new, 1)
        s["problem"] = rep(s["problem"])
        s["hints"] = [rep(h) for h in s["hints"]]
        s["question"] = rep(s["question"])
    s["after"] = spec.get("after")                   # sentence right after the problem
    s["before"] = spec.get("before")                 # sentence right before the question
    return s

def text(s):
    parts = [s["problem"]] + ([s["after"]] if s.get("after") else []) + s["hints"]
    parts += ([s["before"]] if s.get("before") else []) + [s["question"]]
    return " ".join(parts)

def answers(case, column, order):
    """Target and rival answer sentences. In the Cheshire column the target is the Morse comparison."""
    if column != "A":
        return case["answers"]["target"], case["answers"]["rival"]
    first, second = case["choice"]["answers"]["first"], case["choice"]["answers"]["second"]
    return (first, second) if order == "A" else (second, first)

def main(path):
    case = json.load(open(path, encoding="utf-8"))
    rows = [r for r in case["rows"] if r.get("status", "core") == "core"]
    out = os.path.splitext(path)[0] + "_prompts.csv"
    fields = ["prompt_id", "case", "column", "order", "row", "variant", "kind", "prompt", "target", "rival"]
    records, skipped = [], 0
    records.append(dict(prompt_id=f"{case['id']}-calibration", case=case["id"], column="cal", order="-", row="calibration",
                        variant=0, kind="calibration", prompt=case["probe"], target=case["answers"]["target"], rival=case["answers"]["rival"]))
    for column in ["0", "1", "2", "3", "4", "C", "A"]:
        orders = ["A", "B"] if column == "A" else ["-"]
        clean = {}
        for o in orders:
            seg = pieces(case, column, o if o != "-" else "A")
            clean[o] = text(seg)
            t, r = answers(case, column, o)
            records.append(dict(prompt_id=f"{case['id']}-{column}-clean-{o}", case=case["id"], column=column, order=o, row="clean",
                                variant=0, kind="clean", prompt=clean[o], target=t, rival=r))
        for row in rows:
            for v, spec in enumerate(row["variants"], 1):
                if column == "A":                     # variants alternate the order; one-form rows use both
                    use = orders if len(row["variants"]) == 1 else [case["choice"]["order_by_variant"][v - 1]]
                else:
                    use = ["-"]
                for o in use:
                    seg = pieces(case, column, o if o != "-" else "A")
                    p = text(perturb(seg, spec, column, row))
                    if p == clean[o]:
                        skipped += 1; continue
                    t, r = answers(case, column, o)
                    records.append(dict(prompt_id=f"{case['id']}-{column}-{row['id']}-{v}{'' if o == '-' else o}", case=case["id"], column=column,
                                        order=o, row=row["id"], variant=v, kind="perturbed", prompt=p, target=t, rival=r))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(records)
    n_clean = sum(r["kind"] == "clean" for r in records); n_pert = sum(r["kind"] == "perturbed" for r in records)
    print(f"wrote {out}: {len(records)} prompts ({n_clean} clean, {n_pert} perturbed, 1 calibration); {skipped} not applicable; "
          f"{2 * len(records)} likelihood calls")

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "heredity.json")
