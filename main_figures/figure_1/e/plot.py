#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mc

HERE = pathlib.Path(__file__).resolve().parent
ORDER = [
    "cell_line",
    "cell_type",
    "sample_type",
    "tissue",
    "disease",
    "development_stage",
    "age",
    "genetic_modification",
    "phenotype",
]
LABEL = {
    "cell_line": "cell line",
    "cell_type": "cell type",
    "sample_type": "sample type",
    "development_stage": "developmental\nstage",
    "genetic_modification": "genetic\nmodification",
}

pct = {}
with open(HERE / "attribute_entanglement.csv") as fh:
    for r in csv.DictReader(fh):
        if r["pct_of_both"]:
            pct[frozenset((r["attribute_a"], r["attribute_b"]))] = float(
                r["pct_of_both"]
            )

rows, cols = ORDER[1:], ORDER[:-1]
n = len(rows)
grid = np.full((n, n), np.nan)
for i, a in enumerate(rows):
    for j, b in enumerate(cols):
        if j <= i:
            grid[i, j] = pct.get(frozenset((a, b)), 0.0)
lo = np.nanmin(grid[grid > 0])
plot = np.where(grid == 0, lo / 4, grid)

cmap = plt.get_cmap("Blues").copy()
cmap.set_bad("#ffffff")
cmap.set_under("#ececec")
norm = mc.LogNorm(vmin=lo, vmax=100)

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(4.6, 4.0))
im = ax.imshow(plot, cmap=cmap, norm=norm)
lab = lambda a: LABEL.get(a, a)
ax.set_xticks(range(n))
ax.set_yticks(range(n))
ax.set_xticklabels([lab(a) for a in cols], rotation=45, ha="right", fontsize=6)
ax.set_yticklabels([lab(a) for a in rows], fontsize=6)
ax.tick_params(length=0)
ax.set_xticks([x - 0.5 for x in range(1, n)], minor=True)
ax.set_yticks([y - 0.5 for y in range(1, n)], minor=True)
ax.grid(which="minor", color="white", linewidth=1.0)
ax.tick_params(which="minor", length=0)
for s in ax.spines.values():
    s.set_visible(False)

cb = fig.colorbar(
    im, ax=ax, fraction=0.04, pad=0.03, extend="min", extendfrac=0.06, extendrect=True
)
cb.set_label("% derived from the same user-submitted field (log scale)", fontsize=5.5)
cb.set_ticks([0.01, 0.1, 1, 10, 100])
cb.set_ticklabels(["0.01", "0.1", "1", "10", "100"])
cb.ax.tick_params(labelsize=5, length=2)
cb.outline.set_visible(False)
cb.ax.text(
    1.6, -0.03, "0", transform=cb.ax.transAxes, ha="left", va="center", fontsize=5
)
fig.savefig(HERE / "figure_1e.pdf", bbox_inches="tight", transparent=True)
