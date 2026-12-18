#!/usr/bin/env -S uv run --with matplotlib --with numpy --with scipy --with cartopy --script
import csv, pathlib
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize
from scipy.ndimage import gaussian_filter
import cartopy.crs as ccrs
import cartopy.feature as cfeature

HERE = pathlib.Path(__file__).resolve().parent
THEME = "#3f6fb5"
RES = 0.25
SIGMA = 6
LEVELS = 12
MAX_ALPHA = 0.7
DECADES = 4
ARCHIVE_CENTRES = {"geo", "ebi", "arrayexpress"}

locs = [
    r
    for r in csv.DictReader((HERE / "human_project_locations.csv").open())
    if r["center_name"].strip().lower() not in ARCHIVE_CENTRES
]
lng = np.array([float(r["lng"]) for r in locs])
lat = np.array([float(r["lat"]) for r in locs])
w = np.array([float(r["n_projects"]) for r in locs])

xe = np.arange(-180, 180 + RES, RES)
ye = np.arange(-90, 90 + RES, RES)
H, _, _ = np.histogram2d(lng, lat, bins=[xe, ye], weights=w)
S = gaussian_filter(H.T, SIGMA, mode=["nearest", "wrap"])
Z = np.log10(np.where(S > 0, S, np.nan))
floor = np.nanmax(Z) - DECADES
Z = np.ma.masked_invalid(np.where(Z >= floor, Z, np.nan))
xc, yc = (xe[:-1] + xe[1:]) / 2, (ye[:-1] + ye[1:]) / 2

cmap = LinearSegmentedColormap.from_list("seqout", ["#c9d8ee", "#86a5d4", THEME])
levels = np.linspace(floor, Z.max(), LEVELS + 1)

plt.rcParams.update({"font.family": "Arial", "font.size": 8, "pdf.fonttype": 42})
fig = plt.figure(figsize=(7.2, 3.8))
ax = fig.add_subplot(projection=ccrs.PlateCarree())
ax.set_global()
ax.add_feature(cfeature.LAND, facecolor="#f4f4f2", edgecolor="none", zorder=0)
ax.add_feature(cfeature.COASTLINE, linewidth=0.3, edgecolor="#9a9a9a", zorder=3)
ax.add_feature(cfeature.BORDERS, linewidth=0.2, edgecolor="#bdbdbd", zorder=3)
t = ((Z - floor) / (Z.max() - floor)).filled(0)
rgba = cmap(t)
rgba[..., 3] = MAX_ALPHA * np.sqrt(t)
ax.imshow(
    rgba,
    origin="lower",
    extent=[-180, 180, -90, 90],
    interpolation="bilinear",
    transform=ccrs.PlateCarree(),
    zorder=1,
)
ax.contour(
    xc,
    yc,
    Z,
    levels=levels,
    colors=THEME,
    linewidths=0.2,
    alpha=0.3,
    negative_linestyles="solid",
    transform=ccrs.PlateCarree(),
    zorder=2,
)
ax.spines["geo"].set_linewidth(0.4)
ax.spines["geo"].set_edgecolor("#9a9a9a")
cax = ax.inset_axes([0.8, 0.05, 0.18, 0.025])
cb = fig.colorbar(
    ScalarMappable(Normalize(floor, Z.max()), cmap),
    cax=cax,
    orientation="horizontal",
    alpha=MAX_ALPHA,
)
cb.set_ticks([floor, Z.max()], labels=["Low", "High"])
cb.ax.tick_params(length=0, labelsize=7)
cb.outline.set_linewidth(0.4)
fig.savefig(HERE / "figure_s4.pdf", bbox_inches="tight", transparent=True)
