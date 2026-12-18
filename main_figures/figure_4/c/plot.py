#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
EMBEDDINGS = {
    "BAAI/bge-large-en-v1.5": "bge-large",
    "FremyCompany/BioLORD-2023": "biolord",
    "FremyCompany/BioLORD-2023-C": "biolord-c",
    "abhinand/MedEmbed-base-v0.1": "medembed-\nbase",
    "abhinand/MedEmbed-large-v0.1": "medembed-\nlarge",
    "sentence-transformers/all-MiniLM-L12-v2": "minilm",
    "NeuML/pubmedbert-base-embeddings": "pubmed-\nbert",
    "cambridgeltl/SapBERT-from-PubMedBERT-fulltext": "sapbert",
}
LLMS = {
    "glm4:9b": "glm4",
    "llama3-groq-tool-use:8b": "groq-tool",
    "hermes3:8b": "hermes3",
    "llama3.1:8b": "llama31",
    "nemotron-3-nano:4b": "nemotron-nano",
    "phi4-mini": "phi4mini",
    "qwen2.5:7b": "qwen25",
    "rnj-1": "rnj1",
}

f1 = {
    (r["llm"], r["embedding"]): float(r["macro_f1"])
    for r in csv.DictReader((HERE / "macro_f1.csv").open())
}
llms = sorted(LLMS, key=lambda l: -np.median([f1[l, e] for e in EMBEDDINGS]))
m = np.array([[f1[l, e] for e in EMBEDDINGS] for l in llms])

plt.rcParams.update({"font.family": "Arial", "font.size": 12, "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(8, 8))
im = ax.imshow(m, cmap="Spectral_r", vmin=m.min(), vmax=m.max(), aspect="auto")
for (r, c), v in np.ndenumerate(m):
    ax.text(c, r, f"{v:.3f}", ha="center", va="center", fontsize=8, color="#1a1a1a")
ax.xaxis.tick_top()
ax.set_xticks(range(len(EMBEDDINGS)), EMBEDDINGS.values(), fontsize=9)
ax.set_yticks(range(len(llms)), [LLMS[l] for l in llms])
ax.set_xticks(np.arange(m.shape[1] + 1) - 0.5, minor=True)
ax.set_yticks(np.arange(m.shape[0] + 1) - 0.5, minor=True)
ax.grid(which="minor", color="white", linewidth=0.5)
ax.tick_params(which="both", length=0)
for s in ax.spines.values():
    s.set_visible(False)
cax = fig.add_axes([0.95, 0.2, 0.18, 0.025])
cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[m.min(), m.max()])
cb.ax.set_xticklabels([f"{m.min():.3f}", f"{m.max():.3f}"])
cb.set_label("Macro F1")
fig.savefig(HERE / "figure_4c.pdf", bbox_inches="tight", transparent=True)
