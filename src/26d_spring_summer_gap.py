"""
26d_spring_summer_gap.py — spring level against summer minimum since 2010
==========================================================================

The question (Martin, 2026-11-27): "perhaps i was too keen to throw out summer minima ... there did seem to be a
widening gap between msl and summer minima. Perhaps we need to do the summer minima with the wells that have full
summer records, against msl"; then "let's include the numbers, add a pipeline step". D-347 (4) made the spring level
the long-term measure in Paper 1 and the summer-minimum trend a sentence; this step supplies that sentence's numbers.

Method:
  * Source: Script 26's per-well annual table (26_msl_annual_per_well.csv). The spring level is MSL_m_bg on rows
    Script 26 marks valid (every MSL_SPRING_MONTHS month); the summer minimum is the lowest monthly level of the
    SUMMER_MINIMUM_MONTHS of the same year, admitted only with every one of them present: the summer that follows that
    spring. (Script 26's own MIN_m_bg spans its May-to-April year, so the latest summer would wait for April.) The gap is spring minus summer minimum, in m. Levels are below ground
    (negative down), as Script 26 writes them.
  * Window: hydrological years from config.RECORD_FIT_START (D-347) to the last year with a summer.
  * Panel: a well enters when both quantities are valid in at least config.SPRING_SUMMER_GAP_MIN_YEARS years.
  * Per well: OLS slopes of spring, summer minimum and gap on year (mm/yr) with p; Theil-Sen slope of the gap.
  * Groups (D-348): cluster-level wells (In_Cluster_Level) by group, C1, C2, C3o, C4, C3f; the network uses every
    panel well. Median slope over wells; the count whose gap widens; a two-sided sign test on that count.
  * Robustness, with years chosen from the data, not typed: without the year of the lowest network-median spring;
    without that year and the year of the highest; from three years after the window opens.
  * Dry summers (sensitivity): a summer month with no reading because the well was dry (01_dry_depths.csv) enters
    as its bound, level = -dry depth, and the summer minimum is recomputed from the monthly levels. That admits
    years the main panel drops, the driest summers among them.
  * Long record (D-347 (5): 2005-09 is kept where it is the subject): wells read from
    config.SPRING_SUMMER_GAP_LONG_START with at least SPRING_SUMMER_GAP_LONG_MIN_YEARS valid years, the first by 2007.
    The 2005-25 slopes, and the change in the mean of each quantity from 2005-09 to the D-347 window, which
    separates the 2009 step from a trend.

Outputs (outputs/26d_spring_summer_gap/):
  26d_per_well.csv, 26d_group_summary.csv, 26d_by_year.csv, 26d_robustness.csv, 26d_long_record.csv,
  26d_report_numbers.csv, 26d_results.txt, 26d_spring_summer_gap.png
"""
from __future__ import annotations

__version__ = "1.8.0"  # 2026-11-29 (Martin: "Add the pipeline number"): 26d_fall_2009_step_order.csv and fall_step_order_* keys: the 2009 step dates (Script 25's 25_21) against distance from Llyn Rhos Ddu, the coast and beta_3. Additive. Was "1.7.0"  # 2026-11-29 (Martin: "include why we can rule out measurement error"; "show me a map of the drop"): fall_wet_gap_m / fall_dry_gap_m, fall_net_{ceh,nw}_* (the gradient within each set of wells), fall_step_from_protocol_start_* (the step from 2007, one reading a month), and 26d_fall_2005_09_panels.png (the drop into 2012, what remains, the climate excess). Additive. Was "1.6.0"  # 2026-11-29 (Martin: "list what we have tried to explain this phenomena and why it is unexplained"): phase 6d, the tests the write-up rests on: the step against easting and distance from the shore (fall_map_step_east_*, _r2_*); winter effective rainfall before and after (fall_winter_er_*); each well's post-2010 rain relation predicting its 2006-09 springs (26d_fall_2005_09_climate.csv, fall_climate_*); wet and dry springs after the lowest (fall_wet_*, fall_dry_*). Additive. Was "1.5.0"  # 2026-11-29 (Martin: "the high period is not uniform and ... the wells behind the coast recover. ... write this up"): phase 6c, the fall-map wells year by year as departures from their own 2006-09 mean (26d_fall_2005_09_by_year.csv, 26d_fall_2005_09_timeline.png), and the recovery after the lowest spring (fall_low_*_half_m, fall_after_low_* keys). Additive. Was "1.4.1"  # 2026-11-29: the fall map's subtitle names the spring as the MSL of van Willegen et al. (2025), not "readings dated March-May" (the MSL is the mean of the levels closing February, March and April, read at the turns of Feb/Mar, Mar/Apr and Apr/May; D-189). Was "1.4.0"  # 2026-11-28 (Martin: "a map of the fall of 2005 to 2010 ... as a surface map"): 26d_fall_2005_09_per_well.csv and 26d_fall_2005_09_map.png, the step in the mean spring level at every well with springs in both blocks, linearly interpolated; fall_map_* keys. Additive. Was "1.3.0"  # 2026-11-28 (Martin: the 2005-09 fall "increased nearer the coast. Is this true?"): the long-record step against distance from the coast (Spearman, and the nearer and farther halves), gap_long_*_step_coast_* and *_half_m keys; per-well table in 26d_results.txt. Additive. Was "1.2.0"  # 2026-11-28: 26d_table.csv, Paper 1 Table 7 (each group over 2010-2025 and without its lowest and highest spring years). Was "1.1.0"  # 2026-11-28 (Martin: "shouldnt it be the post 2010 record?"): the robustness tests (all years; without the lowest spring; without the lowest and highest; from y0+3) for every group on its cluster-level wells, and counts of falling and significantly falling wells; network rows and keys unchanged. Was "1.0.0"  # 2026-11-27 (D-347 (4) Note; Martin 2026-11-27 "include the numbers, add a pipeline step"). First issue.
SCRIPT_ID = "26d"
VERSION = __version__

import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from utils import config, paths
from utils.cluster_series import in_cluster_level
from utils.console_utils import banner, phase, info, note, result, saved, done, hr
from utils.render_utils import render_figure
from utils.report_numbers_utils import ReportNumbers

# Inputs are read through these paths constants in main() (deps-visible):
#   OUT_26_ANNUAL_PER_WELL (26_msl_annual_per_well.csv)  per-well annual spring level and summer minimum
#   INT_CLUSTER_STATS      (02_cluster_stats.csv)        groups and cluster-level wells (D-348)
#   INT_WELLS_CLEAN        (01_wells_clean.csv)          monthly levels, for the dry-summer sensitivity
#   INT_DRY_DEPTHS         (01_dry_depths.csv)           the months a well was dry, and its depth
#   INT_LOCATIONS          (01_locations.csv)            E, N and dist_coast_m (1.3.0)

QUANTITIES = ("spring", "summer_min", "gap")

# 1.4.0 (Martin, 2026-11-28: "produce a map of the fall of 2005 to 2010 and have it as a surface map"). Every well with
# a mean spring level (Script 26's valid springs) in both blocks enters, not only the long-record wells: at least
# FALL_MAP_MIN_PRE_SPRINGS springs before RECORD_FIT_START and FALL_MAP_MIN_POST_SPRINGS from it. Local constants and
# paths, as Script 02's 02_17 map (additive; config and paths move at the next ship).
FALL_MAP_MIN_PRE_SPRINGS = 3
FALL_MAP_MIN_POST_SPRINGS = 8
OUT_26D_FALL_PER_WELL = paths.DIR_26D / "26d_fall_2005_09_per_well.csv"
OUT_26D_FALL_MAP = paths.DIR_26D / "26d_fall_2005_09_map.png"
# 1.5.0 (Martin, 2026-11-29: "the high period is not uniform and ... the wells behind the coast recover"): the same wells
# year by year, each spring as its departure from the well's own pre-window mean, and the recovery after the lowest
# network spring. FALL_RECOVERY_MIN_SPRINGS springs after that year admit a well to the recovery.
FALL_RECOVERY_MIN_SPRINGS = 5
OUT_26D_FALL_BY_YEAR = paths.DIR_26D / "26d_fall_2005_09_by_year.csv"
OUT_26D_FALL_TIMELINE = paths.DIR_26D / "26d_fall_2005_09_timeline.png"
# 1.6.0 (Martin, 2026-11-29: "list what we have tried to explain this phenomena and why it is unexplained"): the
# three tests the write-up rests on. Winter effective rainfall is P - PET over config.WINTER_RECHARGE_MONTHS ending
# in the spring's year; a well's own post-window relation of spring level on it predicts its pre-window springs.
OUT_26D_FALL_CLIMATE = paths.DIR_26D / "26d_fall_2005_09_climate.csv"
# 1.7.0 (Martin, 2026-11-29: "include why we can rule out measurement error"; "show me a map of the drop"): the tests a
# measurement fault would fail, and three maps on one colour scale: the drop into the lowest spring, what remains after
# it, and the 2006-09 excess over what the rain predicts. The two sets of wells are named by their prefix: CEH, and NW
# (the older pipes of the CCW network). FALL_PROTOCOL_START: from this year every month is one end-of-month reading.
FALL_PROTOCOL_START = 2007
OUT_26D_FALL_PANELS = paths.DIR_26D / "26d_fall_2005_09_panels.png"
# 1.8.0 (Martin, 2026-11-29: "Add the pipeline number"): the order in which the 2009 step reached the wells. The step
# dates are Script 25's single-step fits (25_21, the wells whose first step falls in 2009); the lake is the feature
# of data/geo/Features.kml whose name matches FALL_LAKE_NAME_PATTERN (map_utils reads it the same way).
FALL_LAKE_NAME_PATTERN = "llyn|rhos"
OUT_26D_FALL_STEP_ORDER = paths.DIR_26D / "26d_fall_2009_step_order.csv"


def plot_fall_map(fw: pd.DataFrame, out_path, y0: int, y1: int, ly0: int) -> None:
    """The step in the mean spring level, mean y0..y1 minus mean ly0..y0-1, at every well that has both, interpolated
    piecewise-linearly between the wells (map_utils.add_idw_surface, method "linear", as the coefficient and S_a
    maps), over the hillshade, with each well's value labelled and its marker by group."""
    from matplotlib.colors import TwoSlopeNorm
    from matplotlib.lines import Line2D
    from utils.map_utils import load_dem_hillshade, add_kml_features, add_en_axes, add_idw_surface
    from utils.config import CLUSTER_COLOURS, CLUSTER_LABELS, CLUSTER_MARKERS
    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white", dpi=200)
    add_en_axes(ax)
    _, dem_loaded, *_ = load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
    if not dem_loaded:
        ax.set_facecolor("#EEF2F6")
    hi = float(max(fw["step_m"].abs().max(), 0.05)); lo = -hi   # symmetric: a small rise must not read as a large one
    mesh, gx, gy, surf = add_idw_surface(ax, fw, "step_m", easting_col="E", northing_col="N",
                                         cmap=plt.get_cmap("RdBu"), norm=TwoSlopeNorm(vmin=lo, vcenter=0.0, vmax=hi),
                                         alpha=0.65, zorder=2, apply_site_mask=True)
    cl = ax.contour(gx, gy, surf, levels=8, colors="white", linewidths=0.6, alpha=0.6, zorder=3)
    ax.clabel(cl, fmt="%.2f", fontsize=7, colors="white")
    feats = []
    try:
        feats = add_kml_features(ax, paths.DATA_DIR)
    except Exception as e:   # noqa: BLE001 - the map stands without the overlays
        note(f"KML features failed: {e}")
    fig.colorbar(mesh, ax=ax, fraction=0.025, pad=0.01, shrink=0.75).set_label(
        f"Change in mean spring level, {y0}\u2013{y1} minus {ly0}\u2013{y0 - 1} (m; negative = fall)", labelpad=10)
    handles = []
    for cid, g in fw.groupby("Cluster", dropna=False):
        if pd.isna(cid):
            ax.scatter(g["E"], g["N"], c="#BBBBBB", s=55, marker="o", edgecolors="black", linewidths=0.6, zorder=5)
            handles.append(Line2D([0], [0], marker="o", color="w", markerfacecolor="#BBBBBB", markeredgecolor="black",
                                  markersize=9, label="extended network"))
            continue
        cid = int(cid)
        ax.scatter(g["E"], g["N"], c=CLUSTER_COLOURS[cid], s=70, marker=CLUSTER_MARKERS[cid], edgecolors="black",
                   linewidths=0.7, zorder=5)
        handles.append(Line2D([0], [0], marker=CLUSTER_MARKERS[cid], color="w", markerfacecolor=CLUSTER_COLOURS[cid],
                              markeredgecolor="black", markersize=10, label=CLUSTER_LABELS[cid]))
    for _, r in fw.iterrows():
        ax.annotate(f"{r['step_m']:+.2f}", (r["E"], r["N"]), xytext=(4, 4), textcoords="offset points", fontsize=9,
                    color="#111111", zorder=6)
    lg = ax.legend(handles=handles, loc="lower left", title="Group", fontsize=8, framealpha=0.95); ax.add_artist(lg)
    if feats:
        dedup = {h.get_label(): h for h in feats}
        ax.legend(handles=list(dedup.values()), title="Site Features", loc="upper left", fontsize=8, framealpha=0.95)
    ax.set_title(f"The fall in the mean spring level: mean {y0}\u2013{y1} minus mean {ly0}\u2013{y0 - 1}, "
                 f"{len(fw)} wells\nlinear interpolation between the wells; spring = mean spring level (MSL) of van Willegen et al. (2025)",
                 fontweight="bold", fontsize=11)
    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


def plot_fall_panels(panels, out_path, suptitle: str) -> None:
    """Three surfaces side by side, each on its own symmetric colour scale (red below, blue above), interpolated as
    plot_fall_map does; each panel a (DataFrame with E, N, value, Cluster; title; colour-bar label) triple."""
    from matplotlib.colors import TwoSlopeNorm
    from utils.map_utils import load_dem_hillshade, add_kml_features, add_en_axes, add_idw_surface
    from utils.config import CLUSTER_COLOURS, CLUSTER_MARKERS
    fig, axes = plt.subplots(1, len(panels), figsize=(6.6 * len(panels), 6.6), facecolor="white", dpi=200,
                             layout="constrained")
    E0 = min(df["E"].min() for df, *_ in panels) - 500; E1 = max(df["E"].max() for df, *_ in panels) + 500
    N0 = min(df["N"].min() for df, *_ in panels) - 450; N1 = max(df["N"].max() for df, *_ in panels) + 450
    for ax, (df, title, cblab) in zip(axes, panels):
        hi = float(max(df["value"].abs().max(), 0.05))
        add_en_axes(ax)
        load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
        mesh, gx, gy, surf = add_idw_surface(ax, df, "value", easting_col="E", northing_col="N",
                                             cmap=plt.get_cmap("RdBu"), norm=TwoSlopeNorm(vmin=-hi, vcenter=0.0, vmax=hi),
                                             alpha=0.7, zorder=2, apply_site_mask=True)
        try:
            add_kml_features(ax, paths.DATA_DIR)
        except Exception as e:   # noqa: BLE001 - the map stands without the overlays
            note(f"KML features failed: {e}")
        if ax.get_legend() is not None:
            ax.get_legend().remove()
        for _, r in df.iterrows():
            cid = r.get("Cluster")
            if pd.isna(cid):
                ax.scatter(r["E"], r["N"], c="#BBBBBB", s=45, marker="o", edgecolors="black", linewidths=0.5, zorder=5)
            else:
                ax.scatter(r["E"], r["N"], c=CLUSTER_COLOURS[int(cid)], s=55, marker=CLUSTER_MARKERS[int(cid)],
                           edgecolors="black", linewidths=0.6, zorder=5)
            ax.annotate(f"{r['value']:+.2f}", (r["E"], r["N"]), xytext=(3, 3), textcoords="offset points", fontsize=8.5,
                        zorder=6, bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.6))
        ax.set_xlim(E0, E1); ax.set_ylim(N0, N1); ax.set_aspect("equal")
        ax.set_title(title, fontsize=11, loc="left")
        fig.colorbar(mesh, ax=ax, orientation="horizontal", fraction=0.05, pad=0.02, aspect=35).set_label(cblab, fontsize=9)
    fig.suptitle(suptitle, fontsize=12)
    render_figure(fig, out_path)
    plt.close(fig)


def plot_fall_timeline(an: pd.DataFrame, med: pd.DataFrame, out_path, y0: int, ly0: int, lo_year: int,
                       cut: float) -> None:
    """Each well's spring level as its departure from its own ly0..y0-1 mean, coloured by distance from the coast, with
    the median of the nearer and the farther half (split at `cut`) drawn bold."""
    fig, ax = plt.subplots(figsize=(8.0, 4.6))
    norm = matplotlib.colors.Normalize(vmin=float(an["dist_coast_m"].min()), vmax=float(an["dist_coast_m"].max()))
    cmap = plt.get_cmap("viridis")
    for _w, g in an.groupby("well"):
        g = g.sort_values("hydro_year")
        ax.plot(g["hydro_year"], g["anomaly_m"], "-", lw=0.7, alpha=0.45, color=cmap(norm(g["dist_coast_m"].iloc[0])))
    for half, sty in (("nearer", dict(color="tab:red", marker="o")), ("farther", dict(color="tab:blue", marker="s"))):
        m = med[med["half"] == half].sort_values("hydro_year")
        ax.plot(m["hydro_year"], m["median_anomaly_m"], "-", lw=2.4, ms=5,
                label=f"median, {half} half ({'<=' if half == 'nearer' else '>'} {cut:.0f} m from the shore)", **sty)
    ax.axhline(0, color="0.3", lw=0.8)
    ax.axvspan(ly0 - 0.5, y0 - 0.5, color="0.9", zorder=0)
    ax.axvline(lo_year, color="0.5", ls=":", lw=1)
    ax.text(lo_year, ax.get_ylim()[1], f" lowest spring {lo_year}", va="top", fontsize=8, color="0.3")
    ax.set_xlabel("year of the spring")
    ax.set_ylabel(f"spring level minus the well's {ly0}\u2013{y0 - 1} mean (m)")
    ax.set_title(f"The fall after {y0 - 1}, well by well: {an['well'].nunique()} wells, shaded {ly0}\u2013{y0 - 1}; "
                 "spring = MSL of van Willegen et al. (2025)", fontsize=9)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    cb = fig.colorbar(sm, ax=ax, pad=0.01)
    cb.set_label("distance from the shore (m)", fontsize=8)
    ax.legend(fontsize=8, loc="lower left", frameon=False)
    ax.grid(alpha=0.3)
    render_figure(fig, out_path)
    plt.close(fig)


def _slope(years, values):
    """OLS slope in mm/yr and its p; NaN when fewer than three points."""
    if len(years) < 3:
        return np.nan, np.nan
    t = stats.linregress(years, values)
    return t.slope * 1000.0, t.pvalue


def _sign_p(k: int, n: int) -> float:
    return float(stats.binomtest(int(k), int(n)).pvalue) if n else np.nan


def per_well_slopes(annual: pd.DataFrame, years: list[int], min_years: int) -> pd.DataFrame:
    """One row per well with at least min_years valid years among `years`."""
    rows = []
    a = annual[annual["hydro_year"].isin(years)]
    for well, g in a.groupby("well"):
        g = g.sort_values("hydro_year")
        if len(g) < min_years:
            continue
        y = g["hydro_year"].to_numpy(float)
        r = {"well": well, "n_years": len(g), "first_year": int(y.min()), "last_year": int(y.max())}
        for q in QUANTITIES:
            r[f"{q}_mm_yr"], r[f"{q}_p"] = _slope(y, g[q].to_numpy(float))
        r["gap_theil_sen_mm_yr"] = float(stats.theilslopes(g["gap"].to_numpy(float), y)[0]) * 1000.0
        r["gap_mean_m"] = float(g["gap"].mean())
        rows.append(r)
    return pd.DataFrame(rows)


def summarise(w: pd.DataFrame, label: str) -> dict:
    n = len(w)
    k = int((w["gap_mm_yr"] > 0).sum())
    return {"group": label, "n_wells": n,
            "spring_median_mm_yr": float(w["spring_mm_yr"].median()) if n else np.nan,
            "summer_min_median_mm_yr": float(w["summer_min_mm_yr"].median()) if n else np.nan,
            "gap_median_mm_yr": float(w["gap_mm_yr"].median()) if n else np.nan,
            "gap_theil_sen_median_mm_yr": float(w["gap_theil_sen_mm_yr"].median()) if n else np.nan,
            "n_gap_widening": k, "n_gap_widening_p05": int(((w["gap_mm_yr"] > 0) & (w["gap_p"] < 0.05)).sum()),
            "sign_test_p": _sign_p(k, n),
            "gap_mean_median_m": float(w["gap_mean_m"].median()) if n else np.nan,
            # 1.1.0 (Martin 2026-11-28): how many wells fall, and how many of those falls are significant
            "n_spring_falling": int((w["spring_mm_yr"] < 0).sum()) if n else 0,
            "n_spring_falling_p05": int(((w["spring_mm_yr"] < 0) & (w["spring_p"] < 0.05)).sum()) if n else 0,
            "n_summer_min_falling": int((w["summer_min_mm_yr"] < 0).sum()) if n else 0,
            "n_summer_min_falling_p05": int(((w["summer_min_mm_yr"] < 0) & (w["summer_min_p"] < 0.05)).sum()) if n else 0}


def summer_minima(fill_dry: bool) -> tuple[pd.DataFrame, int]:
    """The summer minimum of each well and year: the lowest of the config.SUMMER_MINIMUM_MONTHS monthly levels of that
    year, admitted only when every one of those months has a value. The months are the bucketed labels Script 26 and
    every other script use (D-207), so the summer of year y follows the spring Script 26 assigns to year y.
    fill_dry: a month with no reading because the well was dry (01_dry_depths.csv) enters as its bound, -dry depth."""
    lv = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    lv.columns = [str(c).lower().strip() for c in lv.columns]
    n_filled = 0
    if fill_dry:
        dry = pd.read_csv(paths.INT_DRY_DEPTHS, parse_dates=["month"])
        dry["well"] = dry["well"].astype(str).str.lower().str.strip()
        for r in dry.itertuples(index=False):
            if r.well in lv.columns and r.month in lv.index and pd.isna(lv.at[r.month, r.well]):
                lv.at[r.month, r.well] = -float(r.dry_depth_m)
                n_filled += 1
    months = list(config.SUMMER_MINIMUM_MONTHS)
    summer = lv[lv.index.month.isin(months)]
    rows = []
    for y, block in summer.groupby(summer.index.year):
        complete = block.notna().sum() == len(months)
        mins = block.min()
        rows += [(well, int(y), float(mins[well])) for well in complete.index[complete]]
    return pd.DataFrame(rows, columns=["well", "hydro_year", "summer_min"]), n_filled


def main() -> int:
    banner(SCRIPT_ID, "Spring level against summer minimum since 2010 (D-347 (4))", VERSION)
    paths.DIR_26D.mkdir(parents=True, exist_ok=True)
    rpt = ReportNumbers()
    lines = [f"Script 26d v{VERSION}: spring level against summer minimum (D-347 (4) Note)", ""]

    phase(1, "Load Script 26's annual table and the groups")
    raw = pd.read_csv(paths.OUT_26_ANNUAL_PER_WELL)
    raw["well"] = raw["well"].astype(str).str.lower().str.strip()
    truthy = lambda s: s.astype(str).str.lower().isin({"true", "1", "1.0"})
    spring = raw[truthy(raw["valid"])][["well", "hydro_year", "MSL_m_bg"]].rename(columns={"MSL_m_bg": "spring"})
    # The summer minimum is read from the monthly levels, not from Script 26's MIN_m_bg: Script 26's minimum spans its
    # May-to-April year, so the latest summer cannot enter until that year closes. "hydro_year" is the spring's year.
    summer, _ = summer_minima(fill_dry=False)
    annual = spring.merge(summer, on=["well", "hydro_year"], how="inner")
    annual["gap"] = annual["spring"] - annual["summer_min"]
    y0 = int(pd.Timestamp(config.RECORD_FIT_START).year)
    y1 = int(min(summer["hydro_year"].max(), spring["hydro_year"].max()))
    years = list(range(y0, y1 + 1))
    cs = pd.read_csv(paths.INT_CLUSTER_STATS)
    cs["well"] = cs["Name_Original"].astype(str).str.lower().str.strip()
    cs["cluster_level"] = in_cluster_level(cs).to_numpy()
    group = dict(zip(cs["well"], pd.to_numeric(cs["Cluster"], errors="coerce")))
    level = dict(zip(cs["well"], cs["cluster_level"]))
    info(f"window {y0}-{y1} ({len(years)} years); panel rule: both valid in >= {config.SPRING_SUMMER_GAP_MIN_YEARS}")

    phase(2, "Per-well slopes and group summaries")
    w = per_well_slopes(annual, years, config.SPRING_SUMMER_GAP_MIN_YEARS)
    w["group_id"] = w["well"].map(group)
    w["cluster_level"] = w["well"].map(level).fillna(False).astype(bool)
    w["group"] = w["group_id"].map(lambda g: config.CLUSTER_SHORT.get(int(g), "") if pd.notna(g) else "")
    w.sort_values(["group_id", "well"]).to_csv(paths.OUT_26D_PER_WELL, index=False)
    saved(paths.OUT_26D_PER_WELL)
    summ = [summarise(w, "network")]
    for gid in sorted(config.CLUSTER_SHORT):
        summ.append(summarise(w[(w["group_id"] == gid) & w["cluster_level"]], config.CLUSTER_SHORT[gid]))
    S = pd.DataFrame(summ)
    S.to_csv(paths.OUT_26D_GROUP_SUMMARY, index=False)
    saved(paths.OUT_26D_GROUP_SUMMARY)
    net = S.iloc[0]
    result("network", f"{int(net.n_wells)} wells: spring {net.spring_median_mm_yr:+.1f}, summer minimum "
           f"{net.summer_min_median_mm_yr:+.1f}, gap {net.gap_median_mm_yr:+.1f} mm/yr; widening at "
           f"{int(net.n_gap_widening)} (sign p = {net.sign_test_p:.2g})")
    for r in S.itertuples(index=False):
        tag = r.group
        rpt.add(f"gap_n_wells · {tag}", r.n_wells, unit="wells",
                note=f"{tag}: wells with spring level and summer minimum both valid in >= {config.SPRING_SUMMER_GAP_MIN_YEARS} "
                     f"of the {len(years)} years {y0}-{y1}" + ("" if tag == "network" else ", cluster-level wells (D-348)"))
        for col, unit, what in (("spring_median_mm_yr", "mm/yr", "median per-well OLS slope of the spring level"),
                                ("summer_min_median_mm_yr", "mm/yr", "median per-well OLS slope of the summer minimum"),
                                ("gap_median_mm_yr", "mm/yr", "median per-well OLS slope of the gap (spring minus summer minimum)"),
                                ("gap_theil_sen_median_mm_yr", "mm/yr", "median per-well Theil-Sen slope of the gap"),
                                ("n_gap_widening", "wells", "wells whose gap slope is positive"),
                                ("n_gap_widening_p05", "wells", "wells whose gap slope is positive with p < 0.05"),
                                ("sign_test_p", "", "two-sided sign test on the count of widening gaps"),
                                ("gap_mean_median_m", "m", "median over wells of the mean gap")):
            rpt.add(f"gap_{col} · {tag}", getattr(r, col), unit=unit, note=f"{tag}, {y0}-{y1}: {what}")
    lines.append(f"Window {y0}-{y1}; panel: both valid in >= {config.SPRING_SUMMER_GAP_MIN_YEARS} years.")
    lines.append(S.round(4).to_string(index=False))

    phase(3, "Year by year (network panel)")
    a = annual[annual["well"].isin(w["well"]) & annual["hydro_year"].isin(years)]
    by = (a.groupby("hydro_year").agg(n_wells=("well", "size"), spring_median_m=("spring", "median"),
                                      summer_min_median_m=("summer_min", "median"), gap_median_m=("gap", "median"))
          .reset_index())
    by.to_csv(paths.OUT_26D_BY_YEAR, index=False)
    saved(paths.OUT_26D_BY_YEAR)
    lo_year = int(by.loc[by["spring_median_m"].idxmin(), "hydro_year"])
    hi_year = int(by.loc[by["spring_median_m"].idxmax(), "hydro_year"])
    smin_range = (float(by["summer_min_median_m"].min()), float(by["summer_min_median_m"].max()))
    spring_range = (float(by["spring_median_m"].min()), float(by["spring_median_m"].max()))
    r_gap_spring = float(stats.pearsonr(by["spring_median_m"], by["gap_median_m"])[0])
    result("lowest / highest network spring", f"{lo_year} / {hi_year}")
    result("summer-minimum median range", f"{smin_range[0]:.2f} to {smin_range[1]:.2f} m; spring {spring_range[0]:.2f} to {spring_range[1]:.2f} m")
    rpt.add("gap_lowest_spring_year", lo_year, unit="year", note="hydrological year of the lowest network-median spring level (26d_by_year.csv)")
    rpt.add("gap_highest_spring_year", hi_year, unit="year", note="hydrological year of the highest network-median spring level")
    rpt.add("gap_summer_min_median_lo_m", smin_range[0], note="lowest annual network-median summer minimum, m below ground (negative down)")
    rpt.add("gap_summer_min_median_hi_m", smin_range[1], note="highest annual network-median summer minimum")
    rpt.add("gap_spring_median_lo_m", spring_range[0], note="lowest annual network-median spring level")
    rpt.add("gap_spring_median_hi_m", spring_range[1], note="highest annual network-median spring level")
    rpt.add("gap_lowest_spring_year_gap_m", float(by.loc[by["hydro_year"] == lo_year, "gap_median_m"].iloc[0]),
            note="network-median gap in the year of the lowest spring")
    rpt.add("gap_vs_spring_r_by_year", r_gap_spring, unit="",
            note="Pearson r, annual network-median gap against annual network-median spring level")
    lines += ["", f"Year by year: lowest spring {lo_year}, highest {hi_year}; r(gap, spring) = {r_gap_spring:.2f}",
              by.round(3).to_string(index=False)]

    phase(4, "Robustness: the years that carry the trend")
    tests = [("all years", years),
             (f"without {lo_year}", [y for y in years if y != lo_year]),
             (f"without {lo_year} and {hi_year}", [y for y in years if y not in (lo_year, hi_year)]),
             (f"from {y0 + 3}", [y for y in years if y >= y0 + 3])]
    # 1.1.0 (Martin 2026-11-28, "shouldnt it be the post 2010 record?"): the same tests for every group, on its
    # cluster-level wells, so Table 7 can carry them; the network rows and their keys are unchanged.
    keys = ("all", "without_lowest", "without_lowest_highest", "from_plus3")
    panels = [("network", set(w["well"]))] + [
        (config.CLUSTER_SHORT[gid], set(w.loc[(w["group_id"] == gid) & w["cluster_level"], "well"]))
        for gid in sorted(config.CLUSTER_SHORT)]
    rob = []
    for tag, wells in panels:
        for key, (label, ys) in zip(keys, tests):
            ww = per_well_slopes(annual[annual["well"].isin(wells)], ys, 3)
            s = summarise(ww, tag); s["key"] = key; s["test"] = label; s["years"] = f"{min(ys)}-{max(ys)} ({len(ys)})"
            rob.append(s)
    R = pd.DataFrame(rob)[["group", "key", "test", "years", "n_wells", "spring_median_mm_yr", "summer_min_median_mm_yr",
                          "gap_median_mm_yr", "n_gap_widening", "sign_test_p", "n_spring_falling", "n_spring_falling_p05",
                          "n_summer_min_falling", "n_summer_min_falling_p05"]]
    R.to_csv(paths.OUT_26D_ROBUSTNESS, index=False)
    saved(paths.OUT_26D_ROBUSTNESS)
    # 1.2.0 (Paper 1 Table 7, Martin 2026-11-28): one row per group, the whole window beside the window without its
    # lowest and highest spring years; the groups first (cluster-level wells), the network last.
    _T = []
    for tag in [config.CLUSTER_SHORT[g] for g in sorted(config.CLUSTER_SHORT)] + ["network"]:
        _a = R[(R["group"] == tag) & (R["key"] == "all")].iloc[0]
        _b = R[(R["group"] == tag) & (R["key"] == "without_lowest_highest")].iloc[0]
        _gid = next((g for g, t in config.CLUSTER_SHORT.items() if t == tag), None)
        _T.append({"group": tag, "label": config.CLUSTER_LABELS[_gid] if _gid else "Network",
                   "n_wells": int(_a["n_wells"]),
                   "spring_mm_yr": _a["spring_median_mm_yr"], "summer_min_mm_yr": _a["summer_min_median_mm_yr"],
                   "gap_mm_yr": _a["gap_median_mm_yr"],
                   "spring_mm_yr_without": _b["spring_median_mm_yr"],
                   "summer_min_mm_yr_without": _b["summer_min_median_mm_yr"], "gap_mm_yr_without": _b["gap_median_mm_yr"],
                   "without_years": f"{lo_year};{hi_year}"})
    pd.DataFrame(_T).to_csv(paths.OUT_26D_TABLE, index=False)
    saved(paths.OUT_26D_TABLE)
    for r in R.itertuples(index=False):
        sfx = "" if r.group == "network" else f" · {r.group}"
        if r.group == "network":
            result(r.test, f"gap {r.gap_median_mm_yr:+.1f} mm/yr; widening {int(r.n_gap_widening)}/{int(r.n_wells)} "
                           f"(p = {r.sign_test_p:.2g}); summer minimum {r.summer_min_median_mm_yr:+.1f}, falling at "
                           f"{int(r.n_summer_min_falling)} ({int(r.n_summer_min_falling_p05)} with p < 0.05)")
        for col, unit in (("spring_median_mm_yr", "mm/yr"), ("summer_min_median_mm_yr", "mm/yr"),
                          ("gap_median_mm_yr", "mm/yr"), ("n_gap_widening", "wells"), ("n_wells", "wells"), ("sign_test_p", ""),
                          ("n_spring_falling", "wells"), ("n_spring_falling_p05", "wells"),
                          ("n_summer_min_falling", "wells"), ("n_summer_min_falling_p05", "wells")):
            rpt.add(f"gap_robust_{r.key}_{col}{sfx}", getattr(r, col), unit=unit,
                    note=f"{r.group} panel{'' if r.group == 'network' else ' (cluster-level wells)'}, {r.test} ({r.years}): {col}")
    lines += ["", "Robustness (network and group panels, per-well OLS):", R.round(4).to_string(index=False)]

    phase(5, "Dry summers as bounds (sensitivity)")
    sdry, n_filled = summer_minima(fill_dry=True)
    db = spring.merge(sdry, on=["well", "hydro_year"], how="inner")
    db["gap"] = db["spring"] - db["summer_min"]
    wd = per_well_slopes(db, years, config.SPRING_SUMMER_GAP_MIN_YEARS)
    sd = summarise(wd, "network")
    n_dry_wells = int(pd.read_csv(paths.INT_DRY_DEPTHS).assign(m=lambda d: pd.to_datetime(d["month"]))
                      .query("m.dt.year >= @y0 and m.dt.month in @config.SUMMER_MINIMUM_MONTHS", engine="python")["well"].nunique())
    result("dry as bound", f"{sd['n_wells']} wells: gap {sd['gap_median_mm_yr']:+.1f} mm/yr; widening {sd['n_gap_widening']}/{sd['n_wells']}")
    rpt.add("gap_drybound_n_wells", sd["n_wells"], unit="wells", note="panel with each dry summer month entered as its bound (-dry depth)")
    rpt.add("gap_drybound_gap_median_mm_yr", sd["gap_median_mm_yr"], unit="mm/yr", note="median per-well gap slope, dry months as bounds")
    rpt.add("gap_drybound_n_gap_widening", sd["n_gap_widening"], unit="wells", note="wells whose gap widens, dry months as bounds")
    rpt.add("gap_n_wells_dry_summer", n_dry_wells, unit="wells", note=f"wells with a dry summer month from {y0} (01_dry_depths.csv)")
    lines += ["", f"Dry summers as bounds: {n_filled} dry months filled; {n_dry_wells} wells with a dry summer month from {y0}; "
              f"{sd['n_wells']} wells, gap {sd['gap_median_mm_yr']:+.1f} mm/yr, widening {sd['n_gap_widening']}/{sd['n_wells']}"]

    phase(6, "Long record: the 2009 step against a trend")
    ly = list(range(config.SPRING_SUMMER_GAP_LONG_START, y1 + 1))
    lw = per_well_slopes(annual, ly, config.SPRING_SUMMER_GAP_LONG_MIN_YEARS)
    lw = lw[lw["first_year"] <= config.SPRING_SUMMER_GAP_LONG_START + 2]
    la = annual[annual["well"].isin(lw["well"])]
    pre = la[la["hydro_year"] < y0].groupby("well")[list(QUANTITIES)].mean()
    post = la[la["hydro_year"] >= y0].groupby("well")[list(QUANTITIES)].mean()
    step = (post - pre).dropna()
    L = pd.DataFrame([{"n_wells": len(lw),
                       **{f"{q}_median_mm_yr": float(lw[f"{q}_mm_yr"].median()) for q in QUANTITIES},
                       "n_gap_widening": int((lw["gap_mm_yr"] > 0).sum()),
                       "sign_test_p": _sign_p(int((lw["gap_mm_yr"] > 0).sum()), len(lw)),
                       **{f"{q}_step_median_m": float(step[q].median()) for q in QUANTITIES},
                       "n_step_wells": len(step)}])
    L.to_csv(paths.OUT_26D_LONG_RECORD, index=False)
    saved(paths.OUT_26D_LONG_RECORD)
    l = L.iloc[0]
    result("long record", f"{int(l.n_wells)} wells {ly[0]}-{y1}: summer minimum {l.summer_min_median_mm_yr:+.1f} mm/yr; "
           f"step {y0}-{y1} minus {ly[0]}-{y0 - 1}: spring {l.spring_step_median_m:+.2f}, summer minimum "
           f"{l.summer_min_step_median_m:+.2f}, gap {l.gap_step_median_m:+.2f} m")
    for col in L.columns:
        unit = "wells" if col.startswith("n_") else ("m" if col.endswith("_m") else ("mm/yr" if col.endswith("mm_yr") else ""))
        rpt.add(f"gap_long_{col}", float(l[col]), unit=unit,
                note=f"wells read from {ly[0]} (>= {config.SPRING_SUMMER_GAP_LONG_MIN_YEARS} valid years, first by "
                     f"{config.SPRING_SUMMER_GAP_LONG_START + 2}), {ly[0]}-{y1}; *_step_*: mean {y0}-{y1} minus mean {ly[0]}-{y0 - 1}")
    lines += ["", "Long record:", L.round(4).to_string(index=False)]
    # 1.3.0 (Martin, 2026-11-28: "I don't think it was site-wide. I think it was increased nearer the coast. Is this
    # true?"): the step against distance from the coast, per well, over the same long-record wells.
    loc = pd.read_csv(paths.INT_LOCATIONS)
    loc["well"] = loc["Match_ID"].astype(str).str.lower().str.strip()
    sd_ = step.join(loc.set_index("well")["dist_coast_m"], how="inner").dropna(subset=["dist_coast_m"])
    cut = float(sd_["dist_coast_m"].median())
    lines += ["", f"Long-record step against distance from the coast ({len(sd_)} wells; split at the median, {cut:.0f} m):"]
    for q in ("spring", "summer_min"):
        rho, pv = stats.spearmanr(sd_["dist_coast_m"], sd_[q])
        near = float(sd_.loc[sd_["dist_coast_m"] <= cut, q].median()); far = float(sd_.loc[sd_["dist_coast_m"] > cut, q].median())
        note_ = (f"long-record wells ({len(sd_)}), step mean {y0}-{y1} minus mean {ly[0]}-{y0 - 1} against "
                 f"01_locations dist_coast_m; halves split at the median distance {cut:.0f} m")
        rpt.add(f"gap_long_{q}_step_coast_rho", float(rho), unit="", note="Spearman, " + note_)
        rpt.add(f"gap_long_{q}_step_coast_p", float(pv), unit="", note="Spearman p, " + note_)
        rpt.add(f"gap_long_{q}_step_near_half_m", near, unit="m", note="median step, nearer half, " + note_)
        rpt.add(f"gap_long_{q}_step_far_half_m", far, unit="m", note="median step, farther half, " + note_)
        lines.append(f"  {q}: Spearman rho {rho:+.2f} (p {pv:.4f}); median step nearer half {near:+.2f} m, "
                     f"farther half {far:+.2f} m")
    rpt.add("gap_long_step_coast_split_m", cut, unit="m", note="median distance from the coast of the long-record wells")
    lines += [sd_.sort_values("dist_coast_m").round(3).to_string()]

    phase("6b", "The 2005-09 fall as a surface (1.4.0)")
    sp_all = spring.dropna(subset=["spring"])
    pre_n = sp_all[sp_all["hydro_year"] < y0].groupby("well")["spring"].agg(["mean", "size"])
    post_n = sp_all[sp_all["hydro_year"] >= y0].groupby("well")["spring"].agg(["mean", "size"])
    fw = pre_n.join(post_n, lsuffix="_pre", rsuffix="_post", how="inner")
    fw = fw[(fw["size_pre"] >= FALL_MAP_MIN_PRE_SPRINGS) & (fw["size_post"] >= FALL_MAP_MIN_POST_SPRINGS)]
    fw = fw.assign(step_m=fw["mean_post"] - fw["mean_pre"]).join(
        loc.set_index("well")[["E", "N", "dist_coast_m"]], how="inner").dropna(subset=["E", "N"])
    cs_ = cs.assign(well=cs["Match_ID"].astype(str).str.lower().str.strip()).set_index("well")
    fw = fw.join(cs_[["Hydro_Cluster", "Cluster", "Cluster_Label"]], how="left")
    fw.index.name = "well"
    fw.rename(columns={"size_pre": "n_springs_pre", "size_post": "n_springs_post", "mean_pre": "spring_mean_pre_m",
                       "mean_post": "spring_mean_post_m"}).round(4).to_csv(OUT_26D_FALL_PER_WELL)
    saved(OUT_26D_FALL_PER_WELL)
    lyf = int(sp_all["hydro_year"].min())
    rho, pv = stats.spearmanr(fw["dist_coast_m"], fw["step_m"])
    cutf = float(fw["dist_coast_m"].median())
    nearf = float(fw.loc[fw["dist_coast_m"] <= cutf, "step_m"].median())
    farf = float(fw.loc[fw["dist_coast_m"] > cutf, "step_m"].median())
    nf = (f"every well with >= {FALL_MAP_MIN_PRE_SPRINGS} springs before {y0} and >= {FALL_MAP_MIN_POST_SPRINGS} from it; "
          f"step = mean spring level {y0}-{y1} minus {lyf}-{y0 - 1}; halves split at the median distance {cutf:.0f} m")
    rpt.add("fall_map_n_wells", len(fw), unit="wells", note=nf)
    rpt.add("fall_map_step_median_m", float(fw["step_m"].median()), unit="m", note=nf)
    rpt.add("fall_map_step_coast_rho", float(rho), unit="", note="Spearman against dist_coast_m, " + nf)
    rpt.add("fall_map_step_coast_p", float(pv), unit="", note="Spearman p, " + nf)
    rpt.add("fall_map_step_near_half_m", nearf, unit="m", note="median step, nearer half, " + nf)
    rpt.add("fall_map_step_far_half_m", farf, unit="m", note="median step, farther half, " + nf)
    rpt.add("fall_map_split_m", cutf, unit="m", note=nf)
    result("2005-09 fall", f"{len(fw)} wells; median step {fw['step_m'].median():+.2f} m; Spearman with distance "
           f"from the coast {rho:+.2f} (p {pv:.4f}); nearer half {nearf:+.2f}, farther half {farf:+.2f} m")
    plot_fall_map(fw.reset_index(), OUT_26D_FALL_MAP, y0, y1, lyf)
    saved(OUT_26D_FALL_MAP)
    lines += ["", f"2005-09 fall as a surface: {len(fw)} wells, Spearman {rho:+.2f} (p {pv:.4f}); nearer half "
              f"{nearf:+.2f} m, farther half {farf:+.2f} m"]

    phase("6c", "The 2005-09 fall year by year, and the recovery (1.5.0)")
    an = sp_all[sp_all["well"].isin(fw.index)].merge(fw[["mean_pre", "dist_coast_m"]].rename(columns={"mean_pre": "pre"}).reset_index(), on="well")
    an = an.assign(anomaly_m=an["spring"] - an["pre"], half=np.where(an["dist_coast_m"] <= cutf, "nearer", "farther"))
    med = (an.groupby(["hydro_year", "half"])
             .agg(n_wells=("well", "nunique"), median_anomaly_m=("anomaly_m", "median"), median_spring_m=("spring", "median"))
             .reset_index())
    med.round(4).to_csv(OUT_26D_FALL_BY_YEAR, index=False)
    saved(OUT_26D_FALL_BY_YEAR)
    nr = (f"the {len(fw)} fall-map wells; each spring minus the well's own {lyf}-{y0 - 1} mean; halves split at "
          f"{cutf:.0f} m from the shore; lowest network spring {lo_year} (gap_lowest_spring_year)")
    for half in ("nearer", "farther"):
        lo_ = med[(med["half"] == half) & (med["hydro_year"] == lo_year)]
        rpt.add(f"fall_low_{half}_half_m", float(lo_["median_anomaly_m"].iloc[0]), unit="m",
                note=f"median departure in {lo_year}, {half} half; " + nr)
    after = an[an["hydro_year"] > lo_year].groupby("well").agg(n=("anomaly_m", "size"), rec=("anomaly_m", "mean"),
                                                               d=("dist_coast_m", "first"))
    after = after[after["n"] >= FALL_RECOVERY_MIN_SPRINGS]
    rho_r, p_r = stats.spearmanr(after["d"], after["rec"])
    near_r = float(after.loc[after["d"] <= cutf, "rec"].median())
    far_r = float(after.loc[after["d"] > cutf, "rec"].median())
    na = (f"after the lowest spring: each well's mean departure over {lo_year + 1}-{y1} (>= {FALL_RECOVERY_MIN_SPRINGS} "
          "springs); " + nr)
    rpt.add("fall_after_low_n_wells", len(after), unit="wells", note=na)
    rpt.add("fall_after_low_nearer_half_m", near_r, unit="m", note="median, nearer half; " + na)
    rpt.add("fall_after_low_farther_half_m", far_r, unit="m", note="median, farther half; " + na)
    rpt.add("fall_after_low_coast_rho", float(rho_r), unit="", note="Spearman against dist_coast_m; " + na)
    rpt.add("fall_after_low_coast_p", float(p_r), unit="", note="Spearman p; " + na)
    result("2005-09 fall, after the lowest spring", f"{len(after)} wells, {lo_year + 1}-{y1}: nearer half "
           f"{near_r:+.2f} m, farther half {far_r:+.2f} m below their {lyf}-{y0 - 1} mean; Spearman {rho_r:+.2f} "
           f"(p {p_r:.4f})")
    lines += ["", f"2005-09 fall year by year ({lyf}-{y1}), median departure from each well's {lyf}-{y0 - 1} mean:",
              med.pivot(index="hydro_year", columns="half", values="median_anomaly_m").round(2).to_string(),
              f"after {lo_year}: nearer half {near_r:+.2f} m, farther half {far_r:+.2f} m; Spearman {rho_r:+.2f} (p {p_r:.4f})"]
    plot_fall_timeline(an, med, OUT_26D_FALL_TIMELINE, y0, lyf, lo_year, cutf)
    saved(OUT_26D_FALL_TIMELINE)

    phase("6d", "The 2005-09 fall: easting, climate, wet and dry springs (1.6.0)")
    clim = pd.read_csv(paths.INT_CLIMATE, parse_dates=["Date"])
    clim = clim[clim["Date"].dt.month.isin(config.WINTER_RECHARGE_MONTHS)]
    clim = clim.assign(yr=np.where(clim["Date"].dt.month >= 10, clim["Date"].dt.year + 1, clim["Date"].dt.year),
                       er=(clim["P_m"] - clim["PET"]) * 1000.0)
    wer = clim.groupby("yr")["er"].sum()
    wer = wer[clim.groupby("yr")["er"].size() == len(config.WINTER_RECHARGE_MONTHS)]
    er_pre, er_post = float(wer.loc[lyf:y0 - 1].mean()), float(wer.loc[y0:y1].mean())
    nc = (f"winter effective rainfall, P - PET summed over months {config.WINTER_RECHARGE_MONTHS} ending in the spring's "
          "year (01_climate.csv), mm")
    rpt.add("fall_winter_er_pre_mm", er_pre, unit="mm", note=f"mean {lyf}-{y0 - 1}; " + nc)
    rpt.add("fall_winter_er_post_mm", er_post, unit="mm", note=f"mean {y0}-{y1}; " + nc)
    # easting against distance from the shore
    fe = fw.dropna(subset=["E", "dist_coast_m", "step_m"])
    rho_e, p_e = stats.spearmanr(fe["E"], fe["step_m"])
    z = lambda x: (x - x.mean()) / x.std(ddof=0)
    def _r2(cols):
        X = np.column_stack([np.ones(len(fe))] + [z(fe[c]).to_numpy() for c in cols])
        b, *_ = np.linalg.lstsq(X, fe["step_m"].to_numpy(), rcond=None)
        res = fe["step_m"].to_numpy() - X @ b
        return 1.0 - (res ** 2).sum() / ((fe["step_m"] - fe["step_m"].mean()) ** 2).sum()
    ne = f"step_m of the {len(fe)} fall-map wells; OLS on standardized predictors"
    rpt.add("fall_map_step_east_rho", float(rho_e), unit="", note="Spearman of the step against easting E; " + ne)
    rpt.add("fall_map_step_east_p", float(p_e), unit="", note="Spearman p, easting; " + ne)
    rpt.add("fall_map_step_r2_east", float(_r2(["E"])), unit="", note="R2, step on easting alone; " + ne)
    rpt.add("fall_map_step_r2_coast", float(_r2(["dist_coast_m"])), unit="", note="R2, step on distance from the shore alone; " + ne)
    rpt.add("fall_map_step_r2_both", float(_r2(["E", "dist_coast_m"])), unit="", note="R2, step on both; " + ne)
    # each well's own post-window rain relation, predicting its pre-window springs
    rows_ = []
    for wid, g in an.groupby("well"):
        g = g.assign(er=g["hydro_year"].map(wer)).dropna(subset=["er", "spring"])
        post_, pre_ = g[g["hydro_year"] >= y0], g[g["hydro_year"] < y0]
        if len(post_) < FALL_MAP_MIN_POST_SPRINGS or pre_.empty:
            continue
        sl, ic, r_, _p, _se = stats.linregress(post_["er"], post_["spring"])
        rows_.append(dict(well=wid, dist_coast_m=float(g["dist_coast_m"].iloc[0]), slope_m_per_100mm=sl * 100.0,
                          r2_post=r_ ** 2, n_post=len(post_), n_pre=len(pre_),
                          pre_observed_m=float(pre_["spring"].mean()), pre_predicted_m=float((ic + sl * pre_["er"]).mean())))
    cl = pd.DataFrame(rows_).assign(excess_m=lambda d: d["pre_observed_m"] - d["pre_predicted_m"])
    cl = cl.merge(fw[["E", "step_m"]].reset_index(), on="well", how="left")
    cl.round(4).to_csv(OUT_26D_FALL_CLIMATE, index=False)
    saved(OUT_26D_FALL_CLIMATE)
    rho_x, p_x = stats.spearmanr(cl["dist_coast_m"], cl["excess_m"])
    nx = (f"{len(cl)} fall-map wells: each well's {y0}-{y1} spring level regressed on winter effective rainfall, "
          f"predicting its {lyf}-{y0 - 1} springs; excess = observed minus predicted {lyf}-{y0 - 1} mean; halves split at {cutf:.0f} m")
    rpt.add("fall_climate_n_wells", len(cl), unit="wells", note=nx)
    rpt.add("fall_climate_excess_median_m", float(cl["excess_m"].median()), unit="m", note=nx)
    rpt.add("fall_climate_excess_nearer_half_m", float(cl.loc[cl["dist_coast_m"] <= cutf, "excess_m"].median()), unit="m", note=nx)
    rpt.add("fall_climate_excess_farther_half_m", float(cl.loc[cl["dist_coast_m"] > cutf, "excess_m"].median()), unit="m", note=nx)
    rpt.add("fall_climate_excess_coast_rho", float(rho_x), unit="", note="Spearman against dist_coast_m; " + nx)
    rpt.add("fall_climate_excess_coast_p", float(p_x), unit="", note="Spearman p; " + nx)
    rpt.add("fall_climate_r2_post_median", float(cl["r2_post"].median()), unit="", note="median R2 of the per-well relation; " + nx)
    rpt.add("fall_climate_slope_nearer_half_m_per_100mm", float(cl.loc[cl["dist_coast_m"] <= cutf, "slope_m_per_100mm"].median()),
            unit="m per 100 mm", note="median slope, nearer half; " + nx)
    rpt.add("fall_climate_slope_farther_half_m_per_100mm", float(cl.loc[cl["dist_coast_m"] > cutf, "slope_m_per_100mm"].median()),
            unit="m per 100 mm", note="median slope, farther half; " + nx)
    # wet and dry springs after the lowest one
    yrs_after = [y for y in range(lo_year + 1, y1 + 1) if y in wer.index]
    med_er = float(wer.loc[y0:y1].median())
    wet = [y for y in yrs_after if wer.loc[y] > med_er]
    dry = [y for y in yrs_after if wer.loc[y] <= med_er]
    nw = (f"each well's mean departure from its {lyf}-{y0 - 1} mean over the springs after {lo_year} whose winter effective "
          f"rainfall is above (wet: {', '.join(map(str, wet))}) or at or below (dry: {', '.join(map(str, dry))}) the "
          f"{y0}-{y1} median {med_er:.0f} mm; median over the wells of each half")
    for tag, ys in (("wet", wet), ("dry", dry)):
        d_ = an[an["hydro_year"].isin(ys)].groupby("well").agg(dep=("anomaly_m", "mean"), d=("dist_coast_m", "first"))
        rpt.add(f"fall_{tag}_nearer_half_m", float(d_.loc[d_["d"] <= cutf, "dep"].median()), unit="m", note="nearer half; " + nw)
        rpt.add(f"fall_{tag}_farther_half_m", float(d_.loc[d_["d"] > cutf, "dep"].median()), unit="m", note="farther half; " + nw)
        rpt.add(f"fall_{tag}_n_years", len(ys), unit="years", note=nw)
    # 1.7.0: what a measurement fault would not do
    gap_w = float(an[an["hydro_year"].isin(wet)].groupby("well").agg(dep=("anomaly_m", "mean"), d=("dist_coast_m", "first"))
                  .pipe(lambda t: t.loc[t["d"] > cutf, "dep"].median() - t.loc[t["d"] <= cutf, "dep"].median()))
    gap_d = float(an[an["hydro_year"].isin(dry)].groupby("well").agg(dep=("anomaly_m", "mean"), d=("dist_coast_m", "first"))
                  .pipe(lambda t: t.loc[t["d"] > cutf, "dep"].median() - t.loc[t["d"] <= cutf, "dep"].median()))
    rpt.add("fall_wet_gap_m", gap_w, unit="m", note="farther-half minus nearer-half median departure, wet springs; " + nw)
    rpt.add("fall_dry_gap_m", gap_d, unit="m", note="farther-half minus nearer-half median departure, dry springs; " + nw)
    fwn = fw.reset_index()
    for tag, pre in (("ceh", "ceh"), ("nw", "nw")):
        g_ = fwn[fwn["well"].str.lower().str.startswith(pre)].dropna(subset=["E", "step_m"])
        nn = (f"the fall-map wells named {pre.upper()}* (" + ("the CEH network" if tag == "ceh" else "the older pipes of the CCW network")
              + f"), {len(g_)} wells; step as fall_map_step_median_m")
        rpt.add(f"fall_net_{tag}_n_wells", len(g_), unit="wells", note=nn)
        rpt.add(f"fall_net_{tag}_step_median_m", float(g_["step_m"].median()), unit="m", note=nn)
        if len(g_) >= 5:
            r_, p_ = stats.spearmanr(g_["E"], g_["step_m"])
            rpt.add(f"fall_net_{tag}_east_rho", float(r_), unit="", note="Spearman of the step against easting; " + nn)
            rpt.add(f"fall_net_{tag}_east_p", float(p_), unit="", note="Spearman p; " + nn)
    pre7 = sp_all[(sp_all["hydro_year"] >= FALL_PROTOCOL_START) & (sp_all["hydro_year"] < y0)].groupby("well")["spring"].mean()
    st7 = (fw["mean_post"] - pre7.reindex(fw.index)).dropna()
    n7 = (f"step with the pre-window from {FALL_PROTOCOL_START} only (one end-of-month reading a month, as since), "
          f"{len(st7)} fall-map wells")
    rpt.add("fall_step_from_protocol_start_median_m", float(st7.median()), unit="m", note=n7)
    rpt.add("fall_step_from_protocol_start_n_wells", len(st7), unit="wells", note=n7)
    # the three maps
    base = fw.reset_index()[["well", "E", "N", "Cluster"]]
    dlo = an[an["hydro_year"] == lo_year][["well", "anomaly_m"]].rename(columns={"anomaly_m": "value"}).merge(base, on="well")
    daf = after.reset_index()[["well", "rec"]].rename(columns={"rec": "value"}).merge(base, on="well")
    dex = cl[["well", "excess_m"]].rename(columns={"excess_m": "value"}).merge(base, on="well")
    plot_fall_panels([(dlo, f"(a) The drop: spring {lo_year}", f"spring {lo_year} minus the well's {lyf}\u2013{y0 - 1} mean (m)"),
                      (daf, f"(b) What remains: {lo_year + 1}\u2013{y1}", f"mean {lo_year + 1}\u2013{y1} minus the {lyf}\u2013{y0 - 1} mean (m)"),
                      (dex, f"(c) The {lyf}\u2013{y0 - 1} excess over the rain",
                       f"{lyf}\u2013{y0 - 1} observed minus predicted from {y0}\u2013{y1} rain (m)")],
                     OUT_26D_FALL_PANELS,
                     f"The fall after {y0 - 1}, well by well: spring level (MSL of van Willegen et al. 2025); {len(daf)} wells, {len(dlo)} with a {lo_year} spring")
    saved(OUT_26D_FALL_PANELS)
    # 1.8.0: where the 2009 step began. Step date and size (Script 25's 25_21) against distance from Llyn Rhos Ddu, the
    # coast, and each well's drainage coefficient (a fast-draining well shows a common change sooner)
    import geopandas as gpd
    from shapely.geometry import Point
    import statsmodels.formula.api as smf
    from utils.map_utils import _safe_read_kml
    t21 = pd.read_csv(paths.DIR_25 / "25_21_step_vs_trend.csv")
    so = t21[t21["first_step_group"].astype(str) == "2009"][["well", "dist_coast_m", "step_date", "step_date_decimal",
                                                               "step_size_mm"]].copy()
    feats = _safe_read_kml(paths.DATA_KML_FEATURES)
    feats = feats.set_crs(epsg=4326, allow_override=True).to_crs("EPSG:27700")
    lake = feats[feats.get("Name", pd.Series("", index=feats.index)).fillna("").astype(str)
                 .str.contains(FALL_LAKE_NAME_PATTERN, case=False)].geometry.union_all()
    L = loc.assign(w=loc["well"].astype(str).str.lower()).set_index("w")
    so["dist_lake_m"] = [lake.distance(Point(float(L.loc[w, "E"]), float(L.loc[w, "N"]))) if w in L.index else np.nan
                         for w in so["well"]]
    mst = pd.read_csv(paths.INT_MASTER_DATA)
    mst["w"] = mst["Name_Original"].astype(str).str.lower().str.replace(" ", "")
    so = so.merge(mst[["w", "beta_3_drainage"]].rename(columns={"w": "well"}), on="well", how="left")
    so.round(4).to_csv(OUT_26D_FALL_STEP_ORDER, index=False)
    saved(OUT_26D_FALL_STEP_ORDER)
    s_ = so.dropna(subset=["dist_lake_m", "step_date_decimal"])
    r_d, p_d = stats.spearmanr(s_["dist_lake_m"], s_["step_date_decimal"])
    r_s, p_s = stats.spearmanr(s_["dist_lake_m"], s_["step_size_mm"])
    r_c, p_c = stats.spearmanr(s_["dist_coast_m"], s_["step_date_decimal"])
    nso = (f"Script 25's 2009 steps (25_21, first_step_group 2009), {len(s_)} wells; distance from Llyn Rhos Ddu "
           "(data/geo/Features.kml)")
    rpt.add("fall_step_order_n_wells", len(s_), unit="wells", note=nso)
    rpt.add("fall_step_order_lake_rho", float(r_d), unit="", note="Spearman, step date against distance from the lake; " + nso)
    rpt.add("fall_step_order_lake_p", float(p_d), unit="", note="its p; " + nso)
    rpt.add("fall_step_order_size_lake_rho", float(r_s), unit="", note="Spearman, step size (mm, negative = drop) against distance from the lake; " + nso)
    rpt.add("fall_step_order_size_lake_p", float(p_s), unit="", note="its p; " + nso)
    rpt.add("fall_step_order_coast_rho", float(r_c), unit="", note="Spearman, step date against distance from the coast; " + nso)
    rpt.add("fall_step_order_first_month", str(s_.sort_values("step_date_decimal")["step_date"].iloc[0]), unit="date",
            note="earliest 2009 step: " + ", ".join(s_.loc[s_["step_date_decimal"] == s_["step_date_decimal"].min(), "well"].str.upper()))
    rpt.add("fall_step_order_last_month", str(s_.sort_values("step_date_decimal")["step_date"].iloc[-1]), unit="date",
            note="latest 2009 step: " + ", ".join(s_.loc[s_["step_date_decimal"] == s_["step_date_decimal"].max(), "well"].str.upper()))
    rpt.add("fall_step_order_size_min_m", float(s_["step_size_mm"].abs().min()) / 1000.0, unit="m", note="smallest 2009 step; " + nso)
    rpt.add("fall_step_order_size_max_m", float(s_["step_size_mm"].abs().max()) / 1000.0, unit="m", note="largest 2009 step; " + nso)
    sb = s_.dropna(subset=["beta_3_drainage"])
    if len(sb) >= 6:
        z = lambda x: (x - x.mean()) / x.std()
        f_ = smf.ols("d ~ zl + zb", data=pd.DataFrame({"d": sb["step_date_decimal"], "zl": z(sb["dist_lake_m"]),
                                                      "zb": z(sb["beta_3_drainage"])})).fit()
        nb = f"OLS of step date on standardized distance from the lake and beta_3, {len(sb)} wells with a beta_3; " + nso
        rpt.add("fall_step_order_ols_n_wells", len(sb), unit="wells", note=nb)
        rpt.add("fall_step_order_ols_lake_p", float(f_.pvalues["zl"]), unit="", note="p of the lake term; " + nb)
        rpt.add("fall_step_order_ols_beta3_p", float(f_.pvalues["zb"]), unit="", note="p of the beta_3 term; " + nb)
    result("2009 step order", f"{len(s_)} wells: date against distance from the lake rho {r_d:+.2f} (p {p_d:.4f}), size "
           f"{r_s:+.2f}; against the coast {r_c:+.2f}")
    result("2005-09 fall: measurement", f"gap wet {gap_w:+.2f} / dry {gap_d:+.2f} m; step from {FALL_PROTOCOL_START} "
           f"{st7.median():+.2f} m ({len(st7)} wells)")
    result("2005-09 fall: tests", f"easting rho {rho_e:+.2f} against shore {rho:+.2f} (R2 {_r2(['E']):.2f} / "
           f"{_r2(['dist_coast_m']):.2f} / both {_r2(['E', 'dist_coast_m']):.2f}); winter ER {er_pre:.0f} mm before, "
           f"{er_post:.0f} after; climate excess median {cl['excess_m'].median():+.2f} m (rho with distance {rho_x:+.2f})")
    lines += ["", f"2005-09 fall tests: easting rho {rho_e:+.2f}, shore rho {rho:+.2f}; R2 east {_r2(['E']):.2f}, "
              f"shore {_r2(['dist_coast_m']):.2f}, both {_r2(['E', 'dist_coast_m']):.2f}",
              f"winter effective rainfall {lyf}-{y0 - 1} {er_pre:.0f} mm, {y0}-{y1} {er_post:.0f} mm; wet springs {wet}, dry {dry}",
              cl.sort_values("dist_coast_m").round(3).to_string(index=False)]

    phase(7, "Figure and report numbers")
    fig, ax = plt.subplots(figsize=(7.0, 4.0))
    ax.fill_between(by["hydro_year"], by["summer_min_median_m"], by["spring_median_m"], color="0.85", label="gap")
    ax.plot(by["hydro_year"], by["spring_median_m"], "o-", color="tab:blue", label="spring level (MSL)")
    ax.plot(by["hydro_year"], by["summer_min_median_m"], "s-", color="tab:red", label="summer minimum that followed")
    ax.set_xlabel("year of the spring"); ax.set_ylabel("network median, m relative to ground")
    ax.set_title(f"Spring level and summer minimum, {len(w)} wells, {y0}-{y1}", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=3, frameon=False); ax.grid(alpha=0.3)
    render_figure(fig, paths.OUT_26D_FIG)
    plt.close(fig)
    saved(paths.OUT_26D_FIG)
    rpt.save(paths.OUT_26D_REPORT_NUMBERS)
    saved(paths.OUT_26D_REPORT_NUMBERS)
    paths.OUT_26D_RESULTS.write_text("\n".join(lines) + "\n")
    saved(paths.OUT_26D_RESULTS)
    note("context, not a test of a threshold: the summer minimum is reported beside the spring level (D-347 (4))")
    hr()
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
