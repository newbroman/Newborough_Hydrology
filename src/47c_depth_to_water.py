"""
47c_depth_to_water.py - Depth to the water table at its wettest and driest, on LiDAR heights
============================================================================================

A pipeline step of its own (CLAUDE.md section 1), beside the Sentinel wet-area steps (45 to 47), so that satellite pictures can be set
against the depth to water cell for cell. Martin, NRG coordinator thread, 2026-12-31: 07:30 UTC "the wettest and driest water tables, but
with the well levels based on the LIDAR D and not the DGPS readings"; 07:35 UTC "These two maps need saving for the Sentinel LiDAR data
analysis, and so need to be included as a pipeline step somewhere near script 47."

METHOD
  Wettest and driest: Script 01b's states, the averages of the wettest and driest tenth of months (config.SLACK_FLOW_STATE_DECILE).
  Levels: at every well the DEM's height at the well plus the mean reading of the state, in place of the surveyed ground plus the reading,
  so that the ground and the water table are measured from the same surface. The ridge well's anchor is shifted the same way. The sea, the
  river and the lake stay as Script 01b has them.
  Surfaces: Script 01b's kriging, its drift and variogram unchanged (utils.water_table.recorded_system). With the surveyed levels the same
  code must return Script 01b's own surfaces; the run stops if it does not.
  Wells left out: each well is predicted from the others, on LiDAR and on surveyed levels. A well is left out when its LiDAR level misses
  by config.DEPTH_WATER_LOO_WORSE_M more than its surveyed level does: there the DEM, or the well's position on it, is wrong. The worst goes
  first and the rest are tested again without it.
  Depth: the 2 m DEM less the surface. On the 10 m Sentinel grid (config.WET_AREA_GRID): the mean depth, the depth at the slack floor (the
  config.SLACK_FLOW_FLOOR_PCTL percentile of the cell's ground, as Script 01b's Sentinel check) and the share of the cell under water.

LIMITS
  A display step: it supplies maps to set beside the Sentinel ones, and no finding in the documents rests on it.
  Each state is an average of months, not one date. The surface is smooth between wells. The DEM and the survey differ by a few tenths of a
  metre on open ground and more under trees. Beyond config.DEPTH_WATER_REACH_M of a well the depth is not supported by a reading.

READS   Script 01b's outputs, 01_wells_all.csv and 01_well_elevations.csv (through utils.water_table), the DEM, Features.kml
OUTPUTS (outputs/47c_depth_to_water/, paths.DIR_47C; --out writes elsewhere, for a trial)
  47c_01_wells.csv, 47c_02_sentinel_grid_10m.tif, 47c_03_depth_wettest_2m.tif, 47c_04_depth_driest_2m.tif,
  47c_05_depth_wettest_and_driest.png, 47c_06_wettest_less_driest.png, 47c_report_numbers.csv (depthwater_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-31 (changelog 2026-12-31a; Martin, NRG coordinator thread, 07:35 UTC). First issue.

import argparse
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
import rasterio                                               # noqa: E402
import matplotlib                                             # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                               # noqa: E402
from matplotlib import patheffects                            # noqa: E402
from matplotlib.colors import BoundaryNorm, LightSource, ListedColormap  # noqa: E402
from rasterio.transform import from_origin                    # noqa: E402
from scipy.ndimage import gaussian_filter, map_coordinates    # noqa: E402
from scipy.spatial import cKDTree                             # noqa: E402

from utils import config as C, paths                          # noqa: E402
from utils import water_table as wt                           # noqa: E402
from utils.console_utils import banner, phase, done, saved, result  # noqa: E402
from utils.map_utils import _safe_read_kml                    # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402

SCRIPT_ID = "47c"
STATES = {"wet": "wettest", "dry": "driest"}
COLOURS = ["#0b3c8c", "#2f7fc4", "#7fc3e0", "#cfe8c8", "#f5efb0", "#f0c274", "#d08a4a", "#8a4f2a"]
NAMED = ("CEH14", "NW10", "CEH13", "NW11", "CEH1", "NW7", "CEH9", "CEH4", "NW9", "NW5", "NW3", "NW4", "CEH6", "CEH27", "CEH10", "CEH11", "CEH24",
         "L7", "WMC2", "CEH23", "CEH3", "CEH22", "CEH40")
HALO = [patheffects.withStroke(linewidth=1.8, foreground="white")]


class Table:
    """Script 01b's recorded kriging system, on surveyed or on LiDAR levels."""

    def __init__(self):
        self.src, self.Z = wt.load_dem()
        self.Z[(self.Z < -50) | (self.Z > 200)] = np.nan
        self.months = {st: wt.network_states()[1][st] for st in STATES}
        self.S = wt.recorded_system(self.months)
        if self.S["drift"] != "o":
            raise SystemExit("47c: Script 01b now uses a terrain drift; this step kriges without one and must be revised first")
        el = pd.read_csv(paths.INT_WELL_ELEVATIONS)
        el["k"] = el["Name_norm"].str.lower()
        el = el.dropna(subset=["ground_elev_m"]).drop_duplicates("k").set_index("k")
        w = self.S["wells"].set_index("well")
        w["survey_ground_m"] = el["ground_elev_m"].reindex(w.index)
        w["dem_ground_m"] = wt.sample(self.src, self.Z, w["E"], w["N"])
        if w["dem_ground_m"].isna().any():
            raise SystemExit("47c: a well lies off the DEM: " + ", ".join(w.index[w["dem_ground_m"].isna()]))
        w["dem_less_survey_m"] = w["dem_ground_m"] - w["survey_ground_m"]
        for st in STATES:
            w[f"depth_{st}_m"] = w["survey_ground_m"] - w[f"head_{st}"]
            w[f"lidar_level_{st}_m"] = w["dem_ground_m"] - w[f"depth_{st}_m"]
        self.w, self.xy = w, w[["E", "N"]].to_numpy()
        rw = C.SLACK_FLOW_RIDGE_WELL
        self.ridge = float(wt.sample(self.src, self.Z, [el.E[rw]], [el.N[rw]])[0] - el.ground_elev_m[rw]) if rw in el.index else 0.0

    def krige(self, targets, lidar: bool, keep) -> dict:
        """the water table at the targets in each state, from the wells kept"""
        W = wt.kriging_weights(np.vstack([self.xy[keep], self.S["anchor_xy"]]), targets, self.S["vgm"])
        out = {}
        for st in STATES:
            a = self.S["anchor_head"][st].copy()
            if lidar:
                a[self.S["anchor_kind"] == "ridge well"] += self.ridge
            out[st] = W @ np.r_[self.w[f"lidar_level_{st}_m" if lidar else f"head_{st}"].to_numpy()[keep], a]
        return out

    def leave_one_out(self, among):
        """each well predicted from the others in among"""
        for i in range(len(self.w)):
            keep = among & (np.arange(len(self.w)) != i)
            for lidar, tag, col in ((True, "lidar", "lidar_level_{}_m"), (False, "survey", "head_{}")):
                p = self.krige(self.xy[[i]], lidar, keep)
                for st in STATES:
                    self.w.loc[self.w.index[i], f"miss_{tag}_{st}_m"] = p[st][0] - self.w[col.format(st)].iloc[i]


def bilinear(grid, left, top, res, X, Y):
    return map_coordinates(grid, [(top - Y) / res - 0.5, (X - left) / res - 0.5], order=1, mode="nearest")


def write_tif(path, bands: dict, left, top, res, dtype, scale=1.0):
    nod = -32768 if dtype == "int16" else C.SLACK_FLOW_TIF_NODATA
    first = next(iter(bands.values()))
    with rasterio.open(path, "w", driver="GTiff", height=first.shape[0], width=first.shape[1], count=len(bands), dtype=dtype, crs=C.SLACK_FLOW_CRS,
                       transform=from_origin(left, top, res, res), nodata=nod, compress="deflate", predictor=2 if dtype == "int16" else 3, zlevel=9) as o:
        for k, (name, a) in enumerate(bands.items(), 1):
            o.write(np.where(np.isfinite(a), np.round(a * scale) if dtype == "int16" else a, nod).astype(dtype), k)
            o.set_band_description(k, name)
    saved(path)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "Depth to the water table at its wettest and driest, on LiDAR heights", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_47C
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Every well's level on the LiDAR ground")
    T = Table()
    w = T.w
    used = np.ones(len(w), bool)
    while True:                                                               # one at a time: a wrong well also spoils its neighbours' tests
        T.leave_one_out(used)
        lid, sur = (w[[f"miss_{t}_{st}_m" for st in STATES]].abs().mean(axis=1) for t in ("lidar", "survey"))
        worse = (lid - sur).where(used)
        if not worse.max() > C.DEPTH_WATER_LOO_WORSE_M:
            break
        used[w.index.get_loc(worse.idxmax())] = False
    w["used"] = used
    keep, omitted = w["used"].to_numpy(), [k.upper() for k in w.index[~w["used"]]]
    result("left out", ", ".join(omitted) or "none")

    phase(2, "The two surfaces")
    g = C.WET_AREA_GRID
    left, right, bottom, top, res = g["left"], g["right"], g["bottom"], g["top"], g["res"]
    gx, gy = np.arange(left + res / 2, right, res), np.arange(top - res / 2, bottom, -res)
    GX, GY = np.meshgrid(gx, gy)
    cells = np.c_[GX.ravel(), GY.ravel()]
    ref = {st: rasterio.open(paths.out_01b_surface(st)) for st in STATES}
    A = {st: r.read(1).astype(float) for st, r in ref.items()}
    r0 = ref["wet"]
    rr, cc = np.nonzero(A["wet"] != r0.nodata)
    pick = np.linspace(0, len(rr) - 1, 400).astype(int)
    at = np.c_[r0.bounds.left + r0.res[0] * (cc[pick] + 0.5), r0.bounds.top - r0.res[1] * (rr[pick] + 0.5)]
    back = T.krige(at, False, np.ones(len(w), bool))
    worst = max(float(np.abs(back[st] - A[st][rr[pick], cc[pick]]).max()) for st in STATES)
    if worst > 0.01:
        raise SystemExit(f"47c: the surveyed levels do not return Script 01b's surface (worst {worst:.3f} m); run 01b first")
    head = {st: v.reshape(GX.shape) for st, v in T.krige(cells, True, keep).items()}

    phase(3, "The ground less the water table")
    src, (dx, dy) = T.src, T.src.res
    c0, c1 = int((left - src.bounds.left) / dx), int((right - src.bounds.left) / dx)
    q0, q1 = int((src.bounds.top - top) / dy), int((src.bounds.top - bottom) / dy)
    Z = np.full((q1 - q0, c1 - c0), np.nan)                                   # the DEM on the Sentinel frame, blank where the DEM ends
    a0, a1, b0, b1 = max(q0, 0), min(q1, T.Z.shape[0]), max(c0, 0), min(c1, T.Z.shape[1])
    Z[a0 - q0:a1 - q0, b0 - c0:b1 - c0] = T.Z[a0:a1, b0:b1]
    x, y = left + dx * (np.arange(Z.shape[1]) + 0.5), top - dy * (np.arange(Z.shape[0]) + 0.5)
    X, Y = np.meshgrid(x, y)
    inside = map_coordinates((A["wet"] != r0.nodata).astype(float), [(r0.bounds.top - Y) / r0.res[1] - 0.5, (X - r0.bounds.left) / r0.res[0] - 0.5], order=0, cval=0) > 0
    depth = {st: np.where(inside, Z - bilinear(head[st], left, top, res, X, Y), np.nan) for st in STATES}
    near = cKDTree(T.xy[keep])
    reach = near.query(np.c_[X.ravel(), Y.ravel()], workers=-1)[0].reshape(X.shape)
    k = int(res / dx)
    block = lambda a: a.reshape(a.shape[0] // k, k, a.shape[1] // k, k).swapaxes(1, 2).reshape(a.shape[0] // k, a.shape[1] // k, k * k)  # noqa: E731
    full = np.isfinite(block(depth["wet"])).all(axis=2)
    cell = lambda a: np.where(full, a, np.nan)                                # noqa: E731
    floor = np.percentile(np.where(full[:, :, None], block(Z), 0), C.SLACK_FLOW_FLOOR_PCTL, axis=2)
    bands = {}
    for st, name in STATES.items():
        d = np.where(full[:, :, None], block(depth[st]), 0)
        bands[f"water table, {name}, m OD (LiDAR)"] = cell(head[st])
        bands[f"depth to water, {name}, cell mean, m"] = cell(d.mean(axis=2))
        bands[f"depth to water, {name}, slack floor, m"] = cell(floor - head[st])
        bands[f"share of cell under water, {name}"] = cell((d < 0).mean(axis=2))
    bands["water table, wettest less driest, m"] = cell(head["wet"] - head["dry"])
    bands["distance to nearest well used, m"] = near.query(cells)[0].reshape(GX.shape)
    write_tif(out / paths.OUT_47C_GRID.name, bands, left, top, res, "float32")
    for st, p in (("wet", paths.OUT_47C_DEPTH_WET), ("dry", paths.OUT_47C_DEPTH_DRY)):
        write_tif(out / p.name, {f"depth to water, {STATES[st]}, cm": depth[st]}, left, top, dx, "int16", 100.0)

    phase(4, "Numbers")
    rn = ReportNumbers()
    add = lambda key, v, unit, note, **kw: rn.add(f"depthwater_{key}", v, unit=unit, note=note, **kw)  # noqa: E731
    count = np.isfinite(depth["wet"]) & (reach <= C.DEPTH_WATER_REACH_M) & (Z > C.DEPTH_WATER_MIN_DEM_M)
    add("n_wells", int(keep.sum()), "wells", "wells whose LiDAR-based levels make the surfaces")
    add("n_left_out", len(omitted), "wells", "left out, the DEM at the well contradicted by its neighbours: " + ", ".join(omitted))
    add("dem_less_survey_median_m", float(w["dem_less_survey_m"].median()), "m", "DEM height at the well less its surveyed ground, median of all wells")
    add("reproduces_01b_worst_m", worst, "m", "largest difference from Script 01b's surfaces when kriged on the surveyed levels")
    drop = (w["depth_dry_m"] - w["depth_wet_m"])
    for st, name in STATES.items():
        d = depth[st][count]
        at_well = wt.sample(src, T.Z, w["E"], w["N"]) - T.krige(T.xy, True, keep)[st] - w[f"depth_{st}_m"]
        add(f"n_months_{st}", len(T.months[st]), "months", f"months averaged, {name} ({T.months[st].min():%b %Y} to {T.months[st].max():%b %Y})")
        add(f"median_{st}_m", float(np.median(d)), "m", f"median depth to water, {name}, ground within {C.DEPTH_WATER_REACH_M} m of a well")
        add(f"above_ground_{st}_pct", 100 * float((d < 0).mean()), "%", f"share of that ground with the water table above it, {name}")
        add(f"within_half_m_{st}_pct", 100 * float((d < 0.5).mean()), "%", f"share with water within 0.5 m of the surface or above it, {name}")
        add(f"map_less_reading_{st}_m", float(at_well[keep].median()), "m", f"map less reading at the wells used, median, {name}")
        for t in ("lidar", "survey"):
            add(f"loo_{t}_{st}_m", float(w[f"miss_{t}_{st}_m"].abs().median()), "m", f"median leave-one-out miss on {t} levels, all wells, {name}")
    m = (depth["dry"] - depth["wet"])[count]
    for q, key in ((25, "p25"), (50, "median"), (75, "p75")):
        add(f"drop_{key}_m", float(np.percentile(m, q)), "m", "fall of the water table from wettest to driest over that ground")
    add("drop_max_m", float(drop.max()), "m", "largest measured fall at a well", well=drop.idxmax().upper())
    add("drop_min_m", float(drop.min()), "m", "smallest measured fall at a well", well=drop.idxmin().upper())
    rn.save(out / paths.OUT_47C_REPORT_NUMBERS.name)
    w["drop_m"] = drop
    w.drop(columns=["head_wet", "head_dry"]).rename(index=str.upper).rename_axis("well").to_csv(out / paths.OUT_47C_WELLS.name, float_format="%.4f")
    saved(out / paths.OUT_47C_WELLS.name)

    if not no_fig:
        phase(5, "Maps")
        draw(out, T, w, depth, reach, Z, x, y, drop, omitted)
    result("median depth", f"{np.median(depth['wet'][count]):.2f} m wettest, {np.median(depth['dry'][count]):.2f} m driest")
    done(SCRIPT_ID)
    return 0


def draw(out, T, w, depth, reach, Z, x, y, drop, omitted):
    apply_house_style()
    F = _safe_read_kml(paths.DATA_KML_FEATURES).set_crs(epsg=4326, allow_override=True).to_crs(C.SLACK_FLOW_CRS)
    name = F["Name"].fillna("").astype(str)
    lake, forest = F[name.str.contains("rhos", case=False)], F[name.str.contains("forest|plantation|wood|boundary", case=False)]
    ext = (x[0] - 1, x[-1] + 1, y[-1] - 1, y[0] + 1)
    shade = LightSource(315, 40).hillshade(np.nan_to_num(Z), vert_exag=2, dx=2, dy=2)
    pad = C.DEPTH_WATER_REACH_M
    lim = (max(w["E"].min() - pad, ext[0]), min(w["E"].max() + pad, ext[1]), max(w["N"].min() - pad, ext[2]), min(w["N"].max() + pad, ext[3]))
    used = w[w["used"]]

    def base(ax, labels, fmt):
        ax.contourf(x[::2], y[::2], reach[::2, ::2], levels=[pad, 1e6], colors="white", alpha=0.6, zorder=4)
        ax.contour(x[::2], y[::2], reach[::2, ::2], levels=[pad], colors="#555555", linewidths=0.6, linestyles="--", zorder=4)
        lake.plot(ax=ax, facecolor="#1c6fd0", edgecolor="#0d4a94", lw=0.5, zorder=5)
        forest.plot(ax=ax, facecolor="none", edgecolor="#1e6b2c", lw=1.2, zorder=5)
        for k in NAMED:
            if k.lower() in used.index:
                ax.annotate(f"{k} " + fmt.format(labels[k.lower()]).replace("-0.0", "0.0").replace("-", "−"), (w["E"][k.lower()], w["N"][k.lower()]),
                            xytext=(3, 2), textcoords="offset points", fontsize=5.6, fontweight="bold", path_effects=HALO, zorder=8)
        ax.plot([lim[1] - 560, lim[1] - 60], [lim[2] + 60] * 2, color="black", lw=2, zorder=8)
        ax.text(lim[1] - 310, lim[2] + 75, "500 m", ha="center", va="bottom", fontsize=7, path_effects=HALO, zorder=8)
        ax.set(xlim=lim[:2], ylim=lim[2:], xticks=[], yticks=[], xlabel="", ylabel="")
        ax.set_aspect("equal")

    br = C.DEPTH_WATER_BREAKS_M
    fig, axes = plt.subplots(2, 1, figsize=(6.3, 10.6), layout="constrained")
    for ax, st in zip(axes, STATES):
        ax.imshow(depth[st], extent=ext, cmap=ListedColormap(COLOURS), norm=BoundaryNorm((-99, *br, 99), len(COLOURS)), interpolation="nearest", zorder=1)
        ax.imshow(shade, extent=ext, cmap="gray", alpha=0.28, vmin=0, vmax=1, zorder=2)
        base(ax, w[f"depth_{st}_m"], "{:.1f}")
        ax.plot(used["E"], used["N"], "o", ms=2.6, mfc="white", mec="black", mew=0.6, zorder=6)
        ax.plot(w["E"][~w["used"]], w["N"][~w["used"]], "X", ms=5.5, mfc="#c0392b", mec="black", mew=0.6, zorder=7)
        m = T.months[st]
        ax.set_title(f"{STATES[st].capitalize()}: average of the {len(m)} {STATES[st]} months, {m.min():%Y}–{m.max():%Y}", loc="left", fontsize=8.5)
    lab = ["above ground"] + [f"{a:g}–{b:g}" for a, b in zip(br, br[1:])] + [f"over {br[-1]:g}"]
    fig.legend([plt.Rectangle((0, 0), 1, 1, fc=c, ec="#444444", lw=0.5) for c in COLOURS], lab, ncol=8, loc="outside lower center", frameon=False, fontsize=7,
               title="depth to water (m)", title_fontsize=7.5, handlelength=1.3, columnspacing=1.0, handletextpad=0.4)
    render_figure(fig, out / paths.OUT_47C_FIG_DEPTH.name)
    plt.close(fig)
    saved(out / paths.OUT_47C_FIG_DEPTH.name)

    d = np.where(Z > C.DEPTH_WATER_MIN_DEM_M, depth["dry"] - depth["wet"], np.nan)[::4, ::4]
    fig, ax = plt.subplots(figsize=(6.3, 6.6), layout="constrained")
    cf = ax.contourf(x[::4], y[::4], d, levels=np.arange(0, 1.81, 0.1), cmap="YlGnBu", extend="both", zorder=1)
    ax.imshow(shade, extent=ext, cmap="gray", alpha=0.22, vmin=0, vmax=1, zorder=2)
    cs = ax.contour(x[::4], y[::4], d, levels=np.arange(0.2, 1.9, 0.2), colors="#12324f", linewidths=0.6, zorder=3)
    ax.clabel(cs, fmt="%.1f", fontsize=6)
    base(ax, drop, "{:.2f}")
    ax.scatter(used["E"], used["N"], c=drop[used.index], cmap=cf.cmap, norm=cf.norm, s=16, edgecolors="black", lw=0.6, zorder=6)
    cb = fig.colorbar(cf, ax=ax, orientation="horizontal", shrink=0.6, aspect=35, pad=0.02)
    cb.set_label("fall of the water table from its wettest to its driest (m)", fontsize=8)
    cb.ax.tick_params(labelsize=7.5)
    render_figure(fig, out / paths.OUT_47C_FIG_DROP.name)
    plt.close(fig)
    saved(out / paths.OUT_47C_FIG_DROP.name)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    ap.add_argument("--no-fig", action="store_true")
    a = ap.parse_args()
    raise SystemExit(main(a.out, a.no_fig))
