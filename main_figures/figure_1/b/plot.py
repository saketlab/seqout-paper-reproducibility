#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
BLUE, TRACK = "#3f6fb5", "#f0f0f0"

with open(HERE / "publication_links.csv") as fh:
    rows = [
        (r["archive"], 100 * int(r["linked_in_archive"]) / int(r["records"]))
        for r in csv.DictReader(fh)
    ]
rows.sort(key=lambda r: -r[1])

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig = plt.figure(figsize=(261.75 / 72, 142.5 / 72))
ax = fig.add_axes([0.115, 0.16, 0.875, 0.78])
for x, (name, pct) in enumerate(rows):
    ax.bar(x, 100, color=TRACK, width=0.66, zorder=0)
    ax.bar(x, pct, color=BLUE, width=0.66, zorder=1)
    ax.text(
        x,
        pct + 1.5,
        f"{pct:.1f}%",
        ha="center",
        va="bottom",
        fontsize=4.2,
        color="#333",
    )
ax.set_xticks(range(len(rows)))
ax.set_xticklabels([r[0] for r in rows], fontsize=4.45)
ax.tick_params(axis="x", length=0, pad=2)
ax.set_ylim(0, 100)
ax.set_yticks([0, 25, 50, 75, 100])
ax.set_yticklabels(["0", "25%", "50%", "75%", "100%"], fontsize=4.2, color="#555")
ax.tick_params(axis="y", length=1.5, width=0.4, colors="#555")
ax.set_ylabel("Projects with a link to literature", fontsize=4.45)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
for s in ("left", "bottom"):
    ax.spines[s].set_linewidth(0.4)
ax.spines["left"].set_color("#999")
ax.spines["bottom"].set_color("#999")
fig.savefig(HERE / "figure_1b.pdf", transparent=True)
