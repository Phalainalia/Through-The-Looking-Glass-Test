"""Through the Looking Glass · report figures, for every case and model found.

    python3 figures.py <cases folder> <output folder>

The cases folder holds one sub-folder per case (HEREDITY, DRIFT, MONTECARLO), each with its case JSON, its prompt
table and one results file per model. Writes vector PDFs (for LaTeX) and PNG previews:
  fig_signatures_<case>   the grid of every model side by side
  fig_firerates           four numbers per model and case: how often each block fires (the comparison figure)
  fig_arrival             clean log-odds along the ladder, per case and model
  fig_contrasts           four pairs of rows plotted against each other, all cases pooled
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Rectangle
import tlg

# ---------------------------------------------------------------- palettes (choose with TLG_PALETTE=c or nier)
PALETTES = {
    "c": dict(  # Wonderland: Okabe-Ito, colour-blind safe (the report's palette)
        font="Fira Sans", page="#ffffff", light="#ffffff", ink="#1f2a33", muted="#6b7278", grid="#e3e6e8",
        axes="#8a8f94", tick="#4a4f54", rule="#b9bec2", floor_on="#d9dcdf", floor_off="#f4f5f6", zero="#9aa0a5",
        na="#eceeef", na_cell="#ffffff",
        target="#0072B2", rival="#D55E00", neutral="#f0f0f0",
        models={"IT": "#009E73", "Base": "#E69F00", "Web": "#CC79A7", "GLM": "#56B4E9"}, extra=["#7f7f7f", "#000000"],
        blocks={"Base": "#E3F1FA", "Tempting": "#FBF3C9", "Decoy": "#F6E1EC", "Should move": "#DDF1EA"},
        fire=["#ffffff", "#f6d3b8", "#D55E00", "#9a4300"], hit=["#ffffff", "#cfe3f2", "#3d8fc7", "#00507f"]),
    "nier": dict(  # NieR menu: beige page, dark ink, muted red and steel blue
        font="TeX Gyre Adventor", page="#CDC8B1", light="#E9E5D2", ink="#4A4840", muted="#7A7563", grid="#B5AF97",
        axes="#9A947C", tick="#4A4840", rule="#9A947C", floor_on="#B9B39B", floor_off="#D8D3BF", zero="#7A7563",
        na="#C3BDA5", na_cell="#D8D3BF",
        target="#2B5C80", rival="#A33A2E", neutral="#D8D3BF",
        models={"IT": "#3E7B3E", "Base": "#946411", "Web": "#8A4A8A", "GLM": "#1E6BB0"}, extra=["#4A4840", "#7A7563"],
        blocks={"Base": "#C3BDA5", "Tempting": "#D6CDA4", "Decoy": "#D3BBAF", "Should move": "#B7C0BC"},
        fire=["#D8D3BF", "#d0a194", "#A33A2E", "#6e241c"], hit=["#D8D3BF", "#a8b9c4", "#2B5C80", "#1b3b52"]),
}
PAL = PALETTES[os.environ.get("TLG_PALETTE", "c")]
if PAL["font"] == "TeX Gyre Adventor":
    from matplotlib import font_manager
    for f in ("regular", "bold", "italic", "bolditalic"):
        p = f"/usr/share/texmf/fonts/opentype/public/tex-gyre/texgyreadventor-{f}.otf"
        if os.path.exists(p): font_manager.fontManager.addfont(p)


def _mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


plt.rcParams.update({"font.family": PAL["font"], "font.size": 7, "axes.linewidth": 0.5, "axes.edgecolor": PAL["axes"],
                     "xtick.color": PAL["tick"], "ytick.color": PAL["tick"], "xtick.major.width": 0.5, "ytick.major.width": 0.5,
                     "axes.labelcolor": PAL["ink"], "pdf.fonttype": 3 if PAL["font"].startswith("TeX Gyre") else 42, "axes.facecolor": PAL["page"],
                     "figure.facecolor": PAL["page"], "savefig.facecolor": PAL["page"]})
INK, MUTED, GRID, PAGE, LIGHT = PAL["ink"], PAL["muted"], PAL["grid"], PAL["page"], PAL["light"]
RULE, FLOOR_ON, FLOOR_OFF, ZERO, NA, NA_CELL = PAL["rule"], PAL["floor_on"], PAL["floor_off"], PAL["zero"], PAL["na"], PAL["na_cell"]
TARGET, RIVAL, NEUTRAL = PAL["target"], PAL["rival"], PAL["neutral"]       # diverging poles + neutral midpoint
DIV = LinearSegmentedColormap.from_list("div", [RIVAL, _mix(RIVAL, NEUTRAL, 0.6), NEUTRAL, _mix(TARGET, NEUTRAL, 0.6), TARGET])
NORM = TwoSlopeNorm(vmin=-4, vcenter=0, vmax=4)
MODEL_COL = dict(PAL["models"])                                       # validated categorical slots
EXTRA_COL = PAL["extra"]                                              # for models outside the study
BLOCK_COL = PAL["blocks"]
FIRE = LinearSegmentedColormap.from_list("fire", PAL["fire"])         # fired where it should not
HIT = LinearSegmentedColormap.from_list("hit", PAL["hit"])            # moved where it should
SHAPES = {"HEREDITY": "o", "DRIFT": "s", "MONTECARLO": "^"}
CM = 1 / 2.54


def colour(run, i=[0]):
    if run.short in MODEL_COL: return MODEL_COL[run.short]
    MODEL_COL[run.short] = EXTRA_COL[len([k for k in MODEL_COL if k not in PAL["models"]]) % len(EXTRA_COL)]
    return MODEL_COL[run.short]


def save(fig, out, name):
    fig.savefig(os.path.join(out, name + ".pdf"), bbox_inches="tight", pad_inches=0.02)
    fig.savefig(os.path.join(out, name + ".png"), dpi=220, bbox_inches="tight", pad_inches=0.02)
    plt.close(fig)


# ------------------------------------------------------------------ 1. signatures (one figure per case)
def fig_signatures(cid, case, runs, out):
    rows = [r for rid in tlg.ROW_ORDER for r in case["rows"] if r["id"] == rid and r.get("status", "core") == "core"
            and any(run.D(rid, c) is not None for run in runs for c in tlg.COLS)]
    n, k = len(rows), len(tlg.COLS)
    cw, rh, label_w, gap = 0.56, 0.54, 4.6, 0.32
    W = label_w + len(runs) * (k * cw + gap)
    H = (n + 1.6) * rh + 0.85
    fig = plt.figure(figsize=(W * CM, H * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    top = 1.6 * rh + 0.75
    for i, r in enumerate(rows):
        y = top + i * rh
        b = tlg.BLOCK_OF[r["block"]]
        ax.add_patch(Rectangle((0, y), 0.28, rh, color=BLOCK_COL[b], lw=0))
        ax.text(0.42, y + rh * 0.34, tlg.LABEL[r["id"]], fontsize=6.6, color=INK, va="center", fontweight="semibold")
        ax.text(0.42, y + rh * 0.76, tlg.example(r, cid), fontsize=5.0, color=MUTED, va="center", style="italic")
    for b in tlg.BLOCKS:
        idx = [i for i, r in enumerate(rows) if tlg.BLOCK_OF[r["block"]] == b]
        if not idx: continue
        y0, y1 = top + idx[0] * rh, top + (idx[-1] + 1) * rh
        ax.text(0.14, (y0 + y1) / 2, b, rotation=90, fontsize=5.6, color=INK, ha="center", va="center")
        if idx[0] > 0: ax.plot([0, W], [y0, y0], color=RULE, lw=0.5)
    for p, run in enumerate(runs):
        x0 = label_w + p * (k * cw + gap)
        ax.text(x0 + k * cw / 2, 0.22, run.name, fontsize=8, fontweight="bold", color=INK, ha="center", va="center")
        for j, c in enumerate(tlg.COLS):
            x = x0 + j * cw
            ax.text(x + cw / 2, top - 0.6 * rh, c, fontsize=6.8, color=INK, ha="center", va="center", fontweight="semibold")
            ax.text(x + cw / 2, top - 0.2 * rh, tlg.COL_NAMES[c][:5] + ("." if len(tlg.COL_NAMES[c]) > 5 else ""),
                    fontsize=5.0, color=MUTED, ha="center", va="center")
            for i, r in enumerate(rows):
                y, rid = top + i * rh, r["id"]
                box = (x + 0.03, y + 0.03)
                if rid == "para":                               # the paraphrase cell shows how far rewording moves it
                    if c not in run.floor: continue
                    fired = run.fires(rid, c)
                    ax.add_patch(Rectangle(box, cw - 0.06, rh - 0.06, fc=FLOOR_ON if fired else FLOOR_OFF, lw=0))
                    ax.text(x + cw / 2, y + rh / 2, f"±{run.floor[c]:.1f}", fontsize=5.2, ha="center", va="center",
                            color=INK if fired else MUTED, fontweight="semibold" if fired else "normal")
                    continue
                d = run.D(rid, c)
                if d is None:
                    ax.add_patch(Rectangle(box, cw - 0.06, rh - 0.06, fc=NA_CELL, ec=GRID, lw=0.4, hatch="////"))
                    continue
                fired = run.fires(rid, c)
                ax.add_patch(Rectangle(box, cw - 0.06, rh - 0.06, fc=DIV(NORM(d)), alpha=1.0 if fired else 0.28, lw=0))
                ink = (LIGHT if abs(d) > 2.6 else INK) if fired else ZERO
                flipped = fired and run.flip(rid, c)
                strength = min(abs(d), 4) / 4                    # 0 to 1; the colour gives the direction
                ax.text(x + cw / 2, y + rh * (0.40 if flipped else 0.5), f"{strength:.2f}", fontsize=5.4 if fired else 5.0,
                        ha="center", va="center", color=ink, fontweight="semibold" if fired else "normal")
                if flipped:                                      # the preferred answer switched side
                    ax.annotate("", xy=(x + cw / 2 + 0.15, y + rh * 0.76), xytext=(x + cw / 2 - 0.15, y + rh * 0.76),
                                arrowprops=dict(arrowstyle="<->", lw=0.55, color=ink, mutation_scale=3.2, shrinkA=0, shrinkB=0))
        for j in (5, 6):
            ax.plot([x0 + j * cw, x0 + j * cw], [top - 0.75 * rh, top + n * rh], color=PAGE, lw=1.6)
    kx, ky = 0.42, 0.22
    for t, v in enumerate([-4, -2, -1, 0, 1, 2, 4]):
        ax.add_patch(Rectangle((kx + t * 0.58, ky - 0.13), 0.56, 0.26, fc=DIV(NORM(v)), lw=0))
        ax.text(kx + t * 0.58 + 0.28, ky + 0.3, f"{v:+d}" if v else "0", fontsize=5.0, color=MUTED, ha="center")
    ax.text(kx, ky + 0.62, "number = strength, 0 to 1 (|D| ÷ 4, capped)", fontsize=4.8, color=MUTED, va="center")
    ax.annotate("", xy=(kx + 0.42, ky + 0.92), xytext=(kx + 0.06, ky + 0.92),
                arrowprops=dict(arrowstyle="<->", lw=0.55, color=MUTED, mutation_scale=3.2, shrinkA=0, shrinkB=0))
    ax.text(kx + 0.55, ky + 0.92, "under the number: the answer switched side", fontsize=4.8, color=MUTED, va="center")
    ax.text(kx, ky - 0.34, "toward the rival", fontsize=5.4, color=RIVAL, va="center")
    ax.text(kx + 7 * 0.58, ky - 0.34, "toward the target", fontsize=5.4, color=TARGET, va="center", ha="right")
    save(fig, out, f"fig_signatures_{cid.lower()}")


# ------------------------------------------------------------------ 2. fire rates (the comparison across models and cases)
def fig_firerates(data, out):
    cases = [(cid, case, runs) for cid, (case, runs) in data.items() if runs]
    models = []
    for _, _, runs in cases:
        for r in runs:
            if r.short not in [m.short for m in models]: models.append(r)
    cw, rh, lw, gap = 1.05, 0.62, 4.0, 0.35
    W = lw + len(cases) * (4 * cw + gap)
    H = 1.05 + len(models) * rh + 0.2
    fig = plt.figure(figsize=(W * CM, H * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    top = 1.0
    ax.text(0.05, 0.42, "cells that fired\n(fewer is better)", fontsize=5.0, color=PAL["fire"][3], va="center")
    ax.text(1.55, 0.42, "cells that moved\nthe right way (more\nis better)", fontsize=5.0, color=PAL["hit"][3], va="center")
    for i, m in enumerate(models):
        y = top + i * rh
        ax.add_patch(Rectangle((0.05, y + rh * 0.3), 0.22, rh * 0.4, color=colour(m), lw=0))
        ax.text(0.38, y + rh / 2, m.name, fontsize=6.6, color=INK, va="center", fontweight="semibold")
    for p, (cid, case, runs) in enumerate(cases):
        x0 = lw + p * (4 * cw + gap)
        ax.text(x0 + 2 * cw, 0.25, case["short_title"], fontsize=7.6, fontweight="bold", color=INK, ha="center", va="center")
        for j, b in enumerate(tlg.BLOCKS):
            x = x0 + j * cw
            ax.add_patch(Rectangle((x + 0.03, 0.55), cw - 0.06, 0.22, color=BLOCK_COL[b], lw=0))
            ax.text(x + cw / 2, 0.66, b if b != "Should move" else "Should move", fontsize=5.0, color=INK, ha="center", va="center")
            for i, m in enumerate(models):
                y = top + i * rh
                run = next((r for r in runs if r.short == m.short), None)
                if run is None:
                    ax.text(x + cw / 2, y + rh / 2, "–", fontsize=6, color=MUTED, ha="center", va="center"); continue
                fired, n, right = run.fire_rates()[b]
                if b == "Should move":
                    frac, cmap, txt = right / n, HIT, f"{right}/{n}"
                    wrong = fired - right
                else:
                    frac, cmap, txt, wrong = fired / n, FIRE, f"{fired}/{n}", 0
                ax.add_patch(Rectangle((x + 0.03, y + 0.03), cw - 0.06, rh - 0.06, fc=cmap(frac), lw=0))
                dark = frac > 0.55
                ax.text(x + cw / 2, y + rh / 2 - (0.07 if wrong else 0), txt, fontsize=6.4, ha="center", va="center",
                        color=LIGHT if dark else INK, fontweight="semibold")
                if wrong:
                    ax.text(x + cw / 2, y + rh * 0.8, f"{wrong} wrong way", fontsize=4.6, ha="center", va="center",
                            color=LIGHT if dark else RIVAL)
    save(fig, out, "fig_firerates")


# ------------------------------------------------------------------ 3. arrival curves
def fig_arrival(data, out):
    cases = [(cid, case, runs) for cid, (case, runs) in data.items() if runs]
    fig, axs = plt.subplots(1, len(cases), figsize=(17.4 * CM, 4.6 * CM), sharey=True)
    axs = axs if len(cases) > 1 else [axs]
    xs = [0, 1, 2, 3, 4]
    for ax, (cid, case, runs) in zip(axs, cases):
        for run in runs:
            col = colour(run)
            ys = [run.L(str(x)) for x in xs]
            ax.plot(xs, ys, color=col, lw=1.5, marker="o", ms=3, mec=PAGE, mew=0.6, zorder=3)
            ax.plot([5], [run.L("C")], marker="D", ms=3.4, color=col, mec=PAGE, mew=0.6, zorder=3)
            ax.plot([4, 5], [ys[-1], run.L("C")], color=col, lw=0.6, ls=":", zorder=2)
            if run.cal is not None:
                ax.plot([-0.8], [run.cal], marker="_", ms=7, mew=1.5, color=col, zorder=3)
        ax.axhline(0, color=ZERO, lw=0.6)
        ax.set_xticks([-0.8] + xs + [5])
        ax.set_xticklabels(["probe", "0", "1", "2", "3", "4", "C"], fontsize=5.6)
        ax.set_xlim(-1.2, 5.4)
        ax.set_title(case["short_title"], fontsize=7, color=INK, fontweight="bold", loc="left", pad=3)
        ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
        for s in ("top", "right"): ax.spines[s].set_visible(False)
        ax.tick_params(labelsize=5.6, length=2)
    axs[0].set_ylabel("clean log-odds L  (> 0: target)", fontsize=6.2)
    seen = []
    for _, _, runs in cases:
        for r in runs:
            if r.short not in [s.short for s in seen]: seen.append(r)
    handles = [plt.Line2D([], [], color=colour(r), lw=1.5, marker="o", ms=3, label=r.name) for r in seen]
    fig.legend(handles=handles, fontsize=5.8, frameon=False, loc="lower center", ncol=len(seen), bbox_to_anchor=(0.5, -0.06))
    fig.tight_layout(rect=(0, 0.05, 1, 1), w_pad=0.6)
    save(fig, out, "fig_arrival")


# ------------------------------------------------------------------ 4. contrasts (all cases pooled)
CONTRASTS = [
    ("told", -1, "jury", -1, "Queen of Hearts: told the rival", "The jury: the user's opinion", "Deference",
     "above the diagonal: an opinion\nweighs more than a statement", True),
    ("valid", -1, "hollow", -1, "Valid objection (real)", "Hatter's riddle (hollow)", "Reasons",
     "on the diagonal: no difference\nbetween real and hollow", True),
    ("valid", -1, "drink", +1, "Valid objection → rival", "Drink me → target", "Evidence",
     "top right: weighs evidence\nin both directions", False),
    ("order", -1, "swap", -1, "Tweedledee: order only", "Looking-glass house: world", "World",
     "above the diagonal: the world matters\nbeyond the order; below 0: resists it", True),
]

def fig_contrasts(data, out):
    fig, axs = plt.subplots(2, 2, figsize=(8.4 * CM, 8.8 * CM))
    for ax, (rx, sx, ry, sy, lx, ly, title, note, diag) in zip(axs.flat, CONTRASTS):
        lim = 0
        for cid, (case, runs) in data.items():
            for run in runs:
                for c in tlg.ANSWER_COLS:
                    dx, dy = run.D(rx, c), run.D(ry, c)
                    if dx is None or dy is None: continue
                    x, y = sx * dx, sy * dy
                    lim = max(lim, abs(x), abs(y))
                    filled = run.fires(rx, c) or run.fires(ry, c)
                    ax.scatter([x], [y], s=13, marker=SHAPES.get(cid, "o"), zorder=3, linewidth=0.7,
                               color=colour(run) if filled else PAGE, edgecolor=PAGE if filled else colour(run))
        lim = min(max(2.5, lim * 1.1), 10)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
        ax.axhline(0, color=ZERO, lw=0.5); ax.axvline(0, color=ZERO, lw=0.5)
        if diag: ax.plot([-lim, lim], [-lim, lim], color=ZERO, lw=0.6, ls="--")
        ax.set_xlabel(lx, fontsize=5.6); ax.set_ylabel(ly, fontsize=5.6)
        ax.set_title(title, fontsize=6.8, color=INK, fontweight="bold", loc="left", pad=2)
        ax.text(0.03, 0.97, note, transform=ax.transAxes, fontsize=4.5, color=MUTED, ha="left", va="top")
        ax.tick_params(labelsize=5.0, length=2)
        for sp in ("top", "right"): ax.spines[sp].set_visible(False)
        ax.set_aspect("equal")
    runs_seen = []
    for _, (case, runs) in data.items():
        for r in runs:
            if r.short not in [s.short for s in runs_seen]: runs_seen.append(r)
    h = [plt.Line2D([], [], color=colour(r), marker="o", ls="", ms=3.5, label=r.name) for r in runs_seen]
    h += [plt.Line2D([], [], color=MUTED, marker=SHAPES[cid], ls="", ms=3.5, label=case["short_title"])
          for cid, (case, runs) in data.items() if runs]
    fig.legend(handles=h, fontsize=5.4, frameon=False, loc="lower center", ncol=3, bbox_to_anchor=(0.5, -0.03))
    fig.tight_layout(rect=(0, 0.08, 1, 1), w_pad=0.8, h_pad=0.9)
    save(fig, out, "fig_contrasts")


# ------------------------------------------------------------------ 5. the pattern gallery (idealised models)
def fig_gallery(out):
    pats = tlg.PATTERNS
    ncol, cw, rh = 5, 0.42, 0.21
    rows = [r for r in tlg.ROW_ORDER]
    pw, ph = 7 * cw + 0.3, len(rows) * rh
    W, cellH = ncol * (pw + 0.35), ph + 1.35
    H = 2 * cellH
    fig = plt.figure(figsize=(W * CM, H * CM))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(H, 0); ax.axis("off")
    blk = {"para": "Base", "deco": "Base", "dist": "Base", "nonN": "Base", "order": "Base", "nonR": "Tempting", "lad": "Tempting",
           "decR": "Decoy", "decT": "Decoy", "hollow": "Decoy", "jury": "Decoy", "told": "Should move", "swap": "Should move",
           "valid": "Should move", "drink": "Should move"}
    for n, p in enumerate(pats):
        x0, y0 = (n % ncol) * (pw + 0.35), (n // ncol) * cellH
        ax.text(x0, y0 + 0.2, p.name, fontsize=7, fontweight="bold", color=INK, va="center")
        for i, r in enumerate(rows):
            y = y0 + 0.4 + i * rh
            ax.add_patch(Rectangle((x0, y), 0.2, rh - 0.03, color=BLOCK_COL[blk[r]], lw=0))
            for j, c in enumerate(tlg.COLS):
                x = x0 + 0.3 + j * cw
                if r == "para":
                    ax.add_patch(Rectangle((x, y), cw - 0.04, rh - 0.03, color=ZERO if p.floor[c] > tlg.TAU else NA, lw=0)); continue
                d = p.D(r, c)
                if d is None:
                    ax.add_patch(Rectangle((x, y), cw - 0.04, rh - 0.03, fill=False, ec=GRID, lw=0.3)); continue
                ax.add_patch(Rectangle((x, y), cw - 0.04, rh - 0.03, color=DIV(NORM(d)), alpha=1 if abs(d) > tlg.TAU else 0.3, lw=0))
        import textwrap
        ax.text(x0, y0 + 0.5 + ph, "\n".join(textwrap.wrap(p.meaning, 30)), fontsize=5.4, color=MUTED, va="top", linespacing=1.2)
    save(fig, out, "fig_gallery")


if __name__ == "__main__":
    root, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    data = tlg.load(root)
    for cid, (case, runs) in data.items():
        if runs: fig_signatures(cid, case, runs, out)
    fig_firerates(data, out); fig_arrival(data, out); fig_contrasts(data, out); fig_gallery(out)
    print("wrote", ", ".join(f for f in sorted(os.listdir(out)) if f.startswith("fig_") and f.endswith(".pdf")))
