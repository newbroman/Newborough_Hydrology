"""
11b_spatial_thresholds.py — Maps each well's status against the eco-hydrological thresholds for dune-slack vegetation.
=========================
Spatial maps of per-well eco-hydrological threshold status.

Reads per-well water table time series (reference and extended networks),
computes mean annual summer minima (August-September), converts to depth
below ground, and produces a publication-quality map zoned by Curreli et al.
(2013) eco-hydrological thresholds and scraping recovery limits derived from
the BACI analysis in Hollingham (2026).

Recovery limits are a planning assumption of about 0.14 m (one scrape) and 0.22 m
(a deeper scrape) of water-table BENEFIT added to the Curreli thresholds (D-201;
the measured CEH36 benefit, Script 09, is of the same order):
    SD15b recovery limit = config.SD15b_REC
    SD16  recovery limit = config.SD16_REC

DEM corrections are applied to two wells that have been scraped since the
LiDAR survey was flown:
    CEH18 and CEH21 (both scraped October 2023): DEM lowered by the
    per-well `dem_correction` in the WELL_OVERRIDES table below.
    Full observed record is used for both wells: maOD readings are
    invariant to ground-surface change, so pre-2023 maOD water-table
    observations remain physically valid alongside post-2023 ones.
    Only the DEM (subtracted to compute depth-below-ground) is corrected.

P_FLOOD MAP (plot_pflood_map) — Section 3.6.3 of Hollingham (2026)
------------------------------------------------------------------
Revised 2026-04: iterated closed-form P_flood supersedes the earlier
single-step inversion. For each well:
    - cluster-level \u03b2 coefficients are taken from
      03_03_cluster_mechanistic_coefficients.csv (hybrid architecture per
      Section 3.6.3: cluster-\u03b2 provides dynamics, well-specific mean
      summer minimum provides spatial resolution);
    - the SSM is iterated from h_0 over a cluster-specific horizon
      (October to the cluster's historical peak month, loaded from
      03_cluster_peak_months.csv) with RAF Valley monthly PET and
      rainfall climatology;
    - closed-form solution for the rainfall multiplier \u03bb gives P_flood
      in mm directly comparable to the 521 mm mean annual winter total.

Wells whose cluster lacks an entry in CLUSTER_PEAK_MONTH or in the
mechanistic coefficients table are omitted from the P_flood map (the
check is data-driven, not hardcoded to specific cluster IDs).

Outputs
-------
    outputs/11b_spatial_thresholds/
        11b_01_summer_minima_depth.png   \u2014 main ecological status map
        11b_02_winter_maxima_depth.png   \u2014 winter peak depth map
        11b_03_pflood.png                \u2014 P_flood spatial map (iterated)
        11b_03_pflood_per_well.csv       \u2014 per-well P_flood CSV (new)
        11b_04_flood_frequency.png       \u2014 winter flooding frequency map
        11b_threshold_source_sensitivity.csv \u2014 zone counts, Curreli vs handbook v2 (D-242)

Inputs (all from pipeline outputs/ directory)
-----------------------------------------------
    01_wells_clean_maod.csv                    \u2014 reference network maOD time series
    01_wells_extended.csv                      \u2014 extended network raw depths
    01_well_elevations.csv                     \u2014 canonical geometry (ground_elev_m)
    01_locations.csv                           \u2014 well coordinates
    03_master_data.csv                         \u2014 reference well cluster assignments
    03_03_cluster_mechanistic_coefficients.csv \u2014 cluster-level SSM \u03b2 coefficients
    03_regional_averages.csv                   \u2014 monthly P, PET and cluster means (for climatology)
    06_pear_membership_audit_sitewide.csv      \u2014 extended well cluster assignments
    data/Features.kml                          \u2014 site feature overlays

Called by
---------
    run_analysis.py  (or standalone: python 11b_spatial_thresholds.py)

Dependencies
------------
    Standard pipeline: numpy, pandas, matplotlib, scipy
    Spatial: rasterio (via map_utils), geopandas, fiona (via map_utils)
    Skeletonisation: not required (map_utils handles DEM/IDW)
"""

__version__ = "1.30.0"  # 2026-12-24 (D-384 web-tools note, card 11; Martin: "web tools should cite the papers, and should say unpublished until the refs are published"): build_forecaster_html fills the template's citation tokens and References list through utils.self_refs (tools/self_citations.csv), so the forecaster cites Papers M, U and 2 and, for what no paper carries, the technical report, each "Unpublished". No number moves; the CSVs are unchanged. Was "1.29.0"  # 2026-12-07 (J-61, T-229 Figs 41-44; Martin 19:27Z card "write them"): emits the wells each map draws by network, <map>_map_n_reference / _extended for summer_min, winter_max, pflood, flood_freq, so the drafted captions bind their counts. Additive; no number moves. Was "1.28.0"  # 2026-12-07 (J-61, T-229 group (a); Martin 2026-12-07 "go ahead with the first group"): the cluster keys of the four maps (11b_01..04) and the P_flood colour-bar bands name the groups by config.CLUSTER_SHORT (C1, C2, C3o, C4, C3f; D-348), not C1-C5. No number moves. Was "1.27.0"  # 2026-12-04 (J-16; Martin: "Q4 a (Script 11b emits the counts)"): 11b_07_summer_bands_by_group.csv, the five summer-minimum bands by group over every mapped well, with a total row; report numbers summer_min_band_count (per group), summer_min_n_wells (the map's base, all and per group) and pflood_n_wells_mapped (the P_flood map's base). The pflood_example2_difference_mm note no longer says the gap sits in intercept_B (it sits in slope_A since D-332); it names neither. No value moves. Was "1.26.0"  # 2026-11-27 (D-348): the per-cluster P_flood summary (11b_06: medians, m_P) from cluster-level wells (boundary and set-aside out); Coastal_Forest block commented as C3f. Was "1.25.0"  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). Model B thresholds: 03_03 and
#   03_master_data carry Model B (free intercept alpha), so every per-well and per-cluster P_flood runs pflood_lambda at
#   the implied datum z = DRAINAGE_DATUM - alpha/beta_3 (implied_datum_m, per well from 03_master_data, per cluster from
#   03_03), where Model B is exactly Model A. A well (or fallback cluster) whose z is not below ground is left out of the
#   P_flood map and counted (pflood_n_wells_model_b_excluded_datum; ceh14 today), and wells whose beta_3 sits at
#   MODEL_B_BETA3_MIN are kept and counted (pflood_n_wells_model_b_bound_binds). 11b_03_pflood_per_well.csv gains
#   implied_datum_m. The forecaster bundle's cluster_coeffs gain alpha and implied_datum_m (the page's wet-area recurrence
#   must run at them; drainage_datum stays DRAINAGE_DATUM for the template). Moves every P_flood value and count.
# 1.24.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.24.0  # Hollingham (2026) - 2026-11-02 (D-297; Martin 2026-11-02 18:11 "amendment as above  keep the
#   recoverable bands"). The summer- and winter-maxima maps label their class edges as the DEPTH of each Curreli et al.
#   (2013) community mean ("0.61 m: SD15b community mean") and the scrape-recoverable edges as a planning assumption;
#   the titles name the source. A class is a depth below the well's own ground; the report caption says it marks a
#   community only where the well stands on the slack floor. Labels only; no value moves.
# 1.23.0  # Hollingham (2026) - 2026-11-02 (D-296; Martin 2026-11-02 "I approve proceed": the band maps
#   are relabelled as plain depth classes). Without surveyed slack floors a well's depth is not read as a community, so
#   the summer- and winter-maxima maps (11b_01, 11b_02) keep their zone edges and colours (config SD15b, SD15b_REC,
#   SD16, SD16_REC, SD15b_WINTER, SD16_WINTER; D-201) but label them as depths, with no community or scrape-recovery
#   names on the colour bars, legends, stats box or titles. The flooding-frequency map (11b_04) writes its per-well
#   values to 11b_04_flood_frequency_per_well.csv and flood_freq_* per-cluster counts to 11b_report_numbers.csv; its
#   contour levels come from config.FLOOD_FREQ_CONTOUR_PCT instead of literals. Zone-count report keys unchanged.
# 1.22.0  # Hollingham (2026) - 2026-10-10. report9 SS4.7's worked P_flood example (C3 against C2 at
#   1.0 m, config.PFLOOD_EXAMPLE2_*): pflood_example2_mm / _mP per cluster and pflood_example2_difference_mm.
#   Emit-only.
# 1.21.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the assumed water-table benefit of one scrape and of a deeper scrape, the C4+C5
#   well count and its split between the SD16-recoverable band and beyond it, the count of wells with
#   m_P above 1, and (for Script 11, which has no report-numbers writer) the wettest complete
#   recharge-horizon rainfall on record against the horizon's climatology and against the
#   MP_MARGINAL_MAX demand; new rows scrape_benefit_single_m, scrape_benefit_deeper_m,
#   pflood_n_forest_wells_c4_c5, forest_wells_sd16_recoverable_n, forest_wells_beyond_recoverable_n,
#   pflood_n_wells_mP_gt_1, wettest_oct_feb_mm, wettest_oct_feb_over_climatology,
#   wettest_oct_feb_pct_of_mP25_demand. The wettest season reads INT_CLIMATE (Script 01). Additive.
# 1.20.0  # Hollingham (2026) - 2026-10-06 (spec NRG_spec_handbook_levels_2026-10-06, D-242).
#   New output 11b_threshold_source_sensitivity.csv: the well counts in each summer zone (mean summer
#   minimum against SD15b / SD16) and each winter zone (mean winter maximum against the SD15b / SD16
#   winter levels) under Curreli et al. (2013), the primary source, and under the Sand Dune Managers
#   Handbook v2 (config.HB_SD15b_MIN / HB_SD16_MIN / HB_SD15b_WINTER / HB_SD16_WINTER), side by
#   side, with the wells that change zone named; for all wells and the reference network. Headline
#   keys (threshold_source_zone_count, threshold_source_n_wells_changing_zone) join
#   11b_report_numbers.csv. Maps, zones and colours are unchanged (Curreli); no existing value moves.
# 1.19.0  # Hollingham (2026) - 2026-10-04 (changelog 2026-10-04d). The data bundle carries
#   mp_bands (config.MP_ACHIEVABLE_MAX / MP_MARGINAL_MAX), and the Forecaster template (v1.4.0) classes
#   wells by the report's three m_P classes instead of its own four bands (Martin, 2026-10-04).
# 1.18.0  # Hollingham (2026) - 2026-09-30. Emits report8 §3.6.3's worked P_flood
#   example - pflood_example_mP and pflood_example_mm (Well = config.PFLOOD_EXAMPLE_CLUSTER, Era = the
#   h_0 of config.PFLOOD_EXAMPLE_H0_M) - by evaluating the committed threshold equation
#   (slope_A * h_0 + intercept_B, over P_clim_total_mm) at that cluster and depth. Martin's ruling on the
#   proof queue: the typed 1.05 / 448 mm were the retired 5-month horizon's. No other output moves.
# 1.17.0  # Hollingham (2026) - 2026-09-29. T-96 (batch 2): emits
#   pflood_deficit_persistence per cluster (Well = cluster, Era = the recharge horizon) = alpha^n, the
#   share of the starting summer deficit that survives the cluster's P_flood horizon, from the alpha and
#   horizon_months columns of 11_forecast_pflood_threshold_equations.csv already read for Table 10
#   (report8 SS3.6.3: "roughly 77% of the September deficit persists to January" for C2). Additive.
# 1.16.0  # Hollingham (2026) - 2026-09-28. Proofread (Martin): the recovery
#   limits SD15b_REC / SD16_REC are a planning assumption of about 0.14 / 0.22 m of scraping
#   BENEFIT, not excavation limits or depths: the summer-minimum map's colour bar, legend and
#   stats box say "recovery limit" and "planning assumption", and the stats box reads the
#   thresholds and the CEH18/CEH21 DEM corrections from config instead of typed literals. The
#   zone counts behind report9 (all 88 wells and the 66 reference wells) are emitted to
#   11b_report_numbers.csv (summer_min_zone_count). No zone boundary or value changes.
#   Layout (Martin: "too crowded, the legends obscure"): the summer-minimum map keeps only the
#   map, colour bar and zone-count box (top left, over the empty ground north of the site) in the
#   plot area; the zone/threshold/cluster legend moves to a panel below it; well labels are black
#   with a white halo (the red CEH18 label was unreadable on the red/orange zones), and the three-line title becomes one line (the DEM-correction
#   note sits in the count box; the caption carries the rest).
# 1.15.0  # Hollingham (2026) - 2026-09-28. T-91: export_table10_spreadsheet()
#   now also emits the per-cluster recharge-horizon climatological rainfall total
#   (Sum_P_clim_mm, unrounded) to a new 11b_report_numbers.csv, so the Section 4.7.4
#   "400 mm" / "461 mm" citations bind to a committed value. No output value changes.
#
# v1.14.0  # Hollingham (2026) - 2026-09-27. The site mask is the site outline
#   from map_utils.load_site_outline() (D-204, spec NRG_spec_site_outline_B): the union of site_boundary.kml, not
#   the largest piece's exterior (56 m² short at the edge). Docstring: the file is the
#   GRASS stream-network mask (D-082), not "SAGA".
# 1.13.0  # Hollingham (2026) - 2026-09-26. D-201 winter thresholds: the
#   winter-maxima map read local literals (W_SD15b = 0.10, W_SD16 = 0.25 below ground); it now
#   imports config.SD15b_WINTER / SD16_WINTER. SD15b_WINTER is -0.21 (0.21 m ABOVE ground,
#   Curreli 2013 Table 4), so the SD15b line now lies ABOVE the flooding line and the zones
#   re-order: SD15b winter met (flooded >= 0.21 m) / flooded, short of SD15b / SD16 winter met /
#   below SD16. The forecaster bundle gains DATA.thresholds so the template's badges read the
#   config values instead of typed ones. The excavation-depth labels (0.14 / 0.22 m) are derived
#   from the _REC constants. P_flood (target 0 m) is unchanged.
# 1.12.0  # Hollingham (2026) - 2026-09-23. Progress reporting
#   (T-76): main()'s sequence of six builder calls (the four plot_* map
#   builders, export_table10_spreadsheet, build_forecaster_html) turned into a
#   tracked list (console_utils.track, lines=True — each builder already
#   prints its own progress line), the Script 20 precedent for a script whose
#   time is a sequence of builder calls; and the per-well P_flood loop in
#   plot_pflood_map (console_utils.track, bar) — the "iterated" per-well fit
#   loop that dominates that builder's time. No output changes. Martin,
#   2026-09-23: a script that runs past 30 s shows progress (T-76).
# v1.11.0  # Hollingham (2026) - 2026-09-17. The wet_area
#   block gains `mask_outline` - data/geo/warren.kml as OSGB rings - so the page can
#   draw the boundary of the ground the Sentinel cells cover whenever the layer is
#   on. Martin: nothing on the page said the wet-cell data is the WARREN only, and
#   blank ground over the forest reads as dry rather than as unsurveyed - the wrong
#   reading of an area D-159 excludes. Drawn only with the layer, so the P_flood map
#   is unchanged.
# v1.10.0  Hollingham (2026) - 2026-09-16. T-37: the
#   forecaster gains a WET-AREA PANEL and a CELL LAYER (D-178). The bundle gains
#   `wet_area` - the two curves, the fitted range, the grid and the provenance read
#   from living/wet_area_model.json (absent is allowed: the panel hides itself and
#   says why in the console). The ~500 kB of base64 cell arrays are NOT baked in;
#   the page fetches them from ../../living/wet_area_model.json when the layer is
#   first switched on, and checks the fetched source_hash against the baked one.
#   The bundle also gains `drainage_datum` (config.DRAINAGE_DATUM), which the
#   page's new monthly recurrence needs; it joins ENGINE_KEYS (D-096 Revisit-if),
#   so living/forecaster_engine.json moves once on the next run.
# v1.9.1  # Hollingham (2026) - 2026-09-11. SCRAPED reads
#   config.SCRAPE_DEM_CORRECTION_M instead of defining the values locally; the
#   dict shape and every downstream use are unchanged. No numeric change.
# v1.9.0  # Hollingham (2026) — 2026-09-05. Emits
#   11b_06_pflood_cluster_summary.csv: per-cluster P_flood n/min/max/median and
#   m_P = median / P_clim_mm (report9 Table 1.14). Emission only; full precision
#   (D-035). See CHANGELOG_delta 2026-09-05j.
# v1.8.0  # Hollingham (2026) — 2026-09-04: the P_flood map's two
#   colourbar reference lines are drawn from OUT_11_PFLOOD_SUMMARY
#   (11_forecast_pflood_summary.csv), not hard-coded. Removes P_CLIM_5MO=464 and
#   P_CLIM_6MO=524 (stale values, labelled one month too long). One dashed line
#   per distinct (horizon_n_months, peak_month) band; value is the band's mean
#   cumulative P_clim, horizon label from peak_month via calendar.month_abbr.
#   Current pipeline: C1/C2 400 mm Oct–Jan, C3/C4/C5 461 mm Oct–Feb. Rerun
#   11b to regenerate 11b_03_pflood.png. See CHANGELOG_delta 2026-09-04m.
# v1.7.1  # Hollingham (2026) — 2026-09-02: follows Script 11 v1.3.2's
#   transfer-function column rename — a_P_winter / a_h_min / a_P_summer /
#   a_h_max_winter, read at the four sites that build the forecaster engine
#   blocks. Reader-side only; no value and no emitted column of this script
#   changes. Run AFTER Script 11 has regenerated the three CSVs, or the reads
#   raise KeyError on the old headers — which is the intended failure, being
#   loud rather than silent.
#
# v1.7.0  # Hollingham (2026) — 2026-08-29: emits the forecast-engine
#   feed for the Well Logger app (living/forecaster_engine.json) from the DATA
#   bundle it already builds, through utils/forecaster_engine.emit_engine().
#   Hash-gated, so a run that does not move the engine subset writes nothing.
#   The emit is beside the existing DATA injection and does not touch the
#   rendered forecaster.html.
# v1.6.4  # Hollingham (2026) — 2026-08-26: β₃ sign docstring corrected to match CSV (T-14 D2)
#
# 1.6.3 (2026-08-16): map-extent note only, no behaviour change.
#   This script sets its map extent inline in four places
#   (ax.set_xlim(240100, 243900); ax.set_ylim(362200, 365800)) rather
#   than importing config.SITE_MAP_*. The northern edge is 365800, NOT
#   config.SITE_MAP_NORTH_MAX (365500). Retained deliberately -
#   Martin's call - so the rendered maps keep their present framing,
#   matching the explicit local pin in 11c_pflood_achievability.py
#   (_NORTH_MAX_11C). Do NOT repoint these to config without a
#   decision: it re-frames every map this script draws. Flagged by
#   tools/pipeline_lint.py --check literals. See DECISION_LOG D-013.
# 1.6.2 (2026-08-09): prior state.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import argparse
import calendar
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as _pe
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm

from utils.paths import (
    DATA_DIR, DATA_DEM, data_geo,
    INT_MASTER_DATA, INT_LOCATIONS, INT_WELLS_CLEAN,
    INT_WELLS_CLEAN_MAOD, INT_WELLS_EXTENDED, INT_WELL_ELEVATIONS,
    INT_PEAR_AUDIT_SITEWIDE, INT_REGIONAL_AVG, INT_CLUSTER_PEAK_MONTHS, INT_CLIMATE,
    OUT_03_MECHANISTIC_TABLE, OUT_11_TABLE8_THRESHOLDS, OUT_11_TABLE6_WINTER,
    OUT_11_TABLE7_SUMMER, OUT_11_PFLOOD_SUMMARY, DIR_11B, OUT_11B_SUMMER_MAP, OUT_11B_WINTER_MAP,
    OUT_11B_PFLOOD_MAP, OUT_11B_PFLOOD_PER_WELL, OUT_11B_FLOOD_FREQ, OUT_11B_FLOOD_FREQ_PER_WELL,
    OUT_11B_PFLOOD_CLUSTER_SUMMARY, OUT_11B_SUMMER_BANDS_BY_GROUP,
    OUT_11B_TABLE10, OUT_11B_FORECASTER_HTML, SRC_FORECASTER_TEMPLATE,
    LIVING_WET_AREA_MODEL, OUT_11B_REPORT_NUMBERS, OUT_11B_THRESHOLD_SOURCE_SENS,
)
from utils.report_numbers_utils import ReportNumbers
from utils.map_utils import (load_dem_hillshade, add_idw_surface, add_kml_features, _safe_read_kml,
                             load_site_outline)
from utils.config import (
    CLUSTER_LABELS, CLUSTER_SHORT, CLUSTER_COLOURS, SD15b, SD15b_REC, SD16, SD16_REC,
    SD15b_WINTER, SD16_WINTER, FLOOD_FREQ_CONTOUR_PCT,
    HB_SD15b_MIN, HB_SD16_MIN, HB_SD15b_WINTER, HB_SD16_WINTER, HB_SOURCE,
    SCRAPE_DEM_CORRECTION_M, DRAINAGE_DATUM,
    SITE_MAP_EAST_MIN, SITE_MAP_EAST_MAX,
    SITE_MAP_NORTH_MIN, SITE_MAP_NORTH_MAX,
    PFLOOD_EXAMPLE_CLUSTER, PFLOOD_EXAMPLE_H0_M, PFLOOD_EXAMPLE2_CLUSTERS, PFLOOD_EXAMPLE2_H0_M,
    MP_ACHIEVABLE_MAX, MP_MARGINAL_MAX, FOREST_CIDS,
)
from utils.model_utils import pflood_lambda

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped, track,
)
from utils.render_utils import bump_fig_fonts, render_figure
from utils.forecaster_engine import emit_engine
from utils import self_refs   # 1.30.0 (D-384): the page's citations and References list

# ─────────────────────────────────────────────────────────────────────────────
# LOCAL ALIASES
# The two constants below are readability aliases for paths.py entries whose
# names in paths.py don't match the names used throughout this script's
# plotting functions. Kept here rather than renamed in paths.py to avoid
# ripple-changes elsewhere in the pipeline.
# ─────────────────────────────────────────────────────────────────────────────
INT_CLUSTER_MECHANISTIC = OUT_03_MECHANISTIC_TABLE   # 03_03_cluster_mechanistic_coefficients.csv
INT_REGIONAL_AVERAGES   = INT_REGIONAL_AVG           # 03_regional_averages.csv

# Mean annual winter rainfall (Oct-Mar, monitoring period 2005-2026)
MEAN_WINTER_RAINFALL_MM = 521

# Sea boundary constants — rectangular fallback mask matching script 19
# Shoreline anchors, shared with map_utils._SEA_*. Script 20 deliberately uses
# a wider box (362200 / 243900) for its own figures — see the note there.
SEA_SOUTH_N = 362350   # m OSGB36 — southern shoreline
SEA_EAST_E  = 243850   # m OSGB36 — eastern Menai Strait
SEA_WEST_E  = 239200   # m OSGB36 — western estuary

# ─────────────────────────────────────────────────────────────────────────────
# ECOLOGICAL THRESHOLDS (Curreli et al., 2013)
# Imported from utils.config: SD15b, SD15b_REC, SD16, SD16_REC
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# SCRAPING CORRECTIONS
# Wells scraped since the LiDAR DEM was flown — DEM elevation reduced by the
# depth of material removed.  Pre-scrape water-table observations remain
# physically valid (maOD readings are invariant to ground-surface change;
# scraping does not move the water table relative to OD), so the full
# observed record is used for both summer minima and winter maxima.
# Only the DEM is corrected.  See _summer_mins / _winter_maxima docstrings.
# ─────────────────────────────────────────────────────────────────────────────
# The values live in config.SCRAPE_DEM_CORRECTION_M (moved 2026-09-11): they are
# a property of the site, not of this script, and three W94 analyses need them.
# The shape here is unchanged so nothing downstream of `SCRAPED` moves.
SCRAPED = {w: {"dem_correction": d}
           for w, d in SCRAPE_DEM_CORRECTION_M.items()}

# ─────────────────────────────────────────────────────────────────────────────
# Wells whose Best_Match_Cluster is a "nearest-cluster" pattern match, NOT a
# statement that the SSM model is valid for the well. These wells sit outside
# the SSM operational domain (tidal boundary, upstream-script exclusions etc.)
# but appear in the sitewide audit because their hydrograph happens to
# correlate with one of the canonical cluster centroids. They are still
# included in the forecaster — but flagged so the user knows the cluster
# label is "nearest type", not "core member".
#
# Provenance (carried over from Scripts 07 / 22):
#   ceh3, ceh4 — tidal boundary; outside SSM operational domain (report S4.4.2)
#   ceh7, ceh8 — upstream exclusions
#   ceh37     — same
# ─────────────────────────────────────────────────────────────────────────────
NEAREST_CLUSTER_ONLY_WELLS: set[str] = {"ceh3", "ceh4", "ceh7", "ceh8", "ceh37"}


# ─────────────────────────────────────────────────────────────────────────────
# P_FLOOD (iterated, Section 3.6.3 of Hollingham 2026) — CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
def _load_cluster_peak_months_int() -> dict[int, int]:
    """
    Load CLUSTER_PEAK_MONTH (integer cluster-id → peak month) from
    INT_CLUSTER_PEAK_MONTHS (written by Script 03's
    export_cluster_peak_months). 11b uses integer keys throughout, unlike 11
    which uses 'C{n}' string keys; both load from the same file.
    """
    if not INT_CLUSTER_PEAK_MONTHS.exists():
        raise FileNotFoundError(
            f"Cluster peak-months file not found:\n  {INT_CLUSTER_PEAK_MONTHS}\n"
            f"Run script 03 (state-space model) first — it produces this file "
            f"as part of its regional-averages exports."
        )
    df = pd.read_csv(INT_CLUSTER_PEAK_MONTHS)
    if not {"cluster_id", "peak_month"}.issubset(df.columns):
        raise RuntimeError(
            f"{INT_CLUSTER_PEAK_MONTHS.name} is missing expected columns "
            f"'cluster_id' and 'peak_month'. Re-run script 03 to regenerate."
        )
    return {int(row["cluster_id"]): int(row["peak_month"]) for _, row in df.iterrows()}


# Cluster-specific horizon: months from October to historical peak-of-record.
# Loaded from INT_CLUSTER_PEAK_MONTHS (script 03 output) so the values stay
# in sync with the partition.
CLUSTER_PEAK_MONTH = _load_cluster_peak_months_int()

# Slack-floor target (0 = ground surface = full flooding)
P_FLOOD_H_TARGET_M = 0.0

# ─────────────────────────────────────────────────────────────────────────────
# ZONE COLOURS
# ─────────────────────────────────────────────────────────────────────────────
ZONE_COLOURS = [
    "#1a7abf",  # Blue       — wet slack viable (< SD15b)
    "#a8d8a8",  # Pale green — SD15b recoverable by one scrape
    "#ffffb2",  # Yellow     — SD16 dry slack (between the recovery limits)
    "#fd8d3c",  # Orange     — SD16 recoverable by a deeper scrape
    "#bd0026",  # Dark red   — critical, beyond standard single scraping event
]
ZONE_BOUNDS = [0.0, SD15b, SD15b_REC, SD16, SD16_REC, 3.5]

# Curreli WINTER thresholds (depth below ground at winter peak; negative = above
# ground). From config (D-201): the wet slack floods, so W_SD15b lies ABOVE W_FLOOD.
W_FLOOD   = 0.00           # m — the ground surface, by definition
W_SD15b   = SD15b_WINTER   # m — SD15b winter maximum (Curreli Table 4 community mean)
W_SD16    = SD16_WINTER    # m — SD16 winter maximum (Curreli Table 4 community mean)
assert W_SD15b < W_FLOOD < W_SD16, "winter zones assume SD15b above ground, SD16 below"

# Winter Curreli zone colourmap (depth below ground at winter maximum)
WINTER_ZONE_COLOURS = [
    "#1A237E",  # Dark blue  — SD15b winter met (flooded to the SD15b level or more)
    "#1565C0",  # Blue       — flooded, short of the SD15b level
    "#a8d8a8",  # Pale green — below ground, SD16 winter met
    "#fd8d3c",  # Orange     — below SD16 winter
]
# Outer bounds pad the colour scale by the SD15b flood depth either side.
WINTER_ZONE_BOUNDS = [2 * W_SD15b, W_SD15b, W_FLOOD, W_SD16, 1.5]

# ─────────────────────────────────────────────────────────────────────────────
# CLUSTER COLOURS — imported from utils/config.py (single source of truth)
# ─────────────────────────────────────────────────────────────────────────────
CLUSTER_COLS = CLUSTER_COLOURS


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def _make_site_mask(grid_x, grid_y):
    """
    Boolean mask for the interpolation domain.

    Primary: the site outline from map_utils.load_site_outline() — the union of
    site_boundary.kml's raster pieces (the GRASS stream-network mask, D-082),
    committed as data/geo/site_outline.geojson (D-204). Until 1.14.0 this used the
    largest single piece's exterior, 56 m² short of the union at the site edge.
    Fallback: rectangular mask clipped to sea boundary constants.
    """
    flat = np.column_stack([grid_x.ravel(), grid_y.ravel()])

    # ── Primary: the site outline (D-204) ────────────────────────────────────
    site_poly = load_site_outline()
    if site_poly is not None:
        from matplotlib.path import Path as _MplPath
        path = _MplPath(list(site_poly.exterior.coords))
        inside = path.contains_points(flat)
        return inside.reshape(grid_x.shape)

    # ── Fallback: rectangular sea-boundary mask ───────────────────────────────
    mask = np.ones(grid_x.shape, dtype=bool)
    mask[grid_y < SEA_SOUTH_N] = False
    mask[grid_x > SEA_EAST_E]  = False
    mask[grid_x < SEA_WEST_E]  = False
    return mask


def _fill_and_mask(surf, gx, gy, df_pts, values):
    """
    Fill NaN gaps in IDW surface (outside convex hull of data points)
    using nearest-neighbour extrapolation, then apply site boundary mask.
    This allows the surface to extend to the full dune system boundary
    rather than being clipped to the convex hull of the well network.
    """
    from scipy.interpolate import griddata as _gd
    filled = surf.copy().astype(float)
    nan_mask = np.isnan(filled)
    if nan_mask.any():
        pts = np.column_stack([df_pts["E"].values, df_pts["N"].values])
        nearest = _gd(pts, values, (gx, gy), method="nearest")
        filled[nan_mask] = nearest[nan_mask]
    site_mask = _make_site_mask(gx, gy)
    filled[~site_mask] = np.nan
    return filled


def _apply_sea_mask(surf, gx, gy):
    """Apply site boundary mask to interpolated surface (no extrapolation)."""
    mask = _make_site_mask(gx, gy)
    masked = surf.copy().astype(float)
    masked[~mask] = np.nan
    return masked


def _norm(s: str) -> str:
    return str(s).lower().replace(" ", "")


def _winter_maxima(series: pd.Series) -> dict:
    """Return {hydro_year: Oct-Mar maximum maOD} for a maOD time series.

    Aggregates each hydrological year (1 October to 31 March) into a
    single maximum maOD value, with a minimum-data threshold of 3
    months observed in the Oct-Mar window for the year to be retained.

    Operates on maOD (above-Ordnance-Datum) elevations, which are
    invariant to ground-surface change (scraping does not move the
    water table relative to OD).  No `start_yr` filter is needed for
    the two scraped wells (CEH18, CEH21): their pre-2024 maOD readings
    remain physically valid water-table elevations and are averaged
    alongside post-scrape maOD readings without bias.  The DEM
    correction applied downstream (depth_bg = adj_dem − mean_maxima)
    handles the ground-surface change.
    """
    out = {}
    for yr in series.index.year.unique():
        sub = series[
            ((series.index.year == yr - 1) & series.index.month.isin([10, 11, 12])) |
            ((series.index.year == yr) & series.index.month.isin([1, 2, 3]))
        ].dropna()
        if len(sub) >= 3:
            out[yr] = sub.max()
    return out


def _flood_frequency(series: pd.Series, dem: float) -> float:
    """Return fraction of hydrological years where winter max reached ground surface."""
    maxima = _winter_maxima(series)
    if len(maxima) < 5:
        return np.nan
    flooded = sum(1 for v in maxima.values() if v >= dem)
    return flooded / len(maxima) * 100


def _summer_mins(series: pd.Series) -> dict:
    """Return {year: Aug-Sep minimum maOD} for a maOD time series.

    Aggregates each calendar year's August and September observations
    into a single minimum maOD value (one observation suffices, by
    design — Aug or Sep alone often captures the annual minimum).

    Operates on maOD (above-Ordnance-Datum) elevations, which are
    invariant to ground-surface change.  Earlier versions of this
    function accepted a `start_yr` parameter to drop pre-2024 years
    for scraped wells (CEH18, CEH21); that filter was removed in v1.1.1
    after re-examination confirmed maOD readings are not biased by the
    scrape — the water table sits at the same absolute elevation before
    and after surface removal.  All historical maOD summer minima are
    therefore included; statistical power is preserved (n=19 for CEH18,
    n=16 for CEH21 vs n=3 each pre-fix).  The DEM correction applied
    downstream (depth_bg = adj_dem − mean_mins) handles the ground-
    surface change.
    """
    out = {}
    for yr in series.index.year.unique():
        sub = series[
            (series.index.year == yr) & series.index.month.isin([8, 9])
        ].dropna()
        if len(sub) >= 1:
            out[yr] = sub.min()
    return out


# ─────────────────────────────────────────────────────────────────────────────
# P_FLOOD HELPERS (iterated closed form — Section 3.6.3)
# ─────────────────────────────────────────────────────────────────────────────
# T-14 D5 (S.9), 2026-08-28: this function existed byte-identically here and in
# the other P_flood script. It defines what the forecast horizon integrates
# over, so two copies are a numerical difference waiting to happen.
from utils.model_utils import horizon_months as _horizon_months   # noqa: E402


def _load_cluster_coefficients() -> dict:
    """
    Load cluster-level \u03b2\u2081, \u03b2\u2082, \u03b2\u2083 from 03_03_cluster_mechanistic_coefficients.csv
    and convert to the unit convention used by 11b's downstream P_flood code:
    metres of head change per *millimetre* of forcing.

    Script 03 fits the SSM in m head per m forcing (rainfall and PET in
    m/month, head in m), so \u03b2\u2081 and \u03b2\u2082 in the CSV are dimensionless m/m.
    11b's _p_flood_iterated and _load_climatology work in mm rainfall (the
    P_mm / PET_mm columns of 03_regional_averages.csv), so we divide by
    1000 here to convert m/m -> m/mm. \u03b2\u2083 is the per-month drainage fraction
    (no unit conversion needed) and is stored *positive* in the CSV under the
    displacement formulation (all five clusters, verified 2026-08-26); the SSM
    applies \u03b1 = 1 - |\u03b2\u2083|, and the abs() below is a defensive guard against
    any legacy negative value reaching this loader (the warn() immediately
    below fires if one does).

    The Cluster column is read defensively because Script 03 writes integer
    cluster IDs while Script 11 writes 'C1'-style strings; this loader
    accepts either.
    """
    cc = pd.read_csv(INT_CLUSTER_MECHANISTIC)
    coeffs = {}
    for _, r in cc.iterrows():
        cluster_int = _coerce_cluster_int(r["Cluster"])
        if cluster_int is None:
            continue
        b3_val = float(r["beta_3_drainage"])
        if b3_val < 0:
            warn(f"Cluster {cluster_int}: β₃ = {b3_val:.4f} is negative (expected positive under displacement formulation)")
        coeffs[cluster_int] = {
            "b1": float(r["beta_1_recharge"]) / 1000.0,
            "b2": float(r["beta_2_atmospheric_draw"]) / 1000.0,
            "b3": abs(b3_val),
            # 1.25.0 (D-332): Model B's intercept and the datum it implies (Script 03)
            "alpha": float(r["alpha"]),
            "z": float(r["implied_datum_m"]),
            "bound_binds": _truthy(r.get("beta_3_bound_binds", False)),
        }
    return coeffs


def _truthy(v) -> bool:
    """A CSV boolean (True/'True'/1) as bool; NaN and anything else False."""
    return str(v).strip().lower() in ("true", "1", "1.0")


def _coerce_cluster_int(value) -> int | None:
    """
    Coerce a Cluster column entry to an integer cluster ID.

    Handles: integer (1..N), numpy integer, string '1', and 'C1'-style
    string. Returns None if the value cannot be parsed (e.g. NaN).
    """
    if pd.isna(value):
        return None
    # Integer or numpy integer
    if isinstance(value, (int,)) or (hasattr(value, "__int__") and not isinstance(value, str)):
        return int(value)
    s = str(value).strip()
    if not s:
        return None
    # 'C1'-style string -> 1
    if s[:1].upper() == "C" and s[1:].isdigit():
        return int(s[1:])
    # Plain digit string -> int
    if s.isdigit():
        return int(s)
    return None


def _load_climatology() -> tuple:
    """Return (P_clim, PET_clim) as dicts keyed by calendar month 1..12."""
    ra = pd.read_csv(INT_REGIONAL_AVERAGES, parse_dates=["Date"]).set_index("Date")
    P_clim   = ra.groupby(ra.index.month)["P_mm"].mean().to_dict()
    PET_clim = ra.groupby(ra.index.month)["PET_mm"].mean().to_dict()
    return P_clim, PET_clim


def _p_flood_iterated(
    h_target: float,
    h_0:      float,
    b1:       float,
    b2:       float,
    b3:       float,
    months:   list,
    P_clim:   dict,
    PET_clim: dict,
    drainage_datum: float,
) -> dict:
    """Thin wrapper around model_utils.pflood_lambda for backward compatibility.

    1.25.0 (D-332): the datum is required - Model B's implied datum
    z = DRAINAGE_DATUM - alpha/beta_3 of the coefficients passed, never the
    default DRAINAGE_DATUM (Model B's betas at D without alpha are neither form)."""
    return pflood_lambda(
        h_target=h_target, h_0=h_0, b1=b1, b2=b2, b3=b3,
        months=months, P_clim=P_clim, PET_clim=PET_clim,
        drainage_datum=drainage_datum,
    )


# ─────────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────────────────────
def load_well_data() -> pd.DataFrame:
    """
    Load reference and extended well data, compute mean summer minima, and
    return a combined DataFrame with depth-below-ground for each well.

    Returns
    -------
    DataFrame with columns:
        well, E, N, cluster, dem, depth_bg, scraped, network
    """
    maod_ref = pd.read_csv(INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    ext_raw  = pd.read_csv(INT_WELLS_EXTENDED,   index_col=0, parse_dates=True)
    md       = pd.read_csv(INT_MASTER_DATA)
    site     = pd.read_csv(INT_PEAR_AUDIT_SITEWIDE)
    locs     = pd.read_csv(INT_LOCATIONS)
    elev     = pd.read_csv(INT_WELL_ELEVATIONS)

    ext_cls = {
        _norm(r["Well_Normalised"]): int(r["Best_Match_Cluster"])
        for _, r in site[site["Network"] == "Extended"].iterrows()
    }

    # ── Reference wells ───────────────────────────────────────────────────
    ref_rows = []
    for _, mrow in md.iterrows():
        well = mrow["Name_Original"]
        wn   = _norm(well)
        col  = next((c for c in maod_ref.columns if _norm(c) == wn), None)
        if col is None:
            continue
        lrow = locs[locs["Match_ID"].apply(_norm) == wn]
        erow = elev[elev["Name_norm"].apply(_norm) == wn]
        if lrow.empty or erow.empty:
            continue
        dem_e = erow.iloc[0]["ground_elev_m"]
        if np.isnan(dem_e):
            continue

        if wn in SCRAPED:
            corr    = SCRAPED[wn]
            # maOD is invariant to scraping, so all historical Aug-Sep
            # minima are physically valid water-table elevations and
            # the full record is averaged.  Only the DEM is corrected
            # to reflect the post-2023 ground surface; depth_bg below
            # (adj_dem - mean_min) thus reports depth-below-ground
            # relative to the current ground surface.  See _summer_mins
            # docstring for the rationale.
            mins    = _summer_mins(maod_ref[col])
            adj_dem = dem_e - corr["dem_correction"]
        else:
            mins    = _summer_mins(maod_ref[col])
            adj_dem = dem_e

        if len(mins) < 2:
            continue
        mean_sm = np.nanmean(list(mins.values()))
        if np.isnan(mean_sm):
            continue

        ref_rows.append({
            "well":     well,
            "E":        lrow.iloc[0]["E"],
            "N":        lrow.iloc[0]["N"],
            "cluster":  _coerce_cluster_int(mrow["Cluster"]),
            "dem":      adj_dem,
            "depth_bg": adj_dem - mean_sm,
            "scraped":  wn in SCRAPED,
            "network":  "Reference",
            # Per-well SSM coefficients from Script 03 (HEADLINE_LAG, m/m units).
            # Converted to m/mm (÷ 1000) at point of use by P_flood routines.
            "well_b1_mm":  float(mrow["beta_1_recharge"]),          # m/m
            "well_b2_mm":  float(mrow["beta_2_atmospheric_draw"]),  # m/m
            "well_b3":     float(mrow["beta_3_drainage"]),          # dimensionless
            # 1.25.0 (D-332): Model B's implied datum (m below ground) and the beta_3 bound flag
            "well_z":      float(mrow["implied_datum_m"]),
            "well_bound":  _truthy(mrow.get("beta_3_bound_binds", False)),
            "well_r2":     float(mrow["Model_R2"]),
        })

    # ── Extended wells ────────────────────────────────────────────────────
    ext_rows = []
    for wn, cl in ext_cls.items():
        col = next((c for c in ext_raw.columns if _norm(c) == wn), None)
        if col is None:
            continue
        lrow = locs[locs["Name"].apply(_norm) == wn]
        erow = elev[elev["Name_norm"].apply(_norm) == wn]
        if lrow.empty or erow.empty:
            continue
        dem_e    = erow.iloc[0]["ground_elev_m"]
        if np.isnan(dem_e):
            continue

        # level is ground-referenced (master `depth from surface`): add ground,
        # not pipe top, or the maOD carries the upstand twice.
        maod   = dem_e + ext_raw[col].dropna()
        mins   = _summer_mins(maod)
        if len(mins) < 2:
            continue
        mean_sm = np.nanmean(list(mins.values()))
        if np.isnan(mean_sm):
            continue

        ext_rows.append({
            "well":     wn,
            "E":        lrow.iloc[0]["E"],
            "N":        lrow.iloc[0]["N"],
            "cluster":  cl,
            "dem":      dem_e,
            "depth_bg": dem_e - mean_sm,
            "scraped":  False,
            "network":  "Extended",
            # No per-well SSM fit for extended wells (not in reference network)
            "well_b1_mm":  np.nan,
            "well_b2_mm":  np.nan,
            "well_b3":     np.nan,
            "well_z":      np.nan,
            "well_bound":  False,
            "well_r2":     np.nan,
        })

    df = pd.concat(
        [pd.DataFrame(ref_rows), pd.DataFrame(ext_rows)],
        ignore_index=True,
    ).dropna(subset=["depth_bg", "dem"])

    print(
        f"  Wells loaded: {len(df)} total  "
        f"(Reference: {(df['network']=='Reference').sum()}, "
        f"Extended: {(df['network']=='Extended').sum()})"
    )
    return df


# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 1 — SUMMER MINIMA DEPTH MAP
# ─────────────────────────────────────────────────────────────────────────────
_ZONE_REPORT: list = []
_FLOOD_REPORT: list = []    # 1.23.0 (D-296), filled by plot_flood_frequency_map()
_WINTER_DEPTHS: list = []     # per-well mean winter maximum depth_bg, filled by the winter map
_MAP_COUNTS: list = []        # 1.29.0 (J-61): wells on each map by network, so a caption binds the count it draws


def _count_map(tag: str, frame: pd.DataFrame, what: str) -> None:
    """1.29.0 (J-61, T-229 Figs 41-44): the wells a map draws, by network (Reference, Extended), as report keys
    <tag>_map_n_reference / <tag>_map_n_extended. The captions said 66 + 22, the extended RECORD; a map draws only
    the extended wells Script 06 could place (24 months from RECORD_FIT_START) and that pass the map's own rule."""
    for _net in ("Reference", "Extended"):
        _MAP_COUNTS.append(dict(parameter=f"{tag}_map_n_{_net.lower()}", value=int((frame["network"] == _net).sum()),
                                unit="wells", well="", era="", note=f"{_net} wells drawn on the {what} map"))
_SOURCE_REPORT: list = []     # threshold-source sensitivity report numbers (1.20.0, D-242)
_PFLOOD_REPORT: list = []     # per-well P_flood counts and scrape benefits (1.21.0, emit-first)


def plot_summer_minima_map(df: pd.DataFrame, dpi: int = 300) -> None:
    """
    Generate the summer minima depth map and save to OUT_11B_SUMMER_MAP.
    """
    DIR_11B.mkdir(parents=True, exist_ok=True)

    above_sd15b = df[df["depth_bg"] < SD15b]["well"].tolist()

    n_tot   = len(df)
    n_wet   = (df["depth_bg"] < SD15b).sum()
    n_sr15b = ((df["depth_bg"] >= SD15b)     & (df["depth_bg"] < SD15b_REC)).sum()
    n_marg  = ((df["depth_bg"] >= SD15b_REC) & (df["depth_bg"] < SD16)).sum()
    n_sr16  = ((df["depth_bg"] >= SD16)      & (df["depth_bg"] < SD16_REC)).sum()
    n_crit  = (df["depth_bg"] >= SD16_REC).sum()

    # Zone counts behind report9 (all wells, and the reference network alone),
    # written by export_table10_spreadsheet() into 11b_report_numbers.csv.
    _ZONE_REPORT.clear()
    _count_map("summer_min", df, "summer-minimum (11b_01)")
    for _net, _sub in (("All", df), ("Reference", df[df["network"] == "Reference"])):
        _d = _sub["depth_bg"]
        for _zone, _cnt in (
                ("wet slack (< SD15b)", (_d < SD15b).sum()),
                ("SD15b recoverable (SD15b to SD15b_REC)", ((_d >= SD15b) & (_d < SD15b_REC)).sum()),
                ("SD16 dry slack (SD15b_REC to SD16)", ((_d >= SD15b_REC) & (_d < SD16)).sum()),
                ("SD16 recoverable (SD16 to SD16_REC)", ((_d >= SD16) & (_d < SD16_REC)).sum()),
                ("beyond recovery (>= SD16_REC)", (_d >= SD16_REC).sum()),
                ("deeper than SD16 (>= SD16)", (_d >= SD16).sum())):
            _ZONE_REPORT.append(dict(
                parameter="summer_min_zone_count", value=int(_cnt), unit="wells",
                well=_zone, era=f"{_net} (n={len(_sub)})",
                note="mean Aug-Sep minimum, depth below the (DEM-corrected) ground surface; "
                     "Script 11b summer-minimum map"))

    # 1.27.0 (J-16 Q4a): the same five bands by group, over every mapped well (the "All" set above),
    # as a table (report9 §4.7.4) and as report numbers; the map's base is emitted, not typed.
    _BANDS = (("wet slack (< SD15b)", lambda d: d < SD15b),
              ("SD15b recoverable (SD15b to SD15b_REC)", lambda d: (d >= SD15b) & (d < SD15b_REC)),
              ("SD16 dry slack (SD15b_REC to SD16)", lambda d: (d >= SD15b_REC) & (d < SD16)),
              ("SD16 recoverable (SD16 to SD16_REC)", lambda d: (d >= SD16) & (d < SD16_REC)),
              ("beyond recovery (>= SD16_REC)", lambda d: d >= SD16_REC))
    _band_rows = []
    _groups = [c for c in sorted(CLUSTER_LABELS) if (df["cluster"] == c).any()]
    for _c in _groups + ["All"]:
        _sub = df if _c == "All" else df[df["cluster"] == _c]
        _d = _sub["depth_bg"]
        _row = {"group": _c, "label": "All mapped wells" if _c == "All" else CLUSTER_LABELS[_c], "n": int(len(_sub))}
        for _zone, _test in _BANDS:
            _row[_zone] = int(_test(_d).sum())
        _band_rows.append(_row)
        _tag = "All" if _c == "All" else f"C{_c}"
        _ZONE_REPORT.append(dict(
            parameter="summer_min_n_wells", value=int(len(_sub)), unit="wells", well=_tag, era="",
            note="wells on the summer-minimum map (mean Aug-Sep minimum, DEM-corrected depth below ground)"
                 + ("" if _c == "All" else f", group {CLUSTER_LABELS[_c]}")))
        if _c != "All":
            for _zone, _test in _BANDS:
                _ZONE_REPORT.append(dict(
                    parameter="summer_min_band_count", value=int(_test(_d).sum()), unit="wells",
                    well=_zone, era=_tag,
                    note=f"mean Aug-Sep minimum by band, group {CLUSTER_LABELS[_c]}; Script 11b summer-minimum map"))
    assert sum(r["n"] for r in _band_rows[:-1]) == _band_rows[-1]["n"], "every mapped well must have a group"
    pd.DataFrame(_band_rows).to_csv(OUT_11B_SUMMER_BANDS_BY_GROUP, index=False)
    saved(f"{OUT_11B_SUMMER_BANDS_BY_GROUP.name}")

    fig = plt.figure(figsize=(12, 13.5), facecolor="white")
    _gs = fig.add_gridspec(2, 1, height_ratios=[10, 2.9], hspace=0.06)
    ax = fig.add_subplot(_gs[0])
    _lax = fig.add_subplot(_gs[1]); _lax.axis("off")

    _, ok, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=1.0, vert_exag=3.0, zorder=1
    )
    if not ok:
        warn("DEM hillshade unavailable — map may lack context.")

    cmap_z = LinearSegmentedColormap.from_list("slack", ZONE_COLOURS, N=256)
    norm_z = BoundaryNorm(ZONE_BOUNDS, ncolors=256)

    mesh, gx, gy, surf_depth = add_idw_surface(
        ax, df,
        value_col="depth_bg",
        dem_col="dem",
        ridge_mask_threshold=1.0,
        dem_e_arr=dem_e_arr,
        dem_n_arr=dem_n_arr,
        dem_data=dem_data,
        cmap=cmap_z,
        norm=norm_z,
        alpha=0.68,
        zorder=2,
    )

    cb = fig.colorbar(
        mesh, ax=ax, fraction=0.02, pad=0.02, shrink=0.85,
        boundaries=ZONE_BOUNDS,
        ticks=[0, SD15b, SD15b_REC, SD16, SD16_REC, 3.0],
    )
    cb.set_label("Mean summer minimum depth below ground (m)", fontsize=9)
    cb.ax.set_yticklabels([
        "0 m\n(ground)",
        f"{SD15b} m\nSD15b\nmean",
        f"{SD15b_REC} m\nSD15b\nrecovery\n(planning)",
        f"{SD16} m\nSD16\nmean",
        f"{SD16_REC} m\nSD16\nrecovery\n(planning)",
        "3.0 m",
    ], fontsize=7.5)

    for level, col, lw, ls in [
        (SD15b,    "#005fa3", 2.0, "--"),
        (SD15b_REC,"#2e8b2e", 1.8, ":"),
        (SD16,     "#a30000", 2.0, "--"),
        (SD16_REC, "#4a0000", 1.8, "-."),
    ]:
        try:
            ax.contour(gx, gy, surf_depth, levels=[level],
                       colors=[col], linewidths=lw,
                       linestyles=ls, alpha=0.80, zorder=3)
        except Exception:
            pass

    kml_handles = add_kml_features(ax, DATA_DIR, include_streams=False, include_scrapes=False)

    for cl, grp in df.groupby("cluster"):
        col_c = CLUSTER_COLS.get(cl, "grey")
        for net, mk, sz in [("Reference", "o", 32), ("Extended", "D", 28)]:
            sub = grp[
                (grp["network"] == net) & (~grp["well"].isin(above_sd15b))
            ]
            scraped_sub = sub[sub["scraped"]]
            rest        = sub[~sub["scraped"]]

            if not rest.empty:
                ax.scatter(rest["E"], rest["N"], c=col_c,
                           s=sz, marker=mk, edgecolors="black",
                           lw=0.5, zorder=5)

            if not scraped_sub.empty:
                ax.scatter(scraped_sub["E"], scraped_sub["N"], c=col_c,
                           s=80, marker="s", edgecolors="red",
                           lw=1.5, zorder=6)
                for _, row in scraped_sub.iterrows():
                    ax.annotate(
                        row["well"].upper() + " (scraped 2023)",
                        xy=(row["E"], row["N"]),
                        xytext=(8, -3), textcoords="offset points",
                        fontsize=7.5, color="black",
                        fontweight="bold", zorder=8,
                        path_effects=[_pe.withStroke(linewidth=2.5, foreground="white")],
                    )

        star = grp[grp["well"].isin(above_sd15b)]
        if not star.empty:
            ax.scatter(star["E"], star["N"], c=col_c,
                       s=180, marker="*", edgecolors="black",
                       lw=0.8, zorder=6)
            for _, row in star.iterrows():
                ax.annotate(
                    row["well"].upper(),
                    xy=(row["E"], row["N"]),
                    xytext=(6, 6), textcoords="offset points",
                    fontsize=7.5, fontweight="bold", zorder=8,
                    path_effects=[_pe.withStroke(linewidth=2.5, foreground="white")],
                )

    stats_txt = (                                   # 1.24.0 (D-297): community-mean depths, planning edges
        f"Shallower than {SD15b} m (SD15b mean):        {n_wet}/{n_tot} ({100*n_wet/n_tot:.0f}%)\n"
        f"{SD15b}–{SD15b_REC} m (one-scrape planning band):   {n_sr15b}/{n_tot} ({100*n_sr15b/n_tot:.0f}%)\n"
        f"{SD15b_REC}–{SD16} m (to the SD16 mean):          {n_marg}/{n_tot} ({100*n_marg/n_tot:.0f}%)\n"
        f"{SD16}–{SD16_REC} m (deeper-scrape planning band): {n_sr16}/{n_tot} ({100*n_sr16/n_tot:.0f}%)\n"
        f"Deeper than {SD16_REC} m:                    {n_crit}/{n_tot} ({100*n_crit/n_tot:.0f}%)\n"
        f"Ref: {(df['network']=='Reference').sum()}  "
        f"Extended: {(df['network']=='Extended').sum()}  "
        f"Total: {n_tot}\n"
        + "  |  ".join(f"{w.upper()}: DEM −{d:.2f} m" for w, d in SCRAPE_DEM_CORRECTION_M.items())
        + "  (DEM-corrected only; full record used)\n"
        + f"Planning bands: an assumed ~{SD15b_REC - SD15b:.2f} / ~{SD16_REC - SD16:.2f} m of scraping benefit"
    )
    ax.text(
        0.01, 0.99, stats_txt,
        transform=ax.transAxes, fontsize=8,
        verticalalignment="top", horizontalalignment="left",
        family="monospace",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", edgecolor="#999999", alpha=0.92),
        zorder=7,
    )

    zone_handles = [                                # 1.23.0 (D-296): depth classes
        mpatches.Patch(facecolor=ZONE_COLOURS[0], alpha=0.8, label=f"Shallower than {SD15b} m (the SD15b community mean)"),
        mpatches.Patch(facecolor=ZONE_COLOURS[1], alpha=0.8,
                       label=f"{SD15b}–{SD15b_REC} m: within one scrape of SD15b (planning)"),
        mpatches.Patch(facecolor=ZONE_COLOURS[2], alpha=0.8, label=f"{SD15b_REC}–{SD16} m: to the SD16 community mean"),
        mpatches.Patch(facecolor=ZONE_COLOURS[3], alpha=0.8,
                       label=f"{SD16}–{SD16_REC} m: within a deeper scrape of SD16 (planning)"),
        mpatches.Patch(facecolor=ZONE_COLOURS[4], alpha=0.8, label=f"Deeper than {SD16_REC} m"),
        Line2D([0], [0], color="#005fa3", lw=2.0, ls="--", label=f"{SD15b} m: SD15b community mean (Curreli et al. 2013)"),
        Line2D([0], [0], color="#2e8b2e", lw=1.8, ls=":",
               label=f"{SD15b_REC} m: SD15b recovery limit (~{SD15b_REC - SD15b:.2f} m benefit assumed)"),
        Line2D([0], [0], color="#a30000", lw=2.0, ls="--", label=f"{SD16} m: SD16 community mean (Curreli et al. 2013)"),
        Line2D([0], [0], color="#4a0000", lw=1.8, ls="-.",
               label=f"{SD16_REC} m: SD16 recovery limit (~{SD16_REC - SD16:.2f} m benefit assumed)"),
        Line2D([0], [0], marker="*", color="w",
               markerfacecolor="grey", markeredgecolor="black",
               markersize=12, label=f"Shallower than {SD15b} m on average (\u2605 labelled)"),
        Line2D([0], [0], marker="o", color="w",
               markerfacecolor="grey", markeredgecolor="black",
               markersize=8, label="Reference well"),
        Line2D([0], [0], marker="D", color="w",
               markerfacecolor="grey", markeredgecolor="black",
               markersize=7, label="Extended well"),
        Line2D([0], [0], marker="s", color="w",
               markerfacecolor="grey", markeredgecolor="red",
               markersize=8,
               label="Scraped well — DEM corrected (full record)"),
    ] + kml_handles

    cluster_patches = [
        mpatches.Patch(color=CLUSTER_COLS[k], label=CLUSTER_SHORT[k])
        for k in sorted(CLUSTER_LABELS)
    ]

    _lax.legend(
        handles=zone_handles + cluster_patches, fontsize=8.5, loc="upper left",
        bbox_to_anchor=(0.0, 0.86), ncol=3, frameon=False, borderaxespad=0.0,
    )

    ax.set_xlim(240100, 243900)
    ax.set_ylim(362200, 365800)
    ax.set_aspect("equal")
    ax.set_xlabel("Easting (m, OSGB36)", fontsize=10)
    ax.set_ylabel("Northing (m, OSGB36)", fontsize=10)
    ax.tick_params(labelsize=8)
    ax.set_title("Mean annual summer minimum — depth below ground, 2005–2026 (classes at the Curreli et al. 2013 "
                 "community-mean depths)",
                 fontsize=11, fontweight="bold")

    fig.tight_layout()
    bump_fig_fonts(fig, 1.0)  # review 2026-07-19: all fonts +1 pt
    render_figure(fig, OUT_11B_SUMMER_MAP)
    plt.close(fig)
    saved(f"{OUT_11B_SUMMER_MAP}")


# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 2 — WINTER MAXIMA DEPTH MAP
# ─────────────────────────────────────────────────────────────────────────────
def plot_winter_maxima_map(df: pd.DataFrame, dpi: int = 300) -> None:
    """
    Mean annual winter maximum depth below ground surface, with Curreli
    et al. (2013) winter eco-hydrological threshold zones.

    Zones (depth below ground at winter peak):
      - SD15b winter met:  depth <= SD15b_WINTER (flooded to the SD15b level)
      - Flooded, short:    SD15b_WINTER < depth <= 0 m
      - SD16 winter met:   0 m < depth <= SD16_WINTER
      - Below SD16:        depth > SD16_WINTER
    (config.SD15b_WINTER / SD16_WINTER; negative depth = above ground.)
    """
    DIR_11B.mkdir(parents=True, exist_ok=True)

    maod_ref = pd.read_csv(INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    ext_raw  = pd.read_csv(INT_WELLS_EXTENDED,   index_col=0, parse_dates=True)
    elev     = pd.read_csv(INT_WELL_ELEVATIONS)

    winter_rows = []
    for _, row in df.iterrows():
        wn = _norm(row["well"])
        dem = row["dem"]

        col_ref = next((c for c in maod_ref.columns if _norm(c) == wn), None)
        if col_ref is not None:
            series = maod_ref[col_ref].dropna()
        else:
            col_ext = next((c for c in ext_raw.columns if _norm(c) == wn), None)
            if col_ext is None:
                continue
            erow = elev[elev["Name_norm"].apply(_norm) == wn]
            if erow.empty:
                continue
            ground_e = erow.iloc[0]["ground_elev_m"]
            series = ground_e + ext_raw[col_ext].dropna()

        maxima = _winter_maxima(series)
        if len(maxima) < 3:
            continue
        mean_wmax = np.nanmean(list(maxima.values()))
        depth_bg = dem - mean_wmax
        winter_rows.append({
            "well": row["well"],
            "E": row["E"], "N": row["N"],
            "cluster": row["cluster"], "network": row["network"],
            "dem": dem,
            "depth_bg": depth_bg,
        })

    if not winter_rows:
        warn("No winter maxima data available")
        return

    wdf = pd.DataFrame(winter_rows)
    _WINTER_DEPTHS.clear()
    _WINTER_DEPTHS.extend(winter_rows)   # read by export_threshold_source_sensitivity() (1.20.0)
    _count_map("winter_max", wdf, "winter-maximum (11b_02)")

    # Zone summary counts
    n_sd15b = (wdf["depth_bg"] <= W_SD15b).sum()
    n_flood = ((wdf["depth_bg"] > W_SD15b) & (wdf["depth_bg"] <= W_FLOOD)).sum()
    n_sd16  = ((wdf["depth_bg"] > W_FLOOD) & (wdf["depth_bg"] <= W_SD16)).sum()
    n_below = (wdf["depth_bg"] > W_SD16).sum()

    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white")
    _, ok, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=1.0, vert_exag=3.0, zorder=1)

    # Curreli zonal colourmap for winter thresholds
    cmap_w = LinearSegmentedColormap.from_list("winter_slack", WINTER_ZONE_COLOURS, N=256)
    norm_w = BoundaryNorm(WINTER_ZONE_BOUNDS, ncolors=256)

    mesh, gx, gy, surf = add_idw_surface(
        ax, wdf, value_col="depth_bg",
        easting_col="E", northing_col="N",
        dem_col="dem",
        ridge_mask_threshold=1.0,
        dem_e_arr=dem_e_arr if ok else None,
        dem_n_arr=dem_n_arr if ok else None,
        dem_data=dem_data if ok else None,
        cmap=cmap_w, norm=norm_w,
        alpha=0.72, zorder=2)
    surf = _fill_and_mask(surf, gx, gy, wdf, wdf["depth_bg"].values)

    # Threshold contour lines
    for level, col, lw, ls in [
        (W_SD15b, "#1A237E", 1.8, "--"),
        (W_FLOOD, "#1565C0", 2.0, "-"),
        (W_SD16,  "#CC0000", 1.8, "--"),
    ]:
        try:
            cs = ax.contour(gx, gy, surf, levels=[level],
                            colors=[col], linewidths=lw,
                            linestyles=ls, alpha=0.80, zorder=5)
            ax.clabel(cs, fmt=f"{level:.2f} m", fontsize=7, inline=True)
        except Exception:
            pass

    for _, row in wdf.iterrows():
        mk = "o" if row["network"] == "Reference" else "D"
        ax.scatter(row["E"], row["N"], c=CLUSTER_COLS.get(row["cluster"], "#999"),
                   s=28, marker=mk, zorder=7, linewidths=0.4, edgecolors="white")

    kml_handles = add_kml_features(ax, DATA_DIR, include_streams=False, include_scrapes=False)

    # Colourbar with Curreli zone labels — inverted so above-ground (flooded) is at top
    cb = fig.colorbar(
        mesh, ax=ax, fraction=0.02, pad=0.02, shrink=0.85,
        boundaries=WINTER_ZONE_BOUNDS,
        ticks=[W_SD15b, W_FLOOD, W_SD16],
    )
    cb.ax.invert_yaxis()
    cb.set_label("Mean winter maximum depth below ground (m)", fontsize=9)
    cb.ax.set_yticklabels([
        f"{W_SD15b:.2f} m\nSD15b winter\nmean",
        f"{W_FLOOD:.2f} m\nGround\nsurface",
        f"{W_SD16:.2f} m\nSD16 winter\nmean",
    ], fontsize=7.5)

    # Legend
    legend_patches = [
        mpatches.Patch(color=WINTER_ZONE_COLOURS[0],
                       label=f"Flooded {-W_SD15b:.2f} m or more: the SD15b winter mean (n={n_sd15b})"),
        mpatches.Patch(color=WINTER_ZONE_COLOURS[1],
                       label=f"Flooded 0–{-W_SD15b:.2f} m (n={n_flood})"),
        mpatches.Patch(color=WINTER_ZONE_COLOURS[2],
                       label=f"0–{W_SD16} m below ground: within the SD16 winter mean (n={n_sd16})"),
        mpatches.Patch(color=WINTER_ZONE_COLOURS[3],
                       label=f"Deeper than {W_SD16} m (n={n_below})"),
        Line2D([0],[0], marker="o", color="w", markerfacecolor="#999",
               markeredgecolor="grey", ms=6, label="Reference well"),
        Line2D([0],[0], marker="D", color="w", markerfacecolor="#999",
               markeredgecolor="grey", ms=6, label="Extended well"),
    ] + [Line2D([0],[0], marker="o", color="w",
                markerfacecolor=CLUSTER_COLS[c], ms=7, label=CLUSTER_SHORT[c])
         for c in sorted(CLUSTER_LABELS)]
    ax.legend(handles=legend_patches + kml_handles, fontsize=9,
              loc="upper left", framealpha=0.95, ncol=2)

    ax.set_xlabel("Easting (m, OSGB36)", fontsize=10); ax.set_ylabel("Northing (m, OSGB36)", fontsize=10)
    ax.set_title(
        "Mean Annual Winter Maximum — Depth Below Ground (m)\n"
        "Newborough Warren 2005–2026  |  Full network  |  "
        "Dune ridges masked  |  classes at the Curreli et al. (2013) community-mean winter depths",
        fontsize=10, fontweight="bold")
    ax.set_xlim(240100, 243900)
    ax.set_ylim(362100, 365900)
    plt.tight_layout()
    bump_fig_fonts(fig, 1.0)  # review 2026-07-19: all fonts +1 pt
    render_figure(fig, OUT_11B_WINTER_MAP)
    plt.close(fig)
    saved(f"{OUT_11B_WINTER_MAP.name}")


# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 3 — P_FLOOD MAP  (iterated closed form, Section 3.6.3)
# ─────────────────────────────────────────────────────────────────────────────
def plot_pflood_map(df: pd.DataFrame, dpi: int = 300) -> None:
    """
    Per-well P_flood spatial map.

    P_flood = cumulative winter rainfall (mm) required to raise the water
    table from each well's mean summer minimum to the slack-floor target
    (h_target = 0 m), using the cluster-specific horizon from October to
    historical peak month.

    Coefficient source priority:
      1. Per-well SSM coefficients (HEADLINE_LAG, from Script 03's
         03_master_data.csv) — used for all reference-network wells.
      2. Cluster-centroid SSM coefficients (from
         03_03_cluster_mechanistic_coefficients.csv) — fallback for
         extended-network wells that lack per-well fits.

    Both are Model B (D-332) and run at their own implied datum
    z = DRAINAGE_DATUM - alpha/beta_3 (implied_datum_m).

    Wells are excluded from the map if:
      - their cluster lacks an entry in CLUSTER_PEAK_MONTH,
      - neither per-well nor cluster-level coefficients are available,
      - the coefficients they would use imply a datum not below ground
        (z <= 0; counted - Model B has no drainage base there, D-332).
    """
    DIR_11B.mkdir(parents=True, exist_ok=True)

    P_clim, PET_clim = _load_climatology()
    cluster_coeffs = _load_cluster_coefficients()

    # ── Compute per-well P_flood ─────────────────────────────────────────
    pf_rows = []
    unreachable_n = 0
    skipped_cluster = 0
    skipped_beta = 0
    excluded_datum = []    # 1.25.0 (D-332): wells whose Model B datum is not below ground
    for _, row in track(df.iterrows(), lambda r: r[1]["well"], total=len(df)):
        cluster = int(row["cluster"])
        if cluster not in CLUSTER_PEAK_MONTH:
            skipped_cluster += 1
            continue

        depth_bg = row["depth_bg"]
        if np.isnan(depth_bg) or depth_bg <= 0:
            continue

        # Per-well beta from Script 03 (m/m units in the DataFrame).
        # Convert to m/mm for the P_flood closed form.
        wb1_mm = row.get("well_b1_mm", np.nan)
        wb2_mm = row.get("well_b2_mm", np.nan)
        wb3    = row.get("well_b3", np.nan)
        has_per_well = (np.isfinite(wb1_mm) and wb1_mm > 0
                        and np.isfinite(wb2_mm)
                        and np.isfinite(wb3))

        if has_per_well:
            b1 = wb1_mm / 1000.0    # m/m -> m/mm
            b2 = wb2_mm / 1000.0    # m/m -> m/mm
            if wb3 < 0:
                print(f"  [WARNING] {row.get('well', '?')}: β₃ = {wb3:.4f} is negative "
                      f"(expected positive under displacement formulation)")
            b3 = abs(wb3)            # dimensionless, ensure positive
            z  = float(row.get("well_z", np.nan))
            bound = bool(row.get("well_bound", False))
            coeff_source = "per-well"
        elif cluster in cluster_coeffs:
            cc = cluster_coeffs[cluster]
            b1 = cc["b1"]            # already m/mm from _load_cluster_coefficients
            b2 = cc["b2"]
            b3 = cc["b3"]
            z  = cc["z"]
            bound = cc["bound_binds"]
            coeff_source = "cluster"
        else:
            skipped_beta += 1
            continue

        # 1.25.0 (D-332): Model B runs at its implied datum; none below ground -> left out, counted.
        if not (np.isfinite(z) and z > 0):
            excluded_datum.append((row["well"], coeff_source, z, cluster, depth_bg))
            continue

        # SSM sign convention: h in metres, negative below surface
        h_0 = -abs(depth_bg)

        months = _horizon_months(CLUSTER_PEAK_MONTH[cluster])
        res = _p_flood_iterated(
            P_FLOOD_H_TARGET_M, h_0,
            b1, b2, b3,
            months, P_clim, PET_clim,
            drainage_datum=z,
        )

        if not np.isfinite(res["P_flood_mm"]) or res["lam"] < 0:
            unreachable_n += 1
            pflood_val   = np.nan
            lam_val      = res["lam"] if np.isfinite(res["lam"]) else np.nan
            unreachable  = True
        else:
            pflood_val   = res["P_flood_mm"]
            lam_val      = res["lam"]
            unreachable  = False

        pf_rows.append({
            "well":         row["well"],
            "E":            row["E"],
            "N":            row["N"],
            "cluster":      cluster,
            "network":      row["network"],
            "dem":          row["dem"],
            "depth_bg":     depth_bg,
            "h_0_m":        h_0,
            "coeff_source": coeff_source,
            "implied_datum_m": z,
            "beta_3_bound_binds": bound,
            "horizon_n":    res["n"],
            "alpha":        res["alpha"],
            "S_P_mm":       res["S_P"],
            "S_E_mm":       res["S_E"],
            "lambda":       lam_val,
            "pflood_mm":    pflood_val,
            "exceeds_mean": (pflood_val > res["P_clim_total"]) if not unreachable else True,
            "unreachable":  unreachable,
        })

    if not pf_rows:
        warn("No P_flood data computed")
        return

    pf = pd.DataFrame(pf_rows)
    _count_map("pflood", pf, "P_flood (11b_03)")
    n_reachable = (~pf["unreachable"]).sum()
    n_per_well = sum(1 for r in pf_rows if r["coeff_source"] == "per-well")
    n_cluster  = sum(1 for r in pf_rows if r["coeff_source"] == "cluster")
    print(f"  P_flood computed for {len(pf)} wells "
          f"({n_per_well} per-well, {n_cluster} cluster-level; "
          f"{n_reachable} reachable, {unreachable_n} unreachable; "
          f"{skipped_cluster} skipped — no peak month; "
          f"{skipped_beta} skipped — invalid beta; "
          f"{len(excluded_datum)} left out — Model B datum not below ground"
          + (": " + ", ".join(f"{w} ({src}, {zz:+.2f} m)" for w, src, zz, *_ in excluded_datum)
             if excluded_datum else "") + ")")

    # Export per-well CSV for citation in report
    pf.to_csv(OUT_11B_PFLOOD_PER_WELL, index=False)

    # 1.21.0 (emit-first): report9's counts over this per-well table, and the assumed
    # scrape benefits behind the recovery limits, written by export_table10_spreadsheet().
    _PFLOOD_REPORT.clear()
    # 1.25.0 (D-332): the forest counts are depth classes, not P_flood values, so a well left
    # out of the map for its Model B datum (ceh14) still counts in them, as it did before.
    _depth_pop = pd.concat([pf[["cluster", "depth_bg"]],
                            pd.DataFrame([{"cluster": c, "depth_bg": d} for *_x, c, d in excluded_datum],
                                         columns=["cluster", "depth_bg"])], ignore_index=True)
    _forest = _depth_pop[_depth_pop["cluster"].isin(FOREST_CIDS)]
    _fd = _forest["depth_bg"]
    _forest_lbl = "+".join(f"C{c}" for c in FOREST_CIDS)
    for _par, _val, _unit, _era, _note in (
            ("scrape_benefit_single_m", SD15b_REC - SD15b, "m", "",
             "Assumed water-table benefit of one scrape: SD15b_REC minus SD15b (config; D-201 "
             "planning assumption, not an excavation depth)"),
            ("scrape_benefit_deeper_m", SD16_REC - SD16, "m", "",
             "Assumed water-table benefit of a deeper scrape: SD16_REC minus SD16 (config; D-201 "
             "planning assumption, not an excavation depth)"),
            ("pflood_n_forest_wells_c4_c5", int(len(_forest)), "wells", _forest_lbl,
             "Number of forest-cluster wells (config FOREST_CIDS) in the per-well P_flood table "
             "(11b_03_pflood_per_well.csv), with any well left out of it for its Model B datum"),
            ("forest_wells_sd16_recoverable_n", int(((_fd >= SD16) & (_fd < SD16_REC)).sum()), "wells",
             _forest_lbl,
             "Forest-cluster wells whose mean summer minimum lies in the SD16-recoverable band "
             "(SD16 to SD16_REC below ground); per-well P_flood table"),
            ("forest_wells_beyond_recoverable_n", int((_fd >= SD16_REC).sum()), "wells", _forest_lbl,
             "Forest-cluster wells whose mean summer minimum lies at or beyond SD16_REC below "
             "ground (beyond scraping recovery); per-well P_flood table"),
            ("pflood_n_wells_mapped", int(len(pf)), "wells", "",
             "Wells on the P_flood map (the per-well P_flood table); 1.27.0, the base of pflood_n_wells_mP_gt_1"),
            ("pflood_n_wells_mP_gt_1", int(pf["exceeds_mean"].sum()), "wells", f"All (n={len(pf)})",
             "Wells whose P_flood exceeds the recharge-horizon climatological total (m_P above 1, "
             "unreachable wells included); per-well P_flood table exceeds_mean"),
            # 1.25.0 (D-332): how Model B is defined over the map's wells
            ("pflood_n_wells_model_b_excluded_datum", int(len(excluded_datum)), "wells", "",
             "Wells left out of the P_flood map: their Model B implied datum DRAINAGE_DATUM - alpha/beta_3 "
             "is not below ground"
             + (" (" + ", ".join(f"{w} {zz:+.2f} m" for w, _src, zz, *_ in excluded_datum) + ")"
                if excluded_datum else "")),
            ("pflood_n_wells_model_b_bound_binds", int(pf["beta_3_bound_binds"].astype(bool).sum()), "wells",
             f"All (n={len(pf)})",
             "Wells in the P_flood map whose Model B beta_3 sits at the lower bound MODEL_B_BETA3_MIN "
             "(kept)")):
        _PFLOOD_REPORT.append(dict(parameter=_par, value=_val, unit=_unit, well="",
                                   era=_era, note=_note))

    # Per-cluster P_flood summary (report9 Table 1.14): n, min/max/median of
    # pflood_mm over the classified network, and m_P = median / P_clim_mm (the
    # per-cluster threshold from OUT_11_PFLOOD_SUMMARY). Full precision (D-035);
    # the config renders dp/thousands.
    _pfs = pd.read_csv(OUT_11_PFLOOD_SUMMARY)
    _pclim = {int(str(c)[1:]): p for c, p in zip(_pfs["Cluster"], _pfs["P_clim_mm"])}
    # D-348: a cluster-level summary - the boundary and set-aside wells (In_Cluster_Level false in
    # 03_master_data) are left out; extended wells, which Script 02 does not classify, stay as before.
    from utils.cluster_series import in_cluster_level
    _md = pd.read_csv(INT_MASTER_DATA)
    _off = set(_md.loc[~in_cluster_level(_md), "Name_Original"].astype(str).str.strip().str.lower()
               .str.replace(" ", ""))
    _pf_lvl = pf[~pf["well"].astype(str).str.strip().str.lower().str.replace(" ", "").isin(_off)]
    _pf_summary = (_pf_lvl.groupby("cluster")["pflood_mm"]
                   .agg(n="count", pflood_min="min", pflood_max="max",
                        pflood_median="median")
                   .reset_index())
    _pf_summary["Cluster_Label"] = _pf_summary["cluster"].map(CLUSTER_LABELS)
    _pf_summary["m_P"] = _pf_summary["pflood_median"] / _pf_summary["cluster"].map(_pclim)
    _pf_summary = _pf_summary[["Cluster_Label", "n", "pflood_min", "pflood_max",
                               "pflood_median", "m_P"]]
    _pf_summary.to_csv(OUT_11B_PFLOOD_CLUSTER_SUMMARY, index=False)
    saved(f"{OUT_11B_PFLOOD_CLUSTER_SUMMARY.name}")

    # ── Figure ───────────────────────────────────────────────────────────
    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white")
    _, ok, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=1.0, vert_exag=3.0, zorder=1)

    # Colour anchored on operational thresholds:
    #   green  = reachable in average winter (P_flood < ~500 mm)
    #   yellow = marginal — needs a wet winter (500–800 mm)
    #   orange = difficult — needs exceptional winter (800–1200 mm)
    #   red    = structurally unreachable (>1200 mm)
    cmap = LinearSegmentedColormap.from_list(
        "pflood", [
            (0.00, "#1a9850"),   # 0 mm — easy (green)
            (0.25, "#91cf60"),   # ~375 mm
            (0.40, "#d9ef8b"),   # ~600 mm — still reachable
            (0.50, "#fee08b"),   # ~750 mm — marginal
            (0.65, "#fc8d59"),   # ~975 mm — difficult
            (0.80, "#d73027"),   # ~1200 mm — very difficult
            (1.00, "#67001f"),   # 1500+ mm — unreachable
        ])

    pf_reachable = pf[~pf["unreachable"]].copy()
    if len(pf_reachable) < 3:
        warn("Too few reachable wells for IDW surface; plotting markers only.")
        sc = None
        gx = gy = surf = None
    else:
        # Colourbar range: cap at 3x mean annual winter rainfall to retain
        # contrast across the reachable domain.
        vmax = min(pf_reachable["pflood_mm"].quantile(0.95), 1500)
        sc, gx, gy, surf = add_idw_surface(
            ax, pf_reachable, value_col="pflood_mm",
            easting_col="E", northing_col="N",
            dem_col="dem",
            ridge_mask_threshold=1.0,
            dem_e_arr=dem_e_arr if ok else None,
            dem_n_arr=dem_n_arr if ok else None,
            dem_data=dem_data if ok else None,
            cmap=cmap, vmin=0, vmax=vmax,
            alpha=0.72, zorder=2,
        )
        surf = _fill_and_mask(surf, gx, gy, pf_reachable,
                              pf_reachable["pflood_mm"].values)

    # Wells: filled dot in cluster colour.
    for _, row in pf.iterrows():
        mk = "o" if row["network"] == "Reference" else "D"
        ax.scatter(row["E"], row["N"],
                   c=CLUSTER_COLS.get(row["cluster"], "#999"),
                   s=28, marker=mk, zorder=9, linewidths=0.4, edgecolors="white")

    kml_handles = add_kml_features(ax, DATA_DIR, include_streams=False, include_scrapes=False)

    if sc is not None:
        cbar = fig.colorbar(sc, ax=ax, fraction=0.02, pad=0.02, shrink=0.85)
        # Reference lines: one per recharge horizon, sourced from the Script 11
        # pflood summary (not hard-coded). Each distinct (horizon, cumulative
        # P_clim) band gets a dashed line at its mean climatological winter
        # total; the horizon label is derived from the band's peak month.
        pf_sum = pd.read_csv(OUT_11_PFLOOD_SUMMARY)
        _band_style = [("#1a6faf", "Blue"), ("#d62728", "Red"),
                       ("#2ca02c", "Green"), ("#9467bd", "Purple")]
        _bands = (pf_sum
                  .groupby(["horizon_n_months", "peak_month"], sort=True)
                  .agg(P_clim_mm=("P_clim_mm", "mean"),
                       clusters=("Cluster", lambda s: sorted(set(s))))
                  .reset_index()
                  .sort_values("horizon_n_months"))
        _label_lines = ["P_flood — cumulative winter rainfall (mm)"]
        for _i, (_, _b) in enumerate(_bands.iterrows()):
            _col, _cname = _band_style[_i % len(_band_style)]
            cbar.ax.axhline(_b["P_clim_mm"], color=_col, lw=1.5, ls="--")
            _cl = "/".join(CLUSTER_SHORT[int(str(_c_)[1:])] for _c_ in _b["clusters"])   # 1.28.0: "C5" -> C3f, "C3" -> C3o (D-348)
            _hz = f"Oct–{calendar.month_abbr[int(_b['peak_month'])]}"
            _label_lines.append(
                f"{_cname} dashed: {_cl} mean "
                f"({_b['P_clim_mm']:.0f} mm, {_hz})")
        cbar.set_label("\n".join(_label_lines), fontsize=7.5)

    legend_patches = [
        mpatches.Patch(facecolor="#91cf60",
                       label="Reachable under climatological winter"),
        mpatches.Patch(facecolor="#fc8d59",
                       label="Requires wet winter (> climatology)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="#999",
               markeredgecolor="grey", ms=6, label="Reference well"),
        Line2D([0], [0], marker="D", color="w", markerfacecolor="#999",
               markeredgecolor="grey", ms=6, label="Extended well"),
    ] + [Line2D([0], [0], marker="o", color="w",
                markerfacecolor=CLUSTER_COLS[c], ms=7, label=CLUSTER_SHORT[c])
         for c in sorted(CLUSTER_LABELS)]
    ax.legend(handles=legend_patches + kml_handles, fontsize=9,
              loc="upper left", framealpha=0.95, ncol=2)

    ax.set_xlabel("Easting (m, OSGB36)", fontsize=10)
    ax.set_ylabel("Northing (m, OSGB36)", fontsize=10)
    ax.set_title(
        "P_flood — Cumulative Winter Rainfall Required to Reach Slack Floor (mm)\n"
        "Newborough Warren  |  Iterated closed-form SSM  |  "
        "Per-well & cluster-level \u03b2 \u00b7 per-well summer minimum  |  Dune ridges masked",
        fontsize=10, fontweight="bold",
    )
    ax.set_xlim(240100, 243900)
    ax.set_ylim(362100, 365900)
    plt.tight_layout()
    bump_fig_fonts(fig, 1.0)  # review 2026-07-19: all fonts +1 pt
    render_figure(fig, OUT_11B_PFLOOD_MAP)
    plt.close(fig)
    saved(f"{OUT_11B_PFLOOD_MAP.name}")
    saved(f"{OUT_11B_PFLOOD_PER_WELL.name}")


# ─────────────────────────────────────────────────────────────────────────────
# FIGURE 4 — FLOOD FREQUENCY MAP
# ─────────────────────────────────────────────────────────────────────────────
def plot_flood_frequency_map(df: pd.DataFrame, dpi: int = 300) -> None:
    """Percentage of hydrological years where winter max reached ground surface."""
    DIR_11B.mkdir(parents=True, exist_ok=True)

    maod_ref = pd.read_csv(INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    ext_raw  = pd.read_csv(INT_WELLS_EXTENDED,   index_col=0, parse_dates=True)
    elev     = pd.read_csv(INT_WELL_ELEVATIONS)

    ff_rows = []
    for _, row in df.iterrows():
        wn = _norm(row["well"])
        dem = row["dem"]

        col_ref = next((c for c in maod_ref.columns if _norm(c) == wn), None)
        if col_ref is not None:
            series = maod_ref[col_ref].dropna()
        else:
            col_ext = next((c for c in ext_raw.columns if _norm(c) == wn), None)
            if col_ext is None:
                continue
            erow = elev[elev["Name_norm"].apply(_norm) == wn]
            if erow.empty:
                continue
            ground_e = erow.iloc[0]["ground_elev_m"]
            series = ground_e + ext_raw[col_ext].dropna()

        freq = _flood_frequency(series, dem)
        if np.isnan(freq):
            continue
        ff_rows.append({
            "well": row["well"], "n_winters": len(_winter_maxima(series)),
            "E": row["E"], "N": row["N"],
            "cluster": row["cluster"], "network": row["network"],
            "dem": row["dem"],
            "freq": freq,
        })

    if not ff_rows:
        warn("No flood frequency data computed")
        return

    ff = pd.DataFrame(ff_rows)
    # 1.23.0 (D-296): per-well values and per-cluster counts behind report9 4.8.2 / Figure 44
    ff[["well", "cluster", "network", "n_winters", "freq"]].rename(columns={"freq": "flood_freq_pct"}) \
        .to_csv(OUT_11B_FLOOD_FREQ_PER_WELL, index=False)
    saved(f"{OUT_11B_FLOOD_FREQ_PER_WELL.name}")
    _FLOOD_REPORT.clear()
    _count_map("flood_freq", ff, "winter flooding-frequency (11b_04)")
    for _c, _g in ff.groupby("cluster"):
        _lbl = f"C{int(_c)}"
        _FLOOD_REPORT.append(dict(parameter="flood_freq_n_wells", value=int(len(_g)), unit="wells", well=_lbl,
                                  era="", note="wells with >= 5 winters in the flooding-frequency map"))
        _FLOOD_REPORT.append(dict(parameter="flood_freq_n_ever", value=int((_g.freq > 0).sum()), unit="wells",
                                  well=_lbl, era="", note="wells whose winter maximum reached the ground in any winter"))
        for _t in FLOOD_FREQ_CONTOUR_PCT:
            _FLOOD_REPORT.append(dict(parameter=f"flood_freq_n_ge{_t}pct", value=int((_g.freq >= _t).sum()),
                                      unit="wells", well=_lbl, era="",
                                      note=f"wells flooding in at least {_t}% of their winters"))

    fig, ax = plt.subplots(figsize=(12, 10), facecolor="white")
    _, ok, dem_e_arr, dem_n_arr, dem_data = load_dem_hillshade(
        ax, DATA_DIR, alpha=1.0, vert_exag=3.0, zorder=1)

    cmap = LinearSegmentedColormap.from_list(
        "floodfreq", [
            (0.0,  "#8c510a"),   # 0% — dry brown (never floods)
            (0.15, "#d8b365"),   # ~15% — tan
            (0.35, "#f6e8c3"),   # ~35% — pale sand
            (0.50, "#c7eae5"),   # 50% — light teal (occasionally)
            (0.65, "#5ab4ac"),   # ~65% — mid teal
            (0.80, "#01665e"),   # ~80% — dark teal
            (1.0,  "#003c30"),   # 100% — deep blue-green (always floods)
        ])
    sc, gx, gy, surf = add_idw_surface(ax, ff, value_col="freq",
                         easting_col="E", northing_col="N",
                         dem_col="dem",
                         ridge_mask_threshold=1.0,
                         dem_e_arr=dem_e_arr if ok else None,
                         dem_n_arr=dem_n_arr if ok else None,
                         dem_data=dem_data if ok else None,
                         cmap=cmap, vmin=0, vmax=100,
                         alpha=0.72, zorder=2)
    surf = _fill_and_mask(surf, gx, gy, ff, ff["freq"].values)

    for level, col, ls, lw, lbl in [
        (FLOOD_FREQ_CONTOUR_PCT[0], "white", "--", 2.0, f"{FLOOD_FREQ_CONTOUR_PCT[0]}% frequency contour"),
        (FLOOD_FREQ_CONTOUR_PCT[1], "black", "-",  2.0, f"{FLOOD_FREQ_CONTOUR_PCT[1]}% frequency contour"),
    ]:
        try:
            cs = ax.contour(gx, gy, surf, levels=[level], colors=[col],
                            linestyles=[ls], linewidths=[lw], zorder=5)
            ax.clabel(cs, fmt=f"{level}%", fontsize=7, inline=True)
        except Exception:
            pass

    for _, row in ff.iterrows():
        mk = "o" if row["network"] == "Reference" else "D"
        ax.scatter(row["E"], row["N"], c=CLUSTER_COLS.get(row["cluster"], "#999"),
                   s=28, marker=mk, zorder=7, linewidths=0.4, edgecolors="white")

    kml_handles = add_kml_features(ax, DATA_DIR, include_streams=False, include_scrapes=False)

    cbar = fig.colorbar(sc, ax=ax, fraction=0.02, pad=0.02, shrink=0.85)
    cbar.set_label("Winter flooding frequency (%)\nYears water table reached ground surface",
                   fontsize=8)

    legend_patches = [
        mpatches.Patch(facecolor="#8c510a", label="Never floods (0%)"),
        mpatches.Patch(facecolor="#c7eae5", edgecolor="#aaa", label="Occasionally floods (~50%)"),
        mpatches.Patch(facecolor="#003c30", label="Frequently floods (>75%)"),
        Line2D([0],[0], color="white", lw=2.0, ls="--", label=f"{FLOOD_FREQ_CONTOUR_PCT[0]}% frequency contour"),
        Line2D([0],[0], color="black", lw=2.0, ls="-", label=f"{FLOOD_FREQ_CONTOUR_PCT[1]}% frequency contour"),
        Line2D([0],[0], marker="o", color="w", markerfacecolor="#999",
               markeredgecolor="grey", ms=6, label="Reference well"),
        Line2D([0],[0], marker="D", color="w", markerfacecolor="#999",
               markeredgecolor="grey", ms=6, label="Extended well"),
    ] + [Line2D([0],[0], marker="o", color="w",
                markerfacecolor=CLUSTER_COLS[c], ms=7, label=CLUSTER_SHORT[c])
         for c in sorted(CLUSTER_LABELS)]
    ax.legend(handles=legend_patches + kml_handles, fontsize=9,
              loc="upper left", framealpha=0.95, ncol=2)

    ax.set_xlabel("Easting (m, OSGB36)", fontsize=10); ax.set_ylabel("Northing (m, OSGB36)", fontsize=10)
    ax.set_title(
        "Winter Flooding Frequency (%) — Newborough Warren 2005–2026\n"
        "Years water table reached ground surface  |  Full network  |  "
        "Dune ridges masked",
        fontsize=10, fontweight="bold")
    ax.set_xlim(240100, 243900)
    ax.set_ylim(362100, 365900)
    plt.tight_layout()
    bump_fig_fonts(fig, 1.0)  # review 2026-07-19: all fonts +1 pt
    render_figure(fig, OUT_11B_FLOOD_FREQ)
    plt.close(fig)
    saved(f"{OUT_11B_FLOOD_FREQ.name}")


# ─────────────────────────────────────────────────────────────────────────────
# TABLE 10 EXPORT — spreadsheet-ready collapsed-form P_flood equations
# ─────────────────────────────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────────────────────
# THRESHOLD-SOURCE SENSITIVITY — Curreli (2013) vs Dune Managers Handbook v2 (D-242)
# ─────────────────────────────────────────────────────────────────────────────
def _summer_zone(d: float, sd15b: float, sd16: float) -> str:
    """Summer zone of a mean summer minimum depth below ground (the map's < / >= edges)."""
    if d < sd15b:
        return "above SD15b"
    if d < sd16:
        return "between SD15b and SD16"
    return "at or below SD16"


def _winter_zone(d: float, w15: float, w16: float) -> str:
    """Winter zone of a mean winter maximum depth below ground (the winter map's edges)."""
    if d <= w15:
        return "SD15b winter met"
    if d <= W_FLOOD:
        return "flooded, short of SD15b"
    if d <= w16:
        return "SD16 winter met"
    return "below SD16 winter"


def export_threshold_source_sensitivity(df: pd.DataFrame) -> None:
    """
    Zone counts under Curreli et al. (2013) (the primary source, the map's zones)
    and under the Sand Dune Managers Handbook v2 values (config.HB_*), side by side.

    Summer: the mean summer minimum (df.depth_bg, as on the summer map) against
    SD15b / SD16 - three zones; the recovery limits are Curreli-based project
    assumptions (D-201) and are not part of the comparison. Winter: the mean
    winter maximum (as on the winter map, captured in _WINTER_DEPTHS) against the
    SD15b / SD16 winter levels and the ground surface - the map's four zones.
    One row per (season, network, zone); wells changing zone are named on the
    rows of the zone they leave and the zone they enter.

    Writes OUT_11B_THRESHOLD_SOURCE_SENS; report numbers go to _SOURCE_REPORT.
    """
    DIR_11B.mkdir(parents=True, exist_ok=True)
    _SOURCE_REPORT.clear()
    summer = df[["well", "network", "depth_bg"]].copy()
    winter = pd.DataFrame(_WINTER_DEPTHS)
    if winter.empty:
        warn("winter depths not captured (winter map not run) - winter rows omitted")
        winter = pd.DataFrame(columns=["well", "network", "depth_bg"])
    seasons = (
        ("summer", summer, "mean summer minimum (Aug-Sep), depth below ground",
         lambda d: _summer_zone(d, SD15b, SD16), lambda d: _summer_zone(d, HB_SD15b_MIN, HB_SD16_MIN),
         ("above SD15b", "between SD15b and SD16", "at or below SD16"),
         f"SD15b {SD15b} m, SD16 {SD16} m", f"SD15b {HB_SD15b_MIN} m, SD16 {HB_SD16_MIN} m"),
        ("winter", winter[["well", "network", "depth_bg"]], "mean winter maximum, depth below ground",
         lambda d: _winter_zone(d, SD15b_WINTER, SD16_WINTER),
         lambda d: _winter_zone(d, HB_SD15b_WINTER, HB_SD16_WINTER),
         ("SD15b winter met", "flooded, short of SD15b", "SD16 winter met", "below SD16 winter"),
         f"SD15b {SD15b_WINTER} m, SD16 {SD16_WINTER} m",
         f"SD15b {HB_SD15b_WINTER} m, SD16 {HB_SD16_WINTER} m"),
    )
    rows = []
    for season, sdf, quantity, zc, zh, zones, lev_c, lev_h in seasons:
        sdf = sdf.dropna(subset=["depth_bg"]).copy()
        sdf["zone_curreli"] = sdf["depth_bg"].map(zc)
        sdf["zone_handbook"] = sdf["depth_bg"].map(zh)
        for net, sub in (("All", sdf), ("Reference", sdf[sdf["network"] == "Reference"])):
            moved = sub[sub["zone_curreli"] != sub["zone_handbook"]]
            era = f"{season}; {net} (n={len(sub)})"
            for zone in zones:
                out_w = moved[moved["zone_curreli"] == zone]
                in_w = moved[moved["zone_handbook"] == zone]
                n_c = int((sub["zone_curreli"] == zone).sum())
                n_h = int((sub["zone_handbook"] == zone).sum())
                rows.append(dict(
                    season=season, network=net, n_wells_network=len(sub), zone=zone,
                    n_wells_curreli=n_c, n_wells_handbook=n_h, n_change=n_h - n_c,
                    wells_changing_zone="; ".join(
                        [f"{w} (to {z})" for w, z in zip(out_w["well"], out_w["zone_handbook"])]
                        + [f"{w} (from {z})" for w, z in zip(in_w["well"], in_w["zone_curreli"])]),
                    quantity=quantity, levels_curreli_m=lev_c, levels_handbook_m=lev_h))
                for src, cnt in (("Curreli et al. (2013)", n_c), ("handbook v2", n_h)):
                    _SOURCE_REPORT.append(dict(
                        parameter="threshold_source_zone_count", value=cnt, unit="wells",
                        well=zone, era=f"{era}; {src}",
                        note=f"{quantity}; levels {lev_c if src.startswith('Curreli') else lev_h}"
                             " (positive = below ground); Script 11b threshold-source sensitivity (D-242)"))
            _SOURCE_REPORT.append(dict(
                parameter="threshold_source_n_wells_changing_zone", value=int(len(moved)),
                unit="wells", well=", ".join(moved["well"]), era=era,
                note=f"wells whose {season} zone differs between Curreli et al. (2013) and "
                     f"{HB_SOURCE}; Script 11b threshold-source sensitivity (D-242)"))
    out = pd.DataFrame(rows)
    out["source_handbook"] = HB_SOURCE
    out.to_csv(OUT_11B_THRESHOLD_SOURCE_SENS, index=False)
    saved(f"{OUT_11B_THRESHOLD_SOURCE_SENS.name}")
    for _, r in out[out["network"] == "Reference"].iterrows():
        info(f"  {r['season']:<6s} {r['zone']:<24s} Curreli {r['n_wells_curreli']:>3d}  "
             f"handbook {r['n_wells_handbook']:>3d}  {r['wells_changing_zone']}")


def export_table10_spreadsheet() -> None:
    """
    Re-export the collapsed-form P_flood equations from Script 11's full
    threshold CSV as a compact report-ready table. The full CSV contains
    20+ columns of derivation detail; Table 10 in the report shows only
    the cluster, horizon, linear-form expression, climatological rainfall
    total, and spreadsheet cell formula.

    Reads:  OUT_11_TABLE8_THRESHOLDS  (11_forecast_pflood_threshold_equations.csv)
    Writes: OUT_11B_TABLE10           (11b_05_table10_pflood_spreadsheet.csv)

    Relies on slope_A, intercept_B, spreadsheet_formula, P_clim_total_mm,
    horizon_months, peak_month columns written by Script 11 Section 3.
    """
    DIR_11B.mkdir(parents=True, exist_ok=True)

    if not OUT_11_TABLE8_THRESHOLDS.exists():
        warn(f"Script 11 output not found at {OUT_11_TABLE8_THRESHOLDS}; cannot generate Table 10. Run Script 11 first.")
        return

    full = pd.read_csv(OUT_11_TABLE8_THRESHOLDS)

    required = {"Cluster", "Label", "slope_A", "intercept_B",
                "spreadsheet_formula", "P_clim_total_mm",
                "horizon_months", "peak_month"}
    missing = required - set(full.columns)
    if missing:
        warn(f"Script 11 output is missing expected columns: {missing}. Run the updated Script 11 to regenerate the full CSV.")
        return

    MONTH_ABBREV = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]

    rows = []
    for _, r in full.iterrows():
        peak_abbrev = MONTH_ABBREV[int(r["peak_month"]) - 1]
        horizon_str = f"Oct\u2013{peak_abbrev} ({int(r['horizon_months'])} mo)"
        pflood_expr = f"{r['slope_A']:.2f}\u00b7d + {r['intercept_B']:.2f}"
        rows.append({
            "Cluster":              r["Cluster"],
            "Label":                r["Label"],
            "Horizon":              horizon_str,
            "P_flood_equation":     pflood_expr,
            "Sum_P_clim_mm":        round(float(r["P_clim_total_mm"]), 0),
            "Spreadsheet_formula":  r["spreadsheet_formula"],
        })

    table10 = pd.DataFrame(rows)
    table10.to_csv(OUT_11B_TABLE10, index=False)

    saved(f"{OUT_11B_TABLE10.name}")
    print("\n  Table 10 contents (spreadsheet-ready, report paste-in):")
    for _, r in table10.iterrows():
        print(f"    {r['Cluster']:6s}  {r['Horizon']:18s}  "
              f"P_flood = {r['P_flood_equation']:28s}  "
              f"\u03a3P\u0304\u1d62 = {r['Sum_P_clim_mm']:.0f} mm")

    # T-91: bind the per-cluster recharge-horizon climatological rainfall
    # total to a committed report number (unrounded -- full.P_clim_total_mm,
    # already in memory above, before Table 10's display rounding to 0 dp).
    rn = ReportNumbers()
    for _, r in full.iterrows():
        peak_abbrev = MONTH_ABBREV[int(r["peak_month"]) - 1]
        horizon_str = f"Oct-{peak_abbrev}"
        rn.add("pflood_recharge_horizon_P_clim_total_mm",
               float(r["P_clim_total_mm"]), unit="mm",
               well=str(r["Cluster"]),
               era=f"{horizon_str} ({int(r['horizon_months'])} mo)",
               note="Climatological rainfall total over the cluster-specific "
                    "P_flood recharge horizon (Table 10 Sum_P_clim_mm, "
                    "unrounded); source outputs/11_forecast_pflood_threshold_"
                    "equations.csv (P_clim_total_mm)")
    # T-96 (batch 2): the deficit persistence alpha^n (report8 SS3.6.3), from
    # the same threshold-equations rows, unrounded.
    for _, r in full.iterrows():
        peak_abbrev = MONTH_ABBREV[int(r["peak_month"]) - 1]
        _n = int(r["horizon_months"])
        rn.add("pflood_deficit_persistence", float(r["alpha"]) ** _n, unit="",
               well=str(r["Cluster"]),
               era=f"Oct-{peak_abbrev} ({_n} mo)",
               note=f"rho^n: share of the starting deficit h_0 surviving the {_n}-month "
                    "P_flood recharge horizon (rho = 1 - beta_3, Model B; column alpha); source "
                    "outputs/11_forecast_pflood_threshold_equations.csv (alpha, horizon_months)")
    # 1.18.0: report8 SS3.6.3's worked example, from the committed linear form
    # P_flood = slope_A * h_0 + intercept_B (mm) at the configured cluster and
    # starting depth; m_P is that depth divided by the horizon's climatological total.
    _ex = full[full["Cluster"].astype(str) == PFLOOD_EXAMPLE_CLUSTER]
    if len(_ex) == 1:
        _r0 = _ex.iloc[0]
        _p_ex = float(_r0["slope_A"]) * PFLOOD_EXAMPLE_H0_M + float(_r0["intercept_B"])
        _era = f"h_0 = {PFLOOD_EXAMPLE_H0_M:g} m"
        _horizon = f"Oct-{MONTH_ABBREV[int(_r0['peak_month']) - 1]} ({int(_r0['horizon_months'])} mo)"
        rn.add("pflood_example_mm", _p_ex, unit="mm", well=PFLOOD_EXAMPLE_CLUSTER, era=_era,
               note=f"P_flood for a {PFLOOD_EXAMPLE_CLUSTER} well with a September minimum "
                    f"{PFLOOD_EXAMPLE_H0_M:g} m below ground: slope_A * h_0 + intercept_B over the "
                    f"{_horizon} horizon (report8 SS3.6.3 worked example); source "
                    "outputs/11_forecast_pflood_threshold_equations.csv")
        rn.add("pflood_example_mP", _p_ex / float(_r0["P_clim_total_mm"]), unit="", well=PFLOOD_EXAMPLE_CLUSTER,
               era=_era,
               note=f"m_P = pflood_example_mm / P_clim_total_mm ({_horizon}); the rainfall multiplier of "
                    "the same worked example (report8 SS3.6.3)")
    else:
        warn(f"P_flood worked example not emitted: {len(_ex)} threshold row(s) for {PFLOOD_EXAMPLE_CLUSTER}")
    # 1.22.0: report9 SS4.7's worked example - two clusters at one depth (config.PFLOOD_EXAMPLE2_*):
    # P_flood and m_P for each, and the first minus the second.
    _ex2 = {}
    for _c in PFLOOD_EXAMPLE2_CLUSTERS:
        _rr = full[full["Cluster"].astype(str) == _c]
        if len(_rr) != 1:
            warn(f"report9 P_flood example not emitted for {_c}: {len(_rr)} threshold row(s)")
            continue
        _r2 = _rr.iloc[0]
        _p2 = float(_r2["slope_A"]) * PFLOOD_EXAMPLE2_H0_M + float(_r2["intercept_B"])
        _ex2[_c] = _p2
        _era2 = f"h_0 = {PFLOOD_EXAMPLE2_H0_M:g} m"
        rn.add("pflood_example2_mm", _p2, unit="mm", well=_c, era=_era2,
               note=f"P_flood for a {_c} well with a mean summer minimum {PFLOOD_EXAMPLE2_H0_M:g} m below "
                    "ground: slope_A * h_0 + intercept_B (report9 SS4.7 worked example); source "
                    "outputs/11_forecast_pflood_threshold_equations.csv")
        rn.add("pflood_example2_mP", _p2 / float(_r2["P_clim_total_mm"]), unit="", well=_c, era=_era2,
               note="m_P = pflood_example2_mm / P_clim_total_mm for the same cluster (report9 SS4.7)")
    if len(_ex2) == len(PFLOOD_EXAMPLE2_CLUSTERS) == 2:
        _a, _b = PFLOOD_EXAMPLE2_CLUSTERS
        rn.add("pflood_example2_difference_mm", _ex2[_a] - _ex2[_b], unit="mm",
               era=f"h_0 = {PFLOOD_EXAMPLE2_H0_M:g} m",
               note=f"P_flood of {_a} minus {_b} at the same depth (report9 SS4.7); its split between slope_A and "
                    "intercept_B is in 11_forecast_pflood_summary.csv")
    # 1.21.0 (emit-first, on behalf of Script 11, which has no report-numbers writer): the wettest
    # complete recharge season on record over the longest cluster horizon (Oct to its peak month),
    # against that horizon's climatological total and against the MP_MARGINAL_MAX demand.
    _lr = full.loc[full["horizon_months"].astype(int).idxmax()]
    _hm = [int(m) for m in str(_lr["months_in_horizon"]).split(",")]
    _clim = pd.read_csv(INT_CLIMATE, parse_dates=["Date"])
    _clim = _clim[_clim["Date"].dt.month.isin(_hm)].copy()
    _clim["hy"] = _clim["Date"].dt.year + (_clim["Date"].dt.month >= _hm[0]).astype(int)
    _seas = _clim.groupby("hy")["P_m"].agg(["sum", "size"])
    _seas = _seas[_seas["size"] == len(_hm)]["sum"] * 1000.0      # m -> mm
    _wet_hy = int(_seas.idxmax())
    _wet_mm = float(_seas.max())
    _pc_lr = float(_lr["P_clim_total_mm"])
    _hz = f"Oct-{MONTH_ABBREV[int(_lr['peak_month']) - 1]} ({len(_hm)} mo)"
    _hy_era = f"{_hz}; hydrological year {_wet_hy}"
    rn.add("wettest_oct_feb_mm", _wet_mm, unit="mm", era=_hy_era,
           note=f"Wettest complete {_hz} rainfall total on record (RAF Valley, 01_climate.csv P_m), "
                "the longest cluster recharge horizon; seasons labelled by their closing year")
    rn.add("wettest_oct_feb_over_climatology", _wet_mm / _pc_lr, unit="", era=_hy_era,
           note=f"Wettest {_hz} total divided by that horizon's climatological total "
                f"(P_clim_total_mm, cluster {_lr['Cluster']}): the record season's m_P")
    rn.add("wettest_oct_feb_pct_of_mP25_demand", 100.0 * _wet_mm / (MP_MARGINAL_MAX * _pc_lr), unit="%",
           era=_hy_era,
           note=f"Wettest {_hz} total as a percentage of the rainfall demand at m_P = MP_MARGINAL_MAX "
                "(MP_MARGINAL_MAX x P_clim_total_mm), the threshold of the unreachable class")
    for _r in _ZONE_REPORT + _SOURCE_REPORT + _PFLOOD_REPORT + _FLOOD_REPORT + _MAP_COUNTS:
        rn.add(_r["parameter"], _r["value"], unit=_r["unit"], well=_r["well"],
               era=_r["era"], note=_r["note"])
    rn.save(OUT_11B_REPORT_NUMBERS)
    saved(f"{OUT_11B_REPORT_NUMBERS.name}")


# ─────────────────────────────────────────────────────────────────────────────
# FORECASTER HTML BUILD
# ─────────────────────────────────────────────────────────────────────────────
def _raf_valley_winter_mean(fallback: float = 521.0) -> float:
    """
    Fetch the Met Office RAF Valley monthly record at build time and compute
    the mean Oct-Mar winter total over complete hydrological years 2006-2025
    (i.e., winters starting Oct 2005 through Oct 2024). This is the
    authoritative climatology the report cites as ~521 mm.

    If the fetch fails (offline build, Met Office unreachable, format
    change), fall back to the supplied value and emit a warning. The
    forecaster itself does its own live fetch at page load, so a missing
    climatology constant at build time is not fatal for the tool.
    """
    import urllib.request, urllib.error
    url = "https://www.metoffice.gov.uk/pub/data/weather/uk/climate/stationdata/valleydata.txt"
    try:
        with urllib.request.urlopen(url, timeout=15) as resp:
            text = resp.read().decode("utf-8", errors="replace")
    except (urllib.error.URLError, TimeoutError) as e:
        print(f"  [INFO] Met Office fetch failed ({e}); using report-cited "
              f"climatology {fallback} mm as fallback.")
        return fallback

    # Parse: each data line is "yyyy mm tmax tmin af rain sun"
    totals = {}   # hy -> list of monthly mm
    for line in text.splitlines():
        parts = line.strip().split()
        if len(parts) < 6:
            continue
        try:
            yr, mo = int(parts[0]), int(parts[1])
        except ValueError:
            continue
        if not (1900 <= yr <= 2100 and 1 <= mo <= 12):
            continue
        rain_tok = parts[5]
        if rain_tok == "---":
            continue
        try:
            rain = float(rain_tok.replace("*", "").replace("#", ""))
        except ValueError:
            continue
        if mo in (10, 11, 12, 1, 2, 3):
            hy = yr + 1 if mo >= 10 else yr
            totals.setdefault(hy, []).append(rain)

    complete = [sum(v) for hy, v in totals.items()
                if 2006 <= hy <= 2025 and len(v) == 6]
    if not complete:
        print(f"  [INFO] Met Office data parsed but no complete winters found; "
              f"using fallback {fallback} mm.")
        return fallback
    mean_mm = sum(complete) / len(complete)
    print(f"  Met Office RAF Valley Oct-Mar mean: {mean_mm:.0f} mm "
          f"(n={len(complete)} complete winters, 2006-2025)")
    return float(mean_mm)


# ─────────────────────────────────────────────────────────────────────────────
# THE WET-AREA MODEL FEED (D-178, T-36/T-37)
# ─────────────────────────────────────────────────────────────────────────────
WET_AREA_SCHEMA = "nw-wet-area-1"
WET_AREA_URL = "../../living/wet_area_model.json"   # relative to outputs/11b_spatial_thresholds/


def _warren_outline() -> list | None:
    """data/geo/warren.kml as OSGB rings, for the forecaster to draw around the
    ground the Sentinel cells cover.

    Why it is worth the bytes. The cell layer is drawn inside a rectangular grid
    window with a margin, so a cell that is absent looks exactly like a cell that
    is dry. It is neither: outside `warren.kml` nothing was measured at all —
    D-159 excludes the forest and leaves the warren as the study area — and the
    hectares the panel quotes are hectares of warren, not of the site. Without the
    boundary on screen the honest reading is not available to the reader.

    Read here rather than carried in living/wet_area_model.json because the feed
    is written by a tool that must run on a host with no geopandas; 11b already
    reads this KML's neighbours for the base layer.
    """
    kml_path = data_geo("warren.kml")
    if not kml_path.exists():
        note("No data/geo/warren.kml; the forecaster's cell layer will carry no boundary")
        return None
    try:
        gdf = _safe_read_kml(kml_path)
        if gdf is None or gdf.empty:
            return None
        gdf.set_crs(epsg=4326, inplace=True, allow_override=True)
        gdf = gdf.to_crs("EPSG:27700")
        rings = []
        for geom in gdf.geometry:
            if geom is None:
                continue
            for coords in _extract_coords(geom):
                rings.append([[round(c[0], 1), round(c[1], 1)] for c in coords])
        return rings or None
    except Exception as exc:                                  # noqa: BLE001
        warn(f"warren.kml unreadable ({type(exc).__name__}); cell layer drawn without a boundary")
        return None


def _load_wet_area_model() -> dict | None:
    """The wet-area model's PARAMETERS for the forecaster bundle, or None.

    What is baked in and what is not. The curves, the fitted range, the grid and
    the provenance are ~1 kB and are baked into forecaster.html, so the panel's
    numbers are reproducible from the rendered page alone and do not depend on a
    fetch. The two per-cell arrays are ~250 kB of base64 each; baking them would
    add half a megabyte to a page that already carries a 2 MB hillshade, and
    would freeze the cell layer at pipeline-run time. They stay in the living
    feed and the page fetches them lazily when the layer is first switched on
    (D-063: living/ is a separate lane; D-096: the feed is read live, not baked).

    The baked `source_hash` is what lets the page notice that the feed it fetched
    is no longer the model whose curves it is drawing.

    Absent, unreadable or wrong-schema all return None, and the page then hides
    the panel and logs the reason — the feed is written by a private-store tool
    (tools/sentinel_wet_floor.py --emit-feed) that is not part of run_analysis.py,
    so a clone that has never run it is a normal state, not a fault.
    """
    if not LIVING_WET_AREA_MODEL.exists():
        note(f"No {LIVING_WET_AREA_MODEL.name} in living/; forecaster wet-area panel omitted "
             f"(run: python3 tools/sentinel_wet_floor.py --emit-feed)")
        return None
    try:
        feed = json.loads(LIVING_WET_AREA_MODEL.read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        warn(f"{LIVING_WET_AREA_MODEL.name} unreadable ({type(ex).__name__}); panel omitted")
        return None
    if feed.get("schema") != WET_AREA_SCHEMA:
        warn(f"{LIVING_WET_AREA_MODEL.name} schema {feed.get('schema')!r} is not "
             f"{WET_AREA_SCHEMA!r}; panel omitted")
        return None
    curves = feed.get("curves") or {}
    missing = [c for c in ("open_water", "wet_floor") if c not in curves]
    if missing:
        warn(f"{LIVING_WET_AREA_MODEL.name} has no curve for {', '.join(missing)}; panel omitted")
        return None
    cells = feed.get("cells") or {}
    out = {k: feed[k] for k in ("schema", "decision", "source", "source_hash",
                               "source_cells_hash", "generated", "level_definition",
                               "area_definition", "curve_form", "curves", "fitted_range_m",
                               "classes", "grid", "colours", "caveat") if k in feed}
    # Everything about the cells EXCEPT the two arrays: the page needs the
    # encoding contract to decode what it fetches, not the payload.
    # The three big arrays stay out of the page: two switching-level arrays at
    # ~250 kB each and, since the feed's 1.10.0, the packed floor mask at ~22 kB.
    _ARRAYS = ("open_water", "wet_floor", "floor")
    out["cells_meta"] = {k: v for k, v in cells.items() if k not in _ARRAYS}
    out["cells_url"] = WET_AREA_URL
    out["mask_outline"] = _warren_outline()
    step(f"wet-area model: {curves['open_water']['a']:.1f}·exp({curves['open_water']['b']:.2f}·h) / "
         f"{curves['wet_floor']['a']:.1f}·exp({curves['wet_floor']['b']:.2f}·h) ha, "
         f"n {curves['open_water'].get('n')}, source {feed.get('source_hash')}")
    return out


def _build_forecaster_data_bundle() -> dict:
    """
    Assemble the runtime data bundle for the interactive forecaster from
    pipeline CSVs. This is the single source of truth for the forecaster —
    if the pipeline is re-run, the forecaster updates with it.

    Returns a dict matching the structure the forecaster template expects:
      {
        cluster_coeffs: {C1..C5: {label, b1, b2, b3, peak_month,
                                   slope_A, intercept_B, P_clim_total_mm,
                                   horizon_months}},
        block_tf: {Lake_Edge|Eastern_Block|Western_Block|Forest|Coastal_Forest:
                   {winter: {...}, summer: {...}}},
        P_clim: {1..12: mm},
        wells: [{name, display_name, E, N, ground_elev, cluster,
                 nearest_cluster_only, default_h_prev, default_h_max}],
      }

    Cluster scope (k=5 partition):
      All five clusters are included. The old k=6 partition had two
      small-n groups (old k=6 C5 Coastal n=1, old C6 Lake n=1) that were
      dropped at the partition step; they do not correspond to any
      current cluster ID.

    The nearest_cluster_only flag marks wells whose cluster assignment is a
    pattern-match nearest-type only — they sit outside the SSM operational
    domain (tidal/boundary/upstream-excluded) but are still included with
    their best-matching cluster's coefficients. The UI should communicate
    this to the user.

    Block schema change:
      Under k=5 each cluster is its own block (one-to-one), so block_tf
      now has 5 keys instead of the previous 3 (Eastern/Western/Forest).
      The forecaster_template.html iterates with Object.entries so the
      schema move is transparent to the JS.
    """
    bundle = {}

    # ── Cluster coefficients (Script 03) merged with collapsed P_flood (Script 11) ──
    cc = pd.read_csv(INT_CLUSTER_MECHANISTIC)
    pf = pd.read_csv(OUT_11_TABLE8_THRESHOLDS)
    # Script 11 writes 'C1'-style strings in the Cluster column; keep that as
    # the bundle key convention since the forecaster template indexes
    # DATA.cluster_coeffs by 'C1' / 'C2' / ... etc.
    pf_by_cluster = {r["Cluster"]: r for _, r in pf.iterrows()}

    # String-keyed labels from utils.config (k=5 partition).
    cluster_labels = {f"C{cid}": label for cid, label in CLUSTER_LABELS.items()}

    cluster_coeffs = {}
    for _, r in cc.iterrows():
        # Script 03 writes the Cluster column as integer; coerce to 'C{n}' so
        # the bundle key style matches Script 11's. _coerce_cluster_int
        # handles both int and 'C1'-string inputs defensively.
        cid_int = _coerce_cluster_int(r["Cluster"])
        if cid_int is None:
            continue
        c = f"C{cid_int}"
        if c not in cluster_labels:
            continue   # skip any cluster outside the canonical k=5 set
        pfr = pf_by_cluster.get(c)
        if pfr is None:
            warn(f"No P_flood entry for {c}; skipping.")
            continue
        b3_fc = float(r["beta_3_drainage"])
        if b3_fc < 0:
            warn(f"{c}: β₃ = {b3_fc:.4f} is negative (expected positive under displacement formulation)")
        cluster_coeffs[c] = {
            "label":             cluster_labels[c],
            "b1":                float(r["beta_1_recharge"]) / 1000.0,
            "b2":                float(r["beta_2_atmospheric_draw"]) / 1000.0,
            "b3":                abs(b3_fc),
            # 1.25.0 (D-332): Model B. The page's recurrence must use this cluster's
            # implied datum z = DRAINAGE_DATUM - alpha/b3 in place of drainage_datum
            # (b3*(z + h) = b3*(D + h) - alpha). slope_A / intercept_B are already at z.
            "alpha":             float(r["alpha"]),
            "implied_datum_m":   float(r["implied_datum_m"]),
            "peak_month":        int(pfr["peak_month"]),
            "slope_A":           float(pfr["slope_A"]),
            "intercept_B":       float(pfr["intercept_B"]),
            "P_clim_total_mm":   float(pfr["P_clim_total_mm"]),
            "horizon_months":    int(pfr["horizon_months"]),
        }
    bundle["cluster_coeffs"] = cluster_coeffs

    # ── Block transfer functions (Script 11 Tables 6 & 7) ──
    t6 = pd.read_csv(OUT_11_TABLE6_WINTER)   # peak flood
    t7 = pd.read_csv(OUT_11_TABLE7_SUMMER)   # summer drought

    # Under the k=5 partition each cluster is its own block (no macro-
    # aggregation). The block names below mirror BLOCK_MAP in Script 03 and
    # the column names in 03_regional_averages.csv.
    block_clusters = {
        "Lake_Edge":      ["C1"],
        "Eastern_Block":  ["C2"],
        "Western_Block":  ["C3"],
        "Forest":         ["C4"],
        "Coastal_Forest": ["C5"],   # D-348: group 5, C3f (Western Dune, forest); Script 03's block name
    }
    # CSV "Block" column matches the dict key directly under k=5.
    csv_block_names = {block: block for block in block_clusters}

    block_tf = {}
    for block, cs in block_clusters.items():
        csv_name = csv_block_names[block]
        w = t6[t6["Block"] == csv_name]
        s = t7[t7["Block"] == csv_name]
        if w.empty or s.empty:
            warn(f"Transfer-function row missing for block {block}; skipping.")
            continue
        wr, sr = w.iloc[0], s.iloc[0]
        block_tf[block] = {
            "winter": {
                "b1":       float(wr["a_P_winter"]),
                "b2":       float(wr["a_h_min"]),
                "c":        float(wr["intercept"]),
                "r2":       float(wr["R2"]),
                "clusters": cs,
            },
            "summer": {
                "b1":       float(sr["a_P_summer"]),
                "b2":       float(sr["a_h_max_winter"]),
                "c":        float(sr["intercept"]),
                "r2":       float(sr["R2"]),
                "clusters": cs,
            },
        }
    bundle["block_tf"] = block_tf

    # ── Climatology: monthly P from 03_regional_averages.csv, 2005–2026 baseline ──
    ra = pd.read_csv(INT_REGIONAL_AVERAGES, parse_dates=["Date"]).set_index("Date")
    P_clim = ra.groupby(ra.index.month)["P_mm"].mean()
    PET_clim = ra.groupby(ra.index.month)["PET_mm"].mean()
    # Serialize keyed by string month (JSON-friendly; JS reads DATA.P_clim[m] with number key)
    bundle["P_clim"] = {int(m): float(v) for m, v in P_clim.items()}
    bundle["PET_clim"] = {int(m): float(v) for m, v in PET_clim.items()}

    # Authoritative Oct-Mar winter climatology: fetched from the Met Office
    # RAF Valley monthly record at build time. The climatology in
    # 03_regional_averages.csv has gaps where groundwater data is missing
    # which biases any rainfall average computed from it downwards. The
    # Met Office file has no such gaps for 2005-2026.
    bundle["winter_climatology_mm"] = _raf_valley_winter_mean(fallback=521.0)

    # The displacement reference depth of the monthly recurrence
    #   h(t) = (1-b3)*h(t-1) + b1*lambda*P_clim(t) - b2*PET_clim(t) - b3*D
    # (model_utils.pflood_lambda, Section 3.6.3). The page now runs that
    # recurrence forward for the wet-area panel, so D has to travel with the
    # coefficients rather than being a constant only Python knows.
    # 1.25.0 (D-332): the coefficients are Model B, which is this recurrence at each
    # cluster's cluster_coeffs[c]["implied_datum_m"], not at DRAINAGE_DATUM. The
    # project datum stays in the bundle for a template that has not yet switched.
    bundle["drainage_datum"] = float(DRAINAGE_DATUM)

    # ── The wet-area model (D-178): curves + provenance, cells fetched live ──
    wa = _load_wet_area_model()
    if wa is not None:
        bundle["wet_area"] = wa

    # ── Well list: merge locations, elevations, cluster assignments, summer/winter defaults ──
    locs  = pd.read_csv(INT_LOCATIONS)
    elev  = pd.read_csv(INT_WELL_ELEVATIONS)
    md    = pd.read_csv(INT_MASTER_DATA)         # reference cluster assignments
    site  = pd.read_csv(INT_PEAR_AUDIT_SITEWIDE) # extended cluster assignments

    # Build cluster defaults for the reading input pre-fill, plus the
    # full 12-month centroid climatology so the forecaster's well-details
    # panel can show "this month's typical depth" for each well's cluster.
    cluster_default_h_prev = {}
    cluster_default_h_max  = {}
    # default_h_prev    = cluster mean month-of-minimum head (most negative monthly mean)
    # default_h_max     = cluster mean month-of-maximum head
    # monthly_clim      = full 12-month centroid hydrograph (mean depth per calendar month)
    # trough_month      = calendar month of the centroid minimum (used by the
    #                     forecaster to show a timing note when the current
    #                     month is before the cluster's summer minimum)
    for c in cluster_coeffs:
        if c in ra.columns:
            monthly = ra.groupby(ra.index.month)[c].mean()
            cluster_default_h_prev[c] = float(monthly.min())
            cluster_default_h_max[c]  = float(monthly.max())
            cluster_coeffs[c]["monthly_clim"] = {int(m): float(v) for m, v in monthly.items()}
            cluster_coeffs[c]["trough_month"] = int(monthly.idxmin())

    # Reference-network wells — cluster comes from INT_MASTER_DATA
    ref_clusters = {
        _norm(r["Name_Original"]): f"C{int(r['Cluster'])}"
        for _, r in md.iterrows()
    }
    # Extended-network wells — cluster comes from sitewide audit
    ext_clusters = {
        _norm(r["Well_Normalised"]): f"C{int(r['Best_Match_Cluster'])}"
        for _, r in site[site["Network"] == "Extended"].iterrows()
    }

    # Locations + elevations by normalised well name
    loc_by_norm = {}
    for _, r in locs.iterrows():
        for col in ("Match_ID", "Name"):
            if col in r and pd.notna(r.get(col)):
                loc_by_norm[_norm(r[col])] = r
                break
    elev_by_norm = {_norm(r["Name_norm"]): r for _, r in elev.iterrows()}

    # ── Per-well monthly climatology ─────────────────────────────────
    # Read the cleaned monthly groundwater record and build a
    # normalised-name → {month: long-term mean depth (m)} dict.
    # Used by the forecaster's well-details panel to show each well's
    # own typical depths (this month / summer min / winter peak), with
    # the summer-min and winter-peak rows labelled by the well's own
    # trough and peak months (which can differ from the cluster's).
    wells_clean = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    well_monthly_clim = {}
    well_trough_month = {}
    well_peak_month   = {}
    for col in wells_clean.columns:
        s = wells_clean[col].dropna()
        if len(s) < 24:  # need at least 2 years to compute a stable monthly climatology
            continue
        monthly = s.groupby(s.index.month).mean()
        # Months 1..12 — some wells may be missing a month entirely;
        # skip those gracefully so the JS can fall back to cluster numbers.
        if len(monthly) < 12:
            continue
        well_monthly_clim[_norm(col)] = {int(m): float(v) for m, v in monthly.items()}
        well_trough_month[_norm(col)] = int(monthly.idxmin())
        well_peak_month[_norm(col)]   = int(monthly.idxmax())

    wells = []
    for wn, cluster in {**ref_clusters, **ext_clusters}.items():
        if cluster not in cluster_coeffs:
            continue   # skip wells whose cluster is outside the canonical k=5 set
        if wn not in loc_by_norm or wn not in elev_by_norm:
            continue
        lrow, erow = loc_by_norm[wn], elev_by_norm[wn]
        ground = erow.get("ground_elev_m")
        if pd.isna(ground):
            continue
        display = str(lrow.get("Match_ID") or lrow.get("Name") or wn)
        # nearest_cluster_only=True means the cluster label is a pattern-match
        # nearest-type assignment, not a core-member assignment. The cluster
        # forecast is still computed (using the matched cluster's equation)
        # but the UI should make clear the user's interpretation should be
        # tempered.
        nearest_only = wn in NEAREST_CLUSTER_ONLY_WELLS

        well_dict = {
            "name":            wn,
            "display_name":    display,
            "E":               float(lrow["E"]),
            "N":               float(lrow["N"]),
            "ground_elev":     float(ground),
            "cluster":         cluster,
            "nearest_cluster_only": bool(nearest_only),
            "default_h_prev":  cluster_default_h_prev.get(cluster, -1.0),
            "default_h_max":   cluster_default_h_max.get(cluster, -0.5),
        }
        # Attach per-well climatology if available (most wells have it;
        # extended-network wells with too-short records are skipped above
        # and the forecaster falls back to cluster numbers).
        if wn in well_monthly_clim:
            well_dict["monthly_clim"]  = well_monthly_clim[wn]
            well_dict["trough_month"]  = well_trough_month[wn]
            well_dict["peak_month"]    = well_peak_month[wn]
        wells.append(well_dict)
    wells.sort(key=lambda w: (w["cluster"], w["name"]))
    bundle["wells"] = wells

    # ── Base layer: hillshade image + KML feature polylines ──────────────
    # These are embedded into the bundle so the forecaster HTML can render
    # a proper spatial context behind the well dots.
    bundle["base_layer"] = _build_base_layer()

    # Curreli thresholds as HEAD relative to ground (positive up), for the
    # template's badges: config holds them as depths, so negate (D-201).
    bundle["thresholds"] = {
        "sd15b_summer": -SD15b, "sd16_summer": -SD16,
        "sd15b_winter": -SD15b_WINTER, "sd16_winter": -SD16_WINTER,
    }

    return bundle


def _build_base_layer() -> dict:
    """
    Build the forecaster base layer data: a base64-encoded hillshade PNG
    and KML feature polylines as coordinate arrays in OSGB36.

    The extent is the canonical site map extent from config, the same frame
    the four 11b PNG maps use. The forecaster template derives its viewBox
    height from this extent's aspect, so the frame need not be square.
    """
    import base64
    from io import BytesIO

    EXTENT = {
        "eMin": SITE_MAP_EAST_MIN,  "eMax": SITE_MAP_EAST_MAX,
        "nMin": SITE_MAP_NORTH_MIN, "nMax": SITE_MAP_NORTH_MAX,
    }
    result = {"extent": EXTENT, "hillshade_png": None, "features": []}

    # ── Hillshade ────────────────────────────────────────────────────────
    dem_path = DATA_DEM
    if dem_path.exists():
        try:
            import rasterio
            from matplotlib.colors import LightSource

            with rasterio.open(str(dem_path)) as src:
                raw = src.read(1).astype(float)
                transform = src.transform
                res_x = abs(transform.a)
                res_y = abs(transform.e)
                dem_e = transform.c + np.arange(raw.shape[1]) * transform.a
                dem_n = transform.f + np.arange(raw.shape[0]) * transform.e
                if src.nodata is not None:
                    raw[raw == src.nodata] = np.nan

            filled = np.nan_to_num(raw, nan=0.0)
            ls = LightSource(azdeg=315, altdeg=35)
            hs = ls.hillshade(filled, vert_exag=3.0, dx=res_x, dy=res_y)

            # Crop to map extent
            e_mask = (dem_e >= EXTENT["eMin"]) & (dem_e <= EXTENT["eMax"])
            n_mask = (dem_n >= EXTENT["nMin"]) & (dem_n <= EXTENT["nMax"])
            hs_crop = hs[np.ix_(n_mask, e_mask)]

            # Render to PNG via matplotlib (no axes, no border)
            fig_hs, ax_hs = plt.subplots(figsize=(8, 8), dpi=150)
            ax_hs.imshow(hs_crop, cmap="gray", vmin=0.2, vmax=1.0,
                         origin="upper", aspect="equal")
            ax_hs.axis("off")
            fig_hs.subplots_adjust(left=0, right=1, top=1, bottom=0)
            buf = BytesIO()
            fig_hs.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                           pad_inches=0, transparent=False)
            plt.close(fig_hs)
            buf.seek(0)
            result["hillshade_png"] = base64.b64encode(buf.read()).decode("ascii")
            print("  Forecaster base layer: hillshade embedded OK")
        except Exception as exc:
            warn(f"Hillshade embed failed: {exc}")
    else:
        warn(f"DEM not found at {dem_path}; forecaster will lack hillshade")

    # ── KML features ─────────────────────────────────────────────────────
    kml_layers = [
        {"file": "Features.kml",  "filter": "forest|plantation|wood|boundary",
         "colour": "purple",      "width": 2.2, "dash": "",     "label": "Forest Boundary"},
        {"file": "Features.kml",  "filter": "lake|llyn|rhos",
         "colour": "dodgerblue",  "width": 1.8, "dash": "",     "label": "Lake",
         "fill": "rgba(30,144,255,0.15)"},
        {"file": "Features.kml",  "filter": "broadleaf|restock",
         "colour": "#228B22",     "width": 2.0, "dash": "6,3",  "label": "Broadleaf Restock"},
        {"file": "Features.kml",  "filter": None,
         "colour": "black",       "width": 1.3, "dash": "5,3",  "label": "Other Features"},
        {"file": "clearfell.kml", "filter": None,
         "colour": "darkorange",  "width": 2.2, "dash": "6,2,2,2", "label": "Felling Area"},
    ]

    for layer in kml_layers:
        kml_path = data_geo(layer["file"])
        if not kml_path.exists():
            continue
        try:
            gdf = _safe_read_kml(kml_path)
            if gdf is None or gdf.empty:
                continue
            gdf.set_crs(epsg=4326, inplace=True, allow_override=True)
            gdf = gdf.to_crs("EPSG:27700")

            # Apply filter
            if layer["filter"] is not None:
                name_col = gdf.get("Name", pd.Series("", index=gdf.index)).fillna("").astype(str)
                desc_col = gdf.get("description", pd.Series("", index=gdf.index)).fillna("").astype(str)
                combined = name_col + " " + desc_col
                mask = combined.str.contains(layer["filter"], case=False, na=False)
                # "Other Features" is the negation of all named filters
                if layer["label"] == "Other Features":
                    lake_m = combined.str.contains("lake|llyn|rhos", case=False, na=False)
                    forest_m = combined.str.contains("forest|plantation|wood|boundary", case=False, na=False)
                    broad_m = combined.str.contains("broadleaf|restock", case=False, na=False)
                    mask = ~(lake_m | forest_m | broad_m)
                gdf = gdf[mask]

            if gdf.empty:
                continue

            # Extract coordinate arrays from geometries
            polys = []
            for geom in gdf.geometry:
                if geom is None:
                    continue
                coords_list = _extract_coords(geom)
                for coords in coords_list:
                    polys.append([[round(c[0], 1), round(c[1], 1)] for c in coords])

            if polys:
                feat = {
                    "coords":  polys,
                    "colour":  layer["colour"],
                    "width":   layer["width"],
                    "dash":    layer.get("dash", ""),
                    "label":   layer["label"],
                }
                if "fill" in layer:
                    feat["fill"] = layer["fill"]
                result["features"].append(feat)

        except Exception as exc:
            print(f"  [WARNING] KML layer '{layer['file']}' failed: {exc}")

    n_feat = sum(len(f["coords"]) for f in result["features"])
    print(f"  Forecaster base layer: {n_feat} KML polylines from "
          f"{len(result['features'])} layers")

    return result


def _extract_coords(geom) -> list:
    """Extract coordinate arrays from a shapely geometry (any type)."""
    from shapely.geometry import (
        Polygon, MultiPolygon, LineString, MultiLineString,
        GeometryCollection,
    )
    results = []
    if isinstance(geom, Polygon):
        results.append(list(geom.exterior.coords))
    elif isinstance(geom, MultiPolygon):
        for poly in geom.geoms:
            results.append(list(poly.exterior.coords))
    elif isinstance(geom, LineString):
        results.append(list(geom.coords))
    elif isinstance(geom, MultiLineString):
        for line in geom.geoms:
            results.append(list(line.coords))
    elif isinstance(geom, GeometryCollection):
        for sub in geom.geoms:
            results.extend(_extract_coords(sub))
    # Points/MultiPoints ignored — no polylines to draw
    return results


def build_forecaster_html() -> None:
    """
    Generate forecaster.html by injecting the pipeline-derived data bundle
    into the forecaster HTML template. The template (src/forecaster_template.html)
    contains all UI logic; this function only provides the data.

    Live Met Office rainfall is fetched client-side at page load, so the
    forecaster self-updates after pipeline runs stop. Script 11 and Script 03
    outputs must exist before this runs.
    """
    DIR_11B.mkdir(parents=True, exist_ok=True)

    if not SRC_FORECASTER_TEMPLATE.exists():
        warn(f"Forecaster template not found at {SRC_FORECASTER_TEMPLATE}; skipping forecaster HTML generation.")
        return
    for needed in (OUT_11_TABLE8_THRESHOLDS, INT_CLUSTER_MECHANISTIC,
                   OUT_11_TABLE6_WINTER, OUT_11_TABLE7_SUMMER,
                   INT_REGIONAL_AVERAGES):
        if not needed.exists():
            warn(f"Required input missing: {needed}. Run Scripts 03 and 11 first; skipping forecaster.")
            return

    bundle = _build_forecaster_data_bundle()
    # The report's m_P classes (Conclusion 6), so the map and badges match Script 11c.
    bundle["mp_bands"] = {"achievable_max": MP_ACHIEVABLE_MAX,
                          "marginal_max": MP_MARGINAL_MAX}

    # The Well Logger app reads the forecast constants live rather than
    # carrying a baked copy that drifts. Hash-gated: a run that does not move
    # the engine subset writes nothing, so `last_changed` in the feed records
    # when what the app reads actually moved. See utils/forecaster_engine.py
    # for what the gate does and does not cover.
    emit_engine(bundle)

    n_wells = len(bundle["wells"])
    n_clusters = len(bundle["cluster_coeffs"])
    n_blocks = len(bundle["block_tf"])
    if n_wells == 0 or n_clusters == 0 or n_blocks == 0:
        warn(f"Empty data bundle ({n_wells} wells, {n_clusters} clusters, {n_blocks} blocks); skipping forecaster HTML.")
        return

    # JSON encoder: default=str handles any stray numpy scalar or Timestamp;
    # allow_nan=False would be stricter but we don't expect NaNs here.
    data_js = "const DATA = " + json.dumps(bundle, indent=2, default=str) + ";"

    template = SRC_FORECASTER_TEMPLATE.read_text(encoding="utf-8")
    marker = "/*__DATA_BUNDLE__*/"
    if marker not in template:
        print(f"  [ERROR] Template marker '{marker}' not found in "
              f"{SRC_FORECASTER_TEMPLATE}; cannot inject data.")
        return
    html = template.replace(marker, data_js)
    # 1.30.0 (D-384 web-tools note, card 11): the citation tokens and the References list, from
    # tools/self_citations.csv (title, and "Unpublished" until the paper is published) via utils.self_refs.
    html = self_refs.fill(html)

    OUT_11B_FORECASTER_HTML.write_text(html, encoding="utf-8")

    saved(f"{OUT_11B_FORECASTER_HTML.name}")
    print(f"    wells: {n_wells}  clusters: {n_clusters}  "
          f"blocks: {n_blocks}  template size: {len(template):,} chars "
          f"\u2192 rendered size: {len(html):,} chars")


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
def main(preview: bool = False) -> None:
    banner("11b", "Spatial Threshold Maps", version=__version__)
    dpi = 150 if preview else 300
    print("\n=== 11b_spatial_thresholds.py ===")
    print("Loading well data...")
    df = load_well_data()

    # Seven builders (six until 1.20.0) in one tracked sequence (console_utils.track 1.2.0, T-76): a
    # script past 30 s prints a completion line per builder with elapsed and
    # remaining time, per Martin's rule that a long run must show it is running.
    builders = [
        ("Summer minima depth map", lambda: plot_summer_minima_map(df, dpi=dpi)),
        ("Winter maxima depth map", lambda: plot_winter_maxima_map(df, dpi=dpi)),
        ("P_flood map (iterated, Section 3.6.3)", lambda: plot_pflood_map(df, dpi=dpi)),
        ("Flood frequency map", lambda: plot_flood_frequency_map(df, dpi=dpi)),
        ("Threshold-source sensitivity (Curreli vs handbook v2)",
         lambda: export_threshold_source_sensitivity(df)),
        ("Table 10 (spreadsheet-ready P_flood equations)", lambda: export_table10_spreadsheet()),
        ("Interactive forecaster HTML", lambda: build_forecaster_html()),
    ]
    for _label, _build in track(builders, lambda b: b[0], lines=True):
        _build()
    done()
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Spatial eco-hydrological threshold maps — Newborough Warren"
    )
    parser.add_argument(
        "--preview", action="store_true",
        help="Render at 150 dpi for quick preview (default: 300 dpi)",
    )
    args = parser.parse_args()
    main(preview=args.preview)
