#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
from collections import defaultdict
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
BLUE, DARK = "#3f6fb5", "#16316b"

by_rank = defaultdict(list)
for r in csv.DictReader((HERE / "female_share_per_study.csv").open()):
    by_rank[int(r["disease_rank"])].append(float(r["female_pct"]))
ranks = sorted(by_rank)

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(4.4, 7.4))
rng = np.random.default_rng(42)
ax.axvline(50, color="#bbb", lw=0.9, ls=":", zorder=1)
for i, k in enumerate(ranks):
    f = np.array(by_rank[k])
    ax.boxplot(
        [f],
        positions=[i],
        orientation="horizontal",
        widths=0.62,
        whis=(5, 95),
        showfliers=False,
        patch_artist=True,
        medianprops=dict(color=DARK, lw=1.5),
        boxprops=dict(facecolor="#dce6f5", edgecolor="#9db4d6", lw=0.8),
        whiskerprops=dict(color="#9db4d6", lw=0.8),
        capprops=dict(color="#9db4d6", lw=0.8),
        zorder=2,
    )
    ax.scatter(
        f,
        i + rng.uniform(-0.22, 0.22, len(f)),
        s=5.0,
        color=BLUE,
        alpha=0.40,
        linewidths=0,
        zorder=3,
        rasterized=True,
    )
ax.set_ylim(len(ranks) - 0.5, -0.5)
ax.set_yticks([])
ax.set_xlim(-2, 102)
ax.set_xticks(
    [0, 25, 50, 75, 100], ["0\nAll male", "25", "50", "75", "100\nAll female"]
)
ax.set_xlabel("% Female among samples in a study", fontsize=8.5)
ax.tick_params(labelsize=8, colors="#555", length=0)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.spines["bottom"].set_color("#999")
ax.grid(axis="x", color="#f2f2f2", lw=0.6, zorder=0)
ax.scatter([], [], s=8, color=BLUE, alpha=0.5, linewidths=0, label="Study")
ax.legend(
    loc="lower right",
    bbox_to_anchor=(1.0, 1.005),
    fontsize=6.2,
    frameon=False,
    handletextpad=0.4,
    borderpad=0.2,
)
fig.savefig(HERE / "figure_4g.pdf", bbox_inches="tight", transparent=True, dpi=600)
