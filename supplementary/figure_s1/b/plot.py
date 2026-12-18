#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = pathlib.Path(__file__).resolve().parent
LAST_YEAR = 2026
ORGS = [
    "Homo sapiens",
    "Mus musculus",
    "Macaca mulatta",
    "Danio rerio",
    "Drosophila melanogaster",
    "Sus scrofa",
    "Callithrix jacchus",
    "Arabidopsis thaliana",
    "Bos taurus",
    "Rattus norvegicus",
]
COLOR = dict(zip(ORGS, plt.get_cmap("tab10").colors))

rows = [
    (r["organism"], int(r["year"]) if r["year"] else None, int(r["projects"]))
    for r in csv.DictReader((HERE / "growth_organism_projects.csv").open())
]

plt.rcParams.update(
    {"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42}
)
fig, ax = plt.subplots(figsize=(6.4, 3.8))
totals = {}
for o in ORGS:
    per = {y: n for org, y, n in rows if org == o and y is not None and y <= LAST_YEAR}
    x = list(range(min(per), max(per) + 1))
    y, t = [], 0
    for yr in x:
        t += per.get(yr, 0)
        y.append(t)
    totals[o] = t
    g, s = o.split()
    ax.plot(x, y, color=COLOR[o], lw=1.6, label=f"{g[0]}. {s}")
    ax.plot(x, y, ls="none", marker="o", ms=3.4, color=COLOR[o])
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
h, l = ax.get_legend_handles_labels()
order = sorted(range(len(ORGS)), key=lambda i: -totals[ORGS[i]])
leg = ax.legend(
    [h[i] for i in order],
    [l[i] for i in order],
    fontsize=8,
    frameon=False,
    loc="upper left",
    bbox_to_anchor=(1.01, 1),
    handlelength=2.0,
)
for t in leg.get_texts():
    t.set_fontstyle("italic")
fig.savefig(HERE / "figure_s1b.pdf", bbox_inches="tight", transparent=True)
