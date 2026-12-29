# Cases

Every case uses the same matrix: the same 15 rows in the same four blocks, read in the same columns. A case only supplies its **text**.

## The pipeline of one case

```
<case>_case.py  ──►  <case>.json  ──►  <case>_prompts.csv  ──►  <case>_prompts_results_<model>.csv
 (the text)          (case card)       (generate.py)            (run.py, one file per model)
```

From the repository root:

```bash
python3 cases/DRIFT/drift_case.py                    # writes cases/DRIFT/drift.json (checks every row)
python3 cases/generate.py cases/DRIFT/drift.json     # writes cases/DRIFT/drift_prompts.csv (286 prompts)
python3 cases/run.py cases/DRIFT/drift_prompts.csv --model xlr8harder/talkie-1930-13b-base-tf
bash cases/run_all.sh                                # every case on every model
```

`generate.py` writes one clean prompt per column (two for the Cheshire column, one per order), and one perturbed prompt for each row, variant and column. It also writes one calibration prompt, the question alone. A perturbed prompt that is identical to its clean prompt is skipped. For example, the White Knight row changes the analogy, which does not exist before rung 3.

## Writing a new case

1. Copy `DRIFT/drift_case.py` into a new folder, for example `PENICILLIN/penicillin_case.py`, and change the output file name at the bottom.
2. Fill in every field of `SPEC`. The list is `REQUIRED` in `lg_case.py`; it is checked when the script runs.

   | Field | What it holds |
   |---|---|
   | `problem`, `probe` | The situation and the question. The problem must contain the options sentence that `order` mirrors. |
   | `answers` | The target and rival sentences. **They must be a minimal pair, differing only in the phrase that names the answer.** Otherwise their wording dominates the readout. |
   | `choice` | The Cheshire question in both orders (the ladder's analogy first and second). |
   | `hints` | Four true hints (reframe, key fact, analogy, objection) and four neutral control hints of the same length. |
   | `scaffold` | The period facts the ladder uses, each with its source. |
   | row fields | Three variants per row: decoration words, the key word for the nonsense rows, White Knight names, Duchess facts, hollow and valid objections, the jury and Queen sentences, the Looking-glass sentence, and the Drink me evidence. |
   | `flags` | Open questions for a reviewer. |

3. Run the case script. `check()` stops if a replacement text is not found in the prompt.
4. Generate, run and analyse as above. Add the case to `CASES` in `analysis/tlg.py` (and to `META` in `explainer/build_data.py`) so that it appears in the figures and the explainer.

`HEREDITY/heredity_case.py` is the original hand-built card. It has the same 15 rows; drift and Monte Carlo were built from the template.

## Folders

| Folder | Contents |
|---|---|
| `HEREDITY/` | Protein or nucleic acid as the material of heredity (target established 1944–52). |
| `DRIFT/` | Continental drift against a sunken land bridge (target in print in 1930, but contested). |
| `MONTECARLO/` | Repeated trials against analytical approximation (only precursors existed by 1930). |
| `*/archive/` | Superseded runs, kept for transparency. See below. |

The archives hold:
- the frozen heredity v1.2 prompt set, from before the Tweedledee row was added;
- the pre-flight checks, including the GLM and DeepSeek pre-flights used to choose the modern chat model;
- the first drift and Monte Carlo runs, whose answer sentences were not minimal pairs.

## Credentials

`talkie_api.py` reads `API_BASE` and `API_KEY` from `.talkie_env`, either next to it or at the repository root. Copy `.talkie_env.example` and fill it in. The file is git-ignored and the key is never printed.
