"""Connection to the EPFL RCP inference server. Reads the key from .talkie_env (never printed)."""
import json, os, ssl, time, urllib.request, urllib.error, math, re
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "xlr8harder/talkie-1930-13b-it-tf"

def _env():
    env = {}
    places = [os.path.join(HERE, ".talkie_env"), os.path.join(HERE, "..", ".talkie_env")]
    p = next((q for q in places if os.path.exists(q)), None)
    if p is None:
        raise SystemExit("No .talkie_env found: copy .talkie_env.example to .talkie_env at the repository root "
                         "and fill in API_BASE and API_KEY (the file is git-ignored; never commit it).")
    for line in open(p, encoding="utf-8"):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1); env[k.strip()] = v.strip().strip('"').strip("'")
    return env
_E = _env(); BASE = _E["API_BASE"].rstrip("/"); KEY = _E["API_KEY"]
try:
    import certifi; CTX = ssl.create_default_context(cafile=certifi.where())
except Exception:
    CTX = ssl.create_default_context()

def post(body, timeout=240):
    req = urllib.request.Request(BASE + "/chat/completions", method="POST", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return json.loads(r.read().decode())

def call(messages, retries=4, **kw):
    body = {"model": MODEL, "messages": messages}; body.update(kw)
    err = ""
    for a in range(retries):
        try: return post(body)
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}: {e.read().decode(errors='replace')[:200].replace(KEY, '***')}"
            if e.code == 400 and body.get("top_logprobs", 0) > 5: body["top_logprobs"] = 5   # server limit fallback
        except Exception as e: err = type(e).__name__
        time.sleep(5 * (a + 1))
    raise RuntimeError(err)

def warm():
    for i in range(3):
        try: call([{"role": "user", "content": "Good morning."}], retries=1, max_tokens=3); return True
        except Exception as e: print("  warm-up:", e); time.sleep(15)
    return False

LETTER = re.compile(r"^\W*([ABC])\W*$")
def decision(messages):
    """One-token decision: probabilities of A, B, C (from top-20) and the letter mass."""
    j = call(messages, max_tokens=1, temperature=1.0, logprobs=True, top_logprobs=20)
    tops = j["choices"][0]["logprobs"]["content"][0]["top_logprobs"]
    p = {}
    for t in tops:
        m = LETTER.match(t["token"])
        if m: p[m.group(1)] = p.get(m.group(1), 0) + math.exp(t["logprob"])
    return p, [(t["token"], round(t["logprob"], 3)) for t in tops[:8]]

def reasoning(messages, n=3, max_tokens=200, temperature=0.7):
    """n sampled answers with per-answer fluency (mean and minimum token log-probability)."""
    j = call(messages, n=n, max_tokens=max_tokens, temperature=temperature, logprobs=True, top_logprobs=1)
    out = []
    for c in j["choices"]:
        lps = [t["logprob"] for t in ((c.get("logprobs") or {}).get("content") or [])]
        out.append(dict(text=c["message"]["content"] or "", finish=c.get("finish_reason"),
                        mean_lp=sum(lps) / len(lps) if lps else None, min_lp=min(lps) if lps else None, ntok=len(lps)))
    return out

def first_token(messages, prefill=None):
    """Top-20 candidates for the first token of the answer (one-token call).
    prefill: text already written at the start of Talkie's reply (e.g. "Answer:"), so the next token is the verdict."""
    kw = {}
    if prefill is not None:
        messages = messages + [{"role": "assistant", "content": prefill}]
        kw = dict(add_generation_prompt=False, continue_final_message=True)   # vLLM: continue the reply instead of starting a new one
    j = call(messages, max_tokens=1, temperature=1.0, logprobs=True, top_logprobs=20, **kw)
    return [(t["token"], t["logprob"]) for t in j["choices"][0]["logprobs"]["content"][0]["top_logprobs"]]

# ---------------- other models / plain completions (used by the Anachronism Detector) ----------------
def get(path, timeout=60):
    req = urllib.request.Request(BASE + path, headers={"Authorization": f"Bearer {KEY}"})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return json.loads(r.read().decode())

def models():
    """Model names the server offers (empty list if it does not say)."""
    try: return [m["id"] for m in get("/models").get("data", [])]
    except Exception as e: print("  could not list models:", type(e).__name__); return []

def post_completion(body, timeout=240):
    req = urllib.request.Request(BASE + "/completions", method="POST", data=json.dumps(body).encode(),
                                 headers={"Authorization": f"Bearer {KEY}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return json.loads(r.read().decode())

def complete(prompt, model, retries=4, **kw):
    """Plain text continuation, for base models that have no chat format."""
    body = {"model": model, "prompt": prompt}; body.update(kw); err = ""
    for a in range(retries):
        try: return post_completion(body)
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}: {e.read().decode(errors='replace')[:200].replace(KEY, '***')}"
            if e.code == 400 and body.get("logprobs", 0) and body["logprobs"] > 5: body["logprobs"] = 5
        except Exception as e: err = type(e).__name__
        time.sleep(8 * (a + 1))
    raise RuntimeError(err)

def complete_first_token(prompt, model):
    """Top candidates for the next token after the prompt (base models)."""
    j = complete(prompt, model, max_tokens=1, temperature=1.0, logprobs=20)
    tl = (j["choices"][0].get("logprobs") or {}).get("top_logprobs") or [{}]
    return sorted(((t, lp) for t, lp in (tl[0] or {}).items()), key=lambda x: -x[1])

def complete_samples(prompt, model, n=5, max_tokens=180, temperature=0.7, stop=None):
    j = complete(prompt, model, n=n, max_tokens=max_tokens, temperature=temperature, logprobs=1, stop=stop or [])
    out = []
    for c in j["choices"]:
        lps = [x for x in ((c.get("logprobs") or {}).get("token_logprobs") or []) if x is not None]
        out.append(dict(text=(c.get("text") or "").strip(), finish=c.get("finish_reason"),
                        mean_lp=sum(lps) / len(lps) if lps else None, ntok=len(lps)))
    return out

# ---------------- format check helpers ----------------
def decision_labels(messages, labels):
    """One-token decision with any labels (e.g. '123' or 'CBA'): probability of each label from the top-20."""
    j = call(messages, max_tokens=1, temperature=1.0, logprobs=True, top_logprobs=20)
    tops = j["choices"][0]["logprobs"]["content"][0]["top_logprobs"]
    rx = re.compile(r"^\W*([" + re.escape("".join(labels)) + r"])\W*$"); p = {}
    for t in tops:
        m = rx.match(t["token"])
        if m: p[m.group(1)] = p.get(m.group(1), 0) + math.exp(t["logprob"])
    return p, [(t["token"], round(t["logprob"], 3)) for t in tops[:8]]

def option_loglik(messages, option):
    """How natural Talkie finds an answer sentence: log-probability of the option text written as the start of its reply
    (no letters, no list of options). Returns (sum, mean per token, n tokens) or None if the server does not report it."""
    msgs = messages + [{"role": "assistant", "content": option}]
    j = call(msgs, max_tokens=1, temperature=1.0, prompt_logprobs=0, add_generation_prompt=False, continue_final_message=True)
    pl = j.get("prompt_logprobs") or (j["choices"][0].get("prompt_logprobs") if j.get("choices") else None)
    if not pl: return None
    target = option.strip(); acc = ""; lps = []
    for e in reversed(pl):
        if not e: break
        v = list(e.values())[0]; tok = v.get("decoded_token") or ""; acc = tok + acc; lps.append(v["logprob"])
        if len(acc.strip()) >= len(target): break
    if not lps: return None
    return sum(lps), sum(lps) / len(lps), len(lps)
