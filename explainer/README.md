# Interactive explainer

*How the Looking Glass reads a model* lets you click any cell of the matrix, move the threshold τ and switch case or model. Every metric is recomputed on the real runs. It also includes the pattern gallery and the diagnosis checklist.

| File | Use |
|---|---|
| `Looking_Glass_explainer_offline.html` | Double-click it: everything is built in and it works without internet. |
| `index.html` + `data.json` | The same page, loading its data. It needs a local web server: `python3 -m http.server`, then open <http://localhost:8000>. |
| `Caucus_vs_Cheshire_offline.html` | A short page on the two extra columns, the Caucus-race control and the Cheshire question. |
| `build_data.py` | Rebuilds `data.json` from `cases/`: `python3 explainer/build_data.py`. |
