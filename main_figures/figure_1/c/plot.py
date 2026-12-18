#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
from collections import defaultdict
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
HUE = {
    "disease": "#d62728",
    "sample_type": "#9467bd",
    "genetic_modification": "#8c564b",
    "tissue": "#2ca02c",
    "development_stage": "#ff7f0e",
    "cell_type": "#17becf",
    "cell_line": "#1f77b4",
    "age": "#e377c2",
    "phenotype": "#bcbd22",
}
GREY, EDGE = "#b8bcc4", "#000000"
PAD, S = 0.09, 3.4

pts = defaultdict(list)
with open(HERE / "umap_points.csv") as fh:
    for r in csv.DictReader(fh):
        pts[(r["route"], r["attribute"])].append((float(r["x"]), float(r["y"])))
P = {k: np.array(v) for k, v in pts.items()}
Y = P[("all", "")]
size = lambda route, a: len(P.get((route, a), []))
get = lambda route, a: P.get((route, a), np.empty((0, 2)))

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(5.2, 4.6))
ax.scatter(
    Y[:, 0], Y[:, 1], s=0.9, c=GREY, linewidths=0, alpha=0.75, rasterized=True, zorder=1
)
for a in sorted(HUE, key=lambda a: -(size("embedding_only", a) + size("both", a))):
    p = get("embedding_only", a)
    ax.scatter(
        p[:, 0],
        p[:, 1],
        s=S,
        c=HUE[a],
        linewidths=0,
        alpha=0.85,
        rasterized=True,
        zorder=2,
    )
for a in sorted(HUE, key=lambda a: -size("fuzzy_only", a)):
    p = get("fuzzy_only", a)
    ax.scatter(
        p[:, 0],
        p[:, 1],
        s=S * 1.35,
        facecolors="none",
        edgecolors=EDGE,
        linewidths=0.5,
        alpha=0.95,
        rasterized=True,
        zorder=3,
    )
for a in sorted(HUE, key=lambda a: -size("both", a)):
    p = get("both", a)
    ax.scatter(
        p[:, 0],
        p[:, 1],
        s=S * 1.35,
        c=HUE[a],
        edgecolors=EDGE,
        linewidths=0.45,
        alpha=0.95,
        rasterized=True,
        zorder=4,
    )

col = np.concatenate(
    [
        v
        for (route, _), v in P.items()
        if route in ("embedding_only", "both", "fuzzy_only")
    ]
)
bx0, bx1 = np.percentile(Y[:, 0], [0.5, 99.5])
by0, by1 = np.percentile(Y[:, 1], [0.5, 99.5])
xlo, xhi = max(col[:, 0].min(), bx0), min(col[:, 0].max(), bx1)
ylo, yhi = max(col[:, 1].min(), by0), min(col[:, 1].max(), by1)
ax.set_xlim(xlo - PAD * (xhi - xlo), xhi + PAD * (xhi - xlo))
ax.set_ylim(ylo - PAD * (yhi - ylo), yhi + PAD * (yhi - ylo))
ax.set_xticks([])
ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)
fig.subplots_adjust(0, 0, 1, 1)
fig.savefig(
    HERE / "figure_1c.pdf",
    dpi=800,
    bbox_inches="tight",
    pad_inches=0.01,
    transparent=True,
)
