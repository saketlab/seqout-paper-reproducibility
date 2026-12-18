#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
from collections import Counter
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
BIN_WIDTH = 50

counts = Counter()
for r in csv.DictReader((HERE / "attributes_per_sample.csv").open()):
    counts[int(r["attributes"])] += int(r["samples"])
max_n = max(counts)

plt.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 20,
        "axes.labelsize": 20,
        "xtick.labelsize": 20,
        "ytick.labelsize": 20,
        "pdf.fonttype": 42,
    }
)
fig, ax = plt.subplots(figsize=(14, 7))
ax.hist(
    list(counts),
    bins=range(0, max_n + BIN_WIDTH + 1, BIN_WIDTH),
    weights=list(counts.values()),
    color="#4c72b0",
    edgecolor="white",
)
ax.set_xlabel("Number of attributes")
ax.set_ylabel("Number of samples")
ax.set_yscale("log")
ax.set_xlim(0, max_n + 1)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(HERE / "figure_s1g.pdf", bbox_inches="tight", transparent=True)
