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


def panel_a(fig, order, median_rank):
    ax = fig.subplots()
    y = np.arange(len(order))[::-1]
    ax.scatter(
        [median_rank[m] for m in order],
        y,
        s=[size(MODELS[m][0]) for m in order],
        c=[TYPE_C[MODELS[m][1]] for m in order],
        linewidths=0,
        zorder=3,
    )
    ax.set_yticks(y, order, fontsize=17)
    ax.tick_params(axis="x", labelsize=17)
    ax.tick_params(length=0)
    ax.set_xlabel("Median rank (lower is better)", fontsize=17)
    ax.set_xlim(1, 31)
    ax.set_ylim(-0.5, len(order) - 0.5)
    ax.grid(color="#cccccc", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#cccccc")
    type_h = [
        Line2D([], [], marker="o", ls="", color=c, markersize=6, label=t)
        for t, c in TYPE_C.items()
    ]
    leg = ax.legend(
        handles=type_h,
        title="Data source type",
        loc="upper left",
        bbox_to_anchor=(1.02, 0.93),
        frameon=False,
        alignment="left",
        fontsize=16,
        title_fontsize=16,
    )
    ax.add_artist(leg)
    dims = sorted({MODELS[m][0] for m in order})
    size_h = [
        Line2D(
            [],
            [],
            marker="o",
            ls="",
            color="grey",
            markersize=size(d) ** 0.5,
            label=str(d),
        )
        for d in dims
    ]
    ax.legend(
        handles=size_h,
        title="Embedding size",
        loc="upper left",
        bbox_to_anchor=(1.02, 0.75),
        frameon=False,
        alignment="left",
        fontsize=16,
        title_fontsize=16,
        labelspacing=0.55,
    )


plt.rcParams.update({"font.family": "Arial", "font.size": 16, "pdf.fonttype": 42})
auprc, order, median_rank = load()
fig = plt.figure(figsize=(16, 12.8), layout="constrained")
panel_a(fig, order, median_rank)
fig.savefig(HERE / "figure_s6a.pdf", bbox_inches="tight", transparent=True)
