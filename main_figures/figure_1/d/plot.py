#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
GREY, EDGE = "#b8bcc4", "#000000"

with open(HERE / "typo_cluster_points.csv") as fh:
    rows = list(csv.DictReader(fh))
x0, x1, y0, y1 = (float(rows[0][k]) for k in ("x0", "x1", "y0", "y1"))
W = np.array([(float(r["x"]), float(r["y"])) for r in rows if r["kind"] == "window"])
typo = [r for r in rows if r["kind"] == "typo"]
P = np.array([(float(r["x"]), float(r["y"])) for r in typo])
names = [r["name"] for r in typo]
cx, cy = P[:, 0].mean(), P[:, 1].mean()
R = max(np.ptp(P[:, 0]), np.ptp(P[:, 1])) * 1.35

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(4.6, 4.6))
ax.scatter(
    W[:, 0], W[:, 1], s=9, c=GREY, linewidths=0, alpha=0.75, rasterized=True, zorder=1
)
ax.scatter(
    P[:, 0],
    P[:, 1],
    s=30,
    facecolors="none",
    edgecolors=EDGE,
    linewidths=0.8,
    rasterized=True,
    zorder=3,
)
order = sorted(range(len(P)), key=lambda k: np.arctan2(P[k, 1] - cy, P[k, 0] - cx))
step = 2 * np.pi / len(order)
a0 = np.arctan2(P[order[0], 1] - cy, P[order[0], 0] - cx)
for slot, k in enumerate(order):
    ang = a0 + slot * step
    lx, ly = cx + R * np.cos(ang), cy + R * np.sin(ang)
    ax.annotate(
        names[k],
        xy=(P[k, 0], P[k, 1]),
        xytext=(lx, ly),
        fontsize=7,
        family="monospace",
        ha="left" if lx >= cx else "right",
        va="center",
        arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.6, shrinkA=1, shrinkB=3),
    )
ax.set_xlim(x0, x1)
ax.set_ylim(y0, y1)
ax.set_xticks([])
ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_color("#dddddd")
fig.subplots_adjust(0, 0, 1, 1)
fig.savefig(
    HERE / "figure_1d.pdf",
    dpi=800,
    bbox_inches="tight",
    pad_inches=0.01,
    transparent=True,
)
