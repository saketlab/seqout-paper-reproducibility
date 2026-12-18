#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import itertools, json, pathlib, re
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = pathlib.Path(__file__).resolve().parent
TERMS = ["NAFLD", "non-alcoholic fatty liver disease"]
ASSAYS = ["scRNA-seq", "scRNAseq", "single cell RNA-seq"]
VARIANTS = [f"{t} {a}" for t in TERMS for a in ASSAYS]
LABELS = [
    ("NAFLD" if t == "NAFLD" else r"$\it{spelled\ out}$")
    + "\n"
    + a.replace("single cell ", "single cell\n")
    for t, a in itertools.product(TERMS, ASSAYS)
]
CMAP = LinearSegmentedColormap.from_list("theme", ["#eef2f8", "#799aca", "#2c456b"])
DIAG_C = "#e6e6e6"
N = len(VARIANTS)
SEARCHES = [
    ("SRA", "#9e9e9e", "native"),
    ("Seqout (SRA only)", "#4c8bf5", "seqout"),
    ("Seqout (all sources)", "#1b3a8c", "seqout_all"),
]


def load(kind, q):
    slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")
    return set(
        json.loads((HERE / "search_results" / f"{kind}__{slug}.json").read_text())
    )


plt.rcParams.update(
    {"font.family": "Arial", "font.size": 18, "axes.titlesize": 18, "pdf.fonttype": 42}
)
fig = plt.figure(figsize=(24, 9))
gs = fig.add_gridspec(
    2, 3, height_ratios=[1, 2.6], hspace=0.06, wspace=0.12, left=0.06, right=0.9
)
cax = fig.add_axes([0.92, 0.12, 0.012, 0.45])
bar_axes = []
for i, (title, colour, kind) in enumerate(SEARCHES):
    sets = [load(kind, q) for q in VARIANTS]
    counts = [len(s) for s in sets]
    bax = fig.add_subplot(gs[0, i], sharey=bar_axes[0] if bar_axes else None)
    bar_axes.append(bax)
    bax.bar_label(
        bax.bar(np.arange(N) + 0.5, counts, 0.75, color=colour), padding=2, fontsize=12
    )
    bax.set_xlim(0, N)
    bax.set_xticks([])
    bax.set_title(title, pad=10)
    bax.grid(axis="y", color="#e6e6e6")
    bax.set_axisbelow(True)
    bax.spines[["top", "right", "bottom"]].set_visible(False)
    if i == 0:
        bax.set_ylabel("Datasets retrieved", fontsize=15)
    else:
        bax.tick_params(labelleft=False)
    ax = fig.add_subplot(gs[1, i])
    m = np.full((N, N), np.nan)
    for a, b in itertools.combinations(range(N), 2):
        u = sets[a] | sets[b]
        if u:
            m[b, a] = len(sets[a] & sets[b]) / len(u)
    im = ax.imshow(m, cmap=CMAP, vmin=0, vmax=1, aspect="auto")
    for r in range(N):
        ax.add_patch(plt.Rectangle((r - 0.5, r - 0.5), 1, 1, color=DIAG_C))
        for c in range(r):
            if not np.isnan(m[r, c]):
                ax.text(
                    c,
                    r,
                    f"{m[r, c]:.2f}",
                    ha="center",
                    va="center",
                    fontsize=13,
                    color="white" if m[r, c] > 0.6 else "#1a1a1a",
                )
    ax.set_xticks(range(N), LABELS, fontsize=12)
    ax.set_yticks(range(N), LABELS if i == 0 else [], fontsize=13)
    ax.set_xticks(np.arange(N + 1) - 0.5, minor=True)
    ax.set_yticks(np.arange(N + 1) - 0.5, minor=True)
    ax.grid(which="minor", color="white", linewidth=1)
    ax.tick_params(which="both", length=0)
    for s in ax.spines.values():
        s.set_visible(False)
bar_axes[0].set_ylim(0, max(max(b.get_ylim()[1] for b in bar_axes) * 1.08, 1))
fig.colorbar(im, cax=cax).set_label("Jaccard index", fontsize=16)
fig.savefig(HERE / "figure_s5e.pdf", bbox_inches="tight", transparent=True)
