"""
utils/config.py
Shared constants for cluster colours, labels, and DEM rendering scale.
All scripts import from here so that palette and scale changes propagate everywhere.

The current partition is k=5 (see 02_clustering.py CLUSTER_PARTITIONING_CONFIG
docstring for the rationale). CLUSTER_COLOURS and CLUSTER_MARKERS keep a C6
entry reserved for future extension, but CLUSTER_LABELS is authoritative for
which cluster IDs are currently in use — downstream code that needs to iterate
over "all clusters" should iterate over CLUSTER_LABELS.keys().
"""

# ── Pipeline version ─────────────────────────────────────────────────────────
# Single canonical version string for the analysis pipeline. build_manifest()
# stamps it into outputs/pipeline_manifest.json, so the manifest, the Methods
# Supplement / SI and the Zenodo release all pin to one string.
#
# This is a RELEASE identifier and moves only at a release. Individual scripts —
# including run_analysis.py — carry their own module __version__ and bump on any
# edit, so a script version ahead of this string is the normal state between
# releases and is not a defect. Adding an output to a script bumps that script
# and nothing else.
#
# Releases are dated. PIPELINE_RELEASE_DATE is the date this release string was
# cut, in ISO form, and travels with it into the manifest so a reader can tell
# which vintage of the pipeline produced a figure without reading a changelog.
# D-228 (2026-10-02): the release line is 0.9 until a paper is submitted (then 1.0.0), and the
# last two parts are the orchestrator's major.minor (run_analysis.py __version__). The same string
# is the git tag (v<PIPELINE_VERSION>), the GitHub release and the Zenodo version. It replaced
# 2.3.0 (2026-08-13), which nothing outside this file and the manifest used.
PIPELINE_VERSION = "0.9.2.23"
PIPELINE_RELEASE_DATE = "2026-10-02"    # ISO date this release string was cut

# ── Module version ───────────────────────────────────────────────────────────
# Version of this config module itself (distinct from PIPELINE_VERSION, the
# release-level string above). Introduced 2026-08-13; pre-1.1.0 history via
# CHANGELOG_delta files. Bump on ANY edit, as for pipeline scripts.
# v1.1.0 (2026-08-13): __version__ introduced; no functional change.
# v1.2.0 (2026-08-16): LCSC_DATA_LIMIT centralised here from three independent
#   module-local declarations (model_utils, Scripts 03 and 08). Value unchanged
#   at 100; see D-016.
# v1.3.0 (2026-08-16): month-wise cluster-stability parameters added (D-030).
# v1.4.2 (2026-08-18): the CEH14 entry in MSL5_EXCLUDED_WELLS carried a pipeline
#   result as a literal — "NSE -3.21" — against the no-hardcoded-values rule,
#   and it had drifted. The reason string now names the condition without the
#   number; the value lives in 08_perwell_nse.csv. Behaviour unchanged.
__version__ = "1.190.0"  # 2027-01-02 (changelog 2027-01-02f; D-371 Note; Martin, NRG coordinator thread, 11:50 UTC): DRAWDOWN_BOREHOLES all lower bounds; DRAWDOWN_B_RANGE_M to 20 m. Was "1.189.0"  # 2027-01-01 (changelog 2027-01-01e; SQ-42; Martin, NRG coordinator thread, 13:58 UTC): WEATHER_LEVEL_SPAN, Script 48w. Was "1.188.0"  # 2027-01-01 (changelog 2027-01-01c; SQ-41; Martin, NRG coordinator thread, 13:28 UTC): the FOREST_LEVEL_* settings of Script 48v. Was "1.187.0"  # 2026-12-31 (changelog 2026-12-31k; SQ-39, SQ-40; Martin, NRG coordinator thread, 19:44 UTC): the FORECAST_2026_* and LEARNT_* settings of Scripts 48t and 48u. Was "1.186.0"  # 2026-12-31 (changelog 2026-12-31i; SQ-38; Martin, NRG coordinator thread, 19:11 and 19:14 UTC): FELLED_BLOCK_WELLS and FELLED_BLOCK_SPLIT, for Scripts 48 and 48s. Additive. Was "1.185.0"  # 2026-12-31 (changelog 2026-12-31h; SQ-37; Martin, NRG coordinator thread, 16:21 and 18:54 UTC): TRANSFER_DISTANCE_BANDS_M and TRANSFER_CORRECTION_MONTHS, for Script 48r. Additive. Was "1.184.0"  # 2026-12-31 (changelog 2026-12-31g; SQ-36; Martin, NRG coordinator thread, 16:06 and 16:10 UTC): RANWELL_PRINTED_ANNUAL_MM, for Script 48q. Additive. Was "1.183.0"  # 2026-12-31 (changelog 2026-12-31f): PAPER_M_FLOOR_FILES takes the 1989-96 figure as two (open ground, forest link). Was "1.182.0"  # 2026-12-31 (changelog 2026-12-31e; Martin, NRG coordinator thread, 14:05 and 14:09 UTC): WEATHER_* for Script 48p, the weather of the test periods. Additive. Was "1.181.0"  # 2026-12-31 (changelog 2026-12-31a; Martin, NRG coordinator thread, 10:12 UTC: "Yes, please add it."): FLOOD_OUTLINE_* for Script 47d's check against the aerial flood outlines. Was "1.180.0"  # 2026-12-31 (changelog 2026-12-31a; Martin, NRG coordinator thread, 07:35 UTC): DEPTH_WATER_* for Scripts 47c and 47d (SQ-35). Was "1.179.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-34; Gemini's review sent by Martin 23:03 UTC): DOME_STORE_* and DOME_SPILL_* for Script 48o. Was "1.178.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-30 to SQ-33; Martin, NRG coordinator thread: "We shouldn't be hiding weaknesses, we should be exploring them"): DOME_JOIN_MAX_M, DOME_CHECK_*, DOME_HOLDOUT_*, DOME_CEILING*, DOME_FRESH_*. Was "1.177.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-28, SQ-29; Martin, NRG coordinator thread: "It needs adding to the pipeline so we can recover it should we need it later"): DOME_*, Script 48m. Additive; no value moves. Was "1.176.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-27; Martin, NRG coordinator thread: "Let's use 3 meters instead of 3.7 meters"): DRAINAGE_DATUM can be set for one process by NRG_FIXED_FLOOR_M; PAPER_M_FLOOR_M (Script 48l). Was "1.175.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-26; Martin, NRG coordinator thread: "it should be a proper test"): FALL_ORIGIN_* (Script 26e). Was "1.174.0"  # 2026-12-30 (D-395: COASTAL_RAIN_MEMORY_HALF_LIFE_MO; changelog 2026-12-30b; SQ-23 to SQ-25; Martin 2026-12-30: "we need to use the clan, faglan rainfall throughout the corpus"): WARREN_RAIN_*, the record that drives every model (utils/warren_rain.py); RAIN_GAUGE_*, Script 48j; RAIN_CHECK_* and RAIN_PEAKS_*, Script 48k. Was "1.173.0"  # 2026-12-29 (changelog 2026-12-29e; D-393, SQ-19, SQ-20; Martin 2026-12-29: "NW11 is on the border, but it's still within the main forest. I don't agree with it being left out."): WELLSET_MAIN_FOREST_10 (NW11 added) and FOREST_*, Script 48g; MOVING_*, Script 48h. Additive: WELLSET_MAIN_FOREST keeps its nine wells until the Paper M redraft enters the document. Was "1.172.0"  # 2026-12-29 (changelog 2026-12-29d; SQ-18; Martin 2026-12-29: "Yes, add the new step"): BALANCE_SHORE_*, Script 48f. Additive; no value moves. Was "1.171.0"  # 2026-12-29 (changelog 2026-12-29d; SQ-14 to SQ-17; Martin 2026-12-29: "Yes, build the one pipeline step covering the one-way flow and the vapor transpiration and lake checks"): BALANCE_*, Script 48e's rules, fixed in the question register before each test was first run. Additive; no value moves. Was "1.170.0"  # 2026-12-29 (changelog 2026-12-29c; SQ-13; Martin 2026-12-29: "yes, register the 2000 rainfall test and build it", then "yes, approve the rule as written"): WET2000_*, Script 39d's decision rule, fixed in the question register before the step was first run. Additive; no value moves. Was "1.169.0"  # 2026-12-29 (changelog 2026-12-29b; D-392 (2); Martin 2026-12-29: "I think we do drop the 7 late starters"): OPEN_SET_NAME, OPEN_SET_LAND_COVER, OPEN_SET_FIRST_READ_BY and OPEN_SET_RANWELL_KEEP, the one open-set rule Paper M is defined on (utils/well_sets.open_set_wells() applies it; Scripts 44, 48, 48b, 48d, 50a, 50b and 51 read it). Additive; no value moves. Was "1.168.0"  # 2026-12-29 (changelog 2026-12-29a; SQ-12; Martin 2026-12-29: "But what we haven't done is look at the 1989 to 96 dry spell along with the 2005 to 2009 wet spell to see what there might be"): EXTREMES_*, Script 39c's decision rule, fixed before the step was first run. Additive; no value moves. Was "1.167.0"  # 2026-12-28 (changelog 2026-12-28m; SQ-11; Martin 2026-12-28: "Build the register and check the January 2018 split medians at the 30 wells with records from January 2010 against all 66"): SPLITEARLY_TOL, Script 48d's materiality tolerance, fixed before the step was first run. Additive; no value moves. Was "1.166.0"  # 2026-12-28 (changelog 2026-12-28l; SQ-10; Martin 2026-12-28: "register the 2005-09 hindcast and build it"): HC0509_START, HC0509_END, HC0509_MIN_MONTHS, HC0509_MIN_OPEN_WELLS and HC0509_NSE_MIN, Script 39b's window and decision rule, fixed before the step was first run. Additive; no value moves. Was "1.165.0"  # 2026-12-28 (changelog 2026-12-28i; D-391; Martin's coordinator card rv22-02, "Fix CEH18"): FIGURE_WELL_FIXED and FIGURE_WELL_TIE_TOL, the figure well Script 48 draws for a set whose median-nearest rule ties (the open dune: CEH18 and D8 equidistant from the median of 50), fixed here as CEH18 by Martin's decision, so Script 48 and tools/fig_well_lint.py read one documented choice and nothing recomputes the tie. Additive; no value moves. Was "1.164.0"  # 2026-12-28 (changelog 2026-12-28a; Martin's coordinator card on the Gemini review of PaperM_JoH v1_13, Q7: "Add it and build the synthetic test"): ESTSYN_* for the new Script 48c, the estimator synthetic test (OLS on monthly changes against Pastas levels + AR(1)), with its materiality and attribution rule fixed before the step was first run. Additive. Was "1.163.0"  # 2026-12-27 (D-387): the PASTAS_ROBUST_TOL comment names Script 48b, the Pastas robustness check's own step (it was Script 50e's E20). Comment only; no value moves. Was "1.162.0"  # 2026-12-27 (changelog 2026-12-27k; Martin, NRG coordinator chat: "the Pastas re-run becomes a pipeline step"): PASTAS_ROBUST_TOL = 0.02 for Script 50e's E20 (utils/pastas_robustness.py), the materiality rule fixed in scratch/pastas_rerun/PLAN.md before any Pastas number was seen. Additive. Was "1.161.0"  # 2026-12-26 (Martin, Paper M v1_137 review Q3: "correct the raw CCW CSV rows"): CCW_CORRECTED_READINGS retired; the WMC3 and NW8 1995-05 1 m errors are corrected in data/ccw_1989_1996_depths.csv itself (data/CCW_1989_1996_PROVENANCE.md), so the correction is applied once. No value moves. Was "1.160.1"  # 2026-12-23 (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation scripts"): comments only - the per-sample factor file is public (data/ukcp18/, paths.UKCP18_SAMPLE_FACTORS) and its derivation is in tools/ukcp18/ (data/ukcp18/README.md). No value moves. Was "1.160.0"  # 2026-12-21 (D-382; Martin approved the Paper M projection draft): UKCP18_BASELINE_FIRST_YEAR/LAST_YEAR (b8110: 1981-2010), Paper M §3.7 fields. Additive. Was "1.159.0"  # 2026-12-20 (Martin, Paper M Table 1: "approve the Table 1 cells, bind 16 km"): LIDAR_DTM_FLOWN_FIRST_YEAR/LAST_YEAR (NRW 2 m DTM, flown 2021-22, report8 §3.1.2); RAF_VALLEY_OSGB_* now read by Script 48. Additive. Was "1.158.0"  # 2026-12-20 (D-382; Martin: "let's not recompute the heat index"): UKCP18_SCENARIOS re-derived from UKCP18 land-prob (Wales, RCP8.5, b8110, Nov-Mar/May-Sep, p50) with Thornthwaite PET at the baseline heat index; UKCP18_PET_METHODS added for Script 50b's method comparison. Was "1.157.0"  # 2026-12-19 (D-379): BOUNDARY_ONE_SIDED_LEVEL = 0.95, CONSENSUS_JACK_N_BOOT = 1000, CONSENSUS_JACK_SEED = 1000 (Script 02's boundary rule: margin significantly above zero by a leave-one-year-out jackknife). BOUNDARY_GAP_BELOW_QUANTILE stays for Script 07's cutoff sweep and the informational gap. Was "1.156.0"  # 2026-12-07 (J-58, T-181; Martin q-2026-12-07-01b-lidar-design "2. As 1, but the 2020-22 WG DTM is the headline (its date is known) and newborough_dem.tif the second row"): LIDAR_DGPS_* for Script 01b's LiDAR-against-DGPS measurement (the DEMs, sampling, outlier and within-tolerance thresholds, the 2010 DGPS survey year of D-182). Additive. Was "1.155.0"  # 2026-12-06 (J-55, T-185/T-180; Martin q-2026-12-06-j55-borehole-b "1. B: C3 = 6.5 m (NH1/NH2), the per-cluster set above; T-180 wedge along the borehole plane"): DRAWDOWN_BOREHOLES, DRAWDOWN_B_BY_CLUSTER (C1 6.5 assigned, C2 3.65 measured, C3 6.5 measured, C4 12.8 assigned lower bound) and DRAWDOWN_B_PROFILE (the 15 -> 2 m wedge, a labelled sensitivity). DRAWDOWN_B_M is now DRAWDOWN_B_BY_CLUSTER[3], the C3 value lambda is built from: 5.0 -> 6.5. Was "1.154.0"  # 2026-12-05 (J-42, card review-2026-12-05-paperC-four-edits): SOURCE_EDGE_BANDS_OPEN_M, SOURCE_EDGE_QUOTE_WELLS (the drained excess by signed distance from the plantation edge, D-356 method note beside them). Additive. Was "1.153.0"  # 2026-12-03 (Martin, coordinator page 07:09Z: "Approve the test"): RECHARGE_WITHIN_FOREST_LABEL, RECHARGE_WITHIN_OPEN_LABEL, the recharge shift within the Western Dune cluster (C3f against C3o). Additive. Was "1.152.0"  # 2026-12-03 (J-40, D-362; Martin: "we need to calculate a per-well value"; "yes, 8 months is fine"): REC_PER_WELL_MIN_FALLS for Script 16's per-well recession ratio; WELLSET_MAIN_FOREST and WELLSET_COASTAL_FOREST, the two forest well sets Paper M names by location (D-362 (3), R3). Additive. Was "1.151.0"  # 2026-12-02 (Martin: "c4 findings should be a pipeline step even if its a sentence, all numbers have to be traceable fields"; J-36): FW_* for Script 56, forest against warren, the rule fixed before the run. Additive. Was "1.150.0"  # 2026-12-01 (Martin: "the interception graphs don't look that much different between periods.... They need to be averaged"): RECHARGE_BOOT, RECHARGE_SEED for the group averages. Additive. Was "1.149.0"  # 2026-11-30 (Martin: "make it a pipeline test. The only things I can see is that the canopy started to close around those dates"): RECHARGE_* for the recharge-shift test (beta_1 before and after the fall, forest against open; the increased-interception reading). Additive. Was "1.148.0"  # 2026-11-30 (Martin: "extend water balance back over the fall"): FALL_WB_* for Script 55 Stage L, the water balance over the 2009 fall, with the forest and boundary rules fixed before the run. Additive. Was "1.147.0"  # 2026-11-30 (Martin: "start with CEH11 and the source fit"): REF_CHECK_* (is an inland reference coast-affected?) and SOURCE_* (where the 2009 drawdown came from: diffusive arrival from the shore, the plantation edge, the 1998 fellings or a free point, against one drop everywhere at once). Additive. Was "1.146.0"  # 2026-11-30 (Martin: "CEH10 is not the best well. It is topped up when the NW4 slack tops up. Ceh8 or ceh9, or 11 would be better"; chose CEH11): CASE_REFERENCES ceh10 -> ceh11 (Script 38 case study). Was "1.145.0"  # 2026-11-30 (D-354, Martin: "Easting"): BACI_DRIFT_DESIGN coastal_free -> easting; the 2010 coastal fit gives no Impact-Forest coastal differential. Was "1.144.0"  # 2026-11-30 (D-354): COASTAL_FIT_START = RECORD_FIT_START, Script 25's headline coastal fit window. Was "1.143.0"  # 2026-11-30 (Martin: "shorten the comparison window to only where all wells have water in them during the summer"): FALL_SENSITIVITY_WINDOWS, FALL_WET_SEARCH_*, FALL_DRY_COUNT_YEARS, FALL_WIN_MIN_* (Script 25, 25_29). Additive. Was "1.142.0"  # 2026-11-30 (Martin: "The fall should be indexed by msl as summer minima are incomplete"; then "present both, which is more honest"): the fall on the mean spring level (MSL_SPRING_MONTHS, MSL_MIN_MONTHS_PER_SPRING, FALL_MIN_SPRINGS) and on the summer minimum beside it (FALL_SUMMER_MONTHS, FALL_MIN_SUMMERS). Was "1.141.0"  # 2026-11-30 (Martin: "Add every number marked into the pipeline"; Paper C replacement): the FALL_* constants of utils/fall_decomposition.py (Script 25 25_23..25_26). Was "1.140.0"  # 2026-11-29 (D-352): BOUNDARY_MARGIN and CORE_MARGIN retired; BOUNDARY_GAP_BELOW_QUANTILE = 0.5 bounds the search for the gap in the consensus margins that sets the boundary wells (Script 02). Was "1.139.0"  # 2026-11-28 (D-348 (4), Martin: "Move the threshold to 0.4"): BOUNDARY_MARGIN 0.25 -> 0.40; CORE_MARGIN = 0.70 marks the core wells on the membership map (Script 02, Paper 1 Figure 5). Was "1.138.0"  # 2026-11-27 (D-347 (4) Note): SPRING_SUMMER_GAP_MIN_YEARS, _LONG_START, _LONG_MIN_YEARS for Script 26d. Was "1.137.0"  # 2026-11-27 (D-349 (12)): PRECANOPY_ANALOGUE {4: 3, 5: 3} (C3f -> C3o). Was "1.136.0"  # 2026-11-27 (D-349 (8)): LANDCOVER_EDGE_M = 50 and LANDCOVER_EDGE_POLYGONS replace LANDCOVER_SET_ASIDE_WELLS (the edge rule). Was "1.135.0"  # 2026-11-27 (D-348): four hydrogeological clusters; five cluster-level groups (C3o, C3f); HYDRO_CLUSTER_LABELS, CLUSTER_SHORT, GROUP_HYDRO_CLUSTER, BOUNDARY_MARGIN, CONSENSUS_*, CLUSTER_SUBGROUP_K, LANDCOVER_SET_ASIDE_WELLS. Was "1.134.0"  # Hollingham (2026) - 2026-11-26 (D-347). RECORD_FIT_START = 2010-01-01: one record window for
#   every partition and model fit (fit_ssm's default, model_utils 1.15.0; Script 02's clustering; the full-record
#   cluster and water-balance series). CLUSTER_HYDRO_WINDOW_START follows it. CLUSTER_LABELS[3] is "C3 (Western Dune)"
#   (Martin: "c3, rename to western dune"); ids and colours unchanged.
# 1.133.0  # Hollingham (2026) - 2026-11-25 (Martin: the shore-clearance date is not known; aerial
#   imagery brackets it between May 2012 and March 2017). E8F_STEP_WINDOW widened from 2014-10..2015-04 to 2012-06..2017-03
#   so Script 50d's E8f estimates the date; the E8f note corrected.
# 1.132.0  # Hollingham (2026) - 2026-11-23 (J-33). COAST_RETREAT_M (6 m) is superseded as the drawn
#   event by the measured 2019-20 winter displacement (coastal_utils 1.1.0); kept as Script 40's comparator.
# 1.131.0  # Hollingham (2026) - 2026-11-23 (J-31 follow-up). DETREND_START / DETREND_END, the (P-PET)
#   reference window, move here from Scripts 00 and 02, which each typed them; values unchanged (2004-12-01, 2025-12-01).
# 1.130.0  # Hollingham (2026) - 2026-11-22 (D-337). The comparison window is January 2018 to February 2026:
#   COMPARISON_WINDOW_START = 2018-01-01, LCSC_DATA_LIMIT 100 -> 98 calendar months, wholly after the December 2017
#   clearfell (Martin 2026-11-22: "Jan 2018 to Feb 2026"). An import-time guard ties the two to REFERENCE_CUTOFF_DATE.
__version_prev__ = "1.129.0"  # Hollingham (2026) - 2026-11-20 (J-23). TRANSFER_R2_TOL, TRANSFER_BIAS_TOL_M: Martin's criterion
#   for the Model B neighbour-transfer test (Script 50 1.29.0), set before the numbers were seen.
# 1.128.0  # Hollingham (2026) - 2026-11-13 (D-333, J-9 phase 2b). D333_WITHDRAWN_NOTE and
#   D333_WITHDRAWN_STATUS: the note and status Scripts 09b, 09d, 19 and 21 attach to the withdrawn beta-multiplier
#   scenarios (pending T-209). Additive.
# 1.127.0  # Hollingham (2026) - 2026-11-12. MODEL_B_BETA3_MIN (D-332, J-9 phase 2): the lower bound
#   on Model B's β₃. Additive; no existing value moves.
# 1.126.0  # Hollingham (2026) - 2026-11-05. WB_* (Script 55 1.0.0, the water-balance residual
#   analysis; spec NRG_spec_water_balance_diagnostic_2026-11-04, D1-D11 signed off). Additive; no existing value moves.
# 1.125.0  # Hollingham (2026) - 2026-11-03. MSL9_BAND_COMMUNITIES retired (Script 26 1.32.0, D-296 retirement
#   pass): MSL9 is no longer banded against the handbook communities. HB_COMMUNITY_TABLE stays (Script 26 asserts it).
#   CROSSING_MIN_YEARS, CROSSING_HORIZON_YEAR, CROSSING_CI retired with Script 14b 2.0.0 (14b 3.0.0 is the 1.x bootstrap).
# 1.124.0  # Hollingham (2026) - 2026-11-02. FLOOD_FREQ_CONTOUR_PCT (Script 11b 1.23.0, D-296): the two
#   flooding-frequency contours of the 11b_04 map, until now literals in the plotting code; additive, no value moves.
# 1.123.0  # Hollingham (2026) - 2026-11-01. CROSSING_MIN_YEARS, CROSSING_HORIZON_YEAR, CROSSING_CI (Script 14b
#   2.0.0, D-294; Martin 2026-11-01 "redo the year of crossing analysis but with a per well count"). Additive.
# 1.122.0  # Hollingham (2026) - 2026-11-01. MSL9_BAND_COMMUNITIES (Script 26 1.28.0, D-293; Martin 2026-11-01
#   "report bands"). Additive.
# 1.121.0  # Hollingham (2026) - 2026-11-01. E19_MIN_MONTHS_PER_YEAR (Script 50 1.22.0, E19, T-133, D-292; Martin
#   2026-11-01 "approve majority of years"). Additive.
# 1.120.0  # Hollingham (2026) - 2026-10-30. MSL9_WINDOW_YEARS, MSL9_MIN_YEARS_IN_WINDOW, MSL9_HANDBOOK_WINDOW_END,
#   HB_COMMUNITY_TABLE (Script 26 1.27.0, T-131, D-291; Martin 2026-10-30 "Put MSL9 in script 26 ... the same spec as the June
#   handbook. Otherwise, we use 7 out of 9. Use the vegetation table from the second edition"). Additive.
# 1.119.0  # Hollingham (2026) - 2026-10-29. FILM_WARREN_CLUSTERS, FILM_DECADE_MONTHS, FILM_WET_DECADE (Script 03 1.29.0,
#   Script 47 1.10.0, T-129, D-289; Martin 2026-10-29 "Script 03", "One run", "Field, not fixed text"). E18_RMSE_CUT_M,
#   E18_BASES, E18_PRIMARY_BASIS (Script 50 1.21.0, T-130, D-290; Martin 2026-10-29 "Yes, rule as proposed"). Additive.
# 1.118.0  # Hollingham (2026) - 2026-10-28. BENCHMARK_MIN_WINDOW_MONTHS (Script 08 1.8.0, D-288). Additive.
# 1.117.0  # Hollingham (2026) - 2026-10-28. E17_CANDIDATES, E17_PRIMARY_CANDIDATE (Script 50 1.20.0, E17, D-287; Martin 04:28 "S"). Additive.
# 1.116.0  # Hollingham (2026) - 2026-10-27. PLACEMENT_LENGTHS_MONTHS (Script 50 1.17.0, E12b, D-282; Martin
#   02:14 "Add the script 50 short record placement test").
# 1.115.0  # Hollingham (2026) - 2026-10-25 (spec NRG_spec_E14_ccw_forest_side_drift_2026-10-25,
#   approved Martin 07:36). Script 53: E14_NEAR_M, E14_SPAN, E14_N_BOOT, E14_SEED, E14_LOO_MIN_PASS,
#   E14_STEP_TAU_MONTHS; Script 54 (spec NRG_spec_E15_dry_year_hysteresis_2026-10-25, approved Martin 07:41):
#   E15_DRY_PCTL, E15_WET_PCTL, E15_LAG_YEARS, E15_WINDOW_MONTHS, E15_SHARE, E15_MIN_WINDOW_COVER,
#   E15_CLUSTERS_JUDGED, E15_MIN_CLUSTERS. Additive only.
# 1.114.0  # Hollingham (2026) - 2026-10-24 (D-275; spec NRG_spec_cluster_gap_filling_2026-10-24). Script 51:
#   DONOR_*, GAPFILL_*. Additive.
# 1.113.0  # Hollingham (2026) - 2026-10-24 (D-274): E13B_SEASON_A_MONTHS, E13B_SEASON_B_MONTHS. Additive.
# 1.112.0  # Hollingham (2026) - 2026-10-24 (D-274; spec NRG_spec_E13b_pet_comparison_2026-10-24). E13b
#   (Script 50 1.14.0): E13B_WINDOW_YEARS, E13B_RESID_SUMMER_MONTHS, E13B_RESID_WINTER_MONTHS (Script 24's seasons),
#   E13B_RESID_WINTER_PHASE. Additive.
# 1.111.0  # Hollingham (2026) - 2026-10-23 (D-273; spec NRG_spec_E13_build_2026-10-23, approved by Martin
#   23:20 "Make e13 a proper step"). E13 (Script 50 1.13.0): E13_EXCESS_SHARE, E13_RMSE_TOL, E13_CLUSTERS,
#   E13_BREAK_WINDOW, E13_MIN_LATER_MONTHS; MIDAS hourly-weather constants for utils/pet_alternatives.py. Additive.
# 1.110.0  # Hollingham (2026) - 2026-10-17 (T-125; spec NRG_spec_paper2_emit_keys_2026-10-17,
#   Martin 22:12 "constant in config"): CURRELI_SD16_SD15B_GAP_M = SD16 - SD15b, derived, not a new value.
# 1.109.0  # Hollingham (2026) - 2026-10-16 (D-268; spec NRG_spec_cluster_vs_well_hindcast_2026-10-16,
#   Martin 11:34): BASIS_TOL_NSE, BASIS_TOL_BIAS_M (Script 50 1.12.0, E12).
# 1.108.0  # Hollingham (2026) - 2026-10-15 (D-266; spec NRG_spec_E8_identified_timescales_2026-10-15,
#   Martin 13:08 "I approve the spec"). TWO_STORE_SHARE_MIN, TWO_STORE_BOUND_TOL (Script 50 1.11.0).
# 1.107.0  # Hollingham (2026) - 2026-10-15. Canopy at the forest wells (Script 41 2.16.0, D-263;
#   spec NRG_spec_canopy_at_wells_2026-10-15): CANOPY_WELL_BUFFER_M, CANOPY_WELL_BUFFER_SENS_M, WELL_CANOPY_TEST_P,
#   WELL_CANOPY_COLLINEAR_R.
# 1.106.0  # Hollingham (2026) - 2026-10-14. E11 (Script 50 1.10.0, D-261): RANWELL_NEED_K1_GRID,
#   RANWELL_NEED_K2_GRID, RANWELL_NEED_K3_GRID, RANWELL_NEED_NSE_TOL, RANWELL_PIPE_FOOT_M, RANWELL_SEASON_WINDOW_YEARS,
#   RANWELL_ANTECEDENT_YEARS, RANWELL_MEMORY_MONTHS - what Ranwell's 1951-53 readings need of the model, and the candidates.
# 1.105.0  # Hollingham (2026) - 2026-10-14. E10 (Script 50 1.9.0, D-260): FORCING_NSE_GAIN, FOREST_FORCING_CLUSTERS,
#   FOREST_FORCING_EDGE_REGION, FOREST_FORCING_BASE_REGION - the forest forcing test's rule and canopy regions.
# 1.104.0  # Hollingham (2026) - 2026-10-13 (Script 47 1.9.0). FILM_LANGS: the languages the film is
#   rendered in. Retired: FILM_OPEN_CLIP_LABEL (now the language table's "open_clip_label").
# 1.103.0  # Hollingham (2026) - 2026-10-10. ASYM_MIN_PAIRS, ASYM_ALPHA and MONTHS_PER_YEAR for
#   Script 48 1.6.0's reversion-time diagnostics (T-119, D-255; Martin 17:06: 24 pairs, p < 0.05);
#   PRECANOPY_ANALOGUE (D-254: C3 for C4, C2 for C5) for Script 44 1.12.0's pre-planting sensitivity (T-122);
#   PRECANOPY_PLANTING_YEARS, PRECANOPY_CLOSURE_YEARS, PRECANOPY_W_TAILS, PRECANOPY_SLOW_STARTS_DAYS and
#   PRECANOPY_SHARE_STARTS for Script 50 1.8.0's E8g (T-121).
# 1.102.0  # Hollingham (2026) - 2026-10-10. RANWELL_ELEVATED_K_SIGMA and WET_YEAR_PMINUSPET_PCTL:
#   the rules behind report9 SS4.14.2 "elevated" and SS4.8.1 "wet years" (Martin: "3 i, 4").
# 1.101.0  # Hollingham (2026) - 2026-10-10. R2_SPREAD_PCTL: the percentiles of per-well SSM R2
#   report9 SS4.9.2 quotes across the open-dune wells (Martin: "2 a").
# 1.100.0  # Hollingham (2026) - 2026-10-10. PFLOOD_EXAMPLE2_CLUSTERS and PFLOOD_EXAMPLE2_H0_M:
#   report9 §4.7's worked P_flood example (C3 against C2 at 1.0 m), so Script 11b can emit it (emit-first,
#   spec NRG_spec_emit_first_report9_2026-10-09).
# 1.99.1  # Hollingham (2026) - 2026-10-08 (D-244). Comment only: the Paper 1 SI
#   section is S8.2 (was S9.2; SI S7 deleted). No value changes.
# 1.99.0  # Hollingham (2026) - 2026-10-06 (spec NRG_spec_handbook_levels_2026-10-06, D-242).
#   HB_*: the Sand Dune Managers Handbook v2 (Denning et al., 2024, Table 2) dune-slack levels - the
#   mean spring levels HB_SD15b_MSL / HB_SD16_MSL drawn on the spring-level (MSL5) series (Script 26),
#   and the summer minima / winter maxima as a sensitivity beside Curreli (Script 11b) - and HB_SOURCE.
#   Additive: no existing constant changes value.
# 1.98.0  # Hollingham (2026) - 2026-10-06 (T-109). SURVEY_*: the reduced field round
#   (tools/survey_round.py) - must-keep extras, cluster-cover tolerances, train/test splits, and the
#   walking-time calibration (Martin: the full round of all wells took 10 hours). Additive.
# 1.97.0  # Hollingham (2026) - 2026-10-04 (changelog 2026-10-04d). MP_ACHIEVABLE_MAX and
#   MP_MARGINAL_MAX: the m_P class edges of the report's achievability scheme (Conclusion 6), lifted out of
#   Script 11c so the Forecaster (11b) draws the same three classes (Martin, 2026-10-04: "Align the tool to
#   the report"). No value moves. BACI_HAC_MAXLAGS_MONTHS: the Newey-West lag window for the clearfell
#   ANCOVA's autocorrelation-robust errors (D-240; Script 10a 1.21.0).
# 1.96.0  # Hollingham (2026) - 2026-10-04 (T-97, D-239). END_STATE_OPEN_DUNE_COUNTERPART and CANOPY_ON_MONTHS;
#   END_STATE_OPEN_DUNE_COUNTERPART: the open-dune end state of a clearfell, cluster basis (Script 19).
# 1.95.0  # Hollingham (2026) - 2026-10-03 (T-99). DATUM_AOD_SWEEP_* and DATUM_AOD_NONPOS_CHECK_M
#   (Script 03 1.25.0: D-163's datum fixed in elevation, emitted). Additive.
# 1.94.0  # Hollingham (2026) - 2026-10-03 (D-236). E8F_* (Script 50 E8f, the 2014/15 shore
#   clearance step; the rule fixed before the run) and FOREST_FLOOR_GROUP_TEST_P (Script 44 1.9.0). Additive.
# 1.93.0  # Hollingham (2026) - 2026-10-02 (D-235). E8E_* (Script 50 E8e, felling north of NW9 and its
#   regrowth; the rule fixed before the run). Additive.
# 1.92.0  # Hollingham (2026) - 2026-10-02 (D-234). E8D_* (Script 50 E8d, rain event structure;
#   the rule fixed before the run). Additive.
# 1.91.0  # Hollingham (2026) - 2026-10-02 (D-232). CHANGE_* and SURFACE_* (Script 50 E8b and
#   E8c, the rule fixed before the run). Additive.
# 1.90.0  # Hollingham (2026) - 2026-10-02 (D-231). TWO_STORE_* (Script 50 E8, the rule fixed
#   before the run). Additive.
# 1.89.0  # Hollingham (2026) - 2026-10-02 (D-228). PIPELINE_VERSION 2.3.0 -> 0.9.2.23,
#   PIPELINE_RELEASE_DATE 2026-10-02: the release string, the tag, the GitHub release and Zenodo agree.
# 1.88.0  # Hollingham (2026) - 2026-10-01 (D-225). RECLEN_DATUM_NSE_TOL. Additive.
# 1.87.0  # Hollingham (2026) - 2026-10-01 (D-222). RECLEN_LENGTHS_MONTHS,
#   RECLEN_MIN_FIT_MONTHS, RECLEN_STABLE_TOL: the record-length experiment (Script 50). Additive.
# 1.86.0  # Hollingham (2026) - 2026-10-01 (D-217). MODEL_AB_SPLIT_DATE and
#   MODEL_AB_MIN_TEST_MONTHS: the split-sample test of Model A against Model B in Script 48 1.4.0
#   (each form fitted on one side of the split and free-run over the other). Additive.
# 1.85.0  # Hollingham (2026) - 2026-09-30. DATUM_RAW_DEPTH_M: the zero datum (raw depth
#   below ground, no drainage base) at which Script 03 1.22.0 fits the cluster centroids into
#   03_19_datum_zero_fit.csv, so the report8 SS3.4 statement about fitting on raw depth cites a
#   committed value (Martin 2026-09-30, "make a 0 datum csv"). No existing value moves.
# 1.84.0  # Hollingham (2026) - 2026-09-30. SCRAPE_PAIR_TREATMENT / SCRAPE_PAIR_CONTROL
#   (CEH36 scraped April 2015, CEH4 its paired control) and MSL5_SCRAPE_PAIR_FIRST_WINDOW_END: the
#   first MSL5 window-end carrying two post-scrape springs. The window ends at the last window-end
#   before SCRAPING_DATE_2_ISO. Script 26 1.22.0 summarizes the pair on it (report9 SS4.5.4).
# 1.83.0  # Hollingham (2026) - 2026-09-30. WTF_EVENT_MIN_RISE_M, WTF_EVENT_MIN_NET_RECH_M,
#   WTF_EVENT_SY_MIN, WTF_EVENT_SY_MAX: the Approach B event rules, until now per-script locals and
#   literals in Scripts 17 and 18 (report9 §4.2.4 quotes them). Values unchanged.
# 1.82.0  # Hollingham (2026) - 2026-09-30. PFLOOD_EXAMPLE_CLUSTER and
#   PFLOOD_EXAMPLE_H0_M: the cluster and starting depth of report8 §3.6.3's worked P_flood example,
#   which Script 11b now emits from the committed threshold equations (Martin: the example is
#   corrected to the 4-month horizon and traced). Additive.
# 1.81.0  # Hollingham (2026) - 2026-09-29. T-96, the second emit batch (Martin:
#   "continue your work"): the constants that were typed in scripts or prose and that the report's
#   remaining un-traced numbers depend on - SLACK_FLOW_TURN_REPORT_DEG, DRAWDOWN_K_RANGE_MDAY,
#   DRAWDOWN_B_RANGE_M, CCW_ANNUAL_RANGE_DAVY_2010_M (+_SD_M), SHORELINE_1899_GEOREF_RMSE_M,
#   PLANTATION_AREA_HA, PEARSON_DELTA_SENS, MSL5_WET_STEP_WINDOW_END. Additive; the two literature
#   values and the provenance value are named as such beside their definitions.
# 1.80.0  # Hollingham (2026) - 2026-09-29. FILM_FRAMES_PER_MONTH (Script 47 1.8.0:
#   three seconds a year, Martin), and FILM_AUDIO_BITRATE 160k -> 96k (Martin: "is there a way of
#   compressing it" — the audio was two thirds of the file; the video streams at under 100 kb/s).
# 1.79.0  # Hollingham (2026) - 2026-09-29. Script 47 1.7.0 (Martin: the January
#   note removed, the pad data-driven): FILM_PAD_RATIOS, FILM_PAD_DRIVER_PCT, FILM_PAD_REST, FILM_PAD_SPREAD.
#   Retired: FILM_NOTE_F_LOW_HZ, FILM_NOTE_F_HIGH_HZ, FILM_NOTE_SCALE, FILM_NOTE_FLOOR, FILM_NOTE_DECAY_S,
#   FILM_MIX_NOTE (Script 47 alone read them).
# 1.78.0  # Hollingham (2026) - 2026-09-29. Script 47 1.6.0 (spec
#   NRG_spec_script47_v1_6_2026-09-29, Martin: treatment B, "the museum label", with the atlas photo on the
#   title slide and the frames on the same ground): FILM_SLIDE_BG replaces the FILM_SLIDE_TOP / FILM_SLIDE_FOOT
#   gradient (both retired); FILM_TITLE_FAMILY, FILM_COL_BAR, FILM_MARGIN, FILM_TEXT_MEASURE, FILM_FOOTER_PT,
#   FILM_TRACE_SMOOTH_MONTHS, FILM_COL_TRACE_LINE, FILM_COL_TRACE_FILL, FILM_TITLE_PHOTO_FRAC,
#   FILM_TITLE_PHOTO_FEATHER.
# 1.77.0  # Hollingham (2026) - 2026-09-29. Script 47 1.5.0 (spec NRG_spec_script47_v1_5_2026-09-29,
#   settled by ear over nineteen samples): the surf wash retired for the FLOOD TONE (FILM_FLOOD_TONE_*,
#   FILM_MIX_FLOOD_TONE) and the WINTER BREATH added (FILM_BREATH_*, FILM_MIX_BREATH); FILM_MIX_CHORD
#   0.16 -> 0.24. Retired: FILM_WASH_HARMONIC, FILM_WASH_SEMITONES, FILM_WASH_BANDWIDTH_HZ,
#   FILM_WASH_SURGE_S, FILM_WASH_FLOOR_PCT, FILM_MIX_WASH (Script 47 alone read them).
#   FILM_WASH_PAN_WIDTH stays: the flood tone inherits the surf's stereo place.
# 1.76.0  # Hollingham (2026) - 2026-09-29. S1_* constants for tools/sentinel1_wet_floor.py
#   (T-94, the Sentinel-1 radar read: the STAC source, the orbit, the speckle window, the S2 pairing window
#   and the calibration references). Additive.
# 1.75.0  # Hollingham (2026) - 2026-09-29. WET_AREA_* forest constants for the --forest
#   diagnostic (T-78, D-210): the polygons, the clearfell open-from date, the edge band and ride buffer, and the
#   phase-29 floor rule (WET_AREA_FLOOR_*, one copy for --forest and warren_flood_prep).
# 1.74.0  # Hollingham (2026) - 2026-09-29. FOREST_CHANNEL_LINES, FLOOR_RELIEF_RADIUS_M,
#   FOREST_FLOOR_FIG_SEED, FOREST_LITTER_MAX_M, PREPLANT_WINDOW, PREPLANT_BETA3_P_MAX (Script 44 1.6.0 Q5, T-72, D-209; Martin: one channel, along the village-to-beach
#   road between CEH14 and CEH13 and a little beyond = Features.kml "Line 23").
# 1.73.0  # Hollingham (2026) - 2026-09-29. SLACK_FLOOR_BASELINE_CLUSTERS (Script 44
#   1.4.0 Q4, T-71, D-208; Martin: baseline (a), the open-dune clusters at or beyond the coastal reach).
# 1.72.0  # Hollingham (2026) - 2026-09-28. SD15b_REC / SD16_REC carry a
#   scrape's water-table BENEFIT (0.14 / 0.22 m), not its excavation depth (Martin: depth and benefit differ).
#   OBS_STATE_COLOURS['flooded'] #2C7FB8 -> #17BECF, distinct from the C1 cluster blue (Script 01 coverage figures, T-92).
# 1.71.0  # Hollingham (2026) - 2026-09-28. D-207: MSL_HYDRO_YEAR_START_MONTH 6 -> 5 (bucketed
#   May..Apr = readings dated 1 June..31 May) with _DATED; and VW_QUADRAT_WELLS gains t41a, t41c, t41d
#   (20 wells, 17 stations) and VW_LOCATION_ONLY_WELLS is emptied; CURRELI_WINDOW_END_YEAR added: van Willegen's dataset reproduces each
#   T41 quadrat letter from the same-letter well exactly (notes/findings/NRG_t41_vw_match_2026-09-28.md).
# 1.70.0  # Hollingham (2026) - 2026-09-28. VW_LOCATION_ONLY_WELLS = ("t41b",): the
#   T41 station is marked on the map at T41b but its record is not used as van Willegen's (Script 26 1.18.0).
# 1.69.0  # Hollingham (2026) - 2026-09-28. VW_QUADRAT_WELLS: "t41" -> "t41b"
#   (the entry matched no network well; Martin: one marker on T41b). Moves Script 26's quadrat-
#   well outputs (map diamonds 16 -> 17, curreli_min_quadrat_wells_*, EWI in_van_willegen).
# 1.68.0  # Hollingham (2026) - 2026-09-27. Script 01b 1.2.0: SLACK_FLOW_PERCHED_M -> SLACK_FLOW_EXCESS_M;
#   SLACK_FLOW_ARROW_WIDTH_MAX / _SIZE_CLASSES / _HEAD; SLACK_FLOW_FIGSIZE_HEAD_DEM / _TRANSECTS.
# 1.67.0  # Hollingham (2026) - 2026-09-27. RANWELL_COASTAL_FIT (Script 44 1.3.0).
# 1.66.0  # Hollingham (2026) - 2026-09-27. D-205 extended (spec NRG_spec_water_table_kriged_everywhere
#   rev 2): RANWELL_IDW_* retired for RANWELL_NEAR_K / _RADIUS_M (Script 44 reads Script 01b's kriged surface);
#   VIEWER_KRIG_* for the Script 19 viewer's kriging operator.
# 1.65.0  # Hollingham (2026) - 2026-09-27. SLACK_FLOW_* block: the constants of
#   Script 49 (the water table by kriging with an external drift, and flow arrows),
#   per spec NRG_spec_slack_flow_C (Martin signed off 2026-09-27). Additive.
# 1.64.0  # Hollingham (2026) - 2026-09-26. D-202: EXTREMES_ROBUSTNESS_START, the first
#   hydrological year of Script 14's robustness trend basis (2011, the clearfell precedent).
# 1.63.0  # Hollingham (2026) - 2026-09-26. D-201: SD15b_WINTER 0.10 -> -0.21, Curreli
#   et al. 2013 Table 4's SD15b average maximum (+0.21 m ABOVE ground; negative here because the
#   thresholds are depths, positive downward). The 0.10 had no source: Davy (2010) Table 6.3's
#   SD15 winter maximum is +2 to +10 cm above ground, so 0.10 below ground was that bound with
#   its sign flipped. SD15b_REC and SD16_REC labelled as project assumptions (T-62 closed).
# 1.62.0  # Hollingham (2026) - 2026-09-26. T-62: SD15b, SD16 and SD16_WINTER
#   carry their source on their own line (Curreli et al. 2013, Table 4, community means over
#   four years, not limits). SD15b_REC, SD16_REC and SD15b_WINTER have no literature source and
#   are held for Martin (T-62 note). No value changes.
# 1.61.0  # Hollingham (2026) - 2026-09-26. SCRAPE_PROPAGATION_NEAR_M: the
#   near band of the Script 09b uphill propagation test (report9 §4.5.5 "the wells within
#   575 m"), named once so 09b 1.9.0 can write the test out (T-84).
# 1.60.0  # Hollingham (2026) - 2026-09-26. CCW_ANNUAL_RANGE_YEARS and
#   CCW_ANNUAL_RANGE_MIN_MONTHS: the definition of the 1989-95 annual-range check against
#   Davy et al. (2010) that Script 39 1.4.0 writes out (T-84).
# 1.59.0  # Hollingham (2026) - 2026-09-26. DRAWDOWN_QUOTE_LEVELS_MM: the
#   drawdown levels whose reach Script 20 1.45.0 writes out (forest contours and the
#   scrape field), named once rather than typed in the script or the text (T-84).
# 1.58.0  # Hollingham (2026) - 2026-09-26. Script 47 1.4.0 (Martin,
#   2026-09-26: colour-keyed text and two more voices): FILM_COL_FLOOR_TEXT and
#   FILM_COL_TITLE; FILM_WASH_PAN_WIDTH (the surf's stereo place).
# 1.57.0  # Hollingham (2026) - 2026-09-25. Script 47 1.3.0 (spec
#   NRG_spec_script47_v1_3_2026-09-25, signed off): FILM_SOUND_TRACK switch ("warren" |
#   "classic"), the opening (FILM_OPEN_*), and the Warren track's FILM_NOTE_*, FILM_WASH_*,
#   FILM_CHORD_* and FILM_MIX_* constants. The 1.1.0 tone constants stay, read by "classic".
# 1.56.0  # Hollingham (2026) - 2026-09-25. BACI_STEP_HAC_LAG_MONTHS /
#   BACI_PLACEBO_MIN_COVERAGE: Script 10m 1.3.0 gives each raw WMC3 era step an
#   autocorrelation-robust standard error and a moving-break placebo share (D-200). Additive.
# 1.55.0  # Hollingham (2026) - 2026-09-25. CLUSTER_HYDRO_WINDOW_START / _END:
#   the window of Script 02's cluster-mean hydrographs (02_03 panel b and the 02_03b spaghetti figure),
#   relocated from two typed literals in Script 02 so the cluster mean levels it now emits
#   (report9 §4.2) name their window from config. Values unchanged; no output moves.
# 1.54.0  # Hollingham (2026) - 2026-09-25. Script 47 1.2.0: FILM_TONE_F_LOW_HZ
#   110 -> 55 Hz with FILM_TONE_HARMONIC_GAIN (Martin: "make the dry tone deeper"),
#   FILM_SLIDE_TOP / FILM_SLIDE_FOOT (slide shading), FILM_THUMB_N /
#   FILM_THUMB_CLEAR_MIN_PCT (tools/sentinel_thumbs.py) and FILM_INDEX_VIEW_S.
# 1.53.0  # Hollingham (2026) - 2026-09-25. FILM_FIGURE_VIEW_S and the FILM_AUDIO_*
#   / FILM_TONE_* / FILM_AMBIENT_* constants: Script 47 gains the three wet-area figures
#   among its opening slides and a sound track (Martin, 2026-09-25). Additive.
# 1.52.0  # Hollingham (2026) - 2026-09-24. BROADLEAF_B2_MONTHLY_MULT: the
#   twelve monthly β₂ multipliers of the broadleaf-conversion scenario, which sat as
#   literals inside Script 21's build_scenarios() (values unchanged). Additive.
# 1.51.0  # Hollingham (2026) - 2026-09-24. PER_WELL_RECESSION_BASIS
#   (D-192): the record Script 18's per-well recession constants (t½, 1/β₃, τ) are
#   read on — "full_record" from 03_19, "comparison_window" from 03_master_data.
#   Additive; the atlas and the benchmark keep the window (D-002).
# 1.50.0  # Hollingham (2026) - 2026-09-24. TRAJECTORY_OBS_END,
#   TRAJECTORY_PROJ_END, TRAJECTORY_YEAR_MIN: the climate-trajectory horizons Script 14
#   carried as module literals (OBS_END 2025, PROJ_END 2040, YEAR_MAX 2045). Martin, on
#   the proof pass's Figure 46: "extrapolate to 2035"; the shaded 2030–2039
#   "intervention window" bands leave the renders — the C1 bootstrap (§5.2) puts the
#   SD16 crossing median at 2028, so a 2030s band contradicted the text. Additive.
# 1.49.0  # Hollingham (2026) - 2026-09-24. DAYS_PER_MONTH, PASTAS_RESPONSE,
#   PASTAS_WARMUP_YEARS: the Pastas cross-check (Script 48) — the per-day-to-per-month
#   conversion of its parameters, the response function, and the climate warm-up it
#   runs before the first head; PASTAS_IDENT_EFOLD_WINDOW_FRAC and
#   PASTAS_IDENT_MAX_REL_SE, the identifiability rule (same day, before the first
#   L14 run). Additive.
# 1.48.0  # Hollingham (2026) - 2026-09-23. DATUM_SWEEP_MIN_M,
#   DATUM_SWEEP_MAX_M, DATUM_SWEEP_STEP_M: the datum sweep Script 03 runs at the
#   centroids (03_08) and per well (03_09), previously two np.arange(0.5, 8.05, 0.1)
#   literals; the datum-invariance summary (03_18, T-74) and the Figure 50 captions
#   cite the bounds. Same values, so no output moves. Additive.
# 1.47.0  # Hollingham (2026) - 2026-09-22. HEAD_DEM_SMOOTHING_M and
#   HEAD_DEM_HEADLINE_SMOOTHING_M: the scale sweep behind Script 20's head-versus-DEM
#   comparison (T-66; the Figure 54 stream-overlay question). Additive.
# 1.46.0  # Hollingham (2026) - 2026-09-21. CURRELI_MIN_WINDOW_YEARS = 4 and
#   CURRELI_MIN_WINDOW_SENSITIVITY_YEARS = (5,): the rolling mean of the annual
#   minimum that the SD15b/SD16 reference values were derived from (D-190). Additive.
# 1.45.0  # Hollingham (2026) - 2026-09-21. MSL_SPRING_MONTHS (3, 4, 5) -> (2, 3, 4):
#   the readings dated March-May are the bucketed frame's February-April levels, which
#   is what van Willegen (2025) and Curreli (2013) mean by spring (D-189). Every spring
#   quantity in the pipeline moves one month earlier; a full rerun follows.
# 1.44.0  # Hollingham (2026) - 2026-09-13. New:
#   SLACK_WET_SCORE_MIN = 2.17, the slack-edge classifier's cut, set from
#   the dry controls' 99th percentile before any wet date was read.
# 1.43.0  Hollingham (2026) - 2026-09-11. W94 phase 8: the cut
#   is EACH FRAME'S OWN Otsu threshold, and FLOOD_OTSU_MAX_Z gates on where that
#   threshold falls. Measured on five frames, FLOOD_LUM_Z and FLOOD_BIMODAL_MIN
#   were the wrong pair: the variance fraction separates wet from dry by only
#   0.713 against 0.604, while the threshold POSITION separates by 1.15 z. So
#   nothing is frozen from one frame onto fifteen others, and the gate carries
#   the falsification instead of the cut. FLOOD_LUM_Z and FLOOD_BIMODAL_MIN are
#   retired the day they were added, never having been committed with a value.
# v1.43.0 - 2026-09-12: FLOOD_OTSU_MAX_Z returned to the blind -0.75 after the
#   whole range -0.75 to -0.15 was measured; -0.15 fails the negative control.
# v1.42.0 - 2026-09-11: SCRAPE_DEM_CORRECTION_M moved here from a per-script
#   local in 11b_spatial_thresholds.py (the mirrored-constant pattern the working
#   rules forbid); three W94 analyses need the same values.
# v1.40.1 - 2026-09-11: FLOOD_OTSU_MAX_Z widened -0.75 -> -0.30 after the
#   falsification test had been run and passed at -0.75; see the note there.
# v1.39.0  # Hollingham (2026) - 2026-09-11. W94 phase 8, the flood
#   read: FLOOD_LUM_Z, FLOOD_BIMODAL_MIN, FLOOD_NEAR_GROUND_M (D-159). The cut is
#   on a per-frame OPEN-DUNE normalisation, not on raw luminance, because the
#   series spans five rights-holders at different exposures; the bimodality gate
#   exists so a dry frame can return DRY, which plain Otsu cannot.
# v1.38.0  # Hollingham (2026) - 2026-09-11. SLACK_MIN_FLOOR_M and
#   SLACK_LAKE_OVERLAP_FRAC: exclude the shore and the lake (Martin). Clipping
#   to the warren removed neither - the site boundary includes the foreshore,
#   and subtracting the mapped lake outline left its rim behind.
# v1.37.0  # Hollingham (2026) - 2026-09-11. SLACK_MIN_DEPTH_M
#   0.25 -> 0.10 m (Martin, on the mapped delineation). See the constant.
# v1.36.0  # Hollingham (2026) - 2026-09-11.
#   SLACK_MIN_DEPTH_M and SLACK_MIN_AREA_M2 (D-159). The Ranwell prototype
#   basins are catchment scale - 108 and 80 ha - and do not represent slacks
#   (Martin, 2026-09-11). Slacks are delineated instead as closed depressions in
#   the 2 m DEM: priority-flood the surface, difference it against the original,
#   and label what is deeper than SLACK_MIN_DEPTH_M.
# v1.35.0  # Hollingham (2026) - 2026-09-11.
#   W94 flood-surface constants (D-159): CANOPY_FLOOD_MIN_PATCH_PX and
#   CANOPY_CLOSURE_RATIO. Both are thresholds, not dates and not areas - the
#   canopy closure DATES are derived per block from Script 41's committed
#   restock index each run and are deliberately NOT written here, because a date
#   typed here is a second copy of a measurement.
# v1.34.0  # Hollingham (2026) - 2026-09-11.
#   CANOPY_REPORT_VIEWPOINT added. Script 41's report numbers and its two report
#   figures are computed on ONE viewpoint, because the texture index is not
#   comparable between viewpoints. That viewpoint was the string literal
#   "aerial" in four places in Script 41, and Script 41 2.6.0 moved viewpoint
#   labelling to the manifest, where the full-site aerial series is `vp1`. The
#   literals then matched nothing, SILENTLY: 41_report_numbers.csv was written
#   with no rows at all and both figures lost every series. Named here so there
#   is one copy of the answer and a wrong value fails loudly rather than
#   emptying a file.
# v1.33.0  # Hollingham (2026) - 2026-09-09. PEARSON_DELTA_THRESH
#   and PEARSON_MCA_THRESH added: the Pearson affinity thresholds shared by
#   Scripts 05 and 06, which held them in two places (bare literals in 05,
#   module constants in 06) and had already drifted apart at the boundary -
#   `> 0.05` against `>= 0.05`. Latent only because no well sits exactly on
#   0.05. Additive here; the operator fix is Script 05 1.5.0.
#
# v1.31.0 (2026-09-08): W95/D-140 revisited and
#   Script 44 (D-145): the RANWELL_* block grows from four constants to the
#   full set behind Script 43 v2 (height check, basin test, slack floors) and
#   Script 44 (hindcast span, IDW, error terms). Additive; no value changes.
#
# v1.30.0  # Hollingham (2026) - 2026-09-06. W96/D-141: CLEARFELL_ERA_SPLIT
#   added - the 2021-01-01 early/late boundary for the clearfell BACI decay split
#   (Script 10a 10a_13_era_split.csv). Additive constant; no value changes.
#
# v1.29.0  # Hollingham (2026) - 2026-09-04. W66: BL_CANOPY_FRACTION_2005
#   basis corrected - 0.4 is confirmed against the aerial photography at the
#   2005/2006 baseline (observation-anchored), not a seasons-since-restock
#   judgement, so the D-082 restock-year change (1998->1995) does not move it.
#   Comment only; value unchanged; no figure regenerated.
#
# v1.28.0  # Hollingham (2026) — 2026-09-02. COVARIATE_SWEEP_HALF_LIVES_MO,
#   the memory half-lives of Script 25's climate-covariate specification sweep
#   (25_15, W136). Additive only; no existing constant changes.
#
# v1.27.0  # Hollingham (2026) — 2026-08-31. CANOPY_MAX_GSD_M, the
#   resolution gate. Recovering the site* frames worked and produced numbers that
#   measure nothing: r = +0.089 against the aerial index of the same region on
#   the same day. Checking a number badly is worse than not checking it, so the
#   coarse viewpoints are now WITHHELD with the reason, on a measured ground
#   sampling distance rather than a list of filenames.

# v1.26.0  # Hollingham (2026) — 2026-08-31. Script 41 v2.1.0:
#   the registration constants. The frames fall into five constellation groups
#   and every one of them was being seeded from the first frame's affine, which
#   is why the site* viewpoint (91 px away) and the 2026 aerial frame (49 px
#   from its own group, against a 45 px radius) could not register however well
#   their markers were detected. Also corrects the v1.25.0 crop fractions, which
#   assumed a 1200 x 1920 frame when the frames are 1920 x 1080.

# v1.25.0  # Hollingham (2026) — 2026-08-31. Script 41 v2.0.0:
#   marker-detection, framing and change-grid constants lifted out of the script
#   (they were literals tuned to the large marker symbol, and rejected every
#   small one), plus the four LEAF_*_MONTHS classes. The leaf classes are named
#   for leaf state rather than season under D-100, because they answer a
#   different question from any seasonal window and merging them would be a
#   methodological change, not a tidy-up.

# v1.24.0  # Hollingham (2026) — 2026-08-31. Detectability
#   settings are named for the QUANTITY, not for the script that first needed
#   them: DETECTABILITY_ALPHA / DETECTABILITY_POWER, with Script 32's
#   DIFF_POWER_ALPHA / DIFF_POWER_TARGET kept as aliases so nothing that imports
#   them changes and no value moves. Script 09a's BACI detectability floor needs
#   the same two numbers, and a second copy of 0.05 and 0.80 is the duplication
#   this file exists to prevent. Adds BACI_DETECT_MIN_ERA_MONTHS and
#   BACI_DETECT_HORIZON_YEARS. See D-103.
#
# v1.23.0  # Hollingham (2026) — 2026-08-31. THE FOUR SUMMERS.
#   Batch two of the seasonal-windows spec: SUMMER_MINIMUM_MONTHS,
#   SUMMER_DROUGHT_MONTHS, SUMMER_DRY_CLIMATE_MONTHS and
#   SUMMER_METEOROLOGICAL_MONTHS, replacing nine per-script locals across
#   five distinct month-sets. Summer was the larger duplication and the
#   quieter one: SUMMER_MINIMUM_MONTHS alone was written out seven times.
#   No window's months change and no committed value moves. Script 02's
#   AMP_SUMMER_MONTHS and Script 29's WINTER_MONTHS are deliberately NOT
#   folded in — same months, different questions. See D-100.
#
# v1.22.0  # Hollingham (2026) — 2026-08-30. THE FOUR WINTERS.
#   Batch one of the seasonal-windows spec: WINTER_RECHARGE_MONTHS,
#   WINTER_WET_CLIMATE_MONTHS, WINTER_RECESSION_MONTHS and
#   WINTER_METEOROLOGICAL_MONTHS, replacing seven per-script locals all
#   called WINTER_MONTHS and meaning four different things. Named for what
#   each window IS FOR, not for the season, because the season name is
#   exactly what made four incompatible definitions look interchangeable.
#   Summer and spring are batch two. See D-100.
#
# v1.21.0  # Hollingham (2026) — 2026-08-30. Adds the BREAK_*
#   block: the detection parameters for the northern break in slope measured by
#   Script 12, and the two gate tolerances that withhold it. Every number in the
#   block is a PARAMETER of the detector; the results live in
#   12_02_break_in_slope.csv. See D-099.
#
# v1.20.0  # Hollingham (2026) — 2026-08-29. COAST_RETREAT_RATE is
#   SUPERSEDED (D-090): no script divides by it any more. The divisor in the
#   coastal edge-drawdown construction is now measured by Script 40 over a window
#   matched to delta_0's fit span, read live by utils.coastal_utils, with the
#   first-pass fallback in pipeline_params where D-075 says a fitted value
#   belongs. h0 moves 22.65 -> 81.00 mm. The constant is retained only for
#   Script 40's comparison row and for the documents still citing it.
# v1.19.0  # Hollingham (2026) — 2026-08-29. The two Script 40 gate
#   tolerances are SET, from observation rather than guess (D-089): a blind
#   second tracing of the 1/1/2006 imagery gives an independent
#   digitising-plus-registration error of 2.34 m median / 5.53 m p95, so
#   SHORE_CONTROL_TOLERANCE_M = 6.0; the measured sagitta bound is 3.829 m, so
#   SHORE_GENERALISATION_TOLERANCE_M = 5.0. Both can fail on real data.
# v1.18.0  # Hollingham (2026) — 2026-08-29. Constants for Script 40,
#   the shoreline-retreat measurement (spec signed off). SHORE_NORMAL_SPACING_M,
#   SHORE_NORMAL_MAX_RANGE_M and PUBLISHED_MAX_PROFILE_RATE (Pye & Blott 2024,
#   carrying its dune-toe indicator with it). The two gate tolerances are
#   declared as None on purpose: the spec forbids choosing them before the
#   distributions they judge exist, and Script 40 treats None as failing.
# v1.17.0  # Hollingham (2026) — 2026-08-29. COAST_RETREAT_EFFECTIVE_M
#   (105 m) WITHDRAWN (W80). It was an input to a Script 37 construction that the
#   script no longer performs, and the successor — a fitted coastal scale factor
#   of 0.51, CI −0.10 to 1.12 — disagrees with it by a factor of about four and
#   does not resolve from zero. Read by nothing; quoted by one report sentence,
#   which is rewritten in the same batch. COAST_RETREAT_2005_2025_M is KEPT: it
#   is an external observation, and D-075 puts inputs in this file.
# v1.16.0  # Hollingham (2026) — 2026-08-29. Coastal-retreat
#   commentary corrected (W77). THREE defects, all in comments, no value changed.
#   (1) One Forgrave ≈50 m was cited to two incompatible windows — "2014–2020"
#   for COAST_RETREAT_RATE (50/6 ≈ 8.3) and "since 2006" for
#   COAST_RETREAT_2005_2025_M (50/14 ≈ 3.6). No window is asserted now; the
#   dispute is recorded (D-085) rather than settled by picking one.
#   (2) COAST_RETREAT_2005_2025_M and COAST_RETREAT_EFFECTIVE_M each named a
#   consumer that does not import them (Script 20's driver-change map, whose
#   coastal field is 5×δ₀ and rate-independent; and Script 37). They are read by
#   NO script and are documentation anchors for numbers report9 §4.10 types —
#   now labelled as such rather than deleted.
#   (3) COAST_RETREAT_RATE did not say that it DIVIDES, so h0 scales inversely
#   with it. Now stated with the three candidate values and its call sites.
#   Comment-only: verified by re-running 09f (byte-identical) and Script 20
#   Figures 3, 4 and 6 (byte-identical).
# v1.15.0  # Hollingham (2026) — 2026-08-29. commentary follows the CLEARFELL_DATE rename (T-17).
#   No value changes; verified by re-run against the 2026-08-29 pipeline outputs.
# v1.14.0  # Hollingham (2026) — 2026-08-29. Intervention dates
#   centralised here as ISO strings (D-084); they were declared independently in
#   clearfell_common, scraping_common and 09b. No value changes.
# v1.13.0  # Hollingham (2026) — 2026-08-29. Broadleaf restock year
#   corrected 1998 -> 1995 in the BL_CANOPY_FRACTION commentary (comment only; no
#   constant changed). Flags that f_2005 = 0.4 was judged on seven growing seasons
#   and the corrected year gives ten. See D-082.
# v1.12.0  # Hollingham (2026) — 2026-08-22. Adds
#   FULL_HINDCAST_MIN_MODERN_MONTHS and FULL_HINDCAST_SMOOTH_MONTHS for the
#   Script 39 full-record panel: the admission threshold for a well's modern
#   baseline, and the display smoothing for the rendered curve. Additive; no
#   existing constant changes and no committed output moves.
#
# v1.11.0  # Hollingham (2026) — 2026-08-22. Adds
#   REACH_QUOTE_NEAREST_M, the display granularity for the modelled forest and
#   scrape reach. The reach is a scaling argument, not a calibrated length —
#   the report states it to the nearest tens of metres — but Script 20 rendered
#   it to the metre on the figure while every document quoted the rounded form,
#   so the plot and the prose disagreed and neither was wrong. Rounding is a
#   rendering decision: the stored value in 20_report_numbers.csv is unchanged
#   and the field is computed from the unrounded length.
#
# v1.10.0  # Hollingham (2026) — 2026-08-21. Adds
#   PIPELINE_RELEASE_DATE and rewrites the PIPELINE_VERSION note: the release
#   string is decoupled from script module versions, which bump on any edit, so
#   a script ahead of the release is normal rather than a mismatch. Releases are
#   dated (M18, Martin 2026-08-21).
#
# v1.9.0  # Hollingham (2026) — 2026-08-21. Adds the CCW_* block
#   used by the standalone 1989-96 hindcast (Script 39): the dipwell pipe base
#   at which the historic readings are left-censored, the beta_1 scalings the
#   hindcast reports its envelope over, the initial-condition probe offsets and
#   the censoring admission threshold. Additive only.
#
# v1.8.0  # Hollingham (2026) — 2026-08-21. Adds
#   DIFF_SITE_MEAN_BASES, DIFF_POWER_ALPHA and DIFF_POWER_TARGET, supporting
#   Script 32's emission of the interannual residual spread and the smallest
#   site-wide rate the record can distinguish from zero. The two power
#   parameters are the test's alpha and target power; the multiplier they imply
#   is derived in the script from the normal quantiles, never typed. Additive
#   only; no existing constant changes.
#
# v1.7.0  # Hollingham (2026) — 2026-08-21. Adds
#   FAR_FIELD_REACH_MULTIPLE, the admission threshold for the far-field BACI
#   control tier, carried as a multiple of the FITTED cross-shore reach rather
#   than as a distance in metres so the criterion tracks the fit. Additive only;
#   no existing constant changes.
#
# v1.6.0  # Hollingham (2026) — 2026-08-20. Adds
#   ROLLING_WINDOW_YEARS and ROLLING_WINDOW_STEP_MONTHS, the window lengths and
#   the step of Script 25's fixed-length rolling-window sweep (25_13). Additive
#   only; no existing constant changes.
#
# v1.5.0  # Hollingham (2026) — 2026-08-19. Adds
#   CLUSTER_MONTH_DEGENERACY_GAP, the alert threshold on the divergence between
#   the two month-wise cluster-stability statistics Script 02 publishes. Both
#   are reported; the constant is what lets the script say when they disagree
#   by enough that the co-assignment figure is being inflated by cluster
#   merging rather than measuring reproducibility.
#
# v1.4.1  # Hollingham (2026) — 2026-08-18. SSM_BOOT_SEED added;
#   earlier UKCP18_SCENARIOS added:
#   Scripts 19 and 26b each carried their own copy of the same four seasonal
#   multipliers per epoch.
#
# v1.3.0  # Hollingham (2026) — 2026-08-16

# ── Journal B&W mode ─────────────────────────────────────────────────────────
# Toggle to produce journal-ready greyscale figures.
# When True, scripts use CLUSTER_COLOURS_BW, apply BW_HATCHES to bar charts,
# use BW_LINESTYLES for multi-series line plots, and call load_dem_auto()
# (which routes to hillshade) for map basemaps.
#
# Can be activated three ways:
#   1. Set BW_MODE = True here (permanent)
#   2. Set environment variable NRG_BW_MODE=1 before running (temporary)
#   3. Use run_analysis.py menu option 6 or --greyscale (sets env var)
import os as _os
BW_MODE = _os.environ.get("NRG_BW_MODE", "").strip().lower() in ("1", "true", "yes")
if BW_MODE:
    print("  [config.py] BW_MODE=True (NRG_BW_MODE env var detected)")

# --- Map label placement (W145) --------------------------------------------
# adjust_text() stops on ITERATIONS, never on the clock. Given neither limit it
# defaults to time_lim = 1 SECOND of wall clock (adjustText 1.4.0
# __init__.py 608-609), so the number of solver steps depends on how busy the
# machine was and the labels come to rest somewhere different every run. Four
# map figures re-rendered on an unchanged tree for exactly this reason, which
# meant `git status` could not tell a real figure change from label jitter.
# adjustText seeds its own RNG at 42, so a seed is not the fix and never was.
#
# The solver exits early when it has resolved every overlap (`while error > 0`),
# so this bound binds only on maps too crowded to converge — which is the case
# the clock was truncating. Pass it as iter_lim, never alongside time_lim:
# adjustText warns and uses whichever is faster, which puts the clock back.
LABEL_ADJUST_ITER_LIM = 500

# ── Pearson affinity classification thresholds ───────────────────────────────
# Shared by Script 05 (reference-network membership audit) and Script 06 (the
# same procedure extended to the wider array). They lived in two places until
# 2026-09-09 — bare literals inline in 05, module constants in 06 — and had
# already drifted apart at the boundary: 05 classified Core on `delta > 0.05`
# and 06 on `delta >= 0.05`, so a well sitting exactly on the threshold was
# Fuzzy in one script and Core in the other. No well does today (the nearest
# margins are 0.0495 and 0.0524), which is why nothing caught it. Report8
# §3.3.2 documents the >= form, and that is the form kept here.
#
# PEARSON_DELTA_THRESH — the affinity margin dr = r_1st - r_2nd at or above
#   which a well is Core rather than Fuzzy. Empirical, and the sensitivity is
#   reported: at 0.03 and 0.10 respectively, 21 and 13 of the 63 Core/Fuzzy
#   reference wells change tier. It labels CONFIDENCE only — cluster assignment
#   comes from the Ward's linkage solution and no well changes cluster with it.
# PEARSON_MCA_THRESH — the correlation above which a cluster centroid counts
#   towards the Multi-Cluster Affinity flag, which is raised at three or more.
PEARSON_DELTA_THRESH = 0.05
# The delta-r thresholds the reclassification sensitivity is reported at (report8 §3.3.2:
# "16 wells at 0.03, 14 at 0.10"); Script 06 emits n_ref_reclassified_at_<delta> for each (T-96, 1.81.0).
PEARSON_DELTA_SENS = (0.03, 0.10)

# report8 §3.6.3's worked P_flood example: "a C2 well with a September minimum of 0.5 m below
# ground requires m_P = ..., giving P_flood ~ ... mm". Script 11b evaluates the committed
# threshold equation (11_forecast_pflood_threshold_equations.csv slope_A / intercept_B /
# P_clim_total_mm) at this cluster and depth and emits pflood_example_mP / pflood_example_mm,
# so the sentence traces (1.82.0; the typed 1.05 / 448 mm belonged to the retired 5-month horizon).
PFLOOD_EXAMPLE_CLUSTER = "C2"
PFLOOD_EXAMPLE_H0_M    = 0.5      # m below ground, the September minimum of the example
# report9 §4.7's worked example (1.100.0): a C3 well and a C2 well at the same mean summer minimum,
# 1.0 m below ground, to show the clusters' difference sits in the intercept B. Script 11b emits
# pflood_example2_mm / pflood_example2_mP per cluster and their difference (emit-first, 2026-10-10).
PFLOOD_EXAMPLE2_CLUSTERS = ("C3", "C2")
PFLOOD_EXAMPLE2_H0_M     = 1.0    # m below ground
PEARSON_MCA_THRESH   = 0.90

CLUSTER_COLOURS = {
    1: "#1a6faf",   # C1 Lake — old C1 blue
    2: "#2ca02c",   # C2 Dune — old C2 green
    3: "#d62728",   # C3o Western Dune (open) — old C3 red
    4: "#7f77dd",   # C4 Main Forest — old C4 purple
    5: "#8B4513",   # C3f Western Dune (forest), the former C5 — brown (saddlebrown)
    6: "#0072B2",   # reserved
}

# Greyscale equivalents — chosen for maximum perceptual separation.
# These map to luminance values spaced ~40 units apart on a 0–255 scale,
# ensuring distinguishability even when printed on a low-quality laser.
CLUSTER_COLOURS_BW = {
    1: "#2a2a2a",   # C1 — near-black (L ≈ 42)
    2: "#808080",   # C2 — mid-grey   (L ≈ 128)
    3: "#b8b8b8",   # C3 — light grey (L ≈ 184)
    4: "#545454",   # C4 — dark grey  (L ≈ 84)
    5: "#a0a0a0",   # C5 — grey       (L ≈ 160)
    6: "#d0d0d0",   # reserved
}

# Bar chart hatching patterns — used when BW_MODE is True.
# Index by cluster ID or by series index for non-cluster bar charts.
BW_HATCHES = {
    1: "",       # C1 — solid fill (no hatch)
    2: "///",    # C2 — diagonal lines
    3: "...",    # C3 — dots
    4: "xxx",    # C4 — crosses
    5: "\\\\\\",   # C5 — back-diagonal
    6: "+++",    # reserved
}

# General-purpose bar hatches for non-cluster series (e.g. P vs PET,
# climate vs forest management scenarios).
BW_BAR_HATCHES = ["", "///", "...", "xxx", "\\\\\\", "+++", "---", "ooo"]

# Line styles for multi-series plots — cycle through these when BW_MODE
# is True so lines are distinguishable without colour.
BW_LINESTYLES = [
    {"linestyle": "-",  "linewidth": 2.0},   # solid thick
    {"linestyle": "--", "linewidth": 1.8},   # dashed
    {"linestyle": ":",  "linewidth": 2.0},   # dotted
    {"linestyle": "-.", "linewidth": 1.8},   # dash-dot
    {"linestyle": (0, (5, 1)), "linewidth": 2.0},  # dense dash
    {"linestyle": (0, (3, 1, 1, 1)), "linewidth": 1.8},  # dash-dot-dot
]

# Greyscale line tones — pair with BW_LINESTYLES for maximum contrast.
# Darker lines for primary series, lighter for secondary/reference.
BW_LINE_COLOURS = ["#000000", "#555555", "#888888", "#333333", "#aaaaaa", "#666666"]

# D-348 (2026-11-27): FOUR hydrogeological clusters (Script 02, Ward on sqrt(2(1 - r)), k = 4), with land cover as a
# second level. Cluster-level work runs on FIVE GROUPS = hydrogeological cluster x land cover (D-348 Note
# 2026-11-27). Group ids 1-4 keep their cluster's number; group 5 is the Western Dune's FOREST group (the five
# former C5 wells), not a fifth cluster. So "C5" in a report-number key or a column name means C3 forest.
# FOREST_CIDS below is therefore unchanged, (4, 5): the forest groups at cluster level and per well.
HYDRO_CLUSTER_LABELS = {
    1: "C1 (Lake Edge)",
    2: "C2 (Dune)",
    3: "C3 (Western Dune)",
    4: "C4 (Main Forest)",
}
CLUSTER_LABELS = {
    1: "C1 (Lake Edge)",
    2: "C2 (Dune)",
    3: "C3o (Western Dune, open)",      # D-348: the Western Dune's open wells (was "C3 (Western Dune)", D-347)
    4: "C4 (Main Forest)",
    5: "C3f (Western Dune, forest)",    # D-348: the Western Dune's forest wells; was the cluster "C5 (Coastal Forest)"
}
CLUSTER_SHORT = {1: "C1", 2: "C2", 3: "C3o", 4: "C4", 5: "C3f"}   # tight tables (Martin, 2026-11-27)
GROUP_HYDRO_CLUSTER = {1: 1, 2: 2, 3: 3, 4: 4, 5: 3}              # group id -> its hydrogeological cluster
# D-348 (3)-(4): membership by bootstrap consensus and the boundary flag (Script 02). Year-block bootstrap of the
# clustering window, CONSENSUS_N_BOOT replicates per seed; a well's margin is its co-assignment with its own cluster
# minus that with its nearest other cluster, averaged over the seeds. Margin < 0: placed in the other cluster.
# D-352 (2026-11-29): no cutoff is typed. A boundary well is one whose margin lies below the largest gap in the sorted
# margins, searched among the margins at or below this quantile of the network's margins (the well-placed upper part
# bounds the search). Script 02 finds the gap on every run and records both ends (boundary_gap_lo / _hi). A boundary
# well is left out of every cluster-level quantity. (The typed cutoffs of D-348 and its Note, and the core tier of
# D-351, are retired: D-352.)
BOUNDARY_GAP_BELOW_QUANTILE = 0.5
# D-379 (2026-12-19, Martin: "approve D-379"): a boundary well is one whose consensus margin is not significantly above
# zero - margin / its leave-one-year-out jackknife SE at or below the one-sided normal quantile at this level. 0.95 is a
# convention, not tuned to the margins (the four-state test, working/updates/drafts/boundary_rule_reexamined_2026-12-19.md).
BOUNDARY_ONE_SIDED_LEVEL = 0.95
CONSENSUS_JACK_N_BOOT = 1000       # year-block replicates per left-out year
CONSENSUS_JACK_SEED = 1000         # seed for the left-out year y is CONSENSUS_JACK_SEED + y
CONSENSUS_SEEDS   = (11, 1, 2, 3, 4)
CONSENSUS_N_BOOT  = 2000
CONSENSUS_MAX_PLACEMENTS = 20     # Script 02 1.28.0: consensus placement repeats to a fixed point; this caps the passes (Martin 2026-11-29, CEH10)
# D-348 (6): the Ward tree's k = 7 cut, reported as the sub-structure inside the four clusters; nothing is fitted to it.
CLUSTER_SUBGROUP_K = 7
# D-349 (8) (2026-11-27; replaces D-348's single set-aside well WMC3): a well inside a land-cover MANAGEMENT
# boundary - the December 2017 clearfell or the 1995 broadleaf restock - or within LANDCOVER_EDGE_M of one is an EDGE
# well. Its land cover is ambiguous, so it leaves every per-well forest/open comparison and the land-cover groups of a
# mixed cluster (C3); single-cover clusters keep it. The distance was fixed before the list was read (Martin).
LANDCOVER_EDGE_M = 50.0
LANDCOVER_EDGE_POLYGONS = ("clearfell.geojson", "broadleaf_restock.geojson")   # under data/geo/
# D-392 (2) (2026-12-29; Martin: "I think we do drop the 7 late starters. I think we've got enough open wells to actually
# make the analysis work"): THE OPEN SET Paper M is defined on. A reference well is in it when its land cover is open
# dune (03_master_data Land_Cover == OPEN_SET_LAND_COVER, the set utils/well_sets.py calls open_dune) AND its first
# read month (the first non-blank level in 01_wells_all once inferred-dry months are blanked, as Script 48's 48_11
# first_month_read counts it) is on or before OPEN_SET_FIRST_READ_BY. On the 2026-12-29 data that is 43 wells: the 50
# open-dune wells less CEH36 and CEH39 (first read 2011-01), NW13 and WMC4 (2012-02) and CEH40-42 (2014-07). The count
# is not typed here; every step emits it (open43_n_wells or its own *_n_*_open43 key). This is ONE rule that every step
# reads through utils/well_sets.open_set_wells(); no step keeps its own list.
#   - OPEN_SET_NAME is the set's name in every key and CSV row: it takes the place of the set suffix (_all, _open_dune)
#     where a key has one, and is appended where it has none (e.g. modelab_nse_fwd_B_median_open43,
#     projection_2050s_summer_fall_median_model_b_open43). Existing keys are not changed (D-392 (5): additive).
#   - D-392 (3): edge wells are KEPT and marked, not dropped. The edge rule is D-349 (8)'s (LANDCOVER_EDGE_M of a
#     LANDCOVER_EDGE_POLYGONS boundary; utils/cluster_series.is_edge); what counts as an edge well for Paper M is
#     Martin's open question, so the mark is that rule until he says otherwise.
#   - D-392 (4): the Ranwell comparison keeps NW13 (it runs back from each well's 2018-26 fit, so the start date does
#     not matter): OPEN_SET_RANWELL_KEEP is added to the open set by Script 44 only, as a named exception.
OPEN_SET_NAME = "open43"
OPEN_SET_LAND_COVER = "open"
OPEN_SET_FIRST_READ_BY = "2010-12"        # inclusive, YYYY-MM: a record that starts in 2010
OPEN_SET_RANWELL_KEEP = ("nw13",)         # D-392 (4): Script 44's Ranwell comparison only

# SSM displacement reference datum. The state-space model fits β₃ on
# displacement above this depth (h_disp = DRAINAGE_DATUM + h_depth, where
# h_depth is negative-convention depth below ground surface). β₃ > 0 then
# means "higher head above the drainage base drives faster drainage" —
# Darcy-consistent.
#
# Set by D-007 on the Darcy-regime argument (SI Note S9): a physical reference
# within the 3–8 m saturated-thickness bracket at which the drainage term is
# evaluated. It is NOT the minimum depth at which every cluster's β₃ is positive
# and significant — Script 03's sweep (03_08, summarised in 03_18) puts that
# onset shallower, and the cluster-wise AIC optima shallower still; 03_18 carries
# both, and report8 §3.4.1 states why the shared physical datum is published.
# The comment here said "the minimum depth at which all five clusters produce
# positive and significant β₃" until 2026-09-23; that described an earlier
# record and the sweep no longer reproduces it. Read the value from here, the
# reasoning from D-007 / D-109, the numbers from 03_18_datum_invariance.csv.
DRAINAGE_DATUM = 3.7  # metres below ground surface
# Script 48l sets NRG_FIXED_FLOOR_M for the scripts it runs in its own working copy, and nothing else does.
if _os.environ.get("NRG_FIXED_FLOOR_M"):
    DRAINAGE_DATUM = float(_os.environ["NRG_FIXED_FLOOR_M"])
PAPER_M_FLOOR_M = 3.0   # Paper M's fixed floor: just below the deepest level read at any reference well since 2010 (2.87 m, CEH32, June 2012)

# The datum sweep behind 03_08 (centroids) and 03_09 (per well): DATUM_SWEEP_MIN_M
# to DATUM_SWEEP_MAX_M inclusive in steps of DATUM_SWEEP_STEP_M, metres below
# ground. 03_18_datum_invariance.csv (T-74) summarises the sweep — the range over
# which the cluster ordering of β₃ and of the drainage flux is unchanged, and the
# cost of DRAINAGE_DATUM against each cluster's own AIC optimum — and the Figure 50
# captions quote these bounds rather than typing them.
DATUM_SWEEP_MIN_M  = 0.5
DATUM_SWEEP_MAX_M  = 8.0
DATUM_SWEEP_STEP_M = 0.1
# D-163 route 4, emitted by Script 03 1.25.0 (T-99): every well's head referred to one level z0 above Ordnance
# Datum instead of a depth below its own ground - in the SSM, a per-well datum of (ground - z0). Model A is fitted
# at every well over z0 = DATUM_AOD_SWEEP_MIN_M .. _MAX_M in _STEP_M; report8 section 3.4.1 quotes the optimum of the
# median R2 and the count of non-positive beta_3 at DATUM_AOD_NONPOS_CHECK_M.
DATUM_AOD_SWEEP_MIN_M    = -2.0
DATUM_AOD_SWEEP_MAX_M    = 8.0
DATUM_AOD_SWEEP_STEP_M   = 0.25
DATUM_AOD_NONPOS_CHECK_M = 6.0

# The raw-depth datum: displacement measured from the ground surface itself, i.e. no
# drainage base (h_disp_prev = h_prev). Below the sweep's DATUM_SWEEP_MIN_M on purpose —
# it is the unconstrained case the report8 SS3.4 datum argument starts from, fitted once
# per cluster centroid into 03_19_datum_zero_fit.csv (Script 03 1.22.0), not a sweep step.
DATUM_RAW_DEPTH_M = 0.0

# ── Script 48: the Pastas cross-check of the per-well SSM ─────────────────────
# Pastas is a daily engine. The monthly SSM record enters it with heads stamped
# at month-end and the monthly RAF Valley totals spread evenly over each month's
# days, and Pastas's per-day parameters (gain in m per m/day, response time in
# days) are converted to the SSM's per-month units with DAYS_PER_MONTH — the mean
# Gregorian month, not any particular month's length. PASTAS_RESPONSE is the
# response function: Exponential is the continuous-time form of the SSM's
# one-month linear reservoir (e-fold = -1/ln(1 - beta_3) months), which is what
# makes the comparison term for term. PASTAS_WARMUP_YEARS of climate precede the
# first head so the convolution has settled by the first observation.
DAYS_PER_MONTH      = 30.4375
PASTAS_RESPONSE     = "Exponential"
PASTAS_WARMUP_YEARS = 15
# Identifiability on the fitted window (Script 48): a response time longer than
# this fraction of the fitted months never contains a full recession, and the
# gain, the response time and the base level then trade off against each other
# in either code; a relative standard error on the response time above the second
# constant is the same symptom. Such a well is reported, crossed on the figure,
# and left out of the "identified" agreement group. C4 Main Forest, with Model B
# response times of 20-70 months on a 100-month window, is where this bites.
PASTAS_IDENT_EFOLD_WINDOW_FRAC = 0.5
PASTAS_IDENT_MAX_REL_SE        = 0.5
# Script 48b (its own step since 2026-12-27n, D-387; was Script 50e E20, 2026-12-27k; Martin: the Pastas re-run becomes a pipeline step, reported by Paper M and the report as a
# robustness check). Paper M's three out-of-sample tests repeated with Pastas's own coefficients, fitted afresh on
# each window. A Pastas median is MATERIAL if, on the wells both models identify, it differs from the fitted-floor
# model's median on the same wells by more than this, in NSE or in metres (one digit beyond the 0.01 rounding
# tolerance of 2026-09-02, at the two decimals every one of these values is quoted to), or if it reverses an ordering
# or sign the paper claims. Fixed in scratch/pastas_rerun/PLAN.md before any Pastas number was seen.
PASTAS_ROBUST_TOL = 0.02
# Script 48c (its own step, 2026-12-28a; Martin's coordinator card on the Gemini review of PaperM_JoH v1_13, Q7: "Add
# it and build the synthetic test"). Head series simulated by the fitted-floor model (Model B) itself, from known
# beta_1, beta_2, beta_3, on the real RAF Valley forcing, with AR(1) model error and dipwell reading noise, then fitted
# two ways: OLS on the monthly changes (the paper's estimator) and Pastas on the levels with an AR(1) noise model
# (Script 48's set-up). Fixed on 2026-12-28 BEFORE the step was first run:
#   - beta_3 takes the ESTSYN_BETA3_PCTLS percentiles of the comparison-window Model B beta_3 over the identified
#     reference wells (03_15); beta_1 and beta_2 are those wells' medians, and alpha keeps their median implied floor;
#   - the model error is AR(1) in the monthly change, its lag-1 autocorrelation and its spread the medians of the
#     identified wells' own comparison-window OLS residuals (the reading noise's share of the spread taken out);
#   - each reading: the level plus N(0, ESTSYN_READ_SD_M), rounded to ESTSYN_READ_ROUND_M (dipwells are read to 1 cm);
#   - lengths ESTSYN_LENGTHS_MONTHS, counted in monthly changes as RECLEN_LENGTHS_MONTHS are, plus the full record
#     (RECORD_FIT_START to REFERENCE_CUTOFF_DATE); each record ends at REFERENCE_CUTOFF_DATE; ESTSYN_N_REPS
#     replicates per cell, seeded with ESTSYN_SEED.
#   MATERIALITY: an estimator is BIASED at a length if the median over replicates of recovered/true beta_3 (or of the
#   response time) departs from 1 by more than ESTSYN_BIAS_TOL. ATTRIBUTION: on the median beta_3 at the comparison-
#   window length (LCSC_DATA_LIMIT), the share of the observed Pastas/fitted-floor beta_3 offset (Script 48b,
#   pastasrob_cw_ratio_beta_3_median) that the synthetic Pastas/OLS ratio reproduces, (1 - r_syn) / (1 - r_obs):
#   >= ESTSYN_EXPLAIN_MOST "explains most of it", >= ESTSYN_EXPLAIN_PART "explains part of it", otherwise "does not
#   explain it".
ESTSYN_BETA3_PCTLS     = (10, 25, 50, 75, 90)
ESTSYN_LENGTHS_MONTHS  = (24, 36, 48, 60, 80, 98, 120, 144)
ESTSYN_N_REPS          = 100
ESTSYN_SEED            = 4848
ESTSYN_READ_SD_M       = 0.01
ESTSYN_READ_ROUND_M    = 0.01
ESTSYN_BIAS_TOL        = 0.10
ESTSYN_EXPLAIN_MOST    = 0.5
ESTSYN_EXPLAIN_PART    = 0.2
# Script 39b (its own step, changelog 2026-12-28l; question register SQ-10; Martin, NRG coordinator chat, 2026-12-28:
# "register the 2005-09 hindcast and build it. hold the sentence until the results are in"). A test of the MODEL over
# 2005-09, not of the cause of the high stand or the 2009 fall (that is Paper 1's). The fitted-floor model (and the two
# fixed floors beside it), on the comparison-window coefficients Script 39 uses for 1989-96, run from 1930 at
# equilibrium and scored over HC0509_START..HC0509_END against each well's own readings. Fixed on 2026-12-28 BEFORE
# the step was first run:
#   - a well is scored with at least HC0509_MIN_MONTHS read months in the window (a month Script 01 filled is not
#     counted, D-387; a dry month is not a read month) and a defined fitted-floor model (03_16). 24 is
#     RECLEN_MIN_FIT_MONTHS, two seasonal cycles, and lies in a gap in the counts (28 or more, or 21 or fewer);
#   - the headline is open ground (Script 39's _open); the forest wells are reported separately, never pooled;
#   - VERDICT on the open-ground median bias B (predicted less observed) and median NSE of the fitted floor run from
#     1930, against the 14 modern 84-month spans' bias range (Script 39, ccw_modern_window_bias_min_m..max_m):
#     B inside the range and NSE > HC0509_NSE_MIN: "reproduces 2005-09"; B inside and NSE <= HC0509_NSE_MIN:
#     "reproduces the level, not the swings"; B outside: "does not reproduce 2005-09" (and the side); fewer than
#     HC0509_MIN_OPEN_WELLS open-ground wells: "not decided".
HC0509_START          = "2005-01-01"
HC0509_END            = "2009-12-01"
HC0509_MIN_MONTHS     = 24
HC0509_MIN_OPEN_WELLS = 4
HC0509_NSE_MIN        = 0.0
# Script 48d (its own step, changelog 2026-12-28m; question register SQ-11; Martin, NRG coordinator chat, 2026-12-28:
# "Build the register and check the January 2018 split medians at the 30 wells with records from January 2010 against
# all 66"). Script 48's per-well split NSEs (48_04), subset to the reference wells first read on or before
# RECORD_FIT_START (48_11 first_month_read; its count must equal refnet_n_wells_first_by_fit_start), against all
# reference wells. Nothing is refitted. Fixed on 2026-12-28 BEFORE the step was first run:
#   - MATERIAL: a drainage model's (fixed floor at 3.7 m, fixed floor at MHW, fitted floor) subset median split NSE
#     differs from its all-wells median by more than SPLITEARLY_TOL, forward or reverse. 0.02 is PASTAS_ROBUST_TOL's
#     reasoning: one digit beyond the 0.01 rounding tolerance of 2026-09-02, at the two decimals these are quoted to;
#   - ORDER: the four models' medians (with the TLM) rank the same in the subset as at all wells, each direction;
#   - TLM: its subset median is negative both ways (the paper claims only that it fails); its size is not held to
#     the tolerance (heavy-tailed per-well NSE);
#   - every check holds: "the split result does not depend on the later wells"; otherwise "... depends on ...".
SPLITEARLY_TOL = 0.02
# Script 39c (its own step, changelog 2026-12-29a; question register SQ-12; Martin, NRG coordinator chat, 2026-12-29:
# "is there something in the climate record that would point to a larger swing which may affect the extremely wet and
# extremely dry periods that we're not picking up? Is there something that's correlated to them?" ... "what we haven't
# done is look at the 1989 to 96 dry spell along with the 2005 to 2009 wet spell"). The fitted floor runs too high over
# 1989-96 (Script 39) and too low over 2005-09 (Script 39b); the two periods are taken together, at the open-ground wells
# scored in either. Fixed on 2026-12-29 BEFORE the step was first run:
#   - A, a slower store: Script 50d's two-store Pastas form, fitted per well on the comparison window and run from the
#     climate record's last gap. A period's error is NARROWED when |median bias, two stores| <= |median bias, fitted
#     floor| - EXTREMES_NARROW_M over the same wells. 0.05 m is BASIS_TOL_BIAS_M / TRANSFER_BIAS_TOL_M, the pipeline's
#     tolerance below which two biases are the same. Both periods: "a slower store narrows both errors"; one: "... the
#     1989-96 (or 2005-09) error only"; neither: "a slower store does not narrow the errors"; fewer than
#     EXTREMES_MIN_WELLS wells with a two-store fit in a period: "not decided";
#   - B, a common driver: calendar years; a well-year counts with >= EXTREMES_MIN_MONTHS_PER_YEAR read months, a year
#     with >= EXTREMES_MIN_WELLS such wells; the annual error is the median over them of each well's mean error (fitted
#     floor from 1930, predicted less observed). Candidates: Valley rainfall's cumulative departure over the 12, 24 and
#     36 months ending in December (EXTREMES_RAIN_WINDOWS_MONTHS); the count of months at or above the
#     EXTREMES_HEAVY_MONTH_QUANTILE of every month in the climate record; Hurrell's station-based winter (DJF) NAO.
#     SUPPORTED: |pooled Pearson r| >= EXTREMES_R_MIN AND the r within each period has the pooled sign (each period
#     needs >= EXTREMES_MIN_YEARS_PER_PERIOD scored years, else the candidate cannot pass). Any supported: "a common
#     driver is suggested: ... (a weak test)"; none: "no common driver found among the candidates (a weak test)";
#     fewer than EXTREMES_MIN_YEARS_PER_PERIOD scored years in either period: "not decided". A WEAK TEST: about twelve
#     years, five candidates, and a pooled r that carries the dry-against-wet contrast.
EXTREMES_NARROW_M              = 0.05
EXTREMES_MIN_WELLS             = 4
EXTREMES_MIN_MONTHS_PER_YEAR   = 6
EXTREMES_MIN_YEARS_PER_PERIOD  = 4
EXTREMES_RAIN_WINDOWS_MONTHS   = (12, 24, 36)
EXTREMES_HEAVY_MONTH_QUANTILE  = 0.90
EXTREMES_R_MIN                 = 0.7
# SQ-13 (changelog 2026-12-29c; Martin 2026-12-29: "yes, register the 2000 rainfall test and build it"; the rule approved
# as written the same day): Script 39d, the wet run of 1998-2002. Fixed in notes/reference/QUESTION_REGISTER.md before
# the step was first run. Per well, an exponential store fed by the fitted floor's own forcing (beta_1 P - beta_2 PET),
# e-folding time tau years, added to the fitted-floor run from 1930 as (g / beta_3)(S - mean S over the comparison
# window). tau takes each of WET2000_TAU_YEARS (fixed in advance: four chances); for each, one gain g for every well is
# the value on 0..WET2000_GAIN_MAX by WET2000_GAIN_STEP that brings the open-ground median 1989-96 bias closest to zero
# (ties to the smaller g). Scored on the 2005-09 open-ground median bias (the level) and on the least-squares change in
# Script 39c's annual error over WET2000_DECAY_YEARS (the decay); guards: the 1989-96 median RMSE, Script 39's modern
# spans and the 2010-26 median RMSE at the 2005-09 wells. WET2000_TOL_M (= EXTREMES_NARROW_M, BASIS_TOL_BIAS_M) is
# narrowed / spoiled / material. Verdict wording in the register; A WEAK TEST (no readings WET2000_GAP_YEARS).
WET2000_TAU_YEARS              = (2, 3, 5, 8)
WET2000_GAIN_STEP              = 0.05
WET2000_GAIN_MAX               = 2.0
WET2000_TOL_M                  = EXTREMES_NARROW_M
WET2000_DECAY_YEARS            = (2005, 2009)
WET2000_GAP_YEARS              = (1997, 2004)
WET2000_CONTEXT_YEARS          = (1997, 2009)

# SQ-14 to SQ-17 (changelog 2026-12-29d; Martin 2026-12-29): Script 48e, the fitted floor read as a balance level. The rules
# are in notes/reference/QUESTION_REGISTER.md, written there before each test was first run.
BALANCE_GRID_M                 = (0.30, 6.00, 0.02)    # the one-way floor's depths tried: first, last, step
BALANCE_NSE_TOL                = 0.02                  # SQ-14 A: a split median may fall by no more than this
BALANCE_HALVE                  = 0.5                   # SQ-14 A: months below the floor must fall to this share
BALANCE_BOOT_N                 = 2000                  # SQ-14 B: bootstrap draws of whole calendar months
BALANCE_BOOT_SEED              = 0
BALANCE_HOLLOW_RADIUS_M        = 250.0                 # SQ-15: the surround a well's ground is compared with
BALANCE_CURV_STEP_M            = 200.0                 # SQ-15: the span of the water table's curvature
BALANCE_MAP_P                  = 0.025                 # SQ-15: two tests
BALANCE_LAKE_CLUSTER           = 1
BALANCE_LAKE_MAX_DIST_M        = 1000.0                # SQ-16: C1 wells within this of the gauge (CEH11, 2.1 km off, is out)
BALANCE_LAKE_LEVEL_TOL_M       = 0.10                  # SQ-16 A: a smaller head difference counts as level
BALANCE_LAKE_MIN_WELLS         = 5                     # SQ-16 B: wells at which the lake base must fit better
BALANCE_DOME_STEP_M            = 20.0                  # SQ-17: sampling along the line
BALANCE_DOME_CORRIDOR_M        = 250.0                 # SQ-17: measured wells this near the line
BALANCE_DOME_RISE_M            = 1.0                   # SQ-17: rise to the crest, and fall beyond it
BALANCE_DOME_CROSS_M           = 600.0                 # SQ-17, beside the rule: how far across the line at its crest
BALANCE_SHORE_P_A               = 0.05                  # SQ-18 A: the gap to mean high water against distance from the shore
BALANCE_SHORE_P_B               = 0.025                 # SQ-18 B: two directions
BALANCE_SHORE_NEAR_M            = 250.0                 # SQ-18: the wells named as nearest the high-water line
# Script 48h (SQ-20): a balance level that moves with the weather of the years before, by one amount for every well
MOVING_MONTHS                   = 36                    # the months before, whose rainfall less evapotranspiration moves it
MOVING_MONTHS_BESIDE            = (24, 60)              # beside the rule
MOVING_MIN_MONTHS_SHARE         = 0.8                   # of those months that must be in the climate record
MOVING_GRID                     = (0.0, 5.0, 0.1)       # the sensitivity tried: m of level per m a year
MOVING_NSE_GAIN                 = 0.01                  # the split gain below which 2010-26 does not call for it (= BALANCE_NSE_TOL)
MOVING_NARROW_M                 = 0.05                  # 1989-96's error must shrink by this (= EXTREMES_NARROW_M)
# Script 48m (SQ-28, SQ-29): a balance level that carries one share of the groundwater dome's own movement
DOME_LINE_M                     = 2400.0                # lake to shore along Script 48e's section
DOME_LAKE_M_OD                  = 7.76                  # the lake's mean level (Script 48e), held at that end
DOME_SHORE_M_OD                 = 1.88                  # mean high water (Script 39, Scripts 48e and 48f), held at the other end
DOME_CELLS                      = 121                   # one every 20 m
DOME_D_BOUNDS                   = (2.0e3, 2.0e5)        # m2 a month: where the dome's one number is looked for
DOME_SHARE_GRID                 = (0.0, 1.5, 0.05)      # SQ-29: the shares tried
DOME_DROUGHT                    = ("2011-01-01", "2012-12-01")   # SQ-28 (5): Martin's two dry years
DOME_DROUGHT_MIN_MONTHS         = 18                    # readings a well needs in them
DOME_8996_MAX_M                 = 0.10                  # SQ-29 (2): the median size of error allowed
DOME_8996_MIN_CLOSER            = 4                     # SQ-29 (2): of 5 wells
DOME_0509_MIN_CLOSER            = 11                    # SQ-29 (3): of 16 wells
DOME_RANWELL_NSE_MIN            = 0.80                  # SQ-29 (4)
DOME_SPLIT_TOL                  = 0.01                  # SQ-29 (5)
DOME_MOVE_MIN_M                 = 0.03                  # a month counts as rising or falling
DOME_EXTREME_MONTHS             = 12                    # the wettest and driest months the section is drawn for
DOME_HALF_LIVES_MO              = (1, 2, 3, 4, 5, 6, 8, 10, 12, 18, 24, 36)   # fading rainfall less PET tried against the height
DOME_SUSTAINED_YEARS            = 60                    # years a changed climate is repeated before the change is read
DOME_JOIN_MAX_M                 = 150.0                 # a well farther from the section line than this is drawn, not joined
# Script 48n (SQ-30): can the record tell a level that moves from one held still?
DOME_CHECK_RECORDS              = 200                   # artificial records in each case
DOME_CHECK_BLOCKS_MO            = (12, 36)              # the model's own errors are drawn in runs of this many months
DOME_CHECK_SEED                 = 20261230
DOME_HOLDOUT_YEARS              = tuple((y, y + 1) for y in range(2011, 2025, 2))   # SQ-31: the two-year blocks left out in turn
DOME_HOLDOUT_MIN_MONTHS         = 18                    # SQ-31: readings a well needs in a block
DOME_HOLDOUT_MIN_BLOCKS         = 6                     # SQ-31: of the 7 blocks
DOME_CEILINGS_M                 = tuple(round(0.1 * i, 1) for i in range(11)) + (float("inf"),)   # SQ-32: the most a level may rise above its recent mean, m of the whole shift
DOME_CEILING_WET                = "2015-16"             # SQ-32 (2): the wet years left out
DOME_FRESH_NSE_TOL              = 0.01                  # SQ-33 (1), (2): the loss of NSE allowed
DOME_FRESH_RMSE_CUT             = 0.02                  # SQ-33 (2): the share by which the pooled error must shrink
DOME_CEILING_TOL_M              = 0.01                  # SQ-32 (2), (3): how much worse than the still level is allowed
DOME_CHECK_MAX_SHARE            = 0.05                  # SQ-30: of the still-level records that may give a share as large as the wells'
DOME_STORE_HALF_LIVES_MO        = (6, 12, 18, 24, 36, 48, 72)   # SQ-34: the memory of the store the wells share
DOME_STORE_MAX_SHARE            = 1.0
DOME_STORE_TOL_M                = 0.005                 # SQ-34 (A), (B): mean block error, metres
DOME_STORE_TOL_POOLED           = 0.02                  # SQ-34 (A): pooled split error, as a share
DOME_SPILL_DEPTHS_M             = (0.0, 0.1, 0.2, 0.3, 0.4, 0.5)   # SQ-34 (B): depth below ground from which a well may drain faster
DOME_SPILL_SHARES               = (0.0, 0.8, 0.1)       # SQ-34 (B): shares of the dome's shift tried with it
DOME_SPILL_MIN_MONTHS           = 6                     # readings above the threshold before a well's extra drainage is fitted
DOME_SPILL_TOL_M                = 0.01                  # SQ-34 (B): in the wet and in the dry years
DOME_HIGH_WATER_PCT             = 90.0                  # SQ-34 (C): the ceiling set at a winter high water, not chosen
DOME_WELL_HIGH_PCT              = 95.0                  # SQ-34 (C), beside the rule: a well's own high water
DOME_SHAPE_BINS                 = 8                     # equal groups of months, driest to wettest
DOME_SHAPE_LAGS_MO              = (1, 6, 12)
DOME_SHAPE_BOOT                 = 2000                  # years drawn whole
# Split-sample test of Model A against Model B (Script 48 1.4.0, D-217): each form is fitted
# on the months before the split and free-run over the months after it from the first
# reading there, and the reverse; a direction is scored only with at least
# MODEL_AB_MIN_TEST_MONTHS observed months to score.
MODEL_AB_SPLIT_DATE            = "2018-01-01"
MODEL_AB_MIN_TEST_MONTHS       = 24
# J-23 (T-173 under Model B), Martin 2026-11-20, set before the numbers were seen: a neighbour's coefficients
# transfer the SHAPE in a group where the median neighbour r2 is within TRANSFER_R2_TOL of own, and the LEVEL where
# the median |bias| is within TRANSFER_BIAS_TOL_M of own (Script 50, transfer_B_*_holds_*).
TRANSFER_R2_TOL                = 0.05
TRANSFER_BIAS_TOL_M            = 0.05
# Script 48r (2026-12-31, SQ-37): the distances, m, that borrowed coefficients are grouped by; the last edge is beyond the widest
# open-dune pair (2.1 km), so the last band is drawn as "over 1000".
TRANSFER_DISTANCE_BANDS_M      = (0, 100, 200, 300, 500, 1000, 5000)
TRANSFER_CORRECTION_MONTHS     = (1, 3, 6, 12)   # shared months a borrowed balance level is corrected by; the first is the method, the rest are shown beside it
# D-332 (J-9 phase 2, Martin 2026-11-12: "the bound as you propose"): Model B's drainage coefficient is
# bounded below. Wherever the free-intercept form is fitted (fit_ssm(intercept=True), the censored fit
# with an intercept, fit_ssm_intercept), a β₃ that would fall below this is held AT it and the others are
# refitted; the fit carries beta_3_bound_binds=True, and β₃'s standard error and p-value are NaN, so the
# well reads "not identified" rather than inventing an uncertainty. 1e-4 per month is no drainage to
# any practical purpose: an e-fold time of about 830 years.
MODEL_B_BETA3_MIN              = 1e-4
# Reversion-time diagnostics beside the published model-free estimate (Script 48 1.6.0, T-119,
# D-255): the wet/dry split is fitted only with ASYM_MIN_PAIRS consecutive-month pairs of each
# sign (two years of each), and a well counts as asymmetric below ASYM_ALPHA (Martin 2026-10-10).
ASYM_MIN_PAIRS                 = 24
ASYM_ALPHA                     = 0.05
MONTHS_PER_YEAR                = 12
# The record-length experiment (Script 50, D-222): each form is fitted on records of these
# lengths (counted in fitted monthly changes, i.e. rows of the SSM frame, so a gap in a record
# lengthens the calendar span but not L) and on each well's full record. Fits shorter than
# SSM_MIN_OBS are the point of the experiment, so it fits down to RECLEN_MIN_FIT_MONTHS — a
# deliberate exception to SSM_MIN_OBS, confined to Script 50. A well's stable length is the
# shortest L from which the median over placements of |beta_3(L)/beta_3(full) - 1| stays below
# RECLEN_STABLE_TOL at every longer L.
RECLEN_LENGTHS_MONTHS          = (24, 36, 48, 60, 80, 100, 120, 144)
RECLEN_MIN_FIT_MONTHS          = 24
RECLEN_STABLE_TOL              = 0.2
# Script 50 1.1.0 (D-225): the CCW-supported datum is the datum of Script 03's sweep that maximizes
# the median CCW 1989-96 hindcast NSE (Model A, comparison window); its band is every datum whose
# median NSE lies within this tolerance of that maximum. Fixed before the run.
RECLEN_DATUM_NSE_TOL           = 0.05
# Script 48 fits every well on two bases — the report's comparison window and the
# full record — and the figure shows one of them; the full record is where a slow
# (forest) response can be identified, the comparison window is what the report's
# per-well coefficients stand on. Both are in the CSVs and the report numbers.
PASTAS_FIGURE_BASIS = "full_record"

# ── Script 50 E8: two drainage time scales per cluster (D-231) ─────────────────
# Pastas's DoubleExponential (two parallel linear stores sharing the recharge) against Exponential, each
# fitted to a cluster centroid and warmed up over the climate record from its last gap, so no starting level
# is fitted. The optimizer starts the stores apart (fast and slow) inside these bounds, in DAYS. The rest is
# the rule fixed before the run (spec NRG_spec_E8_two_store_2026-10-02): the early window and the share of
# its residual the double must remove, the tolerance on the later RMSE, the CCW bias band, and the NW9
# winters (labelled by the January year) with the surface tolerance and the near-surface tolerance.
TWO_STORE_FAST_INIT_DAYS     = 90
TWO_STORE_FAST_BOUNDS_DAYS   = (5, 600)
TWO_STORE_SLOW_INIT_DAYS     = 1500
TWO_STORE_SLOW_BOUNDS_DAYS   = (600, 10000)
TWO_STORE_SLOW_SHARE_INIT    = 0.3
TWO_STORE_EARLY_YEARS        = (2006, 2008)
TWO_STORE_EARLY_REDUCTION    = 0.5
TWO_STORE_LATER_RMSE_TOL_M   = 0.02
TWO_STORE_CCW_BIAS_TOL_M     = 0.10
TWO_STORE_CHECK_WELL         = "nw9"
TWO_STORE_CHECK_CLUSTER      = 5
TWO_STORE_FLOOD_WINTERS      = (2007,)
TWO_STORE_NEAR_WINTERS       = (2009,)
TWO_STORE_DRY_WINTERS        = (2014, 2016, 2024)
TWO_STORE_SURFACE_TOL_M      = 0.05
TWO_STORE_NEAR_TOL_M         = 0.15
# D-266: a store of a two-store fit is identified only if it carries at least TWO_STORE_SHARE_MIN of the
# response; otherwise its e-folding time has no effect on the fit and is emitted as NaN (the fitted value kept
# in a *_raw column). An identified store whose e-fold lies within TWO_STORE_BOUND_TOL (as a fraction, on a
# log scale) of a bound of TWO_STORE_FAST/SLOW_BOUNDS_DAYS is flagged at that bound: the time is then a limit.
TWO_STORE_SHARE_MIN          = 0.01
TWO_STORE_BOUND_TOL          = 0.01

# ── Script 50 E8b and E8c (D-232; spec NRG_spec_E8b_E8c_2026-10-02) ─────────────
# E8b: one non-climatic term added to E8's single store (a step, a relaxing step, a linear trend), its date
# fitted inside CHANGE_TSTART_BOUNDS; CHANGE_SPLIT_DIRECTIONS are the split-test directions the rule uses
# (the reverse direction is fitted on the years after MODEL_AB_SPLIT_DATE, which cannot contain a change
# dated before it). E8c: surface flow (Pastas TarsoModel; ThresholdTransform), judged on the months that
# start within SURFACE_BAND_M of the ground, with a threshold that must lie within
# SURFACE_THRESHOLD_MAX_DEPTH_M of it. A term earns its place only with a BIC better by TWO_STORE_BIC_STRONG.
TWO_STORE_BIC_STRONG          = 10.0
CHANGE_TSTART_INIT            = "2009-01-01"
CHANGE_TSTART_BOUNDS          = ("2005-06-01", "2016-12-31")
# E8b's test 1 uses the FORWARD split alone (Martin, 2026-10-02 13:20, "yes", before any fit was read): the
# reverse split trains on the record from MODEL_AB_SPLIT_DATE, after every admissible change date, so it
# cannot see the change it would be judging. Both directions are still computed and written to 50_15.
CHANGE_SPLIT_DIRECTIONS       = ("fwd",)
SURFACE_BAND_M                = 0.15
SURFACE_THRESHOLD_MAX_DEPTH_M = 0.5
# Pastas cannot optimize a change date or a threshold transform's level (zero finite-difference gradient),
# so Script 50 profiles them: a coarse grid of CHANGE_GRID_COARSE_MONTHS, refined monthly around the best;
# the threshold over SURFACE_THRESHOLD_GRID (m relative to ground).
CHANGE_GRID_COARSE_MONTHS     = 3
SURFACE_THRESHOLD_GRID        = tuple(round(-1.0 + 0.05 * i, 2) for i in range(31))

# E8d (D-234, spec NRG_spec_E8d_rain_event_structure_2026-10-02, approved): did long rain events, which a
# monthly total hides, drive the 2006-08 excess? Daily MIDAS gauges (utils/midas_rain.py). A wet day has at
# least E8D_WET_DAY_MM; a long event is a run of at least E8D_EVENT_MIN_DAYS wet days whose total reaches the
# E8D_EVENT_PCTL percentile of such events in the gauge's own baseline (to E8D_BASELINE_END_YEAR). Winters
# are E8D_WINTER_MONTHS, labelled by January; a winter missing more than E8D_MAX_MISSING_FRAC of its days
# is excluded. Test 1: at least E8D_UNUSUAL_MIN_COUNT of E8D_TEST_WINTERS at or above the baseline's
# E8D_UNUSUAL_PCTL; test 2: E8D_LATER_WINTERS below E8D_FLOOD_WINTER; test 3: the long-event stress on the
# single store, fitted E8D_FIT_START to E8D_FIT_END (the gauge's span), judged as E8b's terms are.
E8D_PRIMARY_GAUGE      = "alaw_01146"
E8D_CHECK_GAUGE        = "valley_01145"
E8D_WET_DAY_MM         = 1.0
E8D_EVENT_MIN_DAYS     = 2
E8D_EVENT_PCTL         = 90
E8D_BASELINE_END_YEAR  = 2005
E8D_WINTER_MONTHS      = (10, 11, 12, 1, 2, 3)
E8D_MAX_MISSING_FRAC   = 0.10
E8D_UNUSUAL_PCTL       = 80
E8D_UNUSUAL_MIN_COUNT  = 2
E8D_TEST_WINTERS       = (2006, 2007, 2008)
E8D_FLOOD_WINTER       = 2007
E8D_LATER_WINTERS      = (2014, 2016)
E8D_FIT_START          = "2005-01-01"
E8D_FIT_END            = "2023-12-31"
E8D_RESIDUAL_REDUCTION = 0.5
E8D_CLUSTERS_WITH_EXCESS = (2, 3, 4, 5)

# E8e (D-235, spec NRG_spec_E8e_felling_regrowth_2026-10-02, approved 23:33): was the 2006-08 high water at NW9
# the felling north of it (data/geo/felling_1998_*) and the pine's return? Per well, the E8 single store fitted
# on the full record; the excess is the mean of the annual mean residuals over TWO_STORE_EARLY_YEARS, counted
# only at wells with at least E8E_MIN_EARLY_MONTHS readings in those years, and the later level the same over
# E8E_LATER_YEARS. Test 1 (place): Spearman rho of excess against 01_locations dist_1998_replant_m below 0 at
# p < E8E_P, and |rho| above that for dist_coast_m; Mann-Whitney within E8E_NEAR_M against the rest reported
# beside it. Test 2 (timing): NW9's first year after E8E_TIMING_BASE_YEARS whose annual mean residual is below
# half their mean, against the year the canopy ratio (Script 41, E8E_CANOPY_REGION, E8E_CANOPY_VIEWPOINT) is
# halfway from its first frame to its highest, within E8E_TIMING_TOL_YEARS. Test 3 (reported): open-dune wells
# beyond E8E_FAR_M.
E8E_MIN_EARLY_MONTHS   = 12
E8E_LATER_YEARS        = (2012, 2023)
E8E_P                  = 0.05
E8E_NEAR_M             = 250.0
E8E_FAR_M              = 500.0
E8E_TIMING_BASE_YEARS  = (2006, 2007)
E8E_TIMING_TOL_YEARS   = 2.0
E8E_CHECK_WELL         = "nw9"
E8E_CANOPY_REGION      = "felling_1998_1"
E8E_CANOPY_VIEWPOINT   = "vp1"

# E8f (D-236, spec NRG_spec_E8f_shore_clearance_step_2026-10-03, approved 2026-10-03 07:49): did the shore clearance
# (data/geo/forest shore clearance April 2015.kml - the name is not a date: cleared between May 2012 and March 2017 by
# the aerial imagery, Martin 2026-11-25; a 2026-10-03 Landsat reading, GEO_PROVENANCE, put it in Oct 2014-Mar 2015) put a step
# into the wells around it? Per well, the E8 single store plus one step (One) whose date is profiled monthly over
# E8F_STEP_WINDOW; a well needs E8F_MIN_SIDE_MONTHS readings either side. Near wells lie within E8F_NEAR_M of the
# strip, placebo wells beyond E8F_FAR_M. A well has a step if BIC improves by TWO_STORE_BIC_STRONG and the step's
# 95% interval excludes zero. Test 1: any of E8F_CONTROL_WELLS has a step; test 2: at most E8F_PLACEBO_MAX_FRAC of
# the placebo wells do (else the shift is site-wide).
# 2026-11-25 (Martin): widened from ("2014-10-01", "2015-04-01") to the aerial-imagery bracket, so the date is
# estimated rather than assumed (Script 50d 1.1.0).
E8F_STEP_WINDOW        = ("2012-06-01", "2017-03-01")
E8F_MIN_SIDE_MONTHS    = 24
E8F_NEAR_M             = 500.0
E8F_FAR_M              = 1000.0
E8F_CONTROL_WELLS      = ("ceh19", "ceh17", "ceh4")
E8F_PLACEBO_MAX_FRAC   = 0.2
# Check, reported and never the rule (added after the first exercise showed the near wells' steps dated at the window's
# opening edge): at each near well with a step, the step date profiled quarterly over E8F_WIDE_WINDOW; a step that
# belongs to the clearance should land inside E8F_STEP_WINDOW there too.
E8F_WIDE_WINDOW        = ("2008-01-01", "2020-12-01")
E8F_WIDE_STEP_MONTHS   = 3

# Headline rainfall lag applied in the SSM and all per-well OLS regressions.
# All scripts import this value rather than defining their own copy.
#
# History: originally set to 1 to compensate for a bucketing convention that
# assigned end-of-month / start-of-next-month field readings to the FOLLOWING
# calendar month (e.g. a reading on 01/09 representing August's water level
# was bucketed to September). With lag-1 rainfall, September's model row used
# August's rainfall — giving the correct physical pairing despite the
# mislabelled month.
#
# After fixing the bucketing in Script 01 (day ≤ 15 → previous month), the
# well data is correctly labelled and lag-0 gives the correct physical pairing.
#
# The pairing is NOT unchanged for the whole record, and an earlier version of
# this comment said it was. Of the 278 reading dates in
# Newborough_Cleaned_For_Model.csv, 160 (57.6%) fall on day ≤ 15: their bucket
# moves back a month, the lag drops to zero, and the rainfall they pair with is
# the same as before. The other 118 (42.4%) fall after the 15th, so their bucket
# does NOT move and dropping the lag pairs them one month later. Under the old
# scheme a 31 October reading — an October change — was regressed against
# September rainfall; lag-0 fixes that. A fit spans the whole record, so
# coefficients from before and after the fix are not comparable.
HEADLINE_LAG = 0

# ── UKCP18 seasonal climate-change multipliers ───────────────────────────────
# Applied to the OBSERVED P and PET series (Scripts 19, 26b, 48, 50a-e); each
# held its own copy until 2026-08-18, the mirrored-local pattern this file exists
# to prevent.
#
# 2026-12-20 (Martin; D-382; changelog 2026-12-20j): RE-DERIVED from the UKCP18
# probabilistic land projections (CEDA land-prob/uk/country/rcp85, Wales, v20220425),
# baseline 1981-2010 (b8110), 3,000 joint samples, on the windows these factors are
# applied to (winter = WINTER_WET_CLIMATE_MONTHS, Nov-Mar; summer =
# SUMMER_DRY_CLIMATE_MONTHS, May-Sep); 50th percentile of each factor. Report:
# working/updates/drafts/UKCP18_rederivation_2026-12-20.md (private), section 7; from
# 2026-12-23 (D-383 (5)) the factor file, its method and the scripts are public:
# data/ukcp18/README.md and tools/ukcp18/.
#   P: the samples' precipitation change.
#   PET: UKCP18 gives none. PET is Thornthwaite (01_data_prep.thornthwaite_pet_m)
#     driven by each sample's projected temperature with the heat index HELD at its
#     observed trailing series (Martin: "let's not recompute the heat index ... reserve
#     managers would want [a Penman-like drop] if they're unable to calculate Penman").
#     Recomputing the heat index damps the response (the formula's exponent rises
#     with I); Oudin and Penman-Monteith are computed beside it for comparison
#     (UKCP18_SAMPLE_FACTORS, Script 50b's method pass).
# The factors these replaced (2050s 1.10/0.85/1.05/1.20, 2080s 1.20/0.70/1.10/1.35)
# had no recorded product or baseline; they matched DJF/JJA medians rounded to 5 %.
UKCP18_SCENARIOS = {
    "2050s": {"sP_w": 1.103, "sP_s": 0.873, "sPET_w": 1.233, "sPET_s": 1.160},
    "2080s": {"sP_w": 1.197, "sP_s": 0.756, "sPET_w": 1.440, "sPET_s": 1.338},
}
# The PET methods of Script 50b's comparison, keyed as the columns of the per-sample
# factor file (data/ukcp18/ukcp18_b8110_sample_factors.csv, public from 2026-12-23, D-383 (5);
# private under working/data/ukcp18/derived/ until then; paths.UKCP18_SAMPLE_FACTORS). The first is the
# headline (UKCP18_SCENARIOS' PET).
UKCP18_PET_METHODS = ("thornthwaite_I_baseline", "thornthwaite_I_recomputed", "oudin", "pm")

# Canopy interception fraction for Corsican pine (Freeman, 2008).
# Measured at C5 (Coastal Forest) throughfall gauge, applied to all forested
# clusters (C4 and C5). Interception is a PARTITION of the atmospheric energy
# budget, not a term additive to PET: it is subtracted from rainfall exactly
# once, and only where the term it modifies was not itself fitted on gross
# rainfall. Script 03 fits the SSM on gross P and above-canopy PET, so the
# canopy loss is already inside the fitted β — reducing P̄ again double-counts.
#
# (This block sat 21 lines above, separated from its constant by the whole
#  UKCP18 scenario section; moved here 2026-08-25 so the value meets its reason.)
#
# See INTERCEPTION_TREATMENT.md for the full derivation.
FOREST_INTERCEPTION = 0.24
# The thinning scenario (Scripts 19 and 21): a heavy thin removes this fraction of
# the canopy, so its interception is FOREST_INTERCEPTION * (1 - THINNING_FRACTION)
# ... written as FOREST_INTERCEPTION * THINNING_FRACTION where the two are equal.
# Was the literal 0.5 in both scripts until 2026-09-21; the documents call it
# "50% thinning".
THINNING_FRACTION = 0.5

# Open-dune end state of a clearfell (T-97, D-239; Martin 2026-10-04: "in the scenario viewer just do the
# analysis on a cluster basis"; "Isn't C4 C2 with trees, and C5 C3 with trees?"). Each felled forest cluster
# takes its open-dune counterpart's centroid coefficients under each form - C4 the high ground, as C2; C5 the
# low coastal ground, as C3 - and the change in the equilibrium level is reported as a BOUND (Script 19): a
# cluster's equilibrium sits near its own mean depth, so the swap carries position and topography as well as
# canopy. The scenarios themselves stay anchored to the felled well (D-239).
END_STATE_OPEN_DUNE_COUNTERPART = {4: 2, 5: 3}   # forest cluster -> open-dune cluster

# D-333 (Martin 2026-11-12): the clearfell/thinning scenarios built from a beta_2 multiplier of single-well era
# refits (clearfell_common.load_clearfell_impact_b2_multiplier / load_clearfell_b2_multiplier) and the 09b
# delta-beta_3 scrape bars are WITHDRAWN pending their rebuild on the observed BACI step (task T-209). Their values
# are unchanged; Scripts 09b, 09d, 19 and 21 append D333_WITHDRAWN_NOTE to the note of every report-number key
# built from them and write D333_WITHDRAWN_STATUS in the `status` column of their scenario CSV rows.
D333_WITHDRAWN_NOTE   = (" — WITHDRAWN (D-333): built from a beta multiplier of single-well era refits, "
                         "inside its noise; pending T-209")
D333_WITHDRAWN_STATUS = "withdrawn (D-333)"

# Shielding test (T-97, D-239; Martin 2026-10-04: "the shielding effect of the forest in preventing the drying of
# the surface"): Script 10e splits the draw coefficient into canopy-on and canopy-off months before and after the
# 2017 felling. Canopy-on is the May-Oct window the broadleaf beta_2 profile uses (BROADLEAF_B2_SUMMER below);
# loss of shielding predicts the canopy-on draw rising after felling.
CANOPY_ON_MONTHS = (5, 6, 7, 8, 9, 10)

# Clearfell and broadleaf conversion as ranges (Martin 2026-10-04): the D-239 form (draw only) and a bound that
# returns the canopy's interception difference as recharge (FOREST_INTERCEPTION -> 0 for clearfell, ->
# BROADLEAF_INTERCEPTION for broadleaf). The felled compartment (4.2 ha) is narrower than the drawdown reach, so
# a recharge gain there would spread into the surrounding forest; a felling wider than the reach would keep it.
# The literature on sandy soils favours a gain under broadleaf (Sonnenborg et al., 2017).

# Interception-fraction sweep (Script 17, 17_wtf_06). FOREST_INTERCEPTION is a
# literature value (Freeman 2008), not a fitted one, so the Approach-B result
# "corrected forest Sy falls within the open-dune range" is conditional on it.
# The sweep re-evaluates the forest clusters' event-median Sy at every F on this
# grid and reports the F-interval over which the result holds. Added 2026-09-07
# (Paper 1 R1/R2; reviewer-facing sensitivity).
INTERCEPTION_SWEEP_MIN  = 0.00
INTERCEPTION_SWEEP_MAX  = 0.40
INTERCEPTION_SWEEP_STEP = 0.02

# Group IDs carrying forest canopy (Corsican pine). These receive the
# interception correction in water-balance, WTF, and scenario scripts.
# D-348: groups 4 (C4 Main Forest) and 5 (C3f, the Western Dune's forest wells). Under k = 5 these were the clusters
# C4 and C5; the ids are unchanged, so every consumer of FOREST_CIDS keeps working (land cover by group, D-348 (5)).
FOREST_CIDS = (4, 5)
# The percentiles report9 SS4.9.2 quotes for the spread of per-well SSM R2 across the open-dune wells
# (the clusters not in FOREST_CIDS): the middle 80 % of wells, so one unusual well at either end does
# not set the range. Script 03 emits them (1.101.0, Martin 2026-10-10).
R2_SPREAD_PCTL = (10, 90)
# report9 SS4.14.2: an open-dune well within the coastal reach counts as ELEVATED when its annual minimum
# stands above the inland baseline by more than this many standard errors of the 1951-53 comparison
# (ranwell_sigma_m_combined_all, Script 44): beyond what measurement and registration error explain.
# 2 is the same 2-sigma the comparison already uses for "resolved" (Martin 2026-10-10: "4").
RANWELL_ELEVATED_K_SIGMA = 2.0
# report9 SS4.8.1: a WET year is a hydrological year (Oct-Sep) whose rainfall surplus P - PET lies above
# this percentile of all complete hydrological years in the RAF Valley record - rainfall, not the water
# table, so the sentence is not true by definition (Martin 2026-10-10: "3 i"). Script 14 emits it.
WET_YEAR_PMINUSPET_PCTL = 50
# report9 SS4.8.1 sets the recent C1 summers against the rule above: "three of the eight most recent years".
RECENT_SUMMER_MINIMA_N = 8

# --- WTF Approach C: rapid-recharge-event method (Script 17) -------------------
# Third, methodologically independent Sy estimator after Crosbie et al. (2005).
# Where Approach A corrects for drainage mechanistically (via β₃) and Approach B
# applies no correction (bias-low), Approach C selects episodes in which the
# drainage contribution to the observed rise is negligible *by construction* —
# short, sharply-rising events following a multi-month drainage baseline. The
# naïve Sy = ΣR / Δh is then approximately unbiased without a β₃ term.
# A candidate episode requires C_DRY_BASELINE prior months of Δh ≤ 0 (drainage-
# only quasi-steady state), starts on the first month with Δh > 0, runs until
# Δh ≤ 0 or the C_MAX_DURATION cap (whichever first), and must accumulate a
# cumulative head rise ≥ C_MIN_RISE_M. Per-episode Sy is filtered to the
# physical range [WTF_C_SY_MIN, WTF_C_SY_MAX]; the cluster estimate is the
# median with a WTF_C_BOOTSTRAP_N-resample 95 % CI (seed WTF_RAPID_BOOT_SEED).
# Approach C is a *reported* triangulation only — it does NOT propagate
# downstream; the event-based per-well Sy (Approach B, Script 18) remains the
# pipeline-consumed canonical. See Methods Supplement §S.12.
WTF_C_DRY_BASELINE   = 2       # consecutive prior months of Δh ≤ 0 required
WTF_C_MIN_RISE_M     = 0.05    # minimum cumulative episode head rise (m)
WTF_C_MAX_DURATION   = 2        # maximum episode length (months) — "rapid" cap
WTF_C_SY_MIN         = 0.01    # per-episode Sy physical-plausibility floor
WTF_C_SY_MAX         = 0.50    # per-episode Sy physical-plausibility ceiling
WTF_C_BOOTSTRAP_N    = 1000    # median-CI bootstrap resamples
WTF_RAPID_BOOT_SEED  = 20260611  # fixed seed — Approach C median-CI bootstrap

# --- WTF Approach B: event method (Scripts 17 cluster, 18 per well) -----------
# A month is a qualifying rising-limb event when the head rises by more than
# WTF_EVENT_MIN_RISE_M and net recharge exceeds WTF_EVENT_MIN_NET_RECH_M; its
# Sy_i = net R / dh is kept only inside (WTF_EVENT_SY_MIN, WTF_EVENT_SY_MAX).
WTF_EVENT_MIN_RISE_M     = 0.005   # minimum detectable water-table rise (m)
WTF_EVENT_MIN_NET_RECH_M = 0.010   # minimum net recharge (m)
WTF_EVENT_SY_MIN         = 0.01    # per-event Sy plausibility floor (exclusive)
WTF_EVENT_SY_MAX         = 0.50    # per-event Sy plausibility ceiling (exclusive)

# --- Forest drawdown-propagation model (Script 20, plot_drawdown_propagation) -
# Steady-state drawdown around the forest block is modelled as a cone
# H0·exp(-d/λ), where the e-folding length λ = sqrt(K·b / (Sy·β₃_daily)) is
# derived live from the C3 propagation-medium Sy (WTF, Script 17) and β₃
# (SSM, Script 03); only the fixed model inputs are centralised here.
# ── BACI drift design (D-111, M14) ────────────────────────────────────────────
# Which covariate carries the differential drift between the Impact well and its
# controls in the paired clearfell BACI (Script 10a).
#
#   "easting"        delta_easting x months_since. The design every committed
#                    number before 2026-09-02 was produced under. Kept reachable
#                    so the equivalence below can be DEMONSTRATED, not asserted.
#   "coastal_free"   the coastal differential x months_since, coefficient FITTED.
#                    D-111's adopted design. With s_coast free this is the
#                    easting design re-parameterised - identical step, p-value
#                    and AIC to machine precision - so no published number moves.
#   "coastal_fixed1" the same column SUBTRACTED FROM y as an offset, not fitted,
#                    which is what "fixed at 1" has to mean. Reported as D-111's
#                    stated sensitivity (+77.2 mm against the published +113),
#                    NOT as the headline.
#
# 10k is deliberately NOT switched by this flag: its per-well easting term is a
# genuine spatial interaction rather than a rescaled time trend, so the
# equivalence does not carry and the same substitution there is a real design
# change with its own answer (D-111 Revisit-if).
# D-354 (Martin, 2026-11-30: "Easting"): the headline coastal fit now starts in 2010 (COASTAL_FIT_START) and its reach
# (~480 m) lies inside the Impact well (553 m) and the Forest controls (955 m), so the coastal differential between them
# is zero and the coastal column would remove no drift (clearfell step ~16 mm). D-111's premise - coastal_free is the
# easting design re-parameterised - no longer holds; the easting design, which fits the differential drift the data
# show (pre-fell Impact - Forest -13.3 mm/yr, p = 0.006), is the headline again. Was "coastal_free" (D-111).
BACI_DRIFT_DESIGN = "easting"

# Which row of 25_14_correction_diagnostic.csv donates the coastal amplitude.
# The all-season canopy fit, per M14's decision-4 note: 10a's BACI displacement
# is a monthly all-season centroid difference, not a summer minimum, so the
# MAM-fitted gradient is the wrong donor.
BACI_COASTAL_DONOR_FIT = "full_lincap_canopy"

#   DRAWDOWN_H0_MM : forest interception deficit at the felling edge (mm).
#   DRAWDOWN_K_MDAY: aquifer hydraulic conductivity (m/day; Betson 2002).
#   DRAWDOWN_B_M   : saturated aquifer thickness used for λ (m) — since 1.155.0 C3's DRAWDOWN_B_BY_CLUSTER value.
# Previously hardcoded as in-function locals in Script 20.
DRAWDOWN_H0_MM  = 150.0
DRAWDOWN_K_MDAY = 6.0
# DRAWDOWN_B_M IS AN ASSUMPTION, NOT A MEASUREMENT (documented 2026-09-11).
# Its neighbour cites Betson 2002; this one cites nothing, and it is the weakest
# input to λ.
#
# CORRECTED 2026-11-07 (Martin). This comment used to say "NOTHING IN THE
# REPOSITORY CONSTRAINS IT: the DEM carries no bathymetry, there are no borehole
# logs ... Any value here stands until someone augers to the till." THAT WAS
# WRONG, and it was wrong in a way that propagated: a session repeated it to
# Laurence Jones as "coring is the only thing that would settle this". Coring was
# done. Four boreholes were logged for Betson et al. (2002) and their constraints
# are tabulated in our own Supplementary Material, Table S2.1:
#
#     Water borehole  E 241,721   >= 12.8 m  (minimum; drilling never reached substrate)
#     NH1             E 241,734      6.5 m
#     NH2             E 242,024      6.5 m
#     Borehole 3      E 242,837      3.65 m
#
# They thin monotonically eastward, which S2.1's caption states and which S2.2
# then models per cluster via the beta_1 proxy (C1 at the NH boreholes' 6.5 m,
# C3 at the Water borehole's >= 12.8 m, C5 thinning toward the Menai Strait).
# So b is CONSTRAINED, at four points, and it is NOT one number: 5.0 here sits
# below three of the four. What is still true is that the substrate is unmapped
# between those points, and that 01_dry_depths.csv gives depth to water, not
# depth to base.
#
# λ = √(Kb/(Sy·β₃)) goes as √b, which makes the reach forgiving of it: b at 3 m
# gives λ ≈ 176 m and b at 8 m gives ≈ 287 m against ≈ 226 m here — a factor of
# two in b is ±41% in λ, inside the "roughly a factor of two of input
# uncertainty" REACH_QUOTE_NEAREST_M already declares below.
#
# What the 2026-09-11 drumlin reading changes is the CHARACTER of the
# uncertainty, not its size. If the aquifer floor is glacial till moulded into
# NE-SW drumlinoid ridges (BGS: ice flowed NE->SW across Anglesey; drumlin long
# axes lie NE-SW with the striae), then b is not merely uncertain but SPATIALLY
# PATTERNED — systematically thinner over the crests and thicker in the troughs,
# along a known axis. A single λ is then a site average standing in for a field.
# Read by Script 20 only, so the exposure is contained.
# [Superseded 2026-12-06 by the per-cluster block below (J-55): the text above is kept as written.]
# ── 2026-12-06 (J-55, T-185 and T-180; Martin, card q-2026-12-06-j55-borehole-b: "1. B: C3 = 6.5 m (NH1/NH2), the
# per-cluster set above; T-180 wedge along the borehole plane") ─────────────────────────────────────────────────────
# The site-wide 5.0 m is RETIRED. b is set PER HYDROGEOLOGICAL CLUSTER (D-348 ids; C3f and C3o share C3's value) from
# the boreholes WHERE THEY LIE under the current clusters, not from Table S2.2's geological-context column, which was
# written under the five-cluster scheme. Measured against 03_master_data.csv (2026-12-06,
# working/updates/NRG_J55_borehole_cluster_question_2026-12-06.md):
#     Water borehole  >= 12.8 m   7 m from NW1 (C3o)            NH1  6.5 m   129 m from CEH39 (C3o)
#     Borehole 3        3.65 m   19 m from D44 (C2)             NH2  6.5 m   194 m from D25 (C3o)
# So C3 holds three boreholes (12.8 min at its northern end, 6.5 twice at its southern end, where its centroid
# lies) and its median, 6.5 m, does not depend on the Water borehole's unknown true depth. C1 and C4 have none.
# (easting, northing, b_m, is_lower_bound) — Supplementary Material Table S2.1, Betson et al. (2002).
DRAWDOWN_BOREHOLES = {
    "Water":      (241721.0, 364133.0, 12.8,  True),
    "NH1":        (241734.0, 363306.0,  6.5,  True),
    "NH2":        (242024.0, 363107.0,  6.5,  True),
    "Borehole 3": (242837.0, 363288.0,  3.65, True),
}
# CORRECTED 2027-01-02 (D-371 Note; Martin's card, 11:50 UTC: "Keep 6.5 m, call it a minimum"): NH1, NH2 and Borehole 3 were
# flagged as measured. Bristow's logs (literature/Newborough boreholes final.pdf) say each was stopped in fine sand, its base not
# reached, so all four values are lower bounds and MEASURED below reads "the depth drilled". The one hole that met bedrock is the
# Forest borehole (7 m; no surveyed position, so not listed). Betson et al. (2002) put the average over most of the aquifer at
# about 20 m, which is the top of DRAWDOWN_B_RANGE_M now. The working values are unchanged.
DRAWDOWN_B_BY_CLUSTER = {
    1: 6.5,    # C1 Lake Edge   ASSIGNED, no borehole: shallow till / estuarine substrate (S2.2), NH value carried over
    2: 3.65,   # C2 Dune        DRILLED (a minimum): Borehole 3 lies inside C2 (19 m from D44)
    3: 6.5,    # C3 Western Dune DRILLED (a minimum): NH1 and NH2 lie inside C3o; the median of C3's three boreholes
    4: 12.8,   # C4 Main Forest ASSIGNED, deep aeolian sand as C3's north; the Water borehole (nearest, ~575 m) is a
               #                MINIMUM, so this is a lower bound
}
# Lambda, D and every drawdown / SLR / clearfell / trial-block construction in Script 20 are built from C3o's Sy and
# beta_3, so they take C3's b. DRAWDOWN_B_M is kept as that value under its old name, because the documents bind it
# as a number field (DRAWDOWN_B_M_dp0/_dp1): it is DERIVED here, not a separate assumption. Was 5.0.
DRAWDOWN_B_M    = DRAWDOWN_B_BY_CLUSTER[3]
# T-180: the spatial SENSITIVITY. NOT A MEASUREMENT — the aquifer base is unmapped between four points, so this is an
# ASSUMED geological pattern (deep sand on the western platform thinning east and south over till and estuarine
# deposits) and must be labelled as one wherever it is quoted. A planar wedge, b_max at one end of the monitoring
# network and b_min at the other, linear between and clipped outside, along the gradient direction of the plane
# least-squares fitted through DRAWDOWN_BOREHOLES (thickest toward the NNW; Script 20 computes the axis from the
# boreholes, so it moves if a borehole is added). The network's extent along the axis is the projection of every
# well in 03_master_data.csv. Script 20 reports b and lambda at each group's cluster-level centroid under the wedge
# and under the fitted plane itself, beside the per-cluster headline; neither replaces it.
DRAWDOWN_B_PROFILE = {"b_max_m": 15.0, "b_min_m": 2.0, "axis": "borehole_plane_gradient"}
# The ranges the report quotes lambda's sensitivity over (report8 §3.7.4: K 2-20 m/day, b 3-8 m):
# Script 20 emits drawdown_lambda_at_K_min/max and _at_b_min/max from them (T-96, 1.81.0). Bounds
# of a sensitivity sweep, not estimates; the point values above stay the headline.
DRAWDOWN_K_RANGE_MDAY = (2.0, 20.0)
DRAWDOWN_B_RANGE_M    = (3.0, 20.0)   # was (3.0, 8.0) until 2027-01-02: see the note under DRAWDOWN_BOREHOLES
# The drawdown levels the documents quote a reach for (report §4.11, §4.12): Script 20
# writes drawdown_contour_<L>mm_m and scrape_reach_<L>mm_m for each (1.45.0, T-84).
DRAWDOWN_QUOTE_LEVELS_MM = (50.0, 10.0)

# Display granularity for the modelled reach. λ is derived from an assumed
# hydraulic conductivity and saturated thickness, so it carries roughly a factor
# of two of input uncertainty and is quoted to the nearest tens of metres
# throughout the corpus. This constant is the rounding applied where the reach is
# WRITTEN ON A FIGURE OR PRINTED; it is never applied to the value used to build
# the drawdown field, nor to the value stored in 20_report_numbers.csv.
REACH_QUOTE_NEAREST_M = 10.0

# m_P achievability classes (report Conclusion 6; Script 11c, and the Forecaster via 11b):
#   achievable m_P < MP_ACHIEVABLE_MAX; marginal (wet winters only) up to MP_MARGINAL_MAX; unreachable at or above it.
MP_ACHIEVABLE_MAX = 1.5
MP_MARGINAL_MAX   = 2.5

# Newey-West (Bartlett) lag window, in months, for the clearfell BACI ANCOVA (D-240): one year, so the
# seasonal cycle the residuals carry is inside the window. A seasonal subset uses one year of its own months.
BACI_HAC_MAXLAGS_MONTHS = 12

# Climate-timescale sensitivity of the clearfell era steps (Script 10a 1.35.0, 10a_19; Martin 2026-12-16,
# card sep-climate-2026-12-16 option 1). Monthly P-PET enters as exponentially weighted means with these
# half-lives (months), alone and in the combinations below, in place of the cumulative water balance,
# which has no decay. The half-lives span a season to two years; they were chosen, not tuned.
CLIMATE_EWMA_HALFLIVES_MONTHS = (3, 6, 12, 24)
CLIMATE_EWMA_SPECS = ((12,), (24,), (3, 12), (6, 24), (3, 6, 12, 24))

# Open wells beside the forest edge (Martin 2026-12-16: "Nw 13 is close to the forest similar to NW9"; card
# nw13-forest-edge-2026-12-16, option 1). Not under canopy (in_forest False) but 57 m from the forest edge
# (Script 20 dist_forest_m), and NW13 hindcasts 1989-96 like the forest wells. Scripts 39, 50a and 50c leave
# these out of "open ground" and name them separately, as NW9 is named.
FOREST_EDGE_OPEN_WELLS = ("nw13",)

# Reduced field round (T-109; tools/survey_round.py, not a pipeline step). The experiment wells come
# from clearfell_common / scraping_common; these are the extras Martin reads that no analysis lists.
SURVEY_MUST_KEEP_EXTRA     = ("ceh40", "ceh41", "ceh42")   # scrapes read only since they were cut
SURVEY_TOL_RMSE_MM         = 25.0    # cluster-mean monthly anomaly, held-out years
SURVEY_TOL_TREND_MM_YR     = 2.0     # cluster-mean trend over the held-out years
SURVEY_TOL_SUMMER_MIN_MM   = 30.0    # mean absolute error of the annual Jun-Sep minimum
SURVEY_FIT_START           = "2011-01-01"
SURVEY_SPLIT_ENDS          = ("2016-12-31", "2018-12-31", "2020-12-31")   # train to; test after
SURVEY_PRIMARY_SPLIT_END   = "2018-12-31"
SURVEY_FULL_ROUND_HOURS    = 10.0    # Martin, 2026-10-06: last month's round of all wells
SURVEY_WALK_KMH            = 3.0     # assumed walking speed over dunes (to calibrate)
SURVEY_PATH_FACTOR         = 1.3     # walked distance / straight-line route
SURVEY_MAX_ROUND_HOURS     = 9.0     # Martin, 2026-10-04: keep the round under nine hours

# --- Scrape rise-zone + coastal-retreat geometry (Scripts 20, 09d, 09f) --------
# Shared geometry constants for the scrape drain-cone and coastal-erosion fields.
# Previously declared as in-function or module locals in Script 20 and mirrored
# in Scripts 09d/09f; centralised here so all three read one definition.
#   SCRAPE_RISE_BUFFER_M : radius of the scrape rise (slack) zone (m); the
#                          drawdown cone is measured from this buffer outward.
#   COAST_RETREAT_M      : SUPERSEDED 2026-11-23 (J-33, Martin: "option 2") AS THE DRAWN EVENT.
#                          The Storm-Brendan-scale exemplar of Pye & Blott (2024), 6 m. No
#                          figure draws it now: Scripts 20, 09f and 09g read the MEASURED
#                          event (Script 40's 2019-20 winter median displacement) through
#                          utils.coastal_utils.load_measured_event_retreat. RETAINED only as
#                          Script 40's labelled comparator. Per D-075 the measured value is a
#                          result and does not belong in this file.
#   COAST_RETREAT_RATE   : SUPERSEDED 2026-08-29 (D-090). NO SCRIPT DIVIDES BY
#                          THIS ANY MORE. It was the normaliser converting a
#                          retreat event to an edge drawdown, and it was a
#                          SIX-YEAR window (2014-2020, from a newspaper report)
#                          divided into a delta_0 fitted over the WHOLE record —
#                          so the ratio was never a sensitivity. The divisor is
#                          now MEASURED by Script 40 over 2006-2026, a window
#                          matched to delta_0's own span to 99 %, and read live
#                          by utils.coastal_utils. The measured rate is 2.321
#                          m/yr, so h0 went from 22.65 mm to 81.00 mm.
#                          RETAINED only so Script 40 can emit the old
#                          construction beside the new one for comparison, and
#                          because the documents still cite it while they are
#                          brought up to date. Do not reintroduce it as a
#                          divisor; and per D-075 the replacement does not
#                          belong in this file, being a fitted result.
SCRAPE_RISE_BUFFER_M = 10.0
COAST_RETREAT_M      = 6.0
COAST_RETREAT_RATE   = 8.3
# Georeferencing RMSE of the 1899 shoreline (data/geo/GEO_PROVENANCE.md: 27 GCPs, RMSE 5.95 m,
# 3.27 m with two outliers excluded); Script 40 emits it as a rate over the 1899-2006 pair span
# (report8 §3.7.4 "about 0.06 m/yr", T-96, 1.81.0). A provenance value, not a measurement here.
SHORELINE_1899_GEOREF_RMSE_M = 5.95

# Near band of the CEH36 uphill propagation test (Script 09b 1.9.0). The uphill transect
# runs 247-776 m from CEH36; the documents test the wells inside this distance - the eight
# nearest, closing before CEH34 (606 m) and CEH1 (776 m) - with a one-sample t-test of the
# BACI-corrected delta-beta3. A reporting band, not a fitted reach.
SCRAPE_PROPAGATION_NEAR_M = 575.0

# --- Shoreline-retreat measurement (Script 40) ---------------------------------
# The measurement that makes the retreat series a pipeline output rather than a
# session computation (D-085, D-086). Its estimator is SIGNED shore-normal
# displacement: nearest distance is always positive and so cannot see
# progradation, a sign change, or a floor, which is why a field with no
# progradation anywhere once read as a clean rate.
#
#   SHORE_NORMAL_SPACING_M   : spacing of shore normals along the later line (m).
#   SHORE_NORMAL_MAX_RANGE_M : bound on the ray search; beyond it, no hit -> NaN,
#                              never zero.
SHORE_NORMAL_SPACING_M   = 25.0
SHORE_NORMAL_MAX_RANGE_M = 400.0

# Highest independently surveyed retreat rate on this frontage (m/yr).
# Pye & Blott (2024), NRW Evidence Report 787: 16.3 m over 2013-2022 at the most
# active point of the Twyni Penrhos profile. THE INDICATOR TRAVELS WITH THE
# NUMBER and is the whole point of the comparison: theirs is a DUNE-TOE sequence,
# while the digitised lines are the warren's seaward EDGE, which sits 20-34 m
# landward of the 3-4 m AOD toe band and 5-6 m higher up the profile (measured
# against the LiDAR DTM, 2026-08-29). The two agree only if the profile
# translates without changing shape. Used by Script 40's floor test, where a
# whole-frontage MINIMUM at or above this most-active-point MAXIMUM is taken as
# evidence that the field is not a measurement of a shoreline.
PUBLISHED_MAX_PROFILE_RATE = 1.8

# Gate tolerances for Script 40 — DELIBERATELY UNSET (None).
# Per the signed-off spec, these are not chosen before the distributions they
# judge are known: a threshold guessed ahead of the data is a guess dressed as a
# gate. Script 40 reports the measured control displacement and sagitta bound and
# treats None as FAILING, so the headline stays withheld until they are set from
# observation. The acceptance criterion for whichever values are chosen is that
# they must be CAPABLE OF FAILING on the committed lines - a tolerance that would
# not flag the present ~25 m offset is decoration - and Script 40 asserts that
# at run time rather than leaving it to the reader.
# SET FROM OBSERVATION 2026-08-29, not guessed ahead of it (D-089).
#
# SHORE_CONTROL_TOLERANCE_M. The 1/1/2006 imagery was traced twice, the second
# time BLIND. The two independent lines differ by |offset| median 2.34 m, p90
# 5.14, p95 5.53, max 11.57 - that IS the digitising-plus-registration error of
# this process, measured rather than assumed. The tolerance is the p95 rounded
# up. It is capable of failing and would have: the sparse 14-vertex 2026-08-28
# line differs from the blind trace at p95 36.98 m, and the 7-8 m systematic
# displacement of the withdrawn coast2020 line also exceeds it.
SHORE_CONTROL_TOLERANCE_M        = 6.0
#
# SHORE_GENERALISATION_TOLERANCE_M. Measured chord-sagitta bound on the current
# series is 3.829 m (26/36/41/86 vertices). Set at 5.0 m: the current lines pass
# with margin, and the old sparse series - whose bound was 7.467 m - would not.
SHORE_GENERALISATION_TOLERANCE_M = 5.0

# --- Coastal-gradient reference distance (Script 25) ---------------------------
# The distance at which the headline coast-edge trend is quoted (m).
#
# The decay fit's delta_0 is the amplitude at d = 0, the shoreline, where no
# well sits — so it is an extrapolation beyond the network, and it is the one
# place the linear-capped and exponential forms disagree materially. Quoting the
# headline at a distance the network actually covers gives a number the data
# constrains and makes the functional-form choice a methods footnote rather than
# a headline decision (D-047).
#
# 150 m is the nearest round distance inside the observed range, so the headline
# is interpolated, not extrapolated. Script 25 checks this against the panel's
# own minimum distance on every run and warns if a change to the well set ever
# leaves the reference outside the data — the value must not be trusted blind
# if the near-shore wells change.
COASTAL_REFERENCE_DISTANCE_M = 150.0

# --- The rain memory of the coastal fit (Script 25, D-395) ---------------------
# Half-life, in months, of the water-balance anomaly the coastal panel conditions on. Chosen on AIC over
# COVARIATE_SWEEP_HALF_LIVES_MO on the headline window (25_15_covariate_specification_range.csv holds the family).
COASTAL_RAIN_MEMORY_HALF_LIFE_MO = 8.0

# --- Wells outside the coastal-gradient population (Script 25) -----------------
# Excluded from EVERY coastal-retreat gradient specification, on the grounds that
# they cannot respond to the mechanism being fitted — not on how they behave.
#
# ceh12 sits on the northern bedrock ridge. Its ground elevation is roughly 20 m
# above the next-highest well in the network and far above the dune aquifer the
# decay model describes, so a shoreline 1.1 km away cannot drain it. Whatever
# trend it carries is governed by something the model does not represent, and
# including it lets that trend be attributed to distance from the coast.
#
# It was already absent from the forest-free headline, but only incidentally:
# its in_forest flag is true, so the land-cover filter removed it as a CANOPY
# well. That is the wrong reason, and it is fragile — the well would silently
# re-enter if the canopy flag changed, and it was still inside the
# canopy-controlled fit, where a bedrock well was contributing to the estimate
# of extra drift under pine. Naming the exclusion geologically makes it durable
# and scopes it correctly (D-048).
#
# Scope is deliberately the coastal gradient alone. This says nothing about the
# well's validity elsewhere in the pipeline.
COASTAL_GRADIENT_EXCLUDED_WELLS = ["ceh12"]

# --- Fixed-length rolling-window sweep (Script 25, 25_13) ----------------------
# Window lengths (yr) at which the cross-shore decay fit is re-estimated on a
# window of FIXED length slid along the record.
#
# Script 25's other window sweep (25_12) pins the window END at the last month of
# the panel and moves only its START, so the window necessarily shortens as the
# start moves later. Where the window sits in the record and how much record it
# contains therefore move together, and a parameter that moves across that sweep
# cannot be attributed to either one. Holding the length constant and sliding the
# whole window separates the two axes.
#
# Several lengths are swept rather than one because the LENGTH is the axis under
# test. Whether the spread in a fitted parameter across windows is a property of
# where the window sits or of how long it is cannot be answered inside a single
# length — it needs the same slide repeated at different lengths and the spreads
# compared. The shortest length here is deliberately shorter than the minimum
# Script 25 will fit in 25_12, so that short-window behaviour is visible rather
# than excluded; the longest is bounded by the record itself, since a window
# approaching the panel's full span has almost nowhere left to slide.
ROLLING_WINDOW_YEARS = (10.0, 12.0, 15.0, 18.0)

# Step (months) by which the fixed-length window is advanced along the record.
# Quarterly rather than monthly: consecutive monthly windows differ by two months
# out of well over a hundred and their fits are near-duplicates, so a monthly step
# multiplies the fitting cost roughly threefold while adding almost nothing to the
# sampled spread. Quarterly still gives tens of windows at every length in
# ROLLING_WINDOW_YEARS.
ROLLING_WINDOW_STEP_MONTHS = 3

# --- Script 25: climate-covariate specification sweep (25_15, W136) ----------
# Memory half-lives, in months, of the exponentially-decayed water-balance
# accumulators the coastal panel fit is re-estimated against. The published
# covariate is the UNdecayed cumulative water balance, which is the half-life
# = infinity limit of the same column; this family brackets it on the finite
# side, and the spread of the fitted delta_0 and L across the family is what
# 25_15 publishes.
#
# The set is a bracket, not a search. It spans from well inside the panel's
# fitted memory optimum to well outside it, at roughly doubling steps, so the
# range it reports is bounded by covariates that are demonstrably worse
# predictors on both sides rather than by a fine grid around the best one. A
# finer or wider grid would narrow nothing and would invite the covariate to
# be selected on the fit rather than fixed in advance.
COVARIATE_SWEEP_HALF_LIVES_MO = (2.0, 4.0, 8.0, 12.0, 24.0)

# --- Far-field BACI control tier: distance criterion --------------------------
# Admission threshold for the far-field clearfell control tier
# (clearfell_common.FAR_FIELD_CONTROL_WELLS), expressed as a MULTIPLE of the
# fitted cross-shore decay reach L rather than as a distance in metres.
#
# Why a multiple and not a distance. The criterion the tier exists to satisfy is
# "far enough from the shore that the control cannot itself be carrying the
# gradient it is being used to measure". That condition is defined relative to
# the reach, which is a fitted quantity (Script 25, forest-free linear-capped
# panel; live value in 25_01_panel_fit_parameters.csv, first-pass fallback
# pipeline_params default_value("coast_reach_L_m")). A metre threshold typed
# here would be a pipeline result restated as a literal, and would go stale
# silently the first time the reach is re-estimated. As a multiple the threshold
# moves with the fit and the tier can be re-screened without editing this file.
#
# The multiple is set far enough above 1 that the threshold clears the reach's
# upper 95 % confidence bound with margin. A control admitted inside that bound
# may carry a gradient component of its own, which biases the measured contrast
# toward zero and makes the corroboration test conservative by an amount the
# test cannot quantify.
FAR_FIELD_REACH_MULTIPLE = 1.6

# --- Coastal-retreat magnitudes: DOCUMENTATION ANCHORS, not pipeline inputs ---
# Both constants below are read by NO script. They are the traceable home for two
# numbers the report types — report9 §4.10 quotes them together: "the retreat
# treated as effective over 2005–2025 is 105 m against a physical shoreline
# measurement of about 50 m". Kept for that reason; their earlier comments each
# named a consumer that does not import them (Script 20's driver-change map and
# Script 37's validation respectively), which is the same defect as a comment
# describing a relationship the code does not have. Corrected 2026-08-29 (W77).
#
# THE PROVENANCE DEFECT, recorded rather than resolved (D-085). Forgrave (2020)
# reports ONE figure of ≈50 m of retreat, and this file has cited that same
# ≈50 m to two incompatible windows: as "2014–2020" for COAST_RETREAT_RATE above
# (50/6 ≈ 8.3 m/yr) and as "since 2006" here (50/14 ≈ 3.6 m/yr). One quantity
# cannot have accrued over both, so at most one of those readings is right and
# neither is established. The note immediately below already objected to the
# 2014–2020 reading from the other side — it declines to extrapolate 8.3 over
# twenty years because ~166 m would overstate the accumulation — and that
# objection was left unacted on. NO WINDOW IS ASSERTED HERE until the shoreline
# measurement is scripted; see working/updates/ NRG_coast_retreat_rate_exposure
# and NRG_script40_retreat_spec (2026-08-29).
#
# Forgrave (2020) is a newspaper report of then-ongoing Bangor measurements and
# is the ONLY external source these constants have. Pye & Blott (2024), the only
# other measurement of this frontage, is a DUNE-TOE sequence giving ≈1.8 m/yr at
# its most active point — a different indicator from the seaward-edge lines the
# project digitised, which sit 20–34 m landward of the 3–4 m AOD toe band.
#
# Cumulative shoreline retreat over the 2005→2025 study window (m). Physical
# shoreline measurement, ≈50 m (Forgrave 2020 / Pye & Blott 2024), window
# disputed as above. NOT derived from COAST_RETREAT_RATE × 20, which would give
# ~166 m and overstate the accumulation.
COAST_RETREAT_2005_2025_M = 50.0
# COAST_RETREAT_EFFECTIVE_M (105.0 m) WAS HERE AND IS WITHDRAWN, 2026-08-29
# (Martin's ruling, W80). It was a real INPUT, not a stray: at commit 01db41d
# (2026-07-06) Script 37 drove its coastal field with
#     h0_mm = COAST_RETREAT_EFFECTIVE_M * (T_yr / REF_WINDOW_YR) * δ₀ / rate
# Script 37 was then rewritten to FIT that quantity rather than assume it, and
# the constant was orphaned by its own consumer being improved. The successor
# disagrees with it: the fitted coastal scale factor over 2005–2025 is 0.51,
# 95% CI −0.10 to 1.12 (outputs/37_driver_validation/37_scale_factors_by_window.csv),
# which spans zero and unity, where 105 m against a physical 50 m would need
# ≈2.1. Its comment also described an n=24 single-parameter fit that the current
# script does not perform. The one document sentence that quoted it — report9
# §4.10.6 — is rewritten to say what §4.12.1 already said: the record does not
# resolve whether the hydraulic boundary moved further than the dune toe.
# Do not reinstate a calibrated effective retreat here: per D-075 a fitted value
# in a constants file is a hard-coded result that drifts from the fit that made
# it, which is precisely what happened.

# Chronic coastal-drawdown accumulation window (yr) — the near-term horizon over
# which the fitted coastal-decline rate δ₀ is accumulated to a source drawdown
# (h0 = COAST_CHRONIC_YEARS × |δ₀|), linearly capped to zero at the reach L.
# Shared by Script 20 (driver-change map coastal field) and Script 09f
# (management-vs-coastal spatial-reach synthesis, 5-yr coastal curve). Coincides
# numerically with the SLR near-term horizon (Script 20 SLR_WINDOW_YEARS = 5 yr)
# but is a DISTINCT quantity — a chronic linear accumulation of δ₀, not the SLR
# erfc transient — so it is named separately and the two can diverge in future.
COAST_CHRONIC_YEARS = 5.0

# Mechanism-figure accumulation horizon (yr) — the horizon over which the
# spatially-uniform climate term c and the coastal decline rate δ₀ are
# accumulated to an equivalent depth for the public-summary mechanism figures
# and the Script 09f reach panel's 20-yr comparison column (climate_20yr =
# c × MECHANISM_HORIZON_YEARS = -127 mm; coastal shore = δ₀ × horizon). A
# LONGER, distinct horizon from COAST_CHRONIC_YEARS (5 yr): the 5-yr basis is
# the near-term chronic curve drawn on the reach panel, the 20-yr basis is the
# site-footing horizon the mechanism grid uses. Kept here as the single source
# so the reach column and the mechanism figures cannot drift apart.
# ── Site reference points (OSGB36 / EPSG:27700) ──────────────────────────────
# Fixed physical locations on the site, shared by several scripts. Each was
# previously duplicated as a module-local literal in three to five places; they
# are consolidated here so a correction cannot land in some consumers and not
# others. Values are unchanged from those duplicates, which all agreed.
#
# Ridge reference point — the northern bedrock-ridge datum against which
# ridge-distance and recharge-lag analyses are measured (Scripts 10c, 23, 24,
# 24b).
RIDGE_REF_E = 241750.0
RIDGE_REF_N = 364500.0

# Maximum well-to-ridge separation admitted to ridge-distance analyses (m).
RIDGE_MAX_DISTANCE_M = 3000.0

# Minimum record length admitted to the residual-field diagnostics (Scripts 23,
# 24). 140 months is approximately half the 21-year record; in practice the
# binding minimum among eligible wells is 151 months, so the threshold excludes
# only ceh40, ceh41 and ceh42. Previously duplicated as a bare MIN_MONTHS local
# in both scripts.
RESIDUAL_DIAG_MIN_MONTHS = 140

# Wells excluded from the residual-field diagnostics (Scripts 23, 24), as
# normalised names. ceh3, ceh7, ceh8 and ceh37 carry tidal, coastal-erosion or
# upstream-drop artefacts; ceh4 is retained in the reference network but its
# record is too short for these tests. llynrhos is the Llyn Rhos-Ddu lake gauge,
# which is a surface-water level record and not one of the 88 classified
# dipwells, so it has no water-balance residual in the SSM sense.
RESIDUAL_DIAG_EXCLUDED_WELLS = {'ceh3', 'ceh4', 'ceh7', 'ceh8', 'ceh37', 'llynrhos'}

# Bootstrap settings for the per-cluster summer-minus-winter contrast reported by
# Script 24. The contrast and its p-values are quoted in the Paper 1 SI (S8.2), so
# the tests are emitted by the pipeline rather than computed ad hoc.
RESIDUAL_DIAG_SW_BOOT_N    = 10000
RESIDUAL_DIAG_SW_BOOT_SEED = 20260809

# Minimum observations for a per-well SSM fit, applied after differencing and
# dropna. This is the permissive floor used by the general model_utils fitters;
# the residual-field diagnostics impose the stricter RESIDUAL_DIAG_MIN_MONTHS
# above. Previously a module-local in model_utils.py.
SSM_MIN_OBS = 30

# Length of the most-recent-months window used for PER-WELL SSM fits, in months.
# This is the equal-record comparison window: every well is fitted over the same
# number of its own most recent months, so per-well coefficients, the SSM-vs-TLM
# benchmark and the spatial coefficient fields are not confounded by wells that
# joined the network at different dates. CLUSTER-CENTROID fits deliberately do
# NOT use it — they pass window=None and take the full record, because there the
# quantity being identified is a single coefficient rather than a comparison
# between records of unequal length (D-006).
#
# Named for the LCSC (Lumped Catchment Storage Coefficient = 100/beta_1) analysis
# that first used it; the window itself is generic. Consumed by Script 03
# (per-well fits and the per-well datum sweep), Script 08 (benchmarking, which
# writes 08_lcsc_model_stats.csv) and Script 30 (the C4 identifiability
# diagnostic, which reports it against the full record as a sensitivity).
#
# Distinct from MIN_RECORD_MONTHS, which is an admission threshold for the
# reference network, not a fitting window. Previously declared independently in
# model_utils.py and in Scripts 03 and 08 (D-016).
#
# D-337 (2026-11-22): the window's purpose is to fit every well on records after the
# December 2017 clearfell, so pre-felling conditions do not enter the per-well
# coefficients (Martin: "the main reason for the 2017 date is to exclude records
# before the clearfell"). Counted back from the record end, 100 months began in
# November 2017, one month before the felling; the window is now the calendar months
# from COMPARISON_WINDOW_START to REFERENCE_CUTOFF_DATE inclusive, January 2018 to
# February 2026 = 98. It starts on the split date (MODEL_AB_SPLIT_DATE) by design.
# The guard after CLEARFELL_DATE_ISO refuses an import where the two disagree.
COMPARISON_WINDOW_START = "2018-01-01"
LCSC_DATA_LIMIT = 98

# Script 08 1.8.0 (D-288; Martin 2026-10-28 04:47 "keep a well if it has at least a set number of the 100 months"):
# since D-281 the comparison window is a fixed span of LCSC_DATA_LIMIT calendar months, so a well with a gap or a dry
# month in it has fewer rows. The benchmark keeps a well with at least this many fitted months in the window and fits
# the TLM, Model A and Model B on the same rows.
BENCHMARK_MIN_WINDOW_MONTHS = 80

# Reference-network admission threshold: a well is admitted at more than this
# many months of valid record (and must still report after REFERENCE_CUTOFF_DATE).
# One number, three consumers — Script 01 admits, Script 02 clusters the admitted
# wells, Script 00 draws the gate on the record-length figure — and until
# 2026-09-21 each carried its own copy (MIN_MONTHS_THRESH in 01, MIN_RECORD_MONTHS
# in 00 and 02; E32). An admission rule, NOT a fitting window: that is
# LCSC_DATA_LIMIT above, which happens to share the value.
MIN_RECORD_MONTHS = 100

# Physical depth floor for the raw dipwell readings, signed and relative to
# ground (metres): a reading deeper than this is masked as implausible for this
# dune system (report8 §3.1.1). A chosen quality-control threshold, not a
# measurement — Martin (2026-09-21): "this is a chosen number, could be set at
# 3.5 m". Lived in data_utils.py until 2026-09-21.
MIN_PHYSICAL_DEPTH = -4.0

# Reference date for the centroid composition sensitivity (Script 03, output
# 03_13). Cluster centroids are the mean of their member wells, and members came
# online between 2005 and 2014, so early centroid months are the mean of a
# growing subset. This is the date report8 §3.4.1 cites for its stable-membership
# check: every cluster's full membership reports from here (the last to
# stabilise is C3, 2014-07). Script 03 also reports each cluster's own derived
# stable-membership start alongside it. Added 2026-08-16.
CENTROID_COMPOSITION_REF_DATE = "2015-01-01"

# CEH36 — the documented April 2015 dune-scrape site, used as a distance origin
# for scraping-propagation analyses and as the default scrape centre on the
# Script 20 scenario map (Scripts 09b, 20, 29, clearfell_common).
CEH36_E = 241161.0
CEH36_N = 363306.0

MECHANISM_HORIZON_YEARS = 20.0

# ── Sea-level-rise transient (Script 20 SLR head-response figure) ────────────
# Scenario inputs for the gradual mean-sea-level-rise head response, modelled as
# a finite-window erfc transient (NOT steady state) diffusing inland from the
# Caernarfon Bay boundary over the diffusivity D = K·b/Sy, with K and b taken
# from DRAWDOWN_K_MDAY / DRAWDOWN_B_M and Sy read live from the C3 WTF estimates.
#
# SLR_WINDOW_YEARS is DISTINCT from COAST_CHRONIC_YEARS despite both currently
# being 5.0 (see the note at COAST_CHRONIC_YEARS): that constant accumulates the
# fitted coastal decline rate δ₀ linearly, this one sets the horizon t of an erfc
# transient. They were deliberately decoupled in Script 20 v1.31.0 and must not
# be merged — either can move without the other.
SLR_WINDOW_YEARS  = 5.0    # yr — response window t, near-term horizon
SLR_RISE_M        = 0.02   # m accumulated over the window ≈ 4 mm/yr relative SLR
                           # (north Wales current-rate central estimate, UKCP18)
SLR_SHORE_LEVEL_M = 0.0    # m AOD — SLR head is referenced to MEAN sea level, not
                           # the erosion dune-toe front (COAST_SHORE_LEVEL_M); the
                           # water table is pinned to MSL at the coast.

# --- Mechanism-diagram schematic constants (Script 09g; utils/mechanism_fig_utils) -
# FIGURE-DESIGN geometry for the §5.8 public-summary mechanism diagrams — NOT
# physical amplitudes (those are read live from committed CSVs: 09f_01 reach
# profile row 0 + the 10m WMC3 BACI, with pipeline_params first-pass fallbacks).
# These constants define the shared schematic cross-section: a vertically
# exaggerated, not-to-scale dune profile, so they do not "trace to a CSV" — they
# are drawing coordinates, centralised here per the 2026-07-17 09g sign-off.
#   MECH_FIG_PX_PER_MM   : shared vertical amplitude scale (px per mm of head)
#                          across ALL four mechanisms, so their relative
#                          magnitudes compare on one figure. Reduced from the
#                          raw 09f scale so the largest amplitude (forest
#                          -150 mm) just clips the schematic slack floors;
#                          09f RATIOS between mechanisms are preserved.
#   MECH_FIG_PROFILE_GX/GY : shared ground-profile nodes (fore-dune back shelf
#                          210 contains the seaward pond; inter-slack ridge 182
#                          keeps ponds separate; slack floors 218 / 197).
#   MECH_FIG_SLACK_CENTRES : seaward / inland slack centres on the profile.
#   MECH_FIG_RETREAT_SHORE/HIN : coastal-retreat states — retreated shoreline x
#                          and inland-head parameter per state (storm / 5 yr /
#                          20 yr; qualitative, horizontal not to scale).
#   MECH_FIG_ERODE_LIGHTEN / MECH_FIG_SEA_LIGHTEN : ghosting fractions for the
#                          eroded-dune and advancing-sea fills per retreat state.
#   MECH_FIG_INLAND_GROUND_PTS / MECH_FIG_INLAND_UND_PTS : reach-figure inland
#                          dune body (two ridges + two flat-bottomed slacks) and
#                          undisturbed-table nodes, (distance_m, y_px) pairs over
#                          the compressed 330–900 m inland tail.
MECH_FIG_PX_PER_MM = 0.10
MECH_FIG_PROFILE_GX = [110, 138, 170, 206, 215, 285, 300, 340, 370, 400, 440, 478, 520, 640]
MECH_FIG_PROFILE_GY = [250, 200, 210, 210, 218, 218, 218, 196, 182, 196, 197, 197, 178, 160]
MECH_FIG_SLACK_CENTRES = [257.0, 459.0]
MECH_FIG_RETREAT_SHORE = {"storm": 150.0, "5yr": 196.0, "20yr": 270.0}
MECH_FIG_RETREAT_HIN   = {"storm": 74.0,  "5yr": 66.0,  "20yr": 40.0}
MECH_FIG_ERODE_LIGHTEN = {"storm": 0.72, "5yr": 0.50, "20yr": 0.28}
MECH_FIG_SEA_LIGHTEN   = {"storm": 0.18, "5yr": 0.42, "20yr": 0.66}
MECH_FIG_INLAND_GROUND_PTS = [(330, 160), (380, 172), (480, 172), (540, 140),
                              (600, 160), (720, 160), (790, 138), (850, 156), (900, 150)]
MECH_FIG_INLAND_UND_PTS    = [(330, 172), (520, 164), (720, 157), (900, 150)]

# --- Post-intervention equilibration (decay) characterisation (Scripts 09c, 10d) -
# Parameters for the summer-minimum equilibration/decay-slope characterisation:
# the scraped-slack relaxation transient at CEH36 (09c) and its clearfell
# no-decay comparator at WMC3 (10d). The decay is characterised as a plain OLS
# slope on the annual summer-minimum gap series (no AR(1): annual points, n≈9,
# where AR(1) would be unstable). The residual plateau is the mean of the final
# EQUIL_RESIDUAL_WINDOW_YEARS summer years; a slope is only reported where at
# least EQUIL_MIN_FIT_POINTS annual points are available.  These are
# characterisations of management-relevant trajectories, reported soft: the
# literature supplies mechanism, direction and timescale, not a matching rate.
EQUIL_RESIDUAL_WINDOW_YEARS = 5   # residual plateau = mean of final N summer years
EQUIL_MIN_FIT_POINTS        = 3   # minimum annual points required for an OLS slope

CLUSTER_MARKERS = {
    1: "o",
    2: "s",
    3: "^",
    4: "D",
    5: "P",
    6: "*",  # reserved
}

# Shared recency cutoff used for reference-network selection across scripts.
REFERENCE_CUTOFF_DATE = "2026-02-01"

# ── Site geography ────────────────────────────────────────────────────────────
# RAF Valley climate station, Anglesey — latitude for Thornthwaite day-length
# correction. Confirmed 53°14′32″N → 53.242° ≈ 53.25.
RAF_VALLEY_LAT_DEG = 53.25
# The station's Ordnance Survey grid reference, as report8 §3.1.2 prints it
# ("SH 30691 75549"): the five-figure easting and northing within the SH
# 100 km square. Full OSGB coordinates are 230691 E, 375549 N. A reference
# datum quoted in prose (Martin, 2026-09-21). Since 2026-12-20 Script 48 1.32.0
# reads it for the station's distance from the reference network (Paper M §2).
RAF_VALLEY_OSGB_SQUARE = "SH"
RAF_VALLEY_OSGB_E = 30691
RAF_VALLEY_OSGB_N = 75549

# The LiDAR terrain model the wells without a DGPS survey take their ground from:
# Natural Resources Wales 2 m DTM, flown March 2021 to April 2022, published March
# 2023 (report8 §3.1.2; Natural Resources Wales, 2023). Script 48 1.32.0's
# data-sources table (Paper M Table 1) prints the flight years (Martin 2026-12-20:
# "lidar details are in the report and on the welsh gov website").
LIDAR_DTM_FLOWN_FIRST_YEAR = 2021
LIDAR_DTM_FLOWN_LAST_YEAR  = 2022

# UKCP18 land-prob baseline (D-382): the files used are the b8110 set, anomalies against
# 1981-2010 (the CEDA record's abstract describes 1981-2000, so Paper M §3.7 states the
# baseline; Martin 2026-12-21 approved the projection draft). Read by Paper M as fields.
UKCP18_BASELINE_FIRST_YEAR = 1981
UKCP18_BASELINE_LAST_YEAR  = 2010

# ── Ecological thresholds — Curreli et al. (2013) ────────────────────────────
# Dune slack community viability limits, expressed as depth below ground
# surface (m, positive downward). Applied in threshold forecasting (11, 11b),
# climate projections (14), spatial viewer (19), and forestry scenarios (21).
SD15b     = 0.61   # m — wet slack viability  # source: Curreli et al. 2013 Table 4, SD15b (core, n=15) average minimum water level -0.61 m, a 4-yr community MEAN (range -0.69 to -0.51), not a limit
SD15b_REC = 0.75   # m — wet slack recovery limit  # source: project assumption (D-201) - SD15b plus the water-table benefit of a single scrape, about 0.14 m (a benefit, not the excavation depth); no literature value
SD16      = 0.98   # m — dry slack threshold  # source: Curreli et al. 2013 Table 4, SD16 (core, n=14) average minimum water level -0.98 m, a 4-yr community MEAN (range -1.57 to -0.81), not a limit
SD16_REC  = 1.20   # m — dry slack recovery limit  # source: project assumption (D-201) - SD16 plus the water-table benefit of a single scrape, about 0.22 m (a benefit, not the excavation depth); no literature value
CURRELI_SD16_SD15B_GAP_M = SD16 - SD15b  # m — gap between the dry- and wet-slack community-mean summer minima (Paper 2 §1); derived from the two above, never typed

# Winter thresholds: the community-mean winter MAXIMUM water level, as a depth below
# ground like the summer thresholds above - so a NEGATIVE value is ABOVE ground. The wet
# slack floods: its winter threshold is 0.21 m of standing water (D-201). Script 14 negates
# these for its head axis (positive up).
SD15b_WINTER = -0.21  # m — winter flooding level for wet slack  # source: Curreli et al. 2013 Table 4, SD15b (core, n=15) average maximum water level +0.21 m above ground, a 4-yr community MEAN (range +0.12 to +0.29) (D-201)
SD16_WINTER  = 0.25  # m — winter flooding limit for dry slack  # source: Curreli et al. 2013 Table 4, SD16 (core, n=14) average maximum water level -0.25 m, a 4-yr community MEAN (range -0.82 to -0.02)
# ── Dune-slack levels — Sand Dune Managers Handbook v2 (D-242) ───────────────
# Denning et al. (2024) Table 2 (p. 12), "Typical water levels for dune slack communities":
# nine-year averages 2006-2014 from dipwells and quadrats at Newborough Warren and Ainsdale,
# after Stratford et al. (2014). Same sign convention as the Curreli constants above: positive =
# depth below ground; a NEGATIVE winter value is ABOVE ground (as SD15b_WINTER is).
# The mean spring level (MSL) is the March-May mean - the footing of van Willegen et al.'s MSL5 -
# so HB_SD15b_MSL / HB_SD16_MSL are the levels drawn on the spring-level series (Script 26).
# The minima and winter maxima are nine-year averages whose averaging is not stated in the
# handbook; Curreli (four-year community means) stays primary for those, and these are applied
# only as a sensitivity (Script 11b 11b_threshold_source_sensitivity.csv).
HB_SOURCE = ("Denning et al. (2024), The Sand Dune Managers Handbook v2, Table 2 (p. 12), "
             "after Stratford et al. (2014)")
HB_SD15b_MSL = 0.13   # m — SD15b mean spring level  # source: Denning et al. 2024 Table 2, SD15b MSL (March-May mean) -0.13 m, nine-year average 2006-2014, Newborough and Ainsdale; positive = below ground
HB_SD16_MSL = 0.48    # m — SD16 mean spring level  # source: Denning et al. 2024 Table 2, SD16 MSL (March-May mean) -0.48 m, nine-year average 2006-2014, Newborough and Ainsdale; positive = below ground
HB_SD15b_MIN = 0.64   # m — SD15b summer minimum  # source: Denning et al. 2024 Table 2, SD15b minimum water level -0.64 m, nine-year average 2006-2014, Newborough and Ainsdale; positive = below ground
HB_SD16_MIN = 0.96    # m — SD16 summer minimum  # source: Denning et al. 2024 Table 2, SD16 minimum water level -0.96 m, nine-year average 2006-2014, Newborough and Ainsdale; positive = below ground
HB_SD15b_WINTER = -0.09  # m — SD15b winter maximum (0.09 m ABOVE ground)  # source: Denning et al. 2024 Table 2, SD15b maximum water level +0.09 m above ground, nine-year average 2006-2014, Newborough and Ainsdale; negative = above ground
# The whole of the handbook's community table (T-131, D-291): Denning et al. (2024) Table 2 = Jones et
# al. (2021) Table 1 (values identical; both in literature/), "cm above ground surface", stored here
# in metres in the HANDBOOK's sign (positive = above ground, negative = below), which is also the
# sign of Script 26's *_m_bg levels. (msl, winter/spring max, average, summer/autumn min); None
# where the handbook gives none (SD13: insufficient data, omitted; grassland minimum: n/a).
# HB_SD15b_* / HB_SD16_* above are the same numbers in the positive-down convention their consumers
# use; Script 26 asserts the two agree.
# Winter flooding frequency (Script 11b 1.23.0, D-296): the percentage-of-winters contours drawn on the 11b_04 map
# and the thresholds behind its per-cluster well counts (11b_report_numbers.csv flood_freq_*).
FLOOD_FREQ_CONTOUR_PCT = (25, 50)

HB_COMMUNITY_TABLE = {
    "SD14b": (-0.15,  0.09, -0.26, -0.66),
    "SD14d": (-0.33, -0.13, -0.47, -0.83),
    "SD15b": (-0.13,  0.09, -0.27, -0.64),
    "SD15a": (-0.46, -0.33, -0.61, -0.93),
    "SD16":  (-0.48, -0.34, -0.63, -0.96),
    "SD17":  (-0.29,  0.11, -0.32, -0.71),
    "Dune grassland": (-0.89, -0.70, -1.03, None),
}
HB_SD16_WINTER = 0.34    # m — SD16 winter maximum  # source: Denning et al. 2024 Table 2, SD16 maximum water level -0.34 m, nine-year average 2006-2014, Newborough and Ainsdale; positive = below ground

# Script 14 fits its cluster trends on a fixed-effects cluster series (each well its own level,
# D-202) over the full record, and repeats every fit from this hydrological year as robustness:
# 2011 is the first full year clear of the 2010 install ramp (clearfell_common PRE_FELL_START).
EXTREMES_ROBUSTNESS_START = 2011

# ── Ecological metric — van Willegen et al. (2025) ────────────────────────────
# Five-year mean spring water level (MSL) — best-performing hydrology metric
# for dune slack vegetation response (Ellenberg EbF), per van Willegen et al.
# 2025 Ecological Indicators 170, 113016. Used by Script 26.
#
# Definitions (van Willegen 2025, paper's "hydrology year B"):
#   * Spring window  : the readings DATED March, April and May
#   * Hydrology year : 1 June (y-1) to 31 May (y)
#   * Annual MSL_y   : unweighted mean of the three spring readings in hy y
#   * 5-year MSL5(y) : unweighted mean of {MSL_{y-4} ... MSL_y}
#
# Strictness (orchestrator decision 2026-05-20):
#   * 3 of 3 spring months required for a valid annual MSL
#   * 5 of 5 annual MSLs required for a valid 5-year mean
#
# These match van Willegen's "3 months per spring as a minimum requirement"
# recommendation; the 5/5 rule eliminates ambiguous partial windows.
#
# WHICH MONTH LABELS (D-189, 2026-09-21). The literature labels a reading by its
# DATE; Script 01 labels it by the month it MEASURES (a reading on or before the
# 15th is the previous month's end-of-month level). Van Willegen's March, April
# and May readings are therefore this pipeline's February, March and April
# levels — verified exactly: their per-quadrat spring means equal the mean of
# our months 2-4 to 0.0 mm at every piezometer tested, and differ from our
# months 3-5 by 30-64 mm, one month of spring recession. Curreli et al. (2013)
# label the same way (monthly manual readings, "spring months March, April, May
# and June"). Until 2026-09-21 this tuple was (3, 4, 5), so every "spring"
# quantity in the project sat one month later in the recession than the
# metric it was named after. Every consumer — MSL5 (26, 26b, 26c, 19, the
# living MSL5 feed), the spring transfer functions (11, 14) and the spring-mean
# robustness analyses (09c/10d/10l via clearfell_common, 25, 32, 33, 35, 36, 38)
# — reads this tuple, so "spring" means one thing: the readings dated March to
# May, in the bucketed frame months 2-4. Prose that says "March-May" stays
# true by reading date; prose that says "end-of-March to end-of-May levels"
# is stale.
MSL_SPRING_MONTHS          = (2, 3, 4)
# The hydrological year follows the same rule (D-207, 2026-09-28). Van Willegen
# and Curreli's year runs from the reading DATED 1 June to the one dated 31 May,
# which in the bucketed frame is May to April: van Willegen's dataset reproduces
# exactly on bucketed May(y-1)..Apr(y), labelled by the end year, and not on
# Jun..May. Until 2026-09-28 this was 6, a month late: spring MSL5 did not move
# (Feb-Apr sits in the same year either way) but the Curreli annual minimum did.
# MSL_HYDRO_YEAR_START_MONTH is for BUCKETED months; a calendar date (an
# intervention date) uses MSL_HYDRO_YEAR_START_MONTH_DATED.
MSL_HYDRO_YEAR_START_MONTH       = 5
MSL_HYDRO_YEAR_START_MONTH_DATED = MSL_HYDRO_YEAR_START_MONTH + 1
MSL_DEFAULT_WINDOW_YEARS   = 5
MSL_MIN_MONTHS_PER_SPRING  = 3
MSL_MIN_YEARS_IN_WINDOW    = 5

# MSL9 (T-131, D-291): the Sand Dune Managers Handbook's spring metric - the March-May mean
# (readings DATED March-May, the same MSL_SPRING_MONTHS) averaged over nine years (Table 1 of
# Version 1, June 2021; Table 2 of Version 2, 2024: "9-year averages (2006-2014)"). The handbook
# states no completeness rule, so a window needs MSL9_MIN_YEARS_IN_WINDOW valid springs of nine
# (Martin 2026-10-30); each spring still needs MSL_MIN_MONTHS_PER_SPRING months, as for MSL5. A
# rolling series per well, beside MSL5, which is unchanged. MSL9_HANDBOOK_WINDOW_END is the
# hydrology year (labelled by its end, MSL_HYDRO_YEAR_START_MONTH) whose nine-spring window holds
# the springs of 2006-2014: the spring of calendar year y belongs to hydrology year y.
MSL9_WINDOW_YEARS          = 9
MSL9_MIN_YEARS_IN_WINDOW   = 7
MSL9_HANDBOOK_WINDOW_END   = 2014

# Plot-presentation: trajectory figures restricted to window-ends ≥ this year.
# The reference + extended network expanded materially between 2007 and 2010
# as CEH instrumentation came online; pre-2010 windows are dominated by ~10
# NW wells whereas from 2010 the network exceeds 60 wells. The first 5-year
# window drawn entirely from the post-2010 network is end-year 2014 (covering
# 2010–2014). Per-well CSVs retain the full record; only the cluster
# trajectory and quadrat-wells figures are clipped.
# Consistent with van Willegen's 2010–2019 analysis period.
MSL_TRAJECTORY_START_YEAR = 2014

# ── Curreli et al. (2013) annual-minimum metric — D-190 ──────────────────────
# SD15b and SD16 above are community means of the FOUR-YEAR (2006-09) average
# annual MINIMUM water level (Curreli 2013, Table 4 "average Minimum"), over the
# same 1 June-31 May hydrological year as MSL (MSL_HYDRO_YEAR_START_MONTH), from
# monthly manual readings. Until 2026-09-21 the report drew them across MSL5
# (report9 Section 4.8.3, Table 20, Figure 44): a spring mean read against a
# reference derived from the annual trough, which neither paper does (van
# Willegen 2025 applies no thresholds; Curreli 2013 defines none for MSL).
# Script 26 computes the like-for-like series: per-well annual minimum over the
# hydrological year, admitted only when every SUMMER_MINIMUM_MONTHS month is in
# the QC record (a summer gap cannot miss the trough), then the rolling mean over
# CURRELI_MIN_WINDOW_YEARS with every year required, as the MSL5 window is. The
# thresholds are applied to that series only. Each window length in
# CURRELI_MIN_WINDOW_SENSITIVITY_YEARS is emitted beside it in the same files
# (Martin, 2026-09-21: "does 5 yrs refine?" - a longer window smooths, it does
# not sharpen; the file records whether any threshold count moves with it).
CURRELI_MIN_WINDOW_YEARS             = 4
CURRELI_MIN_WINDOW_SENSITIVITY_YEARS = (5,)
# Curreli et al.'s own averaging window, 2006-09: the hydrological years June
# 2006 to May 2010, i.e. the pipeline's hydro years 2007-2010, window-end 2010.
# Script 26's quadrat-well reproduction check reads this window (until 1.19.0 it
# took the earliest window with any quadrat well, window-end 2009, 4 wells).
CURRELI_WINDOW_END_YEAR              = 2010

# How closely does the mean water-table surface follow the ground surface, and at
# what scale? Script 20 regresses its Figure 54 head surface on the LiDAR DEM
# after smoothing the DEM with a square mean filter of each width below (metres;
# 0 = the DEM at native resolution), and emits r and slope per width to
# 20_head_vs_dem.csv. The headline pair quoted in the documents is the raw DEM and
# HEAD_DEM_HEADLINE_SMOOTHING_M, which is the first width in the sweep at or beyond
# which the head surface tracks the smoothed ground 1:1 - roughly the network's
# own resolution (median nearest-well spacing, also emitted), so the figure and
# caption state that the scale is bounded by the network as much as by the
# aquifer. The at-well regression of mean head on ground elevation is emitted
# beside it and is NOT the same quantity: dipwells sit on slack floors, which are
# deflation surfaces cut to the water table, so at the wells the ground follows
# the water table rather than the reverse (Ranwell, 1959). T-66, 2026-09-22.
HEAD_DEM_SMOOTHING_M          = (0, 50, 100, 200, 300, 400, 600, 800)
HEAD_DEM_HEADLINE_SMOOTHING_M = 300

# Van Willegen et al. (2025) used 17 stations with co-located permanent
# vegetation quadrats (their Table 1). MSL5 at these wells is directly tied to a
# calibrated EbF response; at all other wells it is a hydrological metric only.
# Used by Script 26's quadrat-wells figure and by the map figure's yellow-diamond
# annotation. Their "T41" is one station in Table 1 but four wells: their dataset
# carries the T41 quadrats under the letters A-D, and each quadrat's annual
# levels are the same-letter well's measured monthly record plus a constant
# quadrat offset, exactly (every year 2010-2019, every statistic; T41b apart from
# two winters). So all four transect wells are van Willegen wells: 20 wells for
# 17 stations (Martin, 2026-09-28; notes/findings/NRG_t41_vw_match_2026-09-28.md).
VW_QUADRAT_WELLS = (
    "ceh8", "ceh24", "wmc2", "ceh23", "ceh26", "nw3",
    "ceh9", "ceh22", "nw4", "t41a", "t41b", "t41c", "t41d",
    "ceh4", "ceh5", "nw5", "nw6",
    "ceh1", "nw2", "nw7",
)

# Network wells that mark a van Willegen station's LOCATION only, their record
# not taken as the station's levels. Empty since config 1.71.0: the T41 check
# above showed each T41 well IS the record for its own quadrats. Script 26 keeps
# the mechanism (VW_NUMERIC_WELLS) so a future location-only station needs no
# code change.
VW_LOCATION_ONLY_WELLS: tuple = ()

# ── Intervention marker colours ───────────────────────────────────────────────
# Used by Script 26's trajectory plots; reserved for re-use by any future
# script that wants to overlay scrape / clearfell event lines.
# Colours chosen to be print-safe and to read distinctly from the
# CLUSTER_COLOURS palette above.
INTERVENTION_COLOUR_SCRAPE   = "#7b3294"  # purple — CEH36 scrape (2015) and CEH18/21 re-scrape (2023)
INTERVENTION_COLOUR_CLEARFELL = "#e66101"  # orange — December 2017 pine clearfell

# Spatial scrape-footprint overlay colour, used by map_utils.add_kml_features()
# to draw the GPS-traced scrape outlines as a shared site feature. Distinct from
# INTERVENTION_COLOUR_SCRAPE (a temporal event-line colour); navy reads clearly
# against the dodgerblue water features. BW-mode falls back to black dotted in
# add_kml_features().
FEATURE_COLOUR_SCRAPE = "navy"

# Canonical list of GPS-traced scrape footprint KMLs (basenames, resolved under
# data/geo/ via paths.data_geo). Single source of truth for both the shared
# add_kml_features() outline layer and Script 20's scrape-drawdown registry.
SCRAPE_KML_FILES = [
    "ceh36_scrape.kml",
    "CEH18_scrape.kml",
    "CEH21_scrape.kml",
    "CEH40_scrape.kml",
    "CEH41_scrape.kml",
    "CEH42_Scape.kml",   # preserved upstream "Scape" spelling
    "Scrape_A.kml",
    "Scrape_B.kml",
]

# ── Canonical site map extent (OSGB36 / EPSG:27700) ───────────────────────────
# THE single source of truth for the frame of every publication-quality spatial
# figure in the pipeline EXCEPT scripts 12 and 13 (which keep their own bespoke
# overview/experimental-design extents). All other map functions read these
# constants via map_utils.add_en_axes() — no hardcoded extents anywhere else.
# Chosen to crop the site to the dune Special Area of Conservation footprint and
# forest block while excluding empty sea and inland farmland.
#
# Extent contains all 99 measuring points (E 240339–243602, N 362615–364821)
# and the full site boundary (N max 365096) with margin. The northern edge sits
# ~400 m above the site boundary, leaving headroom for top-anchored legends.
# Background Features.kml / streams.kml that extend further north are cropped at
# the frame edge, which is intended.
SITE_MAP_EAST_MIN  = 240100
SITE_MAP_EAST_MAX  = 243900
SITE_MAP_NORTH_MIN = 362200
SITE_MAP_NORTH_MAX = 365500

# ── Broadleaf interception ────────────────────────────────────────────────────
# Deciduous annual-mean interception fraction — Komatsu et al. (2011).
# Approximates summer (~25 %, leafed) and winter (~0 %, leafless) averaged
# over the year. Used in replanting scenarios (scripts 19, 21).
BROADLEAF_INTERCEPTION = 0.15

# ── Intervention dates — the site's event history ─────────────────────────────
# SINGLE SOURCE OF TRUTH. Until 2026-08-29 these were declared independently in
# utils/clearfell_common.py, utils/scraping_common.py and 09b_scraping_
# propagation.py (as FELL_DATE) — three copies of a date that defines the
# before/after split of the clearfell BACI, consumed by twelve modules. Same
# defect D-016 fixed for LCSC_DATA_LIMIT. See D-084.
#
# ISO STRINGS, not pd.Timestamp, on purpose: this module imports only `os` and
# is imported almost everywhere, so it must not pull pandas into every import
# chain. The util modules build Timestamps from these.
#
# NAMING. The clearfell constant is exported downstream as CLEARFELL_DATE,
# which reads ambiguously inside scraping_common — it is the CLEARFELL, never a
# scraping event. Named unambiguously here; the util modules also export
# CLEARFELL_DATE as the preferred alias for new code.
#
# PROVENANCE: Martin's recollection (D-083), with one exception — the April 2015
# CEH36 scrape is documented. This is a stated limitation of the study, not an
# oversight, and belongs in the methods text.
CLEARFELL_DATE_ISO  = "2017-12-01"   # December 2017 pine clearfell

# D-337 guard: the comparison window is COMPARISON_WINDOW_START .. REFERENCE_CUTOFF_DATE inclusive,
# wholly after the clearfell month, and LCSC_DATA_LIMIT is its length in calendar months.
def _d337_window_months() -> int:
    _s, _e = (int(x) for x in COMPARISON_WINDOW_START[:7].split("-")), (int(x) for x in REFERENCE_CUTOFF_DATE[:7].split("-"))
    (ys, ms), (ye, me) = _s, _e
    return (ye - ys) * 12 + (me - ms) + 1
if _d337_window_months() != LCSC_DATA_LIMIT:
    raise ValueError(f"D-337: LCSC_DATA_LIMIT={LCSC_DATA_LIMIT} but {COMPARISON_WINDOW_START}..{REFERENCE_CUTOFF_DATE} "
                     f"is {_d337_window_months()} calendar months")
if COMPARISON_WINDOW_START[:7] <= CLEARFELL_DATE_ISO[:7]:
    raise ValueError("D-337: the comparison window must begin after the clearfell month")
SCRAPING_DATE_0_ISO = "2013-02-01"   # February 2013 — CEH40/41/42 unmonitored cuts
SCRAPING_DATE_ISO   = "2015-04-01"   # April 2015 — CEH36 scrape (documented)
SCRAPING_DATE_2_ISO = "2023-10-01"   # October 2023 — re-scraping
# The scraped well and its paired unscraped control (Scripts 09a/09c pair them; Script 26
# summarizes their MSL5 over the post-scrape window-ends, report9 SS4.5.4).
SCRAPE_PAIR_TREATMENT = "ceh36"
SCRAPE_PAIR_CONTROL   = "ceh4"
# First MSL5 window-end carrying two post-scrape springs (2016, 2017); the window runs to the
# last window-end before the second scraping (SCRAPING_DATE_2_ISO).
MSL5_SCRAPE_PAIR_FIRST_WINDOW_END = 2017

# ── Clearfell BACI era split (W96 / D-141) ────────────────────────────────────
# The Dec-2017 -> present post-clearfell window rendered into a ~3-yr early and
# ~5-yr late half, so Script 10a can report the clearfell step decaying as the
# 1998 replant and felled-margin canopy mature. Stored (not hardcoded in 10a).
CLEARFELL_ERA_SPLIT = "2021-01-01"  # early/late boundary for the clearfell BACI decay split (W96/D-141)
# The reference window the cumulative (P-PET) balance is detrended against (Scripts 00 and 02). Relocated from
# those scripts, which each typed it, on 2026-11-23 (J-31); values unchanged.
DETREND_START = "2004-12-01"
DETREND_END   = "2025-12-01"

# ── Broadleaf restock canopy-establishment fractions (2005→2025 driver map) ────
# The broadleaf restock block (data/geo/broadleaf_restock.kml) was felled 1993,
# restocked 1995, and reaches full canopy by 2025.
# RESTOCK YEAR CORRECTED 2026-08-29 from 1998 to 1995 (Martin's ruling). The
# corpus carried three different years - 1995 in the KML's own layer name
# (Broadleaf_conversion_1995), 1996 in report10 and the Supplementary Material,
# 1998 here and in report9 - and 1995 is now used throughout.
# f_2005 CONFIRMED 2026-09-04 (Martin): the 0.4 baseline was checked against the
# aerial photography, which reads about 0.4 broadleaf canopy at the 2005/2006
# baseline. It is an OBSERVATION-anchored value, not a seasons-since-restock
# judgement, so the D-082 restock-year correction (1998 -> 1995) does NOT move it.
# (An earlier note flagged 0.4 as "likely low" on a ten-growing-season basis; that
# concern is discharged - the aerial photography sets the value, not a growth curve.)
# For the 2005→2025 modelled
# driver-CHANGE map (Script 20 plot_driver_change_2005_2025) only the INCREMENT
# of interception developed over the window contributes:
#     Δh_BL = (BL_CANOPY_FRACTION_2025 − BL_CANOPY_FRACTION_2005) × H0_BL_full
# where H0_BL_full = DRAWDOWN_H0_MM × (BROADLEAF_INTERCEPTION / FOREST_INTERCEPTION)
#                  = 150 × (0.15 / 0.24) ≈ 94 mm at full canopy.
# f_2005 = 0.4 (Martin 2026-07-05, confirmed against the aerial photography 2026-09-04) → increment 0.6 × 94 ≈ 56 mm at
# source. This is the least-constrained field on the map; the caption flags the
# BL patch as modelled/indicative. Stored here (not hardcoded) so the basis is
# auditable and the sensitivity can be varied.
BL_CANOPY_FRACTION_2005 = 0.4
BL_CANOPY_FRACTION_2025 = 1.0

# ── Script 41 — canopy / forest-cover texture index from the aerial series ────
# The index is a TEXTURE POSITION BETWEEN TWO IN-FRAME REFERENCES, not a canopy
# fraction. Its upper anchor is mature conifer, so a closed BROADLEAF canopy
# legitimately reads below 1 and the index cannot speak to full closure at all.
# Script 41 states that in its own output; it is repeated here because a reader
# who finds these constants first will otherwise assume a percentage.
CANOPY_TEXTURE_WINDOW   = 5      # px; local sd window, ~5-7 m at the series scale
CANOPY_MIN_REGION_PX    = 400    # below this a region is too small to texture
CANOPY_MIN_REF_SEPARATION = 0.02 # (conifer - open) floor; below it the
                                 # normalisation divides by noise and is withheld
CANOPY_MAX_RESIDUAL_M   = 25.0   # registration residual (p95) tolerance, metres.
                                 # Set from the observed placemark spread, not
                                 # chosen first - the D-089 discipline.
CANOPY_CHANGE_PCTL      = 98.5   # change-detection threshold percentile
CANOPY_REF_BUFFER_M     = 40.0   # buffer excluded around the managed blocks when
                                 # building the conifer reference from the forest
                                 # polygon, so an edge is never a reference

# ── Script 41: marker detection, framing and change grid (v2.0.0, 2026-08-31)
# The first issue carried these as literals inside _fit_from_placemarks() and
# _affine_from_control(), calibrated to the LARGE marker symbol of the `aerial`
# captures. The `site*m` captures render the same markers much smaller, so a
# 120 px floor rejected every one of them and 60 region-frame values were
# withheld as "0 placemark(s) matched" — 2021 was lost entirely (W112).
CANOPY_MARKER_MIN_PX    = 12     # smallest accepted marker blob, AFTER dilation.
                                 # Sized for the small blue `m`-frame symbol, not
                                 # the large one; the matching radius and the
                                 # >= 6-pair requirement do the rejecting, which
                                 # is what they are for.
CANOPY_MARKER_MAX_PX    = 1500   # largest accepted blob (unchanged)
CANOPY_MARKER_DILATE    = False  # MEASURED OFF, 2026-08-31. The idea was that a
                                 # small symbol is mostly anti-aliased edge and a
                                 # per-pixel colour test would fragment it. It
                                 # does not: the small markers label cleanly at
                                 # 30-56 px undilated. What dilation DOES do is
                                 # merge adjacent large markers - blobs of 336
                                 # and 400 px where singles are ~230 - losing a
                                 # control point and putting the merged tip
                                 # between two wells. Off is better on every
                                 # frame tested (37 vs 36, 40 vs 38, 97 vs 96).
# Framing margins as FRACTIONS of the frame, never pixels. The 2026 capture is a
# different size because the window shifts when the historic imagery is toggled
# off (Martin, 2026-08-31), and absolute margins mask the wrong region on it.
CANOPY_CROP_FRAC_TOP    = 0.0833   # 90 / 1080
CANOPY_CROP_FRAC_LEFT   = 0.112    # 215 / 1920
CANOPY_CROP_FRAC_RIGHT  = 0.961    # 1845 / 1920
CANOPY_CROP_FRAC_BOTTOM = 0.9259   # 1000 / 1080
# CORRECTED 2026-08-31, same day, before anything was committed. The first
# values assumed a 1200 x 1920 frame; the frames are 1920 x 1080, measured
# directly. The vertical pair therefore cropped rows 81-900 instead of 90-1000
# and cut 100 rows of usable frame off every capture. The fractions above
# reproduce v1.0.0's pixel literals exactly at 1920 x 1080 - which is the test
# any replacement must pass, and which the first pair silently failed.
# ── Registration: constellation groups and the seed (v2.1.0, 2026-08-31) ────
# Martin: "they are all in the same location in all images, and the same size."
# Measured true, and it is the key to the whole problem. The 29 frames fall into
# FIVE constellation groups; within a group the detected marker positions agree
# to 0.0 px, and between groups they differ by a small rigid offset because the
# view was nudged between capture sessions.
#
# v2.0.0 seeded EVERY frame from the FIRST frame's affine. The site* frames are
# a different viewpoint 91 px away and could never match from there; the 2026
# aerial frame sits 49 px from its own group against a 45 px first radius.
# Fixing the marker SIZE was necessary and not sufficient: site24-3-2021m
# yielded 97 marker blobs and still matched four.
CANOPY_CONSTELLATION_TOL_PX = 3.0   # two frames are the same viewpoint when
                                    # their marker tips agree within this
CANOPY_GROUP_MIN_FRACTION   = 0.6   # ...for at least this fraction of tips
CANOPY_CHAIN_MIN_TIPS       = 15    # tips that must coincide before one group's
                                    # solution may seed another. Measured: the
                                    # two site groups share 20, so they chain;
                                    # site-to-aerial shares 3, so they do not -
                                    # the guard that stops a seed being carried
                                    # across genuinely different viewpoints.
CANOPY_MIN_CONTROL_POINTS   = 8     # below this a registration is not accepted,
                                    # whatever its residual. Six is the least an
                                    # affine needs and is not a measurement.
CANOPY_MATCH_RADII_NARROW = (45.0, 30.0, 22.0, 18.0)
CANOPY_MATCH_RADII_WIDE   = (140.0, 90.0, 60.0, 40.0, 28.0, 18.0)
CANOPY_MATCH_MAX_ITER     = 5       # refits at each radius, stopping when the
                                    # match count stops growing. v1.0.0 did
                                    # exactly two passes, which cannot bootstrap
                                    # from a seed that starts with a handful.
# ── Resolution gate (v2.2.0, 2026-08-31) ───────────────────────────────────
# MEASURED, and it closes the 2021 question rather than leaving it open. Once
# the site* and seabed frames registered, they produced plausible-looking index
# values that measure nothing: pooled across the managed regions their index
# correlates with the aerial index of the SAME region on the SAME day at
# r = +0.089 (n = 33), and for the broadleaf restock at -0.513 - the wrong sign.
# The decisive case is the clearfell. The aerial view goes 1.235 (2017-04) to
# 0.141 (2018-06) across the December 2017 fell; the site view goes 0.016 to
# -0.048, and was already near zero in 2009, eight years before.
#
# The mechanism is resolution, not registration - those frames now register at
# 2.7-4.4 m median residual. The site captures are a wider view at roughly
# 2.9 x 3.3 m/px against the aerial 1.35 x 1.59, so a CANOPY_TEXTURE_WINDOW of
# 5 px spans about 15 m of ground rather than about 7 m, and averages over
# several crowns instead of resolving them.
#
# So the gate is on GROUND SAMPLING DISTANCE, derived per frame from its own
# fitted transform - not on a list of filenames, which would not survive the
# next capture session.
CANOPY_MAX_GSD_M        = 2.0    # metres per pixel. Above this the texture
                                 # window spans more than about 10 m and cannot
                                 # resolve a crown. The aerial captures sit at
                                 # ~1.5 and pass; the site and seabed captures
                                 # sit at ~3 and are withheld.
# The viewpoint Script 41's REPORT NUMBERS and report figures are computed on.
# This is a manifest `viewpoint` label, not a filename prefix: the manifest is
# what assigns viewpoints (Script 41 2.6.0), and `vp1` is the twelve full-site
# aerial captures - the only series that both registers and passes the GSD gate.
# The index is not comparable between viewpoints, so a summary over more than
# one of them is not a summary of anything. Script 41 checks this label against
# the manifest and refuses to write an empty summary over a committed one.
CANOPY_REPORT_VIEWPOINT = "vp1"
# ── Canopy at the forest wells (Script 41 2.16.0, D-263) ─────────────────────
# Paper 1 section 4.8 asserted a uniform canopy over the C4/C5 wells without measuring it
# (Martin, 2026-10-15: "that canopy is not uniform, aerial photos show that"). The texture
# index is read in a disc around each forest well. Martin 06:38: 30 m, sensitivity at 20
# and 50 m, the test on the pre-felling frames, the rule fixed before the run.
CANOPY_WELL_BUFFER_M      = 30.0          # disc radius, m: about crown-to-gap scale, ~2x the median registration error
CANOPY_WELL_BUFFER_SENS_M = (20.0, 50.0)  # sensitivity radii, m
WELL_CANOPY_TEST_P        = 0.05          # significance for the partial correlations of the rule
WELL_CANOPY_COLLINEAR_R   = 0.8           # |r(canopy, elevation)| above this: the two are not separable on 14 wells
# ── W94 flood surface on the warren (D-159) ─────────────────────────────────
# A closed depression in the DEM counts as a SLACK when it holds at least this
# depth of water before spilling into its neighbour. Martin, 2026-09-11, on
# seeing the delineation mapped: "something like 10 centimetres of flooding".
#
# The record corroborates the choice rather than merely permitting it: wells
# falling INSIDE a delineated slack go from 37 at 0.25 m to 53 at 0.10 m, over
# half the network. The delineation starts agreeing with where the wells
# actually are, which is the only independent check available on this threshold.
SLACK_MIN_DEPTH_M       = 0.10
# The floor on a delineated depression's area, in square metres. Deliberately
# well BELOW anything a frame can be read at: the slack map is a property of the
# GROUND and the per-frame readability filter (CANOPY_FLOOD_MIN_PATCH_PX at that
# frame's own GSD) is applied later, at scoring time. Mixing the two here would
# make the ground truth depend on which photographs happen to exist.
SLACK_MIN_AREA_M2       = 100.0
# Below this elevation a "depression" in the DEM is the SHORE, not a slack:
# wet intertidal sand returns closed hollows down to -1.52 m AOD, and eighteen
# of them, 7.4 ha, reached the first delineation. Clipping to the warren does
# not remove them because the site boundary includes the foreshore.
# Placed by measurement: the lowest dipwell ground in the network is 2.748 m
# (D45) and the lowest floor of a slack holding a dipwell is 2.75 m, while the
# highest shore artefact reaches 0.6 m. 2.0 m sits below every measured slack
# and above every artefact. Revisit if a real slack floor below 2 m is found.
SLACK_MIN_FLOOR_M       = 2.0
# A delineated depression that holds at least this fraction OF THE LAKE is the
# lake's basin, and is excluded. Llyn Rhos-Ddu is permanent open water, not a
# flooded slack, and counting it as a true positive is the error that keeping
# the lake gauge out of the 88 dipwells exists to prevent.
#
# THE DENOMINATOR IS THE LAKE, NOT THE DEPRESSION, and the first attempt got it
# the wrong way round. The mapped outline is 2.00 ha while the DEM hollow around
# it is 5.41 ha - the lake sits inside a larger basin - so the depression is
# only 37 % lake and a test on its own area let it through. It holds 100 % of
# the lake, which is the question worth asking.
SLACK_LAKE_OVERLAP_FRAC = 0.5
# The smallest flood patch admitted for reading a water-surface elevation, as an
# AREA IN IMAGE PIXELS at the frame's own GSD. Derived, not chosen: at the site
# frames' 2.92 m/px one pixel is 8.53 m2, and a compact patch of N px has roughly
# 2*sqrt(N) DEM cells along its outline. 60 px is ~510 m2, ~23 m across, ~31 edge
# cells, so the median edge elevation carries a standard error near 0.006 m -
# an order below the +0.050 m systematic that DEM-minus-DGPS shows at 81 wells.
# Above this size the level precision is set by the DEM, not by the patch, which
# is where a threshold belongs. It excludes a 204 m2 puddle with too little
# outline to read a level from.
CANOPY_FLOOD_MIN_PATCH_PX = 60
# A felled or replanted block counts as CANOPY on a frame once its Script 41
# texture index reaches this fraction of the untouched-forest control in the SAME
# frame. A fraction rather than a date: the dates are a measurement and are
# derived from the committed index (utils/warren_mask.closure_dates). Applied
# MONOTONICALLY - the first date after which the ratio never falls below it -
# because a canopy does not re-open, and the per-frame test flip-flops
# (felling_1998_3 reads 0.856 in 2017-04 and 0.603 in 2018-06).
# ── W94 phase 8, the flood read (D-159) ────────────────────────────────────
# THE CUT IS NOT ON RAW LUMINANCE. The frames come from Maxar, Airbus, CNES,
# Getmapping and Bluesky at different exposures, so a level frozen on one frame
# does not transfer. Each frame is normalised against its OWN OPEN DUNE - the
# warren less the mapped hollows, which by construction is never flooded - as a
# robust z-score, (lum - median) / (1.4826 * MAD). Water is then "dark relative
# to this frame's own dry dune", which needs no cross-frame assumption.
#
# THE CUT IS EACH FRAME'S OWN OTSU THRESHOLD on that z-scale — nothing is
# frozen from one frame onto the others. What IS fixed is where that threshold
# is allowed to fall: a flood classification is accepted only when the frame's
# own largest split lands BELOW its own dry dune, which is what having a dark
# population means. On a dry frame Otsu still returns a threshold — it always
# does — but it splits bright from brighter, at or above the dune median, and
# the frame is declared DRY before any cut is applied.
#
# THIS IS THE GATE THAT MAKES THE METHOD FALSIFIABLE, and it is measured, not
# chosen. Five frames, 2026-09-11: the one frame the record says is flooded
# (2021-03-24, 36 wells at or above ground) splits at z = -1.32; the four the
# record says are dry split at -0.17, +0.02, +0.08 and +3.38. The value below is
# the midpoint of that gap. The between-class variance fraction, specified
# first, was the wrong statistic — 0.713 wet against 0.604 dry is no gap at all
# — and is reported as a diagnostic only.
#
# SET TO THE BLIND MIDPOINT, -0.75 (Martin, 2026-09-12: "move it to what you
# think is the best"). The value was fixed BEFORE the series was read, from the
# one frame the record says is flooded (-1.32) and four it says are dry (-0.17,
# +0.02, +0.08, +3.38), and the falsification test was then run against it and
# passed — but see the CORRECTION below before quoting that test.
# Thirteen of sixteen frames return DRY, every summer and autumn frame refusing
# itself.
#
# CORRECTED 2026-09-12: THERE IS ONE INDEPENDENT MAY NEGATIVE, NOT TWO.
# The 6/19/2011 timeline entry is the 5/27/2010 IMAGERY WITH A NEWER PATCH
# GRAFTED IN (Martin, from Google Earth): the two frames differ on 1.16 % of the
# image, in a strip at the far left, and are identical everywhere else — maximum
# difference 0 across 574,057 frame pixels INSIDE THE WARREN. The patch lies
# outside the warren, so over the analysis area the two carry ONE measurement.
# Both files are correctly named and dated by their own status bars.
# The 2011-06-19 frame was one of the four dry frames this midpoint was set
# from, so the "2010-05-27" control was IN the calibration set. The blind
# negative is 2012-05-26 alone, and it splits at +0.31 — it stays DRY at every
# gate down to -0.15, so it never had the power to fail. D-159.
#
# THE WHOLE RANGE HAS BEEN MEASURED, and this is the only value in it that is
# both blind and precise:
#   -0.75  every dry frame DRY; misses 2017-03-24 (4 wells wet), 2021-04-04 (14)
#   -0.30  every dry frame DRY; admits those two at precision 0.091 / 0.333, where
#          simply calling them dry scores 0.925 and 0.736 - a NET LOSS
#   -0.20  identical admissions to -0.30, with 0.003 of margin to the nearest
#          dry frame (2009-04-20 at -0.197) instead of 0.13
#   -0.17  2010-05-27 survives by 0.0015; admits 2009-04-20 at 87.9 ha, recall 0
#   -0.15  2010-05-27 READ: 260 bodies, 124.7 ha, on a month when NO well in the
#          network reached ground. The falsification test FAILS.
# Widening buys two weak events and pays with the precision that makes the
# method worth having; at -0.44 and -0.49 what the split finds is not water.
FLOOD_OTSU_MAX_Z        = -0.75
# The slack-edge classifier's cut (W94 phase 10), on the COMBINED contrast score
# -dL + dBR + dS: a slack's floor against its own rim, one tile at a time, in
# luminance, blue-minus-red and saturation, oriented so water is positive.
#
# SET FROM THE DRY CONTROLS ALONE, AND BEFORE ANY WET DATE WAS READ — the same
# discipline as FLOOD_OTSU_MAX_Z. +2.17 is the 99th percentile of the score over
# 2,099 slack-dates on 2009-04-20 and 2012-05-26, so it admits ONE DRY SLACK IN A
# HUNDRED by construction: that is the false-positive rate chosen, not a number
# tuned until a wet date looked right. The 99.5th percentile, +2.62, was the
# alternative and was declined because recall has been the scarce commodity in
# every method tried on this site (Martin, 2026-09-13).
#
# Why a combined score rather than three thresholds: measured on 2021-03-24
# against the dipwell record, each channel separates wet-well slacks from
# dry-well ones in the direction physics predicts (dL -0.64 against +0.03, dBR
# +0.67 against 0.00, dS +0.38 against -0.15) but every wet median still falls
# inside the dry controls' own 1-99 percentile range on its own channel. Three
# weak separators sum to one that separates.
SLACK_WET_SCORE_MIN     = 2.17
# Ground removed by mechanical scraping AFTER the LiDAR DEM was flown, in metres,
# so any DEM-derived elevation at these wells reads that much too high.
#
# THE DATE IS WHAT PUTS A WELL IN THIS DICT, and both dates are on the record:
# the NRW 2 m DTM was captured MARCH 2023, and the cuts are February 2013
# (CEH40, CEH41, CEH42), April 2015 (CEH36, Scrape A, Scrape B) and OCTOBER 2023
# (CEH18, CEH21, and a re-scrape of CEH36) - report Sections 4.5 / 3.8.1. Only
# the October 2023 cuts post-date the survey; the 2013 and 2015 cuts are already
# IN the DEM and must NOT be corrected, or the correction is applied twice.
#
# Moved here 2026-09-11 from a per-script local in `11b_spatial_thresholds.py`,
# where it was the only copy while three other analyses needed it. Note
# `01_well_elevations.csv` carries the UNCORRECTED ground for both wells, so a
# consumer of that file must apply this itself.
#
# CEH36's October 2023 re-scrape has NO correction here because none has been
# measured; its depth is unrecorded. That is a gap, not a zero.
SCRAPE_DEM_CORRECTION_M = {
    "ceh18": 0.50,   # October 2023
    "ceh21": 0.70,   # October 2023
}

FLOOD_NEAR_GROUND_M     = 0.15

CANOPY_CLOSURE_RATIO    = 0.85
CANOPY_CHANGE_GRID_M    = 2.0    # ground resolution for change detection. Frames
                                 # are differenced on a common OSGB grid, never
                                 # pixel-to-pixel: they differ in size and
                                 # viewpoint, so a pixel difference is dominated
                                 # by perspective rather than by the ground.

# ── Leaf state, for the deciduous regions in Script 41 ──────────────────────
# Named for LEAF STATE, not for season (the D-100 rule): these classify a frame
# by what the canopy is doing when it was captured, which is a different
# question from any of the seasonal windows above and must not be merged with
# them. Set by Martin, 2026-08-31, from the series itself: "1-1-2006 is clearly
# winter no leaf. Photos in March and April are the leaves coming out. May, June,
# July are full leaf out."
#
# This matters more than it looks. On the in-frame ratio to the conifer control,
# the full-leaf class is stable to 3.6% across 2012-2019 while the emerging class
# scatters five times as much - stratifying is what makes the series usable.
LEAF_OFF_MONTHS       = (11, 12, 1, 2)   # bare
LEAF_EMERGING_MONTHS  = (3, 4)           # leaves coming out
LEAF_FULL_MONTHS      = (5, 6, 7)        # full leaf out - the comparison basis
LEAF_SENESCING_MONTHS = (8, 9, 10)       # turning

# ── Script 43 — Ranwell (1959) historical water-table sites (W95) ────────────
# Georeferencing Ranwell 1959 Fig 3's 17 pipe sites into OSGB. Only fixed inputs
# live here (D-075); the digitised pixels are DATA (data/geo/ranwell_1959_*.csv)
# and the fitted positions are outputs. Route A is a grid-north-up similarity:
# Penlon Lake anchors it, the scale bar sets scale, north-up is assumed (the
# inset arrow is not in the main-map frame). Route B (DEM vs the tabulated OD
# heights) is the independent check.
RANWELL_SCALEBAR_M       = 250.0            # m; the figure's 1/4 km scale bar
RANWELL_PENLON_NAME      = "Llyn Rhos Ddu"  # Features.kml placemark = Penlon Lake
RANWELL_ANALOGUE_RADIUS_M = 100.0           # m; a modern well has a 1950s analogue within this
RANWELL_ROUTE_B_FLAG_M   = 2.0              # m; |DEM - tabulated OD height| above this flags a site

# Script 43 v2 (2026-09-08, D-140 revisited): the sketch is non-metric, so the
# headline positions are Martin's hand placement and these constants govern the
# checks, not a registration.
# Route H - Ranwell's levelled OD heights against the DEM.
RANWELL_H_SIGMA_M     = 0.15   # m; height residual scale in the refinement cost
RANWELL_D_SIGMA_M     = 40.0   # m; move scale in the refinement cost
RANWELL_H_SEARCH_M    = 80.0   # m; refinement search radius
RANWELL_H_ACCEPT_M    = 0.20   # m; a cell "matches" the height within this
RANWELL_GENTLE_SLOPE  = 0.05   # m/m; below this the ground is gentle (datum-offset sites)
RANWELL_SLOPE_SMOOTH_M = 5.0   # m; Gaussian sigma of the DEM the slope is read from
RANWELL_FLAT_CELLS    = 400    # matching cells within the radius above which the floor is flat
# Route T - DEM basin segmentation (watershed of the smoothed DEM).
RANWELL_DEM_SMOOTH_M  = 10.0   # m; Gaussian sigma before segmentation
RANWELL_BASIN_HMIN_M  = 1.0    # m; h-minima depth that seeds a basin
RANWELL_DEM_MARGIN_M  = 400.0  # m; DEM window margin around the sites
# Route F - slack floors per sketch group (diagnostic layer).
RANWELL_SLACK_GROUPS  = ("PL", "CG", "AS", "BS")   # Penlon, Clwt Gwlyb, the 3-7-8-9-10-18 slack, the 2-5-6-14-15 slack
RANWELL_FLOOR_WINDOW_M = 100.0  # m; window for a site's local floor
RANWELL_FLOOR_PCT     = 5.0     # percentile of the DEM in that window = the local floor
RANWELL_SLACK_DELTA_M = {"AS": 0.75, "BS": 0.30, "CG": 0.30, "PL": 0.30}  # m above the local floor (2026-09-08 sweep: the values at which every site stands on its floor)
RANWELL_SLACK_REACH_M = 300.0   # m; a floor is clipped to this reach of its sites
# Script 44 - Ranwell's 1951-53 record against the modern network (D-145).
RANWELL_HINDCAST_SPAN = ("1951-02", "1953-08")  # Ranwell's reading span
RANWELL_NEAR_K        = 6       # nearest modern wells recorded at a site (and the climate-expectation fallback)
RANWELL_NEAR_RADIUS_M = 400.0   # m; search radius for those wells
# (RANWELL_IDW_K / _RADIUS_M / _POWER / _MIN_DIST_M retired 2026-09-27: the modern surface is Script 01b's
#  kriged water table, D-205 extended.)
RANWELL_MIN_MODERN_N  = 60      # monthly readings a modern well needs to enter the surface
RANWELL_PAIR_MAX_M    = 300.0   # m; a hindcast pairing must be same-basin and within this
RANWELL_GRAD_STEP_M   = 20.0    # m; central-difference step for the surface gradient
RANWELL_POS_SIGMA_M   = 40.0    # m; positional uncertainty of a flat-floor site (Route H)
RANWELL_SAMPLING_SIGMA_M = 0.05 # m; Fig. 4 reading-mean vs Fig. 7 mid-range mean
RANWELL_MEAN_MID_YEAR = 1952.0  # midpoint of Ranwell's record, for the rate
RANWELL_LOO_MIN_WELLS = 3       # nearby wells needed for a leave-one-out error
RANWELL_LOO_MAX_M     = 0.5     # m; a site whose modern-surface LOO error exceeds this is unconstrained
#   Since 2026-09-27 the LOO error is the kriged surface's (Script 01b's mean-state leave-one-well-out errors
#   at the site's nearby wells), not the IDW's; the kriging SE is recorded beside it but is not used, as on
#   this network it overstates the leave-one-out error several-fold (variogram range at its bound).
RANWELL_SURFACE_CENSOR_M = 0.05 # m; a reading within this of the ground is a flooded (censored) slack
RANWELL_COASTAL_FIT   = ("forest_free", "linear_capped")  # the Script 25 headline fit (source, model) behind the
#   Ranwell coastal expectation (Script 44 1.3.0); the same row Script 20 reads for its coastal field

# Script 44 Q4 (T-71, D-208) - the slack floors as a former water table. The inland baseline of
# floor-to-water-table depth is the median over these clusters' wells at or beyond the Script 25 reach L
# (read from the fit, never typed): the open dune, lake-edge slacks included, forest clusters excluded.
SLACK_FLOOR_BASELINE_CLUSTERS = (1, 2, 3)

# Script 44 Q5 (T-72, D-209) - the forest floors. The drainage channels of Features.kml, by placemark
# name: Martin (2026-09-29) - "there is only one channel", the one that follows the road from the village
# to the beach car park, between CEH14 and CEH13 and a little beyond; that is "Line 23" (path3 is the road's
# upper leg from the village to it). Empty tuple = no channel test.
FOREST_CHANNEL_LINES  = ("Line 23",)
FLOOR_RELIEF_RADIUS_M = 20.0     # m; radius of the DEM window for a floor's microrelief (SD, range)
FOREST_FLOOR_FIG_SEED = 7        # jitter seed for the 44_10 strip plot (display only)
# Script 44 1.9.0: the forest-floor group test (felled against unfelled canopy, two-sided Mann-Whitney) reads
# "differs" below this p (Martin, 2026-10-03: "write an output for does not differ").
FOREST_FLOOR_GROUP_TEST_P = 0.05
# Under the canopy the surveyed ground is the litter surface; the mineral floor lies below it by up to this
# (Martin, 2026-09-29: "leaf litter is 20cm at most"). An upper bound, applied as an allowance, not a measurement.
FOREST_LITTER_MAX_M   = 0.20
# The pre-planting window the climate-only hindcast is compared over (Script 44 Q5): Martin, 2026-09-29 -
# "I can see that period encompasses wet and dry periods so i think 53-60" (planting 1947-65; the sand was
# mobile in the 1940s). A well's own SSM coefficients drive the hindcast when beta_3 is identified; otherwise
# the cluster centroid's, because a near-zero beta_3 has no steady state.
PREPLANT_WINDOW       = ("1953-01", "1960-12")
PREPLANT_BETA3_P_MAX  = 0.05
# Before the canopy closed the ground now under the plantation behaved as the open dune it then was
# (D-254, Martin 2026-10-10): forest cluster -> open-dune analogue whose centroid coefficients stand in
# for the pre-canopy years. Script 44 (pre-planting sensitivity, T-122); Script 50 E8g (T-121).
PRECANOPY_ANALOGUE    = {4: 3, 5: 3}   # D-349 (12) (Martin, B10): C3f takes C3o, the same hydrogeological cluster in the open; C4 keeps C3 (D-254). Was {4: 3, 5: 2}
# E8g (Script 50 1.8.0, T-121, D-255): the canopy closes along a logistic whose forest share is
# PRECANOPY_W_TAILS[0] at planting and PRECANOPY_W_TAILS[1] at closure. Closure ages from Forest Research,
# Corsican pine: canopy closure "usually achieved by 15-20 years" (Martin 17:06: use the literature values,
# though he expects closure later on the Newborough dunes). Planting years: the ends and middle of the
# recorded planting band (Martin 17:11); the verdict must hold in every case.
PRECANOPY_PLANTING_YEARS = (1947, 1956, 1965)
PRECANOPY_CLOSURE_YEARS  = (15, 20)
PRECANOPY_W_TAILS        = (0.05, 0.95)
# The two-store fit is multi-modal (from TWO_STORE_SLOW_* alone it often stops at a zero slow share where a
# far better optimum exists), so E8g starts every DoubleExponential fit from each slow time scale x slow share
# below and keeps the lowest BIC: the verdict must not turn on the optimizer's start (T-121, D-255).
PRECANOPY_SLOW_STARTS_DAYS = (1000, 3000, 7000)
PRECANOPY_SHARE_STARTS     = (0.3, 0.6, 0.9)
# E10 (Script 50 1.9.0, D-260): is the forest's poor forecasting the drainage or the forcing? Martin 2026-10-13:
# a gain of FORCING_NSE_GAIN in the median forward NSE counts; the clearfell edge wells take the clearfell region's
# canopy index and the rest of the forest the forest-control region's; FOREST_INTERCEPTION applies at C4 and C5.
FORCING_NSE_GAIN            = 0.10
FOREST_FORCING_CLUSTERS     = (4, 5)
FOREST_FORCING_EDGE_REGION  = "clearfell"
FOREST_FORCING_BASE_REGION  = "forest_control"
# E11 (Script 50 1.10.0, D-261): what the model needs to match Ranwell's 1951-53 readings, and what could supply it
# (Martin 2026-10-14 07:30: exploration, not a test; find the need, then size each candidate against it). Each
# coefficient of the Script 44 pairings is scaled by k over these grids; the need is the joint best cell and the cells
# within RANWELL_NEED_NSE_TOL of it. RANWELL_PIPE_FOOT_M: Ranwell's pipes were driven to about 95 cm, so no reading
# lies deeper (data/RANWELL_PROVENANCE.md); the deepest printed reading at a site is used where it is deeper.
RANWELL_NEED_K1_GRID        = (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.2, 1.3)
RANWELL_NEED_K2_GRID        = (0.4, 0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)
RANWELL_NEED_K3_GRID        = (0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0, 4.0, 6.0)
RANWELL_NEED_NSE_TOL        = 0.02
RANWELL_PIPE_FOOT_M         = 0.95
RANWELL_SEASON_WINDOW_YEARS = 3
RANWELL_ANTECEDENT_YEARS    = 5
RANWELL_MEMORY_MONTHS       = 24
# E12 (Script 50 1.12.0, D-268): each hindcast and forecast run on each well's own coefficients and on its cluster
# centroid's, fitted on the same span. The rule, fixed before the run: on a test, the cluster basis holds if its median
# score is within BASIS_TOL_NSE of the per-well basis or better (and, on the CCW decade, its median |bias| within
# BASIS_TOL_BIAS_M or smaller); it is better if it beats the per-well median by more than BASIS_TOL_NSE.
BASIS_TOL_NSE               = 0.05
BASIS_TOL_BIAS_M            = 0.05
# E12b (Script 50 1.17.0, D-282): can a short record place a new well? Each reference well is placed from its first
# PLACEMENT_LENGTHS_MONTHS months alone, by its Pearson r with each cluster centroid built without it (Script 06's
# allocation, whose minimum is the first length), shifted to the centroid over those months only, and run through E12's
# three tests on the placed cluster's coefficients. Same rule as E12, against the per-well basis.
PLACEMENT_LENGTHS_MONTHS    = (24, 36, 60)
# E13 (Script 50 1.13.0, D-273): does an evaporation estimate other than Thornthwaite, or a change in recharge, explain
# the 2006-08 excess (D-231)? The rule, fixed before the first (scratch) run of 2026-10-22: an estimate explains it
# only if, at every cluster in E13_CLUSTERS under Model A, it removes at least E13_EXCESS_SHARE of the 2006-08 excess,
# worsens the forward out-of-sample RMSE by no more than E13_RMSE_TOL (a fraction), and does not move the CCW 1989-96
# hindcast further from the readings. The beta_1 break is profiled monthly over E13_BREAK_WINDOW at every well with
# E8E_MIN_EARLY_MONTHS readings in TWO_STORE_EARLY_YEARS and E13_MIN_LATER_MONTHS in E8E_LATER_YEARS; it is
# supported only if a majority of those wells have a positive pre-break change whose 95% interval excludes zero and
# the median share of the excess removed is at least E13_EXCESS_SHARE.
E13_EXCESS_SHARE            = 0.5
E13_RMSE_TOL                = 0.05
E13_CLUSTERS                = (3, 4, 5)
E13_BREAK_WINDOW            = ("2008-01-01", "2011-12-01")
E13_MIN_LATER_MONTHS        = 60
# MIDAS Open hourly weather for Valley (utils/pet_alternatives.py): a day needs MIDAS_DAY_MIN_HOURS hourly values of
# a field (dew point was 3-hourly over MIDAS_DEWPOINT_3HOURLY_YEARS, where MIDAS_DEWPOINT_3HOURLY_MIN suffice);
# measured radiation needs MIDAS_RAD_MIN_HOURS hourly values; a month needs MIDAS_MONTH_MIN_DAYS valid days. The
# anemometer is at the WMO standard height. Monthly radiation-based PET gaps up to RADIATION_PET_FILL_MONTHS long
# are interpolated.
MIDAS_DAY_MIN_HOURS         = 18
MIDAS_DEWPOINT_3HOURLY_YEARS = (1968, 1972)
MIDAS_DEWPOINT_3HOURLY_MIN  = 7
MIDAS_RAD_MIN_HOURS         = 22
MIDAS_MONTH_MIN_DAYS        = 25
MIDAS_ANEMOMETER_HEIGHT_M   = 10.0
RADIATION_PET_FILL_MONTHS   = 2
# E13b (Script 50 1.14.0, D-274): the PET comparison's two windows are the first and last E13B_WINDOW_YEARS complete
# years of the MIDAS span (as report section 5.3 compares the first and last thirty for Thornthwaite); Script 24's
# residual-seasonality test re-run under each PET uses Script 24's own seasons (it hard-codes JJA and DJF; named
# here); a residual whose sinusoid phase month is >= E13B_RESID_WINTER_PHASE[0] or <= [1] is winter-phased (Script 24's test).
E13B_WINDOW_YEARS               = 30
# The two seasons the report quotes the Penman-Monteith/Thornthwaite difference over (ratio of the seasonal totals):
# where Penman-Monteith runs high (late winter to spring) and where it runs low (late summer to autumn).
E13B_SEASON_A_MONTHS            = (1, 2, 3, 4)
E13B_SEASON_B_MONTHS            = (7, 8, 9, 10)
E13B_RESID_SUMMER_MONTHS        = (6, 7, 8)
E13B_RESID_WINTER_MONTHS        = (12, 1, 2)
E13B_RESID_WINTER_PHASE         = (11, 3)

# Script 51 (D-275): filling gaps in the record from cluster-mates. A donor is a well read through the
# hidden months whose line h_target = a + b*h_donor is fitted over at least DONOR_MIN_OVERLAP_MONTHS read by
# both, with r >= DONOR_MIN_R for the nearest-type rules; a donor within DONOR_TWIN_EXCLUDE_M is a twin and
# is excluded from the headline. The hold-out hides GAPFILL_HOLDOUT_MONTHS from GAPFILL_EARLY_START (the
# late-starting wells' own gap, holding the 2006-08 excess) and the same length ending at
# REFERENCE_CUTOFF_DATE; a well is a target, or a donor, when it was read in at least
# GAPFILL_MIN_WINDOW_COVER of the window. The cluster median needs GAPFILL_MIN_CLUSTER_MEMBERS read that
# month. The rule adopted is the one with the lowest pooled median |MSL error|, or, within its bootstrap
# 95% interval (GAPFILL_N_BOOT), the first of GAPFILL_RULE_ORDER (simplest first). The CCW 1989-96 grouping
# is durable if its adjusted Rand index beats GAPFILL_N_PERM permutations at E8E_P and at least
# GAPFILL_DURABLE_PAIR_SHARE of the same-cluster pairs share a 1989-96 group. Values: spec, Martin 22:47.
DONOR_MIN_R                     = 0.95
DONOR_TWIN_EXCLUDE_M            = 50.0
DONOR_MIN_OVERLAP_MONTHS        = 48
GAPFILL_HOLDOUT_MONTHS          = 54
GAPFILL_EARLY_START             = "2006-03-01"
GAPFILL_MIN_WINDOW_COVER        = 0.8
GAPFILL_MIN_CLUSTER_MEMBERS     = 2
GAPFILL_N_BOOT                  = 2000
GAPFILL_N_PERM                  = 10000
GAPFILL_SEED                    = 20261024
GAPFILL_DURABLE_PAIR_SHARE      = 2 / 3
GAPFILL_RULE_ORDER              = ("cluster_median", "nearest_cluster", "nearest", "best_r")
# The "partial" product (Martin, 2026-10-24 23:05): a donor read in at least this share of a gap may fill the
# months it was read. A separately stated rule the hold-out did not test; the tested product stays the headline.
GAPFILL_PRODUCT_PARTIAL_COVER   = 0.5
# Script 51 sensitivity (outside the rule): a CCW well with more than this share of its 1989-96 readings held at the
# pipe base is left out of the second sensitivity run (Martin, 2026-10-24 23:18).
GAPFILL_CCW_MAX_CENSORED_SHARE  = 0.1

# Script 19 - the scenario viewer's water table (D-205 extended). The viewer draws head and depth to
# water as W.h + c: Script 01b's mean-state kriging weights on a fixed grid, applied in the browser to
# each well's scenario head, with the anchors (sea, river, lake, ridge well) folded into c per season.
VIEWER_KRIG_GRID_M     = 50.0     # m; node spacing of the embedded weight grid
VIEWER_KRIG_WEIGHT_MIN = 1e-5     # a well weight below this magnitude is dropped (the row renormalised in the browser);
#   1e-3 moved the surface by up to 0.34 m and 1e-4 by 0.04 m: the variogram range sits at its bound, so weights are spread
VIEWER_KRIG_WEIGHT_DP  = 5        # decimal places a weight is stored to (as an integer, x 10^dp)
VIEWER_KRIG_CHECK_TOL_M = 0.01    # m; the embedded operator must reproduce 01b's mean surface and the wells to this
VIEWER_KRIG_CHECK_POINTS = 5      # check points drawn across the grid for that comparison
VIEWER_MAX_KB          = 3000.0   # kB; above this the viewer is not written (stop and bring it back)

# Broadleaf summer β₂ multiplier — deciduous phenology effect on ET.
# Derived from Script 21's monthly β₂ profile (Hollingham, 2026), averaged
# over the canopy-on phenological window:
#   May=0.98, Jun=1.08, Jul=1.12, Aug=1.15, Sep=1.10, Oct=1.02 → mean = 1.0750
# Seasonal window choice — May–Oct (six months, canopy-on / β₂ ≥ ~1.0).
# Aligns with the broadleaf canopy state: by May the canopy is essentially
# functional; through October the canopy is still operative even as leaves
# turn. April and November are assigned to winter because β₂ < 1 there.
# This is a phenologically-aligned window choice specific to broadleaf β₂;
# other seasonal-window definitions in the pipeline (Script 17 PET-negligible
# Nov–Mar, Script 11b summer-minimum Jun–Sep) are unchanged — they reflect
# different physical questions and retain their own justifications.
# In full leaf, broadleaf transpiration exceeds pine transpiration despite
# lower interception. This only applies to summer scenario bars; the
# annual-mean effect is approximately ×1.0 (seasonal pattern cancels).
BROADLEAF_B2_SUMMER = 1.0750

# Broadleaf winter β₂ multiplier — leafless dormancy reduces ET draw.
# Derived from Script 21's monthly β₂ profile (Hollingham, 2026), averaged
# over the canopy-off phenological window:
#   Nov=0.92, Dec=0.87, Jan=0.85, Feb=0.85, Mar=0.88, Apr=0.92 → mean ≈ 0.8817
# Seasonal window choice — Nov–Apr (six months, canopy-off / β₂ < 1.0).
# Pairs with the May–Oct summer window above; together they span all 12
# months at the canopy-functional boundary. Leafless broadleaf canopy has
# negligible transpiration; value < 1.0 reflects the reduced atmospheric
# draw relative to evergreen pine.
BROADLEAF_B2_WINTER = 0.8817

# ── DEM colour scale ─────────────────────────────────────────────────────────
# TwoSlopeNorm anchors used across all map products
DEM_VMIN = 0.0
DEM_VCENTER = 12.0
DEM_VMAX = 35.0

# ── UKCP18 RCP8.5 Wales central estimates ────────────────────────────────────
# Seasonal precipitation and PET scaling factors for climate scenarios.
# Source: UKCP18 probabilistic projections, 50th percentile, 2050s (2040-2069),
# RCP8.5, Wales region. Applied as multipliers to the monitoring-period
# climatology in Scripts 09d, 19, and 21.
UKCP18_DRY_P_WINTER  = 1.05   # +5% winter P
UKCP18_DRY_P_SUMMER  = 0.83   # −17% summer P
UKCP18_DRY_PET_WINTER = 1.05  # +5% winter PET
UKCP18_DRY_PET_SUMMER = 1.12  # +12% summer PET
UKCP18_WET_P_WINTER  = 1.15   # +15% winter P
UKCP18_WET_P_SUMMER  = 1.10   # +10% summer P
UKCP18_WET_PET_WINTER = 0.98  # −2% winter PET
UKCP18_WET_PET_SUMMER = 0.95  # −5% summer PET


# ── BW-mode convenience functions ────────────────────────────────────────────

def get_cluster_colours():
    """Return the active cluster colour dict (colour or BW depending on mode)."""
    return CLUSTER_COLOURS_BW if BW_MODE else CLUSTER_COLOURS


def get_cluster_colour(cid: int):
    """Return the colour for a single cluster (respects BW_MODE)."""
    src = CLUSTER_COLOURS_BW if BW_MODE else CLUSTER_COLOURS
    return src.get(cid, "#888888")


def get_bar_hatch(index: int):
    """Return a bar hatching pattern for series `index` (empty string if colour mode)."""
    if not BW_MODE:
        return ""
    return BW_BAR_HATCHES[index % len(BW_BAR_HATCHES)]


def get_line_style(index: int):
    """Return a dict of linestyle + linewidth for series `index`.

    In colour mode returns a default solid line; in BW mode cycles through
    distinct dash patterns.

    Usage: ax.plot(x, y, color=..., **get_line_style(i))
    """
    if not BW_MODE:
        return {"linestyle": "-", "linewidth": 1.5}
    return BW_LINESTYLES[index % len(BW_LINESTYLES)]


def get_line_colour(index: int):
    """Return a greyscale tone for series `index` (in BW mode).

    In colour mode returns None (caller should use their own colour).
    """
    if not BW_MODE:
        return None
    return BW_LINE_COLOURS[index % len(BW_LINE_COLOURS)]


def get_cmap(colour_cmap: str, bw_cmap: str = "Greys") -> str:
    """Return the appropriate colormap name for the current mode.

    Parameters
    ----------
    colour_cmap : str
        Colormap to use in colour mode (e.g. "viridis", "RdYlGn").
    bw_cmap : str
        Colormap to use in BW mode (default "Greys" — linear light→dark).
        Use "Greys_r" for dark→light if that better matches the semantics.

    In BW mode, returns a truncated Greys colormap (light grey → black)
    so the minimum value is distinguishable from a white background.

    Usage: cmap = get_cmap("RdYlGn")
    """
    if not BW_MODE:
        return colour_cmap
    if bw_cmap == "Greys":
        import matplotlib.pyplot as plt
        from matplotlib.colors import LinearSegmentedColormap
        base = plt.cm.Greys
        # Truncate: start from 5% grey (near-white but distinguishable) to 100% black
        colours = base(_import_numpy().linspace(0.05, 1.0, 256))
        return LinearSegmentedColormap.from_list("Greys_trunc", colours)
    return bw_cmap


def _import_numpy():
    """Lazy numpy import for get_cmap."""
    import numpy as np
    return np


# ── Observation-state classification (Script 01 / coverage figure) ────────────
# Field comments in the raw .ods records sheet encode WHY a monthly reading is
# absent or special. utils.comment_states.classify_comment() maps each comment
# to one of these states using the keyword lists below, tested in priority order
# (first match wins). Keep vocabulary here, never in the parser. Added 2026-06-15.
OBSERVATION_STATE_RULES = [
    ("flooded",      ["flood", "over wel", "welly height",
                      "water surface across", "site flooded"]),
    ("not_found",    ["not found", "not located", "lost", "locate"]),
    ("inaccessible", ["buried", "blocked", "ant", "dug up",
                      "access to measuring point"]),
    ("dry",          ["dry", "damp"]),
]

# CEH24/CEH34 level-surface flood estimates name the partner well rather than
# using a flood keyword (e.g. "infered from CEH 24 level 0.12m lower"). A comment
# referencing this paired level is treated as flooded.
OBSERVATION_FLOOD_LEVEL_HINTS = ["ceh 24", "ceh24"]

# Months treated as the dry season for INFERRED dry. A within-record blank with
# no comment in these months -- or any blank inside a missing-run that contains
# at least one recorded-dry month -- is marked dry_inferred.
DRY_SEASON_MONTHS = (7, 8, 9, 10)


# ── The four winters ──────────────────────────────────────────────────────────
#
# Seven scripts each carried a local called `WINTER_MONTHS`, and between them
# they held FOUR different sets of months. None was wrong. Each is the right
# window for the question its script asks, and the shared name is what made them
# look interchangeable — a reader who checked one and moved on would have been
# misled about the other six.
#
# So these are named for WHAT THE WINDOW IS FOR, never for the season. A constant
# called WINTER_MONTHS in config.py would have re-created the defect at a wider
# scope, and would have invited the tidy-up that merges two of them. **Merging
# any two of these is a methodological change, not housekeeping**: two are fixed
# by parties outside this project, and a third is defined by the exclusion that
# makes its metric work. See D-100.
#
# Seasonal-year convention, recorded here because it is otherwise only in a
# reader's head: Martin's seasonal year runs Spring, Summer, Autumn, Winter, so
# winter CLOSES the year rather than opening it. That convention is what makes
# Script 40's `winter2019_20` tag denote December 2019 to February 2020. It sits
# alongside, and does not replace, MSL_HYDRO_YEAR_START_MONTH (the van
# Willegen MSL hydrological year, D-207) and 00_climate_summary.py's October-start
# hydrological year used for the winter-maximum extraction. Three year
# conventions coexist in this project on purpose; each is stated where it is used.

# Recharge and flood season, Oct-Mar. The wet half-year: the window over which
# the water table refills and over which Curreli's SD15b_WINTER / SD16_WINTER
# flooding limits are evaluated. Rationale is 00_climate_summary.py's, moved here
# with the constant rather than reworded — the winter maximum is taken over these
# months, grouped into an October-start hydrological year, because a slack that
# floods does so somewhere in the refill half-year and not reliably inside DJF.
# Six months, and its complement (Apr-Sep) is the drought/recession half-year.
WINTER_RECHARGE_MONTHS       = (10, 11, 12, 1, 2, 3)   # Oct-Mar

# Wet-season climate, Nov-Mar. THIS WINDOW IS NOT OURS TO CHANGE. The UKCP18
# seasonal multipliers in this file — UKCP18_DRY_P_WINTER, UKCP18_WET_PET_WINTER
# and the rest — are published against these months, so redefining the window
# without re-deriving the multipliers would silently apply a correction to a
# season it was not measured for. Also the window over which Script 17 treats PET
# as negligible for the water-table-fluctuation method, which is a physical claim
# about these five months and not about October.
WINTER_WET_CLIMATE_MONTHS    = (11, 12, 1, 2, 3)       # Nov-Mar — UKCP18

# Hydrograph recession, Nov-Feb. The narrowest of the four, and deliberately so:
# March is excluded as transitional. The metric measures a consistent recession
# limb, and a month in which recharge and recession alternate between years adds
# variance without adding signal. The exclusion IS the metric — widening this
# window to match either of the two above would change what Script 16 reports.
WINTER_RECESSION_MONTHS      = (11, 12, 1, 2)          # Nov-Feb

# Script 16's per-well recession ratio (D-362, J-40, 2026-12-03): a well gets a ratio only with at least this many
# FALLING months in winter (WINTER_RECESSION_MONTHS) AND in summer (SUMMER_MINIMUM_MONTHS). Fixed before the first
# run (survey §7, Martin: "yes, 8 months is fine"); the cluster centroids rest on 13-22 winter and 42-46 summer.
REC_PER_WELL_MIN_FALLS       = 8

# The two forest well sets Paper M names by location instead of by cluster (D-362 (3); Martin, 2026-12-02: "yes, name
# it as a well set"). Fixed lists, so their summaries do not move when the partition does: the main forest is the
# nine wells of C4 and the coastal forest the five cluster-level wells of C3f (former C5) as the published Paper M
# medians were computed (J-40 survey §5, §9). utils/well_sets.py summarises over them, and over land cover.
WELLSET_MAIN_FOREST          = ("nw10", "ceh2", "ceh13", "ceh14", "ceh20", "ceh30", "ceh32", "ceh33", "ceh34")
WELLSET_COASTAL_FOREST       = ("nw9", "ceh16", "ceh17", "ceh19", "ceh31")
# D-393 (amends D-362 (3); Martin, 2026-12-29: "NW11 is on the border, but it's still within the main forest. I don't
# agree with it being left out."): the main forest is ten wells. Script 48g and the open-set figures read this one;
# WELLSET_MAIN_FOREST above is what Paper M v1_178's numbers and figures were computed on, and is retired, with its
# readers moved here, when the redraft enters the document.
WELLSET_MAIN_FOREST_10       = ("nw10", "nw11") + WELLSET_MAIN_FOREST[1:]
# 2026-12-31 (SQ-38): the wells put in for the December 2017 felling, in or beside its block; outside the reference network (Script 01).
FELLED_BLOCK_WELLS           = ("fe1", "fe2", "fe3", "fe4", "lis1")
FELLED_BLOCK_SPLIT           = "2022-01-01"   # Script 48s: the comparison window in two halves of four years
# 2026-12-31 (SQ-39, SQ-40): the plans' settings for Scripts 48t and 48u, written before either was run.
FORECAST_2026_MIN_MONTHS     = 6              # months read, of those the weather is published for, before a well is scored
FORECAST_2026_FLOOR_MARGIN_M = 0.03           # mark 3 of SQ-39
LEARNT_HALF_LIVES_MO         = (1, 2, 4, 8, 16, 32)
LEARNT_PENALTIES             = (3.0, 10.0, 30.0, 100.0, 300.0)
LEARNT_TREES                 = 200
LEARNT_LEAF                  = 5              # readings, the fewest in a leaf
LEARNT_GAIN                  = 0.10           # mark 1 of SQ-40: how much smaller the RMSE must be
LEARNT_SHARE                 = 2.0 / 3.0      # mark 1: and at what share of the wells
LEARNT_RANWELL_MARGIN        = 0.02           # mark 2

# Script 48v (SQ-41, 2027-01-01): the moving level at the wells with a forest link, 1989-96
FOREST_LEVEL_UNDER_TREES     = ("nw11", "wmc3")      # under trees in 1989-96: they carry the marks
FOREST_LEVEL_BESIDE          = ("nw13", "nw9")       # open then, beside the forest or under trees now: reported
FOREST_LEVEL_FITTED_EARLY    = ("wmc3",)             # fitted on 2010-17, before the felling
FOREST_LEVEL_START_YEARS     = (1989, 1990)
FOREST_LEVEL_DRY_YEARS       = (1992, 1994)
FOREST_LEVEL_CUT             = 0.5                   # mark 1: the share of the build-up that must go

# Script 48w (SQ-42): the span searched for the wettest and driest five years, Ranwell's first readings to the CCW survey's last
WEATHER_LEVEL_SPAN           = (1951, 1996)
# Script 48g (forest section of Paper M). The stands by what stood or was planted there (Natural Resources Wales 2024,
# Forest Resource Plan Map 2; NW10's block broadleaf, Martin 2026-12-29).
# The figures Paper M keeps as they are but for the model's name (utils/render_utils.render_figure saves each a second
# time, as <stem>_balance.png); the ones redrawn on other wells are the _open43 and _forest files of Scripts 08, 48, 50a, 50b.
PAPER_M_RENAMED_FIGURES      = ("48_12_water_budget.png", "48_13_open_dune_mean_1930.png", "39_04_hindcast.png",
                                "44_07c_hindcast_paper.png", "47_06b_free_run_vs_wells_paper.png", "50_55_decision_tree_wells.png",
                                "51_10_gap_fill_nearest.png", "51_11_gap_fill_example.png")
FOREST_STANDS                = {"replanted_2002": ("ceh30", "ceh32", "ceh33"),
                                "older_pine": ("ceh2", "ceh13", "ceh14", "ceh20", "ceh34"),
                                "broadleaf": ("nw10",), "nw11": ("nw11",)}
FOREST_FLOOR_DEPTHS_M        = (1.7, 2.6, 3.7)          # fixed floors set beside the balance level
FOREST_LENGTHS               = ("60", "80", "full")     # months fitted before the 2018 split (Script 50a's forecast)
# SQ-19: the level before and after the 1993 felling, against the mean of four open wells farther off
FOREST_FELL_WELLS            = ("nw10", "nw11", "nw9", "wmc3", "nw13")
FOREST_FELL_REFERENCE        = ("nw3", "nw4", "nw5", "nw6")
FOREST_FELL_CONTROL          = "nw8"                    # farther off, read in all three periods; beside the rule
FOREST_FELL_AFTER            = "1993-07"                # the first month counted as after the felling
FOREST_MODERN_SPAN           = ("2010-01", "2017-11")   # before the December 2017 clearfell

# The figure well (D-391; Martin, 2026-12-28, coordinator card rv22-02: "Fix CEH18"). Script 48's split_free_run()
# (48_07) draws, for each of its well sets, the well whose forward fitted-floor split NSE lies nearest the set's median;
# the open-dune one is also the well Paper M's Figures 4 and 5 plot (48_12, 48_13; wbfig_well, mean1930_well) and
# Figure 1 draws in bold. In the open dune that rule has no single answer: the set has 50 wells, so its median
# (0.786121 on the run of 2026-12-28) is the mean of the middle two, CEH18 (NSE 0.785520) and D8 (NSE 0.786722), and
# both lie the same distance from it (equal to ~1e-16); the next well out is 0.0019 further. Until 1.49.0 Script 48
# broke the tie with argsort on the last bits of the sums, so a change in summation order could swap the figure well
# and move every Figure 4 and 5 field. Martin's decision: CEH18, the well the published figures already plot.
# A set listed here takes this well, and Script 48 reads it rather than recompute the tie; Script 48 warns if the
# well is no longer one of those nearest the median (within FIGURE_WELL_TIE_TOL), and tools/fig_well_lint.py fails
# check_all if wbfig_well is not this well. Change it only by a new decision.
FIGURE_WELL_FIXED            = {"open_dune": "ceh18"}
FIGURE_WELL_TIE_TOL          = 1e-9    # NSE units: a distance from the median this close to the nearest is a tie

# Meteorological winter, DJF. The standard climatological season, used where the
# quantity being compared is a season-mean in the ordinary sense and pairs with a
# JJA summer. External convention, like the UKCP18 window, but a universal one.
WINTER_METEOROLOGICAL_MONTHS = (12, 1, 2)              # DJF

# ── The four summers ─────────────────────────────────────────────────────────
# Batch two of the same migration, and the mirror image of the winters above:
# four windows named for the QUESTION each answers, not for the season, because
# "summer" alone does not say which of them is meant. Each is paired with a
# winter, and the pairing is the check on both.

# Summer-minimum window, Jun-Sep. The window in which the annual MINIMUM head is
# sought — the driest four months, when a slack that dries does so. This is the
# most duplicated definition in the pipeline: it was written out separately in
# SEVEN places (Scripts 02, 10a, 16, 21, 29 and the clearfell and scraping
# helper modules) and nobody ever disagreed about it, because unlike winter it
# had no contested name to argue over. Silent agreement across seven copies is
# not the same as one definition, which is why it is here.
SUMMER_MINIMUM_MONTHS        = (6, 7, 8, 9)           # Jun-Sep

# The months a free-running hindcast is SEEDED from, and deliberately NOT
# SUMMER_MINIMUM_MONTHS. Phase 27 restarts Mode R, and seeds Mode C, from each
# well's AUGUST-SEPTEMBER minimum (warren_flood_prep: "R restarts each October
# from that year's OBSERVED August-September well minimum"), which is the driest
# fortnight of the year and the point the recharge season starts from. The
# Jun-Sep window above is a different quantity - the summer minimum as the
# reports define it - and is shared by seven scripts. Seeding from it would sit
# the century run lower than phase 27's and make the one check Script 45 is
# verified by (its Mode C against W94_27_from1930_hindcast_monthly.csv) a
# comparison of two different constructions rather than a test. Martin,
# 2026-09-17: keep them separate.
HINDCAST_SEED_MONTHS         = (8, 9)                 # Aug-Sep

# ── The century hindcast film (Script 45, T-39, D-178) ───────────────────────
# The first years of a free run are the model settling from its seed and are
# flagged rather than trimmed, so the CSV carries the whole record and the reader
# decides. Two years is what the plain-English guide already tells the viewer to
# ignore.
HINDCAST_SPIN_UP_YEARS       = 2

# The open-dune warren the film runs (T-129, D-289). One Model A rule, fitted at
# the project datum to the centroid of every member well of these clusters, and
# run once: the film shows the warren, and the forest wells sit under the canopy
# the maps leave out. Script 03 writes the fit (OUT_03_WARREN); Script 47 reads it.
FILM_WARREN_CLUSTERS         = (1, 2, 3)              # Lake Edge, Dune, Western Residual

# The film's "wet decade" sentence is bound to a number (T-129). Winter open water,
# averaged per decade over these months with the spin-up excluded, the named decade
# set against the median of the other decades' means.
FILM_DECADE_MONTHS           = (12, 1, 2, 3)          # Dec-Mar
FILM_WET_DECADE              = 1960

# The quantile map that calibrates the free run to the well period. A month
# counts as observed only with at least QMAP_MIN_WELLS wells read, and the map is
# refused altogether below QMAP_MIN_MONTHS such months — a map fitted on a short
# record would carry its own sampling into the whole century. Beyond either end
# of the fitted range the map continues on the outer QMAP_TAIL_FRACTION of the
# distribution's own slope rather than flattening, because the months the film
# exists for are precisely the ones outside it.
QMAP_MIN_WELLS               = 20
QMAP_MIN_MONTHS              = 60
QMAP_TAIL_FRACTION           = 0.10

# The render. WORDS_PER_MINUTE times a slide's word count sets how long it holds,
# so the guide slides time themselves and stay right when the words change.
FILM_FPS                     = 12
FILM_FRAMES_PER_MONTH        = 3      # 1.8.0: a month is this many frames, so a year is FPM*12/FPS s (3 s)
FILM_WORDS_PER_MINUTE        = 250.0
FILM_SLIDE_LEAD_S            = 1.5
FILM_QUALITY_PRESENTATION    = 6      # imageio/x264: the cut that goes into git
FILM_QUALITY_FULL            = 8      # the bare cut, gitignored
FILM_FIGURE_VIEW_S           = 9.0    # a figure slide holds this long beyond its reading time
FILM_INDEX_VIEW_S            = 4.0    # the title/index slide holds this long beyond its reading time
FILM_THUMB_N                 = 4      # true-colour thumbnails on the calibration slides
FILM_THUMB_CLEAR_MIN_PCT     = 99.0   # share of the warren clear for a scene to be shown

# The presentation cut's sound track (Martin, 2026-09-25: "a slow ambient sound during
# the text and figure slides and a tone which increases with the flooding depth and
# water depth"). Ambient under the slides; over the monthly frames a tone whose pitch
# follows the calibrated water table across the hydrograph's own axis, a second voice
# whose loudness follows the flooded area, and a tremolo on the months beyond the
# record. Pure synthesis — no sampled audio, nothing to license.
FILM_AUDIO_RATE_HZ           = 44100
FILM_AUDIO_FADE_S            = 1.5    # crossfade between the ambient bed and the tone
FILM_AMBIENT_ROOT_HZ         = 110.0  # A2: the pad is a soft A-major-add-9 chord on it
FILM_AMBIENT_GAIN            = 0.20
FILM_TONE_F_LOW_HZ           = 55.0   # pitch at the bottom of the hydrograph axis (A1)
FILM_TONE_F_HIGH_HZ          = 440.0  # pitch at the top of the hydrograph axis
FILM_TONE_GAIN               = 0.07
FILM_TONE_HARMONIC_GAIN      = 0.45   # 2nd harmonic, relative: keeps the dry end audible on small speakers
FILM_FLOOD_VOICE_GAIN        = 0.05   # the flooded-area voice at the record's largest area
FILM_TREMOLO_HZ              = 5.0    # beyond-the-record months
FILM_TREMOLO_DEPTH           = 0.45
FILM_AUDIO_BITRATE           = "96k"     # 1.80.0: 160k -> 96k; the track is synthesised tones and pads, and the audio was two thirds of the mp4

# Script 47 1.3.0 (Martin, 2026-09-25): "a short title page, and a clip from 2015-2026
# shortly after, then the full presentation with the new sound track"; the old track kept
# as a switchable option.
FILM_SOUND_TRACK             = "warren"   # "warren" (1.3.0) or "classic" (the 1.1.0 tone + flood voice)
FILM_OPEN_TITLE_S            = 7.0        # the short opening title page
FILM_OPEN_CLIP_START         = "2015-01"  # the opening clip runs from here to the last month
FILM_LANGS                   = ("en", "cy", "pl")   # 1.104.0: the languages the film is rendered in (en first: the reference wording)
# FILM_OPEN_CLIP_LABEL retired 1.104.0: the clip label is the film text table's "open_clip_label"
# The Warren track. The pad (FILM_AMBIENT_*, data-driven since 1.7.0) runs throughout; the
# flood tone (1.5.0) rises with the water table; a held chord voice sounds above each line
# drawn on the hydrograph; the winter breath (1.5.0) keeps time. (The January note of 1.3.0
# was removed in 1.7.0: it marked the same beat as the breath.)
FILM_PAD_RATIOS              = (1.0, 1.5, 2.0, 2.5, 4.5)   # root, fifth, octave, tenth, ninth above the octave
FILM_PAD_DRIVER_PCT          = (2, 98)    # a driver (rain, evaporation) is scaled between these record percentiles
FILM_PAD_REST                = 0.75       # a voice's loudness under the slides, and the root and fifth always
FILM_PAD_SPREAD              = 0.12       # the pad's fixed stereo spread per voice (no drift)
FILM_CHORD_SEMITONES         = (19, 24, 28)   # above the pad root: E4 wet floor, A4 open water, C#5 2021
FILM_CHORD_RELEASE_S         = 0.35
FILM_MIX_PAD                 = 0.55
FILM_MIX_CHORD               = 0.24       # 1.5.0: 0.16 -> 0.24, the held voice was masked by the flood tone
# Script 47 1.4.0 (Martin, 2026-09-26). Text colours keyed to the map, and the stereo place
# of the wetting voice, which follows the east-west centre of the wetted cells (where the
# water is) — the surf's until 1.5.0, the flood tone's since.
FILM_COL_FLOOR_TEXT          = "#8a6a00"  # the wet-floor yellow darkened to read as text on white
FILM_COL_TITLE               = "#0b4f66"  # slide titles: the open-water blue, darkened
FILM_WASH_PAN_WIDTH          = 0.8        # the wetting voice's stereo swing, -1 west .. +1 east
# Script 47 1.5.0 (spec NRG_spec_script47_v1_5_2026-09-29, Martin's rulings by ear). The
# FLOOD TONE replaces the surf: a sustained A3-C#4-E4 triad whose loudness is LINEAR in the
# calibrated water table, silent at FILM_FLOOD_TONE_LEVEL_LO_M and full at the top of the fitted
# record; above the wet-floor arrival line (the hydrograph's yellow line) a fourth voice, the
# minor seventh, fades in linearly to full at the record top, so the chord becomes a dominant
# seventh as the warren floods. The WINTER BREATH keeps time: one soft note through the winter
# half of each film year, silence through the summer — a year is one second at FILM_FPS.
FILM_FLOOD_TONE_LEVEL_LO_M   = -1.5       # the tone is silent here (a hair under the record's driest month)
FILM_FLOOD_TONE_SEMITONES    = (12, 16, 19)   # above the pad root: A3 C#4 E4
FILM_FLOOD_TONE_SEVENTH_SEMITONES = 22    # G4, the minor seventh, above the yellow line
FILM_MIX_FLOOD_TONE          = 0.35
FILM_BREATH_SEMITONES        = 16         # C#4, the major third
FILM_BREATH_MONTHS           = (11, 12, 1, 2, 3, 4)   # the winter half: the note sounds through these
FILM_BREATH_EDGE_S           = 0.12       # breathed in and out over this
FILM_MIX_BREATH              = 0.13
# Script 47 1.6.0 (spec NRG_spec_script47_v1_6_2026-09-29, Martin: treatment B, "the museum
# label"). The slides: a flat sand ground, serif titles, a blue bar, a measured text column, a
# running footer with the slide count, and the century's water table drawn faintly along the
# foot. The title slide alone carries a photograph, the film's own Sentinel scene of the warren.
# The monthly frames share the ground, so the cut from the slides into the film is seamless.
FILM_SLIDE_BG                = "#f4efe5"  # the sand ground: slides AND frames
FILM_TITLE_FAMILY            = "DejaVu Serif"   # slide titles; matplotlib ships it beside DejaVu Sans
FILM_COL_BAR                 = "#1f6f8b"  # the bar down the left of a slide's title-and-text block
FILM_MARGIN                  = 0.0625     # the slides' left margin, frame fraction (80 px at 1280)
FILM_TEXT_MEASURE            = 0.69       # a text slide's column, frame fraction (880 px at 1280)
FILM_FOOTER_PT               = 11.0       # the running footer and the slide count
FILM_TRACE_SMOOTH_MONTHS     = 12         # the century trace at the foot: centred rolling mean
FILM_COL_TRACE_LINE          = "#cfc4ad"
FILM_COL_TRACE_FILL          = "#ece5d5"
FILM_TITLE_PHOTO_FRAC        = 0.40       # the title slide's photo panel, frame fraction of the width
FILM_TITLE_PHOTO_FEATHER     = 0.07       # its left edge feathered into the ground over this fraction

# ── The Sentinel wet-area model (Scripts 45 & 46, T-40, D-178) ───────────────
# The two-class wet-area model, promoted from the tools/ lane into the pipeline
# (T-40). These constants define the model's classes, the analysis grid and the
# public feed's contract. They are shared by Step 45 (the fit and the SSM drive),
# Step 46 (the feed) and tools/sentinel_wet_floor.py (which regenerates the
# committed inputs from the Copernicus scenes), so they live here once rather
# than being defined in each of the three.
WET_AREA_GRID = dict(left=239770, bottom=362090, right=244360, top=364940, res=10)  # OSGB, 10 m
# Script 47c (2026-12-31): the wettest and driest water tables on LiDAR heights, on WET_AREA_GRID.
DEPTH_WATER_LOO_WORSE_M = 1.0   # a well is left out when its LiDAR-based level misses its neighbours by this much more than its surveyed level does
DEPTH_WATER_REACH_M    = 300    # farther than this from any well used, the maps are drawn pale and no share is counted
DEPTH_WATER_MIN_DEM_M  = 2.5    # ground lower than this (the beach) is not counted
DEPTH_WATER_BREAKS_M   = (0.0, 0.5, 1.0, 2.0, 3.0, 5.0, 10.0)   # the map's depth classes
# Script 47d (2026-12-31, SQ-35): the depth map against the Sentinel wet cells. The marks were fixed before the run.
DEPTH_WATER_BLOCK_M    = 250    # squares drawn whole for the intervals
DEPTH_WATER_DRAWS      = 1000
DEPTH_WATER_SEED       = 35
DEPTH_WATER_AUC_MIN    = 0.70   # (A)
DEPTH_WATER_AUC_LO_MIN = 0.60   # (A), the lower bound
DEPTH_WATER_RHO_MIN    = 0.30   # (C)
# Script 47d, the check made after the test: the flood outlines vetted by Martin on the 24 March 2021 imagery (D-169).
FLOOD_OUTLINE_MONTH    = "2021-03-01"   # the month of the image, as a bucket
FLOOD_OUTLINE_SHARE    = 0.5    # a cell is wet on the photograph when this share of it lies inside the outlines
FLOOD_OUTLINE_FINE     = 5      # each 10 m cell is read on this many by this many points
FLOOD_OUTLINE_DRAW_M2  = 100    # smaller bodies count but are not drawn
NIR_BLACK_RATIO  = 0.50   # B8 <= this x the scene's clear-floor median = open water
NIR_DARK_RATIO   = 0.80   # B8 <= this (and above BLACK) = wet floor
CELL_MIN_SCENES  = 10     # a cell seen in fewer scenes gets no switching level

# T-78 (D-210): tools/sentinel_wet_floor.py --forest, a DIAGNOSTIC (no pipeline step reads it): the wet-area
# rule on the forest polygons. It showed that any canopy reads dark at every level, so the classification is not
# extended into the forest (Martin, 2026-09-29). Closed pine is never scored; rides are counted, not classified.
WET_AREA_CLEARFELL_PLACEMARK = "Felling experiment"   # Features.kml: the 2017 clearfell
# The plantation's managed area (report7: "the northern 700 hectares are managed plantation",
# Stratford et al. 2007) - the denominator of "about 0.6 % of the plantation" for the clearfell
# polygon; Script 41 emits clearfell_share_of_plantation_pct against it (T-96, 1.81.0). A literature value.
PLANTATION_AREA_HA           = 700.0
WET_AREA_FOREST_PLACEMARK    = "Forest"               # Features.kml: the plantation outline
WET_AREA_RIDE_LINES          = ("path3", "path4")     # Features.kml: the ride/road lines through the forest
WET_AREA_FOREST_OPEN_FROM    = "2018-01-01"           # the clearfell is open from December 2017: scenes from here
WET_AREA_EDGE_M              = 50.0                   # m; the forest-edge band inside the Forest boundary
WET_AREA_RIDE_BUFFER_M       = 5.0                    # m; half-width of a ride
# The phase-29 floor rule (tools/warren_flood_prep.py), shared here so --forest and phase 29 use one copy:
WET_AREA_FLOOR_RELIEF_M      = 1.5                    # m; a cell within this of the lowest ground ...
WET_AREA_FLOOR_RADIUS_M      = 30.0                   # ... within this radius is slack floor
WET_AREA_FLOOR_SLOPE_MAX_DEG = 8.0                    # and not a dune face
WET_AREA_CLASSES = ("open_water", "wet_floor", "dark_total")

# Sentinel-1 (T-94; tools/sentinel1_wet_floor.py, a diagnostic tool, not a step).
# Radiometrically terrain-corrected gamma-nought backscatter from the Planetary
# Computer archive, read on WET_AREA_GRID. Classes are calibrated against the S2
# classes of the committed series on coincident scenes (Martin, 2026-09-29: "s2
# classes alone"); the vetted extents are the meaning check, never the fit.
S1_STAC_URL       = "https://planetarycomputer.microsoft.com/api/stac/v1"
S1_COLLECTION     = "sentinel-1-rtc"
S1_SINCE          = "2015-01-01"   # first scene admitted (S1A alone until 2016-09)
S1_ORBIT          = 52             # relative orbit cached and scored first (descending, the best-covered
#                                    over the site on the 2026-09-29 listing; --list reports all four)
S1_SPECKLE_WINDOW = 3              # median filter, grid cells, before classification (odd)
S1_MATCH_DAYS     = 3              # an S1 scene within this many days of an S2 scene is its pair
S1_DB_FLOOR       = -35.0          # dB assigned to zero / negative gamma0 (nodata in the swath)
S1_CELL_MIN_SCENES = CELL_MIN_SCENES   # switching levels need this many scenes, as S2

# The public feed, living/wet_area_model.json.
WET_AREA_FEED_SCHEMA = "nw-wet-area-1"
WET_AREA_CELL_NEVER  = 32767   # int16 sentinel: never in the class, or not on the floor.
#   NOT -1, which the D-178 spec first proposed: -1 cm is a LEGAL switching level
#   (-0.01 m) and the fitted range runs -0.80 to +0.03 m, so -1 collides with data.
WET_AREA_LEVEL_DEFINITION = ("median of the monthly dipwell readings across the recorded "
                             "network (01_wells_all + D-166 months), m, 0 at ground")

# Drought and recession season, Apr-Sep. The COMPLEMENT of
# WINTER_RECHARGE_MONTHS: the two partition the year, six months each, and
# changing either without the other would leave months belonging to both seasons
# or to neither. The dry half-year over which the water table draws down.
SUMMER_DROUGHT_MONTHS        = (4, 5, 6, 7, 8, 9)     # Apr-Sep

# Climate-trajectory horizons (Script 14). OBS_END is the last COMPLETE
# observational year for the annual summer-minimum / winter-maximum fits — a
# different quantity from REFERENCE_CUTOFF_DATE, which is the last observed
# month; 2026 has only Jan–Feb and is excluded from the annual fits. Bump it once
# 2026 has its full Jun–Sep and Oct–Mar. PROJ_END is where the OLS trend lines
# and their confidence cones stop (Martin 2026-09-24: 2035, not 2045; the render
# is a labelled projection, not a quoted extrapolation). YEAR_MIN is the left
# edge of the time axes.
TRAJECTORY_OBS_END           = 2025
TRAJECTORY_PROJ_END          = 2035
TRAJECTORY_YEAR_MIN          = 2000

# Per-well recession constants (D-192). A recession slower than the comparison
# window cannot be seen in the window — on the 100 months none of the nine C4
# wells identifies a response time, on the full record six do (Script 48) — so
# t½ = ln(2)/β₃, 1/β₃ and the storage–drainage index τ are reported at each
# well on its FULL record ("full_record": Script 03's 03_19 table, fitted with
# window=None). Quantities that compare or rank wells — the coefficient atlas,
# the SSM-vs-TLM benchmark, the per-well coefficient tables — stay on the
# comparison window (D-002). "comparison_window" reads 03_master_data instead.
PER_WELL_RECESSION_BASIS     = "full_record"

# Broadleaf-conversion scenario: β₂ by calendar month as a multiple of the pine
# β₂ (Script 21). Leaf-off winter below pine (a deciduous canopy transpires
# little), full leaf above it (comparable transpiration, no winter interception
# saving). Jan..Dec. Moved from Script 21 literals on 2026-09-24, values unchanged;
# the seasonality is why the scenario is quoted as a winter / summer / annual
# triplet rather than one number (Conclusion 7).
BROADLEAF_B2_MONTHLY_MULT    = (0.85, 0.85, 0.88, 0.92, 0.98, 1.08,
                                1.12, 1.15, 1.10, 1.02, 0.92, 0.87)

# Dry-season climate, May-Sep. THIS WINDOW IS NOT OURS TO CHANGE, for the same
# reason as WINTER_WET_CLIMATE_MONTHS: the UKCP18 seasonal multipliers are
# published against these months. It is NOT the complement of the Nov-Mar wet
# window — April and October fall in neither, and are handled explicitly as
# shoulder months by Scripts 19 and 26b, which give them the mean of the two
# seasonal multipliers. That gap is deliberate and the shoulder logic depends on
# it; widening this window to close the gap would double-count April and October.
SUMMER_DRY_CLIMATE_MONTHS    = (5, 6, 7, 8, 9)        # May-Sep — UKCP18

# Meteorological summer, JJA. The standard climatological season, paired with
# WINTER_METEOROLOGICAL_MONTHS wherever the quantity is a season-mean in the
# ordinary sense. External convention, and a universal one.
SUMMER_METEOROLOGICAL_MONTHS = (6, 7, 8)              # JJA

# NOT here, and deliberately: CV_AMPLITUDE_MONTHS (utils/pipeline_params.py) is
# the summer-AMPLITUDE window and shares these months by coincidence of the
# calendar, not because it answers the same question; Script 02's
# AMP_SUMMER_MONTHS belongs with it rather than with SUMMER_MINIMUM_MONTHS. See
# D-100's note for the reasoning and what is owed.

# "dry at X" depths: values above this are centimetres and divided by 100 to give
# metres (e.g. "dry at 110" -> 1.10 m); at or below are already metres.
DRY_DEPTH_CM_THRESHOLD = 10.0


# ── Observation-state figure palette (Script 01 coverage figure) ──────────────
# Kept here (not in the script) alongside CLUSTER_COLOURS, with a BW variant and
# hatches so the coverage figure is greyscale-safe under BW_MODE. Added 2026-06-15.
OBS_STATE_COLOURS = {
    "interpolated":   "#E0529C",
    "dry_recorded":   "#E8A33D",
    "dry_inferred":   "#F6D9A0",
    "flooded":        "#17BECF",   # cyan: the old #2C7FB8 was the C1 cluster blue's near-twin (T-92)
    "not_found":      "#CFCFCF",
    "inaccessible":   "#8A8A8A",
    "not_read":       "#FFFFFF",
    "outside_record": "#FFFFFF",
}
OBS_STATE_COLOURS_BW = {
    "dry_recorded":   "#4a4a4a",
    "dry_inferred":   "#b0b0b0",
    "flooded":        "#000000",
    "not_found":      "#d8d8d8",
    "inaccessible":   "#8a8a8a",
    "not_read":       "#FFFFFF",
    "outside_record": "#FFFFFF",
}
# Hatches always applied to the obstruction states (so they read in colour AND
# greyscale); interpolated cells keep their cluster colour but gain a dot hatch
# so single-month bridges are visible. In BW_MODE, dry/flooded also gain a hatch
# for separation from the cluster greys of measured cells.
OBS_STATE_HATCH    = {"not_found": "////", "inaccessible": "xxxx",
                      "interpolated": ".."}
OBS_STATE_HATCH_BW = {"dry_recorded": "..", "flooded": "\\\\",
                      "not_found": "////", "inaccessible": "xxxx",
                      "interpolated": ".."}


def get_obs_state_colours():
    """Active observation-state palette (respects BW_MODE)."""
    return OBS_STATE_COLOURS_BW if BW_MODE else OBS_STATE_COLOURS


def get_obs_state_hatches():
    """Active observation-state hatch dict (respects BW_MODE)."""
    return OBS_STATE_HATCH_BW if BW_MODE else OBS_STATE_HATCH


# Canonical display start for the data-coverage figure. The lone 13/04/2005
# pre-system reading buckets to March 2005 under the field convention; the
# report's canonical record start is April 2005, so the figure axis starts here
# and that single March 2005 cell is dropped from the display. Added 2026-06-15.
RECORD_START_DISPLAY = "2005-04-01"


# Study-area dipwells that are monitored but excluded from the classified
# network, with the reason each is excluded. Shown as a grey presence-only block
# at the foot of the coverage figure. Off-system points (the NF series on the
# far side of the ridge, the Aberffraw wells, and temporary pool/slack markers)
# are deliberately NOT listed here — they are not part of the Newborough study
# area and do not appear in the figure. Added 2026-06-15 (author-supplied
# reasons).
EXCLUDED_STUDY_AREA_WELLS = {
    "d29":  "short record",
    "d29b": "short record",
    "d31":  "short record",
    "d33":  "short record",
    "d34":  "short record",
    "d39":  "short record",
    "d45":  "short record",
    "l4":   "short record",
    "t29":  "short record",
    "pdfs": "short record + tidal influence",
}
# The Llyn Rhos-Ddu lake gauge: a measuring point but not a dipwell and not
# classified. It is the "+1" that makes 88 classified dipwells into 89 measuring
# points. Shown in the grey block beneath the excluded dipwells.
LAKE_GAUGE_REASON = "lake gauge — non-network measuring point"

# MSL5-specific exclusions. Wells whose SSM drainage coefficient is near-zero or
# negative (ridge-flank forest wells) carry strong within-window autocorrelation
# over the 5-year MSL window, making their MSL5 change values and IDW-map
# contribution unreliable. Excluded from the MSL5 ANALYSIS ONLY (Script 26:
# Method A cluster trajectory, latest-per-well, IDW map); they remain valid for
# every other analysis (clustering, levels, BACI). Rows are retained, flagged,
# in 26_msl_5yr_per_well.csv. Mirrors the Script 18 beta_3 <= 0 exclusion. Keys
# lowercase to match the normalised well column. Added 2026-06-25.
# The window-end at which Script 26 reports the wet-year MSL5 step per cluster (report9 §4.8.2,
# "the 2023 to 2024 step"): named here rather than borrowed from ENVELOPE_RECENT_WET_YEARS (T-96, 1.81.0).
MSL5_WET_STEP_WINDOW_END = 2024
MSL5_EXCLUDED_WELLS = {
    "ceh13": "near-zero SSM beta_3 - MSL5 unreliable over the 5yr window",
    "ceh14": "negative SSM beta_3 (SSM failure) - MSL5 unreliable over the 5yr window",
}


# === Differential-movement (Script 32) & envelope (Script 33) analyses ===
# Standalone figures: Fig 59 (secular differential drift) and Fig 60 (climate-swing
# amplification + drought-floor surface). Spring season uses MSL_SPRING_MONTHS.
# Spec-locked 2026-06-26; see CHANGELOG deltas for scripts 32 and 33.
# Wells excluded from the MAPPED differential trends (D-148, W144). This is a
# SEPARATE exclusion from MSL5_EXCLUDED_WELLS and must not be written as a
# reference to it: D-146 scopes that set to the MSL5 analysis and names its reuse
# as a blacklist elsewhere as the misuse it exists to prevent. The membership
# coincides; the reason is stated here on its own footing.
#
# The reason: this figure ranks wells by how fast their spring level is moving
# RELATIVE to the site, and CEH13 and CEH14 have a near-zero and a negative SSM
# drainage coefficient respectively. A well that barely drains cannot take up or
# shed a differential head the way the rest of the network does, so its trend is
# not measuring the same physical quantity the map is contouring — it is a well
# out of hydraulic communication with the recession geometry the figure is about.
# That disqualifies them from the map whether or not the metric itself uses the
# SSM, which is where the withdrawn 2026-06-27 blanket-include went wrong: it
# argued from how the METRIC is computed (observational, no SSM) when the
# question is whether the WELL belongs in the comparison.
#
# Scope: applied in per_well_trends() only. Both wells REMAIN in the site-mean
# reference panel, which is a mean of raw spring levels — a quantity their
# drainage coefficients say nothing against — so no other well's anomaly moves.
DIFF_EXCLUDED_WELLS = ("ceh13", "ceh14")

DIFF_PANEL_MIN_FRACTION = 13.0 / 15.0       # site-mean reference-panel coverage threshold
DIFF_PER_WELL_MIN_YEARS = 8                 # min spring-years for a per-well trend
DIFF_PERIODS = {"2011_2025": (2011, 2025), "2005_2025": (2005, 2025)}
DIFF_PRIMARY_PERIOD = "2011_2025"
DIFF_IDW_POWER = 2
DIFF_IDW_GRID_M = 50.0                       # project convention (not 10b's 40 m)
DIFF_IDW_MASK_M = 450.0
DIFF_BOOT_N = 2000
DIFF_BOOT_BLOCK = 3
DIFF_BOOT_SEED = 20260626

# Site-mean trend bases (Script 32). The per-well anomaly map is a SPRING metric
# and is unaffected by this setting; what the bases govern is the site-mean
# trajectory whose trend Script 32 publishes. Two are emitted because prose that
# says "the site mean" is read as the annual level, while the committed figure
# cited in the spatial chapter is the spring one — naming the basis in the CSV is
# what stops the two being quoted interchangeably. None = every month.
DIFF_SITE_MEAN_BASES = {"spring_mam": MSL_SPRING_MONTHS, "annual_all_month": None}
DIFF_SITE_MEAN_CITED_BASIS = "spring_mam"   # the basis downstream scripts read

# Detectability of a site-wide rate. Script 32 reports, alongside each site-mean
# trend, the interannual residual spread about that trend and the smallest slope
# the period could distinguish from zero at these settings. The two-sided test's
# multiplier is derived from these quantiles in the script, not typed here, so
# changing the target power changes the reported figure.
# The settings themselves are NOT Script 32's. Every "what is the smallest
# effect this record could have seen?" calculation in the pipeline uses the same
# two, and the DIFF_ prefix named a script rather than a quantity. Defined once
# here; DIFF_POWER_ALPHA / DIFF_POWER_TARGET remain as aliases so Script 32 is
# untouched and no committed value moves (D-103).
DETECTABILITY_ALPHA = 0.05                   # two-sided significance level
DETECTABILITY_POWER = 0.80                   # target power
DIFF_POWER_ALPHA = DETECTABILITY_ALPHA
DIFF_POWER_TARGET = DETECTABILITY_POWER

# --- Script 09a: the BACI step reported with its own detection floor ---------
# BACI_DETECT_MIN_ERA_MONTHS. A step estimated from less than one annual cycle
# is confounded with season: the pre and post windows would sample different
# months, and the difference between them would carry the seasonal cycle as
# well as the intervention. Twelve months is the smallest window in which that
# cannot happen by construction. It is a real gate, not decoration - the
# shortest window in the current registry is the 27-month CEH21 post-window, so
# it sits at a factor of 2.25 and would fire on a pair added a year after its
# event. A pair failing it is WITHHELD WITH A REASON (D-085), never dropped.
BACI_DETECT_MIN_ERA_MONTHS = 12

# BACI_DETECT_HORIZON_YEARS. Extra years of post-intervention record the floor
# is reported against. Zero is the record as it stands; the rest answer "how
# much longer would this have to run?". Twenty is included because it is where
# the answer stops being about fieldwork: for a pair whose PRE-window is the
# binding constraint the floor barely moves across the whole span, and no
# amount of future monitoring collects more of the past.
BACI_DETECT_HORIZON_YEARS = (0, 2, 5, 10, 20)


# === CCW 1989-96 historic record (standalone Script 39) ===
# The CCW dipwells were 2 m deep and the record holds readings pinned at exactly
# that depth: they are left-censored, not measurements, and are dropped from
# every metric rather than compared against a prediction.
CCW_PIPE_BASE_M = -2.000                     # dipwell base, m below ground
# The annual-range cross-check against Davy et al. (2010), who report the 1989-95 annual
# range of water-table elevation at Newborough (Script 39 1.4.0): per-well calendar-year
# max - min of the reduced CCW series over these years, counting only well-years with
# at least this many monthly readings.
CCW_ANNUAL_RANGE_YEARS      = (1989, 1995)
# Davy et al. (2010) report the 1989-95 annual range as 0.75 m (SD 0.27 m); Script 39 emits
# the difference from ccw_annual_range_mean_m against it (T-96, 1.81.0). A literature value.
CCW_ANNUAL_RANGE_DAVY_2010_M    = 0.75
CCW_ANNUAL_RANGE_DAVY_2010_SD_M = 0.27
CCW_ANNUAL_RANGE_MIN_MONTHS = 10
CCW_MAX_CENSORED_FRACTION = 0.25             # a code censored more often is not admitted
# The two 1 m transcription errors of the CCW record (WMC3 and NW8, 1995-05) are corrected in the raw file
# data/ccw_1989_1996_depths.csv itself, and recorded in data/CCW_1989_1996_PROVENANCE.md (Martin 2026-12-26,
# Paper M v1_137 Q3). CCW_CORRECTED_READINGS, which corrected them on load from 2026-12-20, is retired so that
# the correction is applied once.

# The hindcast applies coefficients fitted 2005-2026 to 1989-96. The site-wide
# beta_1 decline means the historic value was plausibly higher, so the result is
# reported as an envelope over these scalings rather than as a point estimate.
# Unity must be present: it is the fitted value and anchors the headline.
CCW_BETA1_SCALINGS = (1.00, 1.03, 1.06, 1.10)

# Restarts used to demonstrate that the spin-up has forgotten the initial
# condition before the comparison window opens, rather than assuming it.
CCW_H0_PROBE_OFFSETS_M = (-1.0, +1.0)

# --- Full-record hindcast panel (Script 39) ---
# The full-record run drives the same recurrence over the whole committed
# climate record and reports each well as an anomaly against its own modern
# mean, so a well needs enough modern record for that mean to be meaningful.
FULL_HINDCAST_MIN_MODERN_MONTHS = 60

# Rolling window used to render the panel curve. A display choice: the stored
# series is monthly and unsmoothed.
FULL_HINDCAST_SMOOTH_MONTHS = 12

# Bootstrap seeds relocated here from per-script module locals so every fixed
# seed lives in config.py (house rule: shared constants are imported, never
# mirrored). Values are unchanged from their original per-script definitions —
# relocation only, so no committed output moves.
CLUSTER_BOOT_SEED       = 20260424   # Script 02 cluster bootstrap (was module-local)
# Script 02's partition diagnostics, relocated from module locals on 2026-09-21
# so the report's "k = 2 to k = 10", "k in {4, 5, 6, 7}" and "1000 resamples"
# (report8 §3.2.3) are candidates the proof copy can trace. Values unchanged.
CLUSTER_K_SWEEP_MIN     = 2          # the k-sweep evaluated for silhouette, CH and merge distance
CLUSTER_K_SWEEP_MAX     = 10
CLUSTER_BOOT_K_RANGE    = (4, 5, 6, 7)   # candidate k for the well-resampling bootstrap
CLUSTER_BOOT_N          = 1000       # resamples per k (the rebuild handover's value)
# Window of Script 02's cluster-mean hydrographs (02_03 panel b, and the per-well
# spaghetti figure) and of the cluster mean levels emitted from them
# (cluster_mean_level_m in 02_report_numbers.csv). Relocated from Script 02 literals
# on 2026-09-25; values unchanged.
# D-347 (2026-11-26): the first month of every partition and every model fit. 2005-09 is the high stand that ended in
# the 2009 drop; analyses whose subject it is pass start=None to fit_ssm (Script 25's step tests).
RECORD_FIT_START = "2010-01-01"
CLUSTER_HYDRO_WINDOW_START = RECORD_FIT_START       # D-347; was "2006-12-01"
# D-354 (Martin, 2026-11-30: "yes move to the 2010 window"): Script 25's headline coastal fits start here. On the whole
# record the fitted reach is ~900 m, the footprint of the 2009-10 fall; from 2010 it is ~510 m.
COASTAL_FIT_START = RECORD_FIT_START
# Script 26d (D-347 (4) Note, Martin 2026-11-27: "include the numbers, add a pipeline step"): spring level against
# summer minimum from RECORD_FIT_START. A well enters when Script 26 marks both its spring mean (valid) and its summer
# minimum (min_valid) in at least this many hydrological years of the window; per-well OLS slopes, medians over wells.
SPRING_SUMMER_GAP_MIN_YEARS = 14            # of the 16 years 2010-2025 (the exploratory run, 2026-11-27: 47 wells)
SPRING_SUMMER_GAP_LONG_START = 2005         # the long-record block: wells read from 2005, the 2009 step against a trend
SPRING_SUMMER_GAP_LONG_MIN_YEARS = 15       # of the 21 years 2005-2025, the first by 2007
CLUSTER_HYDRO_WINDOW_END   = "2025-12-01"
# Uncertainty of Script 10m's raw WMC3-minus-forest-control era steps (D-200).
# The standard error of each era mean is Newey-West (Bartlett kernel) with this many
# monthly lags, one seasonal cycle; a step's SE combines its two eras in quadrature.
# The placebo slides the break across the record with the real eras' lengths and keeps
# a break only where each window holds at least this share of its months.
BACI_STEP_HAC_LAG_MONTHS   = 12
BACI_PLACEBO_MIN_COVERAGE  = 0.5
SSM_BOOT_SEED           = 20260424   # Script 03 centroid-fit bootstrap. Same VALUE as
                                     # CLUSTER_BOOT_SEED and deliberately a separate
                                     # constant: they seed different resamplings, and
                                     # importing one for the other would couple two
                                     # analyses that have no reason to move together.
                                     # Was module-local in Script 03 until 2026-08-18.

# Month-wise partition stability (Script 02, D-030). The long-standing cluster
# bootstrap resamples WELLS and answers "does the partition depend on which
# wells are in it?" (median 0.938 — it does not). These parameters drive the
# separate question "does it depend on which MONTHS are in it?", which is much
# weaker and was previously unmeasured and unreported.
#
# Months are resampled in contiguous blocks, not independently: an i.i.d. month
# resample destroys the seasonal cycle that dominates these series and would
# return a flatteringly high stability. CLUSTER_MONTH_BLOCK_MONTHS = 12 keeps
# one full cycle intact per block.
CLUSTER_MONTH_BOOT_N      = 1000       # moving-block bootstrap replicates
CLUSTER_MONTH_BLOCK_MONTHS = 12        # block length, months (one seasonal cycle)
CLUSTER_MONTH_SPLIT_N     = 200        # disjoint split-half replicates for the ARI
CLUSTER_MONTH_BOOT_SEED   = 20260816   # fixed seed - month-wise stability

# Both month-wise statistics are published, because they answer different
# questions: median co-assignment asks whether a well keeps its neighbours, the
# split-half ARI asks whether the whole partition reproduces on another period.
# They can diverge sharply, and the direction is diagnostic. Median
# co-assignment is blind to two reference clusters collapsing into one - every
# within-cluster pair still co-assigns - so whole-cluster merging pushes it UP
# while the ARI falls. A gap wider than this between them means the
# co-assignment figure is being carried by merging and must not be read as
# reproducibility. It is an alert threshold on a diagnostic, not a test
# criterion, and nothing downstream branches on it.
CLUSTER_MONTH_DEGENERACY_GAP = 0.25    # median co-assignment minus mean split-half ARI
RESIDUAL_CLIM_BOOT_SEED = 42         # Script 24b residual-climatology bootstrap (was module-local)

# === Absolute climate-removed trend (Script 36) ===
# Method: per-well OLS regression of spring level on spring CWB removes
# climate-attributable variance; secular trend fitted on residual.
# Bootstrap / AR-correction shares DIFF_BOOT_* settings (same estimator).
ACT_PER_WELL_MIN_YEARS  = DIFF_PER_WELL_MIN_YEARS   # min spring-years for a trend
ACT_PERIODS             = {                            # 2005_2025 first = primary
    "2005_2025": (2005, 2025),
    "2011_2025": (2011, 2025),
    # Driver calibration windows for Script 37. Coverage filter legitimately
    # thins short windows; 2015–2017 may survive only CEH36/CEH18/CEH21 +
    # close neighbours.
    "2006_2012": (2006, 2012),   # pre-everything: clean coastal + background signal
    "2015_2017": (2015, 2017),   # scrape window (Apr 2015) — NOT regressed by v3.0.0;
                                 # unidentifiable at 3 points, owned by BACI evidence
    "2017_2025": (2017, 2025),   # legacy clearfell window (Script 37 v2.x Stage 3);
                                 # retained for the committed CSV/changelog trail
    "2018_2025": (2018, 2025),   # NEW 2026-07-06: clearfell-isolated window for
                                 # Script 37 v3.0.0 — starts the year after the
                                 # Dec-2017 clearfell so no pre-clearfell spring
                                 # observation falls inside the endpoint groups
    # NEW 2026-07-06: expanding windows for Script 37 v3.0.0's independent
    # (falsifiable) δ₀(t) trajectory test — coast-only regression re-run on
    # each window; implied δ₀ = s_coast × δ₀_assumed, plotted vs window end.
    "2005_2010": (2005, 2010),
    "2005_2013": (2005, 2013),
    "2005_2016": (2005, 2016),
    "2005_2019": (2005, 2019),
    "2005_2022": (2005, 2022),
}
ACT_PRIMARY_PERIOD      = "2005_2025"               # 2011_2025 is robustness; see R1 fix 2026-07-05
ACT_COVERAGE_FRACTION   = 0.80                      # well must span ≥ 80 % of window
ACT_PRE_WINDOW_CUTOFF   = 2011                      # well must have ≥ 1 spring obs before this year
                                                    # (start of the shorter 2011–2025 window); fixed
                                                    # regardless of which window is being fitted so that
                                                    # short-record wells are excluded from both windows

# Climate-corrected endpoint-difference method (Script 36 → Script 37 v2.1.0).
# The short calibration windows (2006–2012, 2015–2017) are too brief for a
# per-window secular-trend fit — a 2–3-point joint fit overfits and returns
# inter-annual climate noise as spurious huge "trends" (2015–2017 gave a
# +864 mm/yr median). Instead, each well's climate sensitivity b̂ (CWB loading)
# is fit ONCE on a long pre-clearfell window, then the driver-attributable
# change over any calibration window is read as the endpoint difference of the
# climate-corrected series h_corr(t) = h(t) − b̂·CWB(t).
ACT_BHAT_WINDOW         = (2005, 2017)              # pre-clearfell window for fitting b̂ (CWB loading);
                                                    # ends before the Dec-2017 clearfell so b̂ is not
                                                    # contaminated by the post-clearfell mound. Applied
                                                    # to ALL calibration windows (single consistent rule).
ACT_ENDPOINT_FRACTION   = 1.0 / 3.0                 # fraction of window length averaged at each end for
                                                    # the endpoint difference; groups are non-overlapping
                                                    # (2 yr → 1 vs 1, 6 yr → 2 vs 2, 9 yr → 3 vs 3).

# Script 37 v3.1.0 (2026-07-06, ADDENDUM 1) — negative control C1 → C2, and
# excluding sluice-controlled C1 (Lake Edge) from the regression fit. C1 is
# buffered by Llyn Rhos-Ddu, whose level is management-set by a sluice, so
# its dh_corr reflects management rather than natural forcing — it cannot
# validate the climate correction and marginally contaminates the fit. C2
# (Dune) is driver-free and unbiased on this network (see ADDENDUM 1).
# Cluster membership is resolved at runtime via CLUSTER_LABELS — never a
# literal well list.
ACT_NEG_CONTROL_CLUSTER  = "C2"                          # negative-control cluster (reporting only)
ACT_FIT_EXCLUDE_CLUSTERS = ("C1",)                       # dropped from the regression fit
ACT_FIT_EXCLUDE_REASON   = "management-controlled lake level (sluice)"

ENVELOPE_DRY_YEARS = [2011, 2012, 2019]      # antecedent-dry deep springs


# === MSL5 two-window sensitivity (Script 34; §5.7.5 demonstration figure) ===
# Script 34 differences every admissible pair of five-year spring windows to show
# how strongly an absolute "site-mean change" depends on WHICH two windows are
# compared. It is a deliberate cautionary demonstration ("what the wrong pair of
# windows would say"), so ALL admissible pairs are retained — including those whose
# current window contains the freak-wet 2024 spring, which is the point. Window
# length reuses MSL_DEFAULT_WINDOW_YEARS (=5).
#   * MSL5_WINDOW_MIN_PANEL — a pair is admissible only if at least this many wells
#     are common to both windows (held FIXED across the pair, so composition change
#     cannot inflate the difference). 40 also auto-excludes the thin 7-well
#     2005-2009 baseline (every pair touching window-end 2009 has <=7 common wells).
#   * MSL5_WINDOW_ANCHOR — the §4.12 comparison (window-ends), validated against the
#     committed -96.8 mm (n=59) headline.
# Spec-locked 2026-06-27 (all-pairs demonstration); supersedes the wet-2024-excluded
# variant. See CHANGELOG delta for Script 34 v0.3.0.
MSL5_WINDOW_MIN_PANEL = 40
MSL5_WINDOW_ANCHOR    = (2017, 2023)
ENVELOPE_WET_YEARS = [2014, 2016, 2021, 2024]  # antecedent-wet shallow springs (2006 excluded;
#   2016 added 2026-06-27: Oct-Mar antecedent 697 mm = wettest recharge season on record, the
#   mirror of why 2006 is excluded. Recovers CEH8/CEH15 into the panel with proper multi-year
#   wet states. Network-mean swing shifts 752 -> 735 mm; forest/lake anchor unchanged (1.25x/0.59x).)
ENVELOPE_MIN_YEARS_PER_EXTREME = 2           # of N must be present (per extreme side)
# Recent (extended-network) window: a deliberately separate, more recent envelope that the
# 2014-2017-installed wells (CEH40/41/42, FE1/2/3, NW8b) actually observed. Its dry extreme is
# milder than 2011/12, so the recent panel is NOT magnitude-comparable to the canonical panel
# and is captioned as a conservative recent lower bound. Spec-locked 2026-06-27.
ENVELOPE_RECENT_DRY_YEARS = [2019, 2020, 2025]   # driest recent springs all late wells observed
ENVELOPE_RECENT_WET_YEARS = [2021, 2024]         # the two genuinely antecedent-wet recent springs
# Wells admitted to the per-well CSV + shown as a distinct flagged marker, but EXCLUDED from both
# the interpolated surface and the network-mean denominator (single dry-extreme year, n_dry=1).
# Empty: CEH7 was dropped 2026-06-27 (Martin's call) — its single 2011 dry year carried ~160 mm
# noise and it added little beyond an isolated eastern marker. Mechanism retained for future use.
ENVELOPE_FLAGGED_SINGLE_DRY = set()
ENVELOPE_ECO_THRESHOLDS_MM = [-1000.0 * SD15b, -1000.0 * SD16]  # SD15b wet-slack 0.61 m, SD16 dry-slack 0.98 m (Curreli 2013)
ENVELOPE_ECO_THRESHOLD_LABELS = {-1000.0 * SD15b: "SD15b (wet slack)", -1000.0 * SD16: "SD16 (dry slack)"}
# Wells excluded from the Figure 60b dry-year spring-depth SURFACE interpolation only
# (kept as distinctly-marked points). CEH10 was sited (winter 2006) on a raised piece of
# ground BETWEEN slacks; it floods only when the neighbouring slack overtops, so it
# measures the raised inter-slack ground / slack edge, not the slack-floor water table.
# Its genuinely deep dry-year reading therefore must not be interpolated into the
# surrounding slacks (it would smear a false deep zone). Shown as a slack-edge marker.
ENVELOPE_DEPTH_INTERP_EXCLUDE = {"ceh10"}

# === Per-well climate-sensitivity coefficient (Script 35; Paper 1 aquifer characterisation) ===
# A frame-independent per-well amplification coefficient on the SPRING water table
# (MSL_SPRING_MONTHS), co-temporally normalised so wells measured on different extreme-year
# subsets stay comparable, and extended to short/inconsistent-record wells the matched surface
# and the SSM cannot reach. Spec-locked 2026-06-27 (SPEC_script35_per_well_amplification_metric.md).
#   * Pools are antecedent-screened supersets of the canonical + recent extreme sets.
#   * Reference core = wells with FULL dry coverage (all DRY_POOL years) and >=2 wet years; the
#     co-temporal reference swing is this core's mean swing recomputed over each target well's
#     own extreme years.
#   * Tiers by record completeness: A (>=2 dry & >=2 wet), B (>=1 each, not A), C (1 dry & 1 wet).
ENVELOPE_METRIC_DRY_POOL = [2011, 2012, 2019, 2020, 2025]
ENVELOPE_METRIC_WET_POOL = [2014, 2016, 2021, 2024]
ENVELOPE_METRIC_REF_CORE = "full_dry_coverage"   # core = all DRY_POOL years present & >=2 wet
ENVELOPE_METRIC_REF_MIN_WET = 2
ENVELOPE_METRIC_CI = "jackknife_90"              # delete-one-year jackknife; 90% (=1.645 SE)
ENVELOPE_METRIC_CI_Z = 1.645
# Blanket include (2026-06-27): the amplification coefficient is OBSERVATIONAL and does not use
# the SSM, so the SSM-failure exclusion (MSL5_EXCLUDED_WELLS = CEH13/CEH14) does NOT apply to it.
# CEH13/CEH14 have clean, complete spring records and are the two most extreme slow-drainage wells
# (highest amplification) — the SSM failed for them BECAUSE they barely drain, which is the very
# signal the coefficient measures directly. They are therefore included in the amplification
# coefficient + surface; only the lake gauge is excluded. The MSL5 exclusion is retained
# elsewhere (Scripts 20/26) where it is justified. The amp-vs-β CALIBRATION regression, however,
# drops the SSM-unreliable wells (their β is the untrustworthy axis) — a property of that
# validation, not a caveat on the coefficient.
ENVELOPE_METRIC_EXCLUDE = set()                  # amplification coefficient: lake gauge only (dropped at load)
ENVELOPE_METRIC_CALIB_EXCLUDE = set(MSL5_EXCLUDED_WELLS)  # SSM-unreliable: drop from the β regression only

# Lake-gauge column keys to drop from well analyses (Llyn Rhos-Ddu is a lake gauge,
# not a dipwell). Lowercase to match the normalised well column.
LAKE_GAUGE_KEYS = {"llyn rhos", "llyn rhos-ddu", "llyn rhos ddu"}

# ── Figure sizing for A4 report placement ────────────────────────────────────
# Target on-paper geometry for report figures. utils/render_utils.render_figure
# uses these to cap the save dpi so every figure lands at FIG_TARGET_PRINT_DPI
# at its placed size, regardless of the figsize a script used. Changing the
# target here + rerunning the pipeline resizes all outputs; no per-script edits.
FIG_TARGET_WIDTH_MM = 160.0    # A4 text-block width (210 mm − side margins)
FIG_TARGET_HEIGHT_MM = 247.0   # A4 text-block height for full-page figures
FIG_TARGET_PRINT_DPI = 300     # DPI ceiling at placed size

# Font legibility at placed size. render_figure scales every text element of a
# figure up (post-layout, pre-save) so the smallest tick label prints at
# >= FIG_MIN_PLACED_PT once the figure is placed at FIG_TARGET_WIDTH_MM. The
# enlargement is capped at FIG_MAX_FONT_SCALE to limit collision risk in dense
# figures; figures still below the minimum at the cap are flagged on the
# console as the residual hand-re-authoring list. (Cap 1.7 auto-fixes placed
# sizes down to FIG_MIN_PLACED_PT/1.7 = 3.82 pt — everything in the 2026-07-19
# candidate list except the sub-3.8 pt core of the severe tier.)
# Autoscaling is opt-in per call (autoscale_fonts=True); see render_utils
# v1.4.0. Callers may override the target via min_placed_pt=.
FIG_MIN_PLACED_PT = 6.5        # smallest acceptable printed label size (pt)
FIG_MAX_FONT_SCALE = 1.7       # ceiling on the automatic text enlargement


# ── Northern break in slope — detection parameters (Script 12, D-099) ────────
#
# WHAT IS BEING FOUND. The northern physiographic boundary of the site: the
# southern edge of the dune massif, where it gives way to the low Malltraeth
# plain. Llyn Rhos-Ddu sits at its foot. It is a CANDIDATE landward limit for
# the sand aquifer and is reported as modelled and unconfirmed — nothing here
# establishes it as the aquifer limit.
#
# THIS IS THE NORTHERN BOUNDARY ONLY. The window deliberately excludes most of
# the site. It is not a site-wide product and must not be read as one.
#
# The window. Chosen to contain the massif-to-plain transition and nothing else;
# a wider window admits the coastal frontage and the southern scrapes, which are
# different features and would be found by the same rule.
BREAK_WINDOW_E_MIN = 241000.0   # m OSGB36
BREAK_WINDOW_E_MAX = 243800.0   # m OSGB36 — 1400 columns of the 2 m DEM
BREAK_WINDOW_N_MIN = 364100.0   # m OSGB36
BREAK_WINDOW_N_MAX = 365600.0   # m OSGB36

# Along-profile smoothing, in DEM samples. 21 samples of a 2 m DEM is 42 m — long
# enough to average out individual dune faces, short enough to keep the massif
# edge. Padded by edge repetition so the ends are not dragged toward zero.
BREAK_SMOOTH_SAMPLES = 21

# The plain reference. The 10th percentile of the smoothed column, not its
# minimum: a minimum is one pixel and follows any hollow. Everything else in the
# rule is measured RELATIVE to this, which is what makes the detector work where
# absolute-elevation and slope-based rules fail (see D-099).
BREAK_PLAIN_PERCENTILE = 10

# Column admission. A column with no low ground in it has no plain to measure
# from; a column with no high ground in it has no massif to find the edge of.
BREAK_MAX_PLAIN_ELEV_M = 12.0   # skip if the plain reference is above this
BREAK_MIN_RELIEF_M     = 6.0    # skip if smoothed max minus plain is below this

# The break itself: walking NORTH to SOUTH, the first sample within this height
# of the plain reference. That is the southern edge of the northern massif.
BREAK_RELATIVE_M = 3.0

# A break found in the first few samples means the column began on the plain
# already, so there was no massif edge inside the window to find.
BREAK_MIN_INDEX = 5

# Alongshore outlier rejection: a median filter across easting columns, applied
# to the break northings after sorting by easting. 61 columns of a 2 m DEM is
# 122 m.
BREAK_MEDIAN_COLUMNS = 61

# ── Gate tolerances (D-085 / D-089 shape: withhold with a reason) ────────────
#
# BREAK_ELEV_SD_TOL_M. An incoherent line means the rule found DIFFERENT
# features in different columns, and averaging those gives a plausible-looking
# number that describes nothing. That must fail loudly rather than emit.
#
# The bound is not chosen as a number; it is set equal to BREAK_RELATIVE_M, the
# vertical band that DEFINES the feature. The reasoning: columns declared to be
# on one surface are, by construction, within that band of their own plain
# reference, so a scatter of break elevations wider than the band is evidence
# the columns are not on one surface at all. Measured against the record it has
# to discriminate: the accepted rule scatters at sd 1.68 m (56 % of the bound),
# and the two rejected rules — first-flattening-walking-south, which catches an
# upper bench, and steepest-sustained-descent, which catches individual dune
# faces — scatter at sd 8.00 m, 2.7x outside it. It would have caught both
# without being tuned to pass the third.
BREAK_ELEV_SD_TOL_M = BREAK_RELATIVE_M

# BREAK_MIN_COLUMNS. Columns legitimately fail at the ends of the window, where
# there is no massif — that is the detector working, not failing, so this is not
# a high fraction of the window. It is set to five times the median-filter width
# instead: a run shorter than a few filter widths is mostly the filter's own
# edge handling, not a boundary. 5 x 61 = 305 columns = 610 m.
BREAK_MIN_COLUMNS = 5 * BREAK_MEDIAN_COLUMNS


# ── SLACK_FLOW_* — Script 01b: the water table by KED, and how water moves ────
# Spec NRG_spec_slack_flow_C_2026-09-27 (revision 5, signed off by Martin
# 2026-09-27). The water table is built from the dipwells and the sea, with
# topography entering as a drift chosen by test; Sentinel is a check, not data;
# flow is shown as arrows of -grad h in wet, mean and dry states.
#
# States: the top / bottom decile of months by the network-median level (the
# D-178 definition, sentinel_wet_floor._wells_monthly). A well enters a state
# only with at least this many months in it.
SLACK_FLOW_STATE_DECILE      = 0.10
SLACK_FLOW_MIN_STATE_MONTHS  = 3
# Kriging grid (m) and the empirical variogram: bins and the lag limit.
SLACK_FLOW_GRID_M            = 20
SLACK_FLOW_VGM_BINS          = 12
SLACK_FLOW_VGM_MAX_LAG_M     = 2000.0
# Sea anchors along coastline_hwm.geojson, and how far outside the study area
# they are still used (they shape the surface up to the shore).
SLACK_FLOW_SEA_SPACING_M     = 50.0
SLACK_FLOW_SEA_BUFFER_M      = 500.0
# Coastal head: fitted in [mean tide level, mean high water] from
# tidal_levels_caernarfon_bar.csv, by leave-one-out at wells this close to the
# HWM; xatol of the bounded search. Fixed-head sensitivities run beside it.
SLACK_FLOW_COASTAL_WELL_M    = 500.0
SLACK_FLOW_HEAD_XATOL_M      = 0.01
# The drift candidates. The envelope is a minimum filter then a mean over this
# radius: it follows slack floors and ignores crests (quicklook 2026-09-27).
SLACK_FLOW_ENVELOPE_R_M      = 100.0
# Drift selection: the physical test (kriged water table above the ground by
# more than this, as a share of the ground Sentinel observes — its floor mask,
# canopy excluded — outside the cells it has seen wet), the share that fails it,
# and the leave-one-out tie band within which the simpler drift wins. Martin
# 2026-09-27: the first run tested all land, and ordinary kriging failed at
# 2.3 % mostly on the forest edge, where Sentinel cannot see wet floor; the
# smoothed-DEM drift it lost to built an unsupported mound under the frontal dunes.
SLACK_FLOW_ABOVE_GROUND_TOL_M = 0.30
SLACK_FLOW_ABOVE_GROUND_MAX   = 0.02
SLACK_FLOW_LOO_TIE_M          = 0.02
# The Sentinel check: a cell is consistent within this, and needs explaining above that (the survivors are
#   'unexplained', not perched: Martin 2026-09-27, D-205).
SLACK_FLOW_SENTINEL_TOL_M    = 0.50
SLACK_FLOW_EXCESS_M          = 1.00   # m above the surface: a tested cell beyond this must be explained (was SLACK_FLOW_PERCHED_M)
# The cell-to-well offset (the LiDAR slack-floor bias, D-165) is measured in the
# script from cells this close to a well, in in-range months.
SLACK_FLOW_BIAS_RADIUS_M     = 50.0
SLACK_FLOW_BIAS_MIN_CELLS    = 3
# Arrows: grid, and the gradient below which no direction is drawn.
SLACK_FLOW_ARROW_GRID_M      = 100
SLACK_FLOW_MIN_GRADIENT      = 5e-4
# Slacks (connected ever-wet cells passing the check): minimum size in 10 m
# cells, and the wet-to-dry turn that is flagged.
SLACK_FLOW_MIN_SLACK_CELLS   = 5
SLACK_FLOW_TURN_DEG          = 45.0
# The turn the report counts slacks against ("7 of 116 slacks turn more than 20 degrees",
# report9 §4.8.5; a description of the flow field, not the 45-degree flag above). Script 01b emits
# n_slacks_turn_over_report_deg against it (T-96, 1.81.0).
SLACK_FLOW_TURN_REPORT_DEG   = 20.0
# The committed HWM line against the Admiralty mean high water: flag above this.
SLACK_FLOW_HWM_OFFSET_TOL_M  = 0.25
SLACK_FLOW_DEM_GAMMA         = 0.7    # PowerNorm gamma of the DEM on the 49_02 location map (display only)
SLACK_FLOW_DEM_COLOURS       = ("#3a78c2", "#5aa85a", "#f2d64b", "#a6763e", "#ffffff")  # low to high: blue, green, yellow, brown, white
SLACK_FLOW_DEM_PALE          = 0.45   # share of white mixed into the DEM colours, so transect lines stand out
# Coastal check (Script 01b, 2026-09-27). A Sentinel cell is TESTED against the kriged
# surface only where a dipwell lies within WELL_SUPPORT_M; beyond it the surface is the
# interpolation between the sea anchors and wells far inland, and the cell is
# "unconstrained", neither consistent nor perched. The south-west frontage (west of
# COAST_SECTOR_E) is where the network reaches within 500 m of the HWM; east of it the
# nearest well stands 500 m or more inland, so the damping test is run per sector.
SLACK_FLOW_WELL_SUPPORT_M    = 300
SLACK_FLOW_COAST_SECTOR_E    = 241900
SLACK_FLOW_COAST_BIN_M       = 100    # distance-from-HWM bins for the Sentinel excess profile
SLACK_FLOW_COAST_BIN_MAX_M   = 1600
# Script 01b working constants (2026-09-27 rules pass: every number the script uses is named here).
SLACK_FLOW_CRS               = "EPSG:27700"   # the committed geometry, DEM and outputs (OSGB36 / British National Grid)
SLACK_FLOW_LONLAT_CRS        = "EPSG:4326"    # KML and the solar position
SLACK_FLOW_TIF_NODATA        = -9999.0        # no-data value written to the 49 GeoTIFFs
SLACK_FLOW_HEAD_GRID_N       = 12     # points on the coastal-head error curve written out; the fit itself is bounded minimisation
SLACK_FLOW_SEA_PROBE_M       = 50     # step along a coast normal used to tell the land side from the sea side
SLACK_FLOW_RAY_MAX_M         = 6000   # transect rays stop where they leave the study area; this only bounds the search
SLACK_FLOW_TRANSECT_MIN_LEN_M = 200   # a candidate coast-normal shorter than this inside the study area is dropped
SLACK_FLOW_MERGE_REACH_STEPS = 3      # a radial merges with the coast-normal series if it meets the coast within this many coast steps
SLACK_FLOW_HWM_SAMPLE_M      = 10     # spacing of the LiDAR samples along the HWM line (the HWM-vs-MHW check)
SLACK_FLOW_FLOOR_PCTL        = 10     # slack-floor height of a 10 m Sentinel cell: this percentile of its DEM cells
SLACK_FLOW_BIAS_MIN_MONTHS   = 12     # in-range months a well needs to enter the cell-to-well offset
SLACK_FLOW_LOO_PCTL          = 90     # upper percentile of |LOO error| reported per drift and state
SLACK_FLOW_COAST_MIN_WELLS   = 5      # fewest wells for a sector's damping test
SLACK_FLOW_TRANSECT_CELL_BAND_M = 25  # Sentinel cells within this distance of a transect are drawn on its profile
# Terrain shadow (2026-09-27, Martin: the unexplained pattern "is more consistent with shadow"). A cell's
# switching level is set by the first scene in which it reads wet, so ONE shadowed scene at a low network level
# can make it look perched: the shadow is taken at the lowest-sun scene of the D-178 winter fit.
SLACK_FLOW_S2_ACQ_UTC_H      = 11.25  # Sentinel-2 acquisition over tile 30UVD, hours UTC (about 11:15); 10 minutes moves the winter sun by under 1 degree
SLACK_FLOW_SHADOW_FRAC       = 0.25   # a 10 m cell is in shadow when this share of its DEM cells lies in cast shadow
SLACK_FLOW_EDGE_SLOPE_PCTL   = 90     # an unexplained cell steeper than this percentile of the consistent cells' slopes is a floor-edge (mixed) pixel
# LiDAR DTM against the DGPS ground at the surveyed wells (Script 01b 1.8.0, J-58, T-181; design fixed by Martin,
# q-2026-12-06-t181-lidar and q-2026-12-07-01b-lidar-design). An independent measurement replacing the withdrawn T-172
# comparison (D-182: DEM_Ground_Elev is DGPS + upstand at most surveyed wells, so it is never read here). The Welsh
# Government 2020-22 DTM is the headline because its flight dates are known; newborough_dem.tif is the second row.
# Bilinear is the headline sampling; nearest pixel and the median of a 3x3 window are sensitivity rows. Only wells whose
# pipeline ground IS the DGPS survey enter (D-165's rule: a well whose ground is the LiDAR, or was changed after the
# survey, cannot measure the LiDAR). The survey-to-flight gap is stated, never corrected for.
LIDAR_DGPS_GROUND_SOURCE     = "dgps"          # 01_well_elevations.csv ground_source that admits a well
LIDAR_DGPS_DEMS              = ("wg", "nrw")   # headline first: wg = DATA_DEM_WIDE_10M, nrw = DATA_DEM
LIDAR_DGPS_SAMPLERS          = ("bilinear", "nearest", "median3")   # headline first
LIDAR_DGPS_WINDOW_CELLS      = 3               # the median window, cells a side
LIDAR_DGPS_OUTLIER_M         = 1.0             # |DEM - DGPS| above this: listed by name, statistics with and without
LIDAR_DGPS_WITHIN_M          = (0.15, 0.30)    # the shares within these |differences| are reported
LIDAR_DGPS_SURVEY_YEAR       = 2010            # the DGPS survey, by Martin and Curreli (D-182, Martin 2026-09-21)
# Script 01b rendering (display only)
SLACK_FLOW_MAP_PAD_M         = 100    # map margin around the study area
SLACK_FLOW_MAP_TICK_M        = 1000   # map tick spacing
SLACK_FLOW_DEM_LIGHT         = (315.0, 35.0, 3.0)  # hillshade azimuth, altitude (deg), vertical exaggeration: map_utils.load_dem_hillshade's defaults
SLACK_FLOW_DEM_CLIP_PCTL     = 99     # the colour DEM saturates at this percentile of land height
SLACK_FLOW_DEM_TICKS_M       = (0, 2, 5, 10, 15, 20, 30, 40, 50)
SLACK_FLOW_GRADIENT_VMAX     = 5e-2   # top of the head-gradient colour scale (m/m)
SLACK_FLOW_ARROW_LEN_FRAC    = 0.9    # longest arrow as a share of the arrow grid
SLACK_FLOW_ARROW_MIN_FRAC    = 0.35   # shortest arrow as a share of the longest
SLACK_FLOW_ARROW_DECADES     = 2.0    # decades of gradient above SLACK_FLOW_MIN_GRADIENT over which arrow length grows
SLACK_FLOW_ARROW_HEAD_FRAC   = 0.3    # KML arrowhead length as a share of the arrow
SLACK_FLOW_ARROW_WIDTH_MAX   = 0.0045 # shaft width of the largest map arrow (share of the axes width); smaller arrows scale down with length
SLACK_FLOW_ARROW_SIZE_CLASSES = 5     # arrow size classes (a quiver draws one shaft width per call)
SLACK_FLOW_ARROW_HEAD        = (3.0, 3.2, 2.9)  # map arrowhead width, length, axis length (multiples of the shaft width)
SLACK_FLOW_FIGSIZE_HEAD_DEM  = (9.0, 3.3)   # in; head-against-ground figure, sized for a 160 mm page
SLACK_FLOW_HEAD_DEM_FONT_DOWN = 2        # pt below the small font for that compact figure; the caption carries the node counts
SLACK_FLOW_FIGSIZE_TRANSECTS = (9.5, 4.3, 2.6)  # in; transect figure width, map height, height per profile row
SLACK_FLOW_ARROW_HEAD_RAD    = 0.4    # KML arrowhead half-angle (radians)
SLACK_FLOW_PROFILE_YMAX_M    = 20.0   # top of the transect profile axes (m OD)
SLACK_FLOW_FONT_PT           = (11, 13)  # small and title font sizes of the 49 figures (pt)
SLACK_FLOW_CONTOUR_M         = 1.0    # water-table contour interval (m)
SLACK_FLOW_CONTOUR_LABEL_M   = 2.0    # labelled contour interval (m)
SLACK_FLOW_LABEL_MIN_SEP_M   = 300    # contour labels closer than this to another are dropped (m)
# Landward boundary of the water table (Script 01b, 2026-09-27, Martin: "the ridge should also mark a water
# table margin"; "fix the eastern boundary to the river elevation"). Without it ordinary kriging relaxes to the
# mean north of CEH14 and closes a false high there. Ridge anchors run along the D-203 divide at ground minus
# the depth measured at the ridge well (CEH12, 34 months 2006-2010, on the bedrock ridge just outside the
# divide); river anchors run along the D-203 river edge at the channel elevation (lowest DEM within
# RIVER_SNAP_M). Both are kept only if they do not worsen leave-one-out at the wells within BOUNDARY_TEST_M.
STUDY_AREA_RIVER_START       = (243181, 364711)  # D-203: where the ridge-foot drain meets the northern divide (read by tools/make_study_area.py)
SLACK_FLOW_RIDGE_WELL        = "ceh12"
SLACK_FLOW_RIDGE_MIN_MONTHS  = 1      # state months the ridge well needs for a state depth; else its record extreme (wet: shallowest, dry: deepest)
SLACK_FLOW_RIVER_PROBE_M     = 200    # along-boundary step used to tell the downstream (river) direction from the divide
SLACK_FLOW_RIVER_SNAP_M      = 4      # channel elevation: lowest DEM within this distance of the boundary point
SLACK_FLOW_BOUNDARY_TEST_M   = 1000   # wells within this distance of the anchored boundary decide whether it is kept
SLACK_FLOW_RIDGE_DEPTH_SENS_M = (0.0, 1.0, 2.0)  # fixed ridge depths run as sensitivities (m below ground)
SLACK_FLOW_FLOW_SUPPORT_M    = 500    # arrows further than this from any dipwell are drawn faint: the boundary, not data, sets them
# Transects. Radial fan from the wet-state water-table high; one radial merges
# into the coast-normal series if it qualifies. Coast-normal candidates start
# along the Caernarfon Bay HWM (landward normal within the azimuth window below,
# which excludes the Menai and the estuary), at azimuths within the tolerance of
# the local shore-normal. A candidate is supported with enough wells within the
# band, spread over enough of its length; the greedy pass stops when no
# supported candidate adds enough new wells. Martin 2026-09-27: "coast normal at
# an interval the network supports. It doesn't have to be regular."
SLACK_FLOW_RADIAL_AZ              = (100, 125, 150, 175, 200, 225)
SLACK_FLOW_TRANSECT_COAST_STEP_M  = 25.0
SLACK_FLOW_TRANSECT_AZ_TOL_DEG    = 15.0
SLACK_FLOW_TRANSECT_AZ_STEP_DEG   = 5.0
SLACK_FLOW_TRANSECT_BAND_M        = 60.0
SLACK_FLOW_TRANSECT_MIN_WELLS     = 3
SLACK_FLOW_TRANSECT_MIN_SPAN      = 1.0 / 3.0
SLACK_FLOW_TRANSECT_MIN_SEP_M     = 400.0   # Martin 2026-09-27: 150 m gave 12 lines
SLACK_FLOW_TRANSECT_MIN_NEW_WELLS = 3
SLACK_FLOW_BAY_LANDWARD_AZ        = (0.0, 110.0)
SLACK_FLOW_SHORE_TANGENT_M        = 200.0
SLACK_FLOW_TRANSECT_STEP_M        = 5.0
SLACK_FLOW_EXTRA_TRANSECTS        = ()   # ((name, (E0, N0), (E1, N1)), ...) Martin's named lines

# E14 (Script 53, spec NRG_spec_E14_ccw_forest_side_drift_2026-10-25, approved Martin 07:36): did the water
# table near the forest fall relative to the climate model through the CCW epoch? Per admitted CCW well, the
# OLS slope of its Script 39 residual (model - observed) over E14_SPAN, against its distance to today's forest
# edge (inside counts as 0). Test 1: Spearman rho negative at p < E8E_P by exact permutation. Test 2: near
# (<= E14_NEAR_M) minus far median slope positive, bootstrap interval clear of zero (E14_N_BOOT, E14_SEED).
# Test 3: both keep their sign with each well dropped, and test 2's interval stays clear at E14_LOO_MIN_PASS
# of the drops. Test 4: both hold on the full-record coefficients. The relaxing-step dating of the near-far
# difference profiles its date and e-fold time over E14_STEP_TAU_MONTHS; it is reported, never judged.
E14_NEAR_M          = 250.0
E14_SPAN            = ("1989-05", "1996-04")
E14_N_BOOT          = 10000
E14_SEED            = 20261025
E14_LOO_MIN_PASS    = 8
E14_STEP_TAU_MONTHS = (1, 3, 6, 12, 24, 48)

# E15 (Script 54, spec NRG_spec_E15_dry_year_hysteresis_2026-10-25, approved Martin 07:41): does a dry year
# prime the warren? Hydrological years (Oct-Sep) are ranked by P - PET over the whole RAF Valley record. A
# dry-to-wet sequence is a year at or below the E15_DRY_PCTL percentile followed within E15_LAG_YEARS by one at
# or above E15_WET_PCTL; a control is a wet year whose two preceding years are both above E15_DRY_PCTL. Each is
# measured over the E15_WINDOW_MONTHS from the October that opens its first wet year, as the mean residual of
# the E13 single store (cluster member-mean centroid, Model A, full record, free run) minus the mean over every
# month in no window; scored only where the centroid has E15_MIN_WINDOW_COVER of the window. Test 1: each later
# sequence shows at least E15_SHARE of its cluster's 2005-sequence response, positive, at E15_MIN_CLUSTERS of
# E15_CLUSTERS_JUDGED. Test 2: the median over the sequences exceeds the median over the controls at
# E15_MIN_CLUSTERS of them.
E15_DRY_PCTL         = 20
E15_WET_PCTL         = 65
E15_LAG_YEARS        = 2
E15_WINDOW_MONTHS    = 24
E15_SHARE            = 0.5
E15_MIN_WINDOW_COVER = 0.75
E15_CLUSTERS_JUDGED  = (2, 3, 4, 5)
E15_MIN_CLUSTERS     = 3

# E17 (Script 50 1.20.0, D-287; spec NRG_spec_E16_paperM_and_E17_cluster_base_2026-10-28, Martin 2026-10-28 04:28 "S"):
# a drainage base in elevation per cluster, chosen from the modern record only. S = the base of the elevation grid that
# maximizes the cluster's median within-record split NSE; R = the median member-well R2-maximizing datum as an
# elevation; B = the median member-well Model B zero-drainage level as an elevation. The primary is the test; the
# others are reported as checks.
E17_CANDIDATES        = ("S", "R", "B")
E17_PRIMARY_CANDIDATE = "S"

# E18 (Script 50 1.21.0, T-130, D-290; Martin 2026-10-29 "Yes, rule as proposed"): does a calibration fitted on the
# modern record transfer to the CCW 1989-96 decade? Per well, a quantile map fitted on that well's modern record and
# applied unchanged to its CCW hindcast. The rule, fixed before the run, per basis: "transfers" if the median RMSE over
# wells falls by at least E18_RMSE_CUT_M, the map lowers RMSE at a majority of wells, and the median |bias| is no larger
# than raw; otherwise "does not transfer". Both of E12's bases are run; the primary is the verdict.
E18_RMSE_CUT_M        = 0.05
E18_BASES             = ("well", "cluster")
E18_PRIMARY_BASIS     = "well"

# E19 (Script 50 1.22.0, T-133, D-292; Martin 2026-11-01 "Test A otherwise c", "no model B arms, approve majority of
# years"): the film's own correction (one warren run quantile-mapped onto the network median) scored against the CCW
# 1989-96 median by E18's rule, with "a majority of years" for "a majority of wells". A D-207 hydrology year counts
# toward that majority only with at least this many scored months.
E19_MIN_MONTHS_PER_YEAR = 6

# Script 55 (the water-balance residual analysis; spec NRG_spec_water_balance_diagnostic_2026-11-04, D1-D11 signed
# off by Martin 2026-11-04 23:20-23:23). A basic water balance whose storage term is the water table through a FIXED
# specific yield, so that what is left over is drainage:
#     D(t) = P_eff(t) - PET(t) - Sy * dh(t)          (m water / month)
# with P_eff = P * (1 - FOREST_INTERCEPTION) under the canopy and gross P elsewhere
# (INTERCEPTION_TREATMENT.md case (c): reduce P, leave PET gross), and Sy the per-well Sy_median of Script 18,
# taken from outside the fit rather than fitted (D3). The residual is then regressed on the previous month's head
# as a line, D = a + c*h_prev, and as a threshold, D = a + c*max(h_prev - h0, 0); k = c/Sy is the fraction of the
# head above h0 drained per month. It is a DIAGNOSTIC, not a forecaster (D-303), and it is NOT Script 08's
# traditional linear model: in documents it is always "water-balance residual analysis", never "TLM" (D1).
WB_WINTER_MONTHS        = (11, 12, 1, 2)      # the winter law is fitted here, where ET is small enough to trust PET
WB_SUMMER_MONTHS        = (5, 6, 7, 8, 9)     # the summer ET/PET ratio
WB_HINGE_GRID_PCT       = (5, 95)             # h0 is searched between these percentiles of the well's h_prev
WB_HINGE_GRID_N         = 91                  # at this many points
WB_BIC_MARGIN           = 2                   # the threshold must beat the line by more than this in BIC (D6).
#   h0 is a fitted parameter, so the threshold's BIC counts THREE (a, c, h0) against the line's two - without
#   that penalty the threshold wins at 48 of 66 wells instead of 29, because the grid search is free.
WB_MIN_MONTHS           = 36                  # admission: months of aligned record
WB_MIN_WINTER_MONTHS    = 20                  # admission: winter months, for the winter law and the joint fit
WB_MIN_WELLS_PER_MONTH  = 2                   # a cluster-mean month needs this many wells reporting
WB_INTERCEPTION_SCAN    = (0.0, 0.40, 0.02)   # (start, stop, step) of the forest interception closure scan
WB_DRY_RAIN_QUANTILE    = 0.25                # a dry month is one in the lowest quarter of the SITE rainfall record
#   (D9: one gauge, so one set of dry months for every well), chosen on RAINFALL ONLY - dh sits inside the
#   residual, so selecting months because the level fell would select on the outcome.
WB_RISE_MARGIN_M        = 0.02                # a rise in a dry month counts as real above this (reading error)
WB_INFLOW_LAPLACE_STEP_M = 100.0             # T-215 Stage K: the stencil step (m) for the curvature of the kriged mean head
WB_DRY_WINTER_MONTHS    = (11, 12, 1, 2, 3)   # the dry-winter subset of Stage H (D9: March included, to give the
#   subset enough months per well). Deliberately not WB_WINTER_MONTHS.
# Stage I reuses WINTER_RECESSION_MONTHS (Nov-Feb), so Script 16 and this step share one winter definition (D10).


# ── Paper C: the 2009 fall decomposed (utils/fall_decomposition.py; Martin 2026-11-30, chat '2009 fall analysis') ──
# The fall is the mean spring level (MSL: MSL_SPRING_MONTHS, all MSL_MIN_MONTHS_PER_SPRING months required; D-189)
# over FALL_EARLY_YEARS minus over FALL_LATE_YEARS, FALL_MIN_SPRINGS complete springs each side. 1.142.0 (Martin,
# 2026-11-30): "The fall should be indexed by msl as summer minima are incomplete" - a dry or unread summer month
# leaves a summer minimum understated or missing; was the April-September minimum. Each well's Model B is run
# open-loop from its first reading up to FALL_INIT_LAST (the oldest wells: March 2005).
FALL_EARLY_YEARS = (2005, 2008)
FALL_LATE_YEARS = (2010, 2013)
FALL_MIN_SPRINGS = 2
# Martin, 2026-11-30: "I think we need to present both, which is more honest". The summer minimum (April-September,
# FALL_MIN_SUMMERS each side) is reported beside the spring level; the two differ in what the wells' own models reproduce.
FALL_SUMMER_MONTHS = (4, 5, 6, 7, 8, 9)
FALL_MIN_SUMMERS = 2
FALL_INIT_LAST = "2007-07-31"
# 1.143.0 (Martin, 2026-11-30: "Could we shorten the comparison window to only where all wells have water in them
# during the summer?"): the fall re-measured on other windows, reported as a sensitivity beside the headline
# (25_29). Each is (key, early years, late years). "all_wet" and "wet_but_one" are not listed: they are DERIVED from the
# dry months (dry_bounds) as the years in FALL_WET_SEARCH_EARLY / FALL_WET_SEARCH_LATE in which no summer-minimum well,
# or at most one, was dry in FALL_SUMMER_MONTHS; on the summer minimum a well's own dry years are left out of its means.
# A window needs FALL_WIN_MIN_EARLY early and FALL_WIN_MIN_LATE late years per well.
FALL_SENSITIVITY_WINDOWS = (("late_2013_14", (2006, 2007, 2008), (2013, 2014)),
                            ("late_2010_13_14", (2006, 2007, 2008), (2010, 2013, 2014)))
FALL_WET_SEARCH_EARLY = (2005, 2008)
FALL_WET_SEARCH_LATE = (2010, 2013)
FALL_DRY_COUNT_YEARS = (2005, 2015)
FALL_WIN_MIN_EARLY = 2
FALL_WIN_MIN_LATE = 1
# A free run whose level R2 on its own fit window is below this is degenerate (the beta_3 ~ 0.01 ridge wells).
FALL_DEGENERATE_R2 = 0.0
# Half-way date: the FALL_HALF_SMOOTH-month centred mean of the residual first falls below half-way between its
# FALL_EXCESS_EARLY_FOR_HALF and FALL_EXCESS_LATE_FOR_HALF means, searched over FALL_HALF_SEARCH; wells whose drop
# exceeds FALL_HALF_MIN_DROP_M only.
FALL_HALF_SMOOTH = 12
FALL_HALF_SEARCH = ("2007-06-01", "2013-12-01")
FALL_HALF_MIN_DROP_M = 0.10
FALL_EXCESS_EARLY_FOR_HALF = (2006, 2008)
FALL_EXCESS_LATE_FOR_HALF = (2011, 2013)
# The residual slope after the fall (does the inland keep falling, as a propagating front would make it?).
FALL_POST_WINDOW = ("2011-01-01", "2019-12-01")
# The water-table surface for the ridge-fed trace, its grid, and the closest approach to the ridge that counts.
FALL_HEAD_WINDOW = ("2018-01-01", "2026-12-01")
FALL_GRID_M = 20.0
FALL_RIDGE_FED_M = 300.0
# Near and far for the winter-by-winter storm comparison (Script 40) and the near-minus-far residual.
FALL_NEAR_MAX_M = 600.0
FALL_FAR_MIN_M = 1300.0
# Paper C's diffusion argument (the 2026-11-25 brief): a boundary propagating inland arrives this many years later.
FALL_DIFFUSION_DELAY_YR = {500.0: 1.4, 900.0: 4.6}
# Script 40 1.13.0: a Holyhead month counts in the sea-level table when this share of its 15-minute values is clean.
SEA_LEVEL_MIN_MONTH_COVERAGE = 0.6
# Script 38 1.9.0 (the replacement Paper C): CEH21/CEH22 against inland open-dune wells. The references are open
# ground, 0.8-1.5 km from the shore and not ridge-fed (25_23); the lake-edge cluster is a different regime and left out.
# CEH11 replaced CEH10 on 2026-11-30 (Martin: "CEH10 is not the best well. It is topped up when the NW4 slack tops
# up"): CEH11 has 192 of 194 months from 2010, barely fell in 2009 (25_23 smin_resid_fall_m 0.04) and lies beyond the
# 483 m reach of the 2010 fit. CEH9 carried the fall itself (0.21 m); CEH8's record stops in September 2019.
# CEH21 is cut before its October 2023 scrape. The step is tested at Dec 2014 and its date scanned; the hinge is the
# 2021 coastline epoch, after which the local retreat tripled.
CASE_WELLS = ("ceh22", "ceh21")
CASE_REFERENCES = ("nw1", "nw2", "nw3", "nw4", "nw4b", "ceh11")
CASE_CUT = {"ceh21": "2023-09-01"}
CASE_START = "2010-01-01"
CASE_STEP = "2014-12-01"
CASE_STEP_SCAN = ("2013-06-01", "2016-06-01")
CASE_HINGE = "2021-04-01"
CASE_HAC_LAGS = 12
CASE_NEAREST_NORMALS = 3
# fall_decomposition 1.1.0: the early excess against the nearest shore (Script 40 normals); "near" = within the reach.
FALL_NEAREST_NORMALS = 3
FALL_LOCAL_SHORE_MAX_M = 900.0
# fall_decomposition 1.5.0 (Martin, 2026-11-30: "use ceh11. I think we can test if it's coast affected"). Each inland
# reference against the others, on its own-model residual (observed minus free run), per coastline epoch. Rules fixed
# before the run: a reference is COAST-AFFECTED only if (P1) its 2010-26 residual slope lies below every other
# reference's, AND (P2) its slope less the other references' mean is most negative in the epoch whose nearest shore
# retreated fastest (FALL_NEAREST_NORMALS Script 40 normals, + = landward). P1 alone is an inland difference, not a coast.
REF_CHECK_SPAN = ("2010-01-01", "2026-02-01")
REF_CHECK_EPOCHS = (("2009", "2017", "2010-01-01", "2016-12-01"),
                    ("2017", "2021", "2017-01-01", "2020-12-01"),
                    ("2021", "2026", "2021-01-01", "2026-02-01"))
REF_CHECK_MIN_MONTHS = 24
# fall_decomposition 1.5.0 (Martin: "we aren't fitting a theis curve to the coastal draw down. Yet we note that there
# is a draw down spread ... if we find the source of this drawdown, where it's coming from"). Every well's monthly
# residual over SOURCE_WINDOW is fitted as r_i(t) = b_i + A_i * (1 - Phi((t - tau_i) / w)): a level b_i plus an excess
# A_i that drains as a smooth step of width w centred at the arrival time tau_i. Arrival by diffusion from a source:
# tau_i = t0 + d_i^2 / (4 D) (d in km, D in km^2/yr; the arrival of a line or point disturbance's half-way head in a
# diffusive aquifer scales as d^2/D, the Theis/erfc time). Sources: the shoreline (dist_coast_m), the plantation
# boundary, the 1998 fellings, and a free point on a SOURCE_GRID_M grid. Null: tau_i = t0 at every well (one
# drop everywhere at once). Judged by BIC on n_eff = n (1 - rho)/(1 + rho), rho the lag-1 autocorrelation of the null
# model's residuals. A source is SUPPORTED if it beats the null by SOURCE_BIC_STRONG; the best supported source names
# where the drawdown came from. b_i and A_i are solved per well by least squares at every (t0, w, D).
SOURCE_WINDOW = ("2005-03-01", "2013-12-01")
SOURCE_MIN_MONTHS = 48
SOURCE_GRID_M = 500.0
SOURCE_GRID_PAD_M = 1500.0
SOURCE_T0_START = 2009.0
SOURCE_W_START_YR = 0.5
SOURCE_D_START_KM2_YR = 0.5
SOURCE_BIC_STRONG = 10.0
# 2026-12-05 (J-42; Martin, card review-2026-12-05-paperC-four-edits: "Key Edit 2's numbers through a small Script 25
# addition (D-356 ...)"). METHOD, fixed before the run: the drained excess of the source fit's null model (A_null_m,
# 25_31c) grouped by SIGNED distance from the plantation boundary - every well inside the plantation as one group, then
# open-dune wells at 0-300 m, 300-1000 m and beyond 1000 m - and each group's median and well count reported. No test,
# no fit, no tolerance: a description of the committed per-well amplitudes. The quoted wells' own values are keyed too.
SOURCE_EDGE_BANDS_OPEN_M = (0.0, 300.0, 1000.0)          # open-dune band edges (m outside the boundary); last band open-ended
SOURCE_EDGE_QUOTE_WELLS = ("nw1", "nw2", "ceh3", "ceh10")  # the wells Paper C's section 4.2 names
# Script 55 1.9.0 Stage L (Martin, 2026-11-30: "extend water balance back over the fall"). The water balance over the
# 2009 fall, a DIAGNOSTIC outside D-347's window (the laws stay fitted from 2010): each well's winter drainage law
# (Stage D, fitted after the fall) drains it month by month from 2005, and ET is backed out of the balance. The EXCESS
# LOSS is that ET less the well's own post-fall ET/PET for the calendar month times PET: water lost beyond what the
# post-fall aquifer, at that head, would lose. Summed over FALL_WB_DROP in winter (WB_WINTER_MONTHS: ET small, so an
# excess is drainage the law does not carry, an outlet or boundary change) and in summer (WB_SUMMER_MONTHS: an
# excess is evapotranspiration beyond normal, a forest draw). Rules fixed before the run: the FOREST reading is
# supported if (F1) the summer excess exceeds the winter excess at the median of the wells within FALL_WB_NEAR_FOREST_M
# of the plantation edge, and (F2) the summer excess falls with distance from the edge (Spearman p < FALL_WB_ALPHA)
# with the shore held fixed (partial rho < 0). The BOUNDARY reading is supported if the winter excess exceeds the
# summer excess at the median of the wells within FALL_NEAR_MAX_M of the shore and falls with distance from the shore
# (Spearman p < FALL_WB_ALPHA; partial rho < 0, the plantation edge held fixed). Both, either or neither may hold.
FALL_WB_START = "2005-01-01"
FALL_WB_DROP = ("2008-07-01", "2010-06-01")
FALL_WB_POST = ("2010-07-01", "2026-02-01")
FALL_WB_NEAR_FOREST_M = 300.0
FALL_WB_ALPHA = 0.05
# fall_decomposition 1.6.0 (Martin, 2026-11-30: "Could it be increased interception"; "make it a pipeline test. The only
# things I can see is that the canopy started to close around those dates"). Each well's Model B (Script 03's form,
# censored, intercept) fitted on RECHARGE_PRE and on RECHARGE_POST; the ratio of the recharge coefficient beta_1, post
# over pre, with a delta-method interval on its log. Increased interception lowers beta_1 under the canopy and not in
# the open. Rules fixed before the run: the INTERCEPTION reading is supported if (I1) the forest wells' log-ratios lie
# below the open wells' (one-sided Mann-Whitney p < RECHARGE_ALPHA) AND (I2) the forest median ratio is below 1 with
# at least RECHARGE_MIN_SHARE_BELOW of forest wells below 1. SUSTAINED is reported beside it: the same I1 on
# RECHARGE_POST_LATE (before the December 2017 clearfell). A well needs RECHARGE_MIN_N fitted months in each window.
RECHARGE_PRE = (None, "2009-06-30")
RECHARGE_POST = ("2010-01-01", "2014-12-31")
RECHARGE_POST_LATE = ("2015-01-01", "2017-11-30")
RECHARGE_MIN_N = 20
RECHARGE_ALPHA = 0.05
RECHARGE_MIN_SHARE_BELOW = 2 / 3
# 1.7.0 (Martin: "They need to be averaged"): each group's geometric mean ratio and forest/open, 95% bootstrap over wells.
RECHARGE_BOOT = 4000
RECHARGE_SEED = 20261201
# fall_decomposition 1.8.0 (Martin, coordinator page 2026-12-03 07:09Z: "Approve the test"). The recharge shift WITHIN one
# hydrogeological cluster, so cover is not confounded with hydrogeology (D-359): the Western Dune's forest wells (C3f)
# against its open wells (C3o), Script 02's Cluster_Label, the same windows and statistics as RECHARGE_*. Rule fixed
# before the run: the canopy reading holds within the cluster if the C3f log-ratios lie below the C3o log-ratios
# (one-sided Mann-Whitney p < RECHARGE_ALPHA) and the C3f median ratio is below 1. Reported beside the whole-forest test.
RECHARGE_WITHIN_FOREST_LABEL = "C3f (Western Dune, forest)"
RECHARGE_WITHIN_OPEN_LABEL = "C3o (Western Dune, open)"
# Scripts 09c 1.11.0 / 09e 2.6.0 (the replacement Paper C; Martin: "we need to examine paper 2 scraping benefit
# range"): CEH36 and its control CEH4 stepped down together in mid-2012 (Script 50d E8f dates CEH4's step 2012-06).
# Each published CEH36 estimate is also computed with the baseline starting after that step - a sensitivity beside
# the published value, never in its place.
SCRAPE_BASELINE_AFTER_STEP = "2012-07-01"
SCRAPE_SUMMER_BASELINE_AFTER_STEP_FIRST_YEAR = 2013
# Script 25 1.45.0: the post-2011 coastal fit without the wells near the April 2015 scrapes (D-344's test, now in the
# pipeline): footprints and the buffer as the 2026-11-26 analysis (post2010_signal.py).
SCRAPES_APRIL_2015_KML = ("ceh36_scrape.kml", "Scrape_A.kml", "Scrape_B.kml")
SCRAPE_NEAR_BUFFER_M = 200.0
# Script 40 1.13.0: a quarter of the near-minus-far fall residual counts as "high" at or above this (the 2006-09
# excess against the transient rises of later wet winters).
STORM_EXCESS_HIGH_M = 0.15

# Script 56 1.0.0 (J-36; Martin 2026-12-02: "c4 findings should be a pipeline step even if its a sentence, all numbers have
# to be traceable fields"): when did the forest respond and the warren not, and the reverse? Groups are D-348's
# (02_cluster_stats.csv, In_Cluster_Level wells; forest = FOREST_CIDS, warren = the rest). Fixed before the run:
# a water year (Oct-Sep, labelled by its ending year) counts when it has FW_MIN_MONTHS_PER_YEAR months; a year is
# flagged when |z| >= FW_K_PRIMARY (FW_K_SENSITIVITY beside it). R1b: forest anomaly regressed on the warren anomaly
# over the D-347 window, the residual's water-year mean over its monthly SD. R3: the Model B residual (Script 22),
# forest group minus warren group, water-year sum, z over the window's water years. Events: the FW_N_WET_WINDOWS
# wettest non-overlapping windows of each FW_WET_WINDOW_MONTHS length of P - PET inside the window, each group's anomaly change.
FW_K_PRIMARY = 1.0
FW_K_SENSITIVITY = 1.5
FW_MIN_MONTHS_PER_YEAR = 9
FW_WET_WINDOW_MONTHS = (3, 6)          # window lengths, each ranked separately
FW_N_WET_WINDOWS = 5
# (key, group A, group B): group names are those Script 56 builds from 02_cluster_stats (forest, forest_noedge, warren,
# warren_dune = C2 + C3o, and C1..C4, C3o, C3f by CLUSTER_SHORT).
FW_PAIRS = (
    ("forest_warren", "forest", "warren"),
    ("c4_dune", "C4", "warren_dune"),
    ("c3f_c3o", "C3f", "C3o"),
    ("forestnoedge_warren", "forest_noedge", "warren"),
)

# Script 48k's winter peaks (SQ-23): the first month scored, and the readings October to March a winter's peak needs.
RAIN_PEAKS_START = "2010-01-01"
RAIN_PEAKS_MIN_MONTHS = 4

# Script 48j (SQ-24, 2026-12-30): the rain gauges within 30 km against RAF Valley. Months, periods and the stand-in rule are
# those the question register fixed before the first run. RAIN_GAUGE_KEYED names the gauges Paper M names (src_id: key, name).
RAIN_GAUGE_SITE = "11446"              # Newborough Forest, the longest rain record on the warren
RAIN_GAUGE_SITE_END = "1983-12-31"
RAIN_GAUGE_KEYED = {"11446": ("newborough", "Newborough Forest"), "11423": ("llanfaglan", "Llanfaglan"), "11441": ("cefni", "Cefni reservoir"),
                    "01165": ("bangor", "Bangor"), "11471": ("bangor_town", "Bangor Town Hall")}
RAIN_GAUGE_MIN_MONTHS = 36             # months shared with Valley a gauge needs to enter the table
RAIN_GAUGE_STANDIN_MONTHS = 60         # months shared with Newborough Forest a stand-in needs
RAIN_GAUGE_BETTER_BY = 0.10            # the rule's cut in the monthly error
RAIN_GAUGE_YEAR_MONTHS = 10            # shared months a plotted year needs
RAIN_GAUGE_LOW_M = 60.0                # m OD: the low-ground gauges
RAIN_GAUGE_PERIODS = {"1961-83": ("1961-01-01", "1983-12-31"), "1989-96": ("1989-01-01", "1996-12-31"), "1998-2000": ("1998-01-01", "2000-12-31"),
                      "2005-09": ("2005-01-01", "2009-12-31"), "2010-17": ("2010-01-01", "2017-12-31"), "2018-25": ("2018-01-01", "2025-12-31")}
RAIN_GAUGE_PERIOD_SHARE = 2 / 3
RAIN_GAUGE_HOME_SHARE = 0.9            # days a month needs at the author's station IANGLESE3 (D-278) to be compared
RAIN_GAUGE_N_BOOT = 2000
RAIN_GAUGE_SEED = 24

# The rain that drives every model (utils/warren_rain.py): MIDAS src_ids of the gauge that times it and the one that sets its total.
WARREN_RAIN_TIMING = "11423"           # Llanfaglan
WARREN_RAIN_TOTAL = "11446"            # Newborough Forest
WARREN_RAIN_TOTAL_END = "1976-12-31"   # from 1977 it reads low against every neighbour (Martin, 2026-12-30), so its later years are not used

# Script 48k (SQ-25, 2026-12-30): the main tests re-run on two other rains: RAF Valley's as it stands (None), and Cefni
# reservoir's (MIDAS src_id), the check that a result does not hang on one gauge. The tolerances are SQ-25's rule.
RAIN_CHECKS = {"valley": None, "cefni": "11441"}
RAIN_CHECK_TOL = 0.02
RAIN_CHECK_AGAINST = 0.05
RAIN_CHECK_OPEN_1989 = ("nw3", "nw4", "nw5", "nw6", "wmc2")      # the open wells of the 1989-96 record that the hindcast scores
RAIN_CHECK_FOREST_1989 = ("nw9", "nw11", "wmc3")                 # and the forest ones

# Script 26e (SQ-26, 2026-12-30): where the 2009 fall started, and the 2008 erosion. The rules are the register's.
FALL_ORIGIN_MIN_DIST_M = 50.0              # distances are floored here before the log
FALL_ORIGIN_GRID_M = 150.0                 # spacing of the grid the free centre is looked for on
FALL_ORIGIN_GRID_BOX = (239500, 243600, 361800, 366000)    # its limits (E, E, N, N; British National Grid)
FALL_ORIGIN_POST_YEAR = 2010               # the springs after the fall begin here
FALL_ORIGIN_MIN_POST_SPRINGS = 8           # and a well needs this many
FALL_ORIGIN_LASTING_M = 0.2                # a lasting fall: this far below the same month's mean of 2006-08,
FALL_ORIGIN_LASTING_N = 6                  # at this many readings running
FALL_ORIGIN_MIN_DATES = 8                  # wells a dating needs
FALL_ORIGIN_GAIN = 0.10                    # a source beats another if its left-out error is this much smaller
FALL_ORIGIN_BOOT, FALL_ORIGIN_SEED = 1000, 2609
FALL_ORIGIN_NAMED_WELL = "ceh3"            # the well Martin named the place by
FALL_ORIGIN_SHORE_HALF_M = 150.0           # the shore beside a place: this far either side of its nearest point
FALL_ORIGIN_BETWEEN_M = 600.0              # wells between the centre and the shore are looked for within this distance
FALL_ORIGIN_SEEN_BY = "2010-04-30"         # the fall was there by the spring of 2010
FALL_ORIGIN_CLEARED_FROM = "2012-05-26"    # the last image that still shows the shore forest standing (Script 50d)

# Script 48l (SQ-27, 2026-12-30): Paper M's tests with the fixed floor at PAPER_M_FLOOR_M. Each test: its name, its unit (m = a level
# error, judged by size) and the report-number keys of the balance level, the fixed floor and the floor at mean high water.
PAPER_M_FLOOR_TESTS = (
    ("fitted before 2018, run after", "NSE", "modelab_nse_fwd_B_median_open43", "modelab_nse_fwd_A_median_open43", "modelab_nse_fwd_M_median_open43"),
    ("fitted from 2018, run before", "NSE", "modelab_nse_rev_B_median_open43", "modelab_nse_rev_A_median_open43", "modelab_nse_rev_M_median_open43"),
    ("fitted on 24 months before 2018", "NSE", "reclen_nse_fwd_B_median_L24_open43", "reclen_nse_fwd_A_median_L24_open43", "reclen_nse_fwd_M_median_L24_open43"),
    ("fitted on 24 months after 2018, run before", "NSE", "reclen_nse_rev_B_median_L24_open43", "reclen_nse_rev_A_median_L24_open43", "reclen_nse_rev_M_median_L24_open43"),
    ("1989-96", "NSE", "ccw_1930_open_nse_median_B", "ccw_1930_open_nse_median_A37", "ccw_1930_open_nse_median_AMHW"),
    ("1989-96, level", "m", "ccw_1930_open_bias_m_median_B", "ccw_1930_open_bias_m_median_A37", "ccw_1930_open_bias_m_median_AMHW"),
    ("2005-09", "NSE", "hc0509_1930_open_nse_median_B", "hc0509_1930_open_nse_median_A37", "hc0509_1930_open_nse_median_AMHW"),
    ("2005-09, level", "m", "hc0509_1930_open_bias_m_median_B", "hc0509_1930_open_bias_m_median_A37", "hc0509_1930_open_bias_m_median_AMHW"),
    ("Ranwell 1951-53, three headline pairings", "NSE", "ranwell_hindcast_nse_median_open43", "ranwell_hindcast_nse_median_model_a_open43", "ranwell_hindcast_nse_median_mhw_open43"),
    ("Ranwell 1951-53, open-ground pairings", "NSE", "ranwell_hindcast_nse_median_all_pairings_open43", "ranwell_hindcast_nse_median_all_pairings_model_a_open43", "ranwell_hindcast_nse_median_all_pairings_mhw_open43"),
)
PAPER_M_FLOOR_RULE = ("fitted on 24 months before 2018", "2005-09, level", "Ranwell 1951-53, three headline pairings", "Ranwell 1951-53, open-ground pairings")
PAPER_M_FLOOR_SWEEP = (1.3, 2.2, 2.7, 3.0, 3.7, 6.0)      # depths whose split scores the paper quotes (Script 50b's sweep)
PAPER_M_FLOOR_LEVEL = 0.03      # two results this close are level (NSE, or metres)
PAPER_M_FLOOR_FILES = (         # the tables and figures Paper M shows from the working copy; the figures are those that draw the fixed floor
    "08_lcsc_model_stats.csv", "08_perwell_nse.csv", "44_04_hindcast_metrics.csv", "48g_01_forest_per_well.csv", "50_68_pastas_verdicts.csv",
    "08_lcsc_07_wellset_mean_free_run_open43.png", "08_lcsc_07_wellset_mean_free_run_forest.png", "39_04_hindcast_open_ground.png", "39_04_hindcast_forest_link.png", "39b_04_hindcast_open.png",
    "39b_05_long_record.png", "44_07c_hindcast_paper_open43.png", "48_12_water_budget_balance.png", "48_14_floor_depth_open43.png",
    "50_06_record_length_paper_open43.png", "50_56_split_model_b_open43.png", "50_56_split_model_b_forest.png", "50_61_projection_by_pet_method_open43.png",
    "51_10_gap_fill_nearest_open43.png",
)

# Script 48q (2026-12-31, SQ-36): the yearly rainfall Ranwell (1959, Fig. 2) prints beside his bars, mm, against which the values read off the
# bars are checked (data/RANWELL_PROVENANCE.md).
RANWELL_PRINTED_ANNUAL_MM = {1950: 1037.0, 1951: 987.0, 1952: 707.0, 1953: 690.0}

# Script 48p (2026-12-31): the periods whose weather Paper M sets out before its results. Key: (label, first month, last month, shade). The
# shades are those of Script 39b's long-record figure, so that the two can be read together.
WEATHER_PERIODS = {
    "ranwell":   ("1951\u201353", "1951-01", "1953-12", "#9ecae1"),
    "ccw":       ("1989\u201396", "1989-01", "1996-12", "#fdd0a2"),
    "start":     ("2005\u201309", "2005-03", "2009-12", "#b2dfa8"),
    "before2018": ("2010\u201317", "2010-01", "2017-12", "0.93"),
    "after2018": ("2018\u201326", "2018-01", "2026-02", "0.80"),
}
WEATHER_WINTER_MONTHS = (11, 12, 1, 2, 3)      # as the UKCP18 seasons of the projections are applied
WEATHER_SUMMER_MONTHS = (5, 6, 7, 8, 9)
WEATHER_DRIEST_SUMMERS_N = 8                   # how many of the driest summers are looked up by period (as many as 1989-96 has years)
