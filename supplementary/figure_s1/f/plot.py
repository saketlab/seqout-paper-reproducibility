#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
rows = [
    (r["name"], int(r["samples"]))
    for r in csv.DictReader((HERE / "field_name_frequency.csv").open())
    if r["name"].strip()
][:10]

plt.rcParams.update(
    {"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42}
)
fig, ax = plt.subplots(figsize=(3.4, 0.6 + 0.153 * len(rows)))
y = range(len(rows))
ax.barh(list(y), [v / 1e6 for _, v in rows], color="#3f6fb5", height=0.7)
for i, (_, v) in zip(y, rows):
    ax.text(v / 1e6 + 0.15, i, f"{v / 1e6:.1f}M", va="center", fontsize=7, color="#444")
ax.set_yticks(list(y), [nm for nm, _ in rows], fontsize=7.5, family="monospace")
ax.invert_yaxis()
ax.tick_params(axis="y", length=0)
ax.tick_params(labelsize=8, colors="#444")
ax.set_xlim(0, rows[0][1] / 1e6 * 1.15)
ax.set_xlabel("Samples (millions)", fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#999")
fig.savefig(HERE / "figure_s1f.pdf", bbox_inches="tight", transparent=True)
