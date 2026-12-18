#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
LABEL = {
    "short_day_month": "short\ndate",
    "numeric_mdy": "slash\ndate",
    "sci_notation": "scientific\nnotation",
    "short_mdy2digit": "2-digit year",
    "iso_date": "ISO Date",
}

with open(HERE / "specimen_examples.csv") as fh:
    rows = [r for r in csv.DictReader(fh) if int(r["n_hits"]) > 0]
rows.sort(key=lambda r: -int(r["n_hits"]))

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.0, 2.8))
x = range(len(rows))
n = [int(r["n_hits"]) for r in rows]
ax.bar(x, n, color="#3f6fb5", width=0.7)
for i, r in enumerate(rows):
    ax.text(i, n[i] * 1.12, r["example_value"], ha="center", va="bottom", fontsize=6)
ax.set_yscale("log")
ax.set_ylim(1, max(n) * 3)
ax.set_yticks([1, 100, 10000])
ax.set_yticklabels(["1", "100", "10,000"])
ax.set_xticks(list(x))
ax.set_xticklabels([LABEL[r["subtype"]] for r in rows], fontsize=6)
ax.set_ylabel("Number of occurrences (log scale)", fontsize=7)
ax.tick_params(axis="y", labelsize=6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.savefig(HERE / "figure_1h.pdf", bbox_inches="tight", transparent=True)
