#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = pathlib.Path(__file__).resolve().parent
ORDER = ["geo", "sra", "arrayexpress", "ena", "gsa", "dra", "gea"]
LABEL = {
    "geo": "GEO",
    "sra": "SRA",
    "arrayexpress": "ArrayExpress",
    "ena": "ENA",
    "gsa": "GSA",
    "dra": "DRA",
    "gea": "GEA",
}
COLOR = {
    "geo": "#0090ff",
    "sra": "#d65f5f",
    "ena": "#6acc64",
    "arrayexpress": "#956cb4",
    "gsa": "#8c613c",
    "dra": "#82c6e2",
    "gea": "#ee854a",
}
DASH = {"ena": (3, 2), "gsa": (6, 3), "gea": (6, 3)}

per_year = {db: {} for db in ORDER}
for r in csv.DictReader((HERE / "projects_per_month.csv").open()):
    yr = int(r["month"][:4])
    per_year[r["archive"]][yr] = per_year[r["archive"]].get(yr, 0) + int(r["projects"])

plt.rcParams.update(
    {"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42}
)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
for db in ORDER:
    x = list(range(min(per_year[db]), max(per_year[db]) + 1))
    y, total = [], 0
    for yr in x:
        total += per_year[db].get(yr, 0)
        y.append(total)
    (line,) = ax.plot(x, y, color=COLOR[db], lw=1.6, label=LABEL[db])
    if db in DASH:
        line.set_dashes(DASH[db])
    ax.plot(x, y, ls="none", marker="o", ms=3.4, color=COLOR[db])
ax.set_yscale("log")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5))
ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(1))
ax.set_ylabel("Projects (cumulative)", fontsize=9.5)
ax.tick_params(labelsize=8.5, colors="#444")
ax.grid(axis="y", which="major", color="#eee", lw=0.6)
ax.grid(axis="x", which="both", color="#eee", lw=0.6)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#999")
ax.legend(fontsize=8, frameon=False, loc="upper left", handlelength=2.4)
fig.savefig(HERE / "figure_s1a.pdf", bbox_inches="tight", transparent=True)
