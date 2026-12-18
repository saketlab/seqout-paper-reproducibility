#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
from collections import defaultdict
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
SHORT = {
    "abhinand/MedEmbed-large-v0.1": "medembed-large",
    "abhinand/MedEmbed-base-v0.1": "medembed-base",
    "FremyCompany/BioLORD-2023": "biolord",
    "FremyCompany/BioLORD-2023-C": "biolord-c",
    "cambridgeltl/SapBERT-from-PubMedBERT-fulltext": "sapbert",
    "NeuML/pubmedbert-base-embeddings": "pubmedbert",
    "BAAI/bge-large-en-v1.5": "bge-large",
    "sentence-transformers/all-MiniLM-L12-v2": "minilm",
}

hits = defaultdict(list)
for r in csv.DictReader((HERE / "column_assignments.csv").open()):
    hits[r["model"]].append(r["hit"] == "True")
rows = sorted(
    ((SHORT[m], sum(h) / len(h)) for m, h in hits.items()), key=lambda r: r[1]
)
names, acc = zip(*rows)

plt.rcParams.update(
    {
        "font.family": "Arial",
        "font.size": 20,
        "xtick.labelsize": 18,
        "ytick.labelsize": 18,
        "pdf.fonttype": 42,
    }
)
fig, ax = plt.subplots(figsize=(9, 6))
bars = ax.barh(names, acc, color="#4472c4", height=0.7)
ax.bar_label(bars, labels=[f"{v:.0%}" for v in acc], padding=4, fontsize=16)
ax.set_xlim(0, 0.7)
ax.set_xlabel("Top-1 accuracy", labelpad=12)
ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
ax.grid(axis="x", color="#d9d9d9")
ax.set_axisbelow(True)
ax.tick_params(length=0)
for s in ax.spines.values():
    s.set_color("#d9d9d9")
fig.savefig(HERE / "figure_4d.pdf", bbox_inches="tight", transparent=True)
