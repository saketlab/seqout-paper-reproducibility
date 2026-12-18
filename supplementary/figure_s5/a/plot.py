#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import json, pathlib, re
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
QUERIES = [
    "fatty liver scRNA-seq",
    "ovarian cancer chemotherapy",
    "cancer chemoresistance scrna-seq",
    "perturb seq drug",
    "pdx tumors",
    "mdr tb rna-seq",
    "xdr tb rna-seq",
    "microbial scrna-seq",
]
NATIVE_C, SEQOUT_C, SEQOUT_ALL_C = "#9e9e9e", "#4c8bf5", "#1b3a8c"


def load(kind, q):
    slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")
    return set(
        json.loads((HERE / "search_results" / f"{kind}__{slug}.json").read_text())
    )


rows = []
for q in QUERIES:
    n, s = load("native", q), load("seqout", q)
    rows.append((len(n), len(n & s), len(s), len(load("seqout_all", q))))
native, overlap, seqout, seqout_all = map(np.array, zip(*rows))
letters = [chr(ord("A") + i) for i in range(len(QUERIES))]
x, w = np.arange(len(letters)), 0.27

plt.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 20,
        "xtick.labelsize": 18,
        "ytick.labelsize": 18,
        "legend.fontsize": 16,
        "pdf.fonttype": 42,
    }
)
fig, ax = plt.subplots(figsize=(12, 7.5))
ax.bar(x - w, native, w, color=NATIVE_C, alpha=0.35, label="SRA")
ax.bar(x - w, overlap, w, color=NATIVE_C, label="SRA ∩ Seqout")
ax.bar(x, seqout, w, color=SEQOUT_C, label="Seqout (SRA only)")
ax.bar(x + w, seqout_all, w, color=SEQOUT_ALL_C, label="Seqout (all sources)")
for xi, n, o in zip(x, native, overlap):
    if n:
        ax.text(
            xi - w,
            n * 1.12,
            f"{o / n:.0%}",
            ha="center",
            va="bottom",
            fontsize=12,
            color=NATIVE_C,
            fontweight="bold",
        )
ax.set_yscale("log")
ax.set_ylabel("Datasets retrieved (log scale)")
ax.set_xticks(x, letters)
ax.margins(y=0.2)
ax.grid(axis="y", color="#e6e6e6")
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.02), frameon=False)
half = (len(letters) + 1) // 2
for i, (l, q) in enumerate(zip(letters, QUERIES)):
    ax.text(
        (i // half) * 0.5,
        -0.1 - (i % half) * 0.055,
        f"{l}: {q}",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=14,
    )
fig.savefig(HERE / "figure_s5a.pdf", bbox_inches="tight", transparent=True)
