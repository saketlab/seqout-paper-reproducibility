#!/usr/bin/env -S uv run --with matplotlib --script
import csv, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

HERE = pathlib.Path(__file__).resolve().parent
LAST_YEAR = 2026
PLATFORM = {"ILLUMINA": ("Illumina", "#3f6fb5"),
            "OXFORD_NANOPORE": ("Oxford Nanopore", "#d65f5f"),
            "PACBIO_SMRT": ("PacBio", "#6acc64"),
            "ION_TORRENT": ("Ion Torrent", "#956cb4"),
            "DNBSEQ": ("MGI/BGI DNBSEQ", "#ee854a"),
            "LS454": ("Roche 454", "#8c613c"),
            "ABI_SOLID": ("ABI SOLiD", "#dc7ec0"),
            "ELEMENT": ("Element", "#82c6e2"),
            "COMPLETE_GENOMICS": ("Complete Genomics", "#d5bb67"),
            "ULTIMA": ("Ultima", "#1a1a1a")}

rows = [(r["platform"], int(r["year"]), int(r["projects"]))
        for r in csv.DictReader((HERE / "growth_platform.csv").open())]

plt.rcParams.update({"font.family": "Arial", "text.color": "#1a1a1a", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(6.4, 3.8))
totals, handles = {}, {}
for g, (label, colour) in PLATFORM.items():
    per = {y: n for k, y, n in rows if k == g and y <= LAST_YEAR}
    x = list(range(min(per), max(per) + 1))
    y, t = [], 0
    for yr in x:
        t += per.get(yr, 0)
        y.append(t)
    totals[g] = t
    handles[g], = ax.plot(x, y, color=colour, lw=1.6, label=label)
    ax.plot(x, y, ls="none", marker="o", ms=3.4, color=colour)
ax.set_yscale("log")
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.xaxis.set_major_locator(matplotlib.ticker.MultipleLocator(5))
ax.xaxis.set_minor_locator(matplotlib.ticker.MultipleLocator(1))
ax.set_ylabel("Sequencing projects (cumulative)", fontsize=9.5)
ax.tick_params(labelsize=8.5, colors="#444")
ax.grid(axis="y", which="major", color="#eee", lw=0.6)
ax.grid(axis="x", which="both", color="#eee", lw=0.6)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.spines[["left", "bottom"]].set_color("#999")
order = sorted(handles, key=lambda g: -totals[g])
ax.legend([handles[g] for g in order], [handles[g].get_label() for g in order], fontsize=8,
          frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1), handlelength=2.0)
fig.savefig(HERE / "figure_s1c.pdf", bbox_inches="tight", transparent=True)
