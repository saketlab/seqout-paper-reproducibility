#!/usr/bin/env -S uv run --with numpy --with scipy --with scikit-learn --with rapidfuzz --script
import csv, pathlib
import numpy as np
from rapidfuzz import fuzz, process
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.spatial.distance import squareform
from scipy.stats import rankdata
from sklearn.metrics import normalized_mutual_info_score as nmi
from sklearn.metrics import adjusted_mutual_info_score as ami

HERE = pathlib.Path(__file__).resolve().parent
KS = sorted(set(list(range(2, 61)) + list(range(60, 401, 10))))


def pct(D):
    v = squareform(D, checks=False)
    return squareform((rankdata(v) / len(v)).astype(np.float32))


def cut(D):
    Z = linkage(squareform(D, checks=False), method="average")
    return {k: fcluster(Z, k, criterion="maxclust") for k in KS}


z = np.load(HERE / "schema_clusterability.npz", allow_pickle=True)
names, lab, E = list(z["names"]), z["lab"], z["E"]
S = np.maximum(
    process.cdist(names, names, scorer=fuzz.ratio, workers=-1, dtype=np.uint8),
    process.cdist(
        names, names, scorer=fuzz.token_sort_ratio, workers=-1, dtype=np.uint8
    ),
).astype(np.float32)
Dlex = 1.0 - S / 100.0
Dsem = np.clip(1.0 - E @ E.T, 0, None)
for D in (Dlex, Dsem):
    np.fill_diagonal(D, 0.0)
Dcom = np.minimum(pct(Dlex), pct(Dsem))
cl = {"lexical": cut(Dlex), "semantic": cut(Dsem), "combined": cut(Dcom)}

with open(HERE / "schema_clusterability_curves.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["k"] + [f"{m}_{s}" for s in cl for m in ("nmi", "ami")])
    for k in KS:
        w.writerow([k] + [f"{f(lab, cl[s][k]):.4f}" for s in cl for f in (nmi, ami)])
