#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
from matplotlib.colors import LinearSegmentedColormap

HERE = pathlib.Path(__file__).resolve().parent
SERIES = [
    ("lexical", "Fuzzy string match", "#2e9e57"),
    ("semantic", "Embedding similarity match", "#d6453d"),
    ("combined", "Combined", "#3f6fb5"),
]

with open(HERE / "schema_clusterability_curves.csv") as fh:
    rows = list(csv.DictReader(fh))
k = np.array([int(r["k"]) for r in rows])
col = lambda c: np.array([float(r[c]) for r in rows])

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(4.2, 3.0))
top = col("nmi_combined")
grad = LinearSegmentedColormap.from_list("g", ["#ffffff", "#cfe0f3"])
img = ax.imshow(
    np.linspace(0, 1, 256).reshape(-1, 1),
    cmap=grad,
    aspect="auto",
    extent=(k.min(), k.max(), 0, top.max()),
    origin="lower",
    zorder=0,
)
poly = ax.fill_between(k, 0, top, color="none")
img.set_clip_path(poly.get_paths()[0], transform=ax.transData)
for key, label, c in SERIES:
    ax.plot(k, col(f"nmi_{key}"), color=c, lw=1.6, label=label, zorder=3)
    ax.plot(k, col(f"ami_{key}"), color=c, lw=1.0, ls="--", zorder=3)
ax.plot([], [], color="#333", lw=1.2, label="Solid lines are NMI")
ax.plot([], [], color="#333", lw=1.0, ls="--", label="Dashed lines are AMI")
ax.axvline(14, color="#777", lw=0.7, ls=":", zorder=1)
ax.set_xscale("log")
ax.set_xlim(2, 400)
ax.set_ylim(0, 0.72)
ax.set_xticks([2, 5, 14, 50, 100, 200, 400])
ax.xaxis.set_major_formatter(mt.ScalarFormatter())
ax.xaxis.set_minor_formatter(mt.NullFormatter())
ax.set_xlabel("Number of clusters (log scale)", fontsize=7)
ax.set_ylabel("Mutual information against the schema", fontsize=7)
ax.tick_params(labelsize=6, length=2)
ax.legend(fontsize=6, frameon=False, loc="lower right")
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.savefig(HERE / "figure_1f.pdf", bbox_inches="tight", transparent=True)
