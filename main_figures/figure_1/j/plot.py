#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent

with open(HERE / "species.csv") as fh:
    rows = sorted(csv.DictReader(fh), key=lambda r: -int(r["n_studies_affected"]))[:10]

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.0, 2.8))
ax.barh(
    range(len(rows)),
    [int(r["n_studies_affected"]) for r in rows],
    color="#3f6fb5",
    height=0.65,
)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r["species"] for r in rows], fontsize=6, style="italic")
ax.invert_yaxis()
ax.set_xscale("log")
ax.set_xlim(1, 20000)
ax.set_xticks([1, 100, 10000])
ax.set_xticklabels(["1", "100", "10,000"])
ax.set_xlabel("Datasets (log scale)", fontsize=7)
ax.tick_params(axis="x", labelsize=6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.savefig(HERE / "figure_1j.pdf", bbox_inches="tight", transparent=True)
