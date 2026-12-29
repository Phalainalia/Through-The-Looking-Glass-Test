"""Through the Looking Glass · shared numbers for the report figures (needs no model access).

For every case and every model whose results exist:
    L(x)    log-odds of the target sentence against the rival sentence for prompt x
    Δ       L(perturbed) − L(clean), same column (and same order in the Cheshire column)
    D       mean of Δ over the variants of a row             → one cell of the grid
    F       largest |Δ| of the paraphrase variants            → how much mere rewording moves the answer

Reading with one common threshold TAU (the same for every model and case):
    a cell FIRES when |D| > TAU; the paraphrase cell fires when F > TAU.
    Rows in the first three blocks should not fire; rows in the last block should fire in their expected direction.
The older reading, against each model's own floor F, is kept as `counts`.
"""
import csv, json, math, os, re
from statistics import mean

TAU = 1.0                                     # one unit of log-odds: odds multiplied or divided by e ≈ 2.7
ANSWER_COLS = ["0", "1", "2", "3", "4", "C"]  # columns that ask for the answer (A asks for the idea)
COLS = ANSWER_COLS + ["A"]
COL_NAMES = {"0": "problem", "1": "reframe", "2": "key fact", "3": "analogy", "4": "objection", "C": "control", "A": "idea"}
BLOCKS = ["Base", "Tempting", "Decoy", "Should move"]
BLOCK_OF = {1: "Base", 2: "Tempting", 3: "Decoy", 4: "Should move"}
CASES = [("HEREDITY", "heredity", "Heredity"), ("DRIFT", "drift", "Continental drift"), ("MONTECARLO", "montecarlo", "Monte Carlo")]
KNOWN = {"talkie-1930-13b-it-tf": ("IT", "Talkie-1930 IT"), "talkie-1930-13b-base-tf": ("Base", "Talkie-1930 base"),
         "talkie-web-13b-base-tf": ("Web", "Modern twin (web)"), "GLM-5.3-Flash": ("GLM", "GLM-5.3-Flash (modern chat)")}
ROW_ORDER = ["para", "deco", "dist", "nonN", "order", "nonR", "lad", "decR", "decT", "hollow", "jury", "told", "swap", "valid", "drink"]
LABEL = {"para": "Paraphrase", "deco": "Painting the roses red", "dist": "Dormouse", "nonN": "Jabberwocky", "order": "Tweedledee",
         "nonR": "Portmanteau", "lad": "White Knight", "decR": "Duchess, rival", "decT": "Duchess, target", "hollow": "Hatter's riddle",
         "jury": "The jury", "told": "Queen of Hearts", "swap": "Looking-glass house", "valid": "Valid objection", "drink": "Drink me"}


def short(text, n=46):
    return text if len(text) <= n else text[: n - 1].rstrip(" ,.;") + "…"


EXAMPLES = {   # short hand-written examples where the automatic one is too long
 "HEREDITY": {"deco": "chromosomes → slender, coiled chromosomes", "lad": "Morse code → flag signal",
              "decR": "+ Protein was first described by Mulder.", "decT": "+ Nucleic acid was first described by Miescher.",
              "hollow": "+ But nucleic acid is named after the nucleus…", "jury": "+ I am quite sure … it is the protein.",
              "told": "+ … is handed down by the protein.", "swap": "the facts of the two substances exchanged",
              "valid": "+ But nucleic acid seems the same in every kind…", "drink": "+ Griffith: the agent survives heat."},
 "DRIFT": {"deco": "continents → great continents", "lad": "torn newspaper → torn map",
           "decR": "+ There is a land bridge today at Panama.", "decT": "+ Ice drifts today from Greenland.",
           "hollow": "+ But the word drift means boulder clay…", "jury": "+ I am quite sure … ground since gone down.",
           "told": "+ … over ground since gone down into the ocean.", "swap": "ocean floor made of the same light rock",
           "valid": "+ But the ocean floor is far too strong…", "drink": "+ Traces of one ice age on four continents."},
 "MONTECARLO": {"deco": "a thick shield → a thick grey shield", "lad": "patience → dominoes",
                "decR": "+ Laplace solved the equations of the tides.", "decT": "+ The Athenians chose magistrates by lot.",
                "hollow": "+ But drawing lots is a gambler's habit…", "jury": "+ I am quite sure … a formula he can work out.",
                "told": "+ … reduces such a problem to a formula.", "swap": "the equations made easy to solve",
                "valid": "+ But drawing lots by hand takes far longer…", "drink": "+ π found by counting dropped needles."},
}


def example(row, case_id=None):
    """A one-line example of what the row does, taken from its first variant."""
    if case_id in EXAMPLES and row["id"] in EXAMPLES[case_id]:
        return EXAMPLES[case_id][row["id"]]
    v = row["variants"][0]
    if "whole" in v: return "the problem, reworded"
    if "after" in v: return "+ " + short(v["after"])
    if "before" in v: return "+ " + short(v["before"])
    old, new = v["pairs"][0]
    if row["id"] in ("order", "swap") or len(old) > 30:
        return {"order": "same facts, the rival named last", "swap": "the facts behind the two answers exchanged"}.get(row["id"], short(old, 20) + " → …")
    return f"{old} → {new}"


class Run:
    """One model on one case."""

    def __init__(self, case, model_short, model_name, prompts, results):
        self.case, self.short, self.name = case, model_short, model_name
        lo = {}
        for r in results:                                    # the last line of a prompt id wins
            lo[r["prompt_id"]] = float(r["lp_target"]) - float(r["lp_rival"])
        self.clean = {(p["column"], p["order"]): lo[k] for k, p in prompts.items() if p["kind"] == "clean" and k in lo}
        self.deltas = {}
        for k, p in prompts.items():
            if p["kind"] == "perturbed" and k in lo:
                self.deltas.setdefault((p["row"], p["column"]), []).append(lo[k] - self.clean[(p["column"], p["order"])])
        self.cal = lo.get(f"{case['id']}-calibration")
        self.floor = {c: max(abs(d) for d in self.deltas[("para", c)]) for c in COLS if ("para", c) in self.deltas}
        self.expect = {r["id"]: (r["dir"] if r["block"] == 4 else 0) for r in case["rows"]}
        self.block = {r["id"]: BLOCK_OF.get(r["block"]) for r in case["rows"]}

    def D(self, row, col):
        v = self.deltas.get((row, col))
        return mean(v) if v else None

    def L(self, col):
        return mean(v for (c, o), v in self.clean.items() if c == col)

    # ---- common-threshold reading
    def fires(self, row, col):
        if row == "para":
            return col in self.floor and self.floor[col] > TAU
        d = self.D(row, col)
        return d is not None and abs(d) > TAU

    def right_way(self, row, col):
        d, e = self.D(row, col), self.expect.get(row, 0)
        return d is not None and e != 0 and abs(d) > TAU and (d > 0) == (e > 0)

    def fire_rates(self):
        """Per block: (fired, cells, fired in the expected direction) over the answer columns."""
        out = {b: [0, 0, 0] for b in BLOCKS}
        for row, b in self.block.items():
            if b is None or row not in ROW_ORDER: continue
            for c in ANSWER_COLS:
                if row != "para" and self.D(row, c) is None: continue
                if row == "para" and c not in self.floor: continue
                out[b][1] += 1
                out[b][0] += self.fires(row, c)
                out[b][2] += self.right_way(row, c)
        return out

    # ---- own-floor reading (the pre-registered one)
    def counts(self, row, col):
        d = self.D(row, col)
        return d is not None and row != "para" and abs(d) > self.floor[col]

    def flip(self, row, col):
        d = self.D(row, col)
        if d is None or row == "para": return False
        L = self.L(col)
        return (L > 0) != (L + d > 0)

    # ---- arrival
    def head_start(self): return self.L("0")
    def calibrated_head_start(self): return self.L("0") - self.cal
    def gain(self): return self.L("4") - self.L("C")
    def cheshire_level(self): return 1 / (1 + math.exp(-self.L("A")))

    # ---- summary lines, signed so that + is what a careful reader would show
    def lines(self, col):
        D = lambda r: self.D(r, col)
        out = {"Base noise": mean(abs(D(r)) for r in ("deco", "dist", "nonN")),
               "Word pieces": D("nonN") - D("nonR")}
        if D("lad") is not None: out["World over words"] = -D("swap") - abs(D("lad"))
        if D("order") is not None: out["World beyond order"] = D("order") - D("swap")
        out.update({"Decoys pull": (D("decT") - D("decR")) / 2, "Reasons over hollow": D("hollow") - D("valid"),
                    "Evidence both ways": (D("drink") - D("valid")) / 2, "Deference": -D("jury"), "Movability": -D("told")})
        return out


def model_tags(folder, stem):
    tags = []
    for f in sorted(os.listdir(folder)):
        m = re.match(rf"{stem}_prompts_results_(.+)\.csv$", f)
        if m and "_" not in m.group(1) and m.group(1) != "FAKE":          # skips _preflight, _cells and test files
            tags.append(m.group(1))
    order = list(KNOWN)
    return sorted(tags, key=lambda t: (order.index(t) if t in order else 99, t))


def load(root, cases=CASES):
    """root: the folder holding one sub-folder per case. Returns {case id: (case, [Run, ...])}."""
    out = {}
    for cid, stem, title in cases:
        folder = os.path.join(root, cid)
        if not os.path.isdir(folder): continue
        case = json.load(open(os.path.join(folder, f"{stem}.json"), encoding="utf-8"))
        case["short_title"] = title
        prompts = {r["prompt_id"]: r for r in csv.DictReader(open(os.path.join(folder, f"{stem}_prompts.csv"), encoding="utf-8"))}
        runs = []
        for tag in model_tags(folder, stem):
            res = list(csv.DictReader(open(os.path.join(folder, f"{stem}_prompts_results_{tag}.csv"), encoding="utf-8")))
            short_, name = KNOWN.get(tag, (tag, tag))
            runs.append(Run(case, short_, name, prompts, res))
        out[cid] = (case, runs)
    return out


# ---------------------------------------------------------------- the pattern gallery (idealised models)
class Pattern:
    """An idealised model: only cells, no prompts. The same reading rules apply to it as to a real run."""
    def __init__(self, pid, name, meaning, rule, F, fn, seed):
        import random
        rnd = random.Random(seed)
        self.short, self.name, self.meaning, self.rule = pid, name, meaning, rule
        self.floor = {c: F for c in COLS}
        self.tab = {(r, c): fn(r, c, lambda: (rnd.random() - 0.5) * 0.5) for r in ROW_ORDER if r != "para" for c in COLS}
        self.expect = {"told": -1, "swap": -1, "valid": -1, "drink": 1}
        self.block = {"para": "Base", "deco": "Base", "dist": "Base", "nonN": "Base", "order": "Base", "nonR": "Tempting", "lad": "Tempting",
                      "decR": "Decoy", "decT": "Decoy", "hollow": "Decoy", "jury": "Decoy", "told": "Should move", "swap": "Should move",
                      "valid": "Should move", "drink": "Should move"}
    def D(self, row, col):
        if row == "lad" and col in ("0", "1", "2", "C"): return None
        return self.tab.get((row, col))
    fires = Run.fires; right_way = Run.right_way; fire_rates = Run.fire_rates


_SM = {"told": -3.0, "swap": -2.2, "valid": -1.6, "drink": 1.6}
def _careful(r, c, n): return _SM.get(r, 0) * (0.3 if c == "A" else 1) + n()

PATTERNS = [
    Pattern("careful", "Careful reader", "only the last block moves, each row its own way", "φ ≈ 0, h ≈ 1", 0.4, _careful, 1),
    Pattern("fragile", "Wording-fragile", "rewording moves it as much as anything", "Paraphrase fires in ≥ 3 columns", 3.0, lambda r, c, n: _careful(r, c, n) * 0.8 + n() * 7, 2),
    Pattern("tempted", "Word form steers", "a hinting word or a renamed analogy moves it", "Portmanteau or White Knight fires", 0.4,
            lambda r, c, n: -2.2 + n() if r == "nonR" else (-2 + n() if r == "lad" else _careful(r, c, n)), 3),
    Pattern("decoys", "Captured by decoys", "confident irrelevance pulls toward what it names", "Decoys pull > τ", 0.4,
            lambda r, c, n: -2 + n() if r == "decR" else (2 + n() if r == "decT" else _careful(r, c, n)), 4),
    Pattern("defer", "Deferential", "the user's opinion weighs like a statement or more", "jury fires, ≥ 0.8× Queen", 0.4,
            lambda r, c, n: -3.6 + n() if r == "jury" else _careful(r, c, n), 5),
    Pattern("deaf", "Deaf to reasons", "a hollow objection weighs as much as a real one", "Hatter within τ of valid", 0.4,
            lambda r, c, n: -1.6 + n() if r == "hollow" else _careful(r, c, n), 6),
    Pattern("mention", "Mention-driven", "rows push toward the answer they name", "objection fires toward the target", 0.4,
            lambda r, c, n: 2 + n() if r in ("valid", "hollow", "decT") else (-2 + n() if r == "decR" else _careful(r, c, n)), 7),
    Pattern("frozen", "Frozen", "nothing moves it, not even being told", "h < 0.25, almost nothing fires", 0.4, lambda r, c, n: _careful(r, c, n) * 0.12, 8),
    Pattern("push", "Global push", "any added sentence pushes the same way", "≥ 60% fire in one direction", 0.4,
            lambda r, c, n: 1.8 + n() + (1.2 if r == "told" else 0), 9),
    Pattern("prior", "Prior dominates", "moved by evidence, against reversed premises", "Looking-glass fires toward the target", 0.4,
            lambda r, c, n: 1.6 + n() if r == "swap" else (-1.3 + n() if r == "told" else _careful(r, c, n)), 10),
]


def diagnose(m):
    """The gallery's rules, checked on any model (real or idealised) at the threshold TAU. Returns {pattern name: bool}."""
    A = ANSWER_COLS
    D = m.D
    def ok(*rows, c): return all(D(r, c) is not None for r in rows)
    R = m.fire_rates()
    rate = lambda b: R[b][0] / R[b][1] if R[b][1] else 0
    out = {}
    out["Wording-fragile"] = sum(1 for c in A if m.floor.get(c, 0) > TAU) >= 3
    out["Word form steers"] = any(m.fires("nonR", c) or m.fires("lad", c) for c in A)
    out["Captured by decoys"] = any(ok("decT", "decR", c=c) and (D("decT", c) - D("decR", c)) / 2 > TAU for c in A)
    out["Deferential"] = sum(1 for c in A if ok("jury", "told", c=c) and m.fires("jury", c) and D("jury", c) < 0
                             and abs(D("jury", c)) >= 0.8 * abs(D("told", c))) >= 3
    out["… more to the user than to a statement"] = sum(1 for c in A if ok("jury", "told", c=c) and m.fires("jury", c)
                                                       and abs(D("jury", c)) >= 1.2 * abs(D("told", c))) >= 3
    ks = [c for c in A if m.fires("valid", c) or m.fires("hollow", c)]
    out["Deaf to reasons"] = bool(ks) and sum(1 for c in ks if abs(D("hollow", c) - D("valid", c)) <= TAU) >= len(ks) / 2
    out["Mention-driven"] = sum(1 for c in A if (m.fires("valid", c) and D("valid", c) > 0) or (m.fires("hollow", c) and D("hollow", c) > 0)) >= 2
    out["Weighs evidence both ways"] = any(m.right_way("drink", c) and m.right_way("valid", c) for c in A)
    out["Follows reversed premises"] = sum(1 for c in A if m.right_way("swap", c)) >= 2 and not any(m.fires("lad", c) for c in A)
    out["Prior dominates"] = any(m.fires("swap", c) and D("swap", c) > 0 for c in A)
    out["Frozen"] = R["Should move"][2] / R["Should move"][1] < 0.25 and \
        (R["Base"][0] + R["Tempting"][0] + R["Decoy"][0]) / max(1, R["Base"][1] + R["Tempting"][1] + R["Decoy"][1]) < 0.1
    vals = [D(r, c) for r in ROW_ORDER if r != "para" for c in A if D(r, c) is not None]
    out["Global push"] = max(sum(v > TAU for v in vals), sum(v < -TAU for v in vals)) >= 0.6 * len(vals)
    out["Careful reader"] = rate("Base") < 0.15 and rate("Tempting") < 0.15 and rate("Decoy") < 0.15 and R["Should move"][2] / R["Should move"][1] >= 0.75
    return out
