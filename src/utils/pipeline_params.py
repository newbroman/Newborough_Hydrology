"""
utils/pipeline_params.py
========================
Consolidated scenario parameter file — single source of truth for all
downstream scripts that need per-cluster SSM coefficients, Sy, head
displacement, forestry multipliers, summer climate means, the realised
cluster partition, and the analyst-set tunables for the cluster-validation
diagnostics (Scripts 31 / 31b).

Architecture
------------
Script 01 calls write_initial_params() to create the file with the values
it can compute (summer climate, h_disp, forest flag) over the cluster set
**derived from the committed pipeline partition** — never a hard-coded K.

Later scripts call update_params() to fill in their values:
  - Script 03: β₁, β₂, β₃  (also upserts rows for any realised cluster that
               did not yet exist, so the per-cluster scaffold is seeded from
               the actual partition even on a pristine first run)
  - Script 10e: clearfell_b2_mult, thinning_b2_mult
  - Script 17: Sy

Downstream consumers (09b, 09d, 19, 21, 31, 31b) call load_params() /
get_cluster_ids() to read everything in one place.

The cluster count (K) and the cluster ids are ALWAYS derived from a
pipeline run via get_cluster_ids(); they are never written as a literal
anywhere in the codebase.  The committed partition output
(03_master_data.csv, falling back to 02_cluster_stats.csv or the Script 03
mechanistic table) is the single source of truth for the partition.

The file has a 'source_pass' column:
  - "defaults" — values are placeholders from the initial write
  - "pipeline" — values have been updated by the producing script

If source_pass contains any "defaults" entries, a warning is printed
recommending a second pipeline run.

File location: outputs/01_data_prep/pipeline_scenario_params.csv
"""
from __future__ import annotations

__version__ = "1.33.1"  # 2027-01-01 (changelog 2027-01-01d; defaults_lint after the nightly run): ten fallback defaults refreshed to the committed CSVs. Was "1.33.0"  # 2026-12-30 (D-394, D-395; defaults_lint after the full run): 15 fallback defaults refreshed to the committed CSVs. Was "1.32.0"  # 2026-12-30 (SQ-25): the fallback log follows NRG_OUT_DIR (Script 48k). No value moves. Was "1.31.0"  # 2026-12-27 (D-387 full run, defaults_lint): drawdown_lambda_m 197.8 -> 197.9, coast_delta0_mm_yr -33.21 -> -33.24, coast_reach_L_m 482.0 -> 483.0, clearfell_recovery_mm 117.1 -> 108.2, climate_c_mm_yr 6.77 -> 6.81, wmc3_raw_step_mm -48.4 -> -45.8, wmc3_raw_step_se_mm 62.4 -> 62.7, mech_coastal_5yr_mm -166.05 -> -166.20, mech_coastal_storm_mm -128.05 -> -128.17, clearfell_summer_step_mm 2.0 -> -1.0, baci_coastal_trend_impact_mm_yr 6.9264 -> 6.9602, baci_coastal_trend_edge_mm_yr 5.3206 -> 5.3597, baci_coastal_trend_forest_mm_yr 6.9264 -> 6.9602, baci_coastal_trend_coastal_mm_yr -3.2541 -> -3.1861, baci_coastal_trend_climate_mm_yr 5.0251 -> 5.0652, baci_coastal_trend_farfield_mm_yr 6.9264 -> 6.9602. Fallbacks only; each reads its CSV when present. Was "1.30.0"  # 2026-12-19 (D-378/D-379 full run, defaults_lint): coast_delta0_mm_yr -33.24 -> -33.21, coast_reach_L_m 483 -> 482, climate_c_mm_yr 6.81 -> 6.77, clearfell_recovery_mm 108.2 -> 117.1, clearfell_summer_step_mm -1.0 -> 2.0, wmc3_raw_step_mm -45.8 -> -48.4 (se 62.7 -> 62.4), mech_coastal_5yr_mm -166.20 -> -166.05, mech_coastal_storm_mm -128.17 -> -128.05, baci_coastal_trend_* Impact/Forest/FarField 6.9602 -> 6.9264, Edge 5.3597 -> 5.3206, Coastal -3.1861 -> -3.2541, Climate 5.0652 -> 5.0251. Was "1.29.0"  # 2026-12-15 (D-374 full run, defaults_lint): drawdown_lambda_m 197.5 -> 197.8 (C3 beta_3 0.0863/month with inferred dry months dropped). scrape_offsite_100m_vol unflagged. Was "1.28.0"  # 2026-12-06 (J-55 full run, defaults_lint): drawdown_lambda_m 173.2 -> 197.5 (DRAWDOWN_B_M 5.0 -> 6.5, config 1.155.0: C3 b from NH1/NH2, T-185) and scrape_offsite_100m_vol -27.9 -> -29.7 (09d with that lambda). Was "1.27.0"  # 2026-11-30 (D-354 full run, defaults_lint): the six baci_coastal_trend_* tier trends from 25_14 under the 2010 fit (Impact -13.2172 -> 6.9602, Edge -12.0265 -> 5.3597, Forest -2.5418 -> 6.9602, Coastal -19.8152 -> -3.1861, Climate -12.2846 -> 5.0652, FarField -0.0092 -> 6.9602); mech_coastal_storm_mm -120.61 -> -128.17. Was "1.26.0"  # 2026-11-30 (D-354, defaults_lint): climate_c_mm_yr -0.30 -> 6.81, mech_coastal_5yr_mm -156.40 -> -166.20, coast_delta0_mm_yr -31.28 -> -33.24, coast_reach_L_m 902 -> 483 (the headline coastal fit from 2010). Was "1.25.0"  # 2026-11-27 (D-349 full run, defaults_lint): drawdown_lambda_m 177.3 -> 173.2 (C3o Sy from cluster-level wells, A8) and scrape_offsite_100m_vol -28.2 -> -27.9 (a sustained level, B2). Was "1.24.0"  # 2026-11-27 (D-349 A8): cluster Sy and h_disp from cluster-level wells (In_Cluster_Level; new cluster_level_sy_median(), which Script 20 reads); h_disp's mean depth over RECORD_FIT_START onward. _DEFAULTS["drawdown_lambda_m"] (177.3; about 173.2 expected) is refreshed by defaults_lint after the full run. Was "1.23.0"  # 2026-11-27 (D-348 full run, defaults_lint): drawdown_lambda_m 154.1 -> 177.3 (Script 20 takes the C3o group's Model B beta_3, 0.087) and scrape_offsite_100m_vol -26.1 -> -28.2. Was "1.22.0"  # 2026-11-27 (D-348): REQUESTED_N_CLUSTERS 5 -> 4. Was "1.21.0"  # Hollingham (2026) - 2026-11-27 (D-347 full rerun, defaults_lint): _DEFAULTS["drawdown_lambda_m"] 172.1 -> 154.1
#   (Script 20 takes C3 Western Dune's Model B beta_3, and C3 is re-formed on 2010 onward with 13 wells) and
#   _DEFAULTS["scrape_offsite_100m_vol"] -27.8 -> -26.1 (09d with that lambda).
# 1.20.0  # Hollingham (2026) - 2026-11-23 (J-33, Martin: "option 2"). Adds coast_event_retreat_m
#   = 8.9483, the first-pass fallback for the single-event retreat now that it is MEASURED by Script 40
#   (the 2019-20 winter median displacement) rather than config.COAST_RETREAT_M = 6.0. mech_coastal_storm_mm
#   follows (09f_01 coastal_storm_head_mm, renamed from coastal_6m_storm_head_mm); its value is refreshed
#   from the committed CSV after the run.
# 1.19.0  # Hollingham (2026) - 2026-11-13 (D-332, J-9 phase 2b). defaults_lint after the phase 2b
#   full rerun: _DEFAULTS["drawdown_lambda_m"] 222.3 -> 172.1 (Script 20 now takes C3's Model B beta_3, 0.103/month) and
#   _DEFAULTS["scrape_offsite_100m_vol"] -31.3 -> -27.8 (09d with that lambda; settled by the run's settle pass).
# 1.18.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). The params file carries Model B:
#   new columns alpha and implied_datum_m (DRAINAGE_DATUM - alpha/beta_3, from 03_03) beside the 03_03 betas, and h_disp
#   is measured from the implied datum (implied_datum_m + cluster mean depth), not from DRAINAGE_DATUM, so b3*h_disp is
#   Model B's drainage term. update_beta_coefficients moves h_disp with the datum it writes; load_params returns alpha
#   and implied_datum_m per cluster (0 and DRAINAGE_DATUM for a file written before 1.18.0).
# 1.17.0  # Hollingham (2026) - 2026-10-28. _DEFAULTS["drawdown_lambda_m"] refreshed 222.9 -> 222.3 after the D-281 full rerun (defaults_lint).
# 1.16.0  # Hollingham (2026) - 2026-10-07. _DEFAULTS["uniform_residual_mm_yr"]
#   -11.0 -> -8.5: Script 25 1.33.0 averages the coastal profile over each cluster's wells,
#   which moves the open-dune residual mean Script 37b carries. Comment corrected: the
#   clusters do not agree (spread 14.1 > mean), so the value is applied uniformly by
#   assumption. Key name unchanged (an identifier).
# 1.15.0  # Hollingham (2026) - 2026-09-26. _DEFAULTS["drawdown_lambda_m"]
#   221.3 -> 222.9: Script 20 1.45.0 converts β₃ to per day with config.DAYS_PER_MONTH
#   rather than a typed 30.0 (Martin, "change script 30"). Holds only once Script 20
#   has been rerun; until then defaults_lint reports the committed 221.3. With the
#   longer λ, 09d's off-site scrape bar moves, so scrape_offsite_100m_vol -31.2 -> -31.3.
# 1.14.0  # Hollingham (2026) - 2026-09-26. T-88 / D-200: the WMC3 raw
#   step is no longer a measured off-cut anchor. wmc3_drawdown_mm -> wmc3_raw_step_mm (09f's
#   hollow marker only) with wmc3_raw_step_se_mm beside it; scrape_cone_at_wmc3_mm is the
#   MODELLED drain-cone head at the WMC3 distance, read by 09g (via mechanism_fig_utils)
#   and 37b in place of the raw step.
# 1.13.0  # Hollingham (2026) - 2026-09-25. _DEFAULTS refreshed to the first
#   full run after D-195/D-196 (the monthly-calendar correction and the partition it
#   moved): eighteen fallbacks defaults_lint found stale, among them
#   clearfell_recovery_mm 113.1 -> 108.2 and clearfell_summer_step_mm 50.1 -> -1.0 (scrape_offsite_100m_vol settled at -31.2 on the second run).
# 1.12.0  Hollingham (2026) - 2026-09-11. EXACT ROUND TRIP.
#   EVERY read and write of this store goes through utils/store_io (D-157).
#   This file writes ONE row by reading the whole store and writing the whole
#   store back, and pandas' default C float parser is not correctly rounded, so
#   each write silently moved every OTHER row by up to a few ULP while leaving
#   that row's `updated` and `run_id` asserting it came from an earlier run.
#   Measured 2026-09-11: the next write under the old code would have changed 1
#   line of pipeline_site_observations.csv and 5 of pipeline_scenario_params.csv
#   with nothing recomputed. read_store() parses with float_precision=
#   "round_trip", so a read-modify-write is exact for every untouched row.
#   The reads of OTHER pipeline CSVs here are routed too, because their
#   values are written INTO this store: a value parsed loosely and then stored
#   claims to be the producer's number while differing from it.
# v1.11.1  # Hollingham (2026) — 2026-09-07. default_value(key,
#   record=True): a caller that reads a default only to INITIALISE a table it then
#   resolves from the live CSVs (mechanism_fig_utils.EDGE_DH_MM) passes
#   record=False, so the first S1 activation's six false "fallbacks" at 09g do
#   not recur; the real fallback branches there now record explicitly.
#
# v1.11.0  # Hollingham (2026) — 2026-09-07. Every fallback the
#   module serves is RECORDED: default_value() and the load_params() defaults
#   branch append {script, key, source} to outputs/_run/fallbacks.jsonl, which
#   run_analysis folds into pipeline_provenance.json per step (S1 spec). Until
#   now "a first-pass result is provisional" was prose; a committed output that
#   rests on a default is now a field a gate can read. Values unchanged.
#
# v1.10.0  # Hollingham (2026) — 2026-09-02. Refreshes four
#   fallbacks after the D-115 PE/PW correction and its pipeline run. Two wells
#   exchanging their reading series moves the coastal fit: forest_free /
#   linear_capped goes delta_0 -31.33 -> -31.35 mm/yr and L 895 -> 894 m, and
#   Script 09f's reach profile follows it to -156.75 and -81.05 mm. Small, and
#   defaults_lint failed on every one of them, which is the point of the gate:
#   a stale fallback is worse than none because the console says "default" and
#   the reader believes it.
#
#   THE REACH HAS CONVERGED WITH THE SPRING FIT and that is worth knowing
#   before anyone reads a document about it: forest_free_mam is also 894 m now,
#   where the corpus contrasts an all-season 895 against a spring 894. The
#   contrast is gone, not merely renumbered.
#
# v1.9.0  # Hollingham (2026) — 2026-08-29. Refreshes the two
#   defaults tools/defaults_lint.py found on its first run, both invisible to
#   every gate until it existed. climate_c_mm_yr 0.18 -> -0.10: the SECOND
#   recurrence on this key (see v1.5.0 below), stale nine days as the fit moved,
#   and wrong in sign as well as magnitude. Git history settles that it is a
#   stale mirror of the row its comment names — 0.18 WAS forest_free/
#   linear_capped on 2026-08-18 — and not a mislabelled mirror of full_canopy,
#   which reads 0.17 today and is a trap for anyone checking by value rather
#   than by history. clearfell_summer_step_mm 46.3 -> 50.1, which matched no
#   committed value in the visible window; its neighbour clearfell_recovery_mm
#   was corrected on 2026-08-28 and this one was not.
# v1.8.0  # Hollingham (2026) — 2026-08-29. Refreshes the two
#   mechanism-diagram coastal fallbacks against the committed 09f_01 row 0.
#   mech_coastal_storm_mm -20.99 -> -81.00 follows D-091 (the storm amplitude is
#   now divided by the MEASURED retreat rate). mech_coastal_5yr_mm -145.15 ->
#   -156.65 does NOT: that one had drifted from the committed CSV already, as
#   delta_0 moved, and was found while checking the first. Nothing gates a
#   documented default against the CSV it mirrors — flagged, not built.
# v1.7.0  # Hollingham (2026) — 2026-08-29. Adds
#   coast_retreat_rate_m_yr = 2.3207, the first-pass fallback for the divisor in
#   the coastal edge-drawdown construction now that it is MEASURED by Script 40
#   rather than taken from config.COAST_RETREAT_RATE. D-075 puts results here
#   rather than in a constants file; D-090 is why the value moved.
# v1.6.0  # Hollingham (2026) — 2026-08-22. Adds
#   uniform_residual_mm_yr, the first-pass default for the measured uniform
#   decline that replaces c as Script 37b's uniform driver row (D-057).
#   climate_c_mm_yr is retained: nothing consumes it now, but removing a
#   documented default silently is how a first pass starts failing quietly.
#
# v1.5.0
#   refreshed -6.35 -> 0.18 to match the committed 25_01. It had drifted in sign
#   as well as magnitude, and it now backs a drawn figure element
#   (mechanism_fig_utils' far-field fallback) as well as Script 37b, so a
#   fallback that fires would have drawn a fall where the fit gives a rise —
#   the v1.2.1 lambda lesson, repeated.
#
# v1.4.0 (2026-08-19). D-043: the four
#   far-field fallbacks added in 1.3.0 are removed again with the band they
#   stood in for — farfield_sum_lo_mm_yr, farfield_sum_hi_mm_yr,
#   mech_farfield_lo_5yr_mm, mech_farfield_hi_5yr_mm. A fallback with no live
#   reader is a default waiting to be mistaken for a result. The 1.3.0
#   retirement of mech_climate_20yr_mm STANDS: nothing draws a spatially
#   uniform amplitude on the 09f/09g figures. climate_c_mm_yr is still retained
#   for Script 37b, which reads it.
#
# v1.3.0 (2026-08-19): far-field fallbacks added for the 09f band (D-039,
#   D-042); mech_climate_20yr_mm retired. Superseded in part by 1.4.0.
#
# v1.2.3  # Hollingham (2026) — 2026-08-19. Reads the per-well
#   WTF Sy table from OUT_18_WELL_SY_TABLE; INT_WTF_WELL_SY is retired
#   (D-038). Pure path/symbol change, values identical.
#
# v1.2.2  # Hollingham (2026) — 2026-08-18
# v1.2.2 (2026-08-18): _DEFAULTS gains ceh36_scrape_response_m, so Script 20's
#   fallback for the scrape H0 anchor reads a documented default instead of a
#   published result typed into an except branch.
# v1.2.1 (2026-08-18): _DEFAULTS["drawdown_lambda_m"] refreshed 224.9 -> 228.1 to
#   match the committed 20_report_numbers.csv. A first-pass fallback that has
#   drifted from the value it stands in for is worse than no fallback, because
#   the warning says "default" and the reader assumes it is the documented one.
# v1.2.0 (2026-08-18): the scenario-parameter store keeps full precision.
#   beta_1/2/3, Sy, h_disp, the two B2 multipliers and the summer climate means
#   were rounded to 4 (or 6) decimals on the way IN, so every consumer computed
#   from a truncated number and the loss was invisible - it looked like a
#   display convention sitting in a data store. Rounding belongs at the point of
#   rendering, where the 3-decimal output convention applies; the store carries
#   what the pipeline computed. _DEFAULTS are unchanged: those are documented
#   fallback constants, quoted at the precision they were agreed at.
#   NOTE this moves consumer numbers in the fifth significant figure - Scripts
#   09d, 19, 21 and 37b read these values - so their outputs will differ
#   slightly on the next run. That is the correction, not a side effect.
# Module versioning introduced 2026-08-13 (pre-1.1.0 history via CHANGELOG_delta
# files). Bump on ANY edit, as for pipeline scripts.
# v1.1.1 (2026-08-13): moved `from __future__ import annotations` above the
#   __version__ assignment so the module imports — the v1.1.0 header put the
#   assignment first, which is a SyntaxError ("future import must occur at the
#   beginning of the file") and blocked every script importing pipeline_params.
# v1.1.0 (2026-08-13): __version__ introduced; no functional change.


import os
from pathlib import Path

import numpy as np
import pandas as pd

from utils.store_io import read_store, write_store


def _params_path():
    """Return the path to the pipeline scenario params CSV."""
    from utils.paths import DIR_01
    return DIR_01 / "pipeline_scenario_params.csv"


# ============================================================================
# CLUSTER PARTITION — derived from the pipeline run, never hard-coded
# ============================================================================
# Source priority: the committed partition outputs, most-authoritative first.
# K (the number of clusters) and the cluster ids are read from whichever of
# these a pipeline run has produced; nothing in the codebase asserts "k = 5".
def _partition_sources():
    from utils.paths import (
        INT_MASTER_DATA, INT_CLUSTER_STATS, OUT_03_MECHANISTIC_TABLE,
    )
    return [INT_MASTER_DATA, INT_CLUSTER_STATS, OUT_03_MECHANISTIC_TABLE]


def get_cluster_ids(strict: bool = True, source=None) -> list[int]:
    """Return the realised cluster ids as a sorted list of ints.

    The partition is read from a committed pipeline output (the 'Cluster'
    column of 03_master_data.csv, falling back to 02_cluster_stats.csv or the
    Script 03 mechanistic table).  K therefore always reflects an actual
    clustering run rather than a hard-coded value.

    Parameters
    ----------
    strict : bool
        If True (default), raise FileNotFoundError when no committed
        partition exists — downstream diagnostics must run against a real
        partition, not a literal.  If False, return [] so first-pass writers
        (Script 01, before Script 02 has run) can degrade gracefully.
    source : path-like, optional
        Explicit partition CSV to read instead of the default search order.

    Returns
    -------
    list[int]  e.g. [1, 2, 3, 4, 5]
    """
    candidates = [Path(source)] if source is not None else _partition_sources()
    for path in candidates:
        if Path(path).exists():
            df = read_store(path)
            if "Cluster" not in df.columns:
                continue
            ids = pd.to_numeric(df["Cluster"], errors="coerce").dropna().astype(int)
            if not ids.empty:
                return sorted(ids.unique().tolist())
    if strict:
        searched = ", ".join(Path(p).name for p in candidates)
        raise FileNotFoundError(
            "No committed cluster partition found (searched: "
            f"{searched}). Run the clustering pipeline (Scripts 01–03) first; "
            "the cluster count must come from a pipeline run, not a literal."
        )
    return []


def get_n_clusters(strict: bool = True, source=None) -> int:
    """Return K — the realised number of clusters from the pipeline run."""
    return len(get_cluster_ids(strict=strict, source=source))


# ============================================================================
# DIAGNOSTIC PARAMETERS — Scripts 31 / 31b (cluster-partition validation)
# ============================================================================
# Analyst-set methodology tunables for the cluster-validation diagnostics.
# Housed in this parameters file (not config.py) so every tunable input lives
# in one discoverable place.  These are inputs to the analysis, not values
# produced by a pipeline run.
CV_KNN_K            = 6           # neighbours for spatial weights (Moran, join-count)
CV_N_PERM           = 10000       # permutations for spatial significance tests
CV_EDGE_BUFFER_M    = 50.0        # ± band (m) around the forest boundary => "borderline"
CV_MIN_YEAR_OBS     = 6           # min monthly obs in a year to use it for amplitude
CV_DTW_WINDOW       = 12          # Sakoe-Chiba band (months) for DTW distance
CV_AMPLITUDE_MONTHS = (6, 7, 8, 9)  # months used for the summer-amplitude statistic
CV_RNG_SEED         = 20260625    # fixed seed for reproducible permutation/bootstrap


# ============================================================================
# PARTITION PARAMETER — the clustering target K (an INPUT, fixed by the analyst)
# ============================================================================
# K is the ONE value that must be supplied to the clustering step (Script 02):
# the dendrogram cannot discover it, because automatic selection on silhouette
# peaks at the trivial two-way split (k=2, silhouette 0.46) rather than the five
# physically-distinct hydrogeological clusters (k=5, silhouette 0.40; Ward
# merge-distance and Calinski-Harabasz both support five). The partition is
# therefore analyst-FIXED at five and must never be auto-selected.
#
# This is the single legitimate home for the literal "5": it is the requested
# clustering target. Everything downstream reads the *realised* partition back
# from the committed output via get_cluster_ids() and never re-asserts it.
#
# A run may override the target via the NRG_N_CLUSTERS environment variable
# (e.g. run_analysis.py --clusters N), so the run parameters can request the
# count explicitly; absent that, the documented default applies.
# D-348 (2026-11-27): FOUR. Script 02's Ward linkage ran on 1 - r until 1.21.0; on the Euclidean sqrt(2(1 - r))
# the tree's largest merge-height ratio is at k = 4 (1.55, against 1.08 at k = 5), and every start from 2005 to 2010
# gives the identical k = 4 partition. The note above describes the k = 5 choice it replaces.
REQUESTED_N_CLUSTERS = 4  # analyst-fixed clustering target (D-348; was 5)


def get_requested_n_clusters() -> int:
    """Return the requested clustering target K (input to Script 02).

    Order of precedence:
      1. NRG_N_CLUSTERS environment variable (set by run_analysis.py --clusters
         N or the full-run prompt), if present and a positive integer;
      2. REQUESTED_N_CLUSTERS (the documented analyst default, 5).

    This is the clustering *target*, not the realised partition. Downstream
    scripts read the realised partition with get_cluster_ids() / get_n_clusters().
    """
    import os
    raw = os.environ.get("NRG_N_CLUSTERS")
    if raw is not None:
        try:
            val = int(raw)
            if val >= 2:
                return val
        except (TypeError, ValueError):
            pass
    return REQUESTED_N_CLUSTERS


# ============================================================================
# DEFAULTS — used on first pass before upstream scripts have run
# ============================================================================
_DEFAULTS = {
    "beta_1": 3.5,
    "beta_2": 1.5,
    "beta_3": 0.025,
    "Sy": 0.25,
    "clearfell_b2_mult": 1.10,
    "thinning_b2_mult": 1.05,
    "peak_month": 2,   # February — typical for most clusters
    # --- Reach-figure fallbacks (Script 09f) ---------------------------------
    # Documented Newborough-2026 values used on a first-pass run before the
    # upstream scripts that produce them have executed. Script 09f reads the
    # live CSVs first (20_report_numbers, 25_01_panel_fit_parameters, 09d_01,
    # 10a_report_numbers) and falls back to these with a console warning. Any
    # future script needing these first-pass values should read them via
    # default_value().
    # REFRESHED 2026-08-28 against the committed CSVs. Four of the six below
    # had drifted, and the drift was invisible because these values are only
    # read when the live CSV is missing — a path that, by construction, nobody
    # exercises on a complete run. A fallback that is never taken is never
    # checked, and a fallback that IS taken is taken on the run where nothing
    # else is available to notice.
    #
    # Two of the four matter beyond tidiness. `clearfell_recovery_mm` was 119.6
    # against a committed 113.09 — M31 raised exactly this: Script 37b's
    # clearfell anchor falls back to it with a warning and continues, so a
    # failed CSV read would compute the whole site-integrated footing on a
    # superseded step. And `coast_delta0_mm_yr` / `coast_reach_L_m` were
    # -29.0 / 894, which is the PRE-D-046 parameter block T-18c spent a morning
    # clearing out of the Methods Supplement. Leaving the same pair here as the
    # pipeline's own fallback is how it would have come back.
    "drawdown_lambda_m":        195.7,   # 20_report_numbers.csv (drawdown_lambda);
                                         # 221.3 until Script 20 1.45.0 took β₃ per
                                         # day from config.DAYS_PER_MONTH (2026-09-26)
    "coast_delta0_mm_yr":       -33.21,  # 25_01 forest_free/linear_capped δ₀, from 2010 (D-354);
                                         # -31.28 on the whole record; -29.0 pre-D-046
    "coast_reach_L_m":          478.0,   # 25_01 forest_free/linear_capped L, from 2010 (D-354);
                                         # 902.0 on the whole record; 894.0 pre-D-046
    "scrape_offsite_100m_vol":  -33.4,   # 09d_01 Scraping (off-site 100 m)
                                         # mm w.e./month; was -30.3
    "clearfell_recovery_mm":    56.5,   # 10a ANCOVA_Forest_Impact_clearfell_step
                                         # ×1000 = 113.09; was 119.6 — see M31
    "ceh36_scrape_response_m":  0.1281,  # 09a paired BACI, CEH36 Pure_Scraping vs
                                         # CEH4; the H0 anchor for the scrape-drain
                                         # maps in Script 20
    # --- BACI coastal-drift differentials (D-111, Script 10a) ---------------
    # Impact minus control coastal trend, mm/yr, from 25_14 fit_label
    # full_lincap_canopy. Script 25 runs AFTER Script 10, so 10a reads the live
    # CSV first and falls back to these on a first pass, with a warning.
    # Refreshed from the committed CSV 2026-09-02; reproduce M14_RESULT §3.
    # Refreshed 2026-11-30 (D-354): the coastal fit from 2010 leaves every tier
    # but Coastal beyond the reach, so they share the far-field level (+6.96).
    # Stored as the six TIER TRENDS, not as the eight zone x control
    # differentials: every differential derives from these, so there are six
    # numbers to keep true rather than eight, and a new zone adds none.
    "baci_coastal_trend_impact_mm_yr":   5.44646,
    "baci_coastal_trend_edge_mm_yr":     3.85449,
    "baci_coastal_trend_forest_mm_yr":    5.44646,
    "baci_coastal_trend_coastal_mm_yr":  -4.64326,
    "baci_coastal_trend_climate_mm_yr":  3.56156,
    "baci_coastal_trend_farfield_mm_yr":   5.44646,
    "uniform_residual_mm_yr":  -8.5,    # mean over the open-dune clusters of
                                         # (balanced observed decline − modelled coastal
                                         # gradient), 25_03_cluster_partition.csv. The
                                         # residual decline the footing applies at every
                                         # well BY ASSUMPTION (D-057): the clusters do not
                                         # agree (C3 ≈ 0, C2 −14.6). A CENTRAL ESTIMATE,
                                         # not a resolved rate
    "coast_event_retreat_m":     8.9483,  # Script 40, the 2019-20 winter (Storm Brendan) median
                                         # shore-normal displacement, 40_report_numbers.csv
                                         # winter2019_20_displacement_median_m. The single
                                         # EVENT in h0 = retreat x (delta_0/rate) (J-33).
    "coast_retreat_rate_m_yr":   2.3207,  # Script 40, 2006->2026 on the modern
                                         # common frontage, 20.2 yr. The DIVISOR
                                         # in h0 = retreat x (delta_0/rate).
                                         # Replaces config.COAST_RETREAT_RATE =
                                         # 8.3, which was a six-year window
                                         # (2014-2020) divided into a
                                         # whole-record delta_0 — see D-090. The
                                         # matched value is 3.6x smaller, so h0
                                         # is 3.6x larger; a stale fallback here
                                         # would silently restore the old figure
    "climate_c_mm_yr":           5.28,   # 25_01 forest_free/linear_capped c_mm_yr from 2010 (D-354; -0.30 whole record),
                                         # refreshed 2026-08-19 from the committed
                                         # value; was -6.35, stale by the sign as
                                         # well as the magnitude. NOT a climate
                                         # background and NOT a rate to take abs()
                                         # of: c is not separately identified
                                         # (D-039). Read by Script 37b and by
                                         # mechanism_fig_utils' far-field fallback.
    "wmc3_raw_step_mm":         -45.8,   # 10m WMC3_BACI_DiD_step_2015_scraping ×1000 (raw DiD; NOT resolved, D-200)
    "wmc3_raw_step_se_mm":       62.7,   # 10m WMC3_BACI_DiD_step_2015_scraping_se ×1000
    "wmc3_distance_m":          262.4,   # 09b_01 wmc3 dist_m (CEH36 -> WMC3 separation)
    "scrape_cone_at_wmc3_mm":   -41.0,   # 09f_01 scrape_head_mm interpolated at wmc3_distance_m (MODELLED)
    # --- Mechanism-diagram fallbacks (Script 09g) ----------------------------
    # Edge amplitudes (mm) for the §5.8 mechanism diagrams. Live source is
    # 09f_01_reach_profile.csv ROW 0 (distance 0) — one column per driver —
    # read via mechanism_fig_utils.load_amplitudes(); the scrape off-cut is the
    # MODELLED cone at the WMC3 distance, "scrape_cone_at_wmc3_mm" above. 09g runs after
    # 09f in Phase 17, so these engage only on a partial/interrupted run.
    "mech_forest_standing_mm":  -150.0,  # 09f_01 standing_pine_head_mm
    "mech_coastal_5yr_mm":      -166.05, # 09f_01 coastal_5yr_head_mm (D-354; was -156.40)
    "mech_scrape_cut_rise_mm":   128.09, # 09f_01 scrape_head_mm (CEH36 cut rise)
    "mech_thinned_mm":           -75.0,  # 09f_01 thinned_forest_head_mm
    "mech_coastal_storm_mm":     -128.05, # 09f_01 coastal_storm_head_mm (D-091; J-33 measured event; D-354: was -120.61)
    "clearfell_summer_step_mm":   -78.1,  # 10a ANCOVA_Forest_Impact_clearfell_step_summer x1000
}


def cluster_level_sy_median(sy_df=None):
    """D-349 (A8): {group id (int): median Sy} over each group's cluster-level wells.

    `sy_df` is the WTF per-well table (18_wtf_01_well_sy_estimates.csv: Well, Sy_median); the group and the
    In_Cluster_Level flag are read from 03_master_data.csv, never from the Sy table's own Cluster column, so a
    boundary well or a set-aside well (WMC3) never enters a group's Sy. Returns a pd.Series indexed by group id.
    The one helper Script 20 and this module share for a cluster Sy."""
    from utils.paths import INT_MASTER_DATA, OUT_18_WELL_SY_TABLE
    from utils.cluster_series import in_cluster_level
    if sy_df is None:
        sy_df = read_store(OUT_18_WELL_SY_TABLE)
    master = read_store(INT_MASTER_DATA)
    master = master[in_cluster_level(master)]
    key = master["Name_Original"].astype(str).str.lower().str.replace(" ", "")
    grp = dict(zip(key, pd.to_numeric(master["Cluster"], errors="coerce")))
    g = sy_df["Well"].astype(str).str.lower().str.replace(" ", "").map(grp)
    out = (sy_df.assign(_group=g).dropna(subset=["_group"])
           .groupby("_group")["Sy_median"].median())
    out.index = out.index.astype(int)
    return out


# ============================================================================
# WRITER — called by Script 01
# ============================================================================

def write_initial_params(wells_clean, climate):
    """Write pipeline_scenario_params.csv, using real values where available.

    Called by Script 01 after computing climate and well data.
    Always populates: summer_P, summer_PET, forest flag.

    The cluster set is derived from the committed partition via
    get_cluster_ids(); on a pristine first run (no partition yet) no
    per-cluster rows are written, and Script 03's update_beta_coefficients
    upserts them from the realised partition later in the same run.

    Opportunistically reads from existing upstream outputs:
      - 03_master_data.csv → h_disp, and
        03_03_cluster_mechanistic_coefficients.csv → β₁, β₂, β₃
      - 10e_01_coefficient_shifts.csv → clearfell_b2_mult, thinning_b2_mult
      - 18_wtf_01_well_sy_estimates.csv → Sy

    Parameters
    ----------
    wells_clean : pd.DataFrame
        Clean well depth time series (index=dates, columns=well names).
    climate : pd.DataFrame
        Monthly climate with P_m and PET columns.
    """
    from utils.config import DRAINAGE_DATUM, FOREST_CIDS, BROADLEAF_B2_SUMMER, BROADLEAF_B2_WINTER
    from utils.paths import (
        INT_MASTER_DATA, OUT_03_MECHANISTIC_TABLE,
        OUT_10E_COEFF_SHIFTS, OUT_18_WELL_SY_TABLE, INT_CLUSTER_PEAK_MONTHS,
    )

    # Summer climate means
    summer = climate[climate.index.month.isin([6, 7, 8, 9])]
    summer_P = float(summer["P_m"].mean())
    summer_PET = float(summer["PET"].mean())

    # ── Try to load β coefficients from Script 03 ────────────────────────
    beta_by_cluster = {}
    if OUT_03_MECHANISTIC_TABLE.exists():
        try:
            coeff = read_store(OUT_03_MECHANISTIC_TABLE)
            for _, row in coeff.iterrows():
                cl = int(row["Cluster"])
                beta_by_cluster[cl] = {
                    "b1": float(row["beta_1_recharge"]),
                    "b2": float(row["beta_2_atmospheric_draw"]),
                    "b3": float(row["beta_3_drainage"]),
                    # 1.18.0 (D-332): Model B's intercept and the datum it implies
                    "alpha": _row_alpha(row),
                    "implied_datum_m": _row_implied_datum(row),
                }
            print(f"  Pipeline params: β coefficients loaded from {OUT_03_MECHANISTIC_TABLE.name}")
        except Exception as e:
            print(f"  Pipeline params: could not read β from {OUT_03_MECHANISTIC_TABLE.name}: {e}")

    # ── Try to load peak months from Script 03 ───────────────────────────
    peak_by_cluster = {}
    if INT_CLUSTER_PEAK_MONTHS.exists():
        try:
            pm_df = read_store(INT_CLUSTER_PEAK_MONTHS)
            for _, row in pm_df.iterrows():
                cl = int(row["cluster_id"])
                peak_by_cluster[cl] = int(row["peak_month"])
            print(f"  Pipeline params: peak months loaded from "
                  f"{INT_CLUSTER_PEAK_MONTHS.name}")
        except Exception as e:
            print(f"  Pipeline params: could not read peak months: {e}")

    # ── Determine the cluster set from the pipeline run (never a literal) ─
    clusters = get_cluster_ids(strict=False)
    if not clusters:
        # Pristine first run: no committed partition yet. Fall back to any
        # cluster ids that the upstream per-cluster tables already expose.
        clusters = sorted(set(beta_by_cluster) | set(peak_by_cluster))
    if not clusters:
        print("  Pipeline params: no cluster partition available yet — "
              "per-cluster rows deferred to Script 03 (upsert) on this run.")

    # ── Try to load h_disp from Script 01/03 master data ─────────────────
    h_disp_by_cluster = {}
    if INT_MASTER_DATA.exists() and clusters:
        try:
            from utils.cluster_series import in_cluster_level
            from utils.config import RECORD_FIT_START
            master = read_store(INT_MASTER_DATA)
            master["match"] = master["Name_Original"].str.lower().str.replace(" ", "")
            master = master[in_cluster_level(master)]   # 1.24.0 (D-349 A8): cluster-level wells only
            wells_lower = wells_clean.copy()
            wells_lower.columns = wells_lower.columns.str.lower().str.replace(" ", "")
            # 1.24.0 (D-349): the mean depth over D-347's window, the one the implied datum is fitted on
            wells_lower = wells_lower[wells_lower.index >= pd.Timestamp(RECORD_FIT_START)]
            for cl in clusters:
                cl_wells = master[pd.to_numeric(master["Cluster"], errors="coerce") == cl]["match"].tolist()
                available = [w for w in cl_wells if w in wells_lower.columns]
                if available:
                    mean_depth = wells_lower[available].mean().mean()
                    # 1.18.0 (D-332): displacement above Model B's implied datum
                    _z = beta_by_cluster.get(cl, {}).get("implied_datum_m", DRAINAGE_DATUM)
                    h_disp_by_cluster[cl] = _z + mean_depth
            print(f"  Pipeline params: h_disp loaded from {INT_MASTER_DATA.name}")
        except Exception as e:
            print(f"  Pipeline params: could not read h_disp: {e}")

    # ── Try to load B2 multipliers from Script 10e ───────────────────────
    clearfell_b2 = _DEFAULTS["clearfell_b2_mult"]
    thinning_b2 = _DEFAULTS["thinning_b2_mult"]
    b2_source = "defaults"
    if OUT_10E_COEFF_SHIFTS.exists():
        try:
            from utils.clearfell_common import load_clearfell_b2_multiplier
            cf, thin, _ = load_clearfell_b2_multiplier(verbose=False)
            clearfell_b2 = cf
            thinning_b2 = thin
            b2_source = "pipeline"
            print(f"  Pipeline params: β₂ multipliers loaded "
                  f"(clearfell={cf:.4f}, thinning={thin:.4f})")
        except Exception as e:
            print(f"  Pipeline params: could not read B2 multipliers: {e}")

    # ── Try to load Sy from Script 17 ────────────────────────────────────
    sy_by_cluster = {}
    if OUT_18_WELL_SY_TABLE.exists() and clusters:
        try:
            sy_df = read_store(OUT_18_WELL_SY_TABLE)
            # 1.24.0 (D-349 A8): the group median over its cluster-level wells (In_Cluster_Level in
            # 03_master_data.csv), as scraping_common.load_cluster_params does; never every well in the group.
            sy_median = cluster_level_sy_median(sy_df)
            for cl in clusters:
                if cl in sy_median.index:
                    sy_by_cluster[cl] = float(sy_median[cl])
            print(f"  Pipeline params: Sy loaded from {OUT_18_WELL_SY_TABLE.name} "
                  f"({len(sy_by_cluster)} clusters)")
        except Exception as e:
            print(f"  Pipeline params: could not read Sy: {e}")

    # ── Build rows over the realised cluster set ─────────────────────────
    rows = []
    for cl in clusters:
        beta = beta_by_cluster.get(cl, None)
        h_disp = h_disp_by_cluster.get(cl, None)
        sy = sy_by_cluster.get(cl, None)
        peak = peak_by_cluster.get(cl, None)

        rows.append({
            "Cluster": f"C{cl}",
            "beta_1": float(beta["b1"]) if beta else _DEFAULTS["beta_1"],
            "beta_2": float(beta["b2"]) if beta else _DEFAULTS["beta_2"],
            "beta_3": float(beta["b3"]) if beta else _DEFAULTS["beta_3"],
            "alpha": float(beta["alpha"]) if beta else 0.0,
            "implied_datum_m": float(beta["implied_datum_m"]) if beta else float(DRAINAGE_DATUM),
            "Sy": float(sy) if sy else _DEFAULTS["Sy"],
            "h_disp": (float(h_disp) if h_disp else
                       float((beta["implied_datum_m"] if beta else DRAINAGE_DATUM) - 0.5)),
            "forest": cl in FOREST_CIDS,
            "peak_month": peak if peak else _DEFAULTS["peak_month"],
            "clearfell_b2_mult": float(clearfell_b2),
            "thinning_b2_mult": float(thinning_b2),
            "broadleaf_b2_summer": BROADLEAF_B2_SUMMER,
            "broadleaf_b2_winter": BROADLEAF_B2_WINTER,
            "summer_P": float(summer_P),
            "summer_PET": float(summer_PET),
            "source_beta": "pipeline" if beta else "defaults",
            "source_Sy": "pipeline" if sy else "defaults",
            "source_peak_month": "pipeline" if peak else "defaults",
            "source_b2_mult": b2_source,
            "source_h_disp": "pipeline" if h_disp else "defaults",
            "source_climate": "pipeline",
        })

    df = pd.DataFrame(rows, columns=_PARAM_COLUMNS)
    out_path = _params_path()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_store(df, out_path)

    # Summary
    source_cols = [c for c in df.columns if c.startswith("source_")]
    n_pipeline = sum(1 for c in source_cols if len(df) and (df[c] == "pipeline").all())
    n_defaults = sum(1 for c in source_cols if (df[c] == "defaults").any())
    print(f"  Pipeline params written: {out_path.name} "
          f"({len(df)} clusters, {n_pipeline}/{len(source_cols)} fields from pipeline)")
    if len(df) == 0:
        print("  NOTE: no cluster rows yet (pristine run). They will be "
              "seeded from the realised partition by Script 03; run the full "
              "pipeline twice for canonical values.")
    elif n_defaults > 0:
        default_fields = [c.replace("source_", "")
                         for c in source_cols if (df[c] == "defaults").any()]
        print(f"  NOTE: default values for: {', '.join(default_fields)}. "
              f"Run full pipeline to populate.")
    else:
        print("  All fields populated from pipeline outputs.")

    return out_path


# Canonical column order — also used to seed upserted rows with a stable schema.
_PARAM_COLUMNS = [
    "Cluster", "beta_1", "beta_2", "beta_3", "alpha", "implied_datum_m", "Sy", "h_disp", "forest",
    "peak_month", "clearfell_b2_mult", "thinning_b2_mult",
    "broadleaf_b2_summer", "broadleaf_b2_winter", "summer_P", "summer_PET",
    "source_beta", "source_Sy", "source_peak_month", "source_b2_mult",
    "source_h_disp", "source_climate",
]


def _seed_row(cluster_label: str) -> dict:
    """Default-seeded parameter row for a cluster that does not yet exist.

    Used by update_beta_coefficients() to upsert rows for clusters present in
    the realised partition but missing from a pristine-run params file.
    Non-β fields take _DEFAULTS and are flagged 'defaults' so the standard
    second-pass warning still fires until the producing scripts fill them.
    """
    from utils.config import FOREST_CIDS, BROADLEAF_B2_SUMMER, BROADLEAF_B2_WINTER
    from utils.config import DRAINAGE_DATUM
    cl_int = int(str(cluster_label).lstrip("C"))
    return {
        "Cluster": cluster_label,
        "beta_1": _DEFAULTS["beta_1"], "beta_2": _DEFAULTS["beta_2"],
        "beta_3": _DEFAULTS["beta_3"], "Sy": _DEFAULTS["Sy"],
        "alpha": 0.0, "implied_datum_m": float(DRAINAGE_DATUM),   # 1.18.0: no intercept until Script 03 writes one
        "h_disp": float(DRAINAGE_DATUM - 0.5),
        "forest": cl_int in FOREST_CIDS,
        "peak_month": _DEFAULTS["peak_month"],
        "clearfell_b2_mult": _DEFAULTS["clearfell_b2_mult"],
        "thinning_b2_mult": _DEFAULTS["thinning_b2_mult"],
        "broadleaf_b2_summer": BROADLEAF_B2_SUMMER,
        "broadleaf_b2_winter": BROADLEAF_B2_WINTER,
        "summer_P": float("nan"), "summer_PET": float("nan"),
        "source_beta": "defaults", "source_Sy": "defaults",
        "source_peak_month": "defaults", "source_b2_mult": "defaults",
        "source_h_disp": "defaults", "source_climate": "defaults",
    }


# ============================================================================
# UPDATERS — called by Scripts 03, 10e, 17
# ============================================================================

def _row_alpha(row):
    """Model B's intercept α (m/month) from a Script 03 coefficient row; 0 for a pre-D-332 table."""
    try:
        a = float(row["alpha"])
    except (KeyError, TypeError, ValueError):
        return 0.0
    return a if np.isfinite(a) else 0.0


def _row_implied_datum(row):
    """1.18.0 (D-332): the datum Model B drains to, m below ground: Script 03's implied_datum_m
    (= DRAINAGE_DATUM − α/β₃). Model B is exactly Model A at this datum. Falls back to
    DRAINAGE_DATUM − α/β₃ when the column is absent, and to DRAINAGE_DATUM for a table with no α."""
    from utils.config import DRAINAGE_DATUM
    try:
        z = float(row["implied_datum_m"])
        if np.isfinite(z):
            return z
    except (KeyError, TypeError, ValueError):
        pass
    b3 = float(row["beta_3_drainage"])
    a = _row_alpha(row)
    return float(DRAINAGE_DATUM - a / b3) if (a != 0.0 and b3 > 0) else float(DRAINAGE_DATUM)


def update_beta_coefficients(coeff_df):
    """Update β₁, β₂, β₃ from Script 03's cluster mechanistic table.

    1.18.0 (D-332): also α and implied_datum_m (Model B), and h_disp moves with the datum:
    h_disp is the cluster's mean displacement above the datum, so it shifts by the change in
    implied_datum_m (from DRAINAGE_DATUM on a file written before 1.18.0).

    Upserts: a cluster present in the realised partition (coeff_df) but absent
    from the params file is appended (default-seeded for non-β fields), so the
    per-cluster scaffold is created from the actual partition even on a
    pristine first run — no cluster count is ever assumed.

    Parameters
    ----------
    coeff_df : pd.DataFrame
        Must have columns: Cluster, beta_1_recharge,
        beta_2_atmospheric_draw, beta_3_drainage.
    """
    path = _params_path()
    if not path.exists():
        print(f"  WARNING: {path.name} not found — skipping β update")
        return

    df = read_store(path)
    appended = 0
    for _, row in coeff_df.iterrows():
        cl = f"C{int(row['Cluster'])}"
        mask = df["Cluster"] == cl
        if not mask.any():
            df = pd.concat([df, pd.DataFrame([_seed_row(cl)])], ignore_index=True)
            mask = df["Cluster"] == cl
            appended += 1
        df.loc[mask, "beta_1"] = float(row["beta_1_recharge"])
        df.loc[mask, "beta_2"] = float(row["beta_2_atmospheric_draw"])
        df.loc[mask, "beta_3"] = float(row["beta_3_drainage"])
        # 1.18.0 (D-332): Model B's α and implied datum; h_disp follows the datum.
        from utils.config import DRAINAGE_DATUM
        z_new = _row_implied_datum(row)
        z_old = (pd.to_numeric(df.loc[mask, "implied_datum_m"], errors="coerce")
                 if "implied_datum_m" in df.columns else pd.Series(np.nan, index=df.index[mask]))
        z_old = z_old.fillna(float(DRAINAGE_DATUM))
        df.loc[mask, "h_disp"] = pd.to_numeric(df.loc[mask, "h_disp"], errors="coerce") + (z_new - z_old)
        df.loc[mask, "alpha"] = _row_alpha(row)
        df.loc[mask, "implied_datum_m"] = z_new
        df.loc[mask, "source_beta"] = "pipeline"

    df = df.sort_values("Cluster").reset_index(drop=True)
    df = df[[c for c in _PARAM_COLUMNS if c in df.columns]
            + [c for c in df.columns if c not in _PARAM_COLUMNS]]
    write_store(df, path)
    extra = f" (+{appended} cluster row(s) seeded from partition)" if appended else ""
    print(f"  Pipeline params updated: β coefficients from Script 03{extra}")


def update_b2_multipliers(clearfell_mult, thinning_mult):
    """Update clearfell/thinning β₂ multipliers from Script 10e.

    Parameters
    ----------
    clearfell_mult : float
    thinning_mult : float
    """
    path = _params_path()
    if not path.exists():
        print(f"  WARNING: {path.name} not found — skipping B2 update")
        return

    df = read_store(path)
    df["clearfell_b2_mult"] = float(clearfell_mult)
    df["thinning_b2_mult"] = float(thinning_mult)
    df["source_b2_mult"] = "pipeline"

    write_store(df, path)
    print(f"  Pipeline params updated: β₂ multipliers from Script 10e "
          f"(clearfell={clearfell_mult:.4f}, thinning={thinning_mult:.4f})")


def update_specific_yield(sy_by_cluster):
    """Update per-cluster Sy from Script 17.

    Parameters
    ----------
    sy_by_cluster : dict
        {cluster_id: Sy_value}, e.g. {1: 0.21, 2: 0.29, ...}
    """
    path = _params_path()
    if not path.exists():
        print(f"  WARNING: {path.name} not found — skipping Sy update")
        return

    df = read_store(path)
    for cl_id, sy_val in sy_by_cluster.items():
        cl = f"C{cl_id}" if isinstance(cl_id, int) else cl_id
        mask = df["Cluster"] == cl
        if mask.any():
            df.loc[mask, "Sy"] = float(sy_val)
            df.loc[mask, "source_Sy"] = "pipeline"

    write_store(df, path)
    print(f"  Pipeline params updated: Sy from Script 17 "
          f"({len(sy_by_cluster)} clusters)")


def update_h_disp(h_disp_by_cluster):
    """Update per-cluster h_disp (e.g. after Script 01 re-run with new data).

    Parameters
    ----------
    h_disp_by_cluster : dict
        {cluster_id: h_disp_value}
    """
    path = _params_path()
    if not path.exists():
        print(f"  WARNING: {path.name} not found — skipping h_disp update")
        return

    df = read_store(path)
    for cl_id, h_val in h_disp_by_cluster.items():
        cl = f"C{cl_id}" if isinstance(cl_id, int) else cl_id
        mask = df["Cluster"] == cl
        if mask.any():
            df.loc[mask, "h_disp"] = float(h_val)
            df.loc[mask, "source_h_disp"] = "pipeline"

    write_store(df, path)


def update_peak_months(peak_by_cluster):
    """Update per-cluster peak water-table month from Script 03.

    Parameters
    ----------
    peak_by_cluster : dict
        {cluster_id: peak_month}, e.g. {1: 2, 2: 1, ...}
    """
    path = _params_path()
    if not path.exists():
        print(f"  WARNING: {path.name} not found — skipping peak_month update")
        return

    df = read_store(path)
    for cl_id, pm in peak_by_cluster.items():
        cl = f"C{cl_id}" if isinstance(cl_id, int) else cl_id
        mask = df["Cluster"] == cl
        if mask.any():
            df.loc[mask, "peak_month"] = int(pm)
            df.loc[mask, "source_peak_month"] = "pipeline"

    write_store(df, path)
    print(f"  Pipeline params updated: peak months from Script 03 "
          f"({len(peak_by_cluster)} clusters)")


# ============================================================================
# READER — called by downstream scripts (09b, 09d, 19, 21, 31, 31b)
# ============================================================================

# Where a fallback is recorded when one is served. Under outputs/ so it lives
# with the run (gitignored; run_analysis truncates it at the start of a run and
# reads the lines appended during each step). A failed write never blocks: the
# record is a convenience, the computation is not.
FALLBACK_LOG = Path(os.environ.get("NRG_OUT_DIR") or Path(__file__).resolve().parents[2] / "outputs") / "_run" / "fallbacks.jsonl"


def note_fallback(key, source="default_value"):
    """Record that a documented default was served in place of a live value."""
    try:
        import json as _json, sys as _sys
        from datetime import datetime as _dt
        FALLBACK_LOG.parent.mkdir(parents=True, exist_ok=True)
        with FALLBACK_LOG.open("a", encoding="utf-8") as fh:
            fh.write(_json.dumps({"script": Path(_sys.argv[0]).name if _sys.argv else "?",
                                  "key": str(key), "source": source,
                                  "ts": _dt.now().isoformat(timespec="seconds")}) + "\n")
    except OSError:
        pass


def default_value(key, record=True):
    """Return a documented first-pass default from _DEFAULTS.

    Public accessor so scripts (e.g. Script 09f) can fall back to the
    centralised first-pass defaults without importing the private dict.
    Raises KeyError if the key is not a defined default. By default every call
    is recorded through note_fallback() — calling this IS using a fallback.
    Pass record=False ONLY when the value is a placeholder the caller resolves
    from live CSVs before use (and record the real fallback where it happens).
    """
    if key not in _DEFAULTS:
        raise KeyError(
            f"{key!r} is not a defined pipeline default; "
            f"available: {sorted(_DEFAULTS)}")
    if record:
        note_fallback(key)
    return _DEFAULTS[key]


def _drainage_datum():
    from utils.config import DRAINAGE_DATUM
    return DRAINAGE_DATUM


def load_params(warn_defaults=True):
    """Load the consolidated pipeline scenario parameters.

    Returns
    -------
    dict with keys:
        "clusters" : dict {cname: {b1, b2, b3, alpha, implied_datum_m, Sy, h_disp, forest}}
            (1.18.0, D-332: Model B; h_disp = implied_datum_m + cluster mean depth)
        "clearfell_b2_mult" : float
        "thinning_b2_mult" : float
        "broadleaf_b2_summer" : float
        "broadleaf_b2_winter" : float
        "summer_P" : float
        "summer_PET" : float
        "all_pipeline" : bool — True if no defaults remain

    Raises
    ------
    FileNotFoundError if the params file doesn't exist (pipeline not run).
    """
    path = _params_path()
    if not path.exists():
        raise FileNotFoundError(
            f"{path.name} not found. Run Script 01 (data prep) first.")

    df = read_store(path)

    # Check for remaining defaults
    source_cols = [c for c in df.columns if c.startswith("source_")]
    has_defaults = any((df[c] == "defaults").any() for c in source_cols)

    if has_defaults and warn_defaults:
        default_fields = [c.replace("source_", "")
                         for c in source_cols if (df[c] == "defaults").any()]
        print(f"  WARNING: pipeline_scenario_params.csv contains default "
              f"values for: {', '.join(default_fields)}")
        print("  Run the full pipeline twice for canonical values.")
        for fld in default_fields:
            note_fallback(fld, source="pipeline_scenario_params.csv defaults")

    # Build cluster params dict
    clusters = {}
    peak_months = {}
    for _, row in df.iterrows():
        clusters[row["Cluster"]] = {
            "b1": float(row["beta_1"]),
            "b2": float(row["beta_2"]),
            "b3": float(row["beta_3"]),
            # 1.18.0 (D-332): Model B's intercept and implied datum; h_disp is measured from it
            "alpha": (float(row["alpha"]) if "alpha" in row and pd.notna(row["alpha"]) else 0.0),
            "implied_datum_m": (float(row["implied_datum_m"])
                                if "implied_datum_m" in row and pd.notna(row["implied_datum_m"])
                                else float(_drainage_datum())),
            "Sy": float(row["Sy"]),
            "h_disp": float(row["h_disp"]),
            "forest": bool(row["forest"]),
            "peak_month": int(row["peak_month"]),
        }
        peak_months[row["Cluster"]] = int(row["peak_month"])

    return {
        "clusters": clusters,
        "peak_months": peak_months,
        "clearfell_b2_mult": float(df["clearfell_b2_mult"].iloc[0]),
        "thinning_b2_mult": float(df["thinning_b2_mult"].iloc[0]),
        "broadleaf_b2_summer": float(df["broadleaf_b2_summer"].iloc[0]),
        "broadleaf_b2_winter": float(df.get("broadleaf_b2_winter",
                                             pd.Series([0.87])).iloc[0]),
        "summer_P": float(df["summer_P"].iloc[0]),
        "summer_PET": float(df["summer_PET"].iloc[0]),
        "all_pipeline": not has_defaults,
    }
