#!/usr/bin/env -S uv run --with matplotlib --with numpy --with scipy --with rapidfuzz --script
import pathlib, re, sys
import numpy as np
from rapidfuzz import fuzz, process
from scipy.cluster.hierarchy import dendrogram, fcluster, linkage
from scipy.spatial.distance import squareform
from scipy.stats import rankdata
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ATTRS = [
    "assay",
    "tissue",
    "sample_type",
    "development_stage",
    "disease",
    "treatment",
    "genetic_modification",
    "sex",
    "age",
    "cell_type",
    "cell_line",
    "strain",
    "phenotype",
    "ethnicity",
]
COLUMN = "disease"
TOP = 9
STREAMS = ["diagnosis", "tumors"]
SPAN, FS, CENTRE = 176.0, 7.5, 90.0
RINGS = (0.1, 0.2, 0.3, 0.4)
WRAPPER = re.compile(r"[\[\]]")

z = np.load(HERE / "schema_clusterability.npz", allow_pickle=True)
m = z["lab"] == ATTRS.index(COLUMN)
names, E = np.array(z["names"], dtype=object)[m], z["E"][m]
keep = np.array([not WRAPPER.search(s) for s in names])
names, E = list(names[keep]), E[keep]
n = len(names)

S = np.maximum(
    process.cdist(names, names, scorer=fuzz.ratio, workers=-1, dtype=np.uint8),
    process.cdist(
        names, names, scorer=fuzz.token_sort_ratio, workers=-1, dtype=np.uint8
    ),
).astype(np.float32)
Dlex, Dsem = 1.0 - S / 100.0, np.clip(1.0 - E @ E.T, 0, None)
for D in (Dlex, Dsem):
    np.fill_diagonal(D, 0.0)
npair = n * (n - 1) // 2
pct = lambda D: (rankdata(squareform(D, checks=False)) / npair).astype(np.float32)
d = np.minimum(pct(Dlex), pct(Dsem))
Z, D = linkage(d, method="average"), squareform(d)

flat = fcluster(Z, TOP, criterion="maxclust")
med = {}
for g in set(flat):
    idx = [i for i in range(n) if flat[i] == g]
    med[g] = names[idx[int(np.argmin(D[np.ix_(idx, idx)].mean(1)))]]
want = {g for g, name in med.items() if name in STREAMS}
keep = {i for i in range(n) if flat[i] in want}
sys.setrecursionlimit(10 * n)


def build(node):
    if node < n:
        return {"leaf": node, "h": 0.0} if node in keep else None
    a, b = int(Z[node - n, 0]), int(Z[node - n, 1])
    la, lb = build(a), build(b)
    if la and lb:
        return {"kids": (la, lb), "h": float(Z[node - n, 2])}
    return la or lb


root, leaves = build(2 * n - 2), []


def walk(t):
    if "leaf" in t:
        leaves.append(t)
    else:
        for c in t["kids"]:
            walk(c)


walk(root)
a0 = CENTRE - SPAN / 2
for i, t in enumerate(leaves):
    t["a"] = a0 + i * SPAN / (len(leaves) - 1)


def ang(t):
    if "leaf" not in t:
        t["a"] = 0.5 * (ang(t["kids"][0]) + ang(t["kids"][1]))
    return t["a"]


ang(root)
R, r0 = 1.0, 0.13
rad = lambda h: R - h / root["h"] * (R - r0)
xy = lambda r, t: (r * np.cos(np.deg2rad(t)), r * np.sin(np.deg2rad(t)))

plt.rcParams.update({"font.family": "Arial", "pdf.fonttype": 42})
fig, ax = plt.subplots(figsize=(10.6, 6.9))
fig.subplots_adjust(0.005, 0.005, 0.995, 0.995)
for h in RINGS:
    t = np.linspace(a0, a0 + SPAN, 300)
    ax.plot(*xy(rad(h), t), color="#9fbbe0", lw=0.6, ls=(0, (2, 3)), zorder=0)
    ax.text(
        *xy(rad(h), a0 - 5),
        f"{h:.1f}",
        ha="center",
        va="top",
        fontsize=6.5,
        color="#9a9a9a",
    )


def draw(t):
    if "leaf" in t:
        return
    rm = rad(t["h"])
    for c in t["kids"]:
        ax.plot(
            *xy(np.array([rad(c["h"]), rm]), c["a"]),
            color="#3f6fb5",
            lw=0.7,
            solid_capstyle="round",
            zorder=2,
        )
        draw(c)
    b0, b1 = t["kids"][0]["a"], t["kids"][1]["a"]
    ax.plot(
        *xy(rm, np.linspace(b0, b1, max(3, int(abs(b1 - b0) * 3)))),
        color="#3f6fb5",
        lw=0.7,
        zorder=2,
    )


draw(root)
for t in leaves:
    a = t["a"] % 360
    flip = 90 < a < 270
    ax.text(
        *xy(R + 0.014, a),
        names[t["leaf"]],
        fontsize=FS,
        rotation=a + 180 if flip else a,
        rotation_mode="anchor",
        ha="right" if flip else "left",
        va="center",
    )
ax.set_aspect("equal")
ax.set_xlim(-1.50, 1.50)
ax.set_ylim(-0.12, 1.50)
ax.axis("off")
fig.savefig(HERE / "figure_1g.pdf", bbox_inches="tight", transparent=True)
