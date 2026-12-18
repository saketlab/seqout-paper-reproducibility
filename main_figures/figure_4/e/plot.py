#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
NAMES = {
    "assay": "Assay",
    "tissue": "Tissue",
    "sample_type": "Sample Type",
    "disease": "Disease",
    "development_stage": "Development stage",
    "treatment": "Treatment",
    "genetic_modification": "Genetic modification",
    "cell_type": "Cell type",
    "cell_line": "Cell line",
    "sex": "Sex",
    "age": "Age",
    "strain": "Strain",
    "phenotype": "Phenotype",
    "ethnicity": "Ethnicity",
}
STATES = [
    ("author", "Author stated", "#4472c4"),
    ("inferred", "LLM inferred", "#f3c78b"),
    ("unresolved", "Unresolved", "#e6e6e6"),
]

d = {}
for r in csv.DictReader((HERE / "value_provenance.csv").open()):
    d[r["attribute"]] = {
        "author": int(r["author"]) + int(r["overridden"]),
        "inferred": int(r["inferred"]),
        "unresolved": int(r["unresolved"]),
    }
order = sorted(d, key=lambda a: -d[a]["author"])
total = sum(d[order[0]].values())

plt.rcParams.update({"font.family": "Arial", "font.size": 9, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(6.6, 4.4))
y = np.arange(len(order))
left = np.zeros(len(order))
for key, label, colour in STATES:
    w = np.array([100 * d[a][key] / total for a in order])
    ax.barh(
        y,
        w,
        left=left,
        height=0.74,
        color=colour,
        edgecolor="white",
        linewidth=0.6,
        label=label,
    )
    left += w
ax.set_yticks(y, [NAMES[a] for a in order], fontsize=6.8)
ax.invert_yaxis()
ax.set_xlim(0, 100)
ax.set_xlabel("% of all harmonised samples", fontsize=8.5)
ax.tick_params(labelsize=6.5, colors="#333")
ax.tick_params(axis="y", length=0)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.legend(
    loc="lower center",
    bbox_to_anchor=(0.5, 1.0),
    ncol=3,
    fontsize=6.2,
    frameon=False,
    handlelength=1.1,
    handletextpad=0.4,
    columnspacing=1.2,
)
fig.savefig(HERE / "figure_4e.pdf", bbox_inches="tight", transparent=True)
