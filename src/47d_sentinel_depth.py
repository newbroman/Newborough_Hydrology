"""
47d_sentinel_depth.py - Does the depth to the wettest water table say which slack floors the satellite sees wet?
===============================================================================================================

Script 47c maps the depth to the water table on LiDAR heights; Sentinel-2 maps which 10 m slack-floor cells have ever read wet
(data/sentinel/cell_thresholds.npz). This step sets one against the other. Martin, NRG coordinator thread, 2026-12-31 07:39 UTC: "let's
run that analysis and put it in the report." The question, the data and the rule are SQ-35 in notes/reference/QUESTION_REGISTER.md,
written before the run.

METHOD
  Cells: slack floor, forest excluded, seen in at least config.CELL_MIN_SCENES scenes, within config.DEPTH_WATER_REACH_M of a well used.
  Wet: the cell has a wet-floor switching level (it has read wet floor or open water at least once in the 43 winter scenes).
  Depth: the cell's slack floor less the wettest water table (Script 47c). Rivals from the ground alone: the floor less the mean ground
  within config.HEAD_DEM_HEADLINE_SMOOTHING_M, and the floor's height above sea level, which is what a flat water table would give.
  Score: the area under the ROC curve (AUC), the chance that a wet cell lies lower on the measure than a never-wet one; and, among wet cells,
  the rank correlation with the switching level. Intervals from squares of config.DEPTH_WATER_BLOCK_M drawn whole, the same draws for all.

AFTER THE TEST (no verdict; asked for once the result had been seen)
  The four classes on the map (seen wet or not; water within 0.5 m or deeper) against the wet slack floor Martin vetted on the 24 March 2021
  imagery (data/geo/flood_extent_2021-03-24_vetted.kml, D-169), inside warren.kml, and the largest patch the satellite sees wet and the map
  does not. The outlines enter neither the satellite's thresholds (D-178) nor the depth map.

LIMITS
  Script 01b chose its drift partly by keeping the surface below floors the satellite never saw wet, so the test is not fully independent.
  "Wet" is dark in the near infrared; shaded slopes can read wet. Each cell has one switching level from 43 scenes.

READS   47c_02_sentinel_grid_10m.tif, 47c_01_wells.csv, data/sentinel/cell_thresholds.npz, the DEM, the flood outlines, warren.kml, 01_wells_clean.csv; Script 47c by import
OUTPUTS (outputs/47d_sentinel_depth/, paths.DIR_47D; --out writes elsewhere, for a trial)
  47d_01_scores.csv, 47d_02_wet_share_by_depth.csv, 47d_03_depth_against_sentinel.png, 47d_04_aerial_check.csv,
  47d_05_aerial_check.png, 47d_report_numbers.csv (sentineldepth_*)
"""
from __future__ import annotations

__version__ = "1.2.0"  # Hollingham (2026) - 2026-12-31 (changelog 2026-12-31a). After the test, the four classes of cell are set against the flood outlines vetted on the 24 March 2021 imagery (Martin, NRG coordinator thread, 10:12 UTC: "Yes, please add it."); SQ-35's scores do not change.
# 1.1.0 - Hollingham (2026) - 2026-12-31 (changelog 2026-12-31a). The map is drawn on the LiDAR hillshade with the site features (Features.kml, clearfell, scrapes) and well names over it (Martin, 07:53 UTC); no number changes.
# 1.0.0 - 2026-12-31 (changelog 2026-12-31a; SQ-35; Martin, NRG coordinator thread, 07:39 UTC). First issue.

import argparse
import importlib.util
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
import matplotlib.patheffects as pe                          # noqa: E402
import matplotlib.pyplot as plt                               # noqa: E402
from matplotlib.colors import ListedColormap                  # noqa: E402
from rasterio.features import rasterize
from scipy.ndimage import label, uniform_filter                      # noqa: E402
from scipy.stats import rankdata, spearmanr                   # noqa: E402

from utils import config as C, paths                          # noqa: E402
from utils.console_utils import banner, phase, done, saved, result  # noqa: E402
from utils.map_utils import _safe_read_kml, add_kml_features, load_dem_hillshade  # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402

SCRIPT_ID = "47d"
NAMES = {"depth": "depth to the wettest water table, LiDAR heights", "relief": "height above the mean ground around",
         "height": "height above sea level", "depth_survey": "depth to the wettest water table, surveyed heights"}


COLS = ["#0b3c8c", "#d95f02", "#7fc3e0", "#e6e0d4"]
LABS = ["seen wet, water within 0.5 m", "seen wet, water deeper", "never seen wet, water within 0.5 m", "never seen wet, water deeper"]


def auc(v, wet):
    """chance that a wet cell has the lower value"""
    n1 = int(wet.sum())
    n0 = len(wet) - n1
    return 1 - (rankdata(v)[wet].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def outlines(path) -> "gpd.GeoDataFrame":
    G = _safe_read_kml(path).to_crs(27700)
    G = G[G.geom_type.isin(["Polygon", "MultiPolygon"])].copy()
    G["geometry"] = G.buffer(0)
    return G


def share_inside(G, g: dict, shape: tuple) -> np.ndarray:
    """The share of each grid cell inside the polygons of G."""
    k, (H, W) = C.FLOOD_OUTLINE_FINE, shape
    a = rasterize([(p, 1) for p in G.geometry], out_shape=(H * k, W * k), transform=rasterio.transform.from_origin(g["left"], g["top"], g["res"] / k, g["res"] / k))
    return a.reshape(H, k, W, k).mean(axis=(1, 3))


def draw_map(ax, c4, g, wells, box, scale_m, fs=5.2, scrapes=True):
    """Hillshade, the four classes, the site features and the named wells. Returns the feature handles."""
    x0, x1, y0, y1 = box
    load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.75, zorder=0)
    ax.imshow(c4, extent=(g["left"], g["right"], g["bottom"], g["top"]), cmap=ListedColormap(COLS), vmin=-0.5, vmax=3.5, interpolation="nearest", alpha=0.85, zorder=1)
    n0 = len(ax.collections)
    lines = add_kml_features(ax, paths.DATA_DIR, include_scrapes=scrapes)
    for k_ in ax.collections[n0:]:                                             # a white edge, so the navy scrape outlines show on the dark blue cells
        k_.set_path_effects([pe.withStroke(linewidth=float(np.max(k_.get_linewidth())) + 1.4, foreground="white")])
    halo = [pe.withStroke(linewidth=1.6, foreground="white")]
    mx, my = (0.0, 0.0) if fs < 6 else (0.07 * (x1 - x0), 0.07 * (y1 - y0))       # on the close-up, no name runs off the edge or under the scale
    inside = wells[wells["E"].between(x0 + mx, x1 - mx) & wells["N"].between(y0 + my, y1 - my)]
    ax.plot(inside["E"], inside["N"], "o", ms=3 if fs < 6 else 5, mfc="white", mec="black", mew=0.6, zorder=5)
    for name, w_ in inside.iterrows():
        ax.annotate(str(name).upper(), (w_["E"], w_["N"]), xytext=(2.5, 2.5), textcoords="offset points", fontsize=fs, path_effects=halo, zorder=6)
    ax.set(xlim=(x0, x1), ylim=(y0, y1), xticks=[], yticks=[], xlabel="", ylabel="")
    ax.set_aspect("equal")
    m = 0.045 * (x1 - x0)
    ax.plot([x1 - m - scale_m, x1 - m], [y0 + 0.75 * m] * 2, color="black", lw=2, zorder=7)
    ax.text(x1 - m - scale_m / 2, y0 + 0.95 * m, f"{scale_m} m", ha="center", va="bottom", fontsize=7, path_effects=halo, zorder=7)
    return lines


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "Does the depth to water say which slack floors the satellite sees wet? (SQ-35)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_47D
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "The cells")
    with rasterio.open(paths.OUT_47C_GRID) as r:
        band = {d: r.read(i).astype(float) for i, d in enumerate(r.descriptions, 1)}
        nod = r.nodata
    band = {k: np.where(a == nod, np.nan, a) for k, a in band.items()}
    s = np.load(paths.SENTINEL_CELL_THRESHOLDS)
    g = C.WET_AREA_GRID
    if [int(v) for v in s["grid"]] != [g["left"], g["bottom"], g["right"], g["top"], g["res"]]:
        raise SystemExit("47d: the Sentinel cells and Script 47c's grid are not the same grid")
    H, W = s["floor"].shape
    E, N = np.meshgrid(g["left"] + g["res"] * (np.arange(W) + 0.5), g["top"] - g["res"] * (np.arange(H) + 0.5))
    level, depth = band["water table, wettest, m OD (LiDAR)"], band["depth to water, wettest, slack floor, m"]
    dry = band["depth to water, driest, slack floor, m"]
    floor = depth + level
    spec = importlib.util.spec_from_file_location("s47c_for_47d", REPO / "src" / "47c_depth_to_water.py")
    m47c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m47c)
    T = m47c.Table()
    k = C.HEAD_DEM_HEADLINE_SMOOTHING_M
    mean_ground = uniform_filter(np.where(T.Z > 0, T.Z, 0.0), size=int(round(k / T.src.res[0])), mode="nearest")   # as utils.water_table.drift_rasters
    use = s["floor"] & (s["n_seen"] >= C.CELL_MIN_SCENES) & np.isfinite(depth) & (band["distance to nearest well used, m"] <= C.DEPTH_WATER_REACH_M)
    e, n = E[use], N[use]
    from utils import water_table as wt
    surveyed = T.krige(np.c_[e, n], False, np.ones(len(T.w), bool))["wet"]
    d = pd.DataFrame({"depth": depth[use], "relief": floor[use] - wt.sample(T.src, mean_ground, e, n), "height": floor[use], "depth_survey": floor[use] - surveyed,
                      "depth_dry": dry[use], "switch": s["h_wet_floor"][use], "open": np.isfinite(s["h_open_water"][use])})
    d["wet"] = np.isfinite(d["switch"])
    b = C.DEPTH_WATER_BLOCK_M
    blocks = [i for _, i in d.groupby([(e // b).astype(int), (n // b).astype(int)]).indices.items()]
    result("cells", f"{len(d)}, of which {int(d['wet'].sum())} seen wet, in {len(blocks)} squares")

    phase(2, "Scores")
    rng = np.random.default_rng(C.DEPTH_WATER_SEED)
    V = {c: d[c].to_numpy() for c in NAMES}
    wet, sw = d["wet"].to_numpy(), d["switch"].to_numpy()
    draws_a, draws_r = {c: [] for c in NAMES}, {c: [] for c in NAMES}
    for _ in range(C.DEPTH_WATER_DRAWS):
        i = np.concatenate([blocks[j] for j in rng.integers(0, len(blocks), len(blocks))])
        w = wet[i]
        for c in NAMES:
            draws_a[c].append(auc(V[c][i], w))
            draws_r[c].append(np.corrcoef(rankdata(V[c][i][w]), rankdata(sw[i][w]))[0, 1])
    q = lambda a: np.percentile(a, [2.5, 97.5])                               # noqa: E731
    rows = []
    for c, name in NAMES.items():
        da = np.array(draws_a["depth"]) - np.array(draws_a[c])
        rows.append({"measure": c, "what": name, "auc": auc(V[c], wet), "auc_lo": q(draws_a[c])[0], "auc_hi": q(draws_a[c])[1],
                     "rho_switching": spearmanr(V[c][wet], sw[wet]).statistic, "rho_lo": q(draws_r[c])[0], "rho_hi": q(draws_r[c])[1],
                     "depth_gain": auc(V["depth"], wet) - auc(V[c], wet), "gain_lo": q(da)[0], "gain_hi": q(da)[1]})
    S = pd.DataFrame(rows).set_index("measure")
    S.to_csv(out / paths.OUT_47D_SCORES.name, float_format="%.6g")
    a = S.loc["depth"]
    A = bool(a["auc"] >= C.DEPTH_WATER_AUC_MIN and a["auc_lo"] > C.DEPTH_WATER_AUC_LO_MIN)
    B = bool((S.loc[["relief", "height"], "gain_lo"] > 0).all())
    R = bool(a["rho_switching"] >= C.DEPTH_WATER_RHO_MIN and a["rho_lo"] > 0)
    verdict = "supported" if A and B and R else "in part" if A and (B or R) else "not supported"

    edges = [-np.inf, 0, 0.5, 1, 1.5, 2, 3, np.inf]
    cls = pd.cut(d["depth"], edges, right=False, labels=["above ground", "0-0.5", "0.5-1", "1-1.5", "1.5-2", "2-3", "over 3"])
    G = d.groupby(cls, observed=False).agg(cells=("wet", "size"), seen_wet=("wet", "mean"), seen_open_water=("open", "mean"), median_switching_m=("switch", lambda v: v[np.isfinite(v)].median())).rename_axis("depth_class_m")
    G.to_csv(out / paths.OUT_47D_CLASSES.name, float_format="%.6g")

    phase(3, "After the test: the flood outlines of March 2021")
    c4 = np.full(use.shape, np.nan)
    near = d["depth"].to_numpy() <= C.DEPTH_WATER_BREAKS_M[1]
    c4[use] = np.select([wet & near, wet & ~near, ~wet & near], [0, 1, 2], 3)
    O = outlines(paths.DATA_KML_FLOOD_2021)
    flooded = share_inside(O, g, use.shape)
    seen = share_inside(outlines(paths.DATA_KML_WARREN), g, use.shape) >= C.FLOOD_OUTLINE_SHARE      # the outlines stop at the warren's edge
    under = flooded >= C.FLOOD_OUTLINE_SHARE
    Q = pd.DataFrame([{"class": t, "cells": int((c4 == i).sum()), "cells_in_warren": int(((c4 == i) & seen).sum()), "wet_2021": float(under[(c4 == i) & seen].mean()),
                       "area_wet_2021": float(flooded[(c4 == i) & seen].mean())} for i, t in enumerate(LABS)])
    Q.to_csv(out / paths.OUT_47D_AERIAL.name, index=False, float_format="%.6g")
    lab_, _ = label(c4 == 1, np.ones((3, 3)))
    size = np.bincount(lab_.ravel())
    size[0] = 0
    patch = lab_ == size.argmax()
    pe_, pn_ = float(E[patch].mean()), float(N[patch].mean())
    ts = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    ts.columns = [str(c).upper() for c in ts.columns]
    W_ = T.w[pd.read_csv(paths.OUT_47C_WELLS)["used"].to_numpy()]
    now = ts.loc[pd.Timestamp(C.FLOOD_OUTLINE_MONTH)]
    gap = pd.Series({k_: now[str(k_).upper()] + r_["depth_wet_m"] for k_, r_ in W_.iterrows() if str(k_).upper() in now.index}).dropna()
    print(Q.round(3).to_string(index=False))

    phase(4, "Numbers")
    rn = ReportNumbers()
    add = lambda key, v, unit, note: rn.add(f"sentineldepth_{key}", v, unit=unit, note=note)  # noqa: E731
    add("n_cells", len(d), "cells", "slack-floor cells tested")
    add("n_wet", int(wet.sum()), "cells", "of them, seen wet at least once")
    add("n_blocks", len(blocks), "squares", f"{b} m squares drawn whole")
    for c in NAMES:
        for col, unit, what in (("auc", "", "area under the ROC curve"), ("auc_lo", "", "its lower 95 % bound"), ("auc_hi", "", "its upper 95 % bound"), ("rho_switching", "", "rank correlation with the switching level, wet cells"),
                                ("rho_lo", "", "its lower 95 % bound"), ("rho_hi", "", "its upper 95 % bound")):
            add(f"{c}_{col}", float(S.at[c, col]), unit, f"{NAMES[c]}: {what}")
        if c != "depth":
            for col, what in (("depth_gain", "AUC of the LiDAR depth less this one's"), ("gain_lo", "lower 95 % bound"), ("gain_hi", "upper 95 % bound")):
                add(f"{c}_{col}", float(S.at[c, col]), "", f"{NAMES[c]}: {what}")
    for lab, key in (("above ground", "above"), ("0-0.5", "half"), ("0.5-1", "one"), ("2-3", "three"), ("over 3", "deep")):
        add(f"share_{key}_pct", 100 * float(G.at[lab, "seen_wet"]), "%", f"share of cells seen wet, depth class {lab} m")
    up = d["depth"].to_numpy() < 0
    add("above_open_pct", 100 * float(d["open"][up].mean()), "%", "cells with the wettest water table above the ground: share ever seen as open water")
    add("below_open_pct", 100 * float(d["open"][~up].mean()), "%", "the other cells: share ever seen as open water")
    add("wet_unexplained_pct", 100 * float((d["depth"][wet] > 1).mean()), "%", "share of the wet cells where the map puts the wettest water table over 1 m down")
    first = wet & (sw <= np.nanmin(sw) + 1e-9)
    add("n_wet_in_driest_scene", int(first.sum()), "cells", "cells already wet in the scene of the lowest water table")
    add("driest_depth_first_m", float(d["depth_dry"][first].median()), "m", "median depth to the driest water table at those cells")
    add("driest_depth_never_m", float(d["depth_dry"][~wet].median()), "m", "the same at cells never seen wet")
    for i, key in enumerate(("wet_near", "wet_deep", "dry_near", "dry_deep")):
        add(f"aerial_{key}_pct", 100 * float(Q["wet_2021"].iloc[i]), "%", f"{LABS[i]}: share of cells mostly wet on the 24 March 2021 image")
    m_ = use & seen & under
    add("aerial_missed_pct", 100 * float((m_ & np.isin(c4, (1, 3))).sum() / m_.sum()), "%", "of the cells wet on the image, share where the map puts the water over 0.5 m down")
    add("aerial_n_cells", int(m_.sum()), "cells", "slack-floor cells mostly wet on the image")
    add("aerial_auc", auc(depth[use & seen], under[use & seen]), "", "AUC of the depth against the image (after the test)")
    add("aerial_n_wells", len(gap), "wells", "wells read in March 2021")
    add("aerial_level_gap_m", float(gap.median()), "m", "March 2021 level less the wettest state, median well")
    add("patch_n_cells", int(patch.sum()), "cells", "largest patch seen wet where the map puts the water over 0.5 m down")
    add("patch_wet_pct", 100 * float(flooded[patch].mean()), "%", "share of that patch wet on the image")
    add("patch_depth_m", float(np.median(depth[patch])), "m", "median mapped depth to the wettest water table there")
    add("patch_well_m", float(np.hypot(W_["E"] - pe_, W_["N"] - pn_).min()), "m", "from the middle of the patch to the nearest well used")
    for key, v in (("mark_a", A), ("mark_b", B), ("mark_c", R)):
        add(key, int(v), "flag", f"SQ-35 ({key[-1].upper()})")
    rn.save(out / paths.OUT_47D_REPORT_NUMBERS.name)
    print(S.drop(columns="what").round(3).to_string())
    print(G.round(3).to_string())

    if not no_fig:
        phase(5, "Figures")
        apply_house_style()
        fig, (ax, bx) = plt.subplots(2, 1, figsize=(7.4, 10.4), height_ratios=[4.1, 1], layout="constrained")
        u = T.w[pd.read_csv(paths.OUT_47C_WELLS)["used"].to_numpy()]
        lines = draw_map(ax, c4, g, u, (e.min() - 120, e.max() + 200, n.min() - 120, n.max() + 120), 500)
        ax.legend([plt.Rectangle((0, 0), 1, 1, fc=c) for c in COLS] + lines, [f"{t} ({int((c4 == i).sum()):,})" for i, t in enumerate(LABS)] + [h.get_label() for h in lines],
                  loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=3, fontsize=6.8, frameon=False)
        ax.set_title("(a) 10 m slack-floor cells, wettest water table, on the LiDAR hillshade", loc="left", fontsize=8.5)
        x = np.arange(len(G))
        bx.bar(x, 100 * G["seen_wet"], color="#2f7fc4", label="seen wet floor or open water")
        bx.bar(x, 100 * G["seen_open_water"], color="#0b3c8c", width=0.5, label="seen open water")
        for i, m in enumerate(G["cells"]):
            bx.text(i, 100 * G["seen_wet"].iloc[i] + 1.5, f"{m:,}", ha="center", fontsize=6.5)
        bx.set_xticks(x, [t.replace("-", "–") for t in G.index], fontsize=7.5)
        bx.set_xlabel("depth from the slack floor to the wettest water table (m); figures: cells", fontsize=8)
        bx.set_ylabel("share of cells (%)", fontsize=8)
        bx.set_ylim(0, 108)
        bx.tick_params(axis="y", labelsize=7.5)
        bx.legend(fontsize=7, frameon=False)
        bx.set_title("(b) share the satellite has seen wet", loc="left", fontsize=8.5)
        render_figure(fig, out / paths.OUT_47D_FIG.name)
        plt.close(fig)
        saved(out / paths.OUT_47D_FIG.name)

        fig, (ax, bx) = plt.subplots(2, 1, figsize=(7.4, 11.2), height_ratios=[1.75, 1], layout="constrained")
        big = O[O.area >= C.FLOOD_OUTLINE_DRAW_M2]
        w0, w1, z0, z1 = pe_ - 480, pe_ + 480, pn_ - 290, pn_ + 290
        for a_, box, sc, fs, lw in ((ax, (e.min() - 60, e.max() + 100, n.min() - 60, n.max() + 100), 500, 5.2, 0.6), (bx, (w0, w1, z0, z1), 100, 7.5, 1.4)):
            draw_map(a_, c4, g, u, box, sc, fs, scrapes=False)
            big.boundary.plot(ax=a_, color="#ffe600", lw=lw, zorder=4, path_effects=[pe.withStroke(linewidth=2.1 * lw, foreground="black")])
            a_.set(xlabel="", ylabel="")
        ax.plot([w0, w1, w1, w0, w0], [z0, z0, z1, z1, z0], color="red", lw=1.5, zorder=6)
        ax.set_title("(a) wet ground on the image of 24 March 2021, over the classes of the previous figure", loc="left", fontsize=8.5)
        bx.set_title("(b) the red box: the largest patch seen wet where the map puts the water deeper", loc="left", fontsize=8.5)
        line = plt.Line2D([], [], color="#ffe600", lw=1.8, path_effects=[pe.withStroke(linewidth=3.4, foreground="black")])
        fig.legend([plt.Rectangle((0, 0), 1, 1, fc=c) for c in COLS] + [line], LABS + [f"outline of wet ground on the image (over {C.FLOOD_OUTLINE_DRAW_M2} m²)"], loc="outside lower center", ncol=2, fontsize=7.2, frameon=False)
        render_figure(fig, out / paths.OUT_47D_FIG_AERIAL.name)
        plt.close(fig)
        saved(out / paths.OUT_47D_FIG_AERIAL.name)
    result("SQ-35", f"{verdict}: (A) {'passes' if A else 'fails'}, AUC {a['auc']:.2f}; (B) {'passes' if B else 'fails'}; (C) {'passes' if R else 'fails'}, rho {a['rho_switching']:.2f}")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    ap.add_argument("--no-fig", action="store_true")
    a = ap.parse_args()
    raise SystemExit(main(a.out, a.no_fig))
