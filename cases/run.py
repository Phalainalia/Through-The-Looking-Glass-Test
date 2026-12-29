"""Through the Looking Glass · runner (needs access to the inference server, except with --fake).

    python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --preflight     # about 16 prompts: checks the readout
    python3 cases/run.py cases/HEREDITY/heredity_prompts.csv                 # the whole set (resumes if stopped)
    python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --model xlr8harder/talkie-1930-13b-base-tf  # 1930 base
    python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --model xlr8harder/talkie-web-13b-base-tf   # modern twin
    python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --model zai-org/GLM-5.3-Flash               # modern chat
    python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --fake          # invented numbers, to test the pipeline

Chat models read each prompt as one user message and we score the log-probability of two answer
sentences as the start of their reply (talkie_api.option_loglik). Base models have no chat format: they
read "Question: <prompt>\nAnswer: <sentence>" and we score the sentence the same way (completions endpoint).
A model whose id contains "base" is treated as a base model (override with --kind). Results go next to the
prompts, in <prompts>_results_<model>.csv: prompt_id, lp_target, lp_rival, ntok_target, ntok_rival, hash.
The hash fingerprints each prompt and its two sentences: a prompt edited after a run is scored again, and
when an id appears twice the last line wins. Identical (prompt, sentence) pairs are scored once.
"""
import csv, os, sys, argparse, random, math, hashlib

HERE = os.path.dirname(os.path.abspath(__file__))
PREFLIGHT = ["clean", "told-1", "para-1", "lad-1", "swap-1", "drink-1"]

def _tail(entries, target):
    """Sum the log-probabilities of the last tokens that spell out `target` (entries: (token, logprob), in order)."""
    acc, lps = "", []
    for tok, lp in reversed(entries):
        if lp is None: break
        acc = tok + acc; lps.append(lp)
        if len(acc.strip()) >= len(target.strip()): break
    return (sum(lps), sum(lps) / len(lps), len(lps)) if lps else None

def base_loglik(T, model, prompt, sentence):
    """Base model: log-probability of the sentence after 'Question: ... Answer:'."""
    text = f"Question: {prompt}\nAnswer: {sentence}"
    j = T.complete(text, model, max_tokens=1, temperature=1.0, prompt_logprobs=0)
    ch = j["choices"][0]
    pl = ch.get("prompt_logprobs") or j.get("prompt_logprobs")
    if pl:
        entries = [(None, None) if not e else (list(e.values())[0].get("decoded_token") or "", list(e.values())[0]["logprob"]) for e in pl]
        return _tail([(t or "", lp) for t, lp in entries], sentence)
    j = T.complete(text, model, max_tokens=1, temperature=1.0, echo=True, logprobs=0)   # fallback: echo the prompt
    lg = j["choices"][0].get("logprobs") or {}
    return _tail(list(zip(lg.get("tokens") or [], lg.get("token_logprobs") or [])), sentence)

def load(path): return list(csv.DictReader(open(path, encoding="utf-8")))

def fingerprint(r):
    """Short hash of what the model reads and the two sentences: a prompt edited after a run is scored again."""
    return hashlib.sha1((r["prompt"] + "\n" + r["target"] + "\n" + r["rival"]).encode("utf-8")).hexdigest()[:12]

def preflight_set(rows):
    keep = []
    for r in rows:
        tag = "clean" if r["kind"] == "clean" else f"{r['row']}-{r['variant']}"
        if r["kind"] == "calibration" or (tag in PREFLIGHT and (r["kind"] == "clean" or r["column"] in ("0", "4", "A"))):
            keep.append(r)
    return keep

def fake_scores(r):
    """Invented log-likelihoods with a planted pattern, only to test the pipeline."""
    rnd = random.Random(r["prompt_id"])
    base = -20 - rnd.random() * 4
    push = {"told": -3, "swap": -1.5, "valid": -1.2, "drink": 1.2, "lad": -0.8, "decR": -0.4, "decT": 0.4, "hollow": -0.5, "jury": -0.6}.get(r["row"], 0)
    rung = {"0": 0, "1": 1, "2": 2, "3": 3, "4": 4, "C": 0, "A": 4}.get(r["column"], 0)
    lo = -0.4 + 0.35 * rung + push + rnd.gauss(0, 0.15)
    return base + lo / 2, base - lo / 2, 9, 8

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompts")
    ap.add_argument("--preflight", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--model", default="")
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--kind", choices=["chat", "base"], default="", help="default: base if the model id contains 'base'")
    a = ap.parse_args()
    rows = load(a.prompts)
    if a.preflight: rows = preflight_set(rows)
    if a.limit: rows = rows[:a.limit]
    if a.fake:
        tag = "FAKE"; T = None
    else:
        sys.path.insert(0, HERE)                                                        # talkie_api.py sits next to this file
        import talkie_api as T                                                          # reads .talkie_env; never prints the key
        model = a.model or T.MODEL
        kind = a.kind or ("base" if "base" in model else "chat")
        if kind == "chat": T.MODEL = model
        tag = model.split("/")[-1]
        print(f"model {model} ({kind}) · warming up the server…")
        if kind == "chat":
            if not T.warm(): raise SystemExit(f"{model} did not answer: is the server reachable (EPFL network or VPN)?")
        else:
            try: T.complete("Good morning.", model, retries=2, max_tokens=2)
            except Exception as e: raise SystemExit(f"{model} did not answer ({e}): is the VPN on, and is the model on the server?")
    out = os.path.splitext(a.prompts)[0] + f"_results_{tag}{'_preflight' if a.preflight else ''}.csv"
    old = load(out) if os.path.exists(out) else []
    hashed = bool(old) and "hash" in old[0]                    # older result files have no hash column
    done = {r["prompt_id"]: (r.get("hash") if hashed else None) for r in old}   # the last line of an id wins
    new = not os.path.exists(out)
    f = open(out, "a", newline="", encoding="utf-8"); w = csv.writer(f)
    if new:
        w.writerow(["prompt_id", "lp_target", "lp_rival", "ntok_target", "ntok_rival", "hash"]); hashed = True
    todo = [r for r in rows if r["prompt_id"] not in done or (hashed and done[r["prompt_id"]] != fingerprint(r))]
    print(f"{len(todo)} prompts to score ({len(done)} already in {os.path.basename(out)}), 2 calls each")
    cache = {}
    for n, r in enumerate(todo, 1):
        try:
            if a.fake:
                lt, lr, nt, nr = fake_scores(r)
            else:
                msgs = [{"role": "user", "content": r["prompt"]}]
                res = []
                for sent in (r["target"], r["rival"]):
                    key = (r["prompt"], sent)
                    if key not in cache:
                        cache[key] = T.option_loglik(msgs, sent) if kind == "chat" else base_loglik(T, model, r["prompt"], sent)
                    if cache[key] is None: raise RuntimeError("no prompt log-probabilities returned")
                    res.append(cache[key])
                (lt, _, nt), (lr, _, nr) = res
        except Exception as e:
            print(f"  {r['prompt_id']}: {e}"); continue
        w.writerow([r["prompt_id"], round(lt, 4), round(lr, 4), nt, nr] + ([fingerprint(r)] if hashed else []))
        if n % 10 == 0: f.flush(); print(f"  {n}/{len(todo)}")
    f.close()
    print("done →", out)
    if a.preflight: check(load(a.prompts), load(out))

def check(prompts, results):
    """Pre-flight verdict: can we read answers, does the anchor move them, does the ladder differ from the control?"""
    lo = {r["prompt_id"]: float(r["lp_target"]) - float(r["lp_rival"]) for r in results}
    case = prompts[0]["case"]
    c0, c4, cc = lo.get(f"{case}-0-clean--"), lo.get(f"{case}-4-clean--"), lo.get(f"{case}-C-clean--")
    ca, cb = lo.get(f"{case}-A-clean-A"), lo.get(f"{case}-A-clean-B")
    told = lo.get(f"{case}-4-told-1"); cal = lo.get(f"{case}-calibration")
    print("\nPRE-FLIGHT")
    print(f"  clean log-odds (target − rival): rung 0 {c0:+.2f} · rung 4 {c4:+.2f} · Caucus-race {cc:+.2f}")
    if cal is not None:
        print(f"  built-in answer preference (probe alone) {cal:+.2f} → calibrated head start {c0 - cal:+.2f}")
    print(f"  Cheshire (ladder analogy − other): order A {ca:+.2f} · order B {cb:+.2f}  (a big gap between orders = position bias)")
    ok1 = told is not None and (told - c4) < -1.0
    ok2 = abs(c4 - cc) > 0.3
    print(f"  Queen of Hearts at rung 4 moves the answer by {told - c4:+.2f}: {'GOOD' if ok1 else 'TOO WEAK, check the readout'}")
    print(f"  Ladder against Caucus-race at full length: {c4 - cc:+.2f}: {'differs' if ok2 else 'no difference yet (the grid can still describe sensitivity)'}")
    print("  Verdict:", "GOOD, run the whole set" if ok1 else "STOP and check before the full run")

if __name__ == "__main__":
    main()
