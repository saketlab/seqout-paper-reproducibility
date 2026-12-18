#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

HERE = pathlib.Path(__file__).resolve().parent
rows = [
    (r["archive"], int(r["recovered"]))
    for r in csv.DictReader((HERE / "publication_recovered.csv").open())
]
rows = sorted((r for r in rows if r[1]), key=lambda r: -r[1])

plt.rcParams.update(
    {"font.family": "Arial", "pdf.fonttype": 42, "axes.edgecolor": "#999"}
)
fig = plt.figure(figsize=(270.75 / 72, 175.5 / 72))
ax = fig.add_axes([0.16, 0.17, 0.82, 0.78])
for x, (name, v) in enumerate(rows):
    ax.bar(x, v, color="#3f6fb5", width=0.62, zorder=3)
    ax.text(x, v + 400, f"{v:,}", ha="center", va="bottom", fontsize=5.5, color="#333")
ax.set_xticks(range(len(rows)), [r[0] for r in rows], fontsize=6)
ax.tick_params(axis="x", length=0, pad=3)
ax.set_ylim(0, rows[0][1] * 1.12)
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{int(v):,}"))
ax.tick_params(axis="y", labelsize=5.5, colors="#555", length=2, width=0.5)
ax.set_ylabel("Missing literature added", fontsize=6)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_linewidth(0.5)
fig.savefig(HERE / "figure_s3a.pdf", transparent=True)
