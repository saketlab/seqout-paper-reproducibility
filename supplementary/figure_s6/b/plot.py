import csv
from collections import defaultdict
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np

HERE = Path(__file__).resolve().parent
TYPE_C = {"General": "#f46d43", "Scientific": "#abd9e9", "Biomedical": "#4575b4"}
MODELS = {
    "Alibaba-NLP/gte-Qwen2-7B-instruct": (3584, "General"),
    "ICT-TIME-and-Querit/BOOM_4B_v1": (2560, "General"),
    "Linq-AI-Research/Linq-Embed-Mistral": (4096, "General"),
    "Octen/Octen-Embedding-8B": (4096, "General"),
    "Qwen/Qwen3-Embedding-0.6B": (1024, "General"),
    "Qwen/Qwen3-Embedding-4B": (2560, "General"),
    "Qwen/Qwen3-Embedding-8B": (4096, "General"),
    "Salesforce/SFR-Embedding-Mistral": (4096, "General"),
    "codefuse-ai/F2LLM-v2-0.6B": (1024, "General"),
    "codefuse-ai/F2LLM-v2-1.7B": (2048, "General"),
    "codefuse-ai/F2LLM-v2-4B": (2560, "General"),
    "codefuse-ai/F2LLM-v2-8B": (4096, "General"),
    "codefuse-ai/F2LLM-v2-14B": (5120, "General"),
    "google/embeddinggemma-300m": (768, "General"),
    "intfloat/multilingual-e5-large-instruct": (1024, "General"),
    "jinaai/jina-embeddings-v5-text-nano": (768, "General"),
    "jinaai/jina-embeddings-v5-text-small": (1024, "General"),
    "microsoft/harrier-oss-v1-0.6b": (1024, "General"),
    "microsoft/harrier-oss-v1-270m": (640, "General"),
    "nvidia/llama-embed-nemotron-8b": (4096, "General"),
    "tencent/KaLM-Embedding-Gemma3-12B-2511": (3840, "General"),
    "malteos/scincl": (768, "Scientific"),
    "NeuML/pubmedbert-base-embeddings": (768, "Biomedical"),
    "abhinand/MedEmbed-large-v0.1": (1024, "Biomedical"),
    "emilyalsentzer/Bio_ClinicalBERT": (768, "Biomedical"),
    "kamalkraj/BioSimCSE-BioLinkBERT-BASE": (768, "Biomedical"),
    "medicalai/ClinicalBERT": (768, "Biomedical"),
    "microsoft/BiomedNLP-BiomedBERT-base-uncased-abstract-fulltext": (
        768,
        "Biomedical",
    ),
    "ncbi/MedCPT-Article-Encoder": (768, "Biomedical"),
    "thomas-sounack/BioClinical-ModernBERT-large": (1024, "Biomedical"),
}
CONDITIONS = {
    "juvenile_idiopathic_arthritis": "Juvenile idiopathic arthritis",
    "triple_negative_breast_carcinoma": "Triple-negative breast carcinoma",
    "down_syndrome": "Down syndrome",
    "bipolar_disorder": "Bipolar disorder",
    "parkinson_disease": "Parkinson's disease",
    "neuroblastoma": "Neuroblastoma",
}
RATIOS = ["1", "2", "5", "10", "100", "300", "all"]
N_TOP = 6


def load():
    auprc = {
        (r["model"], r["condition"], r["imbalance_ratio"]): float(r["auprc"])
        for r in csv.DictReader((HERE / "auprc.csv").open())
    }
    models = sorted({m for m, _, _ in auprc})
    ranks = defaultdict(list)
    for c in CONDITIONS:
        scores = [auprc[m, c, "all"] for m in models]
        for m, s in zip(models, scores):
            ranks[m].append(1 + sum(t > s for t in scores))
    median_rank = {m: float(np.median(ranks[m])) for m in models}
    median_auprc = {
        m: float(np.median([auprc[m, c, "all"] for c in CONDITIONS])) for m in models
    }
    order = sorted(models, key=lambda m: (median_rank[m], -median_auprc[m]))
    return auprc, order, median_rank


def size(d):
    return 40 + (d - 640) / (5120 - 640) * 260


def panel_b(fig, auprc, order):
    top = order[:N_TOP]
    colours = dict(zip(top, plt.cm.viridis(np.linspace(0.05, 0.85, N_TOP))))
    x = np.arange(len(RATIOS))
    leg_fig, grid_fig = fig.subfigures(2, 1, height_ratios=[0.07, 1])
    axes = grid_fig.subplots(2, 3, sharey=True)
    for ax, (c, title) in zip(axes.flat, CONDITIONS.items()):
        for m in order[N_TOP:]:
            ax.plot(x, [auprc[m, c, r] for r in RATIOS], color="#b0b0b0", linewidth=0.8)
        for m in reversed(top):
            ax.plot(
                x,
                [auprc[m, c, r] for r in RATIOS],
                color=colours[m],
                linewidth=1.8,
                label=m,
            )
        ax.set_title(title)
        ax.set_xticks(x, RATIOS)
        ax.set_ylim(0, 1.05)
        ax.spines[["top", "right"]].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("Imbalance ratio")
    for ax in axes[:, 0]:
        ax.set_ylabel("AUPRC")
    handles = [Line2D([], [], color=colours[m], linewidth=1.8, label=m) for m in top]
    leg_fig.legend(handles=handles, ncol=3, loc="center", frameon=False, fontsize=14)


plt.rcParams.update({"font.family": "Arial", "font.size": 16, "pdf.fonttype": 42})
auprc, order, median_rank = load()
fig = plt.figure(figsize=(16, 11.2), layout="constrained")
panel_b(fig, auprc, order)
fig.savefig(HERE / "figure_s6b.pdf", bbox_inches="tight", transparent=True)
