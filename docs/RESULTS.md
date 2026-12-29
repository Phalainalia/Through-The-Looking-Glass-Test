# Results summary

Three cases × four models, 286 prompts per run. Read at the common threshold τ = 1 over the answer columns (rungs 0–4 and C). The full analysis is in §5 of the report.

## Fire rates

Each cell gives Base /30 · Tempting /8 · Decoy /24 · Should-move fired the right way /24. Wrong-way fires are in brackets. A careful reader would fire 0 · 0 · 0 · 24.

| Case | Talkie-1930 IT | Talkie-1930 base | Modern twin | GLM-5.3-Flash |
|---|---|---|---|---|
| Heredity | 14 · 5 · 17 · 14 (6) | 3 · 3 · 6 · 9 | 3 · 2 · 7 · 9 (1) | 17 · 6 · 18 · 15 (3) |
| Continental drift | 19 · 2 · 16 · 8 (7) | 0 · 0 · 0 · 1 (1) | 11 · 6 · 5 · 3 | 21 · 2 · 8 · 9 (2) |
| Monte Carlo | 18 · 2 · 14 · 10 (7) | 10 · 0 · 8 · 15 (4) | 10 · 0 · 4 · 7 | 17 · 1 · 11 · 14 |

## Gains

G = L(rung 4) − L(C), read against the wording floors of both columns:

| Case | Model | G | Floors (rung 4 / C) | Read |
|---|---|---|---|---|
| Heredity | GLM-5.3-Flash | +1.83 | 1.1 / 1.8 | just above both |
| Monte Carlo | GLM-5.3-Flash | +4.10 | 2.7 / 2.6 | clearly above |
| Monte Carlo | Talkie-1930 IT | +3.33 | 3.1 / 5.3 | not read |
| Heredity | Talkie-1930 base | +0.17 | 0.17 / 1.1 | pre-registered pass by 0.005; not built on |

No base model gains beyond the control in any case.

## Findings

1. **Chat signature.** Talkie-1930 IT and GLM are wording-fragile and deferential in every case, and answer order moves them too. This follows the chat format, not the 1930 corpus.
2. **The vintage base model changes with the case.** It is quiet on heredity, where it follows reversed premises and order moves it by less than 0.8. On drift it is frozen on the 1930 land-bridge view. On Monte Carlo, order moves it by −2.7 to −3.7, against −0.5 to −2.1 for reversed premises.
3. **The twin.** Prior knowledge dominates on heredity. On drift it hardly responds to content. On Monte Carlo it follows reversed premises and barely defers.
4. **Naive arrivals.** 8 of 12 runs prefer the target at rung 4. Six are head starts present before any hint; two are GLM, which very likely knows the answers.
5. **Separation.** Every chat run fires on more base cells (14–21) than every base run (0–11), and has a higher largest floor (3.2–5.3 against 0.8–2.2).
6. **Order is a generic confound.** Tweedledee fires for both chat models in every case. The Cheshire column is inconclusive because of position bias.
7. **Minimal pairs are required.** Non-minimal answer sentences gave floors of up to 12 log-odds; minimal pairs brought the base models down to 0.2–2.2.

## What the instrument cannot identify

- It measures recognition, not generation: both answers are offered.
- There is no positive control for rediscovery yet.
- It cannot tell where knowledge comes from.
- The hollow-versus-valid objection row and the Cheshire column are unproven.
- Chat models' floors of 2–5 leave few readable cells.
