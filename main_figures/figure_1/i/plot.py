#!/usr/bin/env -S uv run --with matplotlib --with numpy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

HERE = pathlib.Path(__file__).resolve().parent
BLUE = "#3f6fb5"

with open(HERE / "year_rate.csv") as fh:
    rows = list(csv.DictReader(fh))
y = np.array([int(r["year"]) for r in rows])
p = np.array([float(r["pct_affected"]) for r in rows])

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(3.0, 2.8))
grad = LinearSegmentedColormap.from_list("g", ["#ffffff", "#9fbbe0"])
img = ax.imshow(
    np.linspace(0, 1, 256).reshape(-1, 1),
    cmap=grad,
    aspect="auto",
    extent=(y.min(), y.max(), 0, p.max()),
    origin="lower",
    zorder=0,
)
poly = ax.fill_between(y, 0, p, color="none")
img.set_clip_path(poly.get_paths()[0], transform=ax.transData)
ax.plot(y, p, color=BLUE, lw=1.4, zorder=2)
ax.set_xlim(y.min() - 0.5, y.max() + 0.5)
ax.set_ylim(0, p.max() * 1.08)
ax.set_xticks([2005, 2010, 2015, 2020, 2025])
ax.set_ylabel("% of a year's datasets", fontsize=7)
ax.tick_params(labelsize=6)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.savefig(HERE / "figure_1i.pdf", bbox_inches="tight", transparent=True)
