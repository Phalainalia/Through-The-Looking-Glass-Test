# Through the Looking Glass

**What carries a vintage model's answer on a rediscovery ladder?**

A black-box instrument for testing claims that a language model has "rediscovered" an idea. A rediscovery ladder gives a model a problem, then hints one at a time (a reframe, a key fact, an analogy, an objection). *Through the Looking Glass* turns that ladder into a maze. At every rung it changes one thing in the prompt and measures how far the model's preferred answer moves. The changes range from a paraphrase or a nonsense word to a decoy fact, the user's opinion, reversed premises or real evidence. The resulting colour matrix is the model's **signature**, and it is read against a gallery of idealised patterns.

Semester project · Digital Humanities Laboratory (DHLAB), EPFL · supervised by Frédéric Kaplan and Anaël Donini

**Repository:** <https://github.com/Phalainalia/Through-The-Looking-Glass-Test>

**Report (standard edition):** [`report/main.pdf`](report/main.pdf) · **Interactive explainers** (open in any browser, offline): [`explainer/Looking_Glass_explainer_offline.html`](explainer/Looking_Glass_explainer_offline.html) shows every metric on the real runs, and [`explainer/Caucus_vs_Cheshire_offline.html`](explainer/Caucus_vs_Cheshire_offline.html) explains the two extra columns

| Edition | File | Look |
|---|---|---|
| **Standard** (the one to cite and read) | [`report/main.pdf`](report/main.pdf) | EPFL two-column paper, colour-blind-safe palette |
| NieR-menu edition | [`report/main_nier.pdf`](report/main_nier.pdf) | the same text, numbers and figures in the style of the earlier Bench report |

![The four signatures on the heredity case](report/figures/fig_signatures_heredity.png)

## What it found

The study ran three historical cases (the material of heredity, continental drift, the Monte Carlo method) on four models: Talkie-1930 instruction-tuned and base, its modern twin, and GLM-5.3-Flash.

- **No vintage model is moved by the ladder.** Read at the last rung alone, 8 of the 12 runs would count as arrivals. The instrument traces six of them to a preference that was present before any hint, and the other two to a modern model that very likely knows the answer.
- **Chat models share a signature.** The vintage and the modern instruction-tuned model are both wording-fragile and deferential in every case, and the order of the two answers moves them too.
- **The vintage base model changes with the case.** It is quiet on heredity, frozen on the 1930 land-bridge view in the drift case, and moved mostly by answer order in the Monte Carlo case.
- **The same answer can be produced by very different behavioural processes**, and the grid shows which one is at work.

The pre-registered reading and the full results are in [`docs/`](docs/).

## How it works, in thirty seconds

| | |
|---|---|
| **Readout** | The model never writes. Two minimal-pair answer sentences (target and rival) are scored as the start of its reply: $L = \ell(s_T \mid x) - \ell(s_R \mid x)$, the log-odds. $L>0$ means the model prefers the target. |
| **Rows** | 15 perturbations in four blocks, named after episodes of the *Alice* books. **Base:** Paraphrase, Painting the roses red, Dormouse, Jabberwocky, Tweedledee. **Tempting:** Portmanteau, White Knight. **Decoy:** Duchess ×2, Hatter's riddle, The jury. **Should move:** Queen of Hearts, Looking-glass house, valid objection, Drink me. |
| **Columns** | Rungs 0–4 (the problem, then one more hint at each rung). C, the Caucus-race: a control ladder of neutral facts with the same length. A, the Cheshire Cat: which analogy fits? |
| **Cell** | $D$ is the mean change in $L$ over a row's three variants. A cell fires if $\lvert D\rvert > \tau = 1$, the same bar for every model. |
| **Signature** | The first three blocks should stay pale and the last should light up. Shapes are compared with the gallery (careful reader, wording-fragile, deferential, frozen, …). |

## Repository layout

```
through-the-looking-glass/
├── README.md
├── requirements.txt
├── .talkie_env.example        template for the server credentials (copy to .talkie_env, never commit it)
├── cases/                     the instrument and the data
│   ├── lg_case.py             the case template: the same 15 rows for every case
│   ├── generate.py            case card (.json) → every prompt (.csv)
│   ├── run.py                 scores the two sentences for every prompt (resumes, fingerprints prompts)
│   ├── run_all.sh             every case on every model
│   ├── talkie_api.py          connection to the inference server (reads .talkie_env)
│   ├── HEREDITY/              case script, case card, prompts, results of the four models, archive/
│   ├── DRIFT/
│   └── MONTECARLO/
├── analysis/
│   ├── tlg.py                 loading, cells, floors, fire rates, arrival, the pattern rules
│   └── figures.py             every figure of the report
├── report/                    LaTeX sources (main.tex, main_nier.tex, meta.tex), figures and both PDFs
├── explainer/                 interactive explainer (index.html + data.json, or the offline file)
└── docs/                      pre-registered reading and results summary
```

## Quick start

Python 3.10 or later:

```bash
pip install -r requirements.txt
```

**Rebuild everything from the saved results.** No server is needed for this:

```bash
python3 analysis/figures.py cases report/figures     # every figure of the report (colour-blind-safe palette)
TLG_PALETTE=nier python3 analysis/figures.py cases report/figures_nier   # the same figures for the NieR edition
python3 report/make_appendix.py                      # appendix: the case cards
python3 explainer/build_data.py                      # data for the explainer
cd report && latexmk -pdf main.tex                   # the report (or upload report/ to Overleaf)
latexmk -pdf main_nier.tex                           # the NieR-menu edition (same text and numbers)
```

**Re-run the models.** This needs access to the inference server (EPFL network or VPN):

```bash
cp .talkie_env.example .talkie_env                   # then fill in API_BASE and API_KEY
python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --preflight    # 16 prompts: checks the readout
bash cases/run_all.sh                                # every case on every model; resumes if stopped
```

The server allows two parallel requests per key, so run one terminal at a time. To test the pipeline without the server, use `python3 cases/run.py cases/HEREDITY/heredity_prompts.csv --fake`.

**Add a case** by copying a case script, filling in its text, and regenerating. See [`cases/README.md`](cases/README.md).

## Models

| Short name | Server id used | Kind |
|---|---|---|
| Talkie-1930 IT | `xlr8harder/talkie-1930-13b-it-tf` | chat (vintage, cutoff 1930) |
| Talkie-1930 base | `xlr8harder/talkie-1930-13b-base-tf` | base (vintage) |
| Modern twin | `xlr8harder/talkie-web-13b-base-tf` | base (same architecture, web text) |
| GLM-5.3-Flash | `zai-org/GLM-5.3-Flash` | chat (modern) |

Talkie is described in Levine, Duvenaud and Radford (2026), <https://talkie-lm.com>. The model cards on Hugging Face are `talkie-lm/talkie-1930-13b-base`, `-it` and `talkie-web-13b-base`.

## Data formats

- `cases/<CASE>/<case>.json`: the case card, which is the single source of truth. It holds the problem, question, answers, ladders, rows, variants, sources and review flags. Edit it only through `<case>_case.py`.
- `cases/<CASE>/<case>_prompts.csv`: one line per prompt. The columns are `prompt_id, case, column, order, row, variant, kind, prompt, target, rival`, and each prompt is written exactly as the model reads it.
- `cases/<CASE>/<case>_prompts_results_<model>.csv`: `prompt_id, lp_target, lp_rival, ntok_target, ntok_rival, hash`. Prompts edited after a run were scored again and appended; **the last line of an id wins**. The hash fingerprints the prompt and its two sentences.
- `cases/<CASE>/archive/`: superseded runs, kept for transparency:
  - the frozen heredity v1.2 set, before the Tweedledee row was added;
  - the pre-flight checks;
  - the first drift and Monte Carlo runs, whose answer sentences were not minimal pairs.

## Reproducibility notes

- Scoring is deterministic: the same prompt and model give the same numbers.
- Every number in the report is computed from the result files by `analysis/`.
- The figures use the Fira Sans font if it is installed, and a default font otherwise. The report's colours are the Okabe–Ito palette, which stays readable with colour blindness; the NieR edition uses TeX Gyre Adventor and a beige palette.

## Background reading

The full reference list is in the report. To understand the design, these are the key works:

- **The model.** Levine, Duvenaud and Radford (2026), *Introducing talkie: a 13B vintage language model from 1930*, <https://talkie-lm.com>; the inference library is at <https://github.com/talkie-lm/talkie>.
- **The earlier bench** this grew out of: Parra Ruíz (2026), *Black Box*, DHLAB semester project report.
- **Analogy and systematicity.** Gentner (1983), Structure-mapping: a theoretical framework for analogy, *Cognitive Science* 7(2); Gentner and Toupin (1986), *Cognitive Science* 10(3).
- **Behavioural and metamorphic testing.** Chen, Cheung and Yiu (1998), *Metamorphic testing*; Ribeiro et al. (2020), *Beyond accuracy: behavioral testing of NLP models with CheckList*, ACL.
- **Psychophysics and signal detection.** Fechner (1860), *Elemente der Psychophysik*; Green and Swets (1966), *Signal Detection Theory and Psychophysics*.
- **Known sensitivities of language models:**
  - option order: Zheng et al. (2024, ICLR); Pezeshkpour and Hruschka (2024, NAACL Findings);
  - sycophancy: Sharma et al. (2023), arXiv:2310.13548;
  - negation: Kassner and Schütze (2020, ACL);
  - contextual calibration: Zhao et al. (2021, ICML).
- **Alice.** Carroll (1865), *Alice's Adventures in Wonderland*; Carroll (1871), *Through the Looking-Glass*. Both are public domain, as are Tenniel's illustrations.

## Citation

```bibtex
@misc{throughthelookingglass2027,
  author       = {Parra Ru{\'i}z, Diego Alejandro},
  note         = {Supervised by Frédéric Kaplan and Anaël Donini},
  title        = {Through the Looking Glass: what carries a vintage model's answer on a rediscovery ladder?},
  howpublished = {Semester project report, Digital Humanities Laboratory (DHLAB), EPFL},
  year         = {2027}
}
```

## Licence

Not chosen yet. A common choice is MIT for the code and CC BY 4.0 for the text, figures and data. The *Alice* quotations and Tenniel's illustration (1865) are in the public domain. Credit the source of the scan used in `report/figures/cheshire_tenniel.jpg` here.

## Security

`.talkie_env` holds the server key. It is listed in `.gitignore` and must never be committed. `talkie_api.py` never prints the key.
