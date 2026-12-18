#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = pathlib.Path(__file__).resolve().parent
TOP = 15
rows = sorted(
    (
        (r["organism"], int(r["samples"]))
        for r in csv.DictReader((HERE / "harmonised_organisms.csv").open())
    ),
    key=lambda r: -r[1],
)
top, rest = rows[:TOP], rows[TOP:]
bars = top + [(f"{len(rest):,} other organisms", sum(n for _, n in rest))]

plt.rcParams.update(
    {"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42}
)
fig, ax = plt.subplots(figsize=(6.6, 5.4))
y = range(len(bars))[::-1]
ax.barh(
    list(y),
    [n for _, n in bars],
    height=0.66,
    color=["#3f6fb5"] * len(top) + ["#b8b8b8"],
)
for yi, (_, n) in zip(y, bars):
    ax.text(n + 8e4, yi, f"{n:,}", va="center", fontsize=8, color="#333")
ax.set_yticks(list(y), [o for o, _ in bars], fontsize=9)
for lab in ax.get_yticklabels()[:TOP]:
    lab.set_fontstyle("italic")
ax.set_xlim(0, 1e7)
ax.xaxis.set_major_formatter(
    matplotlib.ticker.FuncFormatter(lambda v, _: f"{v / 1e6:g}M" if v else "0")
)
ax.tick_params(axis="x", labelsize=8.5, colors="#555")
ax.tick_params(axis="y", length=0)
ax.set_xlabel("Harmonised samples", fontsize=9)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.spines["bottom"].set_color("#999")
fig.savefig(HERE / "figure_s3b.pdf", bbox_inches="tight", transparent=True)
