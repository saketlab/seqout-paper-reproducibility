#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

HERE = pathlib.Path(__file__).resolve().parent
BLUE, OFF, BAND = "#3f6fb5", "#d6d6d6", "#f2f2f2"
TOP = 15

combos, sizes = [], {}
with open(HERE / "project_overlap.csv") as fh:
    for row in csv.reader(fh):
        if len(row) == 3 and row[2] == "yes":
            combos.append((row[0].split(" + "), int(row[1])))
        elif len(row) == 3 and row[0] not in ("archives", "archive") and row[1]:
            sizes[row[0]] = int(row[1])
order = sorted(sizes, key=lambda d: -sizes[d])
combos = sorted(combos, key=lambda c: -c[1])[:TOP]

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
nrow, ncol = len(order), len(combos)
fig = plt.figure(figsize=(5.2, 3.0))
gs = fig.add_gridspec(
    2,
    2,
    width_ratios=[1.3, ncol * 0.62],
    height_ratios=[2.6, nrow * 0.34],
    wspace=0.22,
    hspace=0.05,
)

ax = fig.add_subplot(gs[0, 1])
ax.bar(range(ncol), [n for _, n in combos], color=BLUE, width=0.62)
ax.set_yscale("log")
ax.set_ylim(1, 10**6.2)
ax.yaxis.set_major_locator(mt.LogLocator(numticks=8))
ax.yaxis.set_minor_formatter(mt.NullFormatter())
ax.set_ylabel("Projects (log scale)", fontsize=6)
ax.tick_params(axis="y", labelsize=5.5)
ax.set_xlim(-0.6, ncol - 0.4)
ax.set_xticks([])
for s in ("top", "right", "bottom"):
    ax.spines[s].set_visible(False)

axl = fig.add_subplot(gs[1, 0])
axl.barh(range(nrow), [sizes[d] for d in order], color=BLUE, height=0.55)
axl.set_xscale("log")
axl.set_xlim(max(sizes.values()) * 2, 1)
axl.set_yticks(range(nrow))
axl.set_yticklabels(order, fontsize=6)
axl.yaxis.tick_right()
axl.tick_params(axis="y", length=0, pad=4)
axl.set_ylim(nrow - 0.5, -0.5)
axl.set_xlabel("Projects held (log scale)", fontsize=5.5)
axl.xaxis.set_major_locator(mt.FixedLocator([1e6, 1e4, 1e2, 1]))
axl.xaxis.set_major_formatter(mt.FixedFormatter(["1M", "10K", "100", "1"]))
axl.xaxis.set_minor_formatter(mt.NullFormatter())
axl.tick_params(axis="x", labelsize=5)
for s in ("top", "right", "left"):
    axl.spines[s].set_visible(False)

axm = fig.add_subplot(gs[1, 1], sharey=axl)
for r in range(0, nrow, 2):
    axm.axhspan(r - 0.5, r + 0.5, color=BAND, zorder=0)
for i, (dbs, _) in enumerate(combos):
    on = [order.index(d) for d in dbs if d in order]
    axm.scatter([i] * nrow, range(nrow), s=12, color=OFF, zorder=1, lw=0)
    if len(on) > 1:
        axm.plot([i, i], [min(on), max(on)], color=BLUE, lw=1.2, zorder=2)
    axm.scatter([i] * len(on), on, s=14, color=BLUE, zorder=3, lw=0)
axm.set_xlim(-0.6, ncol - 0.4)
axm.set_xticks([])
axm.tick_params(axis="y", left=False, labelleft=False)
for s in ("top", "right", "bottom", "left"):
    axm.spines[s].set_visible(False)

fig.savefig(HERE / "figure_1a.pdf", bbox_inches="tight", transparent=True)
