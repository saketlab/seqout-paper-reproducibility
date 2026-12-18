#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, math, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors
import matplotlib.ticker

HERE = pathlib.Path(__file__).resolve().parent
ORGS = ["Homo sapiens", "Mus musculus"]
LAST = {"tissue_system": ["Other tissue"], "assay_family": ["Other"]}

n = {
    (r["organism"], r["tissue_system"], r["assay_family"]): int(r["samples"])
    for r in csv.DictReader((HERE / "tissue_assay_counts.csv").open())
}


def order(axis):
    i = 1 if axis == "tissue_system" else 2
    tot = {}
    for k, v in n.items():
        tot[k[i]] = tot.get(k[i], 0) + v
    keys = sorted((k for k in tot if k not in LAST[axis]), key=lambda k: -tot[k])
    return keys + [k for k in LAST[axis] if k in tot]


def fmt(v):
    return (
        f"{v / 1e6:.1f}M" if v >= 1e6 else f"{v / 1e3:.0f}k" if v >= 1e3 else f"{v:.0f}"
    )


systems, assays = order("tissue_system"), order("assay_family")
hi = max(n.values())
norm = matplotlib.colors.LogNorm(vmin=1, vmax=hi)
cmap = plt.get_cmap("YlGnBu").copy()
cmap.set_bad("#f2f2f2")

plt.rcParams.update(
    {"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42}
)
fig, axes = plt.subplots(
    1,
    2,
    figsize=(10.4, 0.9 + 0.32 * len(systems)),
    sharey=True,
    gridspec_kw={"wspace": 0.05},
)
for ax, o in zip(axes, ORGS):
    M = np.array([[n.get((o, s, a), 0) for a in assays] for s in systems], float)
    im = ax.imshow(np.ma.masked_equal(M, 0), cmap=cmap, norm=norm, aspect="auto")
    for i in range(len(systems)):
        for j in range(len(assays)):
            if M[i, j]:
                dark = math.log10(M[i, j]) > 0.62 * math.log10(hi)
                ax.text(
                    j,
                    i,
                    fmt(M[i, j]),
                    ha="center",
                    va="center",
                    fontsize=5.8,
                    color="white" if dark else "#333",
                )
    ax.set_xticks(range(len(assays)), assays, rotation=45, ha="right", fontsize=7.5)
    ax.set_yticks(range(len(systems)), systems, fontsize=8)
    ax.set_xticks(np.arange(-0.5, len(assays)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(systems)), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="both", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title(o, fontsize=10, fontstyle="italic", pad=6)
cb = fig.colorbar(im, ax=axes, fraction=0.025, pad=0.015)
cb.set_label("Samples", fontsize=8.5)
cb.ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fmt(v)))
cb.ax.tick_params(labelsize=7.5)
cb.outline.set_visible(False)
fig.savefig(HERE / "figure_s3c.pdf", bbox_inches="tight", transparent=True)
