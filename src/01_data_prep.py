"""
01_data_prep.py — Prepares the raw groundwater, location and climate data: cleaned outputs and the reference/extended network splits the later scripts read.
Purpose: Prepares raw groundwater, location, and climate data, producing cleaned
outputs and reference/extended network splits for downstream scripts.

Outputs (intermediate — outputs/ root):
    01_locations.csv
    01_climate.csv
    01_wells_all.csv
    01_wells_clean.csv
    01_wells_provenance.csv
    01_wells_reference.csv
    01_wells_extended.csv

Requirements:
    pandas, numpy
"""

__version__ = "1.35.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-25; Martin 2026-12-30: "we need to use the clan, faglan rainfall throughout the corpus"): 01_climate.csv's rain is the warren record (utils/warren_rain.py), and 01_rain_record.csv holds it beside RAF Valley's; the annual rainfall trend stays RAF Valley's. Was "1.34.0"  # 2026-12-27 (D-387; Martin, 27 Dec: "I prefer to actually interpolate the values across the 1 month dry gap. And this won't be too much of a stretch as shown by our analysis. Otherwise, I approve of your recommendations."): every one-month gap, a missed visit or a one-month dry spell, takes the straight-line fill between its neighbours with NO cap at the pipe bottom. _resolve_one_month_dry() now fills all of them and sets their observation state to "interpolated" (the 25 D-378 "dry, capped" months join its 5 "missed"); the D-378 test is kept in 01_dry_one_month.csv column d378_test as a record. Being interpolated, they leave the censored set (model_utils.CENSORED_STATES), so every fit reads them as levels and no score scores them (model_utils.filled_months). Longer dry spells are unchanged. Was "1.33.0"  # 2026-12-18 (D-378; Martin: "The pipeline fills gaps of one missing month, dry spells of one month should be treated similarly" / "That suggests that the reading isn't dry just missed if above the pipe bottom" / "approve, treat the 5 as missed and cap the 24"): _resolve_one_month_dry() - a one-month dry spell carries the one-month bridge like any missed visit, then is tested: if reaching the pipe bottom (model_utils.dry_bounds) needs a dip below the line through its neighbours deeper than the well has ever shown in that calendar month (measured triples), the dry record is doubtful and the month is a missed visit (state interpolated, value kept); otherwise it stays dry_recorded and its value is capped at the pipe bottom. 01_dry_one_month.csv lists every case. wells_all, wells_clean, wells_reference, wells_extended and observation_states are rewritten. Was "1.32.0"  # 2026-12-09 (T-49, emit-first; Martin 2026-12-08 "starts T16 and T49"): pet_trailing_vs_calendar_max_abs_pct, the largest monthly difference between the two heat-index forms (the Methods Supplement's "up to 16.6%"). Additive: no existing key or output moves. Was "1.31.0"  # 2026-11-27 (D-348): the record-coverage strip iterates over CLUSTER_LABELS (the five groups), not range(1, 6); no value change. Was "1.30.0"  # Hollingham (2026) - 2026-11-23 (J-31 follow-up). Emit-only: 01_report_numbers.csv gains the
#   intervention and era dates as ISO rows - scraping_month, rescraping_month (SCRAPING_DATE_ISO, _2_ISO),
#   scraping_era_last_month (the month before CLEARFELL_DATE_ISO), clearfell_era_split (CLEARFELL_ERA_SPLIT),
#   clearfell_early_era_last_month (the month before it) - and cwb_detrend_start / _end (DETREND_START / _END).
#   No other output moves.
# 1.29.0  # Hollingham (2026) - 2026-11-23 (J-31). Emit-only: 01_report_numbers.csv gains
#   comparison_window_start / _end (config COMPARISON_WINDOW_START, REFERENCE_CUTOFF_DATE), well_record_start
#   (RECORD_START_DISPLAY), raf_valley_record_first_month (the first month of 01_climate.csv) and clearfell_month
#   (CLEARFELL_DATE_ISO), ISO dates, so the documents' typed dates are date fields (field_sync 1.3.0).
#   No other output moves.
# 1.28.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.28.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the length of the RAF Valley record in years; new row raf_valley_record_years in
#   01_report_numbers.csv, from the climate frame written to 01_climate.csv. Emit-only; no other output moves.
# 1.27.0  # Hollingham (2026) - 2026-09-30. 01_locations.csv gains in_clearfell and
#   dist_clearfell_m: each well's distance to the 2017 clearfell boundary (paths.DATA_CLEARFELL,
#   clearfell.kml reprojected), 0.0 inside, by the same numpy geometry as the 1998 blocks in
#   _replant_proximity(). Martin's ruling on the proof queue: report9 §4.12 / report8 quote FE1's
#   distance to the felled boundary and nothing committed carried it. No other output moves.
# 1.26.0  # Hollingham (2026) - 2026-09-29. T-96 emit list: 01_report_numbers.csv gains
#   wt_mean_elev_aod (one row per reference well: its mean of 01_wells_clean_maod.csv) and
#   wt_mean_elev_aod_network_mean (report9 §4.2.1's 7.45 / 3.02 / 13.33 / 3.10 m AOD), and
#   coast_eroding_hwm_length_km (report8 §3.7.4, the polyline dist_coast_m is measured to).
#   The report-numbers write moves after the maOD conversion and the dist_coast validation
#   so it can carry them; no other output moves.
# 1.25.0  # Hollingham (2026) - 2026-09-29. wells_reference_n, wells_extended_n and
#   wells_classified_n join 01_report_numbers.csv (Martin, from the proof queue: the 66 / 22 / 88
#   counts must trace to a CSV, not be derived by a reader from a file's columns). No other output moves.
# 1.24.0  # Hollingham (2026) - 2026-09-28. Coverage-state figures: well IDs shown in one case
#   (upper, as in the report), and "flooded" drawn in config's new cyan, distinct from the C1 blue (T-92).
# 1.23.0  # Hollingham (2026) - 2026-09-25 (D-195). The monthly well table is put
#   on the complete calendar before cleaning, so a month no visit buckets to (June
#   2005, December 2022) is a row, bridged by the one-month rule like any other
#   missed visit, and flagged interpolated in 01_wells_provenance.csv. With
#   data_utils.clean_well_series now bridging ONLY interior gaps of one month (it
#   had filled the first month of longer gaps and past record ends), the cleaned
#   wells change in those cells and nowhere else.
# 1.22.0  Hollingham (2026) - 2026-09-24. The annual-rainfall trend over the
#   full RAF Valley record is EMITTED (trend_annual_rain_full_record, _t, _p, _n in
#   01_report_numbers.csv): OLS of the annual total on year over the complete calendar
#   years (all twelve months present; the partial first and last years and 1941, whose
#   June is missing, drop out). report9 §4.1.1 had typed p = 0.498, which no committed
#   output reproduced (Martin 2026-09-24: "the full record"). No other output moves.
# 1.21.0  # Hollingham (2026) - 2026-09-21. The trailing-vs-calendar Thornthwaite
#   comparison report8 §3.1.2 quotes is EMITTED (pet_trailing_vs_calendar_* and
#   pet_calendar_undefined_n_months in 01_report_numbers.csv) instead of typed from
#   the 2026-08-16 one-off ("median 0.00 %", which Martin called "so rounded it is
#   meaningless"). thornthwaite_pet_m gains heat_index="calendar" for the comparison
#   only; the pipeline PET is unchanged. No output but 01_report_numbers moves.
# 1.20.0 - 2026-09-21. The 100-month admission
#   threshold is config.MIN_RECORD_MONTHS, shared with Scripts 00 and 02, instead
#   of a local MIN_MONTHS_THRESH (E32). The depth floor MIN_PHYSICAL_DEPTH moved
#   from data_utils to config the same day. No output moves.
# 1.19.0 - 2026-09-21. The DEM-vs-DGPS comparison is
#   WITHDRAWN (Martin, 2026-09-21). 1.18.0 emitted it faithfully, and faithfully
#   reproduced an artefact: in well_metadata.csv the recorded DEM elevation equals
#   the DGPS elevation plus the upstand at 75 of the 77 surveyed wells, so "DGPS
#   minus DEM" was the upstand, its RMSE the RMS upstand, and the three "outliers"
#   the two tallest upstands (CEH2 0.71 m, NW2 0.59 m) and L1. The metadata holds no
#   LiDAR sample at a surveyed well that is independent of the survey, so there is
#   nothing to compare. 01_report_numbers.csv now carries only the ground-source
#   counts (dgps / lidar / total) that report8 §3.1.2 states; DGPS_DEM_OUTLIER_M is
#   retired from config.
# 1.18.0 - 2026-09-21. The DEM-vs-DGPS elevation check was emitted (E34) — withdrawn
#   the same day, above.
# 1.17.0 - 2026-09-16. T-32: both month
#   bucketing sites now call utils.buckets.month_bucket instead of carrying their
#   own copy of the day<=15 rule. NO OUTPUT CAN MOVE - tools/month_bucket_lint.py
#   proves the helper identical to both of this script's former forms on every
#   date from 1990 to 2040, and that gate runs in check_all. The reason for the
#   change is that the rule existed in eight places, three of them written as
#   `d - pd.offsets.MonthBegin(1)`, which is a no-op for days 2-15.
# v1.16.0  # Hollingham (2026) - 2026-09-13. W94: emits
#   01_wells_all.csv - the cleaned monthly frame with NO record-length threshold,
#   alongside the existing thresholded files. Purely additive: wells_clean, the
#   reference/extended split, the provenance file and every downstream consumer are
#   unchanged. Exists because MIN_RECORD_MONTHS and MIN_EXTENDED_MONTHS are
#   SSM/clustering admission criteria and were silently excluding five DGPS-surveyed
#   south-eastern wells (D31, D33, D34, D39, D45; 17-18 months, 2010-03 to 2011-08)
#   from analyses that interpolate observed levels and fit nothing. Not to be used to
#   fit an SSM or to define a network. EXTENDED_NETWORK_BLACKLIST still applies:
#   llyn rhos and pdfs are excluded on physical grounds, not length.
# v1.15.0  # Hollingham (2026) - 2026-09-06. W96/D-141: adds the
#   replant-proximity land-cover columns to 01_locations.csv - in_1998_replant,
#   dist_1998_replant_m, dist_broadleaf_restock_m, in_clearfell, dist_clearfell_m - derived by _replant_proximity()
#   from committed EPSG:27700 GeoJSON with the same pure-numpy point-in-polygon and
#   point-to-polyline convention as _in_forest / _validate_dist_coast. Additive
#   columns; no existing value changes. Read by Script 10a v1.12.0.
# v1.14.0  # Hollingham (2026) — 2026-08-29. CLEARFELL_DATE rename (T-17).
#   No value changes; verified by re-run against the 2026-08-29 pipeline outputs.
# v1.13.0  # Hollingham (2026) -- 2026-08-23. D-070: the Met
#     Office's "---" (more than two days unmeasured) is read as MISSING rather
#     than as "0". June 1941 -- the only gap in the 95-year file -- had been
#     entering the pipeline as the driest month on record. Carried as NaN, the
#     existing machinery does the right thing: make_table1_annual_climate
#     counts complete months, flags the year, and excludes it from the
#     long-term mean. Every consumer that spans the gap either slices to the
#     well record or drops NaN first -- checked across all nine readers of
#     01_climate.csv. The record is NOT truncated: the month is excluded, not
#     the eleven years before it.
#     ENTERED LATE, 2026-08-28: the change shipped on 2026-08-23 and the file
#     went five days describing itself as 1.12.0, i.e. behind its own last
#     behavioural change -- found by T-02 and recorded here rather than
#     back-dated, because the ledger row and the changelog both key on this
#     line and a silent renumber would make three records disagree.
# v1.12.0 (2026-08-20): Adds the in_forest
#     land-cover flag to 01_locations.csv, derived from the committed
#     EPSG:27700 plantation outline (DATA_FOREST_BOUNDARY) by a pure-numpy
#     point-in-polygon, the same dependency-free convention as the
#     dist_coast validation. Cluster C4/C5 had been standing in for canopy
#     and disagrees with the footprint at six wells, which matters to any
#     analysis testing whether canopy confounds a result. Additive column;
#     no existing value changes.
# v1.11.0 (2026-08-18): Thornthwaite heat
#   index I is now summed over the TRAILING 12 months rather than the calendar
#   year (D-036). The calendar-year form is undefined on a part-complete year:
#   with January and February 2026 the only months present, I fell to 3.1
#   against a normal ~45, and PET came out at 54.9 and 66.2 mm against
#   observed ranges of 10.7-20.3 and 13.0-25.7. A trailing window always
#   holds one of each calendar month, so it is a true annual heat sum and
#   cannot collapse. Median effect on 2006-2025 PET: 0.00%.
#
# v1.10.0  # Hollingham (2026) — 2026-08-16
#
# 1.10.0 (2026-08-16): coverage-figure guard now names BOTH downstream
# inputs. INT_PEAR_AUDIT_SITEWIDE (Script 06) was an unguarded backward
# dependency - read at step 1 from a step-6 output, so a cold pass raised and
# a warm pass silently reused the previous run's file.
# 1.9.1 (2026-08-08): canonical geometry also written to 01_locations.csv.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys as _sys
import os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
del _sys, _os

import json
import pandas as pd
import numpy as np

from utils.paths import (
    make_all_dirs,
    DATA_WELLS_RAW, DATA_LOCATIONS_RAW, DATA_CLIMATE_RAW,
    DATA_WELL_ELEVATIONS, OUT_01_REPORT_NUMBERS,
    DATA_DIR,
    INT_LOCATIONS, DATA_FOREST_BOUNDARY, INT_CLIMATE, INT_RAIN_RECORD, INT_WELLS_CLEAN, INT_WELLS_ALL, INT_WELLS_CLEAN_MAOD,
    DATA_FELLING_1998_1, DATA_FELLING_1998_2, DATA_FELLING_1998_3,
    DATA_BROADLEAF_RESTOCK, DATA_CLEARFELL,
    INT_WELLS_PROVENANCE,
    INT_WELLS_REFERENCE, INT_WELLS_EXTENDED,
    INT_WELL_ELEVATIONS,
    DATA_WELL_RECORDS_ODS, INT_OBSERVATION_STATES, INT_DRY_DEPTHS, INT_DRY_ONE_MONTH, OUT_DIR,
    INT_COVERAGE_FIGURE_REF, INT_COVERAGE_FIGURE_EXT,
    INT_OBS_STATE_CONFLICTS, INT_PEAR_AUDIT_SITEWIDE,
    DATA_WELL_METADATA, DATA_COASTLINE_ERODING, INT_DIST_COAST_VALIDATION,
)
from utils.buckets import month_bucket
from utils.warren_rain import warren_rain
from utils.data_utils import normalize_well_name, parse_met_date, clean_well_series
from utils.comment_states import parse_comment_states, assemble_observation_states
from utils.config import (SCRAPING_DATE_ISO, SCRAPING_DATE_2_ISO, CLEARFELL_ERA_SPLIT, DETREND_START, DETREND_END)
from utils.config import (REFERENCE_CUTOFF_DATE, COMPARISON_WINDOW_START, CLEARFELL_DATE_ISO, RAF_VALLEY_LAT_DEG, CLUSTER_LABELS, MIN_RECORD_MONTHS,
    RECORD_START_DISPLAY, EXCLUDED_STUDY_AREA_WELLS, LAKE_GAUGE_REASON,
    get_cluster_colour, get_obs_state_colours, get_obs_state_hatches)
from utils.render_utils import render_figure

# Consolidated well elevation / upstand reference, read via the paths constant
# (was hardcoded to Well_locations_height.csv, which bypassed the consolidation
# so the maOD step could silently use a stale elevation source).
_WELL_ELEV_FILE = DATA_WELL_ELEVATIONS

RECENCY_DATE        = pd.Timestamp(REFERENCE_CUTOFF_DATE)
MIN_EXTENDED_MONTHS = 24

# ──────────────────────────────────────────────────────────────────────────────
# REFERENCE NETWORK WHITELIST
#
# The cluster analysis (Script 02) and the mechanistic SSM fits (Script 03)
# assume each cluster represents a coherent hydrogeological population whose
# water-level response to climate forcing is stationary over the monitoring
# period. Wells that have experienced a non-stationary regime change — for
# instance, clearfelling which removes the canopy interception loss and
# initiates an ongoing upward drift in the water table — violate this
# assumption. Their single-β SSM fit does not describe any real physical
# state; it averages over a pre-transition regime, a transition period,
# and an incomplete post-transition equilibrium.
#
# This whitelist pins the reference network to the 66 wells that were
# clustered and modelled in the published analysis (Hollingham 2026,
# Table 2). It excludes:
#
#   - The five "FE" and "LIS" wells (FE1, FE2, FE3, FE4, LIS1) from the
#     clearfell management footprint. These remain available in the
#     extended-network analysis (Script 06) and form the treatment arm
#     of the clearfell BACI analysis (Script 10 / Section 4.6).
#
#   - The Llyn Rhos well, which reads a lake surface rather than a water
#     table. An SSM fit treating Llyn Rhos as a water-table response is
#     physical nonsense; it is excluded from the reference network on
#     the same "not in a stationary single-β regime" grounds as FE/LIS.
#     Llyn Rhos is also excluded from the extended network via the
#     EXTENDED_NETWORK_BLACKLIST (see below) because its lake-stage
#     signal is not interpretable as groundwater behaviour.
#
#   - CEH3 and CEH22, which Ward's hierarchical clustering consistently
#     identifies as singleton outliers. Their correlation structure does
#     not align with any of the behavioural groups in the rest of the
#     network — a signature consistent with tidal-signal contamination
#     on top of the climate-forcing response the SSM is designed to
#     capture. Both wells are low-elevation and coastal (ground elevation
#     3.3 m at CEH22; CEH3 shows the clearest tidal signature on
#     inspection). Including them distorts the Ward's tree at lower k
#     values: CEH3 suppresses the Lake/Dune split at k=4 on a 68-well
#     network, and CEH22 is a persistent singleton at k=5..9 on a 67-
#     well network. Like FE/LIS and Llyn Rhos, CEH3 and CEH22 remain in
#     the extended network for per-well analyses.
#
#   - Any other wells that meet the automatic record-length criterion
#     (>=100 monthly observations, record extending to 2026-02) but were
#     not part of the original 2026 reference network. Those wells may
#     have joined the network more recently and are available in the
#     extended-network analyses.
#
# To restore the fully automatic reference-network selection (i.e., let
# any well meeting MIN_RECORD_MONTHS and RECENCY_DATE into the reference
# network), set REFERENCE_NETWORK_WHITELIST = None.
# ──────────────────────────────────────────────────────────────────────────────
REFERENCE_NETWORK_WHITELIST = frozenset({
    "ceh1",  "ceh10", "ceh11", "ceh13", "ceh14", "ceh16", "ceh17", "ceh18",
    "ceh19", "ceh2",  "ceh20", "ceh21", "ceh23", "ceh24", "ceh25",
    "ceh26", "ceh27", "ceh28", "ceh30", "ceh31", "ceh32", "ceh33",
    "ceh34", "ceh36", "ceh39", "ceh4",  "ceh40", "ceh41", "ceh42", "ceh5",
    "ceh6",  "ceh9",  "d10",   "d15",   "d17",   "d25",   "d38",   "d41",
    "d43",   "d44",   "d5",    "d6",    "d7",    "d8",    "d9",    "l7",
    "nw1",   "nw10",  "nw11",  "nw13",  "nw2",   "nw3",   "nw4",
    "nw4b",  "nw5",   "nw6",   "nw7",   "nw9",   "t41a",  "t41b",  "t41c",
    "t41d",  "wmc1",  "wmc2",  "wmc3",  "wmc4",
})

# ──────────────────────────────────────────────────────────────────────────────
# EXTENDED NETWORK BLACKLIST
#
# Wells excluded from BOTH networks — not just the reference network.
# The reference whitelist already keeps these out of the clustering and SSM,
# but by default they still appear in the extended network (Script 06) because
# they meet the minimum-record-length criterion.
#
# Llyn Rhos-ddu is a lake-stage measurement, not a water-table observation.
# Including it in the extended Pearson affinity audit adds a physically
# meaningless data point (best-match r = 0.66, lowest in the sitewide
# audit) that cannot be interpreted as groundwater behaviour. It is
# excluded here so that Scripts 05/06 remain purely algorithmic and the
# exclusion rationale is documented in one place.
#
# pdfs carries a tidal-influence signature: its hydrograph is unrepresentative
# of water-table behaviour, the same exclusion principle applied to CEH3 and
# CEH22 in the reference whitelist (and the same family as Llyn Rhos). It is
# excluded from both networks on that ground.
#
# To include a blacklisted well in the extended network (e.g. for a
# lake-level comparison study), remove it from this set.
# ──────────────────────────────────────────────────────────────────────────────
EXTENDED_NETWORK_BLACKLIST = frozenset({
    "llynrhos",   # lake surface, not a water-table response
    "pdfs",       # tidal influence — excluded from both networks, 2026-05-24
})

# RAF Valley, Anglesey — site latitude for Thornthwaite day-length correction.
# Imported from utils.config (RAF_VALLEY_LAT_DEG = 53.25).


def _derive_canonical_geometry(df: pd.DataFrame) -> pd.DataFrame:
    """Add ground_elev_m and pipe_top_elev_m to a well-metadata frame.

    The SINGLE definition of well geometry for the whole pipeline. Both
    01_locations.csv and 01_well_elevations.csv are written through this, so
    every downstream script sees identical values without re-deriving them and
    without reading DEM_Ground_Elev / DGPS_Ground_Elev / Pipe_Top_Elev.

        ground_elev_m   = DEM_Ground_Elev   where ground_source == 'lidar'
                        = DGPS_Ground_Elev  where ground_source == 'dgps'
        pipe_top_elev_m = ground_elev_m + Upstand_m

    'lidar' covers the wells with no DGPS survey plus those surveyed by LiDAR
    by design (ceh37, ceh40, ceh41, ceh42). Provenance is carried per well in
    well_metadata.csv `ground_source`. See GEOMETRY_ARCHITECTURE_SPEC.md.

    Raises rather than falling back: a silently defaulted datum is the defect
    class this derivation exists to remove.
    """
    out = df.copy()
    out.columns = [c.strip() for c in out.columns]

    if "ground_source" not in out.columns:
        raise KeyError(
            "well_metadata.csv is missing the `ground_source` column. It is "
            "required to resolve ground_elev_m unambiguously "
            "(see GEOMETRY_ARCHITECTURE_SPEC.md)."
        )

    src = out["ground_source"].astype(str).str.strip().str.lower()
    unknown = sorted(set(src.dropna()) - {"lidar", "dgps"})
    if unknown:
        raise ValueError(f"Unrecognised ground_source values: {unknown}")

    out["ground_elev_m"] = np.where(
        src.eq("lidar"), out["DEM_Ground_Elev"], out["DGPS_Ground_Elev"]
    )
    out["pipe_top_elev_m"] = out["ground_elev_m"] + out["Upstand_m"]
    return out


def thornthwaite_pet_m(t_mean: pd.Series, lat_deg: float = RAF_VALLEY_LAT_DEG,
                       heat_index: str = "trailing") -> pd.Series:
    """
    Compute monthly PET in metres using the Thornthwaite (1948) method with the
    Thornthwaite & Mather (1955) day-length and month-length correction factor.

    The formula is:
        PET_unadj (mm) = 16 * (10 * T / I) ^ alpha     [for 0 < T < 26.5 °C]
        alpha = 6.75e-7 * I^3 - 7.71e-5 * I^2 + 1.792e-2 * I + 0.49239
        I = sum of monthly heat-index contributions i = (T/5)^1.514 over the
            TRAILING 12 MONTHS ending at the month being computed (D-036)
        K = (N/12) * (NDM/30)   [day-length correction; N = mean photoperiod hours]
        PET_adj (m) = PET_unadj * K / 1000

    For T <= 0, PET = 0. For T >= 26.5, the Camargo et al. high-temperature
    linearisation is applied: PET = -415.85 + 32.24*T - 0.43*T^2.

    Parameters
    ----------
    t_mean  : pd.Series of mean monthly temperature (°C) with DatetimeIndex
              at month-start timestamps. NaN months are handled gracefully.
    lat_deg : site latitude in decimal degrees north (default 53.25, RAF Valley).

    Returns
    -------
    pd.Series of PET in metres per month, same index as t_mean.
    NaN is preserved where t_mean is NaN.

    References
    ----------
    Thornthwaite, C.W. (1948). An approach toward a rational classification of
        climate. Geographical Review, 38(1), 55-94.
    Thornthwaite, C.W. & Mather, J.R. (1955). The water balance. Publications in
        Climatology, 8(1), 1-104.
    """
    temps_pos = t_mean.clip(lower=0).fillna(0)

    # Heat index I: sum of 12 monthly contributions over the TRAILING 12 months
    # ending at the month being computed, rather than over the calendar year
    # (D-036). Classical Thornthwaite sums the calendar year, which fails on a
    # part-complete one: with only January and February present, I collapsed
    # from ~45 to 3.1 and February 2026's PET came out at 66.8 mm against an
    # observed range of 13.0-25.7 mm for that month. A trailing window is always
    # a full annual heat sum - it contains exactly one of each calendar month -
    # so it cannot collapse, and it tracks a warming climate rather than a fixed
    # normal. Over 2006-2025 it moves PET by a median of 0.00% against the
    # calendar-year form (5th-95th +/-5.5%), so it is centred on what it
    # replaces. Months with missing temperature contribute zero (conservative).
    i_monthly = (temps_pos / 5) ** 1.514
    if heat_index == "calendar":
        # the published form, kept ONLY for the comparison emitted to
        # 01_report_numbers.csv: the calendar-year sum, undefined (NaN) for any
        # year the record does not hold in full
        _yr = t_mean.index.year
        _full = pd.Series(_yr, index=t_mean.index).map(pd.Series(_yr).value_counts()) == 12
        I = i_monthly.groupby(_yr).transform("sum").where(_full)
    else:
        I = i_monthly.rolling(window=12, min_periods=12).sum()
        # The first 11 months have no complete trailing window; back-fill them with
        # the first one that does, so the series has no holes. These months precede
        # any well record by 70 years.
        I = I.bfill()
    I = I.replace(0, np.nan)  # guard against an all-zero-temperature window

    alpha = (6.75e-7 * I**3) - (7.71e-5 * I**2) + (1.792e-2 * I) + 0.49239

    # Unadjusted PET (mm, standard 30-day 12-hour basis)
    pet_unadj = np.where(
        temps_pos <= 0, 0.0,
        np.where(
            temps_pos < 26.5,
            16.0 * (10.0 * temps_pos / I) ** alpha,
            -415.85 + 32.24 * temps_pos - 0.43 * temps_pos ** 2,
        ),
    )

    # Day-length correction factor K = (N/12) * (NDM/30)
    lat_rad = np.radians(lat_deg)
    mid_doy = np.array([15, 46, 75, 106, 136, 167, 197, 228, 259, 289, 320, 350])
    decl    = np.radians(23.45 * np.sin(np.radians(360 * (mid_doy - 80) / 365)))
    cos_ha  = -np.tan(lat_rad) * np.tan(decl[t_mean.index.month - 1])
    N       = (24 / np.pi) * np.arccos(np.clip(cos_ha, -1, 1))
    K       = (N / 12) * (t_mean.index.days_in_month / 30)

    pet_m = pd.Series(pet_unadj * K / 1000, index=t_mean.index, name="PET")

    # Restore NaN where original temperature was missing
    pet_m[t_mean.isna()] = np.nan

    return pet_m



def _in_forest(easting, northing) -> np.ndarray:
    """Land-cover flag: is each well inside the plantation boundary?

    Reads the committed EPSG:27700 outline (DATA_FOREST_BOUNDARY) and answers
    with a vectorised even-odd ray cast. Pure numpy, matching the
    point-to-polyline convention of _validate_dist_coast() — the geometry is
    reprojected once, offline, and committed, so the pipeline needs no CRS or
    GIS dependency.

    This is LAND COVER, not behaviour. The C4/C5 cluster pair has been used as
    a canopy proxy, and it disagrees with the actual footprint at six wells:
    ceh3, nw8 (best-match C5) and lis1 (C4) are NOT under canopy, while wmc3
    and nw11 (C3) and ceh12 (C2) are. Any analysis asking whether canopy
    confounds a result wants this column, not the cluster label.

    Returns all-False with a warning if the geometry is missing, so a fresh
    checkout still runs.
    """
    easting = np.asarray(easting, dtype=float)
    northing = np.asarray(northing, dtype=float)
    if not DATA_FOREST_BOUNDARY.exists():
        warn(f"Forest boundary not found: {DATA_FOREST_BOUNDARY.name}; "
             "in_forest set False for every well.")
        return np.zeros(easting.shape, dtype=bool)

    gj = json.loads(DATA_FOREST_BOUNDARY.read_text())
    ring = np.asarray(
        gj["features"][0]["geometry"]["coordinates"][0], dtype=float)
    if ring.ndim != 2 or len(ring) < 4:
        warn("Forest boundary is not a usable polygon; "
             "in_forest set False for every well.")
        return np.zeros(easting.shape, dtype=bool)

    x1, y1 = ring[:-1, 0], ring[:-1, 1]
    x2, y2 = ring[1:, 0], ring[1:, 1]
    inside = np.zeros(easting.shape, dtype=bool)
    for ax, ay, bx, by in zip(x1, y1, x2, y2):
        if ay == by:                      # horizontal edge casts no crossing
            continue
        crosses = (ay > northing) != (by > northing)
        x_int = (bx - ax) * (northing - ay) / (by - ay) + ax
        inside ^= crosses & (easting < x_int)
    return inside

def _replant_proximity(easting, northing) -> dict:
    """Proximity of each well to the older 1998 felled-and-replanted blocks.

    Mirrors _in_forest (even-odd ray cast for inside/outside) and the
    point-to-polyline minimum distance of _validate_dist_coast(), both pure
    numpy against committed EPSG:27700 GeoJSON rings, so the pipeline needs no
    CRS or GIS dependency. For each well returns three parallel arrays:

      in_1998_replant          area id "1"/"2"/"3" of the block it is inside,
                               or "" if it is in none of the three.
      dist_1998_replant_m      0.0 if inside any of the three, else the minimum
                               distance to the nearest of the three block rings.
      dist_broadleaf_restock_m 0.0 if inside the broadleaf restock, else the
                               distance to its ring.
      in_clearfell             True inside the 2017 clearfell polygon (1.27.0).
      dist_clearfell_m         0.0 if inside the 2017 clearfell, else the
                               distance to its ring (DATA_CLEARFELL).

    The maturing 1998 replant sits at and around the BACI forest controls and
    the Edge wells (W96 / D-141); this is the land-cover column the canopy-
    confound sensitivity in Script 10a reads. Graceful fallback (warn, "" / NaN)
    if a GeoJSON is missing, so a fresh checkout still runs.
    """
    easting = np.asarray(easting, dtype=float)
    northing = np.asarray(northing, dtype=float)
    n = easting.shape[0]

    def _load_ring(path):
        if not path.exists():
            warn(f"Replant geometry not found: {path.name}; "
                 "the wells it would flag are left unset.")
            return None
        gj = json.loads(path.read_text())
        ring = np.asarray(
            gj["features"][0]["geometry"]["coordinates"][0], dtype=float)
        if ring.ndim != 2 or len(ring) < 4:
            warn(f"Replant geometry is not a usable polygon: {path.name}; "
                 "the wells it would flag are left unset.")
            return None
        return ring

    def _inside(ring):
        x1, y1 = ring[:-1, 0], ring[:-1, 1]
        x2, y2 = ring[1:, 0], ring[1:, 1]
        inside = np.zeros(easting.shape, dtype=bool)
        for ax, ay, bx, by in zip(x1, y1, x2, y2):
            if ay == by:                  # horizontal edge casts no crossing
                continue
            crosses = (ay > northing) != (by > northing)
            x_int = (bx - ax) * (northing - ay) / (by - ay) + ax
            inside ^= crosses & (easting < x_int)
        return inside

    def _dist(ring):
        seg_a = ring[:-1]
        seg_b = ring[1:]
        seg_ab = seg_b - seg_a
        seg_ab2 = (seg_ab ** 2).sum(axis=1)
        out = np.empty(n, dtype=float)
        for i in range(n):
            pt = np.array([easting[i], northing[i]], dtype=float)
            ap = pt - seg_a
            t = np.clip((ap * seg_ab).sum(axis=1)
                        / np.where(seg_ab2 == 0.0, 1.0, seg_ab2), 0.0, 1.0)
            proj = seg_a + t[:, None] * seg_ab
            out[i] = float(np.sqrt(((pt - proj) ** 2).sum(axis=1)).min())
        return out

    # ── the three 1998 blocks ────────────────────────────────────────
    blocks = [("1", DATA_FELLING_1998_1),
              ("2", DATA_FELLING_1998_2),
              ("3", DATA_FELLING_1998_3)]
    in_area = np.array([""] * n, dtype=object)
    dist_1998 = None
    for area_id, path in blocks:
        ring = _load_ring(path)
        if ring is None:
            continue
        inside = _inside(ring)
        dcand = np.where(inside, 0.0, _dist(ring))   # floor to 0 inside
        dist_1998 = dcand if dist_1998 is None else np.minimum(dist_1998, dcand)
        assign = inside & (in_area == "")            # first containing block names it
        in_area[assign] = area_id
    if dist_1998 is None:
        dist_1998 = np.full(n, np.nan)

    # ── broadleaf restock ────────────────────────────────────────────
    bl_ring = _load_ring(DATA_BROADLEAF_RESTOCK)
    if bl_ring is None:
        dist_bl = np.full(n, np.nan)
    else:
        dist_bl = np.where(_inside(bl_ring), 0.0, _dist(bl_ring))

    # ── the 2017 clearfell (1.27.0) ──────────────────────────────────
    cf_ring = _load_ring(DATA_CLEARFELL)
    if cf_ring is None:
        in_cf = np.zeros(n, dtype=bool)
        dist_cf = np.full(n, np.nan)
    else:
        in_cf = _inside(cf_ring)
        dist_cf = np.where(in_cf, 0.0, _dist(cf_ring))

    return {
        "in_1998_replant": in_area,
        "dist_1998_replant_m": dist_1998,
        "dist_broadleaf_restock_m": dist_bl,
        "in_clearfell": in_cf,
        "dist_clearfell_m": dist_cf,
    }


def _validate_dist_coast(tol_m: float = 25.0):
    """Regenerate-and-validate the well-to-coast perpendicular distance.

    Recomputes each dipwell's perpendicular distance to the eroding
    Caernarfon Bay shoreline from the committed west-facing polyline
    (DATA_COASTLINE_ERODING) and compares it against the committed
    ``dist_coast_m`` in well_metadata.csv. The committed values remain
    canonical; this step makes the geometry reproducible and audited in the
    pipeline (closing the former out-of-pipeline gap) and warns — it does not
    error or overwrite — if any well drifts beyond ``tol_m``.

    Pure numpy point-to-polyline (minimum distance to any segment); no GIS
    dependency, so the pipeline stays on pandas + numpy. The residual against
    the committed values is the coastline's 5 m simplification (max ~15 m).
    """
    if not DATA_COASTLINE_ERODING.exists():
        warn(f"Eroding-shoreline geometry not found: {DATA_COASTLINE_ERODING.name}; "
             "skipping dist_coast validation.")
        return
    if not DATA_WELL_METADATA.exists():
        warn("well_metadata.csv not found; skipping dist_coast validation.")
        return

    gj = json.loads(DATA_COASTLINE_ERODING.read_text())
    coords = np.asarray(gj["features"][0]["geometry"]["coordinates"], dtype=float)
    if coords.ndim != 2 or len(coords) < 2:
        warn("Eroding-shoreline geometry is not a usable polyline; "
             "skipping dist_coast validation.")
        return
    seg_a = coords[:-1]
    seg_b = coords[1:]
    seg_ab = seg_b - seg_a
    seg_ab2 = (seg_ab ** 2).sum(axis=1)

    def _perp(easting: float, northing: float) -> float:
        pt = np.array([easting, northing], dtype=float)
        ap = pt - seg_a
        t = np.clip((ap * seg_ab).sum(axis=1) / np.where(seg_ab2 == 0.0, 1.0, seg_ab2),
                    0.0, 1.0)
        proj = seg_a + t[:, None] * seg_ab
        return float(np.sqrt(((pt - proj) ** 2).sum(axis=1)).min())

    md = pd.read_csv(DATA_WELL_METADATA)
    md.columns = [c.strip() for c in md.columns]
    needed = {"Name", "E", "N", "dist_coast_m"}
    if not needed.issubset(md.columns):
        warn(f"well_metadata.csv missing one of {sorted(needed)}; "
             "skipping dist_coast validation.")
        return

    sub = md.dropna(subset=["dist_coast_m", "E", "N"]).copy()
    sub["dist_recomputed_m"] = [_perp(e, n) for e, n in zip(sub["E"], sub["N"])]
    sub["abs_diff_m"] = (sub["dist_recomputed_m"] - sub["dist_coast_m"]).abs()

    audit = sub[["Name", "E", "N", "dist_coast_m", "dist_recomputed_m", "abs_diff_m"]]
    audit.to_csv(INT_DIST_COAST_VALIDATION, index=False)

    med = float(sub["abs_diff_m"].median())
    mx = float(sub["abs_diff_m"].max())
    n_over = int((sub["abs_diff_m"] > tol_m).sum())
    info(f"dist_coast validation: n={len(sub)}  median|Δ|={med:.2f} m  "
         f"max|Δ|={mx:.1f} m  (tolerance {tol_m:.0f} m)")
    if n_over:
        warn(f"{n_over} well(s) exceed the {tol_m:.0f} m tolerance against committed "
             "dist_coast_m — check coastline_eroding_hwm.geojson / well_metadata.csv.")
    else:
        info("dist_coast_m reproduced from committed eroding-shoreline geometry "
             "within tolerance.")
    saved(INT_DIST_COAST_VALIDATION.name)
    # 1.26.0: the length of the polyline the distances are measured to (report8
    # §3.7.4 quotes it), summed over the same segments _perp() uses
    return {"length_km": float(np.sqrt(seg_ab2).sum()) / 1000.0,
            "n_vertices": int(len(coords))}


def _build_observation_states(wells_clean, provenance):
    """Build the observation-state layer and write the derived CSVs.

    REFRESH from the raw .ods when present (scoped to the pipeline wells and
    months, with provenance protecting genuine measurements); otherwise fall
    back to the committed state CSV. Returns the wide state grid, or None.
    """
    pipeline_wells = set(c.lower() for c in wells_clean.columns)
    pipeline_months = wells_clean.index

    if DATA_WELL_RECORDS_ODS.exists():
        comment_long, _ = parse_comment_states(DATA_WELL_RECORDS_ODS)
        scoped = comment_long[
            comment_long["well"].str.lower().isin(pipeline_wells)
            & comment_long["month"].isin(pipeline_months)
        ].copy()
        states, conflicts = assemble_observation_states(
            wells_clean, scoped, provenance=provenance
        )
        states.to_csv(INT_OBSERVATION_STATES)
        depths = scoped.dropna(subset=["dry_depth_m"])[
            ["well", "month", "dry_depth_m"]
        ]
        depths.to_csv(INT_DRY_DEPTHS, index=False)
        conflicts.to_csv(INT_OBS_STATE_CONFLICTS, index=False)
        saved(f"observation states -> {INT_OBSERVATION_STATES.name} "
              f"({states.shape[0]}x{states.shape[1]}); "
              f"{INT_DRY_DEPTHS.name} ({len(depths)} dry-at-depth cells)")
        if len(conflicts):
            warn(f"{len(conflicts)} comment(s) collided with a genuine "
                 f"measurement (kept the reading) -> {INT_OBS_STATE_CONFLICTS.name}")
        return states
    if INT_OBSERVATION_STATES.exists():
        note(f"{DATA_WELL_RECORDS_ODS.name} absent; using committed "
             f"{INT_OBSERVATION_STATES.name} for the coverage figure")
        return pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
    note(f"observation-state layer skipped: neither "
         f"{DATA_WELL_RECORDS_ODS.name} nor {INT_OBSERVATION_STATES.name} present")
    return None


def _resolve_one_month_dry(wells: pd.DataFrame, provenance: pd.DataFrame) -> pd.DataFrame:
    """1.33.0 (D-378). Every dry_recorded month that is a one-month dry spell and carries Script 01's one-month
    bridge (provenance 'interpolated'): the dip below the bridge needed to reach the pipe bottom (the dry bound of
    model_utils.dry_bounds, read from this script's intermediates) is set against the deepest dip below the line
    through its neighbours that the same well has shown in the same calendar month (months where it and both
    neighbours were measured). Deeper than ever seen: the dry record is doubtful and the month is a missed visit
    ("missed"). Otherwise the dry record stands and the bridged value is capped at the pipe bottom ("dry, capped").
    1.34.0 (D-387): every case is now filled by the bridge, uncapped, and becomes state "interpolated" (verdict
    "interpolated"); the D-378 test is still computed and kept in column d378_test as a record of what it would have
    said. Returns one row per case; changes nothing itself."""
    from utils import model_utils as _mu
    _mu._BOUND_CACHE.clear()
    st = pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
    st.columns = [str(c).lower() for c in st.columns]
    dry_like = ("dry_recorded", "dry_inferred")
    rows = []
    for col in wells.columns:
        k = str(col).lower()
        if k not in st.columns:
            continue
        s_ = st[k].reindex(wells.index)
        h = wells[col]
        pv = provenance[col].reindex(wells.index) if col in provenance.columns else pd.Series(index=wells.index, dtype=object)
        cand = [t for t in s_.index[s_ == "dry_recorded"] if pd.notna(h.get(t)) and pv.get(t) == "interpolated"]
        if not cand:
            continue
        meas = (s_ == "measured")
        ok = meas & meas.shift(1, fill_value=False) & meas.shift(-1, fill_value=False)
        sag = (h - (h.shift(1) + h.shift(-1)) / 2)[ok]
        try:
            bound = _mu.dry_bounds(col)
            bound.index = pd.DatetimeIndex(bound.index).to_period("M")
        except Exception as exc:
            # 1.34.0 (D-387): the bound only feeds the D-378 test kept for the record; the fill does not need it
            warn(f"dry bound for {col} unavailable ({exc}); its one-month dry spells are filled, the D-378 test not recorded")
            bound = pd.Series(dtype=float)
        for t in cand:
            i = s_.index.get_loc(t)
            prev_dry = i > 0 and s_.iloc[i - 1] in dry_like
            next_dry = i + 1 < len(s_) and s_.iloc[i + 1] in dry_like
            if prev_dry or next_dry:
                continue                       # not a one-month spell: never bridged anyway
            b = float(bound.get(t.to_period("M"), np.nan))
            x = float(h.loc[t])
            need = b - x                       # negative: the dip below the bridge that reaching the bound needs
            same = sag[sag.index.month == t.month]
            deepest = float(same.min()) if len(same) else np.nan
            doubtful = np.isfinite(need) and need < 0 and len(same) > 0 and need < deepest
            # 1.34.0 (D-387; Martin 2026-12-27: "I prefer to actually interpolate the values across the 1 month dry
            # gap"): every one-month dry spell takes the straight-line fill between its neighbours, NOT capped at the
            # pipe bottom, and becomes an interpolated month like a missed visit. d378_test keeps what D-378's test said.
            rows.append(dict(well=col, month=t.strftime("%Y-%m"), bridged_m=x, dry_bound_m=b,
                             dip_needed_m=need, deepest_dip_same_month_m=deepest, n_same_month=int(len(same)),
                             d378_test=(("missed" if doubtful else "dry, capped") if np.isfinite(b) else "no bound"),
                             verdict="interpolated", value_m=x))
    _mu._BOUND_CACHE.clear()
    return pd.DataFrame(rows, columns=["well", "month", "bridged_m", "dry_bound_m", "dip_needed_m",
                                       "deepest_dip_same_month_m", "n_same_month", "d378_test", "verdict", "value_m"])


def _excluded_presence(months, names):
    """Measured-month presence (bool) for the excluded study-area dipwells, read
    straight from the raw measured sheet — these wells are deliberately not in
    the cleaned pipeline data, so only their raw presence is shown. Field-
    convention bucketing: a reading on day > 15 belongs to that month, else to
    the previous month."""
    import datetime
    out = pd.DataFrame(False, index=months, columns=[n.lower() for n in names])
    if not DATA_WELL_RECORDS_ODS.exists():
        return out
    g = pd.read_excel(DATA_WELL_RECORDS_ODS, sheet_name="measured",
                      engine="odf", header=None)
    date_cells = {c: g.iat[1, c] for c in range(g.shape[1])
                  if isinstance(g.iat[1, c], (pd.Timestamp, datetime.datetime))}
    want = {n.lower() for n in names}
    mset = set(months)

    bucket = month_bucket          # THE rule, from utils.buckets (T-32)

    for r in range(g.shape[0]):
        wid = g.iat[r, 10] if g.shape[1] > 10 else None
        if not (isinstance(wid, str) and wid.strip().lower() in want):
            continue
        nm = wid.strip().lower()
        for c, d in date_cells.items():
            v = g.iat[r, c]
            if isinstance(v, (int, float)) and pd.notna(v):
                m = bucket(d)
                if m in mset:
                    out.at[m, nm] = True
    return out


def _render_coverage_figure(wells_scope, states):
    """Render the data-coverage figure across all three tiers: 66 reference and
    22 extended wells (cluster-coloured; reference from 03_master_data, extended
    from the Pearson-affinity audit, tagged "(ext)"), then a grey presence-only
    block of the excluded study-area dipwells and the Llyn Rhos-Ddu lake gauge,
    each annotated with its exclusion reason. Off-system points (NF series,
    Aberffraw, pool markers) are not shown. Greyscale-safe via config."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.colors as mcolors
    import matplotlib.dates as mdates
    from matplotlib.patches import Patch
    from matplotlib.lines import Line2D
    from utils.clearfell_common import SCRAPING_DATE, CLEARFELL_DATE

    obs_face = get_obs_state_colours()
    obs_hatch = get_obs_state_hatches()
    GREY = mcolors.to_rgba("#9e9e9e")
    PRESENT = {"measured", "interpolated", "dry_recorded", "dry_inferred", "flooded"}

    # Canonical record start is April 2005; drop the lone March 2005 cell.
    states = states.loc[pd.Timestamp(RECORD_START_DISPLAY):]
    months = states.index
    colmap = {c.lower(): c for c in states.columns}

    # ── tier assembly ────────────────────────────────────────────────────────
    master = pd.read_csv(OUT_DIR / "03_master_data.csv")
    ref_cluster = {str(r["Name_Original"]).lower(): int(r["Cluster"])
                   for _, r in master.iterrows()}
    audit = pd.read_csv(INT_PEAR_AUDIT_SITEWIDE)
    ext_cluster = {str(w).lower(): int(c) for w, c
                   in zip(audit["Well_Normalised"], audit["Best_Match_Cluster"])}

    def first(col):
        return (wells_scope[col].dropna().index.min()
                if col in wells_scope.columns and wells_scope[col].notna().any()
                else pd.NaT)

    rows = []   # (kind, key, cluster, label)
    for cl in sorted(CLUSTER_LABELS):   # D-348: the five groups
        refs = sorted([colmap[w] for w in ref_cluster
                       if ref_cluster[w] == cl and w in colmap], key=first)
        for col in refs:
            rows.append(("ref", col, cl, col.upper()))
        exts = sorted([colmap[w] for w in ext_cluster
                       if ext_cluster.get(w) == cl and w in colmap
                       and w not in ref_cluster], key=first)
        for col in exts:
            rows.append(("ext", col, cl, f"{col.upper()} (ext)"))

    presence = _excluded_presence(months, list(EXCLUDED_STUDY_AREA_WELLS))
    for w, reason in EXCLUDED_STUDY_AREA_WELLS.items():
        rows.append(("excl", w, None, f"{w.upper()} \u00b7 {reason}"))
    lake_col = next((colmap[w] for w in colmap
                     if "llyn" in w or "rhos" in w), None)
    if lake_col is not None:
        rows.append(("lake", lake_col, None,
                     "Llyn Rhos-Ddu \u00b7 non-network"))

    # ── raster ───────────────────────────────────────────────────────────────
    n = len(rows)
    img = np.ones((n, len(months), 4))
    hatch_cells = []
    for i, (kind, key, cl, _) in enumerate(rows):
        if kind in ("ref", "ext"):
            face = mcolors.to_rgba(get_cluster_colour(cl))
            interp = obs_face.get("interpolated")     # solid colour in colour mode
            light = tuple(0.40 * c + 0.60 for c in face[:3]) + (1.0,)  # BW fallback tint
            for j, st in enumerate(states[key].values):
                if st == "measured":
                    img[i, j, :] = face
                elif st == "interpolated":
                    if interp is not None:
                        img[i, j, :] = mcolors.to_rgba(interp)
                    else:
                        img[i, j, :] = light
                        hatch_cells.append((i, j, obs_hatch.get("interpolated", "..")))
                else:
                    img[i, j, :] = mcolors.to_rgba(obs_face.get(st, "#FFFFFF"))
                    if st in obs_hatch:
                        hatch_cells.append((i, j, obs_hatch[st]))
        elif kind == "lake":
            for j, st in enumerate(states[key].values):
                if st in PRESENT:
                    img[i, j, :] = GREY
        elif kind == "excl":
            pres = presence[key].values
            for j, p in enumerate(pres):
                if p:
                    img[i, j, :] = GREY

    # ── render as two plates (reference / extended+excluded) for legibility ──
    legend = [
        Patch(fc="#777777", label="measured (cluster colour)"),
        (Patch(fc=obs_face["interpolated"], label="interpolated (1-month bridge)")
         if "interpolated" in obs_face else
         Patch(fc="#c9c9c9", hatch="..", ec="#404040",
               label="interpolated (1-month bridge)")),
        Patch(fc=obs_face["dry_recorded"], hatch=obs_hatch.get("dry_recorded"),
              ec="#404040", label="dry \u2014 recorded"),
        Patch(fc=obs_face["dry_inferred"], label="dry \u2014 inferred"),
        Patch(fc=obs_face["flooded"], hatch=obs_hatch.get("flooded"),
              ec="#404040", label="flooded"),
        Patch(fc=obs_face["not_found"], ec="#404040", hatch=obs_hatch["not_found"],
              label="not found / lost"),
        Patch(fc=obs_face["inaccessible"], ec="#404040",
              hatch=obs_hatch["inaccessible"], label="inaccessible (buried/blocked)"),
        Patch(fc=GREY, label="excluded / lake gauge (presence only)"),
        Patch(fc="white", ec="#cccccc", label="not read / outside record"),
        Line2D([0], [0], color="black", ls="--", lw=1.0,
               label="intervention dates (2015 scrape, 2017 clearfell)"),
    ]
    x0, x1 = mdates.date2num(months[0]), mdates.date2num(months[-1])
    dx = (x1 - x0) / (len(months) - 1)

    def _plate(sel, out_path, title):
        m = len(sel)
        pos = {orig: k for k, orig in enumerate(sel)}
        sub_img = img[sel, :, :]
        sub_rows = [rows[i] for i in sel]
        sub_hatch = [(pos[i], j, h) for (i, j, h) in hatch_cells if i in pos]
        plot_h = m * 0.135
        top_pad, bot_pad, fig_w = 0.75, 1.05, 8.0
        fig_h = plot_h + top_pad + bot_pad
        left, right = 0.28, 0.80          # fixed margins -> identical x-axis on both plates
        fig = plt.figure(figsize=(fig_w, fig_h))
        ax = fig.add_axes([left, bot_pad / fig_h, right - left, plot_h / fig_h])
        ax.imshow(sub_img, aspect="auto", interpolation="none", extent=[x0, x1, m, 0])
        ax.xaxis_date()
        ax.xaxis.set_major_locator(mdates.YearLocator(2))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.tick_params(axis="x", labelsize=7)
        for (i, j, hatch) in sub_hatch:
            ax.add_patch(plt.Rectangle((mdates.date2num(months[j]) - dx / 2, i), dx, 1,
                                       fill=False, hatch=hatch, edgecolor="#404040",
                                       linewidth=0.0))
        kinds = [k for (k, _, _, _) in sub_rows]
        clusters = [cl for (_, _, cl, _) in sub_rows]
        excl_top = next((i for i, k in enumerate(kinds) if k in ("excl", "lake")), m)
        cl_bounds, prev = [], None
        for i in range(excl_top):
            if clusters[i] != prev:
                cl_bounds.append((i, clusters[i])); prev = clusters[i]
        for start, _ in cl_bounds:
            if start > 0:
                ax.axhline(start, color="black", lw=0.8)
        if excl_top < m:
            ax.axhline(excl_top, color="black", lw=1.4)
        for k, (start, cl) in enumerate(cl_bounds):
            end = cl_bounds[k + 1][0] if k + 1 < len(cl_bounds) else excl_top
            ax.text(1.01, 1 - (start + end) / 2 / m, CLUSTER_LABELS[cl],
                    transform=ax.transAxes, va="center", ha="left",
                    fontsize=8, color=get_cluster_colour(cl), fontweight="bold")
        if excl_top < m:
            ax.text(1.01, 1 - (excl_top + m) / 2 / m, "Excluded /\nnon-network",
                    transform=ax.transAxes, va="center", ha="left",
                    fontsize=8, color="#555555", fontweight="bold")
        ax.set_yticks(np.arange(m) + 0.5)
        ax.set_yticklabels([lbl for (_, _, _, lbl) in sub_rows], fontsize=8)
        ax.set_ylim(m, 0)
        for d in (pd.Timestamp(SCRAPING_DATE), pd.Timestamp(CLEARFELL_DATE)):
            ax.axvline(d, color="black", ls="--", lw=1.0, alpha=0.7)
        fig.legend(handles=legend, loc="lower center", bbox_to_anchor=(0.5, 0.015),
                   ncol=3, fontsize=7, frameon=False)
        ax.set_title(title, fontsize=10)
        ax.margins(x=0)
        render_figure(fig, out_path)
        plt.close(fig)
        saved(f"coverage figure -> {out_path.name}")

    ref_sel = [i for i, (k, _, _, _) in enumerate(rows) if k == "ref"]
    ext_sel = [i for i, (k, _, _, _) in enumerate(rows) if k in ("ext", "excl", "lake")]
    span = f"{months[0]:%b %Y} \u2013 {months[-1]:%b %Y}"
    _plate(ref_sel, INT_COVERAGE_FIGURE_REF,
           "Data coverage: monthly observation state \u2014 reference network\n"
           f"{len(ref_sel)} reference wells, {span}  (Source: 01_data_prep.py)")
    n_ext_only = sum(1 for i in ext_sel if rows[i][0] == "ext")
    _plate(ext_sel, INT_COVERAGE_FIGURE_EXT,
           "Data coverage: monthly observation state \u2014 extended network "
           "and excluded study-area markers\n"
           f"{n_ext_only} extended wells plus excluded dipwells and lake gauge, "
           f"{span}  (Source: 01_data_prep.py)")


def _report_elevation_check(elev_df, src, pet_cmp=None, rain_trend=None, network_counts=None,
                            aod_means=None, coast_line=None, climate_record=None):
    """The ground-source counts report8 §3.1.2 states, read out of the frame just
    written: how many wells take their ground elevation from the DGPS survey, how
    many from the LiDAR DTM, and the total located. The DEM-vs-DGPS comparison that
    1.18.0 emitted here is withdrawn (see the 1.19.0 note): the metadata carries no
    LiDAR sample at a surveyed well that is independent of the survey."""
    from utils.report_numbers_utils import ReportNumbers
    rr = ReportNumbers()
    rr.add("elev_n_dgps", int(src.eq("dgps").sum()), unit="count", note="wells whose ground elevation is the DGPS survey (author and Curreli, 2010)")
    rr.add("elev_n_lidar", int(src.eq("lidar").sum()), unit="count", note="wells whose ground elevation is the LiDAR DTM")
    rr.add("elev_n_total", int(len(elev_df)), unit="count", note="located wells in well_metadata.csv")
    if network_counts:
        # 1.25.0: the classified network's counts (report8 §3.1.1, the abstract), read out of
        # the frames this script has just written rather than derived by a reader from their
        # column geometry (Martin, 2026-09-29: "the values should be traceable to a csv")
        n_ref, n_ext = network_counts
        rr.add("wells_reference_n", int(n_ref), unit="count", note="reference-network wells (columns of 01_wells_reference.csv)")
        rr.add("wells_extended_n", int(n_ext), unit="count", note="extended-network wells (columns of 01_wells_extended.csv)")
        rr.add("wells_classified_n", int(n_ref + n_ext), unit="count",
               note="the classified network: reference + extended; the Llyn Rhos-Ddu gauge is not a dipwell and is not counted")
    if pet_cmp:
        rr.add("pet_trailing_vs_calendar_n_months", pet_cmp["n_months"], unit="count",
               note="well-record months where both the trailing-window (D-036) and the calendar-year Thornthwaite heat index are defined")
        rr.add("pet_trailing_vs_calendar_median_pct", pet_cmp["median_pct"], unit="%",
               note="median of (trailing - calendar)/calendar monthly PET over those months")
        rr.add("pet_trailing_vs_calendar_p05_pct", pet_cmp["p05_pct"], unit="%", note="5th percentile of the same")
        rr.add("pet_trailing_vs_calendar_p95_pct", pet_cmp["p95_pct"], unit="%", note="95th percentile of the same")
        rr.add("pet_trailing_vs_calendar_mean_abs_pct", pet_cmp["mean_abs_pct"], unit="%", note="mean absolute difference")
        rr.add("pet_trailing_vs_calendar_max_abs_pct", pet_cmp["max_abs_pct"], unit="%",
               note="largest absolute monthly difference over the same months (1.32.0, T-49)")
        rr.add("pet_calendar_undefined_n_months", pet_cmp["n_undefined"], unit="count",
               note="well-record months for which the calendar-year form cannot be computed (the year is incomplete): " + pet_cmp["undefined_months"])
    if rain_trend:
        _era = f"{rain_trend['first']}-{rain_trend['last']}"
        _n = (f"OLS of the annual rainfall total on year, RAF Valley, complete calendar years "
              f"only (n={rain_trend['n']}, {_era})")
        rr.add("trend_annual_rain_full_record", rain_trend["slope"], unit="mm/yr", era=_era, note=_n)
        rr.add("trend_annual_rain_full_record_t", rain_trend["t"], unit="", era=_era, note="t-statistic; " + _n)
        rr.add("trend_annual_rain_full_record_p", rain_trend["p"], unit="", era=_era, note="two-sided p; " + _n)
        rr.add("trend_annual_rain_full_record_n", rain_trend["n"], unit="years", era=_era, note=_n)
    if aod_means is not None and len(aod_means):
        # 1.26.0 (T-96): report9 §4.2.1's water-table elevations — each reference well's own
        # mean of 01_wells_clean_maod.csv (one row per well), and their network mean
        _nref = int(len(aod_means))
        rr.add("wt_mean_elev_aod_network_mean", float(aod_means.mean()), unit="m AOD",
               note=f"mean over the {_nref} reference wells of each well's own mean water-table "
                    f"elevation (column means of 01_wells_clean_maod.csv = ground_elev_m + level)")
        for _w, _v in aod_means.sort_values().items():
            rr.add("wt_mean_elev_aod", float(_v), unit="m AOD", well=str(_w),
                   note=f"mean water-table elevation of the well over its record (column mean of "
                        f"01_wells_clean_maod.csv); reference network n={_nref}")
    if coast_line:
        rr.add("coast_eroding_hwm_length_km", coast_line["length_km"], unit="km",
               note=f"length of the committed west-facing Caernarfon Bay high-water polyline "
                    f"(coastline_eroding_hwm.geojson, {coast_line['n_vertices']} vertices) that "
                    f"dist_coast_m is measured to. report8 §3.7.4")
    if climate_record:
        rr.add("raf_valley_record_years", climate_record["years"], unit="years",
               era=f"{climate_record['first']}-{climate_record['last']}",
               note="length of the RAF Valley monthly record in years: days from its first to its "
                    "last month-start in 01_climate.csv, divided by 365.25. report9 record length")
    # 1.29.0 (J-31): the comparison window's ends as ISO dates, for the documents' date fields
    rr.add("comparison_window_start", COMPARISON_WINDOW_START, unit="date",
           note="first calendar month of the comparison window (config.COMPARISON_WINDOW_START, D-337)")
    rr.add("comparison_window_end", REFERENCE_CUTOFF_DATE, unit="date",
           note="last calendar month of record, and of the comparison window (config.REFERENCE_CUTOFF_DATE)")
    rr.add("well_record_start", RECORD_START_DISPLAY, unit="date",
           note="first month of the well-monitoring record (config.RECORD_START_DISPLAY)")
    rr.add("clearfell_month", CLEARFELL_DATE_ISO, unit="date",
           note="the month of the pine clearfell (config.CLEARFELL_DATE_ISO)")
    # 1.30.0: the intervention and era dates, and the (P-PET) detrend window
    _prev = lambda iso: (pd.Timestamp(iso) - pd.DateOffset(months=1)).strftime("%Y-%m-%d")
    rr.add("scraping_month", SCRAPING_DATE_ISO, unit="date", note="the CEH36 dune scrape (config.SCRAPING_DATE_ISO)")
    rr.add("rescraping_month", SCRAPING_DATE_2_ISO, unit="date",
           note="the CEH18 / CEH21 re-scrape (config.SCRAPING_DATE_2_ISO)")
    rr.add("scraping_era_last_month", _prev(CLEARFELL_DATE_ISO), unit="date",
           note="last month of the pure-scraping era: the month before the clearfell (config.CLEARFELL_DATE_ISO)")
    rr.add("clearfell_era_split", CLEARFELL_ERA_SPLIT, unit="date",
           note="first month of the late clearfell era (config.CLEARFELL_ERA_SPLIT, W96/D-141)")
    rr.add("clearfell_early_era_last_month", _prev(CLEARFELL_ERA_SPLIT), unit="date",
           note="last month of the early clearfell era: the month before config.CLEARFELL_ERA_SPLIT")
    rr.add("cwb_detrend_start", DETREND_START, unit="date",
           note="first month of the (P-PET) detrend reference window (config.DETREND_START)")
    rr.add("cwb_detrend_end", DETREND_END, unit="date",
           note="last month of the (P-PET) detrend reference window (config.DETREND_END)")
    if climate_record:
        rr.add("raf_valley_record_first_month", climate_record["first_iso"], unit="date",
               note="first month of the RAF Valley monthly record in 01_climate.csv")
    n = rr.save(OUT_01_REPORT_NUMBERS)
    saved(f"{OUT_01_REPORT_NUMBERS.name} ({n} value(s))")


if __name__ == "__main__":
    banner("01", "Data Preparation", version=__version__)
    make_all_dirs()
    print("Starting Data Preparation Pipeline...")

    locs_raw  = pd.read_csv(DATA_LOCATIONS_RAW)
    wells_raw = pd.read_csv(DATA_WELLS_RAW, header=1)

    # Sanity check
    print("\n" + "=" * 40)
    print("  DATA SANITY CHECK: Metadata vs. Time-Series")
    print("=" * 40)
    locs_raw.columns   = locs_raw.columns.str.strip()
    loc_names          = set(locs_raw["Name"].apply(normalize_well_name))
    well_names_in_data = set(wells_raw.iloc[:, 0].dropna().apply(normalize_well_name))
    missing_in_data    = loc_names - well_names_in_data
    missing_in_locs    = well_names_in_data - loc_names
    if not missing_in_data and not missing_in_locs:
        print("  ✅ SUCCESS: All wells match perfectly between files.")
    else:
        if missing_in_data:
            warn(f"{len(missing_in_data)} wells have locations but no time-series data.")
        if missing_in_locs:
            warn(f"{len(missing_in_locs)} wells have time-series but no location metadata.")
    print("=" * 40 + "\n")

    # Locations
    #
    # ground_elev_m / pipe_top_elev_m are derived here as well as in the
    # elevation export below, so that the many scripts reading 01_locations.csv
    # get the canonical geometry without re-deriving it or reaching back to the
    # raw metadata columns. Both writes use _derive_canonical_geometry(), so
    # there is still exactly one definition. See GEOMETRY_ARCHITECTURE_SPEC.md.
    locs_raw["Match_ID"] = locs_raw["Name"].apply(normalize_well_name)
    locs_out = _derive_canonical_geometry(locs_raw)
    locs_out = locs_out.dropna(subset=["E", "N"]).copy()
    locs_out["in_forest"] = _in_forest(locs_out["E"], locs_out["N"])
    info(f"in_forest: {int(locs_out['in_forest'].sum())} of {len(locs_out)} "
         "wells inside the plantation boundary.")
    _rp = _replant_proximity(locs_out["E"], locs_out["N"])
    locs_out["in_1998_replant"] = _rp["in_1998_replant"]
    locs_out["dist_1998_replant_m"] = _rp["dist_1998_replant_m"]
    locs_out["dist_broadleaf_restock_m"] = _rp["dist_broadleaf_restock_m"]
    locs_out["in_clearfell"] = _rp["in_clearfell"]
    locs_out["dist_clearfell_m"] = _rp["dist_clearfell_m"]
    info(f"replant proximity: "
         f"{int((locs_out['in_1998_replant'] != '').sum())} of {len(locs_out)} "
         "wells inside a 1998 replant block.")
    locs_out.to_csv(INT_LOCATIONS, index=False)

    # Climate
    climate = pd.read_csv(DATA_CLIMATE_RAW)
    climate["Date"] = climate["Unnamed: 0"].apply(parse_met_date)
    climate = climate.set_index("Date")
    # RAINFALL: A MISSING MONTH IS MISSING, NOT DRY.
    #
    # The source marks a month with more than two days unmeasured as "---".
    # Reading that as "0" and then filling any remaining NaN with 0 recorded
    # June 1941 — the ONLY gap in the whole 95-year file — as the driest month
    # in the record. Nothing downstream could see it: the annual table counted
    # twelve complete months for 1941 and averaged 686.3 mm into the long-run
    # mean, where the true total is nearer 734 (June at Valley has a median of
    # 48.1 mm).
    #
    # Left as NaN, the machinery that already exists does the right thing:
    # make_table1_annual_climate counts complete months, flags 1941 with "*",
    # and excludes it from the long-term mean row. Every consumer that spans
    # the gap either slices to the well record (2004 onward) or drops NaN
    # before use — checked across all nine readers of 01_climate.csv on
    # 2026-08-23 (D-070).
    _rain_raw = climate["Rain (mm)"].astype(str).str.strip()
    _rain_missing = _rain_raw.str.contains("---", na=False)
    climate["P_m"] = (
        pd.to_numeric(_rain_raw.where(~_rain_missing), errors="coerce") / 1000
    )
    if int(_rain_missing.sum()):
        _gaps = ", ".join(d.strftime("%b %Y")
                          for d in climate.index[_rain_missing])
        info(f"rainfall: {int(_rain_missing.sum())} month(s) marked missing in "
             f"the source and carried as NaN — {_gaps}")
    t_max_col = "Max Temp ©" if "Max Temp ©" in climate.columns else "Max Temp (C)"
    t_mean = (
        pd.to_numeric(climate[t_max_col], errors="coerce")
        + pd.to_numeric(climate["Min Temp (C)"], errors="coerce")
    ) / 2
    climate["PET"] = thornthwaite_pet_m(t_mean)
    # THE RAIN (2026-12-30, Martin): Llanfaglan's months at Newborough's total, RAF Valley corrected elsewhere
    # (utils/warren_rain.py). Valley's own rain stays in 01_rain_record.csv, and the annual trend below is its.
    valley_rain = climate["P_m"].copy()
    rain_table, rain_k = warren_rain(valley_rain)
    climate["P_m"] = rain_table["P_m"]
    rain_table.to_csv(INT_RAIN_RECORD, float_format="%.6g")
    info(f"rain: Llanfaglan {rain_k['timing_first']:%b %Y} to {rain_k['timing_last']:%b %Y} ({rain_k['n_timing']} months) at Newborough's total "
         f"({rain_k['ratio_total']:.3f} of Valley's); RAF Valley x {rain_k['ratio_total']:.3f} elsewhere")
    climate[["P_m", "PET"]].to_csv(INT_CLIMATE)
    # Annual-rainfall trend over the full record (report9 §4.1.1): complete calendar
    # years only — a year with any missing month (1941) or outside the record drops out.
    from scipy.stats import linregress
    _ann = valley_rain.groupby(climate.index.year).agg(["sum", "count"])
    _ann = _ann[_ann["count"] == 12]
    _lr = linregress(_ann.index.values.astype(float), _ann["sum"].values * 1000.0)
    rain_trend = {"slope": float(_lr.slope), "t": float(_lr.slope / _lr.stderr),
                  "p": float(_lr.pvalue), "n": int(len(_ann)),
                  "first": int(_ann.index.min()), "last": int(_ann.index.max())}
    # 1.28.0 (emit-first, report9): the length of the RAF Valley record, first to last month
    # of the frame just written to 01_climate.csv
    climate_record = {"years": float((climate.index.max() - climate.index.min()).days / 365.25),
                      "first": climate.index.min().strftime("%b %Y"),
                      "first_iso": climate.index.min().strftime("%Y-%m-%d"),
                      "last": climate.index.max().strftime("%b %Y")}
    info(f"annual rainfall trend, complete years {rain_trend['first']}-{rain_trend['last']}: "
         f"{rain_trend['slope']:+.2f} mm/yr, p = {rain_trend['p']:.3f} (n = {rain_trend['n']})")
    # How far the trailing-window heat index (D-036) moves PET from the published
    # calendar-year form over the well record, and where the published form is
    # undefined — the figures report8 §3.1.2 quotes (emitted 1.21.0; they had been
    # typed from a one-off on 2026-08-16).
    _pet_cal = thornthwaite_pet_m(t_mean, heat_index="calendar")
    _span = (climate.index >= pd.Timestamp(RECORD_START_DISPLAY)) & (climate.index <= pd.Timestamp(REFERENCE_CUTOFF_DATE))
    _both = _span & climate["PET"].notna() & _pet_cal.notna() & (_pet_cal > 0)
    _pct = ((climate["PET"] - _pet_cal) / _pet_cal * 100.0)[_both]
    _undef = climate.index[_span & climate["PET"].notna() & _pet_cal.isna()]
    pet_cmp = {"n_months": int(_both.sum()), "median_pct": float(_pct.median()),
               "p05_pct": float(_pct.quantile(0.05)), "p95_pct": float(_pct.quantile(0.95)),
               "mean_abs_pct": float(_pct.abs().mean()),
               "max_abs_pct": float(_pct.abs().max()),     # 1.32.0 (T-49)
               "n_undefined": int(len(_undef)),
               "undefined_months": ", ".join(d.strftime("%Y-%m") for d in _undef)}

    # Wells
    wells = wells_raw.set_index(wells_raw.columns[0]).transpose()

    # ── Month bucketing: assign each reading to the month it represents ────
    # Fieldwork convention: a visit on day 1–15 of month M is the END-of-
    # previous-month reading (represents month M−1). A visit on day 16–31
    # is a within-month reading (represents month M).
    #
    # Example: 01/09/2011 → represents August 2011 → bucket to 2011-08.
    #          31/08/2011 → represents August 2011 → bucket to 2011-08.
    #
    # This ensures the monthly well index aligns with calendar months in
    # the climate record without requiring a compensating lag-1 shift in
    # downstream regressions. HEADLINE_LAG in config.py is set to 0.
    d = pd.to_datetime(wells.index, dayfirst=True, errors="coerce")
    wells.index = month_bucket(d)       # THE rule, from utils.buckets (T-32)
    wells = wells.apply(pd.to_numeric, errors="coerce").groupby(level=0).mean()
    if "NW8" in wells.columns and "NW8b" in wells.columns:
        wells["NW8"] = wells["NW8b"].combine_first(wells["NW8"])
        wells.drop(columns=["NW8b"], inplace=True)
    # Every calendar month gets a row (D-195). A month no visit buckets to had
    # NO row, so the one-month bridge below could not see it and every
    # differencing downstream joined its neighbours as if they were one month
    # apart: June 2005 (7 and 14 June are May, then 20 July) and December 2022
    # (30 Nov, then 1 Feb 2023 = January). A missed visit the workbook keeps as
    # an empty date column (1/10/11, 1/2/17) was bridged; one it omits was not.
    _cal = pd.date_range(wells.index.min(), wells.index.max(), freq="MS")
    _added = _cal.difference(wells.index)
    if len(_added):
        info(f"{len(_added)} calendar month(s) with no visit given a row: "
             + ", ".join(d.strftime("%b %Y") for d in _added))
    wells = wells.reindex(_cal)
    # clean_well_series masks readings deeper than MIN_PHYSICAL_DEPTH = -4.0 m
    # (a safety floor; the deepest plausible water table at Newborough is ~3 m
    # below ground). Positive readings are RETAINED — the slacks regularly
    # flood above pipe top and those readings are real flood-month
    # observations that the SSM and flood-threshold work depend on.
    #
    # Single-month gaps (one missed visit between two measurements) are
    # bridged by linear interpolation; multi-month gaps stay NaN. See
    # utils/data_utils.py for the history of both the depth-floor and the
    # interpolation-limit conventions (the limit was tightened from 3 to 1
    # in the 2026-05-19 Defect E fix). Per-cell provenance is captured in
    # the parallel `provenance` DataFrame and written to
    # INT_WELLS_PROVENANCE.
    provenance = pd.DataFrame(index=wells.index, columns=wells.columns, dtype=object)
    for col in wells.columns:
        cleaned_col, prov_col = clean_well_series(wells[col], return_provenance=True)
        wells[col] = cleaned_col
        provenance[col] = prov_col

    # EVERY well in the cleaned frame, before any record-length threshold.
    # MIN_RECORD_MONTHS (below) and MIN_EXTENDED_MONTHS (the network split) are
    # both admission criteria for the clustering and the SSM, which cannot fit a
    # short record (SSM_MIN_OBS = 30). An analysis that interpolates OBSERVED
    # levels and fits nothing needs neither threshold, and is actively harmed by
    # them: D31/D33/D34/D39/D45 carry 17-18 months of DGPS-surveyed head in the
    # south-east, where the long-record network has no well at all, so they are
    # dropped from all three files and any interpolated surface is left
    # extrapolating exactly where it is weakest. See the INT_WELLS_ALL note in
    # paths.py. Networks, clustering and every beta are unchanged by this file.
    # THE BLACKLIST SURVIVES THE THRESHOLD DROP, because it is not a threshold.
    # EXTENDED_NETWORK_BLACKLIST excludes llyn rhos (a lake surface) and pdfs (a
    # tidal signature) on the ground that neither hydrograph is a water-table
    # response at all — a physical exclusion, not a record-length one. A file
    # that dropped it would put a tidal well into any interpolated water table
    # built from this frame, at the tidal margin, which is the one place such a
    # surface is already weakest.
    _all = wells[[c for c in wells.columns
                  if normalize_well_name(c) not in EXTENDED_NETWORK_BLACKLIST]]
    _all.to_csv(INT_WELLS_ALL)

    wells_clean = wells.dropna(axis=1, thresh=MIN_RECORD_MONTHS)
    wells_clean.to_csv(INT_WELLS_CLEAN)

    # Write the provenance file restricted to the same column set as the
    # cleaned wells file so downstream consumers can index it identically.
    provenance[wells_clean.columns].to_csv(INT_WELLS_PROVENANCE)

    # Network partition (reference / extended) is computed here — BEFORE the
    # observation-state layer — because the coverage figure must cover the full
    # classified network (66 reference + 22 extended), not just the reference-
    # scoped wells_clean. The extended wells live in `wells` with full
    # provenance; they are only dropped from wells_clean by the MIN_MONTHS
    # threshold, which is a reference-network criterion, not an exclusion.
    reference_wells, extended_wells = [], []
    demoted_wells = []   # wells that meet auto-criteria but are not whitelisted
    blacklisted_wells = []  # wells excluded from both networks
    for col in wells.columns:
        series = wells[col].dropna()
        if series.empty:
            continue
        col_norm = normalize_well_name(col)
        if col_norm in EXTENDED_NETWORK_BLACKLIST:
            blacklisted_wells.append(col)
            continue
        meets_reference_criteria = (
            len(series) >= MIN_RECORD_MONTHS
            and series.index.max() >= RECENCY_DATE
        )
        if meets_reference_criteria:
            if REFERENCE_NETWORK_WHITELIST is None or col_norm in REFERENCE_NETWORK_WHITELIST:
                reference_wells.append(col)
            else:
                demoted_wells.append(col)
                if len(series) >= MIN_EXTENDED_MONTHS:
                    extended_wells.append(col)
        elif len(series) >= MIN_EXTENDED_MONTHS:
            extended_wells.append(col)

    wells[reference_wells].to_csv(INT_WELLS_REFERENCE)
    wells[extended_wells].to_csv(INT_WELLS_EXTENDED)

    print(f"Complete. Retained {len(wells_clean.columns)} wells.")
    step(f"Reference: {len(reference_wells)} wells")
    step(f"Extended:  {len(extended_wells)} wells")
    if demoted_wells:
        print(f" -> Demoted to extended (not on reference-network whitelist): "
              f"{len(demoted_wells)} wells  "
              f"[{', '.join(sorted(str(w) for w in demoted_wells))}]")
    if blacklisted_wells:
        print(f" -> Excluded from both networks (blacklist): "
              f"{len(blacklisted_wells)} wells  "
              f"[{', '.join(sorted(str(w) for w in blacklisted_wells))}]")

    # ── Observation-state layer + coverage figure (v1.5.0) ───────────────────
    # Recover the field-comment reasons for absent/special readings (dry,
    # flooded, not-found, inaccessible) from the raw .ods, and build states over
    # the full CLASSIFIED network (reference + extended) plus the Llyn Rhos-Ddu
    # lake gauge, so the coverage figure shows all 88 classified wells, not just
    # the reference-scoped wells_clean. The figure renders if cluster
    # assignments exist (03_master_data.csv is produced downstream, so the figure
    # is deferred on a cold first pass). Purely additive; never breaks data prep.
    lake_cols = [c for c in wells.columns
                 if "llyn" in str(c).lower() or "rhos" in str(c).lower()]
    fig_scope = list(dict.fromkeys(reference_wells + extended_wells + lake_cols))
    try:
        obs_states = _build_observation_states(wells[fig_scope], provenance[fig_scope])
        # The figure needs BOTH downstream inputs: cluster assignments for the
        # reference tier (03_master_data.csv, Script 03) and the extended tier's
        # Pearson-affinity assignments (INT_PEAR_AUDIT_SITEWIDE, Script 06).
        # Guarding on only the first left the second as an unguarded backward
        # dependency: on a cold first pass the read raised inside the try and
        # the whole observation-state layer was skipped with a confusing
        # message, and on a warm re-run it silently used the PREVIOUS run's
        # audit file. Both inputs are now named in the guard.
        _deferred = [n for n, ok in (
            ("03_master_data.csv", (OUT_DIR / "03_master_data.csv").exists()),
            (INT_PEAR_AUDIT_SITEWIDE.name, INT_PEAR_AUDIT_SITEWIDE.exists()),
        ) if not ok]
        if obs_states is not None and not _deferred:
            _render_coverage_figure(wells[fig_scope], obs_states)
        elif obs_states is not None:
            note(f"coverage figure deferred: {', '.join(_deferred)} not yet "
                 "present (assigned downstream); re-run Script 01 after a full "
                 "pipeline pass to render 01_coverage_states.png")
    except Exception as exc:  # observation-state layer must never break data prep
        warn(f"observation-state layer / coverage figure skipped: {exc}")


    # ------------------------------------------------------------------ #
    #  CANONICAL GEOMETRY DERIVATION                                      #
    #                                                                     #
    #  ground_elev_m and pipe_top_elev_m are derived HERE, once, and      #
    #  exported via 01_well_elevations.csv. No downstream script may      #
    #  re-derive them, and none may read DEM_Ground_Elev,                 #
    #  DGPS_Ground_Elev or Pipe_Top_Elev — those are inputs to this       #
    #  script only.                                                       #
    #                                                                     #
    #  Ground source (well_metadata.csv `ground_source`, Martin 2026-08-08):
    #    'lidar' — the 17 wells with no DGPS survey, plus ceh37, ceh40,   #
    #              ceh41, ceh42 which are LiDAR-surveyed by design.       #
    #              ground = DEM_Ground_Elev.                              #
    #    'dgps'  — all others. ground = DGPS_Ground_Elev.                 #
    #                                                                     #
    #  pipe_top_elev_m = ground_elev_m + Upstand_m. The stored            #
    #  Pipe_Top_Elev column is NOT used: it disagrees with the master     #
    #  workbook at L1, and deriving it keeps a single definition.         #
    # ------------------------------------------------------------------ #
    print("\n -> Deriving canonical well geometry...")

    if _WELL_ELEV_FILE.exists():
        elev_df = pd.read_csv(_WELL_ELEV_FILE)
        elev_df.columns = [c.strip() for c in elev_df.columns]
        elev_df["Name_norm"] = (
            elev_df["Name"].astype(str).str.strip()
            .str.lower().str.replace(" ", "").str.replace("_", "")
        )
        elev_df = _derive_canonical_geometry(elev_df)

        src = elev_df["ground_source"].astype(str).str.strip().str.lower()
        n_missing = int(elev_df["ground_elev_m"].isna().sum())
        if n_missing:
            warn(f"{n_missing} wells have no resolvable ground_elev_m")
        print(f"    ground_elev_m resolved for "
              f"{len(elev_df) - n_missing} of {len(elev_df)} wells "
              f"({int(src.eq('lidar').sum())} lidar, {int(src.eq('dgps').sum())} dgps)")

        elev_df.to_csv(INT_WELL_ELEVATIONS, index=False)
        saved(f"{INT_WELL_ELEVATIONS.name}")
        # 1.26.0: 01_report_numbers.csv is written after the maOD conversion and the
        # dist_coast validation below, whose quantities it now also carries
    else:
        elev_df = None
        warn(f"Elevation file not found: {_WELL_ELEV_FILE}")

    # 1.33.0 (D-378): one-month dry spells. Needs the states, the dry depths, the elevations (upstand), wells_clean
    # and its provenance on disk - all written above. The rewrite comes before the maOD conversion, which reads
    # wells_clean.
    if INT_OBSERVATION_STATES.exists() and INT_WELL_ELEVATIONS.exists():
        _d1 = _resolve_one_month_dry(wells, provenance)
        _d1.to_csv(INT_DRY_ONE_MONTH, index=False, float_format="%.4f")
        if len(_d1):
            _st1 = pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
            _lc = {str(c).lower(): c for c in _st1.columns}
            for _, r_ in _d1.iterrows():
                _t = pd.Timestamp(r_["month"] + "-01")
                wells.loc[_t, r_["well"]] = r_["value_m"]
                if r_["verdict"] in ("missed", "interpolated") and str(r_["well"]).lower() in _lc:   # 1.34.0 (D-387)
                    _st1.loc[_t, _lc[str(r_["well"]).lower()]] = "interpolated"
            _st1.to_csv(INT_OBSERVATION_STATES)
            _all = wells[[c for c in wells.columns if normalize_well_name(c) not in EXTENDED_NETWORK_BLACKLIST]]
            _all.to_csv(INT_WELLS_ALL)
            wells_clean = wells[wells_clean.columns]
            wells_clean.to_csv(INT_WELLS_CLEAN)
            wells[reference_wells].to_csv(INT_WELLS_REFERENCE)
            wells[extended_wells].to_csv(INT_WELLS_EXTENDED)
            from utils import model_utils as _mu
            _mu._BOUND_CACHE.clear()
        _vc = _d1["verdict"].value_counts().to_dict() if len(_d1) else {}
        _tc = _d1["d378_test"].value_counts().to_dict() if len(_d1) else {}
        saved(f"{INT_DRY_ONE_MONTH.name}: {len(_d1)} one-month dry spell(s), all filled by the straight line between "
              f"their neighbours and marked interpolated (D-387); D-378's test would have called "
              f"{_tc.get('missed', 0)} missed and capped {_tc.get('dry, capped', 0)}")
    else:
        warn("one-month dry spells not resolved: observation states or elevations missing")

    # ------------------------------------------------------------------ #
    #  maOD CONVERSION                                                    #
    #                                                                     #
    #  Formula:  maOD = ground_elev_m + level                             #
    #                                                                     #
    #  `level` is the value carried in Newborough_Cleaned_For_Model.csv,  #
    #  which is the master workbook's `depth from surface` sheet:         #
    #      level = upstand - dip                                          #
    #  i.e. a signed height relative to the GROUND surface, negative      #
    #  below ground and positive when a slack is ponded. The upstand is   #
    #  already applied on export from the master, so no further upstand   #
    #  term belongs anywhere in the pipeline.                             #
    #                                                                     #
    #  This is the pipe-top conversion, written with the upstand folded   #
    #  in — field readings are dips from the pipe top:                    #
    #      maOD = pipe_top - dip                                          #
    #           = (ground + upstand) - dip                                #
    #           = ground + (upstand - dip)   <- the stored value          #
    #                                                                     #
    #  Sign check: summer maOD < winter maOD (water table deeper in       #
    #  summer). Verified against nw1, ceh2, nw5, ceh14, d15.              #
    # ------------------------------------------------------------------ #
    print("\n -> Converting level series to maOD...")
    aod_means = None
    if elev_df is not None:
        ground_map = (
            elev_df.dropna(subset=["ground_elev_m"])
            .set_index("Name_norm")["ground_elev_m"]
            .to_dict()
        )
        maod_cols = {}
        n_converted = 0
        n_no_elev   = 0
        for col in wells_clean.columns:
            col_norm = normalize_well_name(col)
            ground = ground_map.get(col_norm)
            if ground is not None:
                maod_cols[col] = wells_clean[col] + ground
                n_converted += 1
            else:
                n_no_elev += 1
        if maod_cols:
            wells_maod = pd.DataFrame(maod_cols, index=wells_clean.index)
            wells_maod.to_csv(INT_WELLS_CLEAN_MAOD)
            aod_means = wells_maod[[c for c in reference_wells if c in wells_maod.columns]].mean()
            print(f"    Converted {n_converted} wells to maOD")
            if n_no_elev:
                warn(f"{n_no_elev} wells have no elevation data and are excluded from maOD file")
            saved(f"{INT_WELLS_CLEAN_MAOD.name}")
        else:
            warn("No wells could be converted to maOD — check elevation file contents")
    else:
        print(f"    maOD file not produced — script 19 will fail without it")

    # ------------------------------------------------------------------ #
    #  WELL-TO-COAST DISTANCE VALIDATION                                  #
    #  Regenerate the perpendicular dist_coast_m from the committed       #
    #  eroding-shoreline geometry and validate the committed values       #
    #  against it (was computed out-of-pipeline). Committed values in     #
    #  well_metadata.csv remain canonical; this warns on drift only.      #
    # ------------------------------------------------------------------ #
    print("\n -> Validating well-to-coast distances...")
    coast_line = _validate_dist_coast()
    if elev_df is not None:
        _report_elevation_check(elev_df, src, pet_cmp, rain_trend,
                                network_counts=(len(reference_wells), len(extended_wells)),
                                aod_means=aod_means, coast_line=coast_line,
                                climate_record=climate_record)

    # ------------------------------------------------------------------ #
    #  PIPELINE SCENARIO PARAMETERS                                       #
    #  Writes the consolidated parameter file used by all downstream      #
    #  scenario scripts (09b, 09d, 19, 21). On re-runs, picks up real    #
    #  values from existing upstream outputs (03, 10e, 17); on first      #
    #  run, uses defaults with a flag.                                    #
    # ------------------------------------------------------------------ #
    print("\n -> Writing pipeline scenario parameters...")
    from utils.pipeline_params import write_initial_params
    write_initial_params(wells_clean, climate)

    # ------------------------------------------------------------------ #
    #  Seed site-wide observations CSV (long-format registry of single-  #
    #  value pipeline-produced observations that don't fit the per-      #
    #  cluster schema of pipeline_scenario_params.csv).  Defaults are    #
    #  written here; producer scripts (09a, 16, ...) overwrite their     #
    #  rows downstream.                                                  #
    # ------------------------------------------------------------------ #
    print("\n -> Writing pipeline site observations...")
    from utils.site_observations import write_initial_site_observations
    write_initial_site_observations()

    print("\n=== Script 01 complete ===")
