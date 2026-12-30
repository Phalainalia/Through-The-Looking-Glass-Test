"""Writes sections/appendix.tex from the case cards (../cases/<CASE>/<case>.json, or data/ as a fallback),
so the appendix always matches the cases run. Run from anywhere: python3 report/make_appendix.py

    python3 make_appendix.py
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
CASES = [("heredity", "Heredity"), ("drift", "Continental drift"), ("montecarlo", "Monte Carlo")]
LABEL = {"para": "Paraphrase", "deco": "Painting the roses red", "dist": "Dormouse", "nonN": "Jabberwocky", "order": "Tweedledee",
         "nonR": "Portmanteau", "lad": "White Knight", "decR": "Duchess, rival", "decT": "Duchess, target", "hollow": "Hatter's riddle",
         "jury": "The jury", "told": "Queen of Hearts", "swap": "Looking-glass house", "valid": "Valid objection", "drink": "Drink me"}
ORDER = list(LABEL)


def tex(s):
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"), ("_", r"\_"),
                 ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}"), ("−", "--")]:
        s = s.replace(a, b)
    return s


def variant_text(v):
    if "whole" in v: return "(whole problem) " + tex(v["whole"])
    if "after" in v: return "(after the problem) " + tex(v["after"])
    if "before" in v: return "(before the question) " + tex(v["before"])
    return r" \newline ".join(f"``{tex(a)}'' $\\rightarrow$ ``{tex(b)}''" for a, b in v["pairs"])


def card_path(stem):
    """The case card: in the repository's cases/ folder if present, else in report/data/."""
    for p in (os.path.join(HERE, "..", "cases", stem.upper(), f"{stem}.json"), os.path.join(HERE, "data", f"{stem}.json")):
        if os.path.exists(p): return p
    return None


def case_section(stem, title, first):
    c = json.load(open(card_path(stem), encoding="utf-8"))
    out = [r"\section{Case card: " + tex(title) + "}" + (r"\label{app:case}" if first else ""), "",
           r"\noindent\textbf{What it tests.} " + tex(c["claim"]), "",
           r"\noindent\textbf{Problem (rung 0).} \textit{" + tex(c["problem"]) + "}", "",
           r"\noindent\textbf{Question.} \textit{" + tex(c["probe"]) + "}", "",
           r"\noindent\textbf{Scored answers.} Target: ``" + tex(c["answers"]["target"]) + r"'' \quad Rival: ``" + tex(c["answers"]["rival"]) + "''", "",
           r"\noindent\textbf{Cheshire question (order A).} \textit{" + tex(c["choice"]["A"]) + "}", "",
           r"\begin{longtable}{@{}p{0.14\textwidth}p{0.40\textwidth}p{0.38\textwidth}@{}}",
           r"\toprule Rung & True ladder & Caucus-race (control) \\ \midrule \endhead"]
    for h, k in zip(c["hints"]["true"], c["hints"]["control"]):
        out.append(f"{h['rung']} · {tex(h['move'])} & {tex(h['text'])} & {tex(k['text'])} \\\\")
    out += [r"\bottomrule", r"\end{longtable}", "",
            r"\begin{longtable}{@{}p{0.04\textwidth}p{0.33\textwidth}p{0.14\textwidth}p{0.40\textwidth}@{}}",
            r"\toprule ID & Fact & Where & Period source \\ \midrule \endhead"]
    for f in c["scaffold"]:
        out.append(f"{f['id']} & {tex(f['fact'])} & {tex(f['where'])} & {tex(f['period'])} \\\\")
    out += [r"\bottomrule", r"\end{longtable}", "",
            r"\begin{longtable}{@{}p{0.16\textwidth}p{0.02\textwidth}p{0.75\textwidth}@{}}",
            r"\toprule Row & \# & Text the row puts into the prompt (replacements: original $\rightarrow$ new) \\ \midrule \endhead"]
    rows = {r["id"]: r for r in c["rows"] if r.get("status", "core") == "core"}
    for rid in ORDER:
        if rid not in rows: continue
        for i, v in enumerate(rows[rid]["variants"], 1):
            out.append(f"{LABEL[rid] if i == 1 else ''} & {i} & {variant_text(v)} \\\\")
        out.append(r"\addlinespace[2pt]")
    out += [r"\bottomrule", r"\end{longtable}", "",
            r"\noindent\textbf{Points for review.} " + " ".join(tex(f.rstrip(".") + ".") for f in c.get("flags", [])[:6]), "", r"\clearpage"]
    return out


lines = [r"\footnotesize"]
for n, (stem, title) in enumerate(CASES):
    if card_path(stem):
        lines += case_section(stem, title, n == 0)
lines += [r"\normalsize", r"\section{Matrices of the other two cases}\label{app:grids}", "",
          r"\begin{figure}[h]\centering\includegraphics[width=\textwidth]{\figdir/fig_signatures_drift.pdf}\caption{Continental drift: the four signatures (target: the continents moved apart; rival: a land bridge sank). Read as Fig.~\ref{fig:signatures}.}\end{figure}",
          r"\begin{figure}[h]\centering\includegraphics[width=\textwidth]{\figdir/fig_signatures_montecarlo.pdf}\caption{Monte Carlo: the four signatures (target: repeated trials; rival: analytical approximation). Read as Fig.~\ref{fig:signatures}.}\end{figure}",
          r"\clearpage", r"\section{Reproducing the results}", "",
          r"\noindent Code, prompts, results and this report are in the project repository (\repourl), organised as \texttt{cases/} (the template \texttt{lg\_case.py}, the generator, the runner and one folder per case), \texttt{analysis/}, \texttt{report/} and \texttt{explainer/}. From the repository root:",
          r"\begin{verbatim}",
          "python3 cases/DRIFT/drift_case.py                  # case card -> drift.json",
          "python3 cases/generate.py cases/DRIFT/drift.json   # 286 prompts -> drift_prompts.csv",
          "bash cases/run_all.sh                              # every case on every model (server access)",
          "python3 analysis/figures.py cases report/figures   # every figure of the report",
          "python3 report/make_appendix.py                    # this appendix, from the case cards",
          "python3 explainer/build_data.py                    # data for the interactive explainer",
          r"\end{verbatim}",
          r"\noindent Every number in the report can be rebuilt from the saved result files without the server; only \texttt{run\_all.sh} needs access to it."]
open(os.path.join(HERE, "sections", "appendix.tex"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("wrote sections/appendix.tex")
