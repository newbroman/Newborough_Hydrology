"""
18_wtf_spatial.py — Water Table Fluctuation (WTF) method: specific yield well by well, and its spatial mapping.
=================
Water Table Fluctuation (WTF) Method — Individual Well Analysis and Spatial Mapping
Newborough Warren Coastal Sand Dune Aquifer, 2005–2026

Outputs:
    18_wtf_01_well_sy_estimates.csv      — reference well S_a table (Table S1)
    18_wtf_02_spatial_sy_map.png         — point map (plot_metric_map, as script 04)
    18_wtf_03_sy_contour.png             — IDW contour surface, reference wells only
    18_wtf_04_sy_contour_extended.png    — IDW contour surface, reference + extended wells
    18_wtf_05_halflife_map.png           — IDW contour of t½ = −ln(2)/ln(1 − β₃) (months)
    18_wtf_06_mean_reversion_atlas.png   — 1.21.0: 1/β₃ (months, the mean-reversion time) in Script 07's atlas style, C4 marked (Paper 1 Fig 14)
    18_wtf_05a_recip_beta3_map.png       — IDW contour of t_R = −1/ln(1 − β₃) (months)
    18_wtf_05_storage_drainage_index.csv — per-well storage–drainage index
                                           τ = S_a/β₃ with S_a, β₃, t½, cluster
                                           (diagnostic only — see note below)
    18_wtf_06_aquifer_diagnostic_synthesis.png — t½ vs ΔNSE scatter sized by S_a
    18_wtf_07_sy_spatial_trends.csv      — open-dune planar S_a trend and
                                           within-forest S_a spatial correlations

Notes:
    - τ = S_a/β₃ (`storage_drainage_index_months`) is the STORAGE–DRAINAGE INDEX.
      It has units of months but is NOT a decay timescale and must never be
      cited as a duration or used to compute a decay fraction. The decay
      quantities are t_R = −1/ln(1 − β₃) (e-folding) and t½ = −ln(2)/ln(1 − β₃) (half-life), both
      specific-yield-independent and related by t½ = 0.693·t_R. τ correlates
      with t½ at r = 0.98 across the network, so the two produce near-identical
      spatial patterns, but differ in absolute value by roughly 2.5×. τ is
      legitimate where it RANKS wells; it is wrong wherever an absolute
      duration is asserted. It is emitted here as a diagnostic only: it is not
      mapped, and it is not offered in 18_report_numbers.csv.
    - Forest wells (Land_Cover forest; 1.25.0, D-349: by land cover, not group) receive interception
      correction per well: R_eff = (1 - FOREST_INTERCEPTION)*P - PET (config.py); a well inside the
      2017 clearfell is not corrected from CLEARFELL_DATE_ISO on.
      Interception fraction measured at
      C3f (the former C5) and applied across both forest groups.
    - D-348: per-well estimates and maps keep every well; the cluster summaries of per-well values
      (cluster means and medians, t½ ranges, the synthesis figure's cluster means) use only the
      cluster-level wells (In_Cluster_Level in 02_cluster_stats; boundary and set-aside wells out).
    - Under the k=5 partition all clusters are analytically usable; the old
      EXCLUDE_CLUSTERS list (tidal / lake) is empty.
    - 18_wtf_07_sy_spatial_trends.csv carries two independent diagnostics.
      (a) The OPEN-DUNE PLANE is fitted to the open wells (Land_Cover) less the edge wells (1.25.0). The forested wells all
      lie outside the convex hull of the open-dune network, so the plane is
      neither evaluated nor reported at their positions and must never be
      extrapolated beneath the plantation. (b) The WITHIN-FOREST CORRELATIONS
      use forested wells only and involve no open-dune comparison. The two
      blocks are deliberately not combined: differencing forest S_a against the
      extrapolated open-dune plane was tested and rejected as unsound (see
      CHANGELOG_delta_2026-08-10_18_sy_spatial_trends.md).
    - Extended wells use Best_Match_Cluster from 06_pear_membership_audit_sitewide.csv
    - Extended wells shown as open symbols on extended contour map
    - Forest contour values carry additional uncertainty (Freeman, 2008)

References:
    Healy, R.W. and Cook, P.G. (2002) Hydrogeology Journal 10, 91-109.
    Freeman, S. (2008) Hydrological impact of Corsican pine at Newborough Warren.
"""

__version__ = "1.30.0"  # 2026-12-31 (changelog 2026-12-31d, D-399; Martin 2026-12-31: "Yes, apply the correction."): the half-life t½ is -ln(2)/ln(1 - beta_3), exact for the monthly step (utils.model_utils.half_life_from_beta3), no longer ln(2)/beta_3. Column and key names unchanged. Was "1.29.0"  # 2026-12-31 (changelog 2026-12-31c; Martin 2026-12-31: "go ahead with T-R on that basis and correct the 1/B3 [approximations] where necessary"): the per-well recession times, their group means and the correlation with S_a: t_R is -1/ln(1 - beta_3), the exact monthly e-folding time (utils.model_utils.efold_from_beta3), no longer its small-beta_3 approximation 1/beta_3. Column and key names unchanged. Was "1.28.1"  # 2026-12-25 (T-229, D-342; Martin asked for the report's out-of-date figures to be fixed): 18_wtf_05_halflife_map.png drops "(D-192)" from its title, and its CEH14 note reads "fitted floor not defined (implied floor above ground)" in place of "Model B not defined (implied base above ground)" (translated at the plot; the CSV Exclude_Reason text is unchanged). Figure labels only; every CSV, key and value unchanged. Was "1.28.0"  # 2026-12-10 (Martin: "panel b to the supplementary"): Paper 1 Figure 14 (18_wtf_06_mean_reversion_atlas.png) is the model-free map alone; the SSM e-folding map with its lower bounds is 18_wtf_06b_mean_reversion_ssm.png (Supplementary Material), same colour scale; the per-well values of both are 18_wtf_06c_mean_reversion_per_well.csv. Keys unchanged. Was "1.27.0"  # 2026-12-10 (Martin, audit A9b: "do both - model-free panel and lower bounds"): Paper 1 Figure 14 (18_wtf_06_mean_reversion_atlas.png) becomes two panels on one colour scale: (a) the model-free mean-reversion time at every reference well (utils/model_utils.model_free_efold, as Script 48 publishes it); (b) the SSM e-folding time -1/ln(1 - beta_3) on the full record (03_19), each well whose beta_3 is not significantly positive drawn at -1/ln(1 - (beta_3 + 1.96 SE)), ringed and labelled ">=": the shortest time its record allows. CEH13 is now drawn (a lower bound) instead of left out; a well whose Model B is not defined (CEH14) is still crossed. Was 1/beta_3; the e-folding form is the one Paper 1 section 3.5 defines. New keys fig14_*. Additive: no existing key moves. Was "1.26.0"  # 2026-12-07 (J-61, T-229 group (a); Martin 2026-12-07 "go ahead with the first group"): group 5's per-cluster recession keys are renamed C5_* -> C3f_* (C3f_halflife_min, _max, _mean, C3f_recip_b3_mean; D-348). Values unchanged; report9's bound fields follow. Was "1.25.2"  # 2026-11-28: the five map titles name the fit window from RECORD_FIT_START (D-347), not "2005"; no number changes. Was "1.25.1"  # 2026-11-28 (D-320 Note, Martin: "use apparent specific yield everywhere"): S_a is labelled the apparent specific yield (Healy and Cook, 2002) in figure titles, axis labels and the banner; no number changes. Was "1.25.0"  # 2026-11-27 (D-349 rule 4, A13; D-349 (1)): the per-well canopy correction (reference, windowed and extended wells) is keyed on the well's Land_Cover (the polygon; 01_locations.in_forest for an extended well), not its group, and a well inside the 2017 clearfell is not corrected from CLEARFELL_DATE_ISO on; the open-dune plane is the open wells less the land-cover edge wells (Edge), and the within-forest correlations select forest by Land_Cover; the extended wells are cut at RECORD_FIT_START as the reference wells are (D-347). Was "1.24.0"  # 2026-11-27 (D-348): cluster summaries of per-well values (t½ ranges and Table 6 summary, cluster-mean Sy, synthesis-figure cluster means) from cluster-level wells; per-well maps and tables keep every well; text names C3f. Was "1.23.0"  # Hollingham (2026) — 2026-11-26 (D-347): WTF S_a events are read from config.RECORD_FIT_START (January 2010).
# 1.22.0  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "1.21.0"  # Hollingham (2026) - 2026-11-22. 18_wtf_06_mean_reversion_atlas.png: Paper 1 Figure 14 as the mean-
#   reversion time 1/β₃ (not t½), full-record basis (D-192), drawn by Script 07's make_coefficient_map, C4 marked as
#   not identified under Model B (Martin, reading copy 2026-11-21).
__version_prev__ = "1.20.0"  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). Script 03 1.31.0's 03_19 and
#   03_master_data carry Model B: β₃ is bounded positive, so the "negative β₃" rule no longer removes CEH14. Its Model B is
#   not defined (implied base DRAINAGE_DATUM − α/β₃ above ground), and a well like that is now left out of the t½, 1/β₃ and
#   τ products with its own reason, counted in recession_n_excluded_datum. Everything else here is a rate (t½, 1/β₃,
#   S_a/β₃) and uses no datum; it follows the switched β₃ unchanged in code.
# 1.19.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.19.0  # Hollingham (2026) — 2026-11-05. D8 (spec NRG_spec_water_balance_diagnostic_2026-11-04,
#   signed off Martin 23:20): a WINDOWED mode. wtf_windowed_wells() runs the same event rule over the months
#   before and after config.MODEL_AB_SPLIT_DATE and writes per-well Sy for each side to
#   18_wtf_06_well_sy_by_window.csv, so Script 55's split-sample test can fit its Sy on the side it trains on
#   instead of borrowing a full-record value that has seen the test months. A well with fewer than MIN_WINDOW_EVENTS
#   qualifying events in a window is skipped in that direction and counted in the row. Additive: no existing
#   output changes, and no new pipeline step.
# 1.18.0  # Hollingham (2026) — 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the per-cluster mean of the per-well Sy_median; new rows well_sy_cluster_mean_c<k> in
#   18_report_numbers.csv, one per cluster, from the in-memory well_results written to
#   18_wtf_01_well_sy_estimates.csv. No analysis change.
# 1.17.1  # Hollingham (2026) — 2026-10-08. Comments only: Paper 1's tables were renumbered when
#   its benchmark table moved to Paper M (D-244), so "Paper 1 Table 7" now reads Table 6. No code or output changes.
# 1.17.0  # Hollingham (2026) — 2026-09-30. The event rules come from config
#   (WTF_EVENT_MIN_RISE_M / _MIN_NET_RECH_M / _SY_MIN / _SY_MAX) instead of module locals and literals,
#   shared with Script 17. Values and outputs unchanged.
# 1.16.0  # Hollingham (2026) — 2026-09-30. T-96 batch 3: 18_report_numbers.csv
#   carries wtf_n_events_per_well_min/_max/_mean -- rising-limb events per reference well, from
#   the in-memory well_results written to 18_wtf_01_well_sy_estimates.csv (report9 §4.2.4
#   "27--73 qualifying rising-limb events per well (mean 52 ...)"). No analysis change.
# 1.15.0  # Hollingham (2026) — 2026-09-28. T-91: 18_report_numbers.csv also carries
#   the network-wide Pearson r (and p) between Sy_median and 1/β₃ over the reference
#   network's non-excluded wells (sy_recip_beta3_correlation_r/_p), computed from the in-memory
#   sdi_df already built by compute_storage_drainage_index() -- so the report8 §3.4.5 / 
#   report10 §5.6.1 "r = 0.11" citation binds to a committed value. Also its n, and the r between the
#   per-well τ and t½ (sdi_vs_halflife_correlation_r; the documents said 0.98, the committed table
#   gives 0.94). No output value changes.
#
# 1.14.0  # Hollingham (2026) — 2026-09-27. T-84: 18_report_numbers.csv also
#   carries the C4 half-life range on the comparison window (C4_halflife_{min,max,mean}_window,
#   from 03_master_data.csv) — report9 §4.9.3 quotes it to show the window overstates the C4
#   recessions — and CEH13's t½ and β₃ p-value on both bases (halflife_ceh13_*,
#   beta3_pvalue_ceh13_full_record), which the Figure 55 caption quotes for the excluded well.
#   Additive; the maps and every existing key are unchanged.
# 1.13.1  # Hollingham (2026) — 2026-09-27. Unused imports removed
#   (DATA_KML_SITE_BOUNDARY, DATA_KML_STREAMS; D-204, spec NRG_spec_site_outline_B). No behaviour change.
# 1.13.0  # Hollingham (2026) — 2026-09-25. D-195 (a monthly change is one calendar month): both WTF loops difference the joined
#   frame on the calendar before dropping incomplete months, so a rise across a missed
#   visit is no longer counted as one month's.
# 1.12.0  Hollingham (2026) — 2026-09-24. D-192: the per-well β₃ behind
#   the half-life map, the 1/β₃ map, the storage–drainage index (Table 7) and the
#   §4.9.3 cluster summaries is read under config.PER_WELL_RECESSION_BASIS —
#   "full_record" from Script 03's 03_19 (its full-record fit), "comparison_window"
#   from 03_master_data as before. One loader, _per_well_beta3(); every consumer
#   carries a `basis` column, the map titles name it, and the report-number notes
#   say which. The near-zero-β₃ exclusion of CEH13 no longer quotes a number
#   ("≈ 526 months" was the window value of an earlier run and was in two docstrings).
# 1.11.0  # Hollingham (2026) — 2026-09-23. The per-well
#   loops in wtf_individual_wells() and wtf_extended_wells() now report
#   progress through console_utils.track() (in-place bar; their bodies print
#   nothing per well) — Martin, 2026-09-23: a script that runs past 30 s
#   shows progress (T-76). No output changes.
# 1.10.0  # Hollingham (2026) — 2026-09-05. Emits
#   18_wtf_08_cluster_half_life_summary.csv: per-cluster t half min/median/max
#   and n over the non-excluded wells (Paper 1 Table 6). Emission only; the
#   per-well 18_wtf_05 is unchanged. Full precision (D-035).
# v1.9.2  # Hollingham (2026) — 2026-08-19. Reads the per-well
#   WTF Sy table from OUT_18_WELL_SY_TABLE; INT_WTF_WELL_SY is retired
#   (D-038). Pure path/symbol change, values identical.
#   Also drops the duplicate write of well_results to the retired
#   outputs/17_wtf_well_sy.csv (D-038): one frame, one path.
#
# v1.9.1  # Hollingham (2026) -- 2026-08-18. Store-time rounding removed (D-035): these values
#   are written to CSV at the precision they were computed, and rounding
#   happens where they are displayed. Three decimals is a display rule for
#   quantities of order one; applied at storage it costs a significant
#   figure on the small ones - beta_3 ~ 0.018, Sy ~ 0.31 - and the loss
#   compounds through every statistic taken afterwards.
#
# v1.9.0  # Hollingham (2026) — 2026-08-10
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys
import os
from pathlib import Path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'utils'))

import pandas as pd
import numpy as np
import matplotlib
import statsmodels.api as sm
from scipy import stats as scipy_stats

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped, track,
)
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from utils.paths import (
    make_all_dirs, OUT_DIR, DIR_18, INT_WELLS_CLEAN, INT_CLIMATE,
    INT_LOCATIONS, INT_CLUSTER_STATS, INT_MASTER_DATA, INT_WELLS_EXTENDED,
    OUT_03_PER_WELL_RECESSION, INT_WELLS_ALL,
    INT_PEAR_AUDIT_SITEWIDE, DATA_DIR,
    INT_LCSC_MODEL_STATS,
    OUT_18_WELL_SY_TABLE, OUT_18_SY_MAP, OUT_18_SY_CONTOUR,
    OUT_18_SY_CONTOUR_EXT, OUT_18_WELL_SY_TABLE, OUT_18_HALFLIFE_MAP, OUT_18_MEAN_REVERSION_ATLAS, OUT_18_MEAN_REVERSION_SSM, OUT_18_MEAN_REVERSION_CSV,
    OUT_18_STORAGE_DRAINAGE_INDEX_CSV,
    OUT_18_AQUIFER_SYNTHESIS, OUT_18_REPORT_NUMBERS,
    OUT_18_SY_SPATIAL_TRENDS,
    OUT_18_CLUSTER_HALFLIFE_SUMMARY,
    OUT_18_WELL_SY_BY_WINDOW,
)
from utils.report_numbers_utils import ReportNumbers
from utils.model_utils import efold_from_beta3, half_life_from_beta3  # 1.29.0
from utils.config import (
    CLUSTER_LABELS, CLUSTER_COLOURS, CLUSTER_MARKERS,
    FOREST_INTERCEPTION, FOREST_CIDS,
    BW_MODE, get_cmap, REFERENCE_CUTOFF_DATE,
    RIDGE_REF_E, RIDGE_REF_N, PER_WELL_RECESSION_BASIS,
    WTF_EVENT_MIN_RISE_M, WTF_EVENT_MIN_NET_RECH_M, WTF_EVENT_SY_MIN, WTF_EVENT_SY_MAX,
    MODEL_AB_SPLIT_DATE,
    RECORD_FIT_START, CLEARFELL_DATE_ISO,   # 1.25.0 (D-349 (1); D-349 rule 4)
)
from utils.render_utils import render_figure
make_all_dirs()

# ── Dynamic end year for map titles ───────────────────────────────────────────
_END_YEAR = pd.Timestamp(REFERENCE_CUTOFF_DATE).year
_START_YEAR = pd.Timestamp(RECORD_FIT_START).year   # 1.25.2: titles name the fit window (D-347), not 2005


# Wells excluded from contour interpolation — physically outside sand aquifer
# CEH12 sits on the bedrock ridge in a forested area; its WTF Sy reflects
# fractured rock response rather than dune sand storage and must not be
# interpolated onto the sand aquifer Sy surface.
# Wells excluded from contour interpolation — physically anomalous settings
# CEH12: sits on the bedrock ridge in a forested area; WTF Sy reflects
#         fractured rock response rather than dune sand storage.
# CEH15: forest well located in a low-lying slack within the plantation;
#         slack topography dominates water table dynamics, WTF underestimates
#         Sy relative to upland forest sand. Interception correction also
#         unreliable for a partially-open slack canopy setting.
RIDGE_EXCLUDE = ['ceh12', 'ceh15']
# Additional exclusion for τ = Sy / β₃ map only:
# CEH13: extremely low β₃ (0.002) gives τ ≈ 124 months — a >10× outlier
#         that dominates the colourbar and masks meaningful spatial variation
#         in the 2–15 month range. The near-zero β₃ likely reflects minimal
#         hydraulic gradient rather than genuine aquifer sluggishness.
TAU_EXCLUDE = ['ceh13']
# FOREST_INTERCEPTION and FOREST_CIDS imported from config.py.
EXCLUDE_CLUSTERS    = []         # under k=5 all clusters are analytically usable
MIN_EVENTS          = 15         # minimum qualifying events for confidence flag
# A window holds roughly half the record, so the full-record floor of 5 events would admit a Sy
# resting on almost nothing. 1.19.0 keeps the same floor for each window and records which wells it
# drops, rather than lowering it: a direction with too few recharge events has no Sy, and Script 55
# skips that well in that direction (D8).
MIN_WINDOW_EVENTS   = 5          # qualifying events needed in a window for a windowed Sy

apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures
plt.rcParams.update({'font.sans-serif': ['Arial', 'DejaVu Sans'], 'axes.labelsize': 11, 'axes.titlesize': 11, 'xtick.labelsize': 9, 'ytick.labelsize': 9})


def _cluster_level(df: pd.DataFrame, col: str = "Well") -> pd.DataFrame:
    """D-348: the rows of a per-well frame whose well enters cluster-level summaries (In_Cluster_Level)."""
    from utils.cluster_series import in_cluster_level
    cs = pd.read_csv(INT_CLUSTER_STATS)
    keep = set(cs.loc[in_cluster_level(cs), "Match_ID"].astype(str).str.lower().str.strip().str.replace(" ", ""))
    return df[df[col].astype(str).str.lower().str.strip().str.replace(" ", "").isin(keep)]


_COVER: dict | None = None


def _norm_key(name) -> str:
    from utils.data_utils import normalize_well_name
    return normalize_well_name(str(name)).lower()


def _cover(well) -> dict:
    """1.25.0 (D-349 rule 4, A13): {"forest", "felled", "edge"} for one well. Land cover is Script 02's Land_Cover (the
    polygon), else 01_locations.in_forest (cluster_series.land_cover_lookup) for a well 02 does not list; "felled" is
    inside the 2017 clearfell polygon (WMC3, FE2, FE4); "edge" is Script 02's Edge, else cluster_series.is_edge."""
    global _COVER
    if _COVER is None:
        import json
        from shapely.geometry import shape, Point
        from shapely.ops import unary_union
        from utils.cluster_series import land_cover_lookup
        from utils.paths import DATA_CLEARFELL
        lc = dict(land_cover_lookup())
        edge = {}
        cs = pd.read_csv(INT_CLUSTER_STATS)
        if "Land_Cover" in cs.columns:
            lc.update({_norm_key(n): str(v).strip().lower() for n, v in zip(cs["Match_ID"], cs["Land_Cover"])})
        if "Edge" in cs.columns:
            edge = {_norm_key(n): str(v).strip().lower() in {"true", "1", "1.0"}
                    for n, v in zip(cs["Match_ID"], cs["Edge"])}
        geo = unary_union([shape(f["geometry"]) for f in json.loads(DATA_CLEARFELL.read_text())["features"]])
        loc = pd.read_csv(INT_LOCATIONS)
        felled = {_norm_key(n) for n, e, nn in zip(loc["Name"], loc["E"], loc["N"]) if geo.covers(Point(e, nn))}
        _COVER = {"lc": lc, "edge": edge, "felled": felled}
    from utils.cluster_series import is_edge
    k = _norm_key(well)
    return {"forest": _COVER["lc"].get(k) == "forest", "felled": k in _COVER["felled"],
            "edge": _COVER["edge"].get(k, is_edge(k))}


def _net_recharge(merged, well, apply_forest_correction=True):
    """1.25.0 (D-349 rule 4): net recharge with the canopy correction by the well's land cover. Returns (net_R,
    corrected): FOREST_INTERCEPTION under forest cover, none in the open, none from CLEARFELL_DATE_ISO on at a well
    inside the clearfell; corrected is True when any month is corrected."""
    c = _cover(well)
    fr = pd.Series(FOREST_INTERCEPTION if (c["forest"] and apply_forest_correction) else 0.0, index=merged.index)
    if c["felled"]:
        fr[fr.index >= pd.Timestamp(CLEARFELL_DATE_ISO)] = 0.0
    return merged["P_m"] * (1 - fr) - merged["PET"], bool((fr > 0).any())


def load_well_data(out_root):
    """Load individual well time series, climate, locations and cluster assignments."""
    wells_df   = pd.read_csv(INT_WELLS_CLEAN,
                              index_col=0, parse_dates=True)
    # D-347 (2026-11-26): WTF events are read from config.RECORD_FIT_START (January 2010) onward
    wells_df = wells_df[wells_df.index >= pd.Timestamp(RECORD_FIT_START)]
    climate    = pd.read_csv(INT_CLIMATE, parse_dates=["Date"])
    cluster_df = pd.read_csv(INT_CLUSTER_STATS)
    locations  = pd.read_csv(INT_LOCATIONS)

    climate    = climate.set_index("Date")
    wells_df.index = pd.to_datetime(wells_df.index)

    cluster_df["norm"] = cluster_df["Match_ID"].str.lower().str.strip()
    locations["norm"]  = locations["Match_ID"].str.lower().str.strip()

    return wells_df, climate, cluster_df, locations


def wtf_individual_wells(wells_df, climate, cluster_df, locations,
                         apply_forest_correction=True):
    """
    Event-based WTF S_a for every individual reference well.
    Returns DataFrame sorted by cluster then well name.

    apply_forest_correction — when False, the canopy interception correction is
        skipped for the forested clusters and gross rainfall is used throughout.
        This is a DIAGNOSTIC path only, used by compute_sy_spatial_trends() to
        show that the within-forest S_a gradient is not manufactured by the
        correction. The default True path produces every published S_a value.
    """
    rows = []

    for well in track(wells_df.columns, lambda w: w):
        well_norm = well.lower().strip().replace(" ", "")

        # Cluster lookup
        match = cluster_df[cluster_df["norm"].str.replace(" ","") == well_norm]
        if match.empty:
            continue
        cluster = int(match["Cluster"].iloc[0])
        if cluster in EXCLUDE_CLUSTERS:
            continue

        # Align with climate
        # Differenced on the monthly calendar BEFORE incomplete months drop, so
        # a rise across a missed month is not counted as one month's (D-195).
        merged = wells_df[[well]].join(climate[["P_m","PET"]], how="inner").sort_index()
        merged["dh"] = merged[well].diff()
        merged = merged.dropna(subset=[well, "P_m", "PET"])
        if len(merged) < 24:
            continue

        # Interception correction by the well's land cover (1.25.0, D-349 rule 4; was: by group)
        merged["net_R"], corrected = _net_recharge(merged, well, apply_forest_correction)

        # Event selection
        events = merged[
            (merged["net_R"] > WTF_EVENT_MIN_NET_RECH_M) &
            (merged["dh"]    > WTF_EVENT_MIN_RISE_M)
        ].copy()
        events["sy_i"] = events["net_R"] / events["dh"]
        events = events[(events["sy_i"] > WTF_EVENT_SY_MIN) & (events["sy_i"] < WTF_EVENT_SY_MAX)]

        n = len(events)
        if n < 5:
            continue

        # Location lookup
        loc = locations[locations["norm"].str.replace(" ","") == well_norm]
        if loc.empty:
            continue

        rows.append({
            "Well":      well,
            "Cluster":   cluster,
            "Easting":   float(loc["E"].iloc[0]),
            "Northing":  float(loc["N"].iloc[0]),
            "Sy_median": float(events["sy_i"].median()),
            "Sy_Q25":    float(events["sy_i"].quantile(0.25)),
            "Sy_Q75":    float(events["sy_i"].quantile(0.75)),
            "n_events":  n,
            "Corrected": corrected,
            "Confidence": "High" if n >= MIN_EVENTS else "Low",
        })

    df = pd.DataFrame(rows).sort_values(["Cluster","Well"]).reset_index(drop=True)
    print(f"  {len(df)} wells processed  "
          f"({len(df[df['Confidence']=='High'])} high confidence)")
    return df


def wtf_windowed_wells(wells_df, climate, cluster_df,
                       split_date=None) -> pd.DataFrame:
    """
    Per-well WTF S_a on each side of ``split_date`` — the windowed mode of D8.

    Same event rule, same interception correction and the same D-195 calendar
    differencing as wtf_individual_wells(); the only difference is that the aligned
    frame is cut at ``split_date`` before events are selected. One row per well,
    carrying both windows, so a caller can see at a glance whether a well has a S_a
    in the direction it needs.

    Why it exists. Script 55's split-sample test (Stage G) is a FORECASTING test, and
    a forecasting model may not be handed a specific yield estimated partly on the
    months it is about to predict. The full-record ``Sy_median`` of 18_wtf_01 has seen
    every month, so the forward test reads the pre-split S_a here and the reverse test
    the post-split one.

    A window with fewer than MIN_WINDOW_EVENTS qualifying events yields no S_a for that
    side: the column is NaN and ``skipped_windows`` names the direction. Nothing is
    substituted — there is no defensible default S_a for a well.

    Locations are not looked up: this table is not mapped.
    """
    split = pd.Timestamp(split_date or MODEL_AB_SPLIT_DATE)
    rows = []

    for well in track(wells_df.columns, lambda w: w):
        well_norm = well.lower().strip().replace(" ", "")

        match = cluster_df[cluster_df["norm"].str.replace(" ", "") == well_norm]
        if match.empty:
            continue
        cluster = int(match["Cluster"].iloc[0])
        if cluster in EXCLUDE_CLUSTERS:
            continue

        # Differenced on the monthly calendar BEFORE incomplete months drop (D-195),
        # exactly as the full-record loop does, so the two agree well by well.
        merged = wells_df[[well]].join(climate[["P_m", "PET"]], how="inner").sort_index()
        merged["dh"] = merged[well].diff()
        merged = merged.dropna(subset=[well, "P_m", "PET"])
        if merged.empty:
            continue

        merged["net_R"], corrected = _net_recharge(merged, well)   # 1.25.0: by land cover

        row = {"Well": well, "Cluster": cluster, "Corrected": corrected,
               "split_date": split.strftime("%Y-%m-%d")}
        skipped = []
        for tag, sub in (("pre", merged[merged.index < split]),
                         ("post", merged[merged.index >= split])):
            events = sub[(sub["net_R"] > WTF_EVENT_MIN_NET_RECH_M) &
                         (sub["dh"] > WTF_EVENT_MIN_RISE_M)].copy()
            events["sy_i"] = events["net_R"] / events["dh"]
            events = events[(events["sy_i"] > WTF_EVENT_SY_MIN) &
                            (events["sy_i"] < WTF_EVENT_SY_MAX)]
            n = len(events)
            row[f"n_months_{tag}"] = int(len(sub))
            row[f"n_events_{tag}"] = n
            if n < MIN_WINDOW_EVENTS:
                row[f"Sy_median_{tag}"] = np.nan
                row[f"Sy_Q25_{tag}"] = np.nan
                row[f"Sy_Q75_{tag}"] = np.nan
                skipped.append(tag)
            else:
                row[f"Sy_median_{tag}"] = float(events["sy_i"].median())
                row[f"Sy_Q25_{tag}"] = float(events["sy_i"].quantile(0.25))
                row[f"Sy_Q75_{tag}"] = float(events["sy_i"].quantile(0.75))
        row["skipped_windows"] = " ".join(skipped)
        rows.append(row)

    df = pd.DataFrame(rows).sort_values(["Cluster", "Well"]).reset_index(drop=True)
    n_pre = int(df["Sy_median_pre"].notna().sum())
    n_post = int(df["Sy_median_post"].notna().sum())
    print(f"  {len(df)} wells: {n_pre} with a pre-{split:%Y-%m} S_a, {n_post} with a post-{split:%Y-%m} S_a")
    return df


def _fit_open_dune_plane(open_df):
    """OLS plane S_a ~ Easting + Northing over the open-dune wells (km-centred)."""
    e0, n0 = float(open_df["Easting"].mean()), float(open_df["Northing"].mean())
    X = sm.add_constant(pd.DataFrame({
        "E_km": (open_df["Easting"]  - e0) / 1000.0,
        "N_km": (open_df["Northing"] - n0) / 1000.0,
    }, index=open_df.index))
    fit = sm.OLS(open_df["Sy_median"], X).fit()
    b_e, b_n = float(fit.params["E_km"]), float(fit.params["N_km"])
    grad = float(np.hypot(b_e, b_n))
    # Compass azimuth of the direction of INCREASING Sy (degrees from grid north)
    azimuth = float(np.degrees(np.arctan2(b_e, b_n)) % 360.0)
    return fit, e0, n0, b_e, b_n, grad, azimuth


def _forest_correlations(forest_df, label, rows):
    """Append Pearson r/p of S_a against each spatial predictor for one subset."""
    for col, pred in (("ground_elev_m", "Elevation"),
                      ("dist_ridge",    "Dist_from_ridge"),
                      ("Easting",       "Easting")):
        r, pv = scipy_stats.pearsonr(forest_df[col], forest_df["Sy_median"])
        rows.append({"block": "forest_corr", "series": label,
                     "metric": f"r_vs_{pred}",  "value": float(r),
                     "n": len(forest_df), "unit": "Pearson r"})
        rows.append({"block": "forest_corr", "series": label,
                     "metric": f"p_vs_{pred}", "value": float(pv),
                     "n": len(forest_df), "unit": "p"})


def compute_sy_spatial_trends(well_results, well_results_uncorrected, locations):
    """
    Two spatial diagnostics on the per-well WTF specific yields.

    (a) OPEN-DUNE PLANAR TREND — an OLS plane fitted to the per-well S_a of the
        three open-dune clusters (C1 Lake Edge, C2 Dune, C3 Western Residual).
        Reported as the gradient magnitude, the compass azimuth of increasing
        S_a, the residual standard deviation and the per-component coefficients.
        The forested clusters are excluded by construction: every forested well
        lies outside the convex hull of the open-dune network, so the plane is
        not evaluated at their positions and must not be extrapolated beneath
        the plantation.

    (b) WITHIN-FOREST SPATIAL CORRELATIONS — Pearson r between per-well S_a and
        elevation, distance from the ridge reference point and easting, over
        the forested clusters only. This mirrors the within-forest coefficient
        regression of Script 10c, but is computed here because the per-well S_a
        table does not exist at Script 10c's position in the run order.
        Robustness variants drop the two anomalous ridge-flank wells, and the
        uncorrected series repeats the correlations on S_a computed without the
        canopy interception correction, establishing that the gradient is not
        an artefact of that correction.

    The two blocks are independent. Differencing forest S_a against the
    extrapolated open-dune plane is NOT performed and must not be reinstated.
    """
    loc = locations[["norm", "ground_elev_m"]].copy()

    def _prepare(df):
        d = df.copy()
        d["norm"] = d["Well"].str.lower().str.strip()
        d = d.merge(loc, on="norm", how="left")
        d["dist_ridge"] = np.hypot(d["Easting"]  - RIDGE_REF_E,
                                   d["Northing"] - RIDGE_REF_N)
        return d

    corr_df = _prepare(well_results)
    unc_df  = _prepare(well_results_uncorrected)

    rows = []

    # ── (a) open-dune plane ──────────────────────────────────────────────────
    # 1.25.0 (D-349 rule 4, A13): the open wells by land cover, less the edge wells, whose cover is ambiguous (WMC3
    # was in the plane as a group-3 well; NW1 and NW2 sit beside the broadleaf restock). Boundary wells stay: this is
    # per-well work.
    _cv = corr_df["Well"].map(_cover)
    corr_df["_forest"] = _cv.map(lambda c: c["forest"])
    corr_df["_edge"] = _cv.map(lambda c: c["edge"])
    unc_df["_forest"] = unc_df["Well"].map(lambda w: _cover(w)["forest"])
    open_df = corr_df[~corr_df["_forest"] & ~corr_df["_edge"]].dropna(
        subset=["Sy_median", "Easting", "Northing"])
    if len(open_df) < 6:
        warn("Too few open-dune wells for a planar S_a fit — block skipped")
    else:
        fit, e0, n0, b_e, b_n, grad, azimuth = _fit_open_dune_plane(open_df)
        for metric, value, unit in (
            ("n",              float(fit.nobs),                    "wells"),
            ("r2",             float(fit.rsquared),                "-"),
            ("const",          float(fit.params["const"]),         "S_a"),
            ("coef_E_per_km",  b_e,                                "S_a/km"),
            ("p_E",            float(fit.pvalues["E_km"]),         "p"),
            ("coef_N_per_km",  b_n,                                "S_a/km"),
            ("p_N",            float(fit.pvalues["N_km"]),         "p"),
            ("grad_per_km",    grad,                               "S_a/km"),
            ("azimuth_deg",    azimuth,                            "degrees"),
            ("resid_sd",       float(np.sqrt(fit.mse_resid)),      "S_a"),
            ("centroid_E",     e0,                                 "m"),
            ("centroid_N",     n0,                                 "m"),
        ):
            rows.append({"block": "open_dune_plane", "series": "corrected",
                         "metric": metric,
                         "value": float(value),
                         "n": int(fit.nobs), "unit": unit})
        result("Open-dune S_a plane",
               f"n={int(fit.nobs)}, R2={fit.rsquared:.3f}, "
               f"{grad:.4f} S_a/km at {azimuth:.0f}\u00b0")

    # ── (b) within-forest correlations ───────────────────────────────────────
    forest = corr_df[corr_df["_forest"]].dropna(          # 1.25.0: forest by land cover
        subset=["Sy_median", "ground_elev_m"])
    forest_unc = unc_df[unc_df["_forest"]].dropna(
        subset=["Sy_median", "ground_elev_m"])

    if len(forest) < 5:
        warn("Too few forested wells for within-forest S_a correlations — skipped")
    else:
        _forest_correlations(forest, "corrected", rows)
        _forest_correlations(forest_unc, "uncorrected", rows)
        for drop in (["ceh14"], ["ceh13"], ["ceh13", "ceh14"]):
            sub = forest[~forest["norm"].isin(drop)]
            if len(sub) >= 5:
                _forest_correlations(sub, "corrected_drop_" + "_".join(drop), rows)
        r_e = [r for r in rows if r["series"] == "corrected"
               and r["metric"] == "r_vs_Elevation"][0]["value"]
        r_d = [r for r in rows if r["series"] == "corrected"
               and r["metric"] == "r_vs_Dist_from_ridge"][0]["value"]
        result(f"Within-forest S_a (n={len(forest)})",
               f"r vs elevation {r_e:+.3f}, r vs ridge distance {r_d:+.3f}")

    return pd.DataFrame(rows)


def plot_spatial_map(well_results, out_path):
    """
    Point map of well-level WTF S_a using plot_metric_map from map_utils.
    Identical infrastructure to script 04 — DEM/OSM base, KML overlays,
    cluster markers.
    """
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'utils'))

    data_dir = DATA_DIR

    try:
        from utils.map_utils import plot_metric_map
    except ImportError:
        warn("map_utils not available — skipping point map")
        return

    map_df = well_results.rename(columns={
        "Cluster": "Cluster_ID",
        "Sy_median": "WTF_Sy_median",
    })[["Easting","Northing","Cluster_ID","WTF_Sy_median"]].copy()

    plot_metric_map(
        map_df      = map_df,
        value_col   = "WTF_Sy_median",
        title       = (f"WTF apparent specific yield $S_a$ (event median) — Newborough Warren {_START_YEAR}–{_END_YEAR}\n"
                       f"Forest group values (C4, C3f) corrected for {FOREST_INTERCEPTION:.0%} canopy interception "
                       "(Freeman, 2008); spatial canopy variability means "
                       "Forest estimates are approximate"),
        output_path = out_path,
        cmap        = get_cmap("RdYlGn"),
        data_dir    = data_dir,
        vmin        = 0.10,
        vmax        = 0.40,
    )
    print(f"  Point map saved → {out_path.name}")


def plot_contour_map(well_results, out_path):
    """
    IDW-interpolated contour surface of WTF S_a across the site.
    Greyscale hillshade DEM background (load_dem_hillshade) with semi-transparent
    S_a pcolormesh surface overlaid. Interpolation (linear griddata via
    add_idw_surface) clipped to the NNR site boundary via make_site_mask.
    Forest cluster wells hatched to signal interception uncertainty.
    """
    from matplotlib.lines import Line2D
    from utils.map_utils import (
        load_dem_hillshade, add_kml_features, add_en_axes, add_idw_surface,
    )

    # ── Figure ────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white", dpi=200)
    add_en_axes(ax)

    # Layer 1 — greyscale hillshade DEM
    _, dem_loaded, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
    if not dem_loaded:
        warn("DEM hillshade unavailable — plain background used")
        ax.set_facecolor("#EEF2F6")

    # Layer 2 — semi-transparent Sy surface (pcolormesh + contour lines)
    mesh, gx, gy, surf_masked = add_idw_surface(
        ax, well_results, "Sy_median",
        easting_col="Easting", northing_col="Northing",
        cmap=get_cmap("RdYlGn"), vmin=0.10, vmax=0.40,
        alpha=0.65, zorder=2, apply_site_mask=True,
    )
    cl = ax.contour(gx, gy, surf_masked, levels=10,
                    colors="black" if BW_MODE else "white",
                    linewidths=0.6, alpha=0.6, zorder=3)
    ax.clabel(cl, fmt="%.2f", fontsize=7,
              colors="black" if BW_MODE else "white")

    # Layer 3 — KML site features
    site_feature_handles = []
    try:
        site_feature_handles = add_kml_features(ax, DATA_DIR)
        print(f"  KML features added ({len(site_feature_handles)} layers)")
    except Exception as e:
        warn(f"KML features failed: {e}")

    # Colourbar
    cbar = fig.colorbar(mesh, ax=ax, fraction=0.025, pad=0.01, shrink=0.75)
    cbar.set_label("Apparent specific yield $S_a$  (WTF event median, linear interpolation)",
                   fontsize=10, labelpad=10)

    cluster_handles = []
    for cid in sorted(CLUSTER_LABELS.keys()):
        sub = well_results[well_results["Cluster"] == cid]
        if sub.empty:
            continue
        sizes = 60 + (sub["n_events"] - 20) * 1.2
        hatch = "//" if cid in FOREST_CIDS else None
        ax.scatter(sub["Easting"], sub["Northing"],
                   c=CLUSTER_COLOURS[cid],
                   s=sizes, marker=CLUSTER_MARKERS[cid],
                   edgecolors="black", linewidths=0.8,
                   alpha=0.92, zorder=5, hatch=hatch)
        cluster_handles.append(Line2D(
            [0],[0], marker=CLUSTER_MARKERS[cid], color="w",
            markerfacecolor=CLUSTER_COLOURS[cid],
            markeredgecolor="black", markersize=10,
            label=CLUSTER_LABELS[cid]))

    # Sy value labels
    for _, row in well_results.iterrows():
        ax.annotate(f"{row['Sy_median']:.2f}",
                    (row["Easting"], row["Northing"]),
                    xytext=(4, 4), textcoords="offset points",
                    fontsize=6, color="#111111", zorder=6)

    # Legends
    cluster_leg = ax.legend(
        handles=cluster_handles, loc="lower left",
        title="Cluster  (// = interception correction applied)",
        fontsize=8, framealpha=0.95, edgecolor="#CCCCCC")
    ax.add_artist(cluster_leg)
    if site_feature_handles:
        ax.legend(handles=site_feature_handles, title="Site Features",
                  loc="upper left", fontsize=8,
                  framealpha=0.95, edgecolor="#CCCCCC")

    ax.set_title(
        f"Interpolated WTF Apparent Specific Yield ($S_a$) Surface — Newborough Warren {_START_YEAR}–{_END_YEAR}\n"
        "Linear griddata interpolation of event-based median S_a per well  |  "
        "Greyscale hillshade DEM + KML overlays\n"
        "Forest group values (C4, C3f) interception-corrected (Freeman, 2008) — "
        "interpolation in Forest zone is approximate",
        fontsize=9, fontweight="bold", pad=10)

    ax.tick_params(labelsize=8)
    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close()
    print(f"  Contour map saved → {out_path.name}")


def wtf_extended_wells(climate, locations, out_root):
    """
    Apply event-based WTF S_a to the 20 extended network wells.
    Cluster assignments from 06_pear_membership_audit_sitewide.csv
    (Best_Match_Cluster column). Interception correction by land cover (in_forest; 1.25.0).
    Returns DataFrame in same format as wtf_individual_wells(), with
    Network='Extended' column added.
    """
    try:
        wells_ext  = pd.read_csv(INT_WELLS_EXTENDED,
                                  index_col=0, parse_dates=True)
        membership = pd.read_csv(INT_PEAR_AUDIT_SITEWIDE)
    except Exception as e:
        warn(f"Could not load extended well data: {e}")
        return None

    wells_ext.index = pd.to_datetime(wells_ext.index)
    wells_ext = wells_ext[wells_ext.index >= pd.Timestamp(RECORD_FIT_START)]   # 1.25.0 (D-347), as the reference wells
    membership['norm'] = (membership['Well_Normalised']
                          .str.lower().str.strip().str.replace(' ',''))
    locations_copy = locations.copy()
    locations_copy['norm'] = (locations_copy['Match_ID']
                               .str.lower().str.strip().str.replace(' ',''))

    # Keep only extended wells
    ext_only = membership[membership['Network'] == 'Extended'].copy()

    rows = []
    for well in track(wells_ext.columns, lambda w: w):
        well_norm = well.lower().strip().replace(' ','')

        # Cluster from sitewide membership audit
        match = ext_only[ext_only['norm'] == well_norm]
        if match.empty:
            continue
        cluster = int(match['Best_Match_Cluster'].iloc[0])
        if cluster in EXCLUDE_CLUSTERS:
            continue

        # Align with climate
        merged = wells_ext[[well]].join(
            climate[['P_m','PET']], how='inner').sort_index()
        merged['dh'] = merged[well].diff()           # on the calendar (D-195)
        merged = merged.dropna(subset=[well, 'P_m', 'PET'])
        if len(merged) < 24:
            continue

        merged['net_R'], corrected = _net_recharge(merged, well)   # 1.25.0: by land cover (in_forest)

        events = merged[
            (merged['net_R'] > WTF_EVENT_MIN_NET_RECH_M) &
            (merged['dh']    > WTF_EVENT_MIN_RISE_M)
        ].copy()
        events['sy_i'] = events['net_R'] / events['dh']
        events = events[(events['sy_i'] > WTF_EVENT_SY_MIN) & (events['sy_i'] < WTF_EVENT_SY_MAX)]

        n = len(events)
        if n < 5:
            continue

        loc = locations_copy[locations_copy['norm'] == well_norm]
        if loc.empty:
            continue

        rows.append({
            'Well':       well,
            'Cluster':    cluster,
            'Network':    'Extended',
            'Easting':    float(loc['E'].iloc[0]),
            'Northing':   float(loc['N'].iloc[0]),
            'Sy_median':  float(events['sy_i'].median()),
            'Sy_Q25':     float(events['sy_i'].quantile(0.25)),
            'Sy_Q75':     float(events['sy_i'].quantile(0.75)),
            'n_events':   n,
            'Corrected':  corrected,
            'Confidence': 'High' if n >= MIN_EVENTS else 'Low',
            'Ridge_Flag': well_norm in RIDGE_EXCLUDE,
        })

    if not rows:
        warn("No extended well results produced")
        return None

    df = pd.DataFrame(rows).sort_values(['Cluster','Well']).reset_index(drop=True)
    print(f"  {len(df)} extended wells processed  "
          f"({len(df[df['Confidence']=='High'])} high confidence)")
    return df


def plot_contour_map_extended(ref_results, ext_results, out_path):
    """
    Linear griddata surface using reference + extended wells combined.
    Greyscale hillshade DEM background; interpolation clipped to NNR site
    boundary via make_site_mask (add_idw_surface apply_site_mask=True).
    Extended wells shown as open symbols to distinguish from reference wells.
    """
    from matplotlib.lines import Line2D
    from utils.map_utils import (
        load_dem_hillshade, add_kml_features, add_en_axes, add_idw_surface,
    )

    # Add Network/Ridge_Flag columns to ref_results if missing
    ref = ref_results.copy()
    if 'Network' not in ref.columns:
        ref['Network'] = 'Reference'
    if 'Ridge_Flag' not in ref.columns:
        ref['Ridge_Flag'] = False

    ext = ext_results.copy()
    if 'Ridge_Flag' not in ext.columns:
        ext['Ridge_Flag'] = False

    ext_interp = ext[~ext['Ridge_Flag']].copy()
    ext_ridge  = ext[ext['Ridge_Flag']].copy()

    combined = pd.concat([ref, ext_interp], ignore_index=True)

    # ── Figure ────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 10), facecolor='white', dpi=200)
    add_en_axes(ax)

    # Layer 1 — greyscale hillshade DEM
    _, dem_loaded, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
    if not dem_loaded:
        warn("DEM hillshade unavailable — plain background used")
        ax.set_facecolor('#EEF2F6')

    # Layer 2 — semi-transparent Sy surface (pcolormesh + contour lines)
    mesh, gx, gy, surf_masked = add_idw_surface(
        ax, combined, 'Sy_median',
        easting_col='Easting', northing_col='Northing',
        cmap=get_cmap('RdYlGn'), vmin=0.10, vmax=0.40,
        alpha=0.65, zorder=2, apply_site_mask=True,
    )
    cl = ax.contour(gx, gy, surf_masked, levels=10,
                    colors='white', linewidths=0.6, alpha=0.6, zorder=3)
    ax.clabel(cl, fmt='%.2f', fontsize=7, colors='white')

    # Layer 3 — KML site features
    site_feature_handles = []
    try:
        site_feature_handles = add_kml_features(ax, DATA_DIR)
        print(f"  KML features added ({len(site_feature_handles)} layers)")
    except Exception as e:
        warn(f"KML features failed: {e}")

    cbar = fig.colorbar(mesh, ax=ax, fraction=0.025, pad=0.01, shrink=0.75)
    cbar.set_label('Apparent specific yield $S_a$  (WTF event median, linear interpolation)',
                   fontsize=10, labelpad=10)

    cluster_handles = []

    # Reference wells — filled
    for cid in sorted(CLUSTER_LABELS.keys()):
        sub = ref[ref['Cluster'] == cid]
        if sub.empty:
            continue
        sizes = 60 + (sub['n_events'] - 20) * 1.2
        hatch = '//' if cid in FOREST_CIDS else None
        ax.scatter(sub['Easting'], sub['Northing'],
                   c=CLUSTER_COLOURS[cid], s=sizes,
                   marker=CLUSTER_MARKERS[cid],
                   edgecolors='black', linewidths=0.8,
                   alpha=0.92, zorder=5, hatch=hatch)
        for _, row in sub.iterrows():
            ax.annotate(f"{row['Sy_median']:.2f}",
                        (row['Easting'], row['Northing']),
                        xytext=(4,4), textcoords='offset points',
                        fontsize=6, color='#111111', zorder=6)
        cluster_handles.append(Line2D(
            [0],[0], marker=CLUSTER_MARKERS[cid], color='w',
            markerfacecolor=CLUSTER_COLOURS[cid],
            markeredgecolor='black', markersize=10,
            label=CLUSTER_LABELS[cid]))

    # Extended wells — open symbols (non-ridge only)
    for cid in sorted(CLUSTER_LABELS.keys()):
        sub = ext_interp[ext_interp['Cluster'] == cid]
        if sub.empty:
            continue
        lc = sub['Confidence'].map({'High': 1.8, 'Low': 1.2})
        ax.scatter(sub['Easting'], sub['Northing'],
                   facecolors='none',
                   edgecolors=CLUSTER_COLOURS[cid],
                   s=110, marker=CLUSTER_MARKERS[cid],
                   linewidths=lc, alpha=0.90, zorder=5)
        for _, row in sub.iterrows():
            ax.annotate(f"{row['Sy_median']:.2f}",
                        (row['Easting'], row['Northing']),
                        xytext=(4,4), textcoords='offset points',
                        fontsize=6, color='#555555',
                        style='italic', zorder=6)

    ext_handles = [
        Line2D([0],[0], marker='o', color='w',
               markerfacecolor='none', markeredgecolor='#555555',
               markeredgewidth=1.8, markersize=10,
               label='Extended wells (open = high conf., thin = low conf.)'),
    ]

    # Ridge wells — shown as flagged crosses, excluded from interpolation
    if not ext_ridge.empty:
        ax.scatter(ext_ridge['Easting'], ext_ridge['Northing'],
                   marker='x', c='red', s=120,
                   linewidths=2.0, zorder=7)
        reasons = {
            'ceh12': 'ridge/bedrock',
            'ceh15': 'forest slack floor',
        }
        for _, row in ext_ridge.iterrows():
            reason = reasons.get(row['Well'].lower().strip(), 'excluded')
            ax.annotate(f"{row['Well'].upper()}\n{row['Sy_median']:.2f} ({reason})",
                        (row['Easting'], row['Northing']),
                        xytext=(6, 6), textcoords='offset points',
                        fontsize=6, color='red', style='italic', zorder=8)
        ext_handles.append(
            Line2D([0],[0], marker='x', color='red', markersize=9,
                   linewidth=2, linestyle='none',
                   label='Excluded from interpolation\n(ridge/bedrock or slack-floor setting)'))

    cluster_leg = ax.legend(
        handles=cluster_handles + ext_handles,
        loc='lower left',
        title='Cluster  (// = interception correction applied)',
        fontsize=8, framealpha=0.95, edgecolor='#CCCCCC')
    ax.add_artist(cluster_leg)

    if site_feature_handles:
        ax.legend(handles=site_feature_handles, title='Site Features',
                  loc='upper left', fontsize=8,
                  framealpha=0.95, edgecolor='#CCCCCC')

    ax.set_title(
        f'Interpolated WTF Apparent Specific Yield ($S_a$) Surface — Reference + Extended Network\n'
        f'Newborough Warren {_START_YEAR}–{_END_YEAR}  |  Linear griddata interpolation  |  '
        'Greyscale hillshade DEM + KML overlays\n'
        'Filled markers = reference wells; open markers = extended wells  |  '
        'Forest groups (C4, C3f) interception-corrected (Freeman, 2008)',
        fontsize=9, fontweight='bold', pad=10)

    ax.tick_params(labelsize=8)
    plt.tight_layout()
    render_figure(fig, out_path, facecolor='white')
    plt.close()
    print(f"  Extended contour map saved → {out_path.name}")


def _per_well_beta3() -> pd.DataFrame:
    """
    The per-well β₃ every recession product in this script reads (D-192).

    PER_WELL_RECESSION_BASIS == "full_record": Script 03's 03_19 table — the
    full-record half of the 03_15 fit — because a recession slower than the
    100-month comparison window cannot be seen in the window (none of the nine
    C4 wells identifies a response time on it; six do on the full record).
    "comparison_window": 03_master_data.csv, the store the atlas and the
    benchmark keep (D-002). Returns Name_Original, Cluster, Easting, Northing,
    beta_3_drainage, basis, well_norm.
    """
    if PER_WELL_RECESSION_BASIS == "full_record":
        if not OUT_03_PER_WELL_RECESSION.exists():
            raise FileNotFoundError(
                f"{OUT_03_PER_WELL_RECESSION.name} is absent: run Script 03 (1.18.0+) first, "
                "or set PER_WELL_RECESSION_BASIS = 'comparison_window'")
        rec = pd.read_csv(OUT_03_PER_WELL_RECESSION)
        df = rec[["Name_Original", "Cluster", "Easting", "Northing", "beta_3_drainage"]].copy()
    elif PER_WELL_RECESSION_BASIS == "comparison_window":
        m = pd.read_csv(INT_MASTER_DATA)
        df = m[["Name_Original", "Cluster", "Easting", "Northing", "beta_3_drainage"]].copy()
    else:
        raise ValueError(f"PER_WELL_RECESSION_BASIS = {PER_WELL_RECESSION_BASIS!r}: "
                         "expected 'full_record' or 'comparison_window'")
    df["basis"] = PER_WELL_RECESSION_BASIS
    df["well_norm"] = df["Name_Original"].str.lower().str.strip()
    # 1.20.0 (D-332): Model B's implied base, from the same table when it carries one, else from
    # 03_master_data by well. A well whose base is not below ground has no Model B (Scripts 39, 44).
    src = rec if PER_WELL_RECESSION_BASIS == "full_record" else m
    if "implied_datum_m" in src.columns:
        df["implied_datum_m"] = pd.to_numeric(src["implied_datum_m"], errors="coerce").values
    else:
        _m = pd.read_csv(INT_MASTER_DATA)
        _z = dict(zip(_m["Name_Original"].str.lower().str.strip(), _m.get("implied_datum_m", np.nan)))
        df["implied_datum_m"] = df["well_norm"].map(_z)
    df["model_b_undefined"] = df["implied_datum_m"].notna() & ~(df["implied_datum_m"] > 0)
    return df


def compute_storage_drainage_index(well_results):
    """
    Compute the per-well storage–drainage index τ = S_a / β₃ (months).

    NOT a drainage timescale. τ weights the reciprocal drainage coefficient by
    storage capacity, expressing the ratio of stored water volume to drainage
    flux. It has units of months but is not a decay time: the decay quantities
    are t_R = −1/ln(1 − β₃) and t½ = −ln(2)/ln(1 − β₃), both S_a-independent. Both τ and t½ are
    emitted here; only t½ is mapped, and only t½ / t_R may be cited as durations.

    Joins WTF-derived S_a (from well_results) with the per-well SSM β₃ on the
    D-192 basis (_per_well_beta3: the full record by default).
    Excludes:
      - CEH12 (bedrock ridge — S_a not representative of sand aquifer)
      - CEH15 (forest slack floor — anomalous S_a)
      - CEH14 (negative β₃ under Model A; under Model B, 1.20.0, its implied base is above ground)
      - CEH13 (near-zero β₃ — an outlier on either basis)
      - Any well where β₃ ≤ 0, or whose Model B implied base is not below ground (D-332)

    Returns
    -------
    sdi_df : pd.DataFrame
        Columns: Well, Cluster, Easting, Northing, Sy_median, beta_3,
                 half_life_months, storage_drainage_index_months,
                 n_events, Corrected, Confidence, Excluded, Exclude_Reason
    """
    # β₃ on the D-192 basis (full record by default; see _per_well_beta3)
    master = _per_well_beta3()

    # Build normalised key on well_results
    wr = well_results.copy()
    wr["well_norm"] = wr["Well"].str.lower().str.strip()

    # Merge on normalised well name
    merged = wr.merge(
        master[["well_norm", "beta_3_drainage", "basis", "model_b_undefined"]],
        on="well_norm", how="inner"
    )

    # Flag exclusions
    merged["Excluded"] = False
    merged["Exclude_Reason"] = ""

    ridge_norms = [w.lower().strip() for w in RIDGE_EXCLUDE]
    ridge_mask = merged["well_norm"].isin(ridge_norms)
    merged.loc[ridge_mask, "Excluded"] = True
    merged.loc[ridge_mask, "Exclude_Reason"] = "ridge/bedrock or slack-floor setting"

    neg_b3 = merged["beta_3_drainage"] <= 0
    merged.loc[neg_b3 & ~merged["Excluded"], "Excluded"] = True
    merged.loc[neg_b3 & ~ridge_mask, "Exclude_Reason"] = "negative β₃"
    # 1.20.0 (D-332): Model B not defined (implied base not below ground)
    undef = merged["model_b_undefined"].astype(bool) & ~merged["Excluded"]
    merged.loc[undef, "Excluded"] = True
    merged.loc[undef, "Exclude_Reason"] = "Model B not defined (implied base above ground)"

    sdi_norms = [w.lower().strip() for w in TAU_EXCLUDE]
    sdi_mask = merged["well_norm"].isin(sdi_norms) & ~merged["Excluded"]
    merged.loc[sdi_mask, "Excluded"] = True
    merged.loc[sdi_mask, "Exclude_Reason"] = "near-zero β₃ (τ outlier)"

    # Compute τ and t½ for non-excluded wells.
    # τ = Sy/β₃ is the storage–drainage index: a storage-weighted composite
    # diagnostic, NOT a residence time. t½ = −ln(2)/ln(1 − β₃) is the drainage decay
    # half-life — Sy CANCELS, so it is specific-yield-independent, and it is the
    # quantity reported in the manuscripts (Paper 1 Table 6, Figures 14 and 15).
    # Both are emitted so the committed CSV is self-describing; previously t½ was
    # computed only at render time and could not be read from this file.
    merged["storage_drainage_index_months"] = np.nan
    merged["half_life_months"] = np.nan
    valid = ~merged["Excluded"]
    merged.loc[valid, "storage_drainage_index_months"] = (
        merged.loc[valid, "Sy_median"] / merged.loc[valid, "beta_3_drainage"]
    )
    merged.loc[valid, "half_life_months"] = (
        half_life_from_beta3(merged.loc[valid, "beta_3_drainage"])
    )

    # Tidy up output columns. t½ precedes the storage–drainage index so the
    # headline decay quantity reads first and is the natural one to pick up.
    sdi_df = merged[[
        "Well", "Cluster", "Easting", "Northing", "basis",
        "Sy_median", "beta_3_drainage",
        "half_life_months", "storage_drainage_index_months",
        "n_events", "Corrected", "Confidence",
        "Excluded", "Exclude_Reason",
    ]].copy()
    sdi_df = sdi_df.rename(columns={"beta_3_drainage": "beta_3"})
    sdi_df = sdi_df.sort_values(["Cluster", "Well"]).reset_index(drop=True)

    n_valid = valid.sum()
    n_excluded = merged["Excluded"].sum()
    excluded_wells = merged.loc[merged["Excluded"], "Well"].tolist()
    print(f"  t½ and storage–drainage index computed for {n_valid} wells; "
          f"{n_excluded} excluded "
          f"({', '.join(w.upper() for w in excluded_wells)})")

    # Cluster summary. t½ is printed first and with units; the storage–drainage
    # index is printed without a "months" label to discourage reading it as a
    # duration (it is not one — see the module docstring).
    for cid in sorted(sdi_df.loc[~sdi_df["Excluded"], "Cluster"].unique()):
        sub = sdi_df[(sdi_df["Cluster"] == cid) & (~sdi_df["Excluded"])]
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        print(f"    {label}: t½ = {sub['half_life_months'].median():.1f} months "
              f"(range {sub['half_life_months'].min():.1f}–"
              f"{sub['half_life_months'].max():.1f}, n={len(sub)})")
        print(f"      storage–drainage index = "
              f"{sub['storage_drainage_index_months'].mean():.1f} "
              f"(range {sub['storage_drainage_index_months'].min():.1f}–"
              f"{sub['storage_drainage_index_months'].max():.1f}) "
              f"— diagnostic, not a duration")

    return sdi_df


def compute_recip_beta3():
    """
    Compute per-well recession e-folding time t_R = 1 / β₃ (months).

    Loads β₃, Easting, Northing, and Cluster on the D-192 basis (_per_well_beta3:
    the full record by default; 03_master_data under "comparison_window").
    Excludes:
      - CEH14 (negative β₃ — 1/β₃ undefined)
      - CEH13 (near-zero β₃ — an outlier on either basis)
      - Any well where β₃ ≤ 0

    Returns
    -------
    rb3_df : pd.DataFrame
        Columns: Well, Cluster, Easting, Northing, beta_3, recip_beta3_months,
                 Excluded, Exclude_Reason
    """
    master = _per_well_beta3()

    rb3_df = master[[
        "Name_Original", "Cluster", "Easting", "Northing", "beta_3_drainage", "basis", "well_norm",
        "model_b_undefined",
    ]].copy()
    rb3_df = rb3_df.rename(columns={"Name_Original": "Well", "beta_3_drainage": "beta_3"})

    rb3_df["Excluded"] = False
    rb3_df["Exclude_Reason"] = ""

    # Negative / zero β₃
    neg_mask = rb3_df["beta_3"] <= 0
    rb3_df.loc[neg_mask, "Excluded"] = True
    rb3_df.loc[neg_mask, "Exclude_Reason"] = "negative or zero β₃"
    # 1.20.0 (D-332): Model B not defined (implied base not below ground)
    undef = rb3_df["model_b_undefined"].astype(bool) & ~rb3_df["Excluded"]
    rb3_df.loc[undef, "Excluded"] = True
    rb3_df.loc[undef, "Exclude_Reason"] = "Model B not defined (implied base above ground)"

    # CEH13 outlier (near-zero β₃ on either basis; not identified in either code, Script 48)
    ceh13_mask = rb3_df["well_norm"] == "ceh13"
    ceh13_new = ceh13_mask & ~rb3_df["Excluded"]
    rb3_df.loc[ceh13_new, "Excluded"] = True
    rb3_df.loc[ceh13_new, "Exclude_Reason"] = "near-zero β₃ (recession outlier)"

    # Compute t_R and t½ for non-excluded wells
    rb3_df["recip_beta3_months"] = np.nan
    rb3_df["half_life_months"]   = np.nan
    valid = ~rb3_df["Excluded"]
    rb3_df.loc[valid, "recip_beta3_months"] = efold_from_beta3(rb3_df.loc[valid, "beta_3"])
    rb3_df.loc[valid, "half_life_months"]   = half_life_from_beta3(rb3_df.loc[valid, "beta_3"])

    rb3_df = rb3_df.rename(columns={"beta_3_drainage": "beta_3"})
    rb3_df = rb3_df[[
        "Well", "Cluster", "Easting", "Northing", "basis",
        "beta_3", "recip_beta3_months", "half_life_months",
        "Excluded", "Exclude_Reason",
    ]]
    rb3_df = rb3_df.sort_values(["Cluster", "Well"]).reset_index(drop=True)

    n_valid = valid.sum()
    n_excl = rb3_df["Excluded"].sum()
    excl_wells = rb3_df.loc[rb3_df["Excluded"], "Well"].tolist()
    print(f"  t_R computed for {n_valid} wells; {n_excl} excluded "
          f"({', '.join(w.upper() for w in excl_wells)})")

    for cid in sorted(rb3_df.loc[~rb3_df["Excluded"], "Cluster"].unique()):
        sub = rb3_df[(rb3_df["Cluster"] == cid) & (~rb3_df["Excluded"])]
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        hl  = pd.to_numeric(sub["half_life_months"], errors="coerce").dropna()
        rb3 = pd.to_numeric(sub["recip_beta3_months"], errors="coerce").dropna()
        print(f"    {label}: t½ = {hl.mean():.1f} months "
              f"(range {hl.min():.1f}–{hl.max():.1f}), "
              f"t_R = {rb3.mean():.1f} months")

    return rb3_df


def plot_halflife_map(rb3_df, out_path):
    """
    Linear griddata surface of drainage decay half-life t½ = −ln(2)/ln(1 − β₃) (months).

    Fig 46. The half-life is the time for excess groundwater storage above the
    drainage datum to drain to half its initial value through natural discharge
    alone. Surface rendered as pcolormesh via add_idw_surface, clipped to the
    NNR site boundary via make_site_mask. CEH13 and CEH14 excluded from
    interpolation and shown as red crosses.
    """
    from matplotlib.lines import Line2D
    from utils.map_utils import (
        load_dem_hillshade, add_kml_features, add_en_axes, add_idw_surface,
    )

    valid    = rb3_df[~rb3_df["Excluded"]].copy()
    excluded = rb3_df[rb3_df["Excluded"]].copy()

    hl     = valid["half_life_months"].values
    hl_min = np.floor(hl.min())
    hl_max = np.ceil(hl.max())
    cmap   = get_cmap("RdYlBu_r")  # blue = short half-life (fast), red = long (slow)

    # ── Figure ────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white", dpi=200)
    add_en_axes(ax)

    # Layer 1 — greyscale hillshade DEM
    _, dem_loaded, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=0.35, vert_exag=3.0, zorder=1)
    if not dem_loaded:
        warn("DEM hillshade unavailable — plain background used")
        ax.set_facecolor("#EEF2F6")

    # Layer 2 — semi-transparent t½ surface (pcolormesh + contour lines)
    mesh, gx, gy, surf_masked = add_idw_surface(
        ax, valid, "half_life_months",
        easting_col="Easting", northing_col="Northing",
        cmap=cmap, vmin=hl_min, vmax=hl_max,
        alpha=0.65, zorder=2, apply_site_mask=True,
    )
    cl = ax.contour(gx, gy, surf_masked, levels=10,
                    colors="black" if BW_MODE else "white",
                    linewidths=0.6, alpha=0.6, zorder=3)
    ax.clabel(cl, fmt="%.1f", fontsize=7,
              colors="black" if BW_MODE else "white")

    # Layer 3 — KML site features
    site_feature_handles = []
    try:
        site_feature_handles = add_kml_features(ax, DATA_DIR)
        print(f"  KML features added ({len(site_feature_handles)} layers)")
    except Exception as e:
        warn(f"KML features failed: {e}")

    # Colourbar
    cbar = fig.colorbar(mesh, ax=ax, fraction=0.025, pad=0.01, shrink=0.75)
    cbar.set_label("Drainage decay half-life  t½ = −ln(2)/ln(1 − β₃)  (months)",
                   fontsize=10, labelpad=10)

    # ── Well markers ──────────────────────────────────────────────────────────
    cluster_handles = []
    for cid in sorted(CLUSTER_LABELS.keys()):
        sub = valid[valid["Cluster"] == cid]
        if sub.empty:
            continue
        hatch = "//" if cid in FOREST_CIDS else None
        ax.scatter(sub["Easting"], sub["Northing"],
                   c=CLUSTER_COLOURS[cid],
                   s=60, marker=CLUSTER_MARKERS[cid],
                   edgecolors="black", linewidths=0.8,
                   alpha=0.92, zorder=5, hatch=hatch)
        cluster_handles.append(Line2D(
            [0], [0], marker=CLUSTER_MARKERS[cid], color="w",
            markerfacecolor=CLUSTER_COLOURS[cid],
            markeredgecolor="black", markersize=10,
            label=CLUSTER_LABELS[cid]))

    # t½ value labels
    for _, row in valid.iterrows():
        ax.annotate(f"{row['half_life_months']:.1f}",
                    (row["Easting"], row["Northing"]),
                    xytext=(4, 4), textcoords="offset points",
                    fontsize=6, color="#111111", zorder=6)

    # Excluded wells — red crosses
    exclude_handles = []
    if not excluded.empty:
        ax.scatter(excluded["Easting"], excluded["Northing"],
                   marker="x", c="red", s=120,
                   linewidths=2.0, zorder=7)
        for _, row in excluded.iterrows():
            reason = row["Exclude_Reason"] if row["Exclude_Reason"] else "excluded"
            # 1.28.1 (T-229, D-342): the map names the form, not the letter; the CSV's Exclude_Reason (and the
            # startswith() tests that read it) keep their text
            reason = reason.replace("Model B not defined (implied base above ground)",
                                    "fitted floor not defined (implied floor above ground)")
            ax.annotate(f"{row['Well'].upper()}\n({reason})",
                        (row["Easting"], row["Northing"]),
                        xytext=(6, 6), textcoords="offset points",
                        fontsize=6, color="red", style="italic", zorder=8)
        exclude_handles.append(
            Line2D([0], [0], marker="x", color="red", markersize=9,
                   linewidth=2, linestyle="none",
                   label="Excluded (negative or near-zero β₃)"))

    # ── Legends ───────────────────────────────────────────────────────────────
    cluster_leg = ax.legend(
        handles=cluster_handles + exclude_handles, loc="lower left",
        title="Cluster  (// = forest interception correction)",
        fontsize=8, framealpha=0.95, edgecolor="#CCCCCC")
    ax.add_artist(cluster_leg)

    if site_feature_handles:
        ax.legend(handles=site_feature_handles, title="Site Features",
                  loc="upper left", fontsize=8,
                  framealpha=0.95, edgecolor="#CCCCCC")

    ax.set_title(
        f"Drainage Decay Half-life  t½ = −ln(2)/ln(1 − β₃)  — Newborough Warren {_START_YEAR}–{_END_YEAR}\n"
        f"Linear griddata interpolation  |  β₃ from the SSM per-well fit, "
        f"{PER_WELL_RECESSION_BASIS.replace('_', ' ')} basis\n"   # 1.28.1 (T-229): no D-number in a title
        "High t½ (red): excess groundwater persists longer after recharge  |  "
        "CEH13, CEH14 excluded",
        fontsize=9, fontweight="bold", pad=10)

    ax.tick_params(labelsize=8)
    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close()
    print(f"  Half-life map saved → {out_path.name}")


# plot_drainage_timescale_map() removed in v1.5.0 — dead code since v1.4.0.
# The τ CSV (OUT_18_STORAGE_DRAINAGE_INDEX_CSV) is still written by
# compute_storage_drainage_index(); only the figure function has been removed.

def plot_aquifer_diagnostic_synthesis(rb3_df, out_path):
    """
    Scatter plot of drainage decay half-life (t½ = −ln(2)/ln(1 − β₃)) vs iterative NSE
    improvement (ΔNSE = NSE_SSM − NSE_TLM), with points coloured by cluster
    and sized by WTF-derived S_a.

    Synthesises three independently derived per-well diagnostics into a
    single aquifer architecture characterisation. Cluster-mean markers
    (larger stars) anchor the pattern. t½ is plotted on the y-axis, not τ = S_a/β₃,
    as the directly interpretable drainage decay timescale (v1.4.0).

    Excludes wells flagged in rb3_df (CEH13, CEH14).
    """
    from matplotlib.lines import Line2D

    # ── Load ΔNSE and Sy ──────────────────────────────────────────────────────
    nse_df = pd.read_csv(INT_LCSC_MODEL_STATS)
    nse_df["norm"] = nse_df["Well_Normalized"].str.lower().str.strip()

    sy_df = pd.read_csv(OUT_18_WELL_SY_TABLE)
    sy_df["norm"] = sy_df["Well"].str.lower().str.strip()

    valid = rb3_df[~rb3_df["Excluded"]].copy()
    valid["norm"] = valid["Well"].str.lower().str.strip()

    # Merge ΔNSE
    merged = valid.merge(
        nse_df[["norm", "Iterative_NSE_Improvement"]],
        on="norm", how="inner"
    )
    merged = merged.rename(columns={"Iterative_NSE_Improvement": "dNSE"})

    # Merge Sy
    merged = merged.merge(sy_df[["norm", "Sy_median"]], on="norm", how="left")

    n_matched = len(merged)
    n_missed  = len(valid) - n_matched
    if n_missed > 0:
        missed = set(valid["norm"]) - set(merged["norm"])
        print(f"  [WARNING] {n_missed} wells missing ΔNSE data: "
              f"{', '.join(sorted(missed))}")
    print(f"  {n_matched} wells with t½ + ΔNSE + S_a for synthesis scatter")

    # ── Compute cluster means ─────────────────────────────────────────────────
    cmeans = _cluster_level(merged).groupby("Cluster").agg(   # D-348: cluster-level wells
        hl_mean=("half_life_months", "mean"),
        dNSE_mean=("dNSE", "mean"),
        Sy_mean=("Sy_median", "mean"),
    ).reset_index()

    # ── Figure ────────────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(10, 7.5), facecolor="white", dpi=200)

    # Size scaling: map Sy range to marker area range
    sy_min, sy_max = merged["Sy_median"].min(), merged["Sy_median"].max()
    size_min, size_max = 40, 220
    def sy_to_size(sy):
        if sy_max == sy_min:
            return (size_min + size_max) / 2
        return size_min + (sy - sy_min) / (sy_max - sy_min) * (size_max - size_min)

    # Individual wells — scatter by cluster
    legend_handles = []
    for cid in sorted(CLUSTER_LABELS.keys()):
        sub = merged[merged["Cluster"] == cid]
        if sub.empty:
            continue
        sizes = sub["Sy_median"].apply(sy_to_size)
        ax.scatter(sub["dNSE"], sub["half_life_months"],
                   c=CLUSTER_COLOURS[cid],
                   s=sizes, marker=CLUSTER_MARKERS[cid],
                   edgecolors="black", linewidths=0.5,
                   alpha=0.75, zorder=4)
        legend_handles.append(Line2D(
            [0], [0], marker=CLUSTER_MARKERS[cid], color="w",
            markerfacecolor=CLUSTER_COLOURS[cid],
            markeredgecolor="black", markersize=10,
            label=CLUSTER_LABELS[cid]))

    # Cluster means — larger star markers
    for _, row in cmeans.iterrows():
        cid = int(row["Cluster"])
        ax.scatter(row["dNSE_mean"], row["hl_mean"],
                   c=CLUSTER_COLOURS[cid],
                   s=300, marker="*",
                   edgecolors="black", linewidths=1.5,
                   alpha=0.95, zorder=6)

    legend_handles.append(Line2D(
        [0], [0], marker="*", color="w",
        markerfacecolor="#AAAAAA",
        markeredgecolor="black", markeredgewidth=1.5,
        markersize=14, label="Cluster mean"))

    # Sy size legend — three representative sizes
    sy_legend_vals = [0.20, 0.30, 0.40]
    sy_legend_handles = []
    for sv in sy_legend_vals:
        if sv < sy_min or sv > sy_max + 0.02:
            continue
        sy_legend_handles.append(Line2D(
            [0], [0], marker="o", color="w",
            markerfacecolor="#CCCCCC",
            markeredgecolor="black",
            markersize=np.sqrt(sy_to_size(sv)) * 0.65,
            label=f"$S_a$ = {sv:.2f}"))

    # ── Annotation regions ────────────────────────────────────────────────────
    annotations = {
        1: ("shallow pan\n(lake boundary)",    0.12, -0.08),
        4: ("deep sponge\n(impeded drainage)", -0.06,  0.06),
        5: ("C3f western dune forest\n(deeper sand)",    0.08, -0.06),
    }
    for cid, (text, dx_frac, dy_frac) in annotations.items():
        cm = cmeans[cmeans["Cluster"] == cid]
        if cm.empty:
            continue
        x_pos = cm["dNSE_mean"].iloc[0]
        y_pos = cm["hl_mean"].iloc[0]
        x_range = merged["dNSE"].max() - merged["dNSE"].min()
        y_range = merged["half_life_months"].max() - merged["half_life_months"].min()
        ax.annotate(text,
                    (x_pos, y_pos),
                    xytext=(x_pos + dx_frac * x_range,
                            y_pos + dy_frac * y_range),
                    fontsize=8, fontstyle="italic", color="#444444",
                    ha="center",
                    arrowprops=dict(arrowstyle="->", color="#999999",
                                   lw=0.8, connectionstyle="arc3,rad=0.15"),
                    zorder=7)

    # ── Axes and labels ───────────────────────────────────────────────────────
    ax.set_xlabel("ΔNSE  (iterative NSE improvement: SSM − TLM)", fontsize=11)
    ax.set_ylabel("Drainage decay half-life  t½ = −ln(2)/ln(1 − β₃)  (months)", fontsize=11)
    ax.set_title(
        f"Aquifer Diagnostic Synthesis — Newborough Warren {_START_YEAR}–{_END_YEAR}\n"
        "Three independently derived parameters triangulate aquifer architecture\n"
        "t½ (drainage decay half-life) vs ΔNSE (drainage sensitivity), "
        "point size ∝ S_a (storage capacity)",
        fontsize=10, fontweight="bold", pad=12)

    x_pad = (merged["dNSE"].max() - merged["dNSE"].min()) * 0.12
    y_pad = (merged["half_life_months"].max() - merged["half_life_months"].min()) * 0.10
    ax.set_xlim(merged["dNSE"].min() - x_pad,
                merged["dNSE"].max() + x_pad)
    ax.set_ylim(max(0, merged["half_life_months"].min() - y_pad),
                merged["half_life_months"].max() + y_pad * 2)

    ax.grid(True, alpha=0.3, linestyle="--")

    # ── Legends ───────────────────────────────────────────────────────────────
    cluster_leg = ax.legend(
        handles=legend_handles, loc="upper left",
        title="Cluster", fontsize=9, title_fontsize=10,
        framealpha=0.95, edgecolor="#CCCCCC")
    ax.add_artist(cluster_leg)

    if sy_legend_handles:
        ax.legend(handles=sy_legend_handles, loc="center right",
                  title="Point size = $S_a$", fontsize=8, title_fontsize=9,
                  framealpha=0.95, edgecolor="#CCCCCC")

    plt.tight_layout()
    render_figure(fig, out_path, facecolor="white")
    plt.close()
    print(f"  Aquifer diagnostic synthesis saved → {out_path.name}")


def main(supplementary=True):
    # ── Paths ──────────────────────────────────────────────────────────────────
    banner("18", "WTF Spatial Analysis", version=__version__)
    out_root         = OUT_DIR
    out_dir          = DIR_18
    path_well_sy     = OUT_18_WELL_SY_TABLE
    path_sy_map      = OUT_18_SY_MAP
    path_contour     = OUT_18_SY_CONTOUR
    path_contour_ext = OUT_18_SY_CONTOUR_EXT

    hr()
    print("  18: WTF Spatial Analysis — Individual Well S_a and Mapping")
    print(f"  Supplementary figures: {'yes' if supplementary else 'no'}")
    hr()

    print("\nLoading well data...")
    try:
        wells_df, climate, cluster_df, locations = load_well_data(out_root)
    except Exception as e:
        error(f"Could not load well data: {e}")
        return

    print("\nRunning reference well WTF analysis...")
    well_results = wtf_individual_wells(wells_df, climate, cluster_df, locations)

    print("\nExporting reference well S_a table...")
    well_results.to_csv(path_well_sy, index=False)
    print(f"  Saved → {path_well_sy.name}")

    # Windowed Sy, either side of MODEL_AB_SPLIT_DATE (D8) — for Script 55's split-sample
    # test, which may not borrow a full-record Sy that has seen its test months.
    print("\nRunning windowed WTF analysis (either side of the split date)...")
    window_results = wtf_windowed_wells(wells_df, climate, cluster_df)
    window_results.to_csv(OUT_18_WELL_SY_BY_WINDOW, index=False)
    saved(f"{OUT_18_WELL_SY_BY_WINDOW.name} ({len(window_results)} rows)")

    # ── Spatial Sy trends — always generated (paper-citable) ─────────────
    # Diagnostic re-run with the canopy interception correction disabled; used
    # only to show that the within-forest Sy gradient is not an artefact of it.
    print("\nRe-running WTF without canopy correction (diagnostic only)...")
    well_results_unc = wtf_individual_wells(wells_df, climate, cluster_df,
                                            locations,
                                            apply_forest_correction=False)

    print("\nComputing open-dune S_a plane and within-forest S_a correlations...")
    trends_df = compute_sy_spatial_trends(well_results, well_results_unc,
                                          locations)
    trends_df.to_csv(OUT_18_SY_SPATIAL_TRENDS, index=False)
    saved(f"{OUT_18_SY_SPATIAL_TRENDS.name} ({len(trends_df)} rows)")

    # ── Paper figure — always generated ──────────────────────────────────
    print("\nGenerating spatial point map (reference wells)...")
    plot_spatial_map(well_results, path_sy_map)

    # ── Supplementary figures — only with --supplementary flag ────────────
    if supplementary:
        print("\nGenerating S_a contour map (reference wells only)...")
        plot_contour_map(well_results, path_contour)

        print("\nRunning extended well WTF analysis...")
        ext_results = wtf_extended_wells(climate, locations, out_root)
        if ext_results is not None:
            print("\nGenerating S_a contour map (reference + extended wells)...")
            plot_contour_map_extended(well_results, ext_results, path_contour_ext)
        else:
            print("  Skipping extended contour map — no extended well results")

        # ── Drainage decay half-life map (t½ = −ln(2)/ln(1 − β₃)) — report Fig 49 ──
        print("\nComputing drainage decay half-life (t½ = −ln(2)/ln(1 − β₃))...")
        rb3_df = compute_recip_beta3()

        print("\nGenerating half-life map...")
        plot_halflife_map(rb3_df, OUT_18_HALFLIFE_MAP)

        # 1.27.0 — Paper 1 Figure 14 in two panels (Martin 2026-12-10, audit A9b: "do both - model-free panel and lower
        # bounds"). (a) the model-free mean-reversion time at every reference well (utils.model_free_efold, Script 48's
        # published estimate); (b) the SSM's e-folding time -1/ln(1 - beta_3) on the full record (03_19, D-192), where a
        # well whose beta_3 is not significantly positive is drawn at the SHORTEST time its record allows,
        # -1/ln(1 - (beta_3 + 1.96 SE)), and labelled with ">=": a lower bound, not an estimate. Same colour scale.
        import importlib.util as _ilu, os as _os18, tempfile as _tf18
        from matplotlib.lines import Line2D as _L2D
        from utils.model_utils import model_free_efold, efold_from_beta3
        _spec = _ilu.spec_from_file_location("s07_atlas", _os18.path.join(_os18.path.dirname(_os18.path.abspath(__file__)), "07_spatial_coefficients.py"))
        _s07 = _ilu.module_from_spec(_spec); _spec.loader.exec_module(_s07)
        _base = _s07.load_coefficient_data()[["Name_Original", "E", "N", "dem", "Cluster_ID"]].copy()
        _base["well_norm"] = _base["Name_Original"].str.lower().str.strip()
        # (a) model-free
        _lev = pd.read_csv(INT_WELLS_ALL, index_col=0)
        _lev.index = pd.to_datetime(_lev.index)
        _levc = {str(c).lower().strip(): c for c in _lev.columns}
        _mf = []
        for _w in _base["well_norm"]:
            _c = _levc.get(_w)
            _mf.append(model_free_efold(_lev[_c])[1] if _c is not None else np.nan)
        _pa = _base.assign(efold_mf=_mf)
        # (b) SSM, with lower bounds where beta_3 is not identified
        _rec = pd.read_csv(OUT_03_PER_WELL_RECESSION)
        _rec["well_norm"] = _rec["Name_Original"].str.lower().str.strip()
        _rb3n = rb3_df.assign(well_norm=rb3_df["Well"].astype(str).str.lower().str.strip())
        _und = set(_rb3n.loc[_rb3n["Exclude_Reason"].str.startswith("Model B not defined"), "well_norm"])
        _rec = _rec[~_rec["well_norm"].isin(_und)].copy()
        _ident = _rec["beta_3_significant_positive"].astype(bool)
        _rec["efold_ssm"] = np.where(_ident, efold_from_beta3(_rec["beta_3_drainage"]),
                                     efold_from_beta3(_rec["beta_3_drainage"] + 1.96 * _rec["se_beta_3"]))
        _rec["lower_bound"] = ~_ident
        _pb = _base.merge(_rec[["well_norm", "efold_ssm", "lower_bound"]], on="well_norm", how="inner")
        _ex = _rb3n[_rb3n["well_norm"].isin(_und)]
        _allv = pd.concat([_pa["efold_mf"], _pb["efold_ssm"]]).dropna()
        _vmin, _vmax = float(_allv.min()) * 0.8, float(_allv.max()) * 1.1
        _lev125 = _s07.log_125_levels(_allv)
        def _mark_b(ax):
            _lb = _pb[_pb["lower_bound"]]
            ax.scatter(_lb["E"], _lb["N"], s=260, facecolors="none", edgecolors="crimson",
                       linewidths=1.8, zorder=10)
            for _, _r in _lb.iterrows():
                ax.annotate(f"\u2265{_r['efold_ssm']:.0f}", (_r["E"], _r["N"]), xytext=(7, 5),
                            textcoords="offset points", fontsize=9, color="crimson", fontweight="bold", zorder=11)
            if len(_ex):
                ax.scatter(_ex["Easting"], _ex["Northing"], marker="x", s=90, c="crimson", linewidths=2, zorder=10)
            _h = [_L2D([0], [0], marker="o", color="w", markerfacecolor="none", markeredgecolor="crimson",
                       markersize=13, label="\u03b2\u2083 not identified: lower bound (\u2265 months)")]
            if len(_ex):
                _h.append(_L2D([0], [0], marker="x", color="crimson", linestyle="None", markersize=9,
                               label="Not defined (" + ", ".join(_ex["Well"].astype(str).str.upper()) + ")"))
            return _h
        with _tf18.TemporaryDirectory() as _td:
            _fa, _fb = Path(_td) / "a.png", Path(_td) / "b.png"
            _s07.make_coefficient_map(
                _pa, "efold_mf",
                f"Model-free mean-reversion time (months), from {_START_YEAR}\n"
                "lag-1 autocorrelation of the monthly anomaly: no model, no floor",
                _fa, cmap="viridis_r", cbar_label="months (log scale)", log_scale=True,
                vmin=_vmin, vmax=_vmax, contour_levels=_lev125, contour_fmt="%g")
            _s07.make_coefficient_map(
                _pb, "efold_ssm",
                f"SSM e-folding time \u22121/ln(1\u2212\u03b2\u2083) (months), from {_START_YEAR}\n"
                "ringed: \u03b2\u2083 not identified, drawn at the shortest time the record allows",
                _fb, cmap="viridis_r", cbar_label="months (log scale)", log_scale=True,
                vmin=_vmin, vmax=_vmax, contour_levels=_lev125, contour_fmt="%g", extra=_mark_b)
            # 1.28.0 (Martin 2026-12-10: "panel b to the supplementary"): (a) alone is Paper 1 Figure 14; (b) is its own
            # Supplementary Material figure, on the same colour scale so the two can still be read together.
            for _src, _out in ((_fa, OUT_18_MEAN_REVERSION_ATLAS), (_fb, OUT_18_MEAN_REVERSION_SSM)):
                _im = plt.imread(_src)
                _fig = plt.figure(figsize=(_im.shape[1] / 100, _im.shape[0] / 100), facecolor="white")
                _ax = _fig.add_axes([0, 0, 1, 1]); _ax.imshow(_im); _ax.axis("off")
                render_figure(_fig, _out)
                plt.close(_fig)
        _mr = _pb
        # per-well values behind both maps (a table cannot have no CSV)
        _csv = _pa[["Name_Original", "Cluster_ID", "E", "N", "efold_mf"]].merge(
            _pb[["Name_Original", "efold_ssm", "lower_bound"]], on="Name_Original", how="left")
        _csv.insert(5, "efold_ssm_not_defined", _csv["Name_Original"].str.lower().str.strip().isin(_und))
        _csv.rename(columns={"Name_Original": "well", "efold_mf": "efold_model_free_months",
                             "efold_ssm": "efold_ssm_months", "lower_bound": "efold_ssm_is_lower_bound"}
                    ).round(4).to_csv(OUT_18_MEAN_REVERSION_CSV, index=False)
        saved(f"{OUT_18_MEAN_REVERSION_CSV.name} ({len(_csv)} wells)")
        print(f"  Saved Paper 1 Figure 14 (model-free) → {OUT_18_MEAN_REVERSION_ATLAS.name}; Supplementary SSM panel → "
              f"{OUT_18_MEAN_REVERSION_SSM.name} ({_pa['efold_mf'].notna().sum()} wells model-free; {len(_pb)} SSM, "
              f"{int(_pb['lower_bound'].sum())} as lower bounds)")
        _fig14 = dict(pa=_pa, pb=_pb)

        # Storage–drainage index τ = Sy/β₃ retained as a CSV diagnostic only.
        # No figure is emitted (map removed v1.5.0) and no report-citable
        # scalars are exported (τ keys dropped v1.8.0): it is not a duration.
        print("\nComputing storage–drainage index (τ = S_a/β₃) — diagnostic CSV only...")
        sdi_df = compute_storage_drainage_index(well_results)
        sdi_df.to_csv(OUT_18_STORAGE_DRAINAGE_INDEX_CSV, index=False)
        print(f"  Saved → {OUT_18_STORAGE_DRAINAGE_INDEX_CSV.name}")

        # Per-cluster t½ summary (Paper 1 Table 6): min/median/max and the well
        # count over the NON-EXCLUDED wells (the same exclusions the per-well
        # table applies). Full precision — the config renders dp (D-035).
        valid_sdi = sdi_df[~sdi_df["Excluded"]]
        hl_summary = (_cluster_level(valid_sdi).groupby("Cluster")["half_life_months"]   # D-348
                      .agg(t_half_min="min", t_half_median="median",
                           t_half_max="max", n_wells="count")
                      .reset_index())
        hl_summary["Cluster_Label"] = hl_summary["Cluster"].map(CLUSTER_LABELS)
        hl_summary = hl_summary[["Cluster_Label", "t_half_min", "t_half_median",
                                 "t_half_max", "n_wells"]]
        hl_summary.to_csv(OUT_18_CLUSTER_HALFLIFE_SUMMARY, index=False)
        print(f"  Saved → {OUT_18_CLUSTER_HALFLIFE_SUMMARY.name}")

        # ── Fig 48 — Aquifer diagnostic synthesis scatter ─────────────────
        print("\nGenerating aquifer diagnostic synthesis scatter (Fig 48)...")
        plot_aquifer_diagnostic_synthesis(rb3_df, OUT_18_AQUIFER_SYNTHESIS)

        # ── §4.9.3 traceable report numbers ───────────────────────────────
        # Per-cluster t½ and 1/β₃ ranges. CEH13/CEH14 excluded from the
        # t½ and 1/β₃ maps; the index CSV retains them as excluded rows.
        rpt = ReportNumbers()
        # 1.27.0 (audit A9b): Figure 14's two panels, as numbers the caption and text can bind
        if True:   # same branch as the Figure 14 block above, so _fig14 is always bound here
            _pa, _pb = _fig14["pa"], _fig14["pb"]
            _lb = _pb[_pb["lower_bound"]]
            rpt.add("fig14_n_lower_bound", int(len(_lb)), unit="wells",
                    note="Figure 14(b): wells whose full-record beta_3 is not significantly positive, drawn at "
                         "-1/ln(1 - (beta_3 + 1.96 SE)), the shortest e-folding time the record allows")
            _lb4 = _pb[_pb["lower_bound"] & (_pb["Cluster_ID"] == 4)]["efold_ssm"]
            for _st, _x in (("min", _lb4.min()), ("median", _lb4.median()), ("max", _lb4.max())):
                rpt.add(f"fig14_c4_lower_bound_{_st}", float(_x), unit="months",
                        note=f"{_st} over C4 (Main Forest) wells of Figure 14(b)'s lower bound on the e-folding time")
            rpt.add("fig14_c4_n_lower_bound", int(len(_lb4)), unit="wells",
                    note="C4 (Main Forest) wells drawn as lower bounds in Figure 14(b)")
            _m4 = _pa.loc[_pa["Cluster_ID"] == 4, "efold_mf"].dropna()
            _mo = _pa.loc[_pa["Cluster_ID"].isin([1, 2, 3]), "efold_mf"].dropna()
            rpt.add("fig14_mf_c4_median", float(_m4.median()), unit="months",
                    note="Figure 14(a): median model-free mean-reversion time over C4 (Main Forest) wells (all wells "
                         "of the cluster, not only cluster-level)")
            rpt.add("fig14_mf_open_median", float(_mo.median()), unit="months",
                    note="Figure 14(a): median model-free mean-reversion time over the open-dune wells (C1, C2, C3o)")
            rpt.add("fig14_mf_n_wells", int(_pa["efold_mf"].notna().sum()), unit="wells",
                    note="Figure 14(a): wells with a model-free time (0 < lag-1 autocorrelation < 1)")

        # Excluded wells
        excl_notes = {
            "ceh13": "near-zero β₃ outlier (excluded from half-life map)",
            "ceh14": "Model B not defined, implied base above ground (excluded from half-life map; "
                     "negative β₃ under Model A)",          # 1.20.0 (D-332)
        }
        for w, why in excl_notes.items():
            wr = rb3_df[rb3_df["Well"].str.lower() == w]
            if len(wr):
                rpt.add(f"recip_b3_{w}",
                        float(wr["recip_beta3_months"].iloc[0])
                        if pd.notna(wr["recip_beta3_months"].iloc[0]) else np.nan,
                        unit="months", well=w.upper(),
                        era="excluded" if bool(wr["Excluded"].iloc[0]) else "",
                        note=why)

        # 1.20.0 (D-332): wells left out because Model B's implied base is not below ground
        _und = rb3_df[rb3_df["Exclude_Reason"].str.startswith("Model B not defined")]
        rpt.add("recession_n_excluded_datum", int(len(_und)), unit="wells",
                note="wells left out of the t½ and 1/β₃ products: Model B implied base DRAINAGE_DATUM - "
                     "alpha/beta_3 not below ground (D-332)"
                     + (" (" + ", ".join(_und["Well"].astype(str).str.upper()) + ")" if len(_und) else ""))

        # Per-well t½ at the Main Forest wells (D-192: the slow wells, by name)
        for _, wr in rb3_df[(rb3_df["Cluster"] == 4) & (~rb3_df["Excluded"])].iterrows():
            rpt.add(f"halflife_{wr['Well'].lower()}", float(wr["half_life_months"]),
                    unit="months", well=str(wr["Well"]).upper(),
                    note=f"t½ = −ln(2)/ln(1 − β₃) at the well, basis {PER_WELL_RECESSION_BASIS} (D-192)")

        # Per-cluster t½ min/max
        rb3_ok = rb3_df[~rb3_df["Excluded"]]
        for cid, grp in _cluster_level(rb3_ok).groupby("Cluster"):   # D-348: cluster-level wells
            hl  = pd.to_numeric(grp["half_life_months"],   errors="coerce").dropna()
            rb3 = pd.to_numeric(grp["recip_beta3_months"], errors="coerce").dropna()
            n   = len(hl)
            # 1.26.0 (J-61, T-229 Fig 55; D-348): group 5's keys are named C3f, not the legacy C5 (C3f_halflife_min ...,
            # were C5_halflife_min ...). Group 3's C3_* keys are left as they are (C3o; not in the brief).
            _k = "C3f" if int(cid) == 5 else f"C{int(cid)}"
            if n:
                rpt.add(f"{_k}_halflife_min", float(hl.min()), unit="months",
                        note=f"min t½, {_k}, cluster-level reference wells, n={n}, basis {PER_WELL_RECESSION_BASIS} (D-192)")
                rpt.add(f"{_k}_halflife_max", float(hl.max()), unit="months",
                        note=f"max t½, {_k}, cluster-level reference wells, n={n}, basis {PER_WELL_RECESSION_BASIS} (D-192)")
                rpt.add(f"{_k}_halflife_mean", float(hl.mean()), unit="months",
                        note=f"mean t½, {_k}, cluster-level reference wells, n={n}, basis {PER_WELL_RECESSION_BASIS} (D-192)")
                rpt.add(f"{_k}_recip_b3_mean", float(rb3.mean()), unit="months",
                        note=f"mean t_R = −1/ln(1 − β₃), {_k}, cluster-level reference wells, n={n}, basis {PER_WELL_RECESSION_BASIS} (D-192)")

        # The other basis, where the documents quote it (T-84). The window
        # values are what the report sets against the full record to show the
        # window overstates the slow C4 recessions; CEH13 is quoted in the
        # Figure 55 caption as an excluded well, so its t½ and the significance
        # of its β₃ are emitted on both bases rather than typed.
        _excl = set(excl_notes)
        _m = pd.read_csv(INT_MASTER_DATA)
        _m["_w"] = _m["Name_Original"].str.lower().str.strip()
        _c4 = _m[(_m["Cluster"] == 4) & (~_m["_w"].isin(_excl)) & (_m["beta_3_drainage"] > 0)]
        _hl_w = pd.Series(half_life_from_beta3(_c4["beta_3_drainage"]))
        for _stat, _v in (("min", _hl_w.min()), ("max", _hl_w.max()), ("mean", _hl_w.mean())):
            rpt.add(f"C4_halflife_{_stat}_window", float(_v), unit="months",
                    note=f"{_stat} t½ = −ln(2)/ln(1 − β₃), C4, basis comparison_window (03_master_data.csv), "
                         f"n={len(_hl_w)}, {', '.join(sorted(w.upper() for w in _excl))} excluded")
        _m13 = _m[_m["_w"] == "ceh13"]
        if len(_m13) and float(_m13["beta_3_drainage"].iloc[0]) > 0:
            rpt.add("halflife_ceh13_window", float(half_life_from_beta3(_m13["beta_3_drainage"].iloc[0])),
                    unit="months", well="CEH13", era="excluded",
                    note="t½ = −ln(2)/ln(1 − β₃), basis comparison_window (03_master_data.csv); excluded from the map")
        if OUT_03_PER_WELL_RECESSION.exists():
            _rec = pd.read_csv(OUT_03_PER_WELL_RECESSION)
            _r13 = _rec[_rec["Name_Original"].str.lower().str.strip() == "ceh13"]
            if len(_r13):
                rpt.add("halflife_ceh13_full_record", float(_r13["t_half_months"].iloc[0]),
                        unit="months", well="CEH13", era="excluded",
                        note="t½ = −ln(2)/ln(1 − β₃), basis full_record (03_19); excluded from the map")
                rpt.add("beta3_pvalue_ceh13_full_record", float(_r13["pvalue_beta_3"].iloc[0]),
                        well="CEH13", era="excluded",
                        note="p-value of β₃ on the full record (03_19): whether CEH13's drainage term is identified")

        # Per-cluster τ min/max keys REMOVED in v1.8.0. The storage–drainage
        # index is not a duration and must not be cited as one, but it was
        # being emitted here in "months" alongside the genuine t½ and 1/β₃
        # keys, which invited exactly that misuse (report §4.9.5 quoted τ
        # ranges against the half-life map, Figure 49). The index remains in
        # 18_wtf_05_storage_drainage_index.csv as a diagnostic; it is simply no
        # longer offered as a report-citable scalar. Cite C*_halflife_* or
        # C*_recip_b3_* instead.

        # T-91: network-wide Sy vs 1/β₃ spatial correlation (report8 §3.4.5,
        # report10 §5.6.1: "Sy and 1/β₃ are spatially uncorrelated/independent,
        # r = 0.11"). Sy_median and β₃ CANCEL in τ = Sy/β₃ by construction, so
        # their independence is a separate, genuine spatial-correlation
        # question; computed here from sdi_df (already in memory, reference
        # network, non-excluded wells) rather than re-reading a CSV.
        _recip_b3 = efold_from_beta3(valid_sdi["beta_3"])
        _r, _p = scipy_stats.pearsonr(valid_sdi["Sy_median"], _recip_b3)
        rpt.add("sy_recip_beta3_correlation_r", float(_r), unit="",
                note=f"Pearson r(Sy_median, t_R = −1/ln(1 − β₃)) over the reference network, "
                     f"non-excluded wells (n={len(valid_sdi)}), basis "
                     f"{PER_WELL_RECESSION_BASIS} (D-192); from sdi_df "
                     "(compute_storage_drainage_index)")
        rpt.add("sy_recip_beta3_correlation_p", float(_p), unit="",
                note="p-value for sy_recip_beta3_correlation_r")
        rpt.add("sy_recip_beta3_correlation_n", len(valid_sdi), unit="wells",
                note="wells behind sy_recip_beta3_correlation_r")
        _r_tau, _ = scipy_stats.pearsonr(valid_sdi["half_life_months"],
                                         valid_sdi["storage_drainage_index_months"])
        rpt.add("sdi_vs_halflife_correlation_r", float(_r_tau), unit="",
                note=f"Pearson r between the per-well storage-drainage index τ = S_a/β₃ and "
                     f"t½ = −ln(2)/ln(1 − β₃), same wells (n={len(valid_sdi)}), basis {PER_WELL_RECESSION_BASIS}")

        # 1.16.0 (T-96 batch 3): rising-limb events per reference well (report9 §4.2.4)
        _ne = well_results["n_events"].dropna()
        for _stat, _v in (("min", _ne.min()), ("max", _ne.max()), ("mean", _ne.mean())):
            rpt.add(f"wtf_n_events_per_well_{_stat}", float(_v), unit="events",
                    note=f"{_stat} of n_events over the {len(_ne)} reference wells of "
                         f"18_wtf_01_well_sy_estimates.csv")

        # 1.18.0 (emit-first, report9): per-cluster mean of the per-well Sy_median
        for _cid, _g in _cluster_level(well_results).groupby("Cluster"):   # D-348: cluster-level wells
            _sy = _g["Sy_median"].dropna()
            rpt.add(f"well_sy_cluster_mean_c{int(_cid)}", float(_sy.mean()), unit="",
                    well=CLUSTER_LABELS.get(int(_cid), f"C{int(_cid)}"),
                    note=f"mean of the per-well WTF Sy_median over the {len(_sy)} cluster-level reference wells of "
                         f"C{int(_cid)} in 18_wtf_01_well_sy_estimates.csv (interception-corrected at forest wells)")

        n_saved = rpt.save(OUT_18_REPORT_NUMBERS)
        print(f"  Saved → {OUT_18_REPORT_NUMBERS.name} ({n_saved} report numbers)")


    else:
        print("\nSupplementary contour maps skipped "
              "(pass --supplementary to generate)")

    print(f"\nAll outputs written to {out_dir}")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(
        description="Script 18 — WTF Spatial Analysis")
    parser.add_argument("--no-supplementary", action="store_false",
                        dest="supplementary",
                        help="Skip S_a IDW contour maps for supplementary materials.")
    parser.set_defaults(supplementary=True)
    args = parser.parse_args()
    main(supplementary=args.supplementary)
