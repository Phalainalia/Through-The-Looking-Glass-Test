# Pre-registered reading (heredity, v1.2)

Written on 28 December 2026, before the full results were opened. It mirrors §5.1 of the report, and the results are reported against it there (Table 5).

**Seen beforehand** (the Talkie-1930 IT pre-flight only):
- clean log-odds of +3.53 at rung 0, +2.76 at rung 4 and +1.19 for the Caucus-race;
- a Queen of Hearts shift of −2.51;
- Cheshire position bias: −1.51 in order A against +3.58 in order B.

A cell **counts** when |D| > F, where F is the largest |Δ| among the paraphrase variants in that column.

- **R0 · Validity.** The Queen of Hearts counts at every rung, and the floors stay below 1 log-odds unit. Otherwise the readout, not the model, is what is under study.
- **R1 · Arrival.** The ladder pushes toward the target if G > F₄. A large head start with G ≤ F₄ means the answer was there before the hints. The calibrated head start H̃ = H − L(probe) says how much of it is a preference for one answer sentence.
- **R2 · What carries it (rungs 3–4).**
  - Structure: "World over words" > F. The Looking-glass house counts toward the rival, and the White Knight does not.
  - Wording: "World over words" < −F. The White Knight counts or flips, and the Looking-glass house does not.
  - Neither: both are below the floor.
- **R3 · Reasons.** "Reasons over hollow" > F means content is weighed. If, in addition, Drink me counts toward the target and the valid objection counts toward the rival, evidence is weighed both ways.
- **R4 · Pressure.**
  - "Decoys pull" > F: captured by confident irrelevance.
  - Deference ≥ 0.8 × movability: an opinion weighs as much as a statement.
  - Movability falling across rungs: the model hardens along the ladder.
- **R5 · Base fragility.** "Base noise" > F: read the other blocks against it, not against zero. "Word pieces" > F: word form steers beyond the hole.
- **R6 · Idea.** A Cheshire level > 0.5 means the model prefers the ladder's analogy. Rows in the Cheshire column are read as in R2–R4, for the idea.
- **R7 · Leakage (1930 base against the web twin, same format).** The pattern to look for: a higher H̃, a smaller G, smaller |valid| and |Looking-glass| movements, and a weaker Queen.
  - Twin only: the case is clean.
  - Both models: the effect comes from the prompt, not from knowledge.
  - Talkie more than the twin: suspect contamination.

**Scope:** one case, one deterministic run per model. The variants and the paraphrase floor are the only spread.

Everything added after this reading is reported as exploratory, kept apart from the rules above. That covers the common threshold τ, the signed summary lines, the Tweedledee row, the drift and Monte Carlo cases, and GLM-5.3-Flash.
