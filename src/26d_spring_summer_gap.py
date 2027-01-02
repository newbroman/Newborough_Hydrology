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

__version__ = "1.14.1"  # 2026-12-30 (changelog 2026-12-30b): the surface test is Paper 1's Section 3.7 (was labelled 3.9). Labels only. Was "1.14.0"  # 2026-12-30 (D-394): the step group is read as text and the step-order test needs three wells, because on the warren's own rain record few wells keep a 2009 step; the step tests' climate term is Script 25's fading memory (D-395). Was "1.13.0"  # 2026-12-17 (Martin, Paper C v1_13: "approve"): fall_pre_b3_winter_2010_rho_bound_order_{min,max}, _rho_without_bound and _n_without_bound - the 2009/10 rank correlation over every order of the pre-fall fits at the beta_3 bound, and without them. Additive: no existing key moves. Was "1.12.0"  # 2026-12-10 (Martin: "add the pre-fall test"): the pre-fall drainage ranking without the model: each well's lag-1 autocorrelation of the calendar-month anomaly over FALL_PREFALL_WINDOW (utils.model_utils.model_free_efold), ranked against the 2009/10 winter shortfall and against Paper C's excess that drained (Script 25 25_31c A_null_m), each with the spatial test; columns rho1_pre, efold_mf_pre, n_mf_pre_pairs, A_null_m in 26d_fall_prefall_beta3.csv; fall_prefall_mf_* keys. Additive. Was "1.11.0"  # 2026-12-05 (J-42; Martin, cards review-2026-12-05-paperC-fig5-fall-panel "2. A separate figure for the fall" and review-2026-12-05-paperC-b3-fall "coloured by β₃"): 26d_fall_by_band_beta3.png, the 2009 fall by shore band (Script 25's 25_23/25_24), observed against the wells' own models, wells coloured by pre-fall beta_3. Plotting only. Was "1.10.3"  # 2026-11-29 (Martin: "every number should be a field"): fall_first_short_winter_start/_end and gap_window_start (dates). Additive. Was "1.10.2"  # 2026-11-29 (Martin: "1- correct"): spatial_partial_test(), fall_pre_b3_winter_2010_{b3_given_forest,forest_given_b3}_partial_{neff,p_spatial}. Additive. Was "1.10.1"  # 2026-11-29 (Martin: "are we sure the b3 map and the fall arent auto correlated?"; "use the corrected p-value"): spatial_rank_test(), fall_pre_b3_winter_2010_{moran_*, neff, p_spatial, r_detrended, p_detrended, r_within, p_within}. Additive. Was "1.10.0"  # 2026-11-29 (Martin: "why is fig 21 panel a and fig 19d ... cropped so it doesnt extend to all the wells in the forest?"; "perhaps the clue for the drop is the b3 map"; "Agree to the fix for the cropped surfaces ... and agree to your pre-fall B3 analysis"): a well found dry enters the winter-shortfall and spring-2012 surfaces by its bound (spring_bound, model_utils.dry_bounds), the triangles resting on a bound hatched; fall_low_n_dry_bound; beta_3 fitted before the fall (2005-01..2009-06) and from RECORD_FIT_START against the shortfall, 26d_fall_prefall_beta3.csv, 26d_fall_prefall_beta3_map.png, fall_prefall_b3_* and fall_{pre,post}_b3_winter_* keys. Additive. Was "1.9.0"  # 2026-11-29 (Martin: "I'd like to see a map of the timescales of the lowering of the drop"; then "it doesn't include all the wells that are monitored during that time"): 26d_fall_2009_step_window.csv, every well read through 2007-2011 given Script 25's step model with the shift searched in 2008-07..2010-06, and 26d_fall_2009_step_map.png, the month of each step mapped with the wells that did not step; fall_step_window_* keys, with a sensitivity (the search opened six months earlier) counting the wells whose month moves; then ("go ahead with the winter shortfall map ... Keep the step map"; "Make the maps surface maps") 26d_fall_winter_peaks.csv and 26d_fall_winter_shortfall_map.png (linear surfaces); then ("trace the lake catchment and go ahead") the ridge (DEM >= 20 m) outside the lake's DEM catchment against the plantation edge, 26d_fall_ridge_distances.csv, 26d_fall_ridge_catchment_map.png and fall_ridge_* / fall_winter_*_{ridge,forest}_* keys, each well's winter peak in 2008/09-2011/12 against its 2006/07-2008/09 mean, every well read then; fall_winter_* keys. Additive. Was "1.8.0"  # 2026-11-29 (Martin: "Add the pipeline number"): 26d_fall_2009_step_order.csv and fall_step_order_* keys: the 2009 step dates (Script 25's 25_21) against distance from Llyn Rhos Ddu, the coast and beta_3. Additive. Was "1.7.0"  # 2026-11-29 (Martin: "include why we can rule out measurement error"; "show me a map of the drop"): fall_wet_gap_m / fall_dry_gap_m, fall_net_{ceh,nw}_* (the gradient within each set of wells), fall_step_from_protocol_start_* (the step from 2007, one reading a month), and 26d_fall_2005_09_panels.png (the drop into 2012, what remains, the climate excess). Additive. Was "1.6.0"  # 2026-11-29 (Martin: "list what we have tried to explain this phenomena and why it is unexplained"): phase 6d, the tests the write-up rests on: the step against easting and distance from the shore (fall_map_step_east_*, _r2_*); winter effective rainfall before and after (fall_winter_er_*); each well's post-2010 rain relation predicting its 2006-09 springs (26d_fall_2005_09_climate.csv, fall_climate_*); wet and dry springs after the lowest (fall_wet_*, fall_dry_*). Additive. Was "1.5.0"  # 2026-11-29 (Martin: "the high period is not uniform and ... the wells behind the coast recover. ... write this up"): phase 6c, the fall-map wells year by year as departures from their own 2006-09 mean (26d_fall_2005_09_by_year.csv, 26d_fall_2005_09_timeline.png), and the recovery after the lowest spring (fall_low_*_half_m, fall_after_low_* keys). Additive. Was "1.4.1"  # 2026-11-29: the fall map's subtitle names the spring as the MSL of van Willegen et al. (2025), not "readings dated March-May" (the MSL is the mean of the levels closing February, March and April, read at the turns of Feb/Mar, Mar/Apr and Apr/May; D-189). Was "1.4.0"  # 2026-11-28 (Martin: "a map of the fall of 2005 to 2010 ... as a surface map"): 26d_fall_2005_09_per_well.csv and 26d_fall_2005_09_map.png, the step in the mean spring level at every well with springs in both blocks, linearly interpolated; fall_map_* keys. Additive. Was "1.3.0"  # 2026-11-28 (Martin: the 2005-09 fall "increased nearer the coast. Is this true?"): the long-record step against distance from the coast (Spearman, and the nearer and farther halves), gap_long_*_step_coast_* and *_half_m keys; per-well table in 26d_results.txt. Additive. Was "1.2.0"  # 2026-11-28: 26d_table.csv, Paper 1 Table 7 (each group over 2010-2025 and without its lowest and highest spring years). Was "1.1.0"  # 2026-11-28 (Martin: "shouldnt it be the post 2010 record?"): the robustness tests (all years; without the lowest spring; without the lowest and highest; from y0+3) for every group on its cluster-level wells, and counts of falling and significantly falling wells; network rows and keys unchanged. Was "1.0.0"  # 2026-11-27 (D-347 (4) Note; Martin 2026-11-27 "include the numbers, add a pipeline step"). First issue.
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
OUT_26D_FALL_STEP_MAP = paths.DIR_26D / "26d_fall_2009_step_map.png"   # 1.9.0
OUT_26D_FALL_STEP_WINDOW = paths.DIR_26D / "26d_fall_2009_step_window.csv"   # 1.9.0
# 1.9.0 (Martin, 2026-11-29: "it doesn't include all the wells that are monitored during that time"): Script 25's 25_21
# keeps ONE break per well, the best over the whole record, so a well whose largest break lies in 2014 or 2020 has no
# 2009 date there. Here every well read through the fit window gets Script 25's model (month effects + the cumulative
# water balance + one level shift), with the shift searched only inside the search window, and is tested against no
# shift by Script 25's margin (STEP_DELTA_IC = 2.0, AIC and BIC both). Typed here, not in config, beside their reason.
FALL_STEP_FIT_WINDOW = ("2007-01-01", "2011-12-01")      # the months each fit sees
FALL_STEP_SEARCH_WINDOW = ("2008-07-01", "2010-06-01")   # where the shift may fall (the 2009 step and a half-year either side)
FALL_STEP_MIN_SIDE = 12                                  # readings a well needs in the fit window before and after the search window
FALL_STEP_DELTA_IC = 2.0                                 # = Script 25 STEP_DELTA_IC
FALL_STEP_SENS_SEARCH = ("2008-01-01", "2010-06-01")     # sensitivity: the search opened six months earlier
FALL_STEP_SENS_MIN_SIDE = 9
OUT_26D_FALL_WINTER_PEAKS = paths.DIR_26D / "26d_fall_winter_peaks.csv"          # 1.9.0
OUT_26D_FALL_WINTER_MAP = paths.DIR_26D / "26d_fall_winter_shortfall_map.png"    # 1.9.0
# 1.9.0 (Martin, 2026-11-29: "go ahead with the winter shortfall map"): the hydrographs show the 2009 fall as a winter
# whose rise fell short, not as a dated break. A well's winter peak is its highest level from December to April (at
# least FALL_WINTER_MIN_READ readings); its shortfall is that peak minus the mean of its FALL_WINTER_BASE peaks (at
# least two of them). Every well read in the base winters enters.
FALL_WINTER_BASE = (2007, 2008, 2009)        # winters 2006/07, 2007/08, 2008/09, named by their January
FALL_WINTER_SHOW = (2009, 2010, 2011, 2012)  # the winters mapped
FALL_WINTER_MIN_READ = 3
GROUP_KEY = {1: "C1", 2: "C2", 3: "C3o", 4: "C4", 5: "C3f"}   # Script 02's group ids (Cluster column)


# 1.9.0 (Martin, 2026-11-29: "The 20-meter contour of the LiDAR DEM should give you the rock ridge"; "the Rockridge DEM
# next to cluster C1 is intercepted by the lake"; "trace the lake catchment and go ahead"): the ridge is the ground at or
# above FALL_RIDGE_CONTOUR_M; the part that feeds the warren is the ridge outside the lake's catchment.
FALL_RIDGE_CONTOUR_M = 20.0
FALL_RIDGE_MIN_PART_M2 = 5000.0      # drop crest fragments smaller than half a hectare
FALL_CATCH_CELL_M = 10.0             # the catchment is traced on the DEM averaged to this cell
OUT_26D_FALL_RIDGE_MAP = paths.DIR_26D / "26d_fall_ridge_catchment_map.png"
OUT_26D_FALL_RIDGE_WELLS = paths.DIR_26D / "26d_fall_ridge_distances.csv"

# 1.10.0 (Martin, 2026-11-29: "perhaps the clue for the drop is the b3 map. It seems similar to the drop maps"; then
# "agree to your pre-fall B3 analysis"): each well's drainage coefficient beta_3 fitted on the record BEFORE the fall, so
# that the fall cannot have shaped it, by the headline model (Model B, fit_ssm(intercept=True), dry months bounded as in
# Script 03), beside the same fit from RECORD_FIT_START. A well needs FALL_PREFALL_MIN_OBS months in the window.
FALL_PREFALL_WINDOW = ("2005-01-01", "2009-06-30")   # ends before the 2009/10 winter, the first that fell short
FALL_PREFALL_MIN_OBS = 24
OUT_26D_FALL_PREFALL_B3 = paths.DIR_26D / "26d_fall_prefall_beta3.csv"
OUT_26D_FALL_PREFALL_B3_MAP = paths.DIR_26D / "26d_fall_prefall_beta3_map.png"
# 1.11.0 (J-42; Martin, card review-2026-12-05-paperC-fig5-fall-panel: "2. A separate figure for the fall", and
# review-2026-12-05-paperC-b3-fall: "Fig 5 fall panel coloured by β₃"): the fall by distance band from the shore
# (Script 25's 25_24/25_23), observed against each well's weather-driven model, the wells coloured by pre-fall beta_3.
# Plotting only: no test, no fit, no new grouping (the bands are 25_24's).
OUT_26D_FALL_BANDS_B3_FIG = paths.DIR_26D / "26d_fall_by_band_beta3.png"


def spring_bound(series: pd.Series, db: pd.Series, year: int) -> float:
    """1.10.0: an upper bound on a well's spring level (the MSL: the mean of the levels of February, March and April,
    D-189) in a year it was found dry: each month's reading, or where none, its dry bound (model_utils.dry_bounds, D-281:
    the water table was below it). NaN unless all three months have one or the other."""
    v = []
    for m in (2, 3, 4):
        t = pd.Timestamp(year=year, month=m, day=1)
        x = series.get(t, np.nan)
        if pd.isna(x):
            x = db.get(t, np.nan) if len(db) else np.nan
        v.append(x)
    return float(np.mean(v)) if not np.isnan(v).any() else np.nan


def hatch_bound_triangles(ax, df: pd.DataFrame, bound: pd.Series, zorder: float = 2.5) -> bool:
    """1.10.0: hatch every triangle of the linear surface (the Delaunay triangulation of the wells it is drawn from)
    with a corner at a well that entered by its dry bound: there the surface rests on an upper bound, so the fall is at
    least as deep as drawn (Martin, 2026-11-29: "why is ... the surface map cropped so it doesnt extend to all the wells
    in the forest?"). Returns whether anything was hatched."""
    from matplotlib.tri import Triangulation
    from matplotlib.collections import PolyCollection
    xy = df[["E", "N"]].to_numpy(float)
    b = bound.to_numpy(bool)
    if not b.any() or len(xy) < 3:
        return False
    tri = Triangulation(xy[:, 0], xy[:, 1])
    sel = [t for t in tri.triangles if b[t].any()]
    ax.add_collection(PolyCollection([xy[t] for t in sel], facecolors="none", edgecolors="#333333", hatch="///",
                                     linewidths=0.0, alpha=0.55, zorder=zorder))
    return True


def prefall_beta3(wells: pd.DataFrame, climate: pd.DataFrame, names) -> pd.DataFrame:
    """1.10.0: beta_3 for each well in `names`, fitted on FALL_PREFALL_WINDOW and from RECORD_FIT_START, by the headline
    model with the well's dry months bounded. beta_3 is bounded below at config.MODEL_B_BETA3_MIN (D-332); a fit AT the bound is
    flagged (`b3_pre_at_bound`): the well drains as slowly as the model can express, not a measured zero."""
    from utils.model_utils import fit_ssm, dry_bounds
    cols = {str(c).lower().replace(" ", ""): c for c in wells.columns}
    rows = []
    for w in names:
        if w not in cols:
            continue
        s = pd.to_numeric(wells[cols[w]], errors="coerce")
        db = dry_bounds(w)
        row = {"well": w}
        for tag, a, b in (("pre", FALL_PREFALL_WINDOW[0], FALL_PREFALL_WINDOW[1]), ("post", config.RECORD_FIT_START, None)):
            ss = s.loc[:b] if b else s
            try:
                f = fit_ssm(ss, climate, start=a, intercept=True, window=None, min_obs=FALL_PREFALL_MIN_OBS,
                            dry_bound=db.loc[:b] if (len(db) and b) else (db if len(db) else None))
            except (ValueError, AssertionError) as e:   # too few months, or a sign assertion: no fit
                note(f"{w} {tag}: no fit ({e})"); f = None
            row[f"b3_{tag}"] = float(f["beta_3_drainage"]) if f else np.nan
            row[f"b3_{tag}_p"] = float(f["pvalue_beta_3"]) if f else np.nan
            row[f"n_{tag}"] = float(f.get("n_obs", f.get("n", np.nan))) if f else np.nan
        row["b3_pre_at_bound"] = bool(pd.notna(row["b3_pre"]) and row["b3_pre"] <= config.MODEL_B_BETA3_MIN * 1.0001)
        # 1.12.0: the model-free time on the same pre-fall months (no model, no floor, no bound)
        from utils.model_utils import model_free_efold
        _r1, _ef, _hm, _an = model_free_efold(s.loc[:FALL_PREFALL_WINDOW[1]], start=FALL_PREFALL_WINDOW[0])
        _np = int((_an.notna() & _an.shift(1).notna()).sum())
        row["rho1_pre"] = float(_r1) if np.isfinite(_r1) and _np >= FALL_PREFALL_MIN_OBS else np.nan
        row["efold_mf_pre"] = float(_ef) if np.isfinite(_ef) and _np >= FALL_PREFALL_MIN_OBS else np.nan
        row["n_mf_pre_pairs"] = _np
        rows.append(row)
    return pd.DataFrame(rows)


FALL_SPATIAL_CLASSES = 10     # distance classes (equal counts of pairs) for the autocorrelograms
FALL_SPATIAL_PERM = 9999      # permutations for Moran's I


def spatial_rank_test(x: pd.DataFrame, a: str, b: str, group: str = "Cluster", seed: int = 1) -> dict:
    """1.10.1 (Martin, 2026-11-29: "are we sure the b3 map and the fall arent auto correlated?"; "use the corrected
    p-value"): the rank correlation of `a` and `b` across wells, allowing for the spatial autocorrelation of both.
    Moran's I of each (inverse-distance weights, permutation p); the effective sample size of Clifford, Richardson and
    Hemon (1989) / Dutilleul (1993) from the two rank autocorrelograms over FALL_SPATIAL_CLASSES distance classes, and
    the p of the rank correlation on it; the same with a linear east/north trend removed; and the correlation of ranks
    taken and centred within each cluster."""
    x = x.dropna(subset=[a, b, "E", "N"]).reset_index(drop=True)
    n = len(x)
    xy = x[["E", "N"]].to_numpy(float)
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    ra, rb = stats.rankdata(x[a]), stats.rankdata(x[b])
    W = np.zeros_like(D); W[D > 0] = 1.0 / D[D > 0]
    rng = np.random.default_rng(seed)

    def moran(v):
        z = v - v.mean()
        return n / W.sum() * (z @ W @ z) / (z @ z)

    out = {"n": n}
    for k, v in (("a", ra), ("b", rb)):
        I = moran(v)
        null = np.array([moran(rng.permutation(v)) for _ in range(FALL_SPATIAL_PERM)])
        out[f"moran_{k}"], out[f"moran_{k}_p"] = float(I), float((np.sum(null >= I) + 1) / (FALL_SPATIAL_PERM + 1))
    r = float(stats.pearsonr(ra, rb)[0])
    iu = np.triu_indices(n, 1)
    edges = np.quantile(D[iu], np.linspace(0, 1, FALL_SPATIAL_CLASSES + 1))
    za, zb = (ra - ra.mean()) / ra.std(), (rb - rb.mean()) / rb.std()
    s = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        M = (D > lo) & (D <= hi); np.fill_diagonal(M, False)
        if M.sum():
            s += M.sum() * (za[:, None] * za[None, :])[M].mean() * (zb[:, None] * zb[None, :])[M].mean()
    neff = 1.0 + n ** 2 / (n + s)
    t = r * np.sqrt((neff - 2) / (1 - r ** 2))
    out.update(r=r, neff=float(neff), p_spatial=float(2 * stats.t.sf(abs(t), neff - 2)))
    X = np.column_stack([np.ones(n), x["E"], x["N"]])
    res = lambda v: v - X @ np.linalg.lstsq(X, v, rcond=None)[0]
    out["r_detrended"], out["p_detrended"] = map(float, stats.pearsonr(res(ra), res(rb)))
    g = x[group].fillna(-1)
    wa = x.groupby(g)[a].rank(); wb = x.groupby(g)[b].rank()
    ca, cb = wa - wa.groupby(g).transform("mean"), wb - wb.groupby(g).transform("mean")
    out["r_within"], out["p_within"] = map(float, stats.pearsonr(ca, cb))
    return out


def spatial_partial_test(x: pd.DataFrame, a: str, y: str, z: str) -> dict:
    """1.10.2 (Martin, 2026-11-29: "1- correct"): the partial rank correlation of `a` and `y` with `z` held fixed, its p
    on the effective sample size of the two rank residuals (Clifford, Richardson and Hemon, 1989, applied to the
    residuals; one more degree of freedom spent on `z`)."""
    x = x.dropna(subset=[a, y, z, "E", "N"]).reset_index(drop=True)
    n = len(x)
    R = x[[a, y, z]].rank().to_numpy(float)
    A = np.column_stack([np.ones(n), R[:, 2]])
    ra = R[:, 0] - A @ np.linalg.lstsq(A, R[:, 0], rcond=None)[0]
    ry = R[:, 1] - A @ np.linalg.lstsq(A, R[:, 1], rcond=None)[0]
    r = float(stats.pearsonr(ra, ry)[0])
    xy = x[["E", "N"]].to_numpy(float)
    D = np.hypot(xy[:, None, 0] - xy[None, :, 0], xy[:, None, 1] - xy[None, :, 1])
    edges = np.quantile(D[np.triu_indices(n, 1)], np.linspace(0, 1, FALL_SPATIAL_CLASSES + 1))
    za, zy = (ra - ra.mean()) / ra.std(), (ry - ry.mean()) / ry.std()
    s = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        M = (D > lo) & (D <= hi); np.fill_diagonal(M, False)
        if M.sum():
            s += M.sum() * (za[:, None] * za[None, :])[M].mean() * (zy[:, None] * zy[None, :])[M].mean()
    neff = 1.0 + n ** 2 / (n + s)
    df = max(neff - 3, 1.0)
    t = r * np.sqrt(df / (1 - r ** 2))
    return {"n": n, "r": r, "neff": float(neff), "p_spatial": float(2 * stats.t.sf(abs(t), df))}


def plot_fall_by_band_beta3(b3: pd.DataFrame, out_path) -> None:
    """1.11.0: the 2009 fall by distance band from the shore, for the mean spring level and the summer minimum:
    each well's observed fall (2005-08 to 2010-13, Script 25's 25_23) coloured by its beta_3 before the fall, and
    each band's mean observed and modelled fall (25_24, the wells' own weather-driven models)."""
    from matplotlib.colors import Normalize
    W = pd.read_csv(paths.OUT_25_FALL_PER_WELL)
    B = pd.read_csv(paths.OUT_25_FALL_BANDS)
    W["well"] = W["well"].astype(str).str.lower()
    W = W.merge(b3[["well", "b3_pre"]].assign(well=lambda d: d["well"].astype(str).str.lower()), on="well", how="left")
    member = {w: r["band"] for _, r in B.iterrows() for w in str(r["wells"]).split()}
    W["band"] = W["well"].map(member)
    W = W.dropna(subset=["band"])
    bx = W.groupby("band")["dist_coast_m"].mean()
    B = B.assign(x=B["band"].map(bx)).sort_values("x")
    cmap = plt.get_cmap("viridis")
    norm = Normalize(0.0, float(b3["b3_pre"].quantile(0.95)))
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.2), facecolor="white", sharey=True, layout="constrained")
    sc = None
    for ax, (obs, sim, nb, title) in zip(axes, (
            ("obs_fall_m", "sim_fall_m", "n_wells_msl", "(a) Mean spring level"),
            ("smin_obs_fall_m", "smin_sim_fall_m", "n_wells_smin", "(b) Summer minimum"))):
        w_ = W.dropna(subset=[obs])
        has = w_["b3_pre"].notna()
        ax.scatter(w_.loc[~has, "dist_coast_m"], w_.loc[~has, obs], s=46, facecolors="none", edgecolors="0.5",
                   label="well, no pre-fall β₃", zorder=3)
        sc = ax.scatter(w_.loc[has, "dist_coast_m"], w_.loc[has, obs], c=w_.loc[has, "b3_pre"], cmap=cmap, norm=norm,
                        s=58, edgecolors="black", linewidths=0.5, label="well, coloured by pre-fall β₃", zorder=4)
        ax.plot(B["x"], B[obs], "-o", color="black", lw=1.8, ms=5, label="band mean, observed", zorder=5)
        ax.plot(B["x"], B[sim], "--s", color="0.45", lw=1.6, ms=5, label="band mean, weather-driven model", zorder=5)
        for _, r in B.iterrows():
            ax.annotate(f"n={int(r[nb])}", (r["x"], 0), xytext=(0, -14), textcoords="offset points", ha="center",
                        fontsize=8, color="0.3", annotation_clip=False)
        ax.axhline(0, color="0.6", lw=0.8)
        ax.set_title(title, fontsize=11)
        ax.set_xlabel("Distance from the shore (m)")
        ax.grid(alpha=0.3)
    axes[0].set_ylabel("Fall, 2005-08 to 2010-13 (m; positive = down)")
    axes[0].legend(fontsize=8, loc="upper right")
    cb = fig.colorbar(sc, ax=axes, shrink=0.85, pad=0.01)
    cb.set_label(f"β₃ before the fall, {FALL_PREFALL_WINDOW[0][:4]}–{pd.Timestamp(FALL_PREFALL_WINDOW[1]):%b %Y} "
                 "(per month; low = slow to drain)")
    fig.suptitle("The 2009–10 fall by distance from the shore, observed and modelled, wells coloured by pre-fall β₃",
                 fontsize=12)
    fig.savefig(out_path, dpi=200)
    plt.close(fig)


def plot_prefall_beta3_map(d: pd.DataFrame, lake, out_path) -> None:
    """1.10.0: (a) beta_3 before the fall; (b) the 2009/10 winter shortfall, side by side, both linear surfaces over
    the same wells, so the likeness Martin saw can be read directly."""
    from matplotlib.colors import TwoSlopeNorm, Normalize
    from utils.map_utils import load_dem_hillshade, add_idw_surface
    from utils.config import CLUSTER_MARKERS
    import geopandas as gpd
    x = d.dropna(subset=["E", "N", "b3_pre", "shortfall_2010_m"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 6), facecolor="white", sharex=True, sharey=True, layout="constrained")
    pad = 250.0
    x0, x1, y0, y1 = x["E"].min() - pad, x["E"].max() + pad, x["N"].min() - pad, max(x["N"].max(), lake.bounds[3]) + pad
    lim = float(x["shortfall_2010_m"].abs().max())
    spec = [("b3_pre", plt.get_cmap("viridis"), Normalize(0.0, float(x["b3_pre"].quantile(0.95))),
             f"(a) Drainage coefficient β₃ before the fall ({FALL_PREFALL_WINDOW[0][:4]} to "
             f"{pd.Timestamp(FALL_PREFALL_WINDOW[1]):%B %Y})", "β₃ (per month; low = slow to drain)", "{:.2f}"),
            ("shortfall_2010_m", plt.get_cmap("RdBu"), TwoSlopeNorm(vmin=-lim, vcenter=0.0, vmax=max(lim * 0.5, 0.1)),
             "(b) The 2009/10 winter shortfall", "winter peak minus the well's 2006/07–2008/09 mean (m)", "{:+.2f}")]
    for ax, (col, cmap, norm, title, cbl, fmt) in zip(axes, spec):
        load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
        gpd.GeoSeries([lake], crs="EPSG:27700").plot(ax=ax, color="#9cc3e6", edgecolor="#1f4e79", zorder=3.5)
        mesh, *_ = add_idw_surface(ax, x, col, easting_col="E", northing_col="N", cmap=cmap, norm=norm, alpha=0.7,
                                   zorder=2, apply_site_mask=True)
        for cid, g in x.groupby(x["Cluster"].fillna(-1)):
            ax.scatter(g["E"], g["N"], c=g[col], cmap=cmap, norm=norm, s=80,
                       marker=CLUSTER_MARKERS.get(int(cid), "o") if cid != -1 else "o", edgecolors="black",
                       linewidths=0.7, zorder=4)
        for _, r in x.iterrows():
            lab = f"{r['well'].upper()} " + (fmt.format(r[col]) if not (col == "b3_pre" and r["b3_pre_at_bound"]) else "at bound")
            ax.annotate(lab, (r["E"], r["N"]), xytext=(4, 3), textcoords="offset points", fontsize=9, zorder=5,
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.7))
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(alpha=0.25)
        ax.set_title(title, loc="left", fontsize=11)
        fig.colorbar(mesh, ax=ax, orientation="horizontal", fraction=0.05, pad=0.02, aspect=35).set_label(cbl, fontsize=9)
    rho, _ = stats.spearmanr(x["b3_pre"], x["shortfall_2010_m"])
    fig.suptitle(f"Slow drainage before the fall and the fall itself, {len(x)} wells (Spearman ρ = {rho:+.2f}); "
                 "linear interpolation between the wells", fontsize=12)
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


def lake_catchment(dem_path, lake, cell=FALL_CATCH_CELL_M):
    """1.9.0: the catchment of Llyn Rhos Ddu on the LiDAR DEM. The DEM is averaged to `cell`; its hollows are filled
    by priority-flood (Barnes et al., 2014), with the grid edge and the lake as outlets; every cell drains to its
    steepest-descent neighbour (D8); the catchment is every cell whose path ends in the lake. Returns (polygon, grid,
    transform)."""
    import heapq
    import rasterio
    from rasterio.features import rasterize, shapes
    from shapely.geometry import shape
    from shapely.ops import unary_union
    with rasterio.open(dem_path) as src:
        f = int(round(cell / src.res[0]))
        z = src.read(1, out_shape=(src.height // f, src.width // f), resampling=rasterio.enums.Resampling.average).astype(float)
        if src.nodata is not None: z[z == src.nodata] = np.nan
        tr = src.transform * src.transform.scale(src.width / z.shape[1], src.height / z.shape[0])
    nr, nc = z.shape
    lk = rasterize([(lake, 1)], out_shape=z.shape, transform=tr, fill=0).astype(bool)
    # priority-flood fill (Barnes et al. 2014): seeds are the grid edge and missing cells
    filled = np.where(np.isnan(z), -1e9, z).copy(); seen = np.zeros(z.shape, bool); h = []
    for r in range(nr):
        for c in range(nc):
            if r in (0, nr - 1) or c in (0, nc - 1) or np.isnan(z[r, c]) or lk[r, c]:   # the lake is an outlet
                heapq.heappush(h, (filled[r, c], r, c)); seen[r, c] = True
    nb = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    eps = 1e-5
    while h:
        v, r, c = heapq.heappop(h)
        for dr, dc in nb:
            rr, cc = r + dr, c + dc
            if 0 <= rr < nr and 0 <= cc < nc and not seen[rr, cc]:
                seen[rr, cc] = True
                filled[rr, cc] = max(filled[rr, cc], v + eps)
                heapq.heappush(h, (filled[rr, cc], rr, cc))
    # D8 receiver of every cell; lake cells are sinks
    rec = -np.ones(z.shape + (2,), int)
    for r in range(nr):
        for c in range(nc):
            if lk[r, c] or np.isnan(z[r, c]): continue
            best, br = 0.0, None
            for dr, dc in nb:
                rr, cc = r + dr, c + dc
                if 0 <= rr < nr and 0 <= cc < nc:
                    s = (filled[r, c] - filled[rr, cc]) / (np.hypot(dr, dc) * cell)
                    if s > best: best, br = s, (rr, cc)
            if br: rec[r, c] = br
    # catchment: walk upstream from the lake
    up = {}
    for r in range(nr):
        for c in range(nc):
            if rec[r, c, 0] >= 0: up.setdefault((rec[r, c, 0], rec[r, c, 1]), []).append((r, c))
    cat = lk.copy(); stack = list(zip(*np.where(lk)))
    while stack:
        p = stack.pop()
        for q in up.get(p, []):
            if not cat[q]: cat[q] = True; stack.append(q)
    poly = unary_union([shape(g) for g, v in shapes(cat.astype("uint8"), mask=cat, transform=tr) if v == 1])
    return poly, z, tr


def ridge_feed(lake):
    """1.9.0: (ridge, catchment, ridge outside the catchment) as shapely geometries."""
    import rasterio
    from rasterio.features import shapes
    from shapely.geometry import shape
    from shapely.ops import unary_union
    with rasterio.open(paths.DATA_DEM) as src:
        z = src.read(1).astype(float)
        if src.nodata is not None:
            z[z == src.nodata] = np.nan
        m_ = (z >= FALL_RIDGE_CONTOUR_M).astype("uint8")
        parts = [shape(g) for g, v in shapes(m_, mask=m_.astype(bool), transform=src.transform) if v == 1]
    ridge = unary_union([q for q in parts if q.area >= FALL_RIDGE_MIN_PART_M2])
    # the catchment on the wider Welsh LiDAR: the project DEM stops at N 366000, 130 m beyond the catchment it gave,
    # and the routing treats a grid edge as an outlet (Martin, 2026-11-29: the catchment "should extend up into the
    # rock ridge"; on the wider DEM its surface divide lies on the ridge crest north of the lake)
    if not paths.DATA_DEM_WIDE_10M.exists():
        raise FileNotFoundError(f"{paths.DATA_DEM_WIDE_10M} missing: run tools/build_wide_dem.py")
    cat, _, _ = lake_catchment(paths.DATA_DEM_WIDE_10M, lake)
    return ridge, cat, ridge.difference(cat)


def _partial_rank(x: pd.DataFrame, a: str, b: str, y: str) -> tuple[float, float]:
    """Partial Spearman of y on a with b held fixed: Pearson of the rank residuals."""
    R = x[[a, b, y]].rank()
    def res(u, v):
        A = np.column_stack([np.ones(len(R)), R[v]])
        return R[u] - A @ np.linalg.lstsq(A, R[u], rcond=None)[0]
    r, p_ = stats.pearsonr(res(a, b), res(y, b))
    return float(r), float(p_)


def plot_ridge_map(wp, ridge, cat, rfeed, forest, lake, out_path) -> None:
    """1.9.0: the lake's catchment, the ridge that drains to it (hatched) and the ridge that feeds the warren, the
    plantation boundary, and each well's 2009/10 winter-peak shortfall."""
    import geopandas as gpd
    from matplotlib.colors import TwoSlopeNorm
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from utils.map_utils import load_dem_hillshade
    fig, ax = plt.subplots(figsize=(11, 9.5), facecolor="white", dpi=200)
    load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.45, vert_exag=3.0, zorder=1)
    gpd.GeoSeries([cat]).plot(ax=ax, color="#9cc3e6", alpha=0.35, zorder=2)
    gpd.GeoSeries([ridge.intersection(cat)]).plot(ax=ax, color="none", edgecolor="steelblue", hatch="//", lw=1, zorder=3)
    gpd.GeoSeries([rfeed]).boundary.plot(ax=ax, color="saddlebrown", lw=2, zorder=3)
    gpd.GeoSeries([forest]).boundary.plot(ax=ax, color="darkgreen", lw=1.5, zorder=3)
    gpd.GeoSeries([lake]).plot(ax=ax, color="#3b7fc4", zorder=4)
    col = "shortfall_2010_m"
    sc = ax.scatter(wp["E"], wp["N"], c=wp[col], cmap="RdBu", norm=TwoSlopeNorm(vmin=min(-0.8, wp[col].min()), vcenter=0.0,
                    vmax=0.3), s=90, edgecolors="black", zorder=5)
    for _, r in wp.iterrows():
        ax.annotate(f"{r['well'].upper()} {r[col]:+.2f}", (r["E"], r["N"]), xytext=(4, 3), textcoords="offset points",
                    fontsize=8, zorder=6)
    pad = 500.0
    ax.set_xlim(wp["E"].min() - pad, wp["E"].max() + pad)
    ax.set_ylim(wp["N"].min() - pad, max(wp["N"].max(), lake.bounds[3]) + 1200.0)
    ax.set_aspect("equal")
    fig.colorbar(sc, ax=ax, shrink=0.6).set_label("Winter 2009/10 peak minus the well's 2006/07\u20132008/09 mean (m)")
    ax.legend(handles=[Patch(fc="#9cc3e6", alpha=0.5, label="catchment of Llyn Rhos Ddu (DEM, D8)"),
                       Patch(fc="none", ec="steelblue", hatch="//", label="ridge draining to the lake"),
                       Line2D([0], [0], color="saddlebrown", lw=2, label=f"ridge (\u2265{FALL_RIDGE_CONTOUR_M:g} m) feeding the warren"),
                       Line2D([0], [0], color="darkgreen", lw=1.5, label="plantation boundary")],
              loc="lower left", fontsize=8.5, framealpha=0.95)
    ax.set_title("The rock ridge, the lake's catchment and the 2009/10 shortfall", fontweight="bold")
    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


def loo_linear(d: pd.DataFrame, col: str) -> tuple[float, float]:
    """1.9.0: the test every surface in Paper 1 passes (Section 3.7): each well left out and predicted from the rest,
    by the linear surface (nearest well outside the hull) and by the network mean. Returns the two median absolute
    errors; a surface is drawn only if the first is the smaller."""
    from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
    x = d.dropna(subset=[col, "E", "N"])
    es, em = [], []
    for i in range(len(x)):
        tr, te = x.drop(x.index[i]), x.iloc[i]
        v = float(LinearNDInterpolator(tr[["E", "N"]].to_numpy(float), tr[col].to_numpy(float))(te["E"], te["N"]))
        if np.isnan(v):
            v = float(NearestNDInterpolator(tr[["E", "N"]].to_numpy(float), tr[col].to_numpy(float))(te["E"], te["N"]))
        es.append(abs(v - te[col])); em.append(abs(float(tr[col].mean()) - te[col]))
    return float(np.median(es)), float(np.median(em))


def winter_peaks(wells: pd.DataFrame) -> pd.DataFrame:
    """1.9.0: per well, the peak of each winter in FALL_WINTER_BASE + FALL_WINTER_SHOW and its shortfall against the
    base mean. A winter is "read" with FALL_WINTER_MIN_READ readings or more. With fewer, but enough months found dry to
    make up the number, the water table stood below the pipe in those months: each dry month's bound is
    model_utils.dry_bounds() (D-281: the recorded dry depth less the upstand, else the well's floor), and the peak is at
    most the highest of the readings and those bounds: "dry", with shortfall_{y}_bound_m an upper bound (the shortfall
    is at least its size). Otherwise "unread". Martin, 2026-11-29: "There seems to be forest wells that have been
    dropped"; then "I don't believe that the 2012 [wells] were actually not recorded" - they were found dry, recorded or
    inferred (01_observation_states.csv), which 01_dry_depths.csv alone does not show."""
    from utils.model_utils import dry_bounds
    rows = []
    for c in wells.columns:
        w = str(c).lower().replace(" ", "")
        s_ = pd.to_numeric(wells[c], errors="coerce")
        db = dry_bounds(w)
        pk, st, bd = {}, {}, {}
        for y in sorted(set(FALL_WINTER_BASE) | set(FALL_WINTER_SHOW)):
            a, b = pd.Timestamp(f"{y - 1}-12-01"), pd.Timestamp(f"{y}-04-30")
            x = s_.loc[a:b].dropna()
            dm = [float(v) for m, v in db.loc[a:b].items() if m not in x.index] if len(db) else []
            if len(x) >= FALL_WINTER_MIN_READ:
                pk[y], st[y], bd[y] = float(x.max()), "read", np.nan
            elif len(x) + len(dm) >= FALL_WINTER_MIN_READ:
                pk[y], st[y], bd[y] = np.nan, "dry", float(max(list(x) + dm))
            else:
                pk[y], st[y], bd[y] = np.nan, "unread", np.nan
        bs = [pk[y] for y in FALL_WINTER_BASE if pd.notna(pk[y])]
        if len(bs) < 2:
            continue
        base = float(np.mean(bs))
        rows.append({"well": w, "base_peak_m": base,
                     **{f"peak_{y}_m": pk[y] for y in FALL_WINTER_SHOW},
                     **{f"shortfall_{y}_m": pk[y] - base for y in FALL_WINTER_SHOW},
                     **{f"shortfall_{y}_bound_m": bd[y] - base for y in FALL_WINTER_SHOW},
                     **{f"status_{y}": st[y] for y in FALL_WINTER_SHOW}})
    return pd.DataFrame(rows)


def plot_winter_shortfall_map(wp: pd.DataFrame, winter_wb: dict, lake, out_path) -> None:
    """1.9.0: one panel per winter in FALL_WINTER_SHOW, each well coloured by its winter-peak shortfall, over the
    hillshade, Llyn Rhos Ddu filled; the panel title gives the winter's October-March P - PET. Interpolated linearly
    between the wells (map_utils.add_idw_surface, method "linear", as the fall map), one colour scale for all panels
    (Martin, 2026-11-29: "Make the maps surface maps rather than point maps")."""
    from matplotlib.colors import TwoSlopeNorm
    from matplotlib.lines import Line2D
    from utils.map_utils import load_dem_hillshade, add_idw_surface
    from utils.config import CLUSTER_LABELS, CLUSTER_MARKERS
    import geopandas as gpd
    d = wp.dropna(subset=["E", "N"])
    lim = float(np.nanmax(np.abs(d[[f"shortfall_{y}_m" for y in FALL_WINTER_SHOW]].to_numpy())))
    norm = TwoSlopeNorm(vmin=-lim, vcenter=0.0, vmax=max(lim * 0.5, 0.1))
    fig, axes = plt.subplots(2, 2, figsize=(15, 12.5), facecolor="white", sharex=True, sharey=True)
    pad = 250.0
    x0, x1, y0, y1 = d["E"].min() - pad, d["E"].max() + pad, d["N"].min() - pad, max(d["N"].max(), lake.bounds[3]) + pad
    for ax, y in zip(axes.ravel(), FALL_WINTER_SHOW):
        load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
        gpd.GeoSeries([lake], crs="EPSG:27700").plot(ax=ax, color="#9cc3e6", edgecolor="#1f4e79", zorder=3.5)
        v = d[f"shortfall_{y}_m"]; ok = v.notna()
        e_s, e_m = loo_linear(d, f"shortfall_{y}_m")
        # Every panel is a surface (Martin, 2026-11-29: "make the 2008-2009 surface map coloured ... flag it as an
        # exception in 3.7"); a panel that fails the Section 3.7 test says so on its face.
        # 1.10.0: a dry well enters the surface by its bound, so the surface reaches every well read that winter; the
        # triangles it rests on are hatched (the fall there is at least as deep). The Section 3.7 test stays on the
        # wells read (loo_linear above).
        ds = d.assign(_v=v.fillna(d[f"shortfall_{y}_bound_m"]), _b=v.isna() & d[f"shortfall_{y}_bound_m"].notna())
        ds = ds[ds["_v"].notna()]
        mesh, gx, gy, surf = add_idw_surface(ax, ds, "_v", easting_col="E", northing_col="N",
                                             cmap=plt.get_cmap("RdBu"), norm=norm, alpha=0.65, zorder=2,
                                             apply_site_mask=True)
        hatch_bound_triangles(ax, ds, ds["_b"])
        cl_ = ax.contour(gx, gy, surf, levels=np.arange(-1.6, 0.81, 0.2), colors="white", linewidths=0.6,
                         alpha=0.7, zorder=3)
        ax.clabel(cl_, fmt="%.1f", fontsize=7, colors="white")
        if not e_s < e_m:
            ax.text(0.99, 0.01, f"exception to the Section 3.7 test: the surface does not beat the network mean\n"
                    f"(left-out error {e_s:.2f} m against {e_m:.2f} m); drawn to show that nothing changed",
                    transform=ax.transAxes, ha="right", va="bottom", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#888888", alpha=0.9), zorder=6)
        dr = d[d[f"status_{y}"] == "dry"]
        if len(dr):
            ax.scatter(dr["E"], dr["N"], s=95, c=dr[f"shortfall_{y}_bound_m"], cmap="RdBu", norm=norm, marker="v",
                       edgecolors="black", linewidths=1.3, zorder=4)
        un = d[d[f"status_{y}"] == "unread"]
        if len(un):
            ax.scatter(un["E"], un["N"], s=55, c="#888888", marker="x", linewidths=1.6, zorder=4)
        for cid, g in d[ok].groupby(d["Cluster"].fillna(-1)):
            mk = CLUSTER_MARKERS.get(int(cid), "o") if cid != -1 else "o"
            sc = ax.scatter(g["E"], g["N"], c=g[f"shortfall_{y}_m"], cmap="RdBu", norm=norm, s=95, marker=mk,
                            edgecolors="black", linewidths=0.7, zorder=4)
        from adjustText import adjust_text
        from utils.config import LABEL_ADJUST_ITER_LIM
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        def _lab(r):
            if r[f"status_{y}"] == "read":
                return f"{r['well'].upper()} {r[f'shortfall_{y}_m']:+.2f}"
            if r[f"status_{y}"] == "dry":
                return f"{r['well'].upper()} \u2264{r[f'shortfall_{y}_bound_m']:+.2f} (dry)"
            return f"{r['well'].upper()} not read"
        tx = [ax.text(r["E"], r["N"], _lab(r), fontsize=8, zorder=5, color="#111111" if r[f"status_{y}"] != "unread"
                      else "#666666", bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.75))
              for _, r in d.iterrows()]
        adjust_text(tx, x=d["E"].to_numpy(float), y=d["N"].to_numpy(float), ax=ax, expand=(1.15, 1.4),
                    force_text=(0.4, 0.8), force_static=(0.3, 0.6), min_arrow_len=3, iter_lim=LABEL_ADJUST_ITER_LIM,
                    arrowprops=dict(arrowstyle="-", color="gray", lw=0.5))
        ax.set_title(f"Winter {y - 1}/{str(y)[2:]}: October\u2013March P \u2212 PET {winter_wb[y]:.0f} mm",
                     loc="left", fontsize=11, fontweight="bold")
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect("equal"); ax.grid(alpha=0.25)
    ax0 = axes[0, 0]
    ax0.annotate("Llyn Rhos Ddu", (lake.centroid.x, lake.centroid.y), xytext=(0, -14), textcoords="offset points",
                 ha="center", fontsize=9, fontstyle="italic", color="#1f4e79", zorder=6)
    handles = [Line2D([0], [0], marker=CLUSTER_MARKERS[c], color="w", markerfacecolor="#cccccc", markeredgecolor="black",
                      markersize=9, label=CLUSTER_LABELS[c]) for c in sorted(CLUSTER_LABELS) if c in CLUSTER_MARKERS
               and c in set(d["Cluster"].dropna().astype(int))]
    handles.append(Line2D([0], [0], marker="o", color="w", markerfacecolor="#cccccc", markeredgecolor="black",
                          markersize=9, label="extended network"))
    handles.append(Line2D([0], [0], marker="v", color="w", markerfacecolor="#cccccc", markeredgecolor="black",
                          markeredgewidth=1.3, markersize=10, label="found dry: the water table below the pipe; peak at most the value shown (\u2264)"))
    handles.append(Line2D([0], [0], marker="x", color="#888888", ls="", markeredgewidth=1.6, markersize=8,
                          label="not read that winter"))
    from matplotlib.patches import Patch
    handles.append(Patch(facecolor="none", edgecolor="#333333", hatch="///", label="surface resting on a dry well's "
                         "bound: the fall there at least as deep"))
    fig.legend(handles=handles, loc="lower center", ncol=4, frameon=False, title="Marker: group, or the well's state")
    base = ", ".join(f"{y - 1}/{str(y)[2:]}" for y in FALL_WINTER_BASE)
    fig.subplots_adjust(left=0.05, right=0.88, bottom=0.11, top=0.93, wspace=0.05, hspace=0.12)
    cax = fig.add_axes([0.90, 0.25, 0.015, 0.5])
    fig.colorbar(sc, cax=cax).set_label(f"Winter peak minus the well's mean peak of {base} (m; negative = lower)",
                                        labelpad=10)
    fig.suptitle(f"The 2009 fall winter by winter: each well's winter peak (December\u2013April) against its own "
                 f"{base} mean, {len(d)} wells; linear interpolation between the wells, dry wells by their bound",
                 fontweight="bold", fontsize=12)
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


def windowed_steps(wells: pd.DataFrame, cwb: pd.Series, search=None, min_side=None) -> pd.DataFrame:
    """1.9.0: per well read through FALL_STEP_FIT_WINDOW, the best single level shift inside FALL_STEP_SEARCH_WINDOW
    (Script 25's step model) and whether AIC and BIC both prefer it to no shift by FALL_STEP_DELTA_IC. `search` and
    `min_side` override the window and the readings needed either side (the sensitivity run)."""
    a, b = (pd.Timestamp(x) for x in FALL_STEP_FIT_WINDOW)
    sa, sb = (pd.Timestamp(x) for x in (search or FALL_STEP_SEARCH_WINDOW))
    FALL_STEP_MIN_SIDE_ = min_side or FALL_STEP_MIN_SIDE
    rows = []
    for w in wells.columns:
        g = pd.DataFrame({"h": pd.to_numeric(wells[w], errors="coerce")}).loc[a:b].join(cwb.rename("cwb"), how="inner")
        g = g.dropna()
        if (g.index < sa).sum() < FALL_STEP_MIN_SIDE_ or (g.index > sb).sum() < FALL_STEP_MIN_SIDE_:
            continue
        y = g["h"].to_numpy(float); n = len(y)
        months = pd.get_dummies(g.index.month, prefix="m", drop_first=True).to_numpy(float)
        base = np.column_stack([np.ones(n), months, g["cwb"].to_numpy(float)])
        b0, *_ = np.linalg.lstsq(base, y, rcond=None)
        rss0 = float(np.sum((y - base @ b0) ** 2))
        best = (np.inf, None, np.nan)
        for i in np.where((g.index >= sa) & (g.index <= sb))[0]:
            X = np.column_stack([base, (np.arange(n) >= i).astype(float)])
            bs, *_ = np.linalg.lstsq(X, y, rcond=None)
            rss = float(np.sum((y - X @ bs) ** 2))
            if rss < best[0]:
                best = (rss, i, float(bs[-1]))
        rss1, i1, size = best
        ll0, ll1 = n * np.log(max(rss0, 1e-300) / n), n * np.log(max(rss1, 1e-300) / n)
        k0 = base.shape[1] + 1; k1 = k0 + 2                   # + shift + its date
        daic = (ll0 + 2 * k0) - (ll1 + 2 * k1); dbic = (ll0 + k0 * np.log(n)) - (ll1 + k1 * np.log(n))
        d = g.index[i1]
        rows.append({"well": str(w).lower().replace(" ", ""), "n_obs": n, "step_date": f"{d:%Y-%m}",
                     "step_date_decimal": d.year + (d.month - 0.5) / 12.0, "step_size_mm": size * 1000.0,
                     "delta_aic": daic, "delta_bic": dbic,
                     "step": bool(daic > FALL_STEP_DELTA_IC and dbic > FALL_STEP_DELTA_IC)})
    return pd.DataFrame(rows)


def plot_step_order_map(so: pd.DataFrame, out_path) -> None:
    """1.9.0 (Martin, 2026-11-29: "I'd like to see a map of the timescales of the lowering of the drop"): the month of
    each well's 2009 step (Script 25's 25_21), as months from January 2009, interpolated piecewise-linearly between the
    wells as the fall map is, with two-monthly contours. Each well is labelled with its step month and size; Llyn Rhos
    Ddu is outlined. A view of the order, not a fitted surface: it rests on the wells that carry a dated 2009 step."""
    from matplotlib.lines import Line2D
    from matplotlib.colors import Normalize
    from utils.map_utils import load_dem_hillshade, add_kml_features, add_en_axes, add_idw_surface
    from utils.config import CLUSTER_COLOURS, CLUSTER_LABELS, CLUSTER_MARKERS
    allw = so.dropna(subset=["E", "N"]).copy()
    d = allw[allw["step"].astype(bool) & (allw["step_size_mm"] < 0)].copy()
    rest = allw.drop(d.index)
    d["months"] = (d["step_date_decimal"] - 2009.0) * 12.0
    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white", dpi=200)
    add_en_axes(ax)
    _, dem_loaded, *_ = load_dem_hillshade(ax, paths.DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
    if not dem_loaded:
        ax.set_facecolor("#EEF2F6")
    lo, hi = float(np.floor(d["months"].min())), float(np.ceil(d["months"].max()))
    cb_ticks = np.arange(np.floor(lo / 2) * 2, hi + 1, 2)
    mesh, gx, gy, surf = add_idw_surface(ax, d, "months", easting_col="E", northing_col="N",
                                         cmap=plt.get_cmap("viridis"), norm=Normalize(vmin=lo, vmax=hi),
                                         alpha=0.6, zorder=2, apply_site_mask=True)
    cl = ax.contour(gx, gy, surf, levels=cb_ticks, colors="white", linewidths=0.8, alpha=0.8, zorder=3)
    _lab = lambda v: f"{pd.Timestamp('2009-01-01') + pd.DateOffset(months=int(round(v))):%b %y}"
    ax.clabel(cl, fmt=_lab, fontsize=8, colors="white")
    feats = []
    try:
        feats = add_kml_features(ax, paths.DATA_DIR)
    except Exception as e:   # noqa: BLE001 - the map stands without the overlays
        note(f"KML features failed: {e}")
    cb = fig.colorbar(mesh, ax=ax, fraction=0.025, pad=0.01, shrink=0.75)
    cb.set_ticks(cb_ticks); cb.set_ticklabels([_lab(v) for v in cb_ticks])
    cb.set_label("Month of the step", labelpad=10)
    handles = []
    for cid, g in d.groupby("Cluster", dropna=False):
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
    ax.scatter(rest["E"], rest["N"], s=60, facecolors="white", edgecolors="black", linewidths=1.2, zorder=5)
    handles.append(Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor="black",
                          markersize=9, label=f"no step {pd.Timestamp(FALL_STEP_SEARCH_WINDOW[0]):%b %Y}\u2013"
                                              f"{pd.Timestamp(FALL_STEP_SEARCH_WINDOW[1]):%b %Y} (any group)"))
    from adjustText import adjust_text
    from utils.config import LABEL_ADJUST_ITER_LIM
    texts = [ax.text(r["E"], r["N"], f"{str(r['well']).upper()} {pd.Timestamp(str(r['step_date'])):%b %y}  "
                     f"{r['step_size_mm'] / 1000:+.2f} m", fontsize=9, color="#111111", zorder=6,
                     bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.8)) for _, r in d.iterrows()]
    texts += [ax.text(r["E"], r["N"], f"{str(r['well']).upper()}", fontsize=8, color="#555555", zorder=6)
              for _, r in rest.iterrows()]
    adjust_text(texts, x=allw["E"].to_numpy(float), y=allw["N"].to_numpy(float), ax=ax, expand=(1.2, 1.5),
                force_text=(0.5, 0.9), force_static=(0.3, 0.6), min_arrow_len=3, iter_lim=LABEL_ADJUST_ITER_LIM,
                arrowprops=dict(arrowstyle="-", color="gray", lw=0.6))
    try:   # name the lake the step is measured from
        from shapely.geometry import Point  # noqa: F401
        from utils.map_utils import _safe_read_kml
        _f = _safe_read_kml(paths.DATA_KML_FEATURES).set_crs(epsg=4326, allow_override=True).to_crs("EPSG:27700")
        _lk = _f[_f.get("Name", pd.Series("", index=_f.index)).fillna("").astype(str)
                 .str.contains(FALL_LAKE_NAME_PATTERN, case=False)].geometry.union_all()
        ax.annotate("Llyn Rhos Ddu", (_lk.centroid.x, _lk.centroid.y), xytext=(0, -16), textcoords="offset points",
                    ha="center", fontsize=10, fontstyle="italic", color="#1f4e79", zorder=6)
    except Exception as e:   # noqa: BLE001 - the map stands without the name
        note(f"lake label failed: {e}")
    lg = ax.legend(handles=handles, loc="lower left", title="Group", fontsize=8, framealpha=0.95); ax.add_artist(lg)
    if feats:
        dedup = {h.get_label(): h for h in feats}
        ax.legend(handles=list(dedup.values()), title="Site Features", loc="upper left", fontsize=8, framealpha=0.95)
    ax.set_title(f"When the 2009 step came: {len(d)} of the {len(allw)} wells read through it stepped down\n"
                 "colour: month of the step, linear between the stepped wells, contours every two months; labels: month "
                 "and size; hollow: no step", 
                 fontweight="bold", fontsize=11)
    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close(fig)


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
        bnd = df["bound"].fillna(False).astype(bool) if "bound" in df else pd.Series(False, index=df.index)
        hatched = hatch_bound_triangles(ax, df, bnd)   # 1.10.0: dry wells enter by their bound
        try:
            add_kml_features(ax, paths.DATA_DIR)
        except Exception as e:   # noqa: BLE001 - the map stands without the overlays
            note(f"KML features failed: {e}")
        if ax.get_legend() is not None:
            ax.get_legend().remove()
        if hatched:
            from matplotlib.patches import Patch
            ax.legend(handles=[Patch(facecolor="none", edgecolor="#333333", hatch="///",
                                     label="resting on a dry well's bound (▼, ≤):\nthe fall there at least as deep")],
                      loc="lower right", fontsize=8, framealpha=0.85)
        for i_, r in df.iterrows():
            cid = r.get("Cluster")
            if bnd.loc[i_]:
                ax.scatter(r["E"], r["N"], c="#222222", s=70, marker="v", edgecolors="black", linewidths=0.6, zorder=5)
                ax.annotate(f"≤{r['value']:+.2f}", (r["E"], r["N"]), xytext=(3, 3), textcoords="offset points",
                            fontsize=8.5, zorder=6, bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none", alpha=0.6))
                continue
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
    # 1.10.0: a fall-map well with no spring that year was found dry; it enters by its bound (spring_bound), so the
    # surface reaches the forest wells (Martin, 2026-11-29: "the surface map cropped so it doesnt extend to all the
    # wells in the forest")
    from utils.model_utils import dry_bounds
    _wcl = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    _wcl.columns = [str(c).lower().replace(" ", "") for c in _wcl.columns]
    _miss = [w_ for w_ in fw.index if w_ not in set(dlo["well"]) and w_ in _wcl.columns]
    _bd = [(w_, spring_bound(_wcl[w_], dry_bounds(w_), lo_year) - float(fw.loc[w_, "mean_pre"])) for w_ in _miss]
    _bd = pd.DataFrame([b_ for b_ in _bd if pd.notna(b_[1])], columns=["well", "value"])
    dlo = pd.concat([dlo.assign(bound=False), _bd.merge(base, on="well").assign(bound=True)], ignore_index=True)
    rpt.add("fall_low_n_dry_bound", int(dlo["bound"].sum()), unit="wells",
            note=f"fall-map wells found dry in spring {lo_year}, entered by their bound (the mean of February-April "
                 "readings or dry bounds, model_utils.dry_bounds, D-281): " + (", ".join(dlo.loc[dlo["bound"], "well"].str.upper()) or "none"))
    daf = after.reset_index()[["well", "rec"]].rename(columns={"rec": "value"}).merge(base, on="well")
    dex = cl[["well", "excess_m"]].rename(columns={"excess_m": "value"}).merge(base, on="well")
    plot_fall_panels([(dlo, f"(a) The drop: spring {lo_year}", f"spring {lo_year} minus the well's {lyf}\u2013{y0 - 1} mean (m)"),
                      (daf, f"(b) What remains: {lo_year + 1}\u2013{y1}", f"mean {lo_year + 1}\u2013{y1} minus the {lyf}\u2013{y0 - 1} mean (m)"),
                      (dex, f"(c) The {lyf}\u2013{y0 - 1} excess over the rain",
                       f"{lyf}\u2013{y0 - 1} observed minus predicted from {y0}\u2013{y1} rain (m)")],
                     OUT_26D_FALL_PANELS,
                     f"The fall after {y0 - 1}, well by well: spring level (MSL of van Willegen et al. 2025); {len(daf)} wells; in {lo_year} "
                     f"{int((~dlo['bound']).sum())} read, {int(dlo['bound'].sum())} found dry (▼, by their bound)")
    saved(OUT_26D_FALL_PANELS)
    # 1.8.0: where the 2009 step began. Step date and size (Script 25's 25_21) against distance from Llyn Rhos Ddu, the
    # coast, and each well's drainage coefficient (a fast-draining well shows a common change sooner)
    import geopandas as gpd
    from shapely.geometry import Point
    import statsmodels.formula.api as smf
    from utils.map_utils import _safe_read_kml
    t21 = pd.read_csv(paths.DIR_25 / "25_21_step_vs_trend.csv")
    so = t21[t21["first_step_group"].astype(str).str.replace(".0", "", regex=False) == "2009"][["well", "dist_coast_m", "step_date", "step_date_decimal",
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
    # 1.9.0: every well read through the step, by Script 25's model inside the search window
    _wc = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    _cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    _wb = (pd.to_numeric(_cl["P_m"], errors="coerce") - pd.to_numeric(_cl["PET"], errors="coerce")).dropna() * 1000.0
    _phi = 0.5 ** (1.0 / config.COASTAL_RAIN_MEMORY_HALF_LIFE_MO)      # D-395: Script 25's published_covariate(), up to
    _cwb = ((_wb - _wb.mean()).ewm(alpha=1.0 - _phi, adjust=False).mean() / (1.0 - _phi))     # a constant and its start
    sw = windowed_steps(_wc, _cwb)
    _m = sw.merge(L[["E", "N", "dist_coast_m"]].reset_index().rename(columns={"w": "well"}), on="well", how="left")
    _cs = pd.read_csv(paths.INT_CLUSTER_STATS)
    _m = _m.merge(_cs.assign(well=_cs["Name_Original"].astype(str).str.lower().str.replace(" ", ""))[["well", "Cluster"]],
                  on="well", how="left")
    _m["dist_lake_m"] = [lake.distance(Point(float(e), float(n_))) if pd.notna(e) else np.nan
                         for e, n_ in zip(_m["E"], _m["N"])]
    _m.round(4).to_csv(OUT_26D_FALL_STEP_WINDOW, index=False)
    saved(OUT_26D_FALL_STEP_WINDOW)
    plot_step_order_map(_m, OUT_26D_FALL_STEP_MAP)
    saved(OUT_26D_FALL_STEP_MAP)
    _dm = _m[_m["step"] & (_m["step_size_mm"] < 0)].assign(months=lambda x: (x["step_date_decimal"] - 2009.0) * 12.0)
    _es, _em = loo_linear(_dm, "months")
    rpt.add("fall_step_window_loo_surface_months", _es, unit="months", note="median left-out error of the step-month "
            "surface (Paper 1 Section 3.7 test), wells that step down")
    rpt.add("fall_step_window_loo_mean_months", _em, unit="months", note="median left-out error of the mean step month")
    _dn = _m[_m["step"] & (_m["step_size_mm"] < 0)]
    nw_ = (f"every well read through {FALL_STEP_FIT_WINDOW[0][:7]}..{FALL_STEP_FIT_WINDOW[1][:7]} ({FALL_STEP_MIN_SIDE}+ "
           f"readings either side of the search window {FALL_STEP_SEARCH_WINDOW[0][:7]}..{FALL_STEP_SEARCH_WINDOW[1][:7]}); "
           "Script 25's step model, AIC and BIC both by 2.0 (26d_fall_2009_step_window.csv)")
    rpt.add("fall_step_window_n_wells", len(_m), unit="wells", note=nw_)
    rpt.add("fall_step_window_n_down", len(_dn), unit="wells", note="a preferred downward step; " + nw_)
    if len(_dn):
        _r, _p = stats.spearmanr(_dn["dist_lake_m"], _dn["step_date_decimal"], nan_policy="omit")
        rpt.add("fall_step_window_lake_rho", float(_r), unit="", note="Spearman, step date against distance from the lake; " + nw_)
        rpt.add("fall_step_window_lake_p", float(_p), unit="", note="its p; " + nw_)
        rpt.add("fall_step_window_first_month", str(_dn.sort_values("step_date_decimal")["step_date"].iloc[0]), unit="date",
                note="earliest: " + ", ".join(_dn.loc[_dn["step_date_decimal"] == _dn["step_date_decimal"].min(), "well"].str.upper()))
        rpt.add("fall_step_window_last_month", str(_dn.sort_values("step_date_decimal")["step_date"].iloc[-1]), unit="date",
                note="latest: " + ", ".join(_dn.loc[_dn["step_date_decimal"] == _dn["step_date_decimal"].max(), "well"].str.upper()))
        result("2009 step, every well read", f"{len(_dn)} of {len(_m)} stepped down; date against distance from the lake "
               f"rho {_r:+.2f} (p {_p:.4f})")
    _sens = windowed_steps(_wc, _cwb, search=FALL_STEP_SENS_SEARCH, min_side=FALL_STEP_SENS_MIN_SIDE)
    _cmp = _m[["well", "step_date"]].merge(_sens[["well", "step_date"]], on="well", suffixes=("", "_sens"))
    rpt.add("fall_step_window_sens_n_wells", len(_cmp), unit="wells",
            note=f"wells in both runs: the search from {FALL_STEP_SEARCH_WINDOW[0][:7]} and from {FALL_STEP_SENS_SEARCH[0][:7]}")
    rpt.add("fall_step_window_sens_n_moved", int((_cmp["step_date"] != _cmp["step_date_sens"]).sum()), unit="wells",
            note="of those, wells whose step month changes when the search opens six months earlier: "
                 + ", ".join(_cmp.loc[_cmp["step_date"] != _cmp["step_date_sens"], "well"].str.upper()))
    # 1.9.0: the winter-peak shortfall, every well read in the base winters
    wp = winter_peaks(_wc)
    wp = wp.merge(L[["E", "N"]].reset_index().rename(columns={"w": "well"}), on="well", how="left")
    wp = wp.merge(_cs.assign(well=_cs["Name_Original"].astype(str).str.lower().str.replace(" ", ""))[["well", "Cluster"]],
                  on="well", how="left")
    wp["dist_lake_m"] = [lake.distance(Point(float(e), float(n_))) if pd.notna(e) else np.nan
                         for e, n_ in zip(wp["E"], wp["N"])]
    _wbm = (pd.to_numeric(_cl["P_m"], errors="coerce") - pd.to_numeric(_cl["PET"], errors="coerce")) * 1000.0
    winter_wb = {y: float(_wbm.loc[f"{y - 1}-10-01":f"{y}-03-31"].sum()) for y in set(FALL_WINTER_BASE) | set(FALL_WINTER_SHOW)}
    wp.round(4).to_csv(OUT_26D_FALL_WINTER_PEAKS, index=False)
    saved(OUT_26D_FALL_WINTER_PEAKS)
    plot_winter_shortfall_map(wp, winter_wb, lake, OUT_26D_FALL_WINTER_MAP)
    saved(OUT_26D_FALL_WINTER_MAP)
    nwp = (f"winter peak (Dec-Apr max, {FALL_WINTER_MIN_READ}+ readings) minus the well's mean peak of winters "
           f"{FALL_WINTER_BASE} (2+ of them); 26d_fall_winter_peaks.csv")
    rpt.add("fall_winter_n_wells", len(wp), unit="wells", note="wells read in the base winters; " + nwp)
    rpt.add("gap_window_start", str(config.RECORD_FIT_START)[:10], unit="date",
            note="the first month of the spring-level and summer-minimum window (config.RECORD_FIT_START, D-347)")
    for y in sorted(set(FALL_WINTER_BASE) | set(FALL_WINTER_SHOW)):
        rpt.add(f"fall_winter_wb_{y}_mm", winter_wb[y], unit="mm", note=f"October {y - 1} to March {y} P - PET, RAF Valley")
    rpt.add("fall_winter_wb_base_mean_mm", float(np.mean([winter_wb[y] for y in FALL_WINTER_BASE])), unit="mm",
            note=f"mean October-March P - PET of winters {FALL_WINTER_BASE}")
    _grp = wp["Cluster"].map(lambda c: GROUP_KEY.get(int(c), "ext") if pd.notna(c) else "ext")
    for y in FALL_WINTER_SHOW:
        col = f"shortfall_{y}_m"
        rpt.add(f"fall_winter_{y}_median_m", float(wp[col].median()), unit="m", note=f"median shortfall, all wells; " + nwp)
        for gk, g in wp.groupby(_grp):
            if g[col].notna().any():
                rpt.add(f"fall_winter_{y}_{gk}_median_m", float(g[col].median()), unit="m",
                        note=f"median shortfall, group {gk} ({int(g[col].notna().sum())} wells); " + nwp)
                rpt.add(f"fall_winter_{y}_{gk}_min_m", float(g[col].min()), unit="m",
                        note=f"largest shortfall, group {gk}; " + nwp)
                rpt.add(f"fall_winter_{y}_{gk}_max_m", float(g[col].max()), unit="m",
                        note=f"smallest shortfall (or largest excess), group {gk}; " + nwp)
        for _st in ("dry", "unread"):
            _ws = wp.loc[wp[f"status_{y}"] == _st, "well"].str.upper()
            rpt.add(f"fall_winter_{y}_n_{_st}", len(_ws), unit="wells",
                    note=f"wells read in the base winters that were {_st} in winter {y - 1}/{str(y)[2:]}: "
                         + (", ".join(_ws) or "none") + "; " + nwp)
        _es, _em = loo_linear(wp, col)
        rpt.add(f"fall_winter_{y}_loo_surface_m", _es, unit="m",
                note="median left-out error of the linear surface (Paper 1 Section 3.7 test); " + nwp)
        rpt.add(f"fall_winter_{y}_loo_mean_m", _em, unit="m", note="median left-out error of the network mean; " + nwp)
        if y == min(yy for yy in FALL_WINTER_SHOW if float(wp[f"shortfall_{yy}_m"].median()) < -0.1):
            # 1.10.3 (Martin, 2026-11-29: "every number should be a field"; the highlight "a step in winter 2009/10"):
            # the first winter whose median shortfall exceeds 0.1 m, as dates a document renders %Y and %y
            rpt.add("fall_first_short_winter_start", f"{y - 1}-12-01", unit="date",
                    note="first winter (December-April) with a median winter-peak shortfall below -0.1 m: its December; " + nwp)
            rpt.add("fall_first_short_winter_end", f"{y}-04-30", unit="date", note="the same winter's April; " + nwp)
        ok = wp[[col, "dist_lake_m"]].dropna()
        _rl, _pl = stats.spearmanr(ok["dist_lake_m"], ok[col])
        rpt.add(f"fall_winter_{y}_lake_rho", float(_rl), unit="", note="Spearman, shortfall against distance from the lake; " + nwp)
        rpt.add(f"fall_winter_{y}_lake_p", float(_pl), unit="", note="its p; " + nwp)
    # 1.9.0: the ridge that feeds the warren (outside the lake's catchment) against the plantation edge
    ridge, cat, rfeed = ridge_feed(lake)
    _feats = _safe_read_kml(paths.DATA_KML_FEATURES).set_crs(epsg=4326, allow_override=True).to_crs("EPSG:27700")
    forest = _feats[_feats.get("Name", pd.Series("", index=_feats.index)).fillna("") == "Forest"].geometry.union_all()
    wp["d_ridge_feed_m"] = [rfeed.distance(Point(float(e), float(n_))) for e, n_ in zip(wp["E"], wp["N"])]
    wp["d_forest_edge_m"] = [(-1.0 if forest.contains(Point(float(e), float(n_))) else 1.0)
                             * forest.exterior.distance(Point(float(e), float(n_))) for e, n_ in zip(wp["E"], wp["N"])]
    wp["in_lake_catchment"] = [bool(cat.contains(Point(float(e), float(n_)))) for e, n_ in zip(wp["E"], wp["N"])]
    wp[["well", "E", "N", "Cluster", "d_ridge_feed_m", "d_forest_edge_m", "in_lake_catchment", "dist_lake_m"]
       + [f"shortfall_{y}_m" for y in FALL_WINTER_SHOW]].round(4).to_csv(OUT_26D_FALL_RIDGE_WELLS, index=False)
    saved(OUT_26D_FALL_RIDGE_WELLS)
    nrg = (f"ridge = project DEM at or above {FALL_RIDGE_CONTOUR_M:g} m; the lake's surface catchment traced by priority-flood "
           f"and D8 on the Welsh LiDAR 2020-22 at {FALL_CATCH_CELL_M:g} m (data/geo/lidar_wg_2020_22_10m.tif); "
           "26d_fall_ridge_distances.csv")
    rpt.add("fall_ridge_area_ha", ridge.area / 1e4, unit="ha", note=nrg)
    rpt.add("fall_lake_catchment_ha", cat.area / 1e4, unit="ha", note=nrg)
    rpt.add("fall_ridge_in_catchment_ha", ridge.intersection(cat).area / 1e4, unit="ha", note="ridge draining to the lake; " + nrg)
    rpt.add("fall_lake_catchment_wells", int(wp["in_lake_catchment"].sum()), unit="wells",
            note="wells inside the lake's catchment: " + ", ".join(wp.loc[wp["in_lake_catchment"], "well"].str.upper()))
    _rr, _ = stats.spearmanr(wp["d_ridge_feed_m"], wp["d_forest_edge_m"])
    rpt.add("fall_ridge_forest_dist_rho", float(_rr), unit="", note="Spearman between the two distances; " + nrg)
    for y in FALL_WINTER_SHOW:
        col = f"shortfall_{y}_m"
        x = wp.copy()
        x[col] = x[col].fillna(x[f"shortfall_{y}_bound_m"])   # a dry well enters by its bound
        x = x.dropna(subset=[col, "d_ridge_feed_m", "d_forest_edge_m"])
        for nm, v in (("ridge", "d_ridge_feed_m"), ("forest", "d_forest_edge_m")):
            r_, p_ = stats.spearmanr(x[v], x[col])
            rpt.add(f"fall_winter_{y}_{nm}_rho", float(r_), unit="", note=f"Spearman, shortfall against {v} ({len(x)} wells, dry wells by their bound); " + nrg)
            rpt.add(f"fall_winter_{y}_{nm}_p", float(p_), unit="", note="its p")
        for nm, a, b in (("ridge_given_forest", "d_ridge_feed_m", "d_forest_edge_m"),
                         ("forest_given_ridge", "d_forest_edge_m", "d_ridge_feed_m")):
            r_, p_ = _partial_rank(x, a, b, col)
            rpt.add(f"fall_winter_{y}_{nm}_partial", r_, unit="", note=f"partial Spearman, {a} with {b} held fixed; " + nrg)
            rpt.add(f"fall_winter_{y}_{nm}_partial_p", p_, unit="", note="its p")
    plot_ridge_map(wp, ridge, cat, rfeed, forest, lake, OUT_26D_FALL_RIDGE_MAP)
    saved(OUT_26D_FALL_RIDGE_MAP)
    # 1.10.0: the drainage coefficient before the fall against the fall
    b3 = prefall_beta3(_wc, _cl, wp["well"].tolist())
    b3 = b3.merge(wp[["well", "E", "N", "Cluster", "d_forest_edge_m", "d_ridge_feed_m", "dist_lake_m"]
                     + [f"shortfall_{y}_m" for y in FALL_WINTER_SHOW] + [f"shortfall_{y}_bound_m" for y in FALL_WINTER_SHOW]],
                  on="well", how="left")
    b3.round(5).to_csv(OUT_26D_FALL_PREFALL_B3, index=False)
    saved(OUT_26D_FALL_PREFALL_B3)
    nb3 = (f"beta_3 by the headline model (fit_ssm, intercept, dry months bounded), {FALL_PREFALL_WINDOW[0]} to "
           f"{FALL_PREFALL_WINDOW[1]} ('pre', {FALL_PREFALL_MIN_OBS}+ months) and from {config.RECORD_FIT_START} ('post'); "
           "26d_fall_prefall_beta3.csv")
    xp = b3.dropna(subset=["b3_pre"])
    rpt.add("fall_prefall_b3_n_wells", len(xp), unit="wells", note="wells with a pre-fall fit; " + nb3)
    rpt.add("fall_prefall_b3_n_months_min", float(xp["n_pre"].min()), unit="months", note="fewest months in a pre-fall fit; " + nb3)
    rpt.add("fall_prefall_b3_n_months_max", float(xp["n_pre"].max()), unit="months", note="most months in a pre-fall fit; " + nb3)
    rpt.add("fall_prefall_b3_n_at_bound", int(xp["b3_pre_at_bound"].sum()), unit="wells",
            note="pre-fall fits at the model's lower bound (config.MODEL_B_BETA3_MIN, D-332): " + (", ".join(xp.loc[xp["b3_pre_at_bound"], "well"].str.upper()) or "none"))
    rpt.add("fall_prefall_b3_no_fit", int(b3["b3_pre"].isna().sum()), unit="wells",
            note="wells read too briefly before the fall for a fit: " + (", ".join(b3.loc[b3["b3_pre"].isna(), "well"].str.upper()) or "none"))
    _pp = b3.dropna(subset=["b3_pre", "b3_post"])
    rpt.add("fall_prefall_b3_pre_post_rho", float(stats.spearmanr(_pp["b3_pre"], _pp["b3_post"])[0]), unit="",
            note=f"Spearman, pre-fall beta_3 against beta_3 from {config.RECORD_FIT_START}, {len(_pp)} wells; " + nb3)
    for tag in ("pre", "post"):
        for y in (2010, 2012):
            col = f"shortfall_{y}_m"
            x = b3.assign(**{col: b3[col].fillna(b3[f"shortfall_{y}_bound_m"])}).dropna(subset=[f"b3_{tag}", col, "d_forest_edge_m"])
            r_, p_ = stats.spearmanr(x[f"b3_{tag}"], x[col])
            rpt.add(f"fall_{tag}_b3_winter_{y}_rho", float(r_), unit="",
                    note=f"Spearman, {tag}-fall beta_3 against the winter {y - 1}/{str(y)[2:]} shortfall ({len(x)} wells, dry wells by their bound); " + nb3)
            rpt.add(f"fall_{tag}_b3_winter_{y}_p", float(p_), unit="", note="its p")
            if y == 2010:
                for nm, a, b in (("b3_given_forest", f"b3_{tag}", "d_forest_edge_m"),
                                 ("forest_given_b3", "d_forest_edge_m", f"b3_{tag}")):
                    r_, p_ = _partial_rank(x, a, b, col)
                    rpt.add(f"fall_{tag}_b3_winter_{y}_{nm}_partial", r_, unit="",
                            note=f"partial Spearman with the shortfall, {a} with {b} held fixed ({len(x)} wells); " + nb3)
                    rpt.add(f"fall_{tag}_b3_winter_{y}_{nm}_partial_p", p_, unit="", note="its p")
    # 1.13.0 (Martin 2026-12-17, Paper C v1_13): a pre-fall fit AT the bound (b3_pre_at_bound) is a limit, not a
    # measurement - the true beta_3 is at or below MODEL_B_BETA3_MIN, so those wells are the slowest but their order
    # among themselves is unknown. The 2009/10 rank correlation over every order of them (ranked below every fitted
    # well), and without them, so the published rho is shown not to rest on the bound.
    import itertools
    _x = b3.assign(_sf=b3["shortfall_2010_m"].fillna(b3["shortfall_2010_bound_m"])).dropna(subset=["b3_pre", "_sf", "d_forest_edge_m"])
    _bw = list(_x.index[_x["b3_pre_at_bound"].astype(bool)])
    _rs = []
    for _perm in itertools.permutations(range(len(_bw))):
        _y = _x["b3_pre"].copy()
        for _i, _k in zip(_bw, _perm):
            _y[_i] = -1.0 - _k
        _rs.append(float(stats.spearmanr(_y, _x["_sf"])[0]))
    _nb = _x[~_x["b3_pre_at_bound"].astype(bool)]
    nbo = (f"pre-fall beta_3 against the 2009/10 winter shortfall ({len(_x)} wells, dry wells by their bound), the "
           f"{len(_bw)} wells at the bound ranked below every fitted well in each possible order; " + nb3)
    rpt.add("fall_pre_b3_winter_2010_rho_bound_order_min", min(_rs) if _rs else float("nan"), unit="", note="lowest Spearman rho over the orders: " + nbo)
    rpt.add("fall_pre_b3_winter_2010_rho_bound_order_max", max(_rs) if _rs else float("nan"), unit="", note="highest Spearman rho over the orders: " + nbo)
    rpt.add("fall_pre_b3_winter_2010_rho_without_bound", float(stats.spearmanr(_nb["b3_pre"], _nb["_sf"])[0]), unit="",
            note=f"Spearman rho with the wells at the bound left out ({len(_nb)} wells); " + nb3)
    rpt.add("fall_pre_b3_winter_2010_n_without_bound", float(len(_nb)), unit="wells", note="wells in fall_pre_b3_winter_2010_rho_without_bound")
    # 1.10.1: the same correlation allowing for the spatial autocorrelation of both maps
    sp = spatial_rank_test(b3, "b3_pre", "shortfall_2010_m")
    nsp = (f"pre-fall beta_3 against the 2009/10 shortfall, {sp['n']} wells; Clifford-Richardson-Hemon / Dutilleul "
           f"effective sample size from rank autocorrelograms in {FALL_SPATIAL_CLASSES} distance classes; " + nb3)
    for k, u, note_ in (("moran_a", "", "Moran's I of the beta_3 ranks (inverse distance)"),
                        ("moran_a_p", "", f"its permutation p ({FALL_SPATIAL_PERM})"),
                        ("moran_b", "", "Moran's I of the shortfall ranks (inverse distance)"),
                        ("moran_b_p", "", f"its permutation p ({FALL_SPATIAL_PERM})"),
                        ("neff", "wells", "effective sample size"),
                        ("p_spatial", "", "p of the rank correlation on the effective sample size"),
                        ("r_detrended", "", "rank correlation with a linear east/north trend removed from both"),
                        ("p_detrended", "", "its p"),
                        ("r_within", "", "rank correlation within clusters (ranks taken and centred by cluster)"),
                        ("p_within", "", "its p")):
        rpt.add(f"fall_pre_b3_winter_2010_{k}", sp[k], unit=u, note=f"{note_}; " + nsp)
    # 1.10.2: the two partial correlations, their p allowing for the spatial autocorrelation of the residuals
    _xb = b3.assign(shortfall_2010_m=b3["shortfall_2010_m"].fillna(b3["shortfall_2010_bound_m"]))
    for nm, a_, z_ in (("b3_given_forest", "b3_pre", "d_forest_edge_m"), ("forest_given_b3", "d_forest_edge_m", "b3_pre")):
        pp = spatial_partial_test(_xb, a_, "shortfall_2010_m", z_)
        rpt.add(f"fall_pre_b3_winter_2010_{nm}_partial_neff", pp["neff"], unit="wells",
                note=f"effective sample size of the two rank residuals ({pp['n']} wells); " + nsp)
        rpt.add(f"fall_pre_b3_winter_2010_{nm}_partial_p_spatial", pp["p_spatial"], unit="",
                note=f"p of the partial rank correlation ({pp['r']:+.3f}) on that effective sample size, less one for "
                     "the variable held fixed; " + nsp)
    # 1.12.0 (Martin 2026-12-10, "add the pre-fall test"): the same ranking with no model. Each well's lag-1
    # autocorrelation rho_1 of the calendar-month anomaly over the pre-fall months (utils.model_utils.model_free_efold;
    # the e-folding time -1/ln rho_1 ranks with it), against the 2009/10 shortfall and against Paper C's excess that
    # drained (Script 25, 25_31c A_null_m: the single drop at every well). A slow well has a HIGH rho_1, so the sign is the
    # opposite of beta_3's. The SE of each rho_1 is about sqrt((1 - rho_1^2)/n): on 2-4 years it is wide (key _rho1_se_median).
    _src = pd.read_csv(paths.OUT_25_SOURCE_WELLS)[["well", "A_null_m"]]
    _src["well"] = _src["well"].astype(str).str.lower().str.replace(" ", "")
    b3m = b3.merge(_src, on="well", how="left")
    b3m.round(5).to_csv(OUT_26D_FALL_PREFALL_B3, index=False)   # rewritten with the model-free columns and A_null_m
    xm = b3m.assign(_sf2010=b3m["shortfall_2010_m"].fillna(b3m["shortfall_2010_bound_m"])).dropna(subset=["rho1_pre"])
    nmf = (f"rho_1 of the calendar-month anomaly over {FALL_PREFALL_WINDOW[0]} to {FALL_PREFALL_WINDOW[1]} (no model), "
           f"{FALL_PREFALL_MIN_OBS}+ consecutive-month pairs; 26d_fall_prefall_beta3.csv")
    rpt.add("fall_prefall_mf_n_wells", len(xm), unit="wells", note="wells with a pre-fall model-free time; " + nmf)
    _se = np.sqrt((1 - xm["rho1_pre"] ** 2) / xm["n_mf_pre_pairs"])
    rpt.add("fall_prefall_mf_rho1_se_median", float(_se.median()), unit="", note="median SE of a well's rho_1, sqrt((1-rho^2)/n); " + nmf)
    rpt.add("fall_prefall_mf_efold_median", float(xm["efold_mf_pre"].median()), unit="months",
            note="median pre-fall model-free e-folding time -1/ln rho_1; " + nmf)
    _xb3 = xm.dropna(subset=["b3_pre"])
    rpt.add("fall_prefall_mf_vs_b3_rho", float(stats.spearmanr(_xb3["rho1_pre"], _xb3["b3_pre"])[0]), unit="",
            note=f"Spearman, pre-fall rho_1 against pre-fall beta_3 ({len(_xb3)} wells; negative = they agree); " + nmf)
    for nm, tgt, lab in (("winter_2010", "_sf2010", "the 2009/10 winter shortfall (dry wells by their bound)"),
                         ("excess", "A_null_m", "Paper C's excess that drained (Script 25, 25_31c A_null_m)")):
        x = xm.dropna(subset=[tgt])
        r_, p_ = stats.spearmanr(x["rho1_pre"], x[tgt])
        rpt.add(f"fall_prefall_mf_{nm}_n", len(x), unit="wells", note=f"wells in the test against {lab}; " + nmf)
        rpt.add(f"fall_prefall_mf_{nm}_rho", float(r_), unit="", note=f"Spearman, pre-fall rho_1 against {lab}; " + nmf)
        rpt.add(f"fall_prefall_mf_{nm}_p", float(p_), unit="", note="its p, wells taken as independent")
        spm = spatial_rank_test(x, "rho1_pre", tgt)
        for k in ("neff", "p_spatial", "r_within", "p_within"):
            rpt.add(f"fall_prefall_mf_{nm}_{k}", spm[k], unit="wells" if k == "neff" else "",
                    note=f"{k} as for fall_pre_b3_winter_2010_{k}, pre-fall rho_1 against {lab}; " + nmf)
        result(f"pre-fall model-free vs {nm}", f"{len(x)} wells; rho {r_:+.2f} (p {p_:.3g}); spatial n_eff "
               f"{spm['neff']:.1f}, p {spm['p_spatial']:.3g}; within clusters {spm['r_within']:+.2f}")
    _sl = xp.nsmallest(4, "b3_pre")["well"].str.upper().tolist()
    rpt.add("fall_prefall_b3_slowest", len(_sl), unit="wells", note="the slowest-draining wells before the fall: " + ", ".join(_sl))
    plot_prefall_beta3_map(b3, lake, OUT_26D_FALL_PREFALL_B3_MAP)
    saved(OUT_26D_FALL_PREFALL_B3_MAP)
    plot_fall_by_band_beta3(b3, OUT_26D_FALL_BANDS_B3_FIG)   # 1.11.0 (J-42)
    saved(OUT_26D_FALL_BANDS_B3_FIG)
    _r10 = stats.spearmanr(xp["b3_pre"], xp["shortfall_2010_m"].fillna(xp["shortfall_2010_bound_m"]), nan_policy="omit")[0]
    result("pre-fall beta_3", f"{len(xp)} wells; against the 2009/10 shortfall rho {_r10:+.2f}")
    result("2009 fall by winter", "; ".join(f"{y - 1}/{str(y)[2:]} median {wp[f'shortfall_{y}_m'].median():+.2f} m"
                                          for y in FALL_WINTER_SHOW))
    s_ = so.dropna(subset=["dist_lake_m", "step_date_decimal"])
    nso = (f"Script 25's 2009 steps (25_21, first_step_group 2009), {len(s_)} wells; distance from Llyn Rhos Ddu "
           "(data/geo/Features.kml)")
    rpt.add("fall_step_order_n_wells", len(s_), unit="wells", note=nso)
    if len(s_) >= 3:   # with too few 2009 steps there is no order to test (D-394: none on the warren's own rain record)
        r_d, p_d = stats.spearmanr(s_["dist_lake_m"], s_["step_date_decimal"])
        r_s, p_s = stats.spearmanr(s_["dist_lake_m"], s_["step_size_mm"])
        r_c, p_c = stats.spearmanr(s_["dist_coast_m"], s_["step_date_decimal"])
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
    else:
        result("2009 step order", f"{len(s_)} wells with a 2009 step: no order to test")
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
