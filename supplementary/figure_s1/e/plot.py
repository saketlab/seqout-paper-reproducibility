#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
BLUE = "#3f6fb5"
LABEL = {"development_stage": "dev. stage", "genetic_modification": "genetic mod."}

rows = list(csv.DictReader((HERE / "attribute_routes.csv").open()))
for r in rows:
    r["emb"] = int(r["embedding_capture"]) - int(r["also_fuzz_reachable"])
    r["both"] = int(r["also_fuzz_reachable"])
    r["fz"] = int(r["fuzz_only"])
rows.sort(key=lambda r: r["emb"] + r["both"] + r["fz"])

plt.rcParams.update(
    {"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42}
)
fig, ax = plt.subplots(figsize=(3.4, 2.7))
for i, r in enumerate(rows):
    ax.barh(i, r["emb"], color=BLUE, height=0.7)
    ax.barh(
        i, r["both"], left=r["emb"], color=BLUE, edgecolor="black", lw=0.8, height=0.7
    )
    ax.barh(
        i,
        r["fz"],
        left=r["emb"] + r["both"],
        color="white",
        edgecolor="black",
        lw=0.8,
        height=0.7,
    )
    total = r["emb"] + r["both"] + r["fz"]
    ax.text(total + 4, i, str(total), va="center", fontsize=7, color="#444")
ax.set_yticks(
    range(len(rows)),
    [LABEL.get(r["attribute"], r["attribute"].replace("_", " ")) for r in rows],
    fontsize=8,
)
ax.tick_params(axis="y", length=0)
ax.tick_params(labelsize=8, colors="#444")
ax.set_xlabel("Distinct field names", fontsize=9)
key = [
    plt.Rectangle((0, 0), 1, 1, fc="#b8bcc4"),
    plt.Rectangle((0, 0), 1, 1, fc="#b8bcc4", ec="black", lw=0.8),
    plt.Rectangle((0, 0), 1, 1, fc="white", ec="black", lw=0.8),
]
ax.legend(
    key,
    ["embedding only", "both", "fuzzy only"],
    fontsize=7,
    frameon=False,
    loc="lower right",
    handlelength=1.2,
)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#999")
fig.savefig(HERE / "figure_s1e.pdf", bbox_inches="tight", transparent=True)
