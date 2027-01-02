"""
26_van_willegen_msl.py — Five-year mean spring water level (MSL5), the dune-slack vegetation metric of van Willegen et al. (2025).
======================

Five-year mean spring water level (MSL) — the dune-slack vegetation metric
established by van Willegen et al. (2025) as the best-performing predictor
of Ellenberg EbF community response.

Method (van Willegen et al. 2025, Ecological Indicators 170, 113016):

  * Spring window  : the readings DATED March, April and May — in this
                     pipeline's end-of-month labelling the months
                     config.MSL_SPRING_MONTHS = (2, 3, 4) (D-189; verified
                     exact against the paper's own per-quadrat series)
  * Annual MSL_y   : unweighted mean of those three readings in hydrology
                     year y. Hydrology year y runs from 1 Jun y-1 to 31 May y
                     (paper's "hydrology year B", their default).
  * MSL5(end=y)    : unweighted mean of {MSL_{y-4}, MSL_{y-3}, ..., MSL_y}.
  * MAX_y / MAX5   : annual maximum water level over the same hydrology
                     year, and the 5-year mean of those. The paper notes
                     MAX performed similarly to MSL but was dispreferred
                     because topography can truncate or enhance peaks at
                     individual slacks. Carried here as a secondary metric.

Sign convention: water level is expressed in the depth-below-ground frame
to match the paper (negative = below ground surface). The pipeline's raw
series is ALREADY in that frame: 01_wells_clean.csv carries the master's
`depth from surface` values (level = upstand - dip), a signed height relative
to the ground surface. No conversion is applied.

2026-08-08: the previous header claimed the raw series was depth-below-pipe-top
and applied `level_bg = level_pipe + Upstand_m`. That was wrong — the upstand is
applied by the master on export, so this added it a second time. v1.6.0 removes
the duplicate `_m_pipe` columns entirely: every level here is ground-referenced
and carries a single `_m_bg` name. Per GEOMETRY_ARCHITECTURE_SPEC.md.

Strictness (per scoping decision 2026-05-20):
  * MSL_MIN_MONTHS_PER_SPRING = 3 — all three spring readings must be
    present; one-month interpolation (S.1 limit=1) is allowed to count.
  * MSL_MIN_YEARS_IN_WINDOW   = 5 — all five annual MSLs must be valid for
    the 5-year mean to be reported.

Outputs (DIR_26 / "26_van_willegen_msl/"):
  * 26_msl_annual_per_well.csv      Per (well, hydro_year) annual MSL, MAX, MIN
  * 26_curreli_min_per_well.csv     Rolling mean of the annual minimum per well (D-190)
  * 26_curreli_min_per_cluster.csv  ... cluster-mean, one row per (cluster, window_years, end)
  * 26_curreli_min_cluster_threshold_summary.csv  Table 20: SD15b/SD16 counts on that series
  * 26_msl_5yr_per_well.csv         Per (well, end_year) MSL5, MAX5
  * 26_msl_5yr_per_cluster.csv      Cluster-mean trajectory
  * 26_msl_5yr_latest_per_well.csv  Most-recent valid MSL5, used for the map
  * 26_msl_5yr_map.png              IDW-interpolated MSL5 surface
  * 26_equilibrium_wetness_index_per_well.csv
                                    Per-well equilibrium wetness index (EWI):
                                    steady-state spring level from the SSM
                                    coefficients under long-term mean climate
                                    (reference + extended network tiers)
  * 26_ewi_msl5_comparison.csv      Per-well observed vs EWI-predicted MSL5
                                    (calibrated MSL5 = a + b·EWI) with residuals
                                    and in_van_willegen flag — the weighable
                                    prediction table (report §4.8.5)
  * 26_ebf_comparison.csv           Per-piezometer Ellenberg-F with MSL5 and EWI
                                    predictions (v1.3.3; external input required)
  * 26_ebf_prediction_scatter.png   Three-panel EbF scatter — report Fig XX
                                    (v1.3.3; external input required)
  * 26_metric_diagnostics_per_well.csv
                                    Per-well window sensitivity and index
                                    precision (v1.4.0): interannual spring SD,
                                    lag-1 autocorrelation against its AR(1)
                                    expectation, MSL5 window standard error and
                                    realised spread, and the EWI standard error
  * 26_index_precision_by_cluster.csv
                                    The same rolled up per cluster, under both
                                    network scopes (reference / all)
  * 26_report_numbers.csv           Scalar statistics cited in §4.8.6 / §6.9,
                                    including the ewi_msl5_* calibration
                                    constants (v1.5.0)
  * 26_table_s7_1_ewi_per_well.csv  Display-formatted per-well EWI / MSL5
                                    reconstruction — Supplementary Table S7.1
                                    (v1.5.0); paste into the ODT via Paste
                                    Special > Unformatted text
  * 26_table_s7_1_ewi_per_well.md   The same table rendered for review (v1.5.0)
  * 26_metric_diagnostics.png       Two-panel diagnostic — report Fig XX
  * 26_msl_5yr_trajectory.png       Cluster MSL5 trajectories (no community
                                    levels drawn, D-293, D-296)
  * 26_msl_5yr_quadrat_wells.png    Per-well trajectories at van-Willegen
                                    co-located quadrat wells (calibrated set)
  * 26_msl_results.txt              Run transcript

References
----------
van Willegen, L., Wallace, H., Curreli, A., Dwyer, C., Ratcliffe, J.,
Jones, D. L., Williams, G., Hollingham, M., & Jones, L. (2025).
Five-year carry-over effects in dune slack vegetation response to
hydrology. Ecological Indicators, 170, 113016.
https://doi.org/10.1016/j.ecolind.2024.113016

Curreli, A. et al. (2013) — SD15b/SD16 minima, applied to the annual-minimum series.

Denning, L., Pugh, M., Pitts, V. et al. (2024) The Sand Dune Managers Handbook,
Version 2, Table 2 — SD15b/SD16 mean spring levels, drawn on the MSL5 figures
(config.HB_SOURCE; D-242).

"""
# 2026-07-19: figure saves routed through render_utils.render_figure (A4 dpi cap)

from __future__ import annotations

__version__ = "1.42.0"  # 2026-12-31 (changelog 2026-12-31c; Martin 2026-12-31: "go ahead with T-R on that basis and correct the 1/B3 [approximations] where necessary"): t_R_months and t_R_months_model_a: t_R is -1/ln(1 - beta_3), the exact monthly e-folding time (utils.model_utils.efold_from_beta3), no longer its small-beta_3 approximation 1/beta_3. Column and key names unchanged. Was "1.41.0"  # 2026-12-08 (T-63; Martin 2026-12-08, card: "1. Release the spring rows on the regression test, listing SD14c and SD14d as outside 2 SE"): the spring rows (msl_annual, msl5) are released for the per-quadrat assignments (top, agree; SPRING_RELEASE_ON_REGRESSION) on the regression reproduction, each row carrying released_on and repro_status (within 2 SE / outside 2 SE / not in Table 4); the group assignment stays withheld. Was "1.40.0"  # 2026-12-08 (T-63; Martin 2026-12-08: "add the Curreli regression test"): Pass 7e also rebuilds Curreli's route to the four-year values - the four-year mean regressed on hydrological year 2011 (her "2010") at the matched piezometers that have both, the line used where only 2011 exists - and tests it against Table 4 the same way (method column; community_ref_reg_* keys). Reported beside the measured test; the spring-row gate stays on the measured test. Additive. Was "1.39.0"  # 2026-12-08 (T-63, Note S12; Martin 2026-12-08: "Laurence has released it: build the Script 26 pass for 2010 now (the input goes into the private data folder like Ecohydrology_dataset.xlsx)"): Pass 7e, community_reference_values() - per NVC community the four-year mean annual minimum and maximum over hydrological years 2007-2010 at Curreli's 2010-classified quadrats (each quadrat its piezometer less its Pass 7b datum offset), set against Curreli et al. (2013) Table 4 (utils/curreli_table4.py); the annual and five-year mean spring level per community for each assignment whose reproduction passes (S12.5). Writes 26_community_reference_values.csv and community_ref_* keys. The per-quadrat classes are a private input (data/curreli_2010_nvc_quadrats.txt); the pass skips without them. Additive: no existing output moves. Was "1.38.0"  # 2026-11-27 (D-349 (1), (8)): the extended-tier fits state D-347's window (start=RECORD_FIT_START, the cut fit_ssm made silently before); the EWI open-dune scope leaves out the edge wells (cluster_series.is_edge) in place of LANDCOVER_SET_ASIDE_WELLS. Was "1.37.0"  # 2026-11-27 (D-348): cluster MSL5, MAX5 and rolling-minimum trajectories, the MSL5-MIN5 cluster pairs and the metric-diagnostic rollup from cluster-level wells (boundary and set-aside reference wells out); EWI open-dune scope by FOREST_CIDS with WMC3 set aside; Method B labels from CLUSTER_LABELS. Was "1.36.1"  # Hollingham (2026) — 2026-11-26 (D-347): C3's label is "C3 (Western Dune)".
# 1.36.0  # Hollingham (2026) - 2026-11-13 (J-9 phase 3, first step; Martin 2026-11-13 "Yes to both
#   questions"). The full EWI standard error (EWI_se_m_full, ewi_se_mm_full) carries the alpha-beta_3 covariance,
#   cov = corr_alpha_beta_3 * se_alpha * se_beta_3 (reference wells: Script 03 1.32.0's corr_alpha_beta_3; extended wells:
#   fit_ssm(with_corr=True) here); new column corr_alpha_beta_3, new key ewi_n_wells_se_alpha_beta3_cov. The beta_3-only
#   SE and the index itself do not move.
# 1.35.0  # Hollingham (2026) - 2026-11-13 (D-332, J-9 phase 2b; Martin 2026-11-12 "Model B, A beside").
#   The persistence diagnostic's headline quantities are Model B: t_R_months = 1/beta_3 and beta_2 from the base (Model
#   B) columns, so the spring-SD partial correlations, rho_lag1_vs_tR, beta2_vs_tR and the extended-tier beta_3
#   precision keys carry Model B (the beta_2 / recession-time reading reverses). Model A's same quantities sit beside
#   them as *_model_a columns (t_R_months_model_a, beta_2_model_a, beta_3_model_a, se_beta_3_model_a,
#   rel_se_beta_3_model_a) and *_model_a report numbers. The docstring's finding 2 now says the reading is form-dependent.
# 1.34.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). The equilibrium wetness index is
#   Model B: h_disp_eq = (b1*P - b2*PET + alpha)/b3, EWI = h_disp_eq - DRAINAGE_DATUM, i.e. the equilibrium level above
#   Model B's implied datum (03 implied_datum_m); reference wells read Script 03's Model B columns, extended wells are
#   fitted with fit_ssm(intercept=True); a well whose implied datum is not below ground has no EWI and is counted
#   (ewi_n_wells_model_b_excluded_datum). The reference SE back-out uses 4-parameter dof (n - 4) and the full SE adds
#   alpha's term (alpha-beta_3 covariance not carried: 03 does not publish it). Model A beside it: EWI_m_bg_model_a /
#   beta_*_model_a columns, ewi_msl5_*_model_a, the Ellenberg-F row EWI_annual_model_a and ebf_*_model_a keys. The
#   persistence diagnostics' Model A quantities (beta_3, se_beta_3, t_R_months, rho_ar1_expected_model_a) read the
#   *_model_a columns, so they do not move; so does their beta_2, which the partial correlations pair with t_R_months.
# 1.33.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.33.0  # Hollingham (2026) - 2026-11-03 (Martin 2026-11-03 "Let's add it"). Pass 7d, a
#   sensitivity: the EWI open-dune calibration refitted on each well's latest MSL9, both calibrations on the wells
#   carrying both metrics, and Ellenberg-F against MSL9 (ewi_msl9_*, ebf_msl9_*). No existing output moves.
# 1.32.0  # Hollingham (2026) - 2026-11-03 (D-296 retirement pass; Martin 2026-11-03 "b"). Retired, as
#   nothing cites them since the D-296/D-297 documents: Pass 3e (26_curreli_min_well_bands.csv, curreli_min4_wells_*);
#   the threshold counts of the cluster summary (n_windows_below_SD15b/SD16; the file and its levels stay, Table 20
#   reads them); MSL9 against the handbook communities (26_msl9_community.csv, the nearest-community and band numbers,
#   26_msl9_trajectory.png with its band edges) - the MSL9 series, per well and per cluster, stays, with msl9_*_c{k}_m
#   at the handbook and latest window-ends; Pass 6b, MSL5 and EWI against the handbook mean spring levels
#   (26_msl5_handbook_counts.csv, msl5_hb_*, ewi_msl5_hb_*). Pass 7c (the quadrats) and Table S7.3 are unchanged.
# 1.31.0  # Hollingham (2026) - 2026-11-03 (D-297; Martin 2026-11-03 "yes include the quadrat table in the
#   supplementary materials"). Supplementary Table S7.3 from Pass 7c: per quadrat, the four-year mean annual minimum on
#   quadrat ground at Curreli's window and at the latest window-end, with its SD15b/SD16 band at each
#   (26_table_s7_3_quadrat_community_levels.csv and 26_table_s7_3_quadrat_community_levels.md). Display strings only; no value moves.
# 1.30.0  # Hollingham (2026) - 2026-11-02 (D-297; Martin 2026-11-02 "Curreli and van Willgen wells are on
#   the slack floor near the quadrats"; "amendment as above"). Pass 7c: the community comparison where the floor is
#   surveyed. Each van Willegen quadrat's four-year mean annual minimum on its OWN ground: the pipeline level at its
#   piezometer less the quadrat's datum offset (Pass 7b, Table S7.2: pipeline minus published, fixed per quadrat),
#   banded against SD15b/SD16 (utils.community_bands) at every window-end. Writes 26_curreli_min_quadrat_bands.csv
#   and curreli_quadrat_* report numbers at Curreli's own window (config.CURRELI_WINDOW_END_YEAR) and at the latest
#   window-end. Additive; nothing else moves.
# 1.29.0  # Hollingham (2026) - 2026-11-01 (D-294; Martin 2026-11-01 "state the rule as stated"). Pass 3e:
#   the Curreli levels are compared WELL BY WELL. Each well's four-year mean annual minimum (Pass 3c, the D-190
#   quantity) is banded against SD15b/SD16 (utils.community_bands) at every window-end from TRAJECTORY_START_YEAR,
#   counted by cluster and for all wells -> 26_curreli_min_well_bands.csv and curreli_min4_wells_* report numbers.
#   The cluster-mean threshold summary (Table 20's source) is still written and retires with the document batch.
# 1.28.0  # Hollingham (2026) - 2026-11-01 (T-131, D-293; Martin 2026-11-01 "Keep 2014, report bands, move the
#   msl 5 section to msl 9, as listed"). MSL9 against the handbook as BANDS, not nearest community: the community means
#   bunch within a few cm, so the edges are config.MSL9_BAND_COMMUNITIES (SD15b, SD16, dune grassland; levels read from
#   HB_COMMUNITY_TABLE). msl9_band() / msl9_band_counts(); 26_msl9_community.csv gains `band`; msl9_{basis}_n_band_*
#   and msl9_{basis}_c{k}_n_band_* report numbers. 26_msl9_trajectory.png draws only the band edges. The handbook mean
#   spring levels leave the MSL5 trajectories (both MSL5 figures): they are nine-year means, so the comparison moves to
#   MSL9. msl5_hb_* counts still written, no longer quoted (D-293). Nothing else moves.
# 1.27.0  # Hollingham (2026) - 2026-10-30 (T-131, D-291; Martin 2026-10-30 "Put MSL9 in script 26",
#   "the same spec as the June handbook. Otherwise, we use 7 out of 9", "Use the vegetation table from the second edition",
#   "go ahead with the spec as outlined"). Pass 4b: MSL9, the handbook's nine-year mean spring level, as a rolling series
#   beside MSL5 (rolling_5yr with config.MSL9_WINDOW_YEARS / MSL9_MIN_YEARS_IN_WINDOW; the spring and hydrology year
#   are MSL5's). Writes 26_msl9_per_well.csv (MSL5_EXCLUDED_WELLS flagged, as for MSL5), 26_msl9_per_cluster.csv
#   (fixed effects, D-202), 26_msl9_community.csv (every included well at the handbook window,
#   config.MSL9_HANDBOOK_WINDOW_END, and at the latest network window end, against the whole of
#   config.HB_COMMUNITY_TABLE: the community whose MSL is nearest and the difference) and 26_msl9_trajectory.png;
#   msl9_* report numbers. Asserts HB_COMMUNITY_TABLE agrees with HB_SD15b_* / HB_SD16_*. MSL5 and every other
#   output unchanged.
# 1.26.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the Edge-well MSL5 deepening after the clearfell, each cluster's wettest/driest
#   headline Curreli rolling minimum since MSL_TRAJECTORY_START_YEAR, the early-window cluster well
#   counts and the reference-cluster EWI:MSL5 SE-ratio range; new rows in 26_report_numbers.csv:
#   msl5_edge_deepening_{y}_{min,max}_m (utils.clearfell_common.EDGE_WELLS, felling hydro year to
#   the next), curreli_min{w}_c{k}_{min,max}_m, msl5_early_nwells_c{k}_{min,max} with
#   msl5_early_{first,last}_window_end, ewi_msl5_se_ratio_beta3_{min,max}. No existing output moves.
# 1.25.0  # Hollingham (2026) - 2026-10-06 (spec NRG_spec_handbook_levels_2026-10-06, D-242).
#   The spring-level figures (26_msl_5yr_trajectory.png, 26_msl_5yr_quadrat_wells.png) draw the
#   Sand Dune Managers Handbook v2 mean spring levels (config.HB_SD15b_MSL / HB_SD16_MSL, March-May
#   means, the footing of MSL5) in place of the Curreli minima, which were the basis mismatch T-59
#   asked about. Curreli stays on the minimum series (Pass 3c, Table 20). The MSL5 map is unchanged
#   (no reference lines; its colour scale still centres on SD15b). New output
#   26_msl5_handbook_counts.csv: wells (latest window-end), five-year windows (all window-ends) and
#   the calibrated EWI, each above the SD15b level, between the two and below the SD16 level, per
#   cluster and network; headline counts join 26_report_numbers.csv as msl5_hb_* / ewi_msl5_hb_*.
#   No existing output value moves.
# 1.24.0  # Hollingham (2026) - 2026-10-01 (D-221). The persistence the drainage term
#   predicts is now the exact discrete-time AR(1) lag-12 autocorrelation, (1 - beta_3)**12, for Model B
#   (rho_ar1_expected) and Model A (rho_ar1_expected_model_a). exp(-12 beta_3) was its continuous-time
#   approximation, always slightly higher, and implied a reversion time of 1/beta_3, not the
#   mean-reversion time -1/ln(1 - beta_3) of D-218 that t_efold_B_months already reports (Martin
#   2026-10-01: "switch"). Median Model B 0.170 -> 0.147, Model A 0.453 -> 0.441; no well moves more
#   than about 0.02. Figure 26_metric_diagnostics panel (a) relabelled to match, and "memory"
#   wording retired here as in the documents (D-218). No other output moves.
# 1.23.0  # Hollingham (2026) - 2026-10-01 (D-216). The year-to-year persistence the
#   drainage term predicts, rho_ar1_expected = exp(-12 beta_3), is read from MODEL B, whose beta_3 is
#   datum-free (D-109; Martin 2026-09-30: persistence of memory is the case for Model B). Reference
#   wells take beta_3_B from 03_16_model_b_persistence.csv (the comparison window, the basis their
#   Model A beta already has); extended wells are fitted with fit_ssm(intercept=True) beside their
#   Model A fit. Also (Martin 2026-10-01: "the legend is not clear, you cant tell which line is which")
#   the trajectory figure labels its lines directly: each intervention line carries its name at the
#   top (the 2015 scrape and the 2023 re-scrape shared one colour and a legend of short dash
#   samples); the SD15b / SD16 lines are neutral grey, dashed / dotted, named on the line (they were
#   green and red beside the green C2 and red C3); each cluster is named at the right of its line.
#   Model A's expectation stays as rho_ar1_expected_model_a (t_R_months stays 1/beta_3_A), and the
#   cluster rollups and report numbers carry _model_a twins. The docstring's reading changes from "each
#   winter resets a long memory" to "the memory is about half a year, so springs are near-independent".
# 1.22.0  # Hollingham (2026) - 2026-09-30. 26_report_numbers.csv gains the scrape-pair
#   MSL5 summary (report9 SS4.5.4): msl5_scrape_pair_{treatment,control}_{min,max,mean}_m and
#   msl5_scrape_pair_gap_{min,max,mean}_m (treatment minus control) over window-ends
#   config.MSL5_SCRAPE_PAIR_FIRST_WINDOW_END to the last before SCRAPING_DATE_2_ISO, and
#   the span (msl5_scrape_pair_first/last_window_end). From per_well; no other output moves.
# 1.21.0  # Hollingham (2026) - 2026-09-30. msl5_pct_annual_valid_with_interp and
#   msl5_pct_windows_with_interp join 26_report_numbers.csv beside their counts (report8 SS3.7.5 quotes
#   the shares; proof queue). No other output moves.
# 1.20.1  # Hollingham (2026) - 2026-09-29. T-96 batch 2: the wet-step window-end reads
#   config.MSL5_WET_STEP_WINDOW_END (named for this use, report9 SS4.8.2) instead of borrowing
#   max(config.ENVELOPE_RECENT_WET_YEARS); same value, keys and values unchanged.
# 1.20.0  # Hollingham (2026) - 2026-09-29. T-96: 26_report_numbers.csv gains the report9
#   §4.8.3 / §4.8.4 quantities that were row differences or row counts: MSL5 map coverage
#   (msl5_n_wells_any_window, msl5_n_wells_mapped, msl5_mapped_latest_window_end,
#   msl5_n_wells_mapped_at_latest_window_end); pairwise cluster gaps at the latest common
#   window-end on MSL5 and on the headline rolling minimum (msl5_gap_c{i}_c{j}_m,
#   curreli_min_gap_c{i}_c{j}_m, *_gap_window_end); each cluster's largest shortfall below
#   SD16 (curreli_min_max_below_sd16_m_c{k} and its window-end); the MSL5 step as the wet
#   2023-24 year enters the window (msl5_wet_step_mm_c{k}, msl5_wet_step_window_end, from
#   config.ENVELOPE_RECENT_WET_YEARS); and Ellenberg-F against each SSM coefficient
#   (ebf_r_beta_*, ebf_coef_max_abs_r[_coefficient], ebf_coef_n). Emit-only; no output changes.
# 1.19.0  # Hollingham (2026) - 2026-09-28. Follows config 1.71.0: the van Willegen roster
#   is 20 wells for 17 stations (T41a-d all in; none location-only), so the EWI generalization split,
#   quadrat-well trajectories, Curreli check and coverage list take all four T41 wells, and the map
#   draws 20 diamonds. Coverage line prints the location-only list only when it is non-empty.
#   D-207: the hydrology year is bucketed May..Apr (config.MSL_HYDRO_YEAR_START_MONTH = 5), the
#   readings dated 1 June..31 May, as van Willegen's dataset; intervention DATES map through
#   config.MSL_HYDRO_YEAR_START_MONTH_DATED. Moves MAX/MIN and the Curreli annual-minimum outputs.
#   The quadrat-well Curreli check reads Curreli's own window (config.CURRELI_WINDOW_END_YEAR = hydro
#   years 2007-2010), not the earliest window with any well (end 2009, 4 wells; report9 quoted a mix).
#   Quadrat-wells figure: labels spread by relaxation about their line ends (no collisions with 20
#   wells), figure height 7 in.
# 1.18.0  # Hollingham (2026) - 2026-09-28. Numeric uses of the van Willegen roster
#   (quadrat-well trajectories, EWI in_van_willegen split, Curreli quadrat-well check, coverage list)
#   use VW_NUMERIC_WELLS, which leaves out config.VW_LOCATION_ONLY_WELLS (T41b): T41b only marks where
#   the T41 station lies, and its record is not van Willegen's (Martin). The map keeps all 17 diamonds.
# 1.17.0  # Hollingham (2026) - 2026-09-28. Emits the equilibrium-index
#   generalization pair: RMSE and n on the open-dune wells outside and inside the van Willegen set
#   (ewi_msl5_rmse_mm_non_vw_open_dune / _vw_open_dune, with _n_), printed only until now. With T41b in
#   the roster (config 1.69.0) they read 80 mm on 44 wells and 63 mm on 17. Emit-only.
# 1.16.0  # Hollingham (2026) - 2026-09-28. T-91: added report-number emits
#   (no analysis change) - ewi_msl5_forest_holdout_{n,rmse_mm,mean_bias_mm},
#   ewi_msl5_open_dune_max_abs_residual_mm, msl5_n_annual_total,
#   spring_sd_mm_median_c{1..5}, and method_ab_{mean_abs_diff_m,max_abs_diff_m,
#   max_abs_diff_cluster,max_abs_diff_window_end,n_pairs} - all written to
#   26_report_numbers.csv so the report/Methods Supplement sentences quoting
#   them bind to a citation row.
#
# 1.15.0  # Hollingham (2026) — 2026-09-26. D-202 applied (Martin: "Apply option a"):
#   the cluster trajectories are fixed-effects series (utils.cluster_series), each well held at its
#   own level, so wells joining the network (C2 5 -> 20 wells at window-end 2015; C5's extended
#   wells from 2020) no longer move the cluster value. MSL5_m_bg_mean / MAX5_m_bg_mean (Method A)
#   and MINw_m_bg_mean now carry the fixed-effects value; the plain mean is kept beside them as
#   *_plain_mean. Method B is NOT changed: it exists to sit on exactly the series the SSM
#   coefficients are fitted to (03_regional_averages), which Script 11's Tool A and Script 26b
#   share, and D-004 keeps that series. Where every member reports (window-ends 2024-25) the
#   Method A values are unchanged to within 0.03 m.
# 1.14.0  # Hollingham (2026) — 2026-09-22. T-64: Pass 3d emits the MSL5-versus-
#   annual-minimum cross-check the Methods Supplement (S.18, "Empirical relationship to
#   summer minima") had carried from an unrecorded verification run: the per-well
#   Pearson r between annual MSL and the annual minimum, the r between MSL5 and the
#   five-year mean annual minimum (MIN5, the D-190 sensitivity window) over window-ends
#   from MSL_TRAJECTORY_START_YEAR with the mean and SD of (MIN5 - MSL5), and the
#   per-cluster pair at the latest common window-end (26_msl5_vs_min5_per_cluster.csv;
#   msl5_min5_* in 26_report_numbers.csv). MIN5 is the hydrological-year minimum, not a
#   summer-window statistic, so the passage's "5-yr SM5" becomes "five-year mean annual
#   minimum". No analysis changes elsewhere.
# 1.13.0  # Hollingham (2026) — 2026-09-21. D-190: the Curreli SD15b/SD16
#   reference values are four-year means of the annual MINIMUM (Curreli 2013 Table 4),
#   not spring means, so Table 20 and Figure 44 are rebuilt on that quantity. Pass 1
#   adds the per-well annual minimum over the same 1 June-31 May hydrological year
#   (MIN_m_bg, admitted only with every SUMMER_MINIMUM_MONTHS month present); new
#   Pass 3c rolls it over config.CURRELI_MIN_WINDOW_YEARS (headline) and each
#   CURRELI_MIN_WINDOW_SENSITIVITY_YEARS length, aggregates per cluster, and writes
#   26_curreli_min_per_well.csv, 26_curreli_min_per_cluster.csv and
#   26_curreli_min_cluster_threshold_summary.csv (Table 20 source; MSL5 carried as a
#   reference column with no threshold count). msl5_cluster_threshold_summary() and
#   26_msl_5yr_cluster_threshold_summary.csv retire. MSL5_EXCLUDED_WELLS is NOT
#   applied to the minimum series: D-146 scopes it to the MSL5 analysis, and an
#   observed trough is not an SSM product.
# 1.12.0  # Hollingham (2026) — 2026-09-21. Pass 7b and Table S7.2 are PER QUADRAT
#   (van Willegen publish one series per vegetation quadrat, each an exact constant
#   shift of the dipwell's readings); vw_repro_n_quadrats and
#   vw_repro_quadrat_relief_max_mm join the report numbers, the single-offset
#   contrast key goes. Runs under config.MSL_SPRING_MONTHS = (2, 3, 4) (D-189), the
#   paper's own month labelling, so the residual is expected at the rounding floor.
# 1.11.0  # Hollingham (2026) — 2026-09-21. Supplementary Table S7.2: the fixed
#   dipwell-versus-quadrat datum offset per van Willegen piezometer, from Pass 7b
#   (26_table_s7_2_vw_datum_offsets.csv and its .md twin) — so a reader can compare a level here
#   with one referenced to quadrat ground rather than be warned off it (Martin).
# 1.10.0  # Hollingham (2026) — 2026-09-21. Pass 7b: the pipeline's MSL5
#   against van Willegen et al.'s published five-year spring levels at their
#   piezometers (26_vw_reproduction_per_pair.csv; vw_repro_* in 26_report_numbers.csv).
#   The datum offset is fixed PER PIEZOMETER (dipwell ground against quadrat ground);
#   with it removed the series agree to ~11 mm — the figure the abstract and §4.8.3
#   had carried from an unrecorded one-off, now emitted. A single network-wide
#   offset (the first cut of this pass) leaves ~70 mm and is reported for contrast.
# 1.9.0  # Hollingham (2026) — 2026-09-04. Emits three table
#   sources that were computed but never written to CSV:
#   26_msl_5yr_cluster_threshold_summary.csv (Table 1.16: per-cluster MSL5 at the
#   latest window-end plus counts below SD15b/SD16 over window-ends >=
#   MSL_TRAJECTORY_START_YEAR), 26_ebf_prediction_summary.csv (Table 1.17: r/CI,
#   RMSE/CI per metric plus the Williams test) and 26_ebf_band_summary.csv
#   (Table 1.18: A-D match-band well counts). Emission only - the underlying
#   statistics are unchanged and already fed the trajectory and scatter figures.
#   See CHANGELOG_delta 2026-09-04o.
# v1.8.0  # Hollingham (2026) — 2026-08-29. CLEARFELL_DATE rename (T-17).
#   No value changes; verified by re-run against the 2026-08-29 pipeline outputs.
# v1.7.0  # Hollingham (2026) — 2026-08-13
# v1.7.0 (2026-08-13): dead upstand plumbing removed — _ground_offset() and the
#   unused `upstand` parameter of annual_msl_max() (its "reported downstream"
#   comment was false; the EWI block reads Upstand_m independently and is
#   unaffected). MSL5 completeness counts now emitted to 26_report_numbers.csv
#   (msl5_n_annual_valid / _with_interp, msl5_n_windows_admitted / _with_interp)
#   so the report §3.7.5 gap-fill sentence quotes committed numbers.
#   annual_msl_max docstring corrected: months present in the QC record (Script
#   01 single-month gap-fills count as present, tracked via
#   n_interpolated_spring), not "measurements". No numerical output changes.
# v1.6.0 (2026-08-08): duplicate frame columns collapsed.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from scipy import stats

# ── Repo imports ──────────────────────────────────────────────────────────────
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)

from utils import config, paths
from utils.config import RECORD_FIT_START   # 1.38.0 (D-349 (1))
from utils.model_utils import efold_from_beta3, fit_ssm
from utils import curreli_table4 as ct4                     # noqa: E402  (1.39.0, T-63)
from utils.community_bands import CURRELI_SUMMER, band, band_names, band_counts   # D-294 (1.29.0); band 1.30.0
from utils.map_utils import (
    load_dem_hillshade,
    add_idw_surface,
    add_kml_features,
)
from utils.render_utils import render_figure
from utils.cluster_series import fixed_effect_series

# ── Output paths ──────────────────────────────────────────────────────────────
# All paths come from utils.paths so that filename / location changes propagate
# from a single place. The script writes nothing outside DIR_26.
paths.DIR_26.mkdir(parents=True, exist_ok=True)

OUT_ANNUAL    = paths.OUT_26_ANNUAL_PER_WELL
OUT_5YR       = paths.OUT_26_5YR_PER_WELL
OUT_CLUSTER   = paths.OUT_26_5YR_PER_CLUSTER
OUT_CLUSTER_CENTROID = paths.OUT_26_5YR_PER_CLUSTER_CENTROID
OUT_LATEST    = paths.OUT_26_5YR_LATEST_PER_WELL
OUT_MAP       = paths.OUT_26_MAP
OUT_TRAJ      = paths.OUT_26_TRAJECTORY
OUT_QUADRAT   = paths.OUT_26_QUADRAT_WELLS
OUT_TXT       = paths.OUT_26_RESULTS_TXT
OUT_CURRELI_MIN_PER_WELL   = paths.OUT_26_CURRELI_MIN_PER_WELL
OUT_CURRELI_MIN_PER_CLUSTER = paths.OUT_26_CURRELI_MIN_PER_CLUSTER
OUT_CURRELI_MIN_THRESHOLD_SUMMARY = paths.OUT_26_CURRELI_MIN_THRESHOLD_SUMMARY
OUT_MSL5_MIN5_PER_CLUSTER = paths.OUT_26_MSL5_MIN5_PER_CLUSTER
# EWI outputs (v1.3.0) — canonical paths from utils.paths.
OUT_EWI       = paths.OUT_26_EWI_PER_WELL
OUT_EWI_COMPARISON = paths.OUT_26_EWI_MSL5_COMPARISON
# Supplementary Table S7.1 renderings (v1.5.0).
OUT_TABLE_S7_1_CSV = paths.OUT_26_TABLE_S7_1_CSV
OUT_TABLE_S7_1_MD  = paths.OUT_26_TABLE_S7_1_MD
OUT_TABLE_S7_2_CSV = paths.OUT_26_TABLE_S7_2_CSV
OUT_TABLE_S7_2_MD  = paths.OUT_26_TABLE_S7_2_MD

# ── Methodological constants from utils.config ────────────────────────────────
# Convention: no methodological numbers are hardcoded in this script. The
# spring window, hydrology-year start, window length, strictness rules, the
# trajectory-restriction start year, and the van Willegen quadrat-well roster
# all live in utils/config.py. Edit there if any of these change.
MSL_SPRING_MONTHS          = config.MSL_SPRING_MONTHS
MSL_HYDRO_YEAR_START_MONTH = config.MSL_HYDRO_YEAR_START_MONTH
MSL_DEFAULT_WINDOW_YEARS   = config.MSL_DEFAULT_WINDOW_YEARS
MSL_MIN_MONTHS_PER_SPRING  = config.MSL_MIN_MONTHS_PER_SPRING
MSL_MIN_YEARS_IN_WINDOW    = config.MSL_MIN_YEARS_IN_WINDOW
TRAJECTORY_START_YEAR      = config.MSL_TRAJECTORY_START_YEAR
VW_QUADRAT_WELLS           = list(config.VW_QUADRAT_WELLS)          # map markers (20 wells, 17 stations)
VW_NUMERIC_WELLS           = [w for w in VW_QUADRAT_WELLS
                              if w not in config.VW_LOCATION_ONLY_WELLS]  # 1.18.0: numeric uses
# EWI (v1.3.0): β₃ is the denominator of the equilibrium level, so guard against
# a vanishing drainage coefficient sending it to ±∞. The known offenders
# (CEH13/CEH14) are already in MSL5_EXCLUDED_WELLS; this is a belt-and-braces
# floor for any other degenerate fit.
EWI_MIN_BETA3 = 0.001
# Metric diagnostics (v1.4.0): minimum count of valid annual spring means for a
# well to contribute an interannual standard deviation or a lag-1
# autocorrelation. Below this the per-well statistics are too noisy to carry;
# the well still appears in the per-well CSV with those two fields blank.
DIAG_MIN_SPRINGS = 12

# ── Intervention markers on the trajectory plots ──────────────────────────────
# Dates are imported from utils.scraping_common (the canonical source used by
# Scripts 09a–09e, 10a–10i, 21). Colours are imported from utils.config.
# Mapping calendar date → hydrology year y (where hy y = 1 Jun y-1 to 31 May y):
#   * April 2015 scraping     → hydro year 2015 (spring event; partial-year impact)
#   * December 2017 clearfell → hydro year 2018 (winter event; spring 2018 fully post)
#   * October 2023 re-scrape  → hydro year 2024 (autumn event; spring 2024 fully post)
#
# Two derived guides are drawn from each:
#   * solid line at the first window-end containing *any* post-intervention
#     spring data
#   * dashed line at the first window-end that is *fully* post-intervention
#     (intervention's hydro year + window − 1)
# This is the management-relevant horizon for expecting vegetation response
# under the van Willegen 5-year framework.
def _intervention_to_hydro_year(date: pd.Timestamp) -> int:
    """Calendar date → hydrology year y where y runs 1 Jun y-1 to 31 May y."""
    return int(date.year + (1 if date.month >= config.MSL_HYDRO_YEAR_START_MONTH_DATED else 0))


def _intervention_markers_from_canonical():
    """
    Build the intervention-marker list from canonical pipeline constants.

    Dates: utils.scraping_common (SCRAPING_DATE, CLEARFELL_DATE,
    SCRAPING_DATE_2). Colours: utils.config (INTERVENTION_COLOUR_SCRAPE,
    INTERVENTION_COLOUR_CLEARFELL).
    """
    from utils.scraping_common import (
        SCRAPING_DATE, CLEARFELL_DATE, SCRAPING_DATE_2,
    )
    return [
        {"date":   SCRAPING_DATE,
         "label":  "Scrape (CEH36, Apr 2015)",
         "colour": config.INTERVENTION_COLOUR_SCRAPE},
        {"date":   CLEARFELL_DATE,
         "label":  "Clearfell (Dec 2017)",
         "colour": config.INTERVENTION_COLOUR_CLEARFELL},
        {"date":   SCRAPING_DATE_2,
         "label":  "Re-scrape (CEH18/21, Oct 2023)",
         "colour": config.INTERVENTION_COLOUR_SCRAPE},
    ]


INTERVENTION_MARKERS = _intervention_markers_from_canonical()


# ── Helpers ───────────────────────────────────────────────────────────────────
def hydrology_year(date: pd.Timestamp,
                   start_month: int = MSL_HYDRO_YEAR_START_MONTH) -> int:
    """
    Curreli / van Willegen 'hydrology year B': starts with the reading dated 1 June,
    which the bucketed frame labels May (D-207). Bucketed 2010-05 to 2011-04
    (readings dated June 2010 to May 2011) belong to hydrology year 2011.
    """
    return int(date.year + (1 if date.month >= start_month else 0))


def _to_long(wells_clean: pd.DataFrame) -> pd.DataFrame:
    """
    Pivot wide wells_clean to long form with date / well / level_bg.
    Date semantics: the row labelled YYYY-MM-01 carries the YYYY-MM water level
    (the '-01' is pandas formatting, not the 1st of the month). See F.2.
    """
    df = wells_clean.copy()
    if df.columns[0] in ("Unnamed: 0", "") or df.columns[0].lower().startswith("date"):
        df.columns = ["date", *df.columns[1:]]
    df["date"] = pd.to_datetime(df["date"])
    long = df.melt(id_vars="date", var_name="well", value_name="level_bg")
    long["well"] = long["well"].astype(str).str.strip().str.lower().str.replace(" ", "")
    long = long.dropna(subset=["level_bg"]).reset_index(drop=True)
    long["month"] = long["date"].dt.month
    long["hydro_year"] = long["date"].apply(hydrology_year)
    return long


# ── Pass 1: annual MSL and MAX per well per hydrology year ───────────────────
def annual_msl_max(long: pd.DataFrame,
                   provenance_long: pd.DataFrame | None) -> pd.DataFrame:
    """
    For each (well, hydro_year):
      MSL = mean of level over Mar/Apr/May — admitted only if all three spring
            months are present in the quality-controlled record (Script 01's
            single-month gap-fills count as present and are tracked via
            n_interpolated_spring)
      MAX = max of level over full hydro year (readings dated 1 Jun y-1 to 31 May y;
            bucketed May y-1 to Apr y, D-207)
      MIN = min of level over the same hydro year — Curreli et al. (2013)'s
            annual minimum, the quantity behind SD15b/SD16 (D-190); admitted
            (min_valid) only when every config.SUMMER_MINIMUM_MONTHS month of
            that hydro year is present, so a summer gap cannot miss the trough,
            and the well reports the year's closing level (dated May, bucketed April), so a year
            still open at the record's end is not counted

    All expressed in the depth-below-ground frame (paper convention).
    """
    spring_mask = long["month"].isin(MSL_SPRING_MONTHS)
    spring = long[spring_mask]

    # MSL — spring only
    msl_g = spring.groupby(["well", "hydro_year"])
    msl_records = msl_g["level_bg"].agg(["mean", "count"]).reset_index()
    msl_records = msl_records.rename(columns={"mean": "MSL_m_bg",
                                              "count": "n_spring_months"})

    # MAX — over full hydrology year
    max_g = long.groupby(["well", "hydro_year"])
    max_records = max_g["level_bg"].agg(["max", "count"]).reset_index()
    max_records = max_records.rename(columns={"max": "MAX_m_bg",
                                              "count": "n_hydroyear_months"})

    annual = pd.merge(msl_records, max_records, on=["well", "hydro_year"], how="outer")

    # MIN — over full hydrology year, with summer completeness (D-190)
    min_records = max_g["level_bg"].min().rename("MIN_m_bg").reset_index()
    summer = long[long["month"].isin(config.SUMMER_MINIMUM_MONTHS)]
    n_summer = (summer.groupby(["well", "hydro_year"])["month"].nunique()
                .rename("n_summer_months").reset_index())
    annual = annual.merge(min_records, on=["well", "hydro_year"], how="left")
    annual = annual.merge(n_summer, on=["well", "hydro_year"], how="left")
    annual["n_summer_months"] = annual["n_summer_months"].fillna(0).astype(int)
    # ... and only for hydro years the well's record has reached the end of:
    # the year ending (bucketed) April y is admitted when the well reports that level,
    # so a year still open at the record's end cannot enter with its trough.
    last_month = long.groupby("well")["date"].max().rename("last_date")
    annual = annual.merge(last_month, left_on="well", right_index=True, how="left")
    year_closed = annual["last_date"] >= pd.to_datetime(
        annual["hydro_year"].astype(int).astype(str) + f"-{MSL_HYDRO_YEAR_START_MONTH - 1:02d}-01")
    annual["min_valid"] = ((annual["n_summer_months"] >= len(config.SUMMER_MINIMUM_MONTHS))
                           & year_closed)
    annual = annual.drop(columns=["last_date"])

    # interpolation flags via provenance (optional)
    if provenance_long is not None and not provenance_long.empty:
        spring_prov = provenance_long[provenance_long["month"].isin(MSL_SPRING_MONTHS)]
        n_interp = (spring_prov[spring_prov["was_interpolated"]]
                    .groupby(["well", "hydro_year"]).size()
                    .rename("n_interpolated_spring").reset_index())
        annual = annual.merge(n_interp, on=["well", "hydro_year"], how="left")
        annual["n_interpolated_spring"] = annual["n_interpolated_spring"].fillna(0).astype(int)
    else:
        annual["n_interpolated_spring"] = 0

    # No conversion: levels are already ground-referenced (v1.6.0).

    # validity: STRICT 3-of-3 (months present in the QC record)
    annual["valid"] = (annual["n_spring_months"] >= MSL_MIN_MONTHS_PER_SPRING)

    return annual[["well", "hydro_year",
                   "MSL_m_bg", "n_spring_months",
                   "n_interpolated_spring",
                   "MAX_m_bg", "n_hydroyear_months",
                   "valid",
                   "MIN_m_bg", "n_summer_months", "min_valid"]].sort_values(["well", "hydro_year"]).reset_index(drop=True)


# ── Pass 2: 5-year rolling MSL and MAX per well ──────────────────────────────
def rolling_5yr(annual: pd.DataFrame,
                window: int = MSL_DEFAULT_WINDOW_YEARS,
                min_years: int = MSL_MIN_YEARS_IN_WINDOW) -> pd.DataFrame:
    """
    For each well, for each end_year y in the well's record:
      MSL5(y) = mean of {MSL_{y-4} ... MSL_y}, only if min_years valid present.
    """
    rows = []
    for well, sub in annual.groupby("well"):
        sub = sub.set_index("hydro_year").sort_index()
        valid_sub = sub[sub["valid"]]
        if valid_sub.empty:
            continue
        years_span = range(int(valid_sub.index.min()), int(valid_sub.index.max()) + 1)
        for end_y in years_span:
            window_years = list(range(end_y - window + 1, end_y + 1))
            present = valid_sub.reindex(window_years)
            n_valid = present["MSL_m_bg"].notna().sum()
            if n_valid < min_years:
                continue
            rows.append({
                "well": well,
                "window_end_year": end_y,
                "n_years_in_window": int(n_valid),
                "MSL5_m_bg":   present["MSL_m_bg"].mean(),
                "MAX5_m_bg":   present["MAX_m_bg"].mean(),
                "n_interp_in_window": int(present["n_interpolated_spring"].fillna(0).sum()),
            })
    return pd.DataFrame(rows).sort_values(["well", "window_end_year"]).reset_index(drop=True)


# ── Pass 3: cluster aggregation ──────────────────────────────────────────────
def attach_cluster_ids(per_well: pd.DataFrame,
                       ref_clusters: pd.DataFrame,
                       ext_clusters: pd.DataFrame) -> pd.DataFrame:
    """
    Merge cluster IDs onto per-well rows.
      * Reference network → 02_cluster_stats.csv (post-anchor-remap canonical
                            cluster store; column `Cluster` keyed by
                            `Match_ID`). This is the same source Script 03
                            inherits into 03_master_data.csv, so cluster IDs
                            match every downstream script on the project's
                            canonical 1→C1 Lake Edge ... 5→C3f ordering (D-348: five
                            cluster-level groups; group 5 = C3f, Western Dune forest).
      * Extended network  → 06_pear_membership_audit_sitewide.csv
                            (column `Best_Match_Cluster`; the consumer-of-
                            record. The Pearson audit also keys against
                            02_cluster_stats.csv at upstream-build time, so
                            its IDs are likewise canonical.)

    v1.1.3 (2026-05-27) — bug fix.  This function previously read
    `02_07_cluster_membership_k5.csv` (the bootstrap-stability sweep's
    diagnostic membership file at k=5), which carries raw Ward integer
    labels because the anchor remap in Script 02 is calibrated for k=5
    only and is not applied inside the K_RANGE_BOOTSTRAP loop that
    writes the membership-sweep files. That produced a clean three-way
    label permutation between Script 26's cluster_id and every other
    script's Cluster ID: 35 of 66 reference wells carried the wrong
    cluster_id (and therefore wrong cluster_label via config.CLUSTER_LABELS),
    with what Script 26 called "C5 Coastal Forest" actually containing
    the canonical C3 Western Residual well pool, and so on.
    See DIAGNOSTIC_REPORT_script_26_cluster_assignment.md for the full
    crosstab and blast radius.
    """
    ref = ref_clusters.copy()
    ref["well"] = ref["Match_ID"].astype(str).str.strip().str.lower().str.replace(" ", "")
    ref = ref[["well", "Cluster"]].rename(columns={"Cluster": "cluster_id_ref"})

    # Defensive guard — fail loudly if the source file is ever swapped out
    # for one whose Cluster IDs are not the canonical 1..5 set, rather than
    # silently re-introducing the v1.1.2 mislabelling. Inserted alongside
    # the v1.1.3 fix per the diagnostic's §6 recommendation.
    ref_unique = set(int(c) for c in ref["cluster_id_ref"].dropna().unique())
    expected   = set(config.CLUSTER_LABELS.keys())
    if ref_unique != expected:
        raise ValueError(
            f"attach_cluster_ids: reference-cluster source carries IDs "
            f"{sorted(ref_unique)}, expected the canonical 1..5 set "
            f"{sorted(expected)} from utils.config.CLUSTER_LABELS. "
            f"Most likely cause: the reference-cluster CSV was changed to "
            f"a pre-remap file (e.g. 02_07_cluster_membership_k5.csv "
            f"under the K_RANGE_BOOTSTRAP sweep). Read INT_CLUSTER_STATS "
            f"(02_cluster_stats.csv) instead — this is the post-anchor-"
            f"remap canonical store."
        )

    ext = ext_clusters.copy()
    ext["well"] = ext["Well_Normalised"].astype(str).str.strip().str.lower().str.replace(" ", "")
    ext = ext[["well", "Best_Match_Cluster", "Network"]].rename(
        columns={"Best_Match_Cluster": "cluster_id_ext"}
    )

    df = per_well.merge(ref, on="well", how="left").merge(ext, on="well", how="left")
    df["cluster_id"] = df["cluster_id_ref"].fillna(df["cluster_id_ext"])
    df["cluster_id"] = df["cluster_id"].astype("Int64")
    df["cluster_label"] = df["cluster_id"].map(config.CLUSTER_LABELS)
    df["network"] = df["Network"].fillna("Reference")
    return df.drop(columns=["cluster_id_ref", "cluster_id_ext", "Network"])


def _cluster_level_rows(df: pd.DataFrame, col: str = "well") -> pd.DataFrame:
    """D-348: the rows a cluster-level quantity uses - every well except the reference wells Script 02 holds out
    of cluster level (In_Cluster_Level false: the boundary wells and the set-aside WMC3). Extended wells, which
    Script 02 does not classify, stay as before. Per-well outputs keep every row."""
    from utils.cluster_series import in_cluster_level
    cs = pd.read_csv(paths.INT_CLUSTER_STATS)
    off = set(cs.loc[~in_cluster_level(cs), "Match_ID"].astype(str).str.strip().str.lower().str.replace(" ", ""))
    return df[~df[col].astype(str).str.strip().str.lower().str.replace(" ", "").isin(off)]


# ── Pass 3c: Curreli annual-minimum series (D-190) ───────────────────────────
def rolling_min(annual: pd.DataFrame, windows: tuple[int, ...]) -> pd.DataFrame:
    """Rolling mean of the annual minimum per well, one block per window length.

    For each well, window length w and end year y: MINw(y) = mean of
    {MIN_{y-w+1} ... MIN_y}, admitted only when all w annual minima are valid
    (min_valid) — the same all-years rule as MSL5. This is the quantity Curreli
    et al. (2013) averaged over 2006-09 to characterise each community, and so
    the only series in this script the SD15b/SD16 values are applied to.
    """
    rows = []
    valid = annual[annual["min_valid"]]
    for well, sub in valid.groupby("well"):
        sub = sub.set_index("hydro_year").sort_index()
        for w in windows:
            for end_y in range(int(sub.index.min()), int(sub.index.max()) + 1):
                present = sub["MIN_m_bg"].reindex(range(end_y - w + 1, end_y + 1))
                if present.notna().sum() < w:
                    continue
                rows.append({"well": well, "window_years": w, "window_end_year": end_y,
                             "MINw_m_bg": float(present.mean())})
    return (pd.DataFrame(rows, columns=["well", "window_years", "window_end_year", "MINw_m_bg"])
            .sort_values(["window_years", "well", "window_end_year"]).reset_index(drop=True))


def _fe_by_group(df: pd.DataFrame, keys: list, value: str) -> pd.Series:
    """Fixed-effects cluster value per (keys..., window_end_year): within each key
    group the well x window-end panel of `value` is decomposed as a_w + g_t
    (utils.cluster_series, D-202). Indexed like the groupby on keys + window_end_year."""
    parts = []
    for k, g in df.groupby(keys):
        panel = g.pivot_table(index="window_end_year", columns="well", values=value, aggfunc="mean")
        s = fixed_effect_series(panel)
        kk = k if isinstance(k, tuple) else (k,)
        s.index = pd.MultiIndex.from_tuples([kk + (y,) for y in s.index], names=keys + ["window_end_year"])
        parts.append(s)
    return pd.concat(parts)


def cluster_min_trajectory(per_well_min_with_cluster: pd.DataFrame) -> pd.DataFrame:
    """Cluster rolling annual minimum per (cluster, window_years, end). MINw_m_bg_mean is the
    fixed-effects value (D-202); MINw_m_bg_plain_mean the plain mean of the wells reporting."""
    d = _cluster_level_rows(per_well_min_with_cluster.dropna(subset=["cluster_id"]))   # D-348
    g = d.groupby(["cluster_id", "window_years", "window_end_year"])
    out = g.agg(
        cluster_label=("cluster_label", "first"),
        n_wells=("well", "nunique"),
        MINw_m_bg_plain_mean=("MINw_m_bg", "mean"),
        MINw_m_bg_median=("MINw_m_bg", "median"),
        MINw_m_bg_std=("MINw_m_bg", "std"),
    )
    out["MINw_m_bg_mean"] = _fe_by_group(d, ["cluster_id", "window_years"], "MINw_m_bg")
    return out.reset_index().sort_values(["window_years", "cluster_id", "window_end_year"])


def curreli_min_cluster_threshold_summary(per_cluster_min: pd.DataFrame,
                                          per_cluster_msl5: pd.DataFrame,
                                          start_year: int) -> pd.DataFrame:
    """Table 20 source: per cluster and window length, the rolling annual
    minimum at the latest window-end over window-ends from `start_year`
    (config.MSL_TRAJECTORY_START_YEAR). 1.32.0 (D-296): the counts of window-ends
    below the Curreli values are retired; a cluster series is not set against a
    community level.

    The cluster-mean MSL5 at the same window-end rides along as a reference
    column (MSL5_current_m_bg, with its own well count) and carries NO
    threshold count: it is the vegetation-baseline metric of van Willegen et al.
    (2025), who apply no threshold to it, and a spring mean is not the quantity
    the thresholds describe.
    """
    m = per_cluster_min[per_cluster_min["window_end_year"] >= start_year]
    msl5 = per_cluster_msl5.set_index(["cluster_id", "window_end_year"])
    rows = []
    for (w, cid), g in m.groupby(["window_years", "cluster_id"]):
        g = g.sort_values("window_end_year")
        cur = g.iloc[-1]
        key = (int(cid), int(cur["window_end_year"]))
        ref = msl5.loc[key] if key in msl5.index else None
        rows.append(dict(
            window_years=int(w),
            cluster_id=int(cid),
            cluster_label=cur["cluster_label"],
            window_start=int(g["window_end_year"].min()),
            window_end_current=int(cur["window_end_year"]),
            n_windows=int(len(g)),
            n_wells_current=int(cur["n_wells"]),
            MINw_current_m_bg=float(cur["MINw_m_bg_mean"]),
            MSL5_current_m_bg=(float(ref["MSL5_m_bg_mean"]) if ref is not None else np.nan),
            n_wells_msl5_current=(int(ref["n_wells"]) if ref is not None else 0),
        ))
    return (pd.DataFrame(rows).sort_values(["window_years", "cluster_id"])
            .reset_index(drop=True))


def msl5_vs_min5(annual: pd.DataFrame, per_well_msl5: pd.DataFrame,
                 per_well_min: pd.DataFrame, start_year: int) -> tuple[pd.DataFrame, dict]:
    """MSL5 against the five-year mean annual minimum, per well (T-64).

    Two scales. Annual: Pearson r between the annual spring mean (valid rows)
    and the annual minimum (min_valid rows) over every (well, hydro_year) both
    admit. Five-year: r between MSL5 and MIN5 — the annual minimum rolled over
    the five-year sensitivity window of Pass 3c — over (well, window_end_year)
    pairs from `start_year`, with the mean and SD of the offset MIN5 - MSL5.
    Returns the per-cluster pair at the latest window-end both series reach in
    every cluster, and the scalars for 26_report_numbers.csv. MSL5 rows are the
    MSL5-analysis subset (the D-146 exclusion applied); MIN5 rows are not.
    """
    a = annual[annual["valid"] & annual["min_valid"]]
    r_annual = float(a["MSL_m_bg"].corr(a["MIN_m_bg"])) if len(a) > 2 else np.nan
    m5 = per_well_min[per_well_min["window_years"] == 5][["well", "window_end_year", "MINw_m_bg"]]
    j = per_well_msl5.merge(m5, on=["well", "window_end_year"], how="inner")
    j = j[j["window_end_year"] >= start_year]
    off = j["MINw_m_bg"] - j["MSL5_m_bg"]
    nums = {
        "msl5_min5_annual_r": r_annual, "msl5_min5_annual_n": int(len(a)),
        "msl5_min5_window_r": float(j["MSL5_m_bg"].corr(j["MINw_m_bg"])) if len(j) > 2 else np.nan,
        "msl5_min5_window_n": int(len(j)), "msl5_min5_window_start": start_year,
        "msl5_min5_offset_mean_m": float(off.mean()) if len(j) else np.nan,
        "msl5_min5_offset_sd_m": float(off.std()) if len(j) > 1 else np.nan,
    }
    rows = []
    if len(j):
        jc = _cluster_level_rows(j.dropna(subset=["cluster_id"])).copy()   # D-348: cluster-level wells
        jc["cluster_id"] = jc["cluster_id"].astype(int)
        common_end = int(jc.groupby("cluster_id")["window_end_year"].max().min())
        latest = jc[jc["window_end_year"] == common_end]
        for cid, g in latest.groupby("cluster_id"):
            rows.append({"cluster_id": cid, "cluster_label": config.CLUSTER_LABELS.get(cid, f"C{cid}"),
                         "window_end_year": common_end, "n_wells": int(len(g)),
                         "MSL5_m_bg_mean": float(g["MSL5_m_bg"].mean()),
                         "MIN5_m_bg_mean": float(g["MINw_m_bg"].mean()),
                         "MIN5_minus_MSL5_m": float((g["MINw_m_bg"] - g["MSL5_m_bg"]).mean())})
        nums["msl5_min5_cluster_window_end"] = common_end
        if rows:
            d = [r["MIN5_minus_MSL5_m"] for r in rows]
            nums["msl5_min5_cluster_offset_min_m"] = float(min(d))
            nums["msl5_min5_cluster_offset_max_m"] = float(max(d))
    return pd.DataFrame(rows), nums


def cluster_trajectory(per_well_with_cluster: pd.DataFrame) -> pd.DataFrame:
    per_well_with_cluster = _cluster_level_rows(per_well_with_cluster)   # D-348: cluster-level wells
    g = per_well_with_cluster.dropna(subset=["cluster_id"]).groupby(
        ["cluster_id", "window_end_year"]
    )
    out = g.agg(
        cluster_label=("cluster_label", "first"),
        n_wells=("well", "nunique"),
        MSL5_m_bg_plain_mean=("MSL5_m_bg", "mean"),
        MSL5_m_bg_median=("MSL5_m_bg", "median"),
        MSL5_m_bg_std=("MSL5_m_bg", "std"),
        MAX5_m_bg_plain_mean=("MAX5_m_bg", "mean"),
        MAX5_m_bg_median=("MAX5_m_bg", "median"),
    )
    # D-202: the cluster value is the fixed-effects series, not the plain mean.
    d = per_well_with_cluster.dropna(subset=["cluster_id"])
    out["MSL5_m_bg_mean"] = _fe_by_group(d, ["cluster_id"], "MSL5_m_bg")
    out["MAX5_m_bg_mean"] = _fe_by_group(d, ["cluster_id"], "MAX5_m_bg")
    return out.reset_index().sort_values(["cluster_id", "window_end_year"])


# ── Method B: cluster-centroid MSL5 from 03_regional_averages ────────────────
# Method A above aggregates per-well MSL5 across the extended cluster network
# (Script 26's primary monitoring metric, van-Willegen-aligned).
#
# Method B aggregates differently: it takes the cluster-centroid monthly mean
# series produced by Script 03 (which uses the LCSC reference network only,
# ~5-26 wells per cluster) and computes MSL5 on that centroid series. It stays
# on the plain centroid (D-004) because the SSM coefficients, Tool A and Tool B
# are fitted on that series; Method A is the fixed-effects series (D-202).
#
# The two methods give *different* numbers (sometimes by >0.3 m) because they
# describe different network compositions:
#   - Method A: extended cluster, ~25 wells in C5 (k = 5 count; D-348: group 5 = C3f)
#   - Method B: reference cluster, ~5 wells in C5
#
# Both are valid; they answer different questions. Method A is the headline
# monitoring metric (maximum spatial coverage). Method B is the SSM-consistent
# companion (same baseline as the cluster β coefficients, P_flood, Scripts 11
# transfer functions, and Script 26b UKCP18 projections). The report uses
# Method A in §4.12 spatial / trajectory figures, and Method B in §3.6 /
# Tools A & B projection figures.
#
# This function consumes 03_regional_averages.csv directly. The block-column
# naming mirrors Script 03's BLOCK_MAP.
def cluster_centroid_trajectory(
    regional_path: Path,
    window_years: int = MSL_DEFAULT_WINDOW_YEARS,
    min_months_per_spring: int = MSL_MIN_MONTHS_PER_SPRING,
    min_years_in_window: int = MSL_MIN_YEARS_IN_WINDOW,
) -> pd.DataFrame:
    """
    Compute per-cluster MSL5 from the Script 03 cluster-centroid monthly
    series in 03_regional_averages.csv. Strictness rules match Method A
    (3/3 spring months, 5/5 annual MSLs).

    Returns
    -------
    pd.DataFrame with columns:
        cluster_id, cluster_label, window_end_year,
        MSL5_m_bg_centroid, MAX5_m_bg_centroid, n_years_in_window
    """
    reg = pd.read_csv(regional_path)
    reg["Date"] = pd.to_datetime(reg["Date"])
    reg = reg.set_index("Date").sort_index()
    reg["month"] = reg.index.month
    reg["vw_year"] = reg.index.year + (
        reg["month"] >= MSL_HYDRO_YEAR_START_MONTH
    ).astype(int)

    _cols = {1: "Lake_Edge", 2: "Eastern_Block", 3: "Western_Block", 4: "Forest", 5: "Coastal_Forest"}
    # D-348: labels from config.CLUSTER_LABELS (C3o, C3f); the column names are Script 03's BLOCK_MAP aliases
    block_map = {cid: (_cols[cid], config.CLUSTER_LABELS[cid]) for cid in config.CLUSTER_LABELS if cid in _cols}

    out_rows = []
    for cid, (col, label) in block_map.items():
        if col not in reg.columns:
            continue
        spring_only = reg[reg["month"].isin(MSL_SPRING_MONTHS)][[col, "vw_year"]].dropna()
        # Annual aggregation (Mar-May) — strict min_months_per_spring
        ann = (spring_only.groupby("vw_year")
               .agg(MSL=(col, "mean"),
                    MAX=(col, "max"),
                    n_spring_months=(col, "count"))
               .reset_index())
        ann = ann[ann["n_spring_months"] >= min_months_per_spring]
        ann = ann.sort_values("vw_year").reset_index(drop=True)
        # 5-year rolling — strict min_years_in_window
        ann["MSL5"] = ann["MSL"].rolling(
            window=window_years, min_periods=min_years_in_window
        ).mean()
        ann["MAX5"] = ann["MAX"].rolling(
            window=window_years, min_periods=min_years_in_window
        ).mean()
        valid = ann.dropna(subset=["MSL5"]).copy()
        for _, row in valid.iterrows():
            out_rows.append({
                "cluster_id":         cid,
                "cluster_label":      label,
                "window_end_year":    int(row["vw_year"]),
                "MSL5_m_bg_centroid": float(row["MSL5"]),
                "MAX5_m_bg_centroid": float(row["MAX5"]),
                "n_years_in_window":  window_years,
            })

    return pd.DataFrame(out_rows).sort_values(
        ["cluster_id", "window_end_year"]
    ).reset_index(drop=True)


def _short_intervention_name(label: str) -> str:
    """'Scrape (CEH36, Apr 2015)' -> 'Scrape 2015' — the on-line label (1.23.0)."""
    import re as _re                                         # noqa: PLC0415
    yr = _re.search(r"(\d{4})", label)
    return f"{label.split(' (')[0]} {yr.group(1) if yr else ''}".strip()


def _draw_intervention_markers(ax, xmin: int, xmax: int,
                               window_years: int = MSL_DEFAULT_WINDOW_YEARS):
    """
    Draw intervention markers as paired vertical lines on a window-end-year
    axis.

    For each intervention:
      * SOLID line at the first window-end containing any post-intervention
        spring data. For autumn/winter events (Oct, Dec), this is the
        hydro year of intervention itself. For spring events (Mar–May), the
        spring within the intervention's hydro year is partially post; the
        first window-end with substantial post-intervention spring data is
        the hydro year of intervention + 0.
      * DASHED line at the first window-end fully post-intervention
        (= first post-intervention hydro year + window_years − 1).
    Both confined to the visible x-range.
    """
    handles = []
    labels = []
    for m in INTERVENTION_MARKERS:
        date = m["date"]
        hy_int = _intervention_to_hydro_year(date)
        # Spring (Mar–May) interventions impact spring of hy_int itself;
        # other interventions impact the spring of hy_int+1 onwards.
        if date.month in MSL_SPRING_MONTHS:
            first_post_hy = hy_int          # partial impact
            first_full_hy = hy_int + window_years - 1
        else:
            first_post_hy = hy_int          # next spring is fully post
            first_full_hy = hy_int + window_years - 1

        col = m["colour"]
        # Solid: first impact window-end
        name = _short_intervention_name(m["label"])
        if xmin <= first_post_hy <= xmax:
            h = ax.axvline(first_post_hy, color=col, linewidth=1.4,
                           linestyle="-", alpha=0.85, zorder=1)
            handles.append(h)
            labels.append(f"{m['label']}: 1st impact")
            ax.text(first_post_hy, 0.985, f" {name}", transform=ax.get_xaxis_transform(),
                    rotation=90, ha="right", va="top", fontsize=7, color=col)
        # Dashed: first fully-post-intervention window
        if xmin <= first_full_hy <= xmax:
            h = ax.axvline(first_full_hy, color=col, linewidth=1.2,
                           linestyle="--", alpha=0.75, zorder=1)
            handles.append(h)
            labels.append(f"{m['label']}: 1st full window")
            ax.text(first_full_hy, 0.985, f" {name}, full window", transform=ax.get_xaxis_transform(),
                    rotation=90, ha="right", va="top", fontsize=7, color=col)
    return handles, labels


# ── Plotting ──────────────────────────────────────────────────────────────────
def _plot_with_gaps(ax, years, values, **kwargs):
    """
    Plot a series, breaking the line across any non-consecutive year gaps.

    NW6 and NW7 (for example) have hydrology year 2012 fully missing under
    the strict 3/3 spring rule, so their MSL5 series jumps from window-end
    2011 to window-end 2017. A naive ax.plot bridges the gap visually,
    falsely implying continuity. This helper plots each consecutive run as
    a separate line segment so missing windows render as a true gap.

    The `label` kwarg is applied to the first segment only to avoid duplicate
    legend entries.
    """
    years = list(map(int, years))
    if not years:
        return
    # Identify consecutive runs
    runs = []
    run = [(years[0], values[0])]
    for y, v in zip(years[1:], values[1:]):
        if y == run[-1][0] + 1:
            run.append((y, v))
        else:
            runs.append(run)
            run = [(y, v)]
    runs.append(run)
    # Plot each run; apply label only to the first to avoid duplication
    label = kwargs.pop("label", None)
    for i, r in enumerate(runs):
        xs = [pt[0] for pt in r]
        ys = [pt[1] for pt in r]
        if i == 0 and label is not None:
            ax.plot(xs, ys, label=label, **kwargs)
        else:
            ax.plot(xs, ys, **kwargs)




def _hb_table_agrees() -> None:
    """HB_COMMUNITY_TABLE (handbook sign, m above ground) against the positive-down HB_SD15b_* /
    HB_SD16_* constants older consumers read: one table, two conventions, no drift."""
    t = config.HB_COMMUNITY_TABLE
    pairs = ((t["SD15b"][0], -config.HB_SD15b_MSL), (t["SD15b"][1], -config.HB_SD15b_WINTER),
             (t["SD15b"][3], -config.HB_SD15b_MIN), (t["SD16"][0], -config.HB_SD16_MSL),
             (t["SD16"][1], -config.HB_SD16_WINTER), (t["SD16"][3], -config.HB_SD16_MIN))
    bad = [(a, b) for a, b in pairs if abs(a - b) > 1e-9]
    if bad:
        raise SystemExit(f"config.HB_COMMUNITY_TABLE disagrees with HB_SD15b_*/HB_SD16_*: {bad}")


def rolling_msl9(annual: pd.DataFrame) -> pd.DataFrame:
    """MSL9(y): the mean of the valid annual spring levels in hydrology years y-8..y, kept when at
    least MSL9_MIN_YEARS_IN_WINDOW of the nine are valid; MSL5's annual levels and machinery."""
    out = rolling_5yr(annual, window=config.MSL9_WINDOW_YEARS,
                      min_years=config.MSL9_MIN_YEARS_IN_WINDOW)
    return out.rename(columns={"MSL5_m_bg": "MSL9_m_bg", "MAX5_m_bg": "MAX9_m_bg"})


def msl9_report_numbers(per_cluster9: pd.DataFrame) -> dict:
    """1.32.0 (D-296): the MSL9 series' own numbers, no community: window rule, and each cluster's fixed-effects MSL9
    with its well count at the handbook window-end (config.MSL9_HANDBOOK_WINDOW_END) and at the latest window-end."""
    nums = {"msl9_window_years": int(config.MSL9_WINDOW_YEARS),
            "msl9_min_years_in_window": int(config.MSL9_MIN_YEARS_IN_WINDOW)}
    for basis, end in (("handbook", int(config.MSL9_HANDBOOK_WINDOW_END)),
                       ("latest", int(per_cluster9["window_end_year"].max()))):
        nums[f"msl9_{basis}_window_end"] = end
        nums[f"msl9_{basis}_window_start"] = end - int(config.MSL9_WINDOW_YEARS) + 1
        for _, r in per_cluster9[per_cluster9["window_end_year"] == end].iterrows():
            nums[f"msl9_{basis}_c{int(r['cluster_id'])}_m"] = float(r["MSL9_m_bg_mean"])
            nums[f"msl9_{basis}_c{int(r['cluster_id'])}_n_wells"] = int(r["n_wells"])
    return nums


def msl9_cluster_trajectory(per_well_incl: pd.DataFrame) -> pd.DataFrame:
    """cluster_trajectory() on the MSL9 columns (fixed effects, D-202), names put back."""
    tmp = per_well_incl.rename(columns={"MSL9_m_bg": "MSL5_m_bg", "MAX9_m_bg": "MAX5_m_bg"})
    out = cluster_trajectory(tmp)
    return out.rename(columns={c: c.replace("MSL5", "MSL9").replace("MAX5", "MAX9") for c in out.columns})


def plot_cluster_trajectory(per_cluster: pd.DataFrame, out: Path) -> None:
    # Restrict to representative-network windows (see TRAJECTORY_START_YEAR
    # rationale in the script header).
    plot_df = per_cluster[per_cluster["window_end_year"] >= TRAJECTORY_START_YEAR]
    if plot_df.empty:
        warn("no cluster trajectory data after restriction — skipping")
        return

    fig, ax = plt.subplots(figsize=(10, 5.5))

    # Intervention markers drawn first so cluster lines overlay them
    xmin = int(plot_df["window_end_year"].min())
    xmax = int(plot_df["window_end_year"].max())
    int_handles, int_labels = _draw_intervention_markers(ax, xmin, xmax)

    colours = config.CLUSTER_COLOURS
    cluster_handles = []
    cluster_labels = []
    for cid, sub in plot_df.groupby("cluster_id"):
        sub = sub.sort_values("window_end_year")
        col = colours.get(int(cid), "#444")
        lbl = config.CLUSTER_LABELS.get(int(cid), f"C{int(cid)}")
        _plot_with_gaps(
            ax,
            sub["window_end_year"].tolist(),
            sub["MSL5_m_bg_mean"].tolist(),
            marker="o", linewidth=1.6, color=col, label=lbl,
        )
        # capture a handle for the combined legend
        cluster_handles.append(plt.Line2D([0], [0], color=col, marker="o", lw=1.6))
        cluster_labels.append(lbl)
        # and name the line at its right-hand end (1.23.0)
        last = sub.dropna(subset=["MSL5_m_bg_mean"]).iloc[-1]
        ax.annotate(lbl.split(" ")[0], (last["window_end_year"], last["MSL5_m_bg_mean"]),
                    xytext=(6, 0), textcoords="offset points", va="center",
                    fontsize=8, color=col, fontweight="bold")

    # 1.28.0 (D-293): the handbook mean spring levels are nine-year means and are drawn on MSL9
    # (26_msl9_trajectory.png), not here. The Curreli minima are applied to the annual-minimum series.
    ax.axhline(0, color="#333", lw=0.6)

    ax.set_xlabel("Hydrology year (window end)")
    ax.set_ylabel("5-year MSL (m, depth below ground)")
    ax.set_title("Cluster-mean 5-year MSL trajectory\n"
                 "van Willegen et al. (2025) metric  "
                 f"(window ends {TRAJECTORY_START_YEAR}+)")

    # Extend y-axis lower bound to give the legends clear space below the
    # data. The data range alone places the lowest cluster mean (C3/C4
    # around end-2020) at ~−1.20 m; we extend below that so the
    # lower-left / lower-right legends do not overlay the C3/C4 lines.
    ax.relim()
    ax.autoscale_view()
    y_lo, y_hi = ax.get_ylim()
    legend_headroom = 0.45 * (y_hi - y_lo)   # ~45% extra below the data
    # headroom above the data for the intervention names (1.23.0)
    ax.set_ylim(y_lo - legend_headroom, y_hi + 0.45 * (y_hi - y_lo))

    # Two-column legend: clusters + thresholds on the left, interventions on the right
    leg1 = ax.legend(cluster_handles, cluster_labels,
                     loc="lower left", fontsize=8, ncol=2,
                     title="Clusters", title_fontsize=8)
    ax.add_artist(leg1)
    # interventions are named on their lines (1.23.0); the key says what solid/dashed mean
    if int_handles:
        ax.text(0.995, 0.02, "vertical lines: solid = first window-end affected; "
                "dashed = first window wholly after", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=7, color="0.3")
    ax.set_xlim(right=ax.get_xlim()[1] + 0.6)    # room for the line-end names
    ax.grid(alpha=0.25)
    fig.tight_layout()
    render_figure(fig, out)
    plt.close(fig)


def plot_quadrat_wells(per_well_with_cluster: pd.DataFrame, out: Path) -> None:
    """Per-well MSL5 trajectories restricted to van Willegen quadrat wells.

    Lines are broken across non-consecutive year gaps (e.g. NW6 and NW7 lose
    the 2012 hydrology year under the strict 3/3 spring rule, so their MSL5
    series jumps from 2011 to 2017 — this is rendered as a true gap rather
    than a straight-line bridge).
    """
    sub_all = per_well_with_cluster[
        per_well_with_cluster["well"].isin(VW_NUMERIC_WELLS)
        & (per_well_with_cluster["window_end_year"] >= TRAJECTORY_START_YEAR)
    ]
    if sub_all.empty:
        warn("no quadrat-well data to plot")
        return

    fig, ax = plt.subplots(figsize=(11, 7))

    xmin = int(sub_all["window_end_year"].min())
    xmax = int(sub_all["window_end_year"].max())
    int_handles, int_labels = _draw_intervention_markers(ax, xmin, xmax)

    colours = config.CLUSTER_COLOURS
    # First pass — plot trajectories and collect endpoint info for label placement.
    endpoints = []
    for well in sorted(sub_all["well"].unique()):
        ss = sub_all[sub_all["well"] == well].sort_values("window_end_year")
        cid = ss["cluster_id"].dropna().iloc[0] if ss["cluster_id"].notna().any() else None
        col = colours.get(int(cid), "#777") if cid is not None else "#777"
        _plot_with_gaps(
            ax,
            ss["window_end_year"].tolist(),
            ss["MSL5_m_bg"].tolist(),
            marker="o", lw=1.2, markersize=3.5, color=col, alpha=0.85,
        )
        last = ss.iloc[-1]
        endpoints.append({
            "well":   well,
            "x_last": int(last["window_end_year"]),
            "y_last": float(last["MSL5_m_bg"]),
            "colour": col,
        })

    # 1.28.0 (D-293): the handbook mean spring levels are drawn on MSL9, not on MSL5
    ax.axhline(0, color="#333", lw=0.6)

    ax.set_xlabel("Hydrology year (window end)")
    ax.set_ylabel("5-year MSL (m, depth below ground)")
    ax.set_title("5-year MSL at van Willegen et al. (2025) quadrat-calibrated wells  "
                 f"(window ends {TRAJECTORY_START_YEAR}+)")

    # ── Collision-resolving right-edge labels ─────────────────────────────────
    # Reserve room on the right for a labelled column. We don't set ax.set_xlim
    # ourselves; matplotlib auto-scaled the data range. Stretch the right side
    # to make room for the label column without altering the data plot.
    ax.grid(alpha=0.25)
    cur_xmin, cur_xmax = ax.get_xlim()
    data_xmax = max(ep["x_last"] for ep in endpoints)
    label_col_x = data_xmax + 0.9
    connector_kink_x = data_xmax + 0.25
    ax.set_xlim(cur_xmin, label_col_x + 1.1)

    # Place labels as close to their line ends as a MIN_DY spacing allows:
    # start at the line ends and relax — any two neighbours closer than MIN_DY
    # are pushed apart equally, and the column is held inside the axes — so
    # crowded runs spread about their own centre and isolated labels stay on
    # their lines. With 20 wells (T41a-d, D-207) the old walk-down-then-push-up
    # pass let labels collide and drift off their lines.
    y_min, y_max = ax.get_ylim()
    span = y_max - y_min
    MIN_DY = 0.034 * span
    lo, hi = y_min + 0.02 * span, y_max - 0.02 * span
    endpoints_sorted = sorted(endpoints, key=lambda d: -d["y_last"])
    pos = np.array([ep["y_last"] for ep in endpoints_sorted], dtype=float)
    for _ in range(2000):
        moved = False
        pos = np.clip(pos, lo, hi)
        for i in range(len(pos) - 1):
            gap = pos[i] - pos[i + 1]
            if gap < MIN_DY * (1 - 1e-6):
                push = (MIN_DY - gap) / 2
                pos[i] += push
                pos[i + 1] -= push
                moved = True
        if not moved and pos.min() >= lo - 1e-9 and pos.max() <= hi + 1e-9:
            break
    for ep, ly in zip(endpoints_sorted, pos):
        ep["label_y"] = float(ly)

    # Draw connector lines and labels.
    for ep in endpoints_sorted:
        ax.plot(
            [ep["x_last"], connector_kink_x, label_col_x - 0.08],
            [ep["y_last"], ep["label_y"], ep["label_y"]],
            color=ep["colour"], lw=0.6, alpha=0.55, zorder=2,
        )
        ax.text(
            label_col_x, ep["label_y"], ep["well"].upper(),
            fontsize=7.5, va="center", ha="left",
            color=ep["colour"], fontweight="bold",
        )

    # Combined legend: thresholds + intervention markers
    misc_handles = int_handles   # 1.28.0 (D-293): the handbook levels are drawn on MSL9
    misc_labels  = int_labels
    ax.legend(misc_handles, misc_labels, loc="lower left", fontsize=7, ncol=1)
    fig.tight_layout()
    render_figure(fig, out)
    plt.close(fig)


def plot_msl5_map(latest_per_well: pd.DataFrame,
                  locations: pd.DataFrame,
                  elev: pd.DataFrame,
                  out: Path) -> None:
    """IDW surface of latest MSL5 (depth-below-ground) over the site grid."""
    locs = locations.copy()
    locs["well"] = locs["Name"].astype(str).str.strip().str.lower().str.replace(" ", "")
    el = elev.copy()
    el["well"] = el["Name"].astype(str).str.strip().str.lower().str.replace(" ", "")
    el = el[["well", "ground_elev_m"]].rename(columns={"ground_elev_m": "dem"})

    merged = (latest_per_well
              .merge(locs[["well", "E", "N"]], on="well", how="inner")
              .merge(el, on="well", how="left"))
    merged = merged.dropna(subset=["MSL5_m_bg", "E", "N"])
    if merged.empty:
        warn("no wells with both MSL5 and locations — skipping map")
        return

    fig, ax = plt.subplots(figsize=(10, 9))

    # DEM hillshade backdrop — map_utils signature: load_dem_hillshade(ax, data_dir, ...)
    try:
        result = load_dem_hillshade(ax, paths.DATA_DIR)
        # Returns (img, ok, dem_e_arr, dem_n_arr, dem_data) per 11b usage
        if isinstance(result, tuple) and len(result) >= 5:
            _, _ok, dem_e_arr, dem_n_arr, dem_data = result[:5]
        else:
            dem_e_arr = dem_n_arr = dem_data = None
    except Exception as e:
        warn(f"hillshade failed: {e}")
        dem_e_arr = dem_n_arr = dem_data = None

    # MSL5 IDW surface. Sign: deeper (more negative) = drier slack.
    vals = merged["MSL5_m_bg"].to_numpy()
    vmin_eff = float(min(vals.min(), -config.SD16 - 0.2))
    vmax_eff = float(max(vals.max(), 0.0))
    vcenter  = -config.SD15b
    # TwoSlopeNorm requires vmin < vcenter < vmax. Guard against degenerate runs.
    if not (vmin_eff < vcenter < vmax_eff):
        # fall back to a plain linear norm
        norm = mcolors.Normalize(vmin=vmin_eff, vmax=vmax_eff)
    else:
        norm = mcolors.TwoSlopeNorm(vmin=vmin_eff, vcenter=vcenter, vmax=vmax_eff)
    cmap = plt.get_cmap("RdYlBu")

    mesh, gx, gy, surf = add_idw_surface(
        ax=ax,
        df=merged,
        value_col="MSL5_m_bg",
        easting_col="E",
        northing_col="N",
        dem_col="dem",
        dem_e_arr=dem_e_arr,
        dem_n_arr=dem_n_arr,
        dem_data=dem_data,
        cmap=cmap,
        norm=norm,
        alpha=0.78,
    )

    cbar = fig.colorbar(mesh, ax=ax, shrink=0.6, pad=0.02)
    cbar.set_label("5-year MSL (m, below ground)\nvan Willegen et al. (2025)")

    # KML site features
    try:
        add_kml_features(ax, paths.DATA_DIR, include_streams=False)
    except Exception as e:
        warn(f"KML features failed: {e}")
    # Plot wells, distinguishing van Willegen quadrat wells
    is_quadrat = merged["well"].isin(VW_QUADRAT_WELLS)
    ax.scatter(merged.loc[~is_quadrat, "E"], merged.loc[~is_quadrat, "N"],
               s=22, facecolor="white", edgecolor="black", linewidth=0.7,
               zorder=5, label="Reference / extended well")
    ax.scatter(merged.loc[is_quadrat, "E"], merged.loc[is_quadrat, "N"],
               s=55, facecolor="yellow", edgecolor="black", linewidth=0.9,
               marker="D", zorder=6, label="van Willegen quadrat well")

    ax.set_xlabel("Easting (m, OSGB36)")
    ax.set_ylabel("Northing (m, OSGB36)")
    latest_year = int(latest_per_well["window_end_year"].max())
    ax.set_title(f"5-year mean spring water level (MSL) — window ending {latest_year}\n"
                 "van Willegen et al. (2025); SD15b/SD16 reference values from Curreli et al. (2013)")
    ax.legend(loc="lower right", fontsize=8)
    # Match the canonical site map extent used by Script 11b's summer-minima
    # figure and the other publication-quality spatial maps. Bounds live in
    # utils.config so all spatial figures stay in sync.
    ax.set_xlim(config.SITE_MAP_EAST_MIN,  config.SITE_MAP_EAST_MAX)
    ax.set_ylim(config.SITE_MAP_NORTH_MIN, config.SITE_MAP_NORTH_MAX)
    ax.set_aspect("equal")
    fig.tight_layout()
    render_figure(fig, out)
    plt.close(fig)


# ── Main ──────────────────────────────────────────────────────────────────────
def compute_equilibrium_wetness_index(elev: pd.DataFrame,
                                      locations: pd.DataFrame) -> pd.DataFrame:
    """
    Equilibrium wetness index (EWI): the steady-state water-table level implied
    by each well's fitted SSM coefficients under long-term mean climate.

    Setting the mean monthly change to zero in the SSM (report §3.4) and solving
    the head-dependent drainage term for the equilibrium displacement gives

        h_disp_eq = (β₁·P̄ − β₂·PET̄ + α) / β₃
        EWI_bg = h_disp_eq − DRAINAGE_DATUM          (ground frame, no upstand term)
               = (β₁·P̄ − β₂·PET̄) / β₃ − implied_datum_m

    1.34.0 (D-332): the coefficients are Model B (free intercept α), so the
    equilibrium is the level above Model B's implied datum DRAINAGE_DATUM − α/β₃.
    A well whose implied datum is not below ground has no index and is counted.
    Model A (α = 0, the datum DRAINAGE_DATUM) is carried beside it as
    EWI_m_bg_model_a.

    P̄, PET̄ are the full-record monthly-mean rainfall and PET (the same long-term
    climatology basis as the Script 21 scenario normals), so the index is
    climate-window-independent.

    Two network tiers (v1.3.1):
      * reference — β read from 03_master_data.csv (Script 03, reference-QA'd:
        leave-one-out, datum sensitivity, sign checks).
      * extended  — β fitted here from 01_wells_extended.csv via the shared
        fit_ssm(). These are single-pass fits WITHOUT the reference QA, flagged
        network='extended' and treated as lower-confidence downstream.
    """
    clim = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    P_bar   = float(clim["P_m"].mean())
    PET_bar = float(clim["PET"].mean())
    info(f"long-term monthly climate normals: P̄={P_bar:.4f} m  PET̄={PET_bar:.4f} m")

    # Upstand_m per well (pipe→bg), normalised exactly as plot_msl5_map does.
    el = elev.copy()
    el["well"] = el["Name"].astype(str).str.strip().str.lower().str.replace(" ", "")
    offset = el.set_index("well")["Upstand_m"]
    excluded = set(config.MSL5_EXCLUDED_WELLS)

    excluded_datum = {}            # 1.34.0 (D-332): Model B's implied datum not below ground
    n_cov_carried = [0]            # 1.36.0: wells whose full SE carries the alpha-beta_3 covariance

    def _ewi_a(b1, b2, b3):
        """Model A's index (α = 0, datum DRAINAGE_DATUM), the named sensitivity."""
        if not (np.isfinite(b1) and np.isfinite(b2) and np.isfinite(b3)) or b3 <= EWI_MIN_BETA3:
            return np.nan
        return (b1 * P_bar - b2 * PET_bar) / b3 - config.DRAINAGE_DATUM

    def _row(w, b1, b2, b3, network, cluster_id=np.nan,
             se1=np.nan, se2=np.nan, se3=np.nan, n_obs=np.nan,
             alpha=0.0, se_alpha=np.nan, corr_ab3=np.nan):
        if not (np.isfinite(b1) and np.isfinite(b2) and np.isfinite(b3)):
            return None
        if b3 <= EWI_MIN_BETA3:
            warn(f"{w.upper()} β₃={b3:.4f} ≤ {EWI_MIN_BETA3} — EWI undefined, skipped")
            return None
        alpha = float(alpha) if np.isfinite(alpha) else np.nan
        implied = config.DRAINAGE_DATUM - alpha / b3
        if not (np.isfinite(implied) and implied > 0):
            warn(f"{w.upper()} Model B implied datum {implied:+.2f} m is not below ground — EWI undefined, "
                 f"left out (D-332)")
            excluded_datum[w] = implied
            return None
        # 1.34.0 (D-332): Model B's equilibrium, α in the numerator (= the level above implied_datum_m)
        h_disp_eq = (b1 * P_bar - b2 * PET_bar + alpha) / b3
        ewi_bg = h_disp_eq - config.DRAINAGE_DATUM
        ups = offset.get(w, np.nan)

        # Uncertainty (v1.4.0). Subtracting the constant DRAINAGE_DATUM shifts
        # the value but not its uncertainty, so SE(EWI) = SE(h_disp_eq) and the
        # propagation is anchored on |h_disp_eq|, NOT on |EWI_m_bg|. Anchoring
        # on EWI_m_bg understates the error — severely at wells where the
        # equilibrium level sits near the datum and EWI_m_bg is close to zero.
        #
        #   β₃-only : the dominant term; h_disp_eq ∝ 1/β₃, so the relative error
        #             in β₃ passes straight through.
        #   full    : first-order propagation over all three coefficients,
        #             treating them as independent. Collinearity between the
        #             recharge and atmospheric-draw terms is mild network-wide
        #             (C4, the worst case, has VIF ≈ 1.11), so this is a close
        #             approximation rather than an exact joint interval.
        se_b3_term = abs(h_disp_eq) * (se3 / b3) if np.isfinite(se3) else np.nan
        # 1.34.0 (D-332): Model B adds α's own term, se_α/β₃. 1.36.0 (Martin 2026-11-13): and the α-β₃
        # covariance, cov = corr·se_α·se_β₃ (Script 03 1.32.0 publishes the correlation): with
        # h = num/β₃, ∂h/∂α = 1/β₃ and ∂h/∂β₃ = −num/β₃², so the cross term is −2·num·cov/β₃³. Where the
        # correlation is unavailable the term is left out (the independent approximation, as before);
        # β₁ and β₂ stay treated as independent (their collinearity is mild, above).
        _sa = se_alpha if alpha != 0.0 else 0.0
        if np.isfinite(se1) and np.isfinite(se2) and np.isfinite(se3) and np.isfinite(_sa):
            num = b1 * P_bar - b2 * PET_bar + alpha
            _cov = corr_ab3 * _sa * se3 if (alpha != 0.0 and np.isfinite(corr_ab3)) else 0.0
            var = ((P_bar * se1) ** 2
                   + (PET_bar * se2) ** 2
                   + _sa ** 2
                   + (num * se3 / b3) ** 2
                   - 2.0 * num * _cov / b3) / (b3 ** 2)
            se_full = float(np.sqrt(var)) if var > 0 else np.nan
            n_cov_carried[0] += int(_cov != 0.0)
        else:
            se_full = np.nan
        return dict(well=w, network=network,
                    beta_1_recharge=b1, beta_2_atmospheric_draw=b2,
                    beta_3_drainage=b3,
                    se_beta_1=se1, se_beta_2=se2, se_beta_3=se3, n_obs=n_obs,
                    alpha=alpha, se_alpha=se_alpha, corr_alpha_beta_3=corr_ab3, implied_datum_m=implied,
                    h_disp_eq_m=h_disp_eq,
                    EWI_m_bg=ewi_bg,
                    EWI_se_m_beta3=se_b3_term, EWI_se_m_full=se_full,
                    cluster_id=cluster_id)

    def _se_from_pvalue(beta, pval, n_obs, k=4):
        """Recover an OLS standard error from a committed coefficient/p-value.

        03_master_data.csv carries β, its two-sided p-value and n but not the
        standard error. The t statistic is t = β/SE on n−k degrees of freedom, so
        SE = β/|t| inverts exactly. k = 4 for Model B (β₁, β₂, β₃ and α; 1.34.0,
        D-332), k = 3 for the no-intercept Model A. Used only for the reference
        tier; extended-tier fits take se_beta_* straight from fit_ssm().
        """
        if not (np.isfinite(beta) and np.isfinite(pval) and np.isfinite(n_obs)):
            return np.nan
        df = int(n_obs) - k
        if df <= 0 or pval <= 0.0 or pval >= 1.0:
            return np.nan
        t = float(stats.t.isf(pval / 2.0, df))
        return abs(beta) / t if t > 0 else np.nan

    rows = []
    # ── reference tier: β from master_data ────────────────────────────────
    master = pd.read_csv(paths.INT_MASTER_DATA)
    master["well"] = master["Name_Original"].astype(str).str.strip().str.lower()
    for _, r in master.iterrows():
        if r["well"] in excluded:
            continue
        _b1 = r.get("beta_1_recharge", np.nan)
        _b2 = r.get("beta_2_atmospheric_draw", np.nan)
        _b3 = r.get("beta_3_drainage", np.nan)
        _n  = r.get("n", np.nan)
        _al = float(r.get("alpha", np.nan))
        row = _row(r["well"], _b1, _b2, _b3,
                   "reference", r.get("Cluster", np.nan),
                   se1=_se_from_pvalue(_b1, r.get("pvalue_beta_1", np.nan), _n),
                   se2=_se_from_pvalue(_b2, r.get("pvalue_beta_2", np.nan), _n),
                   se3=_se_from_pvalue(_b3, r.get("pvalue_beta_3", np.nan), _n),
                   n_obs=_n, alpha=_al,
                   se_alpha=_se_from_pvalue(_al, r.get("pvalue_alpha", np.nan), _n),
                   corr_ab3=float(r.get("corr_alpha_beta_3", np.nan)))      # 1.36.0
        if row:
            # Model A beside it (1.34.0, D-332): Script 03's *_model_a columns
            _a = [float(r.get(f"{c}_model_a", np.nan))
                  for c in ("beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage")]
            row.update(beta_1_recharge_model_a=_a[0], beta_2_atmospheric_draw_model_a=_a[1],
                       beta_3_drainage_model_a=_a[2],
                       se_beta_3_model_a=float(r.get("se_beta_3_model_a", np.nan)),
                       EWI_m_bg_model_a=_ewi_a(*_a))
            rows.append(row)

    # ── extended tier: fit β here via the shared fit_ssm() ────────────────
    try:
        ext = pd.read_csv(paths.INT_WELLS_EXTENDED, index_col=0, parse_dates=True)
    except Exception as e:
        ext = None
        warn(f"extended-network file unavailable, EWI reference-only: {e}")
    if ext is not None:
        n_ext_fit = 0
        for w in ext.columns:
            wl = str(w).strip().lower()
            if wl in excluded:
                continue
            # 1.34.0 (D-332): Model B (free intercept, beta_3 bounded below) is the index's fit;
            # Model A (no intercept) is fitted beside it on the same record for the *_model_a columns.
            try:
                # 1.38.0 (D-349 (1)): D-347's record window, stated (it was fit_ssm's former silent default)
                fit = fit_ssm(h_series=ext[w], climate=clim, intercept=True, with_corr=True,
                              start=RECORD_FIT_START)
            except Exception as e:
                warn(f"extended {wl.upper()} SSM fit failed: {str(e)[:50]}")
                continue
            if not fit:                       # fit_ssm returns None for < min_obs
                continue
            row = _row(wl, fit.get("beta_1_recharge", np.nan),
                       fit.get("beta_2_atmospheric_draw", np.nan),
                       fit.get("beta_3_drainage", np.nan), "extended",
                       se1=fit.get("se_beta_1", np.nan),
                       se2=fit.get("se_beta_2", np.nan),
                       se3=fit.get("se_beta_3", np.nan),
                       n_obs=fit.get("n", np.nan),
                       alpha=fit.get("alpha", np.nan), se_alpha=fit.get("se_alpha", np.nan),
                       corr_ab3=fit.get("corr_alpha_beta_3", np.nan))           # 1.36.0
            if row:
                # The persistence expectation's beta_3_B (1.23.0, D-216) is this same Model B fit
                row.update(beta_3_B=fit.get("beta_3_drainage", np.nan),
                           pvalue_beta_3_B=fit.get("pvalue_beta_3", np.nan),
                           n_B=fit.get("n", np.nan))
                try:
                    fa = fit_ssm(h_series=ext[w], climate=clim, start=RECORD_FIT_START)   # 1.38.0 (D-349)
                except Exception:
                    fa = None
                _a = ([float(fa.get(c, np.nan)) for c in
                       ("beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage")]
                      if fa else [np.nan] * 3)
                row.update(beta_1_recharge_model_a=_a[0], beta_2_atmospheric_draw_model_a=_a[1],
                           beta_3_drainage_model_a=_a[2],
                           se_beta_3_model_a=float(fa.get("se_beta_3", np.nan)) if fa else np.nan,
                           EWI_m_bg_model_a=_ewi_a(*_a))
                rows.append(row); n_ext_fit += 1
        info(f"extended-network SSM fits contributing to EWI: {n_ext_fit}")

    ewi = pd.DataFrame(rows)
    ewi.attrs["excluded_datum"] = dict(excluded_datum)     # 1.34.0 (D-332), counted in report numbers
    ewi.attrs["n_cov_carried"] = int(n_cov_carried[0])     # 1.36.0
    if excluded_datum:
        note("EWI left out where Model B's implied datum is not below ground: "
             + ", ".join(f"{k.upper()} ({v:+.2f} m)" for k, v in sorted(excluded_datum.items())))
    if ewi.empty:
        return ewi
    # Model B for the reference tier (1.23.0, D-216): Script 03's per-well fits on the
    # comparison window, the basis the reference Model A beta above already has.
    try:
        mb = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
        mb = mb[mb["level"] == "well"].copy()
        mb["well"] = mb["well"].astype(str).str.strip().str.lower()
        mb = mb.set_index("well")
        is_ref = ewi["network"] == "reference"
        for col_out, col_in in (("beta_3_B", "beta_3_B"), ("pvalue_beta_3_B", "pvalue_beta_3_B"),
                                ("n_B", "n")):
            vals = ewi.loc[is_ref, "well"].map(mb[col_in])
            if col_out not in ewi.columns:
                ewi[col_out] = np.nan
            ewi.loc[is_ref, col_out] = vals
    except Exception as e:
        warn(f"Model B per-well fits (03_16) unavailable — persistence falls back to NaN: {e}")
        for col in ("beta_3_B", "pvalue_beta_3_B", "n_B"):
            if col not in ewi.columns:
                ewi[col] = np.nan
    # attach canonical cluster for extended wells (Pearson site-wide integration:
    # reference keeps its Original_Cluster; extended takes Best_Match_Cluster).
    try:
        site = pd.read_csv(paths.INT_PEAR_AUDIT_SITEWIDE)
        site["well"] = site["Well_Normalised"].astype(str).str.strip().str.lower()
        smap = site.set_index("well").apply(
            lambda r: r["Original_Cluster"] if pd.notna(r["Original_Cluster"])
            else r["Best_Match_Cluster"], axis=1)
        ewi["cluster_id"] = ewi.apply(
            lambda r: r["cluster_id"] if pd.notna(r["cluster_id"])
            else smap.get(r["well"], np.nan), axis=1)
    except Exception as e:
        warn(f"site-wide cluster attach failed (extended wells uncluster'd): {e}")
    ewi["cluster_id"]    = ewi["cluster_id"].astype("Int64")
    ewi["cluster_label"] = ewi["cluster_id"].map(config.CLUSTER_LABELS)
    locs = locations.copy()
    locs["well"] = locs["Name"].astype(str).str.strip().str.lower().str.replace(" ", "")
    _excl = ewi.attrs.get("excluded_datum", {})
    _ncov = ewi.attrs.get("n_cov_carried", 0)
    ewi = ewi.merge(locs[["well", "E", "N"]], on="well", how="left")
    ewi.attrs["excluded_datum"] = _excl                    # merge drops attrs
    ewi.attrs["n_cov_carried"] = _ncov
    return ewi


def compute_ewi_msl5_comparison(ewi: pd.DataFrame,
                                latest: pd.DataFrame) -> tuple:
    """
    Per-well comparison of observed MSL5 against EWI-predicted MSL5 (v1.3.1).

    EWI is on its own (deeper-biased) scale, so it is calibrated onto the van
    Willegen MSL5 scale by an OLS fit of observed MSL5 on EWI across all wells
    carrying both (reference + extended). The fitted MSL5_pred is then reported
    per well alongside the observed value and the residual, so the prediction
    can be weighed directly. Wells with EWI but no observed MSL5 are retained
    with MSL5_pred only (unweighable, residual NaN).

    Returns (comparison_df, calibration_dict). No map — the report presents this
    as a per-well table / match-band summary (see report §4.8.5).
    """
    vw = {str(w).strip().lower() for w in VW_NUMERIC_WELLS}
    latest = latest.copy()
    latest["well"] = latest["well"].astype(str).str.strip().str.lower()
    comp = ewi.merge(latest[["well", "MSL5_m_bg", "window_end_year"]],
                     on="well", how="left")

    # Open-dune scope: EWI-predicted MSL5 is calibrated and reported as an
    # open-dune metric (C1–C3), mirroring MSL5's own open-dune framing (§4.8.4).
    # C4/C3f forest wells are predicted but flagged out-of-scope — the coefficients
    # are least constrained there (§4.9.2) and predictions degrade badly.
    # D-348: open = the groups outside FOREST_CIDS (C1, C2, C3o), as [1, 2, 3] was. 1.38.0 (D-349 (8)): an open/forest
    # scope is a land-cover question, so the EDGE wells (cluster_series.is_edge: inside, or within
    # config.LANDCOVER_EDGE_M of, the 2017 clearfell or the 1995 broadleaf restock) are out of it; this replaces the
    # single set-aside well WMC3 (config.LANDCOVER_SET_ASIDE_WELLS, retired).
    from utils.cluster_series import is_edge
    comp["open_dune_scope"] = (comp["cluster_id"].notna()
                               & ~comp["cluster_id"].isin(config.FOREST_CIDS)
                               & ~comp["well"].astype(str).map(is_edge))

    cal = comp[(comp["open_dune_scope"])].dropna(subset=["EWI_m_bg", "MSL5_m_bg"])
    if len(cal) < 3:
        warn("too few open-dune wells with both EWI and observed MSL5 — comparison skipped")
        return pd.DataFrame(), {}
    b, a = np.polyfit(cal["EWI_m_bg"].to_numpy(), cal["MSL5_m_bg"].to_numpy(), 1)
    comp["MSL5_pred_m_bg"] = a + b * comp["EWI_m_bg"]
    comp["residual_mm"] = (comp["MSL5_pred_m_bg"] - comp["MSL5_m_bg"]) * 1000.0
    comp["in_van_willegen"] = comp["well"].isin(vw)

    # headline stats on the open-dune (in-scope) weighable wells
    scoped = comp[comp["open_dune_scope"]].dropna(subset=["residual_mm"])
    r = float(np.corrcoef(cal["EWI_m_bg"], cal["MSL5_m_bg"])[0, 1])
    rmse = float(np.sqrt((scoped["residual_mm"] ** 2).mean()))
    calib = dict(intercept_a=float(a), slope_b=float(b), r=r, r2=r * r,
                 rmse_mm_open_dune=rmse, n_calibration=int(len(cal)),
                 scope="open_dune_C1_C3")

    out = comp[["well", "network", "cluster_label", "open_dune_scope",
                "in_van_willegen", "EWI_m_bg", "MSL5_m_bg", "MSL5_pred_m_bg",
                "residual_mm", "window_end_year", "E", "N"]].copy()
    out = out.rename(columns={"cluster_label": "cluster",
                              "MSL5_m_bg": "MSL5_obs_m_bg",
                              "window_end_year": "obs_window_end"})
    out["well"] = out["well"].str.upper()
    out = out.sort_values(["network", "MSL5_obs_m_bg"], na_position="last")
    return out, calib





def ewi_msl9_sensitivity(comp: pd.DataFrame, per_well9_incl: pd.DataFrame,
                         ebf_df: pd.DataFrame | None) -> dict:
    """1.33.0 (Martin 2026-11-03 "Let's add it"): the EWI calibration and the Ellenberg-F test repeated on MSL9.

    Each well's latest admissible MSL9 (Pass 4b) replaces its latest MSL5. The calibration is refitted on the
    same open-dune scope (C1-C3) as Pass 6, over every open-dune well with an MSL9, and both calibrations are
    refitted on the wells carrying both metrics so the two are compared on one sample. Ellenberg-F is
    correlated with MSL9 across the Pass 7 piezometers that carry one. A sensitivity: MSL5 stays the
    calibration target and the vegetation benchmark, as van Willegen et al.'s metric."""
    nums: dict = {}
    if comp is None or comp.empty or per_well9_incl.empty:
        return nums
    lat9 = (per_well9_incl.dropna(subset=["MSL9_m_bg"]).sort_values("window_end_year")
            .groupby("well").tail(1))
    lat9 = lat9.assign(well=lat9["well"].astype(str).str.strip().str.upper())
    x = comp.merge(lat9[["well", "MSL9_m_bg"]], on="well", how="left")
    od = x[x["open_dune_scope"].astype(bool)]

    def _fit(df: pd.DataFrame, y: str) -> dict:
        df = df.dropna(subset=["EWI_m_bg", y])
        b, a = np.polyfit(df["EWI_m_bg"].to_numpy(), df[y].to_numpy(), 1)
        res = (a + b * df["EWI_m_bg"] - df[y]) * 1000.0
        return dict(n=int(len(df)), intercept_a=float(a), slope_b=float(b),
                    r=float(np.corrcoef(df["EWI_m_bg"], df[y])[0, 1]),
                    rmse_mm=float(np.sqrt((res ** 2).mean())))

    if od.dropna(subset=["EWI_m_bg", "MSL9_m_bg"]).shape[0] < 3:
        warn("too few open-dune wells with both EWI and MSL9 — MSL9 sensitivity skipped")
        return nums
    nums.update({f"ewi_msl9_{k}": v for k, v in _fit(od, "MSL9_m_bg").items()})
    both = od.dropna(subset=["EWI_m_bg", "MSL5_obs_m_bg", "MSL9_m_bg"])
    f5, f9 = _fit(both, "MSL5_obs_m_bg"), _fit(both, "MSL9_m_bg")
    nums.update({"ewi_msl9_common_n": f5["n"],
                 "ewi_msl9_common_r_msl5": f5["r"], "ewi_msl9_common_rmse_mm_msl5": f5["rmse_mm"],
                 "ewi_msl9_common_r_msl9": f9["r"], "ewi_msl9_common_rmse_mm_msl9": f9["rmse_mm"],
                 "ewi_msl9_common_msl5_minus_msl9_median_mm":
                     float(((both["MSL5_obs_m_bg"] - both["MSL9_m_bg"]) * 1000.0).median())})
    if ebf_df is not None and not ebf_df.empty:
        e = ebf_df.assign(well=ebf_df["piezo"].astype(str).str.strip().str.upper())
        e = e.merge(lat9[["well", "MSL9_m_bg"]], on="well", how="left").dropna(subset=["EbF", "MSL9_m_bg"])
        if len(e) >= 3:
            nums.update({"ebf_msl9_n": int(len(e)),
                         "ebf_msl9_r": float(np.corrcoef(e["EbF"], e["MSL9_m_bg"])[0, 1])})
    return nums


def compute_ebf_crossvalidation(elev: pd.DataFrame):
    """
    One-off-in-code, pipeline-generated Ellenberg-F cross-validation (v1.3.3).

    Reads the documented external van Willegen ecohydrology dataset
    (paths.DATA_ELLENBERG_EXT; van Willegen et al. 2024, Mendeley Data). If the
    file is absent the Pass is skipped cleanly and the rest of Script 26 runs.

    Across the van Willegen piezometers (T41a-d each its own), regresses mean Ellenberg-F on three
    water-table metrics — observed MSL5, the equilibrium index on the annual
    climatology, and on the spring climatology — reporting per-metric r (Fisher-z
    CI), RMSE (bootstrap CI), the Williams test for MSL5 vs the annual index, and
    A–D match bands. Correlations/RMSE are datum-invariant, so pipe-frame EWI and
    the dataset's own Mean Spring are used directly.

    Returns (per_well_df, summary_dict) or (None, None) if the input is absent.
    """
    from scipy.stats import pearsonr, t as _t
    xlsx = paths.DATA_ELLENBERG_EXT
    if not xlsx.exists():
        warn(f"external Ellenberg dataset not found at {xlsx} — EbF Pass skipped "
             f"(obtain from Mendeley doi:10.17632/p4xvb6xxp9.1)")
        return None, None
    try:
        _sheets = set(pd.ExcelFile(xlsx).sheet_names)
        _need = {"meanEbF", "Hydrology_metric_YearB"}
        if not _need.issubset(_sheets):
            warn(f"Ellenberg dataset at {xlsx} is missing sheet(s) {_need - _sheets} "
                 f"(found {sorted(_sheets)}) — EbF Pass skipped")
            return None, None
        ebf = pd.read_excel(xlsx, "meanEbF")
        yb = pd.read_excel(xlsx, "Hydrology_metric_YearB")
    except Exception as e:
        warn(f"Ellenberg dataset at {xlsx} present but unreadable ({type(e).__name__}: "
             f"{str(e)[:80]}) — EbF Pass skipped (needs openpyxl and the meanEbF / "
             f"Hydrology_metric_YearB sheets)")
        return None, None
    for c in ["EbF1a", "EbF1b", "EbF1c", "EbF1d"]:
        ebf[c] = pd.to_numeric(ebf[c], errors="coerce")
    ebf["EbF"] = ebf[["EbF1a", "EbF1b", "EbF1c", "EbF1d"]].mean(axis=1)
    ebf["piezo"] = (ebf["ID"].astype(str).str.rsplit("_", n=1).str[0]
                    .str.replace(r"-\d+$", "", regex=True).str.lower())
    ebf = ebf.dropna(subset=["EbF"]).groupby("piezo")["EbF"].mean()

    # observed MSL5 (dataset's own Mean Spring, 5-yr rolling, per-piezo mean)
    yb["piezo"] = yb["Statistic"].astype(str).str.replace(r"-\d+$", "", regex=True).str.lower()
    piv = yb.pivot_table(index="Year", columns="piezo", values="Mean Spring")
    msl5 = piv.rolling(5, min_periods=5).mean().mean().rename("MSL5")

    # EWI per piezometer from committed β on annual and spring climatologies
    clim = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    P_ann, PET_ann = clim["P_m"].mean(), clim["PET"].mean()
    sp = clim[clim.index.month.isin(config.MSL_SPRING_MONTHS)]
    P_sp, PET_sp = sp["P_m"].mean(), sp["PET"].mean()
    md = pd.read_csv(paths.INT_MASTER_DATA); md["piezo"] = md["Name_Original"].str.lower()
    # 1.34.0 (D-332): Model B, run at its implied datum (03 implied_datum_m); a well whose implied
    # datum is not below ground has no index. Model A (DRAINAGE_DATUM, *_model_a) beside it.
    _dd = md["implied_datum_m"].where(md["implied_datum_m"] > 0)
    md["EWI_annual"] = (md["beta_1_recharge"] * P_ann - md["beta_2_atmospheric_draw"] * PET_ann) \
        / md["beta_3_drainage"] - _dd
    md["EWI_spring"] = (md["beta_1_recharge"] * P_sp - md["beta_2_atmospheric_draw"] * PET_sp) \
        / md["beta_3_drainage"] - _dd
    md["EWI_annual_model_a"] = (md["beta_1_recharge_model_a"] * P_ann
                                - md["beta_2_atmospheric_draw_model_a"] * PET_ann) \
        / md["beta_3_drainage_model_a"] - config.DRAINAGE_DATUM
    _coef_cols = ["beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage"]
    md = md.set_index("piezo")[["EWI_annual", "EWI_spring", "EWI_annual_model_a", "Cluster"] + _coef_cols]

    df = pd.DataFrame({"EbF": ebf}).join(msl5).join(md).dropna(subset=["EbF", "MSL5", "EWI_annual"])
    n = len(df)

    def _fit(col, B=5000):
        x, y = df[col].to_numpy(), df["EbF"].to_numpy()
        b, a = np.polyfit(x, y, 1); pred = a + b * x
        res = np.abs(y - pred); rmse = float(np.sqrt(np.mean((y - pred) ** 2)))
        r = float(pearsonr(x, y)[0])
        z, se = np.arctanh(r), 1 / np.sqrt(len(x) - 3)
        rlo, rhi = np.tanh(z - 1.96 * se), np.tanh(z + 1.96 * se)
        rng = np.random.default_rng(0); bs = []
        for _ in range(B):
            i = rng.integers(0, len(x), len(x))
            bb, aa = np.polyfit(x[i], y[i], 1)
            bs.append(np.sqrt(np.mean((y[i] - (aa + bb * x[i])) ** 2)))
        return dict(r=r, r_lo=float(rlo), r_hi=float(rhi), rmse=rmse,
                    rmse_lo=float(np.percentile(bs, 2.5)), rmse_hi=float(np.percentile(bs, 97.5)),
                    resid=res)

    fit = {c: _fit(c) for c in ["MSL5", "EWI_annual", "EWI_spring"]}
    # 1.34.0 (D-332): Model A's annual index beside it, on the same piezometers where it is defined
    if df["EWI_annual_model_a"].notna().all():
        fit["EWI_annual_model_a"] = _fit("EWI_annual_model_a")

    # Williams' test: MSL5 vs annual EWI as EbF predictors (dependent)
    def _williams(col):
        r_ey = pearsonr(df["MSL5"], df["EbF"])[0]
        r_ez = pearsonr(df[col], df["EbF"])[0]
        r_yz = pearsonr(df["MSL5"], df[col])[0]
        R = (1 - r_ey**2 - r_ez**2 - r_yz**2) + 2 * r_ey * r_ez * r_yz
        t_w = (r_ey - r_ez) * np.sqrt((n - 1) * (1 + r_yz) /
              (2 * ((n - 1) / (n - 3)) * R + ((r_ey + r_ez)**2 / 4) * (1 - r_yz)**3))
        return float(t_w), float(2 * (1 - _t.cdf(abs(t_w), n - 3)))
    t_w, p_w = _williams("EWI_annual")
    t_w_a, p_w_a = (_williams("EWI_annual_model_a") if "EWI_annual_model_a" in fit
                    else (float("nan"), float("nan")))

    # A–D match bands (Ellenberg-F units), MSL5 vs annual EWI
    edges = [0, 0.15, 0.30, 0.50, np.inf]; labs = ["A", "B", "C", "D"]
    bands = {}
    for lab, lo, hi in zip(labs, edges[:-1], edges[1:]):
        bands[lab] = (int(((fit["MSL5"]["resid"] > lo) & (fit["MSL5"]["resid"] <= hi)).sum()),
                      int(((fit["EWI_annual"]["resid"] > lo) & (fit["EWI_annual"]["resid"] <= hi)).sum()))

    out = df.copy(); out.index.name = "piezo"; out = out.reset_index()
    out["piezo"] = out["piezo"].str.upper()
    out["resid_MSL5"] = fit["MSL5"]["resid"]
    out["resid_EWI_annual"] = fit["EWI_annual"]["resid"]
    out = out[["piezo", "Cluster", "EbF", "MSL5", "EWI_annual", "EWI_spring",
               "resid_MSL5", "resid_EWI_annual", "EWI_annual_model_a"]]

    # 1.20.0: Pearson r of Ellenberg-F with each SSM coefficient over the same
    # piezometers, so the "no single coefficient predicts it nearly as well"
    # comparison against the equilibrium index has committed numbers behind it.
    coef_r = {}
    for c in _coef_cols:
        _pair = df[[c, "EbF"]].dropna()
        if len(_pair) > 2:
            coef_r[c] = float(pearsonr(_pair[c], _pair["EbF"])[0])

    summary = dict(n=n, fit=fit, williams_t=float(t_w), williams_p=p_w, bands=bands,
                   williams_t_model_a=t_w_a, williams_p_model_a=p_w_a,
                   coef_r=coef_r, coef_n=int(df[_coef_cols].notna().all(axis=1).sum()),
                   r_MSL5=fit["MSL5"]["r"], r_EWI_annual=fit["EWI_annual"]["r"])
    return out, summary


def plot_ebf_scatter(df: pd.DataFrame, summary: dict, out: Path) -> None:
    """Three-panel between-well EbF scatter: MSL5 | annual EWI | spring EWI (Fig XX)."""
    panels = [("MSL5", "5-yr mean spring level MSL5 (m)", "(a) Observed MSL5"),
              ("EWI_annual", "Equilibrium index, annual climate (m)", "(b) EWI — annual"),
              ("EWI_spring", "Equilibrium index, spring climate (m)", "(c) EWI — spring")]
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.2), sharey=True)
    for ax, (col, xlab, title) in zip(axes, panels):
        for cid in sorted(df["Cluster"].dropna().astype(int).unique()):
            s = df[df["Cluster"] == cid]
            ax.scatter(s[col], s["EbF"], s=55, edgecolor="k", linewidth=0.4,
                       color=config.CLUSTER_COLOURS.get(cid, "grey"),
                       label=config.CLUSTER_LABELS.get(cid, f"C{cid}"), zorder=3)
        m, c = np.polyfit(df[col], df["EbF"], 1); xs = np.array([df[col].min(), df[col].max()])
        ax.plot(xs, m * xs + c, "k--", lw=1, zorder=2)
        r = summary["fit"][col]["r"]
        ax.set_xlabel(xlab); ax.set_title(f"{title}\nr = {r:+.2f}  (n = {summary['n']})", fontsize=10)
    axes[0].set_ylabel("Mean Ellenberg-F (moisture)")
    axes[2].legend(fontsize=7, loc="lower right", title="Habitat")
    fig.tight_layout(); render_figure(fig, out); plt.close(fig)


def _partial_spearman(frame: pd.DataFrame, x: str, y: str, z: str):
    """Rank partial correlation of x and y controlling for z.

    Spearman ranks are regressed on the control's ranks and the residuals
    correlated, which is the standard rank analogue of a partial correlation.
    Returns (r, p, n); NaNs if fewer than four complete cases.
    """
    d = frame[[x, y, z]].dropna()
    if len(d) < 4:
        return np.nan, np.nan, len(d)
    xr, yr, zr = (stats.rankdata(d[c]) for c in (x, y, z))
    rx = xr - np.poly1d(np.polyfit(zr, xr, 1))(zr)
    ry = yr - np.poly1d(np.polyfit(zr, yr, 1))(zr)
    r, p = stats.pearsonr(rx, ry)
    return float(r), float(p), len(d)


# ── Pass 7b: reproduction of van Willegen's published spring levels ──────────
def curreli_min_quadrat_bands(repro_df: pd.DataFrame, per_well_min: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """D-297 (1.30.0): each quadrat's rolling annual minimum on its own surveyed ground, banded against Curreli.

    The quadrat level is the piezometer's pipeline level less the quadrat's datum offset (``datum_offset_m``,
    pipeline minus published, Pass 7b), on the headline window (config.CURRELI_MIN_WINDOW_YEARS)."""
    w = config.CURRELI_MIN_WINDOW_YEARS
    off = repro_df.groupby("quadrat").agg(piezo=("piezo", "first"), datum_offset_m=("datum_offset_m", "first"))
    pm = per_well_min[per_well_min["window_years"] == w]
    rows = []
    for q, r in off.iterrows():
        sub = pm[pm["well"] == str(r["piezo"]).lower()]
        for x in sub.itertuples():
            lvl = float(x.MINw_m_bg) - float(r["datum_offset_m"])
            rows.append(dict(quadrat=q, piezometer=r["piezo"], cluster_label=x.cluster_label,
                             window_end_year=int(x.window_end_year), MINw_piezometer_m_bg=float(x.MINw_m_bg),
                             datum_offset_m=float(r["datum_offset_m"]), MINw_quadrat_m=lvl,
                             band=band(lvl, CURRELI_SUMMER)))
    qb = pd.DataFrame(rows)
    nums = {}
    if qb.empty:
        return qb, nums
    for tag, end in (("curreli_window", config.CURRELI_WINDOW_END_YEAR), ("latest", int(qb["window_end_year"].max()))):
        g = qb[qb["window_end_year"] == end]
        bc = band_counts(g["MINw_quadrat_m"], CURRELI_SUMMER)
        nums[f"curreli_quadrat_{tag}_window_end"] = end
        nums[f"curreli_quadrat_{tag}_n_quadrats"] = int(bc["n"])
        nums[f"curreli_quadrat_{tag}_n_piezometers"] = int(g["piezometer"].nunique())
        for b in band_names(CURRELI_SUMMER):
            nums[f"curreli_quadrat_{tag}_{b}"] = int(bc[b])
        nums[f"curreli_quadrat_{tag}_median_m"] = float(g["MINw_quadrat_m"].median()) if len(g) else np.nan
    # change from Curreli's own window on the quadrats present at both ends (fixed panel), at the latest
    # window-end and across every later window-end (the window-choice check, as Script 34 does for MSL5)
    piv = qb.pivot(index="quadrat", columns="window_end_year", values="MINw_quadrat_m")
    base = config.CURRELI_WINDOW_END_YEAR
    meds, all_deeper = [], True
    for end in [c for c in piv.columns if c > base + config.CURRELI_MIN_WINDOW_YEARS - 1]:
        c = piv[[base, end]].dropna()
        if c.empty:
            continue
        d = c[end] - c[base]
        meds.append(float(d.median()))
        all_deeper &= bool((d < 0).all())
        if end == piv.columns.max():
            nums["curreli_quadrat_change_n_common"] = int(len(d))
            nums["curreli_quadrat_change_n_piezometers"] = int(qb[qb.quadrat.isin(c.index)]["piezometer"].nunique())
            nums["curreli_quadrat_change_n_deeper"] = int((d < 0).sum())
            nums["curreli_quadrat_change_median_m"] = float(d.median())
            nums["curreli_quadrat_change_min_m"] = float(d.min())
            nums["curreli_quadrat_change_max_m"] = float(d.max())
            for b in band_names(CURRELI_SUMMER):
                nums[f"curreli_quadrat_change_base_{b}"] = int((qb[(qb.window_end_year == base)
                                                                  & qb.quadrat.isin(c.index)]["band"] == b).sum())
                nums[f"curreli_quadrat_change_latest_{b}"] = int((qb[(qb.window_end_year == end)
                                                                    & qb.quadrat.isin(c.index)]["band"] == b).sum())
    if meds:
        nums["curreli_quadrat_change_later_ends_median_shallowest_m"] = max(meds)
        nums["curreli_quadrat_change_later_ends_median_deepest_m"] = min(meds)
        nums["curreli_quadrat_change_later_ends_n"] = len(meds)
        nums["curreli_quadrat_change_later_ends_all_deeper"] = int(all_deeper)
    return qb, nums


def compute_vw_reproduction(per_well: pd.DataFrame):
    """How closely the pipeline's per-well MSL5 reproduces van Willegen et al.'s
    own five-year mean spring levels — per QUADRAT, which is how they publish.

    What their data are (found 2026-09-21): each piezometer carries several
    quadrat series (CEH9-1 … CEH9-10), and within a piezometer they are exact
    constant shifts of one another — the same dipwell readings re-referenced to
    each quadrat's own ground surface, with up to half a metre of relief between
    a dipwell's quadrats. So the comparison is not an independent measurement of
    the water table; it is a check that the two processing chains (month
    labelling, spring definition, windowing) agree, and the per-quadrat
    constant is the number a reader needs to set a level quoted here against a
    quadrat-referenced one.

    Their series: Hydrology_metric_YearB, Mean Spring per quadrat-year, rolled
    to a five-year mean as Pass 7 does. Ours: Pass 2's MSL5_m_bg by window-end
    year at the quadrat's piezometer. Paired on window-end; the datum offset is
    the mean of ours − theirs at that quadrat; the reproduction statistics are
    the mean absolute and RMS residual after it. Under config.MSL_SPRING_MONTHS
    = (2, 3, 4) the residual is expected to be at the rounding floor (D-189).

    Returns (per_pair DataFrame, dict of scalars) or (None, {}) when the
    external dataset is absent.
    """
    xlsx = paths.DATA_ELLENBERG_EXT
    if not xlsx.exists():
        warn(f"external Ellenberg dataset not found at {xlsx} — reproduction check skipped")
        return None, {}
    try:
        yb = pd.read_excel(xlsx, "Hydrology_metric_YearB")
    except Exception as e:
        warn(f"Ellenberg dataset unreadable ({type(e).__name__}) — reproduction check skipped")
        return None, {}
    yb["quadrat"] = yb["Statistic"].astype(str).str.upper()
    theirs = yb.pivot_table(index="Year", columns="quadrat", values="Mean Spring").rolling(5, min_periods=5).mean()
    ours = per_well.pivot_table(index="window_end_year", columns="well", values="MSL5_m_bg")
    rows = []
    for q in theirs.columns:
        p = q.rsplit("-", 1)[0].lower()
        if p not in ours.columns:
            continue
        j = pd.concat([ours[p], theirs[q]], axis=1, keys=["ours", "theirs"]).dropna()
        for yr, r in j.iterrows():
            rows.append(dict(quadrat=q, piezo=p.upper(), window_end_year=int(yr), msl5_pipeline_m=float(r["ours"]),
                             msl5_published_m=float(r["theirs"]), diff_m=float(r["ours"] - r["theirs"])))
    if not rows:
        warn("no (quadrat, window-end) pair shared with the dataset — reproduction check skipped")
        return None, {}
    df = pd.DataFrame(rows)
    df["datum_offset_m"] = df.groupby("quadrat")["diff_m"].transform("mean")     # fixed per quadrat
    df["resid_m"] = df["diff_m"] - df["datum_offset_m"]
    offsets = df.groupby("quadrat")["datum_offset_m"].first()
    relief = df.groupby("piezo")["datum_offset_m"].agg(lambda x: x.max() - x.min())
    nums = {
        "vw_repro_n_piezometers": int(df["piezo"].nunique()),
        "vw_repro_n_quadrats": int(df["quadrat"].nunique()),
        "vw_repro_n_pairs": int(len(df)),
        "vw_repro_mad_mm": float(df["resid_m"].abs().mean()) * 1000.0,
        "vw_repro_median_abs_mm": float(df["resid_m"].abs().median()) * 1000.0,
        "vw_repro_rmse_mm": float(np.sqrt(np.mean(df["resid_m"] ** 2))) * 1000.0,
        "vw_repro_datum_offset_mean_mm": float(offsets.mean()) * 1000.0,
        "vw_repro_datum_offset_min_mm": float(offsets.min()) * 1000.0,
        "vw_repro_datum_offset_max_mm": float(offsets.max()) * 1000.0,
        "vw_repro_quadrat_relief_max_mm": float(relief.max()) * 1000.0,
    }
    return df, nums


# ── Pass 7e: community reference values (T-63, Supplementary Note S12) ────────
def _norm_quadrat(ident: str):
    """Curreli's quadrat identifier ("ceh1-01", "CEH5-03") as van Willegen's ("CEH1-1"). None when the identifier
    is marked uncertain ("nw5-05(?)") or does not parse."""
    m = re.match(r"^([A-Za-z]+\d*[A-Za-z]?\d*)-0*(\d+)$", str(ident).strip())
    return f"{m.group(1).upper()}-{m.group(2)}" if m else None


# T-63's spring-row gate (Martin 2026-12-08, "1. Release the spring rows on the regression test, listing SD14c and
# SD14d as outside 2 SE"): the assignments released on the regression reproduction - the per-quadrat ones, which
# scored 8 of 10 there. Held here, not in curreli_table4.py, because it is this script's rule (one consumer).
SPRING_RELEASE_ON_REGRESSION = ("top", "agree")


def community_reference_values(repro_df: pd.DataFrame, annual: pd.DataFrame, per_well: pd.DataFrame):
    """T-63 (Note S12): per NVC community, the mean, standard errors, range and counts of the four-year mean annual
    minimum and maximum (the reproduction rows, against Curreli et al. 2013 Table 4) and of the annual and five-year
    mean spring level (the spring rows), at Curreli's 2010-classified quadrats on their own ground.

    A quadrat's level is its piezometer's pipeline level less the quadrat's datum offset (Pass 7b), as Pass 7c does.
    Two assignments: "top" (Curreli's best match per quadrat) and "agree" (top and group match the same community, a
    proxy for her core good-quality quadrats); the core-and-transitional groups (SD14, SD15, SD16) take the group of
    the top match. Spring rows are written only for an assignment whose reproduction passes (S12.5).
    Returns (table, nums); an empty table when the private input is absent."""
    nums = {}
    if not ct4.CURRELI_NVC_FILE.exists():
        skipped(f"community reference values (T-63) - {ct4.CURRELI_NVC_FILE.name} is not present (private input)")
        return pd.DataFrame(), nums
    lines = [l.split() for l in ct4.CURRELI_NVC_FILE.read_text().splitlines() if len(l.split()) == 2]
    q = pd.DataFrame([(a, *b.split("/", 1)) for a, b in lines if "/" in b], columns=["ident", "top", "grp"])
    q["quadrat"] = q["ident"].map(_norm_quadrat)
    nums["community_ref_n_classified"] = int(len(q))
    off = repro_df.groupby("quadrat").agg(piezo=("piezo", "first"), datum_offset_m=("datum_offset_m", "first"))
    q = q.dropna(subset=["quadrat"]).merge(off, left_on="quadrat", right_index=True, how="inner")
    q["well"] = q["piezo"].astype(str).str.lower()
    nums["community_ref_n_matched"] = int(len(q))
    nums["community_ref_n_piezometers"] = int(q["well"].nunique())
    nums["community_ref_n_agree"] = int((q["top"] == q["grp"]).sum())

    a = annual.copy()
    a["well"] = a["well"].astype(str).str.lower()
    y0, y1 = ct4.CURRELI_WINDOW_END - ct4.CURRELI_WINDOW_YEARS + 1, ct4.CURRELI_WINDOW_END
    win = a[(a["hydro_year"] >= y0) & (a["hydro_year"] <= y1)]

    def _four_year(col, ok):
        g = win[win[ok].astype(bool)].groupby("well")[col]
        n = g.count()
        return g.mean()[n == ct4.CURRELI_WINDOW_YEARS]          # every year present (S12.5)
    piezo = {"min4": _four_year("MIN_m_bg", "min_valid"), "max4": _four_year("MAX_m_bg", "valid")}

    # Curreli's own route to the four-year values (2013, Methods; Martin 2026-12-08: "add the Curreli regression
    # test"): the four-year mean at the piezometers that have it, regressed on the single year after the window
    # (her "2010", the pipeline's hydrological year CURRELI_WINDOW_END + 1), and the fitted line used for the
    # piezometers that have only that year. Measured values stand where they exist. Calibrated on the matched
    # piezometers only, as hers were "twelve piezometers located in the main dune slack community types".
    y_single = ct4.CURRELI_WINDOW_END + 1
    matched = set(q["well"])
    piezo_reg = {}
    for metric, col, ok in (("min4", "MIN_m_bg", "min_valid"), ("max4", "MAX_m_bg", "valid")):
        one = a[(a["hydro_year"] == y_single) & a[ok].astype(bool)].set_index("well")[col]
        one = one[one.index.isin(matched)]
        cal = pd.concat([piezo[metric].rename("four"), one.rename("one")], axis=1, join="inner")
        cal = cal[cal.index.isin(matched)]
        if len(cal) >= 3:
            b, c0 = np.polyfit(cal["one"], cal["four"], 1)
            r2 = float(np.corrcoef(cal["one"], cal["four"])[0, 1] ** 2)
            est = pd.Series(c0 + b * one.values, index=one.index)
            meas = piezo[metric][piezo[metric].index.isin(matched)]
            piezo_reg[metric] = pd.concat([meas, est[~est.index.isin(meas.index)]])
            nums[f"community_ref_reg_{metric}_n_calibration"] = int(len(cal))
            nums[f"community_ref_reg_{metric}_slope"] = float(b)
            nums[f"community_ref_reg_{metric}_intercept_m"] = float(c0)
            nums[f"community_ref_reg_{metric}_r2_pct"] = 100.0 * r2
            nums[f"community_ref_reg_{metric}_n_estimated"] = int((~est.index.isin(meas.index)).sum())
    spring = a[a["n_spring_months"] >= 3].set_index(["well", "hydro_year"])["MSL_m_bg"]
    p5 = per_well.copy()
    p5["well"] = p5["well"].astype(str).str.lower()
    msl5 = p5.dropna(subset=["MSL5_m_bg"]).set_index(["well", "window_end_year"])["MSL5_m_bg"]

    def _stats(vals: pd.DataFrame) -> dict:
        """vals: one row per quadrat with columns well, v. Quadrat-level and piezometer-level statistics."""
        v = vals["v"].astype(float)
        pz = vals.groupby("well")["v"].mean()
        return dict(n_quadrats=int(len(v)), mean_m=float(v.mean()),
                    se_quadrat_m=float(v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else np.nan,
                    min_m=float(v.min()), max_m=float(v.max()), n_piezometers=int(len(pz)),
                    se_piezometer_m=float(pz.std(ddof=1) / np.sqrt(len(pz))) if len(pz) > 1 else np.nan)

    assign = {"top": q.assign(community=q["top"]),
              "agree": q[q["top"] == q["grp"]].assign(community=lambda d: d["top"]),
              "top_group": q.assign(community=q["top"].map(ct4.group_of))}
    rows, verdict, reg_outside = [], {}, {}
    if len(piezo_reg) == 2:                            # the regression test: rows and verdicts only, no spring rows
        for name, d in assign.items():
            ref = ct4.TABLE4_CORE_TRANS if name == "top_group" else ct4.TABLE4_CORE
            n_cmp = n_ok = 0
            for metric, col_m, col_s in (("min4", 1, 2), ("max4", 5, 6)):
                pv = piezo_reg[metric]
                for comm, g in d.groupby("community"):
                    g = g[g["well"].isin(pv.index)]
                    if g.empty:
                        continue
                    vals = pd.DataFrame({"well": g["well"], "v": pv.loc[g["well"]].values - g["datum_offset_m"].values})
                    row = dict(assignment=name, method="regression", community=comm, metric=metric,
                               period=f"{y0}-{y1} via {y_single}", **_stats(vals))
                    if comm in ref:
                        t = ref[comm]
                        within = abs(row["mean_m"] - t[col_m]) <= ct4.CURRELI_REPRO_N_SE * t[col_s]
                        row.update(curreli_n=t[0], curreli_mean_m=t[col_m], curreli_se_m=t[col_s],
                                   within_n_se=bool(within))
                        if row["n_quadrats"] >= 2:
                            n_cmp += 1
                            n_ok += int(within)
                            if not within:
                                reg_outside.setdefault(name, set()).add(comm)
                    rows.append(row)
            reg_outside.setdefault(name, set())
            nums[f"community_ref_reg_repro_{name}_n_compared"] = n_cmp
            nums[f"community_ref_reg_repro_{name}_n_within"] = n_ok
            nums[f"community_ref_reg_repro_{name}_passed"] = int(bool(n_cmp and n_ok == n_cmp))
            nums[f"community_ref_reg_{name}_n_matched"] = int(d["well"].isin(piezo_reg["min4"].index).sum())
    for name, d in assign.items():
        ref = ct4.TABLE4_CORE_TRANS if name == "top_group" else ct4.TABLE4_CORE
        n_cmp = n_ok = 0
        for metric, col_m, col_s in (("min4", 1, 2), ("max4", 5, 6)):
            pv = piezo[metric]
            for comm, g in d.groupby("community"):
                g = g[g["well"].isin(pv.index)]
                if g.empty:
                    continue
                vals = pd.DataFrame({"well": g["well"], "v": pv.loc[g["well"]].values - g["datum_offset_m"].values})
                row = dict(assignment=name, method="measured", community=comm, metric=metric, period=f"{y0}-{y1}",
                           **_stats(vals))
                if comm in ref:
                    t = ref[comm]
                    within = abs(row["mean_m"] - t[col_m]) <= ct4.CURRELI_REPRO_N_SE * t[col_s]
                    row.update(curreli_n=t[0], curreli_mean_m=t[col_m], curreli_se_m=t[col_s], within_n_se=bool(within))
                    if row["n_quadrats"] >= 2:
                        n_cmp += 1
                        n_ok += int(within)
                rows.append(row)
        passed = bool(n_cmp and n_ok == n_cmp)
        verdict[name] = passed
        nums[f"community_ref_repro_{name}_n_compared"] = n_cmp
        nums[f"community_ref_repro_{name}_n_within"] = n_ok
        nums[f"community_ref_repro_{name}_passed"] = int(passed)
        # The gate (Martin 2026-12-08, card question-2026-12-08-T63-gate: "1. Release the spring rows on the
        # regression test, listing SD14c and SD14d as outside 2 SE"): the spring rows are released for the
        # per-quadrat assignments on the regression reproduction, each community the regression places outside 2 of
        # Curreli's SE flagged on its rows; the group assignment (3 of 6 on that run) stays withheld.
        on_reg = name in SPRING_RELEASE_ON_REGRESSION and name in reg_outside
        nums[f"community_ref_spring_released_{name}"] = int(passed or on_reg)
        if not (passed or on_reg):
            continue                                   # S12.5: the spring rows are withheld
        outside = reg_outside.get(name, set()) if not passed else set()
        nums[f"community_ref_spring_n_flagged_{name}"] = len(outside)
        n_before = len(rows)
        for comm, g in d.groupby("community"):
            for yr in sorted(spring.index.get_level_values(1).unique()):
                k = [(w, yr) for w in g["well"] if (w, yr) in spring.index]
                if not k:
                    continue
                gg = g[g["well"].isin([w for w, _ in k])]
                vals = pd.DataFrame({"well": gg["well"],
                                     "v": spring.loc[list(zip(gg["well"], [yr] * len(gg)))].values
                                          - gg["datum_offset_m"].values})
                rows.append(dict(assignment=name, method="measured", community=comm, metric="msl_annual", period=str(int(yr)), **_stats(vals)))
            for yr in sorted(msl5.index.get_level_values(1).unique()):
                gg = g[[(w, yr) in msl5.index for w in g["well"]]]
                if gg.empty:
                    continue
                vals = pd.DataFrame({"well": gg["well"],
                                     "v": msl5.loc[list(zip(gg["well"], [yr] * len(gg)))].values
                                          - gg["datum_offset_m"].values})
                rows.append(dict(assignment=name, method="measured", community=comm, metric="msl5", period=str(int(yr)), **_stats(vals)))
        for r in rows[n_before:]:
            r["released_on"] = "measured" if passed else "regression"
            r["repro_status"] = ("outside 2 SE" if r["community"] in outside
                                 else "within 2 SE" if r["community"] in ref else "not in Table 4")
    return pd.DataFrame(rows), nums


# ── Pass 8: metric diagnostics ────────────────────────────────────────────────
def compute_metric_diagnostics(annual: pd.DataFrame,
                               per_well: pd.DataFrame,
                               ewi: pd.DataFrame) -> tuple:
    """Window sensitivity of MSL5, and the precision of the two indices.

    Report §4.8.6 / §6.9 rest on three findings, all emitted here rather than
    computed in prose:

    1. Spring levels are close to independent from year to year. The drainage
       term read as a first-order recession predicts a year-to-year persistence
       of (1 − β₃)¹² (1.24.0, D-221). On MODEL B, whose β₃ is datum-free (D-216; D-109),
       that expectation is small — the mean-reversion time (D-218) is about half
       a year, as Script 48's Pastas fits and the level autocorrelation also
       find — and the observed lag-1 autocorrelation of annual spring level,
       near zero at every cluster (and biased low by about 1/n at 15-20
       springs), is consistent with it. Model A's β₃ carries the drainage datum
       and predicts persistence of ≈0.3 to ≈0.8; that is the datum's recession
       constant, not the mean-reversion time (D-109), and is kept as rho_ar1_expected_model_a.
       The five-year mean therefore behaves as intended.

    2. Window sensitivity is nonetheless graded across the network. Which
       coefficient governs the interannual spring standard deviation is
       FORM-DEPENDENT (1.35.0, D-332): on Model A it is β₂ (partial r 0.58) and
       not the recession time (0.10); on Model B, the headline, it reverses
       (β₂ about 0.2, recession time about 0.7). Both are emitted (Model A as
       *_model_a); the documents take the reading up in J-9 phase 3.

    3. The two indices fail at the same wells for opposite reasons: MSL5
       through the high β₂ that drives amplitude, the equilibrium index through
       the low and weakly-identified β₃ in its denominator.

    Returns (per_well_diagnostics, per_cluster_precision, report_numbers dict).
    """
    win = int(MSL_DEFAULT_WINDOW_YEARS)
    ann_valid = annual[annual["valid"]].copy()
    ann_valid["well"] = ann_valid["well"].astype(str).str.strip().str.lower()

    rows = []
    for _, e in ewi.iterrows():
        w = str(e["well"]).strip().lower()

        # Annual spring series, reindexed over the full span so that missing
        # years appear as gaps rather than silently closing up — an
        # autocorrelation across a gap would otherwise pair non-adjacent years.
        s = ann_valid.loc[ann_valid["well"] == w].set_index("hydro_year")["MSL_m_bg"]
        s = s.sort_index()
        if len(s):
            s = s.reindex(range(int(s.index.min()), int(s.index.max()) + 1))
        n_spr = int(s.notna().sum())
        if n_spr >= DIAG_MIN_SPRINGS:
            sd_mm = float(s.std(ddof=1) * 1000.0)
            rho = float(s.autocorr(1))
        else:
            sd_mm, rho = np.nan, np.nan

        # Realised window sensitivity: the spread of this well's own MSL5
        # series, an observed quantity rather than a modelled one.
        pw = per_well[(per_well["well"] == w)
                      & (per_well["n_years_in_window"] >= MSL_MIN_YEARS_IN_WINDOW)]
        spread_mm = (float((pw["MSL5_m_bg"].max() - pw["MSL5_m_bg"].min()) * 1000.0)
                     if len(pw) > 2 else np.nan)

        # 1.35.0 (D-332; Martin 2026-11-12 "Model B, A beside"): the headline quantities (t_R_months,
        # beta_2, beta_3, se_beta_3) are Model B, read from the base columns; Model A's sit beside them
        # as *_model_a, read from Model A's own columns.
        b3 = float(e.get("beta_3_drainage_model_a", np.nan))
        se3 = e.get("se_beta_3_model_a", np.nan)
        b3B = float(e.get("beta_3_B", np.nan))
        b3Bc = float(e.get("beta_3_drainage", np.nan))      # Model B, the column the EWI uses
        se3B = float(e.get("se_beta_3", np.nan))
        okB = np.isfinite(b3B) and 0.0 < b3B < 1.0
        msl5_se = sd_mm / np.sqrt(win) if np.isfinite(sd_mm) else np.nan
        ewi_se_b3 = (float(e["EWI_se_m_beta3"]) * 1000.0
                     if np.isfinite(e.get("EWI_se_m_beta3", np.nan)) else np.nan)
        ewi_se_full = (float(e["EWI_se_m_full"]) * 1000.0
                       if np.isfinite(e.get("EWI_se_m_full", np.nan)) else np.nan)

        rows.append(dict(
            well=w, network=e["network"],
            cluster_id=e.get("cluster_id", pd.NA),
            cluster_label=e.get("cluster_label", None),
            n_springs=n_spr, n_msl5_windows=int(len(pw)),
            n_obs_ssm=e.get("n_obs", np.nan),
            spring_sd_mm=sd_mm,
            rho_lag1=rho,
            rho_ar1_expected=float((1.0 - b3B) ** 12) if okB else np.nan,         # D-221
            t_efold_B_months=float(-1.0 / np.log(1.0 - b3B)) if okB else np.nan,
            beta_3_B=b3B,
            rho_ar1_expected_model_a=float((1.0 - b3) ** 12) if b3 < 1 else np.nan,  # D-221
            # 1.35.0: Model B (beta_2 and t_R_months from the same form, so the partial correlations
            # compare like with like); Model A beside it
            t_R_months=float(efold_from_beta3(b3Bc)),
            beta_2=float(e.get("beta_2_atmospheric_draw", np.nan)),
            beta_3=b3Bc,
            se_beta_3=se3B if np.isfinite(se3B) else np.nan,
            rel_se_beta_3=se3B / b3Bc if (np.isfinite(se3B) and b3Bc > 0) else np.nan,
            t_R_months_model_a=float(efold_from_beta3(b3)),
            beta_2_model_a=float(e.get("beta_2_atmospheric_draw_model_a", np.nan)),
            beta_3_model_a=b3,
            se_beta_3_model_a=float(se3) if np.isfinite(se3) else np.nan,
            rel_se_beta_3_model_a=float(se3) / b3 if (np.isfinite(se3) and b3 > 0) else np.nan,
            msl5_window_se_mm=msl5_se,
            msl5_window_spread_mm=spread_mm,
            ewi_se_mm_beta3=ewi_se_b3,
            ewi_se_mm_full=ewi_se_full,
            ewi_over_msl5_se_beta3=(ewi_se_b3 / msl5_se
                                    if np.isfinite(ewi_se_b3) and np.isfinite(msl5_se)
                                    and msl5_se > 0 else np.nan),
        ))

    diag = pd.DataFrame(rows)
    if diag.empty:
        return diag, pd.DataFrame(), {}

    # ── cluster rollup, both network scopes ───────────────────────────────
    # 'reference' is the citable basis (Script 03 QA'd β); 'all' adds the
    # extended tier, whose shorter records bear on the coverage question and
    # which materially changes only C5, where the reference tier has n=5.
    out = []
    for scope in ("reference", "all"):
        sub = diag if scope == "all" else diag[diag["network"] == "reference"]
        sub = _cluster_level_rows(sub)                  # D-348: the rollup over cluster-level wells
        for cid, g in sub.groupby("cluster_id", dropna=True):
            gs = g.dropna(subset=["spring_sd_mm"])
            out.append(dict(
                network_scope=scope,
                cluster_id=cid,
                cluster_label=config.CLUSTER_LABELS.get(
                    int(cid) if pd.notna(cid) else -1, None),
                n_wells=int(len(g)),
                n_wells_with_springs=int(len(gs)),
                t_R_months_median=float(g["t_R_months"].median()),
                t_R_months_model_a_median=float(g["t_R_months_model_a"].median()),
                rho_ar1_expected_mean=float(g["rho_ar1_expected"].mean()),
                rho_ar1_expected_model_a_mean=float(g["rho_ar1_expected_model_a"].mean()),
                t_efold_B_months_median=float(g["t_efold_B_months"].median()),
                rho_lag1_mean=float(gs["rho_lag1"].mean()) if len(gs) else np.nan,
                spring_sd_mm_median=float(gs["spring_sd_mm"].median()) if len(gs) else np.nan,
                msl5_window_se_mm_median=float(gs["msl5_window_se_mm"].median()) if len(gs) else np.nan,
                ewi_se_mm_beta3_median=float(g["ewi_se_mm_beta3"].median()),
                ewi_se_mm_full_median=float(g["ewi_se_mm_full"].median()),
            ))
    prec = pd.DataFrame(out)
    if not prec.empty:
        prec["ewi_over_msl5_ratio_beta3"] = (prec["ewi_se_mm_beta3_median"]
                                             / prec["msl5_window_se_mm_median"])
        prec["ewi_over_msl5_ratio_full"] = (prec["ewi_se_mm_full_median"]
                                            / prec["msl5_window_se_mm_median"])
        prec = prec.sort_values(["network_scope", "cluster_id"])

    # ── scalar statistics cited in the report ─────────────────────────────
    d = diag.dropna(subset=["rho_lag1", "spring_sd_mm"])
    nums = {"diag_min_springs": DIAG_MIN_SPRINGS, "diag_n_wells": int(len(d))}

    if len(d) >= 4:
        # 1.35.0 (D-332): Model B headline; Model A's same statistics as *_model_a
        for sfx, tR, b2 in (("", "t_R_months", "beta_2"),
                            ("_model_a", "t_R_months_model_a", "beta_2_model_a")):
            dd = d.dropna(subset=[tR, b2])
            if len(dd) < 4:
                continue
            r, p = stats.spearmanr(dd[tR], dd["rho_lag1"])
            nums[f"rho_lag1_vs_tR_spearman_r{sfx}"] = float(r)
            nums[f"rho_lag1_vs_tR_spearman_p{sfx}"] = float(p)
            r, p = stats.spearmanr(dd[b2], dd[tR])
            nums[f"beta2_vs_tR_spearman_r{sfx}"] = float(r)
            nums[f"beta2_vs_tR_spearman_p{sfx}"] = float(p)
            for lab, (x, z) in {"beta2_given_tR": (b2, tR),
                                "tR_given_beta2": (tR, b2)}.items():
                r, p, _ = _partial_spearman(dd, x, "spring_sd_mm", z)
                nums[f"partial_springSD_vs_{lab}_r{sfx}"] = r
                nums[f"partial_springSD_vs_{lab}_p{sfx}"] = p
        nums["rho_lag1_mean"] = float(d["rho_lag1"].mean())
        nums["rho_ar1_expected_mean"] = float(d["rho_ar1_expected"].mean())             # Model B (1.23.0)
        nums["rho_ar1_expected_median"] = float(d["rho_ar1_expected"].median())
        nums["rho_ar1_expected_model_a_mean"] = float(d["rho_ar1_expected_model_a"].mean())
        nums["rho_ar1_expected_model_a_median"] = float(d["rho_ar1_expected_model_a"].median())
        nums["rho_lag1_median"] = float(d["rho_lag1"].median())
        nums["t_efold_B_months_median"] = float(d["t_efold_B_months"].median())

    # Site-mean spring series: the network-scale counterpart to the per-well
    # autocorrelation, free of per-well measurement noise.
    site = (ann_valid.groupby("hydro_year")["MSL_m_bg"].mean().sort_index())
    if len(site):
        site = site.reindex(range(int(site.index.min()), int(site.index.max()) + 1))
        if int(site.notna().sum()) >= DIAG_MIN_SPRINGS:
            nums["site_mean_spring_rho_lag1"] = float(site.autocorr(1))
            nums["site_mean_spring_n_years"] = int(site.notna().sum())

    # Index comparison, and the short-record question: does β₃ precision decay
    # with a shorter record? If not, the equilibrium index carries no penalty
    # for the extended tier's later start.
    cmp_ = diag.dropna(subset=["ewi_se_mm_beta3", "msl5_window_se_mm"])
    if len(cmp_):
        nums["n_wells_index_comparison"] = int(len(cmp_))
        nums["n_wells_ewi_more_precise_than_msl5"] = int(
            (cmp_["ewi_se_mm_beta3"] < cmp_["msl5_window_se_mm"]).sum())
    for sfx in ("", "_model_a"):                                  # 1.35.0: B headline, A beside
        ext = diag[(diag["network"] == "extended")].dropna(
            subset=[f"rel_se_beta_3{sfx}", "n_obs_ssm"])
        if len(ext) >= 4:
            r, p = stats.spearmanr(ext["n_obs_ssm"], ext[f"rel_se_beta_3{sfx}"])
            nums[f"extended_relSE_beta3_vs_nobs_spearman_r{sfx}"] = float(r)
            nums[f"extended_relSE_beta3_vs_nobs_spearman_p{sfx}"] = float(p)

    # T-91: per-cluster interannual spring SD (reference network), committed
    # so the §4.8.4 "182 mm at C1 through ... 404 mm at C4" sentence binds to
    # a citation row per cluster, keyed by cluster id (see config.CLUSTER_LABELS).
    if not prec.empty:
        ref_prec = prec[prec["network_scope"] == "reference"]
        for _, r in ref_prec.dropna(subset=["spring_sd_mm_median"]).iterrows():
            nums[f"spring_sd_mm_median_c{int(r['cluster_id'])}"] = float(r["spring_sd_mm_median"])

    return diag, prec, nums


def plot_metric_diagnostics(diag: pd.DataFrame, prec: pd.DataFrame,
                            out: Path) -> None:
    """Two panels: the autocorrelation null, and index precision by cluster.

    Left  — observed lag-1 autocorrelation against the AR(1) value implied by
            each well's Model B β₃ (Model A faint), with the 1:1 line (1.23.0).
    Right — median standard error of the two indices per cluster, on a shared
            axis so the comparison is direct.
    """
    d = diag.dropna(subset=["rho_lag1", "rho_ar1_expected"])
    p = prec[prec["network_scope"] == "reference"].dropna(
        subset=["msl5_window_se_mm_median"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.6))

    # Model A's datum-carrying expectation, faint, for contrast (1.23.0, D-216)
    da = diag.dropna(subset=["rho_lag1", "rho_ar1_expected_model_a"])
    ax1.scatter(da["rho_ar1_expected_model_a"], da["rho_lag1"], s=14, marker="x",
                color="0.65", linewidth=0.7, zorder=2, label="Model A β₃ (datum's recession)")
    for cid, g in d.groupby("cluster_id", dropna=True):
        ax1.scatter(g["rho_ar1_expected"], g["rho_lag1"], s=34,
                    color=config.CLUSTER_COLOURS.get(int(cid), "0.4"),
                    edgecolor="white", linewidth=0.5, zorder=3,
                    label=config.CLUSTER_LABELS.get(int(cid), f"C{int(cid)}"))
    lim = [-0.6, 1.0]
    ax1.plot(lim, lim, ls="--", lw=1.0, color="0.35", zorder=2,
             label="1:1 (AR(1) expectation)")
    ax1.axhline(0.0, lw=0.8, color="0.6", zorder=1)
    ax1.set_xlim(0, 1.0); ax1.set_ylim(*lim)
    ax1.set_xlabel("Persistence implied by β₃,  (1 − β₃)¹²  (Model B; Model A faint)")
    ax1.set_ylabel("Observed lag-1 autocorrelation of annual spring level")
    ax1.set_title("(a) Spring persistence against the mean-reversion time", loc="left")
    ax1.legend(fontsize=7, loc="upper left", framealpha=0.9)

    x = np.arange(len(p)); wbar = 0.38
    ax2.bar(x - wbar / 2, p["msl5_window_se_mm_median"], wbar,
            color="#4C72B0", edgecolor="white", label="MSL5 (5-year window mean)")
    ax2.bar(x + wbar / 2, p["ewi_se_mm_beta3_median"], wbar,
            color="#C44E52", edgecolor="white", label="Equilibrium index (β₃ only)")
    ax2.errorbar(x + wbar / 2, p["ewi_se_mm_full_median"], fmt="_", ms=14,
                 color="0.15", lw=1.4, ls="none", zorder=4,
                 label="Equilibrium index (all three β)")
    ax2.set_xticks(x)
    ax2.set_xticklabels([str(s).split(" ")[0] for s in p["cluster_label"]])
    ax2.set_ylabel("Standard error (mm)")
    ax2.set_title("(b) Index precision by cluster", loc="left")
    ax2.legend(fontsize=7, framealpha=0.9)
    ax2.grid(axis="y", lw=0.4, alpha=0.4)
    ax2.set_axisbelow(True)

    fig.tight_layout()
    render_figure(fig, out)
    plt.close(fig)


# ── Pass 9: Supplementary Table S7.1 emitter ──────────────────────────────────
# Column headings for the rendered table. Kept as a module constant so the CSV
# and Markdown renderings cannot drift apart, and so a heading change is a
# one-line edit rather than a hunt through two writers.
# Headings are deliberately terse: ten columns have to fit portrait width in the
# Supplementary Material, and units are carried in the caption rather than
# repeated in every heading. The CSV and the ODT table must stay identical, so
# any heading change here is a change to the document too.
TABLE_S7_1_COLUMNS = [
    "Well",
    "Network",
    "Cluster",
    "β₃ (mth⁻¹)",
    "EWI (m bg)",
    "SE (mm)",
    "MSL5 obs",
    "MSL5 recon",
    "Resid. (mm)",
    "Status",
]

# Status values. Three-valued rather than two independent flags: nine columns
# fit a portrait page and eleven do not, and the distinction that matters to a
# reader is a single ordinal one — did this well set the calibration, was it
# only reconstructed by it, or is it outside its scope entirely.
# Terse for the same width reason; the caption defines all three.
STATUS_CALIBRATION   = "Calibration"
STATUS_RECONSTRUCTED = "Reconstructed"
STATUS_OUT_OF_SCOPE  = "Out of scope"


def _fmt(value, dp: int, blank: str = "") -> str:
    """Fixed-decimal string, or `blank` where the value is missing."""
    if value is None or not np.isfinite(value):
        return blank
    return f"{value:.{dp}f}"


def emit_supplementary_table_s7_1(ewi: pd.DataFrame, comp: pd.DataFrame,
                                  calib: dict):
    """
    Render Supplementary Table S7.1 — per-well equilibrium wetness index and
    MSL5 reconstruction (v1.5.0).

    Report §4.8.6 closes by promising "the full per-well reconstruction, with
    the out-of-scope forest wells flagged", pointing at the Supplementary
    Material. This emitter produces that table.

    It computes NOTHING. Every value is read from the Pass 5 index frame (`ewi`)
    or the Pass 6 comparison frame (`comp`), and the calibration constants come
    from the Pass 6 `calib` dict rather than being restated here. That is
    deliberate: a table transcribed or recomputed by hand drifts silently the
    next time the pipeline runs, and the whole point of an emitter is that it
    cannot.

    Scope, following §4.8.6. The MSL5 calibration is scoped to the open-dune
    network (C1–C3, reference and extended). Of the 64 open-dune wells carrying
    an index, 62 also carry an observed MSL5 and set the calibration; the other
    two lack a valid five-year spring window and are reconstructed only. The 20
    C4/C3f forest wells are reconstructed but held out of scope — their
    coefficients are the least constrained on the site and the estimate is too
    coarse to place a well across a Curreli threshold. All 84 appear in the
    table, because the scoping is only visible if the out-of-scope wells are
    present and flagged.

    Standard errors are the β₃-only variant (`EWI_se_m_beta3`) — the dominant
    term, since the equilibrium displacement is inversely proportional to β₃.
    The full three-coefficient variant remains in the per-well CSV. Note that
    the propagation behind both is anchored on |h_disp_eq|, not |EWI_m_bg|;
    see compute_equilibrium_wetness_index() and report §3.7.6.

    Returns (display_df, caption). Empty frame and empty caption if the inputs
    cannot support the table.
    """
    if ewi.empty or comp.empty:
        return pd.DataFrame(), ""

    base = ewi.copy()
    base["_well_key"] = base["well"].astype(str).str.strip().str.lower()

    # comp uppercases `well` in its final projection; rejoin on a normalised key
    # rather than assuming either frame's case convention.
    c = comp.copy()
    c["_well_key"] = c["well"].astype(str).str.strip().str.lower()
    keep = ["_well_key", "open_dune_scope", "MSL5_obs_m_bg",
            "MSL5_pred_m_bg", "residual_mm"]
    missing = [k for k in keep if k not in c.columns]
    if missing:
        warn(f"Table S7.1 — comparison frame lacks {missing}; table not written")
        return pd.DataFrame(), ""

    df = base.merge(c[keep], on="_well_key", how="left")

    unmatched = int(df["open_dune_scope"].isna().sum())
    if unmatched:
        warn(f"Table S7.1 — {unmatched} well(s) present in the index but absent "
             f"from the comparison frame; their status cannot be determined")

    def _status(r) -> str:
        scope = r["open_dune_scope"]
        if not isinstance(scope, (bool, np.bool_)):
            return ""
        if not bool(scope):
            return STATUS_OUT_OF_SCOPE
        obs = r["MSL5_obs_m_bg"]
        return (STATUS_CALIBRATION if (obs is not None and np.isfinite(obs))
                else STATUS_RECONSTRUCTED)

    df["_status"] = df.apply(_status, axis=1)

    # Cluster order C1→C5 from the canonical cluster_id, reference before
    # extended within a cluster, then alphabetical. cluster_label comes from
    # config.CLUSTER_LABELS upstream — never a raw Ward integer.
    df["_net_order"] = (df["network"].astype(str).str.lower()
                        .map({"reference": 0, "extended": 1}).fillna(9))
    df = df.sort_values(["cluster_id", "_net_order", "_well_key"],
                        na_position="last")

    out = pd.DataFrame({
        TABLE_S7_1_COLUMNS[0]: df["_well_key"].str.upper(),
        TABLE_S7_1_COLUMNS[1]: df["network"].astype(str).str.capitalize(),
        TABLE_S7_1_COLUMNS[2]: df["cluster_label"].astype(str),
        TABLE_S7_1_COLUMNS[3]: [_fmt(v, 4) for v in df["beta_3_drainage"]],
        TABLE_S7_1_COLUMNS[4]: [_fmt(v, 3) for v in df["EWI_m_bg"]],
        TABLE_S7_1_COLUMNS[5]: [_fmt(v * 1000.0 if v is not None
                                     and np.isfinite(v) else np.nan, 0)
                                for v in df["EWI_se_m_beta3"]],
        TABLE_S7_1_COLUMNS[6]: [_fmt(v, 3) for v in df["MSL5_obs_m_bg"]],
        TABLE_S7_1_COLUMNS[7]: [_fmt(v, 3) for v in df["MSL5_pred_m_bg"]],
        TABLE_S7_1_COLUMNS[8]: [_fmt(v, 0) for v in df["residual_mm"]],
        TABLE_S7_1_COLUMNS[9]: df["_status"],
    })

    n_total = len(out)
    n_cal   = int((df["_status"] == STATUS_CALIBRATION).sum())
    n_rec   = int((df["_status"] == STATUS_RECONSTRUCTED).sum())
    n_out   = int((df["_status"] == STATUS_OUT_OF_SCOPE).sum())

    # Caption built from the data, so its numbers cannot disagree with the rows
    # beneath it. Calibration constants come from the Pass 6 fit. No section
    # number is hard-typed here — generated output that cites §3.7.6 would go
    # stale the next time the report's section numbering drifts.
    a = calib.get("intercept_a")
    b = calib.get("slope_b")
    r = calib.get("r")
    rmse = calib.get("rmse_mm_open_dune")
    fit_txt = ""
    if all(v is not None and np.isfinite(v) for v in (a, b, r, rmse)):
        fit_txt = (f" reconstructed from the open-dune calibration "
                   f"MSL5 = {a:+.3f} + {b:.3f}·EWI "
                   f"(r = {r:.2f}, RMSE = {rmse:.0f} mm)")

    caption = (
        f"Table S7.1. Equilibrium wetness index and MSL5 reconstruction, per "
        f"well (n = {n_total}). Levels are metres below ground surface, "
        f"negative below the surface. The index is{fit_txt}, fitted on the "
        f"{n_cal} in-scope wells carrying an observed five-year mean spring "
        f"level. A further {n_rec} open-dune well(s) carry an index but no "
        f"valid five-year spring window and are reconstructed only; the "
        f"{n_out} C4/C3f forest wells (and the set-aside clearfell well) are reconstructed but held out of scope, "
        f"their coefficients being the least constrained on the site. Status "
        f"reads: '{STATUS_CALIBRATION}', an in-scope well that entered the fit; "
        f"'{STATUS_RECONSTRUCTED}', in scope but with no observed spring level; "
        f"'{STATUS_OUT_OF_SCOPE}', a forest well outside the calibration's "
        f"scope. "
        f"Standard errors on the index propagate the drainage coefficient "
        f"alone, the dominant term; the full three-coefficient variant is "
        f"carried in {OUT_EWI.name}. Source: {OUT_EWI.name}, "
        f"{OUT_EWI_COMPARISON.name}."
    )
    return out, caption


def write_supplementary_table_s7_1(out: pd.DataFrame, caption: str,
                                   csv_path: Path, md_path: Path) -> None:
    """
    Write the two renderings of Table S7.1.

    CSV — display strings, for Paste Special > Unformatted text into the ODT,
    which routes through LibreOffice's text-import dialogue and lands as a
    table. The caption is written as a trailing comment line rather than a
    header row, so the pasted block is the table alone.

    Markdown — the same table for review before pasting.
    """
    out.to_csv(csv_path, index=False)
    with open(csv_path, "a", encoding="utf-8") as fh:
        fh.write(f"\n# {caption}\n")

    header = "| " + " | ".join(out.columns) + " |"
    rule   = "|" + "|".join("---" for _ in out.columns) + "|"
    rows   = ["| " + " | ".join(str(v) for v in r) + " |"
              for r in out.itertuples(index=False, name=None)]
    md = "\n".join([header, rule, *rows])
    md_path.write_text(f"{md}\n\n*{caption}*\n", encoding="utf-8")


TABLE_S7_2_COLUMNS = ["Quadrat", "Piezometer", "Cluster", "n", "Datum offset (mm)", "Residual MAD (mm)"]
BAND_TEXT = {"above_sd15b": "above SD15b", "sd15b_to_sd16": "SD15b–SD16", "below_sd16": "below SD16"}


def _window_label(end: int) -> str:
    """'2007–10' for the four-year window ending in 2010 (config.CURRELI_MIN_WINDOW_YEARS)."""
    return f"{end - config.CURRELI_MIN_WINDOW_YEARS + 1}–{str(end)[-2:]}"


def emit_supplementary_table_s7_3(qb: pd.DataFrame, nums: dict):
    """Supplementary Table S7.3 (1.31.0, D-297): Pass 7c per quadrat at Curreli's window and the latest window-end."""
    a_end = int(nums["curreli_quadrat_curreli_window_window_end"])
    b_end = int(nums["curreli_quadrat_latest_window_end"])
    a = qb[qb["window_end_year"] == a_end].set_index("quadrat")
    b = qb[qb["window_end_year"] == b_end].set_index("quadrat")
    qs = sorted(set(a.index) | set(b.index), key=lambda q: (q.rsplit("-", 1)[0], int(q.rsplit("-", 1)[1])
                                                             if q.rsplit("-", 1)[1].isdigit() else 0, q))
    la, lb = _window_label(a_end), _window_label(b_end)
    cols = ["Quadrat", "Piezometer", "Cluster", f"{la} (m)", f"{lb} (m)", f"Band ({la} → {lb})"]

    def lvl(df, q):
        return _fmt(float(df.loc[q, "MINw_quadrat_m"]), 2, "—").replace("-", "−") if q in df.index else "—"

    def bnd(df, q):
        return BAND_TEXT.get(df.loc[q, "band"], "—") if q in df.index else "—"

    rows = []
    for q in qs:
        src = a if q in a.index else b
        rows.append([q, str(src.loc[q, "piezometer"]), str(src.loc[q, "cluster_label"]).split(" (")[0],
                     lvl(a, q), lvl(b, q), f"{bnd(a, q)} → {bnd(b, q)}"])
    out = pd.DataFrame(rows, columns=cols)
    caption = (f"Table S7.3: Four-year mean annual minimum water level at each van Willegen et al. (2025) vegetation "
               f"quadrat, on the quadrat's own ground (the piezometer's level less the quadrat's Table S7.2 offset; m, "
               f"negative below ground), over Curreli et al.'s window ({la}) and the latest ({lb}), with its band against "
               f"the Curreli et al. (2013) community means, SD15b {-config.SD15b:.2f} m and SD16 {-config.SD16:.2f} m. "
               f"{nums['curreli_quadrat_change_n_common']} quadrats are read in both windows; every one is deeper in "
               f"{lb}. — where a quadrat's piezometer has no complete window. (Source: 26_curreli_min_quadrat_bands.csv).")
    return out, caption


def emit_supplementary_table_s7_2(repro: pd.DataFrame, nums: dict, clusters: pd.DataFrame):
    """
    Render Supplementary Table S7.2 — the fixed datum offset between each van
    Willegen quadrat's ground surface and its dipwell's, from Pass 7b (v1.12.0).

    Why (Martin, 2026-09-21): van Willegen et al.'s published levels are this
    network's readings re-referenced to each quadrat's ground surface, with up
    to half a metre of relief between a dipwell's quadrats. A reader comparing
    a level quoted here with one referenced to quadrat ground — theirs, or any
    later vegetation study's — needs that quadrat's constant. This table is it,
    per quadrat, so the comparison can be made rather than warned against.

    Computes nothing beyond the per-quadrat roll-up of the Pass 7b frame.
    """
    g = repro.groupby("quadrat", sort=True)
    cl = clusters.set_index(clusters["Match_ID"].str.upper())["Cluster_Label"] if "Match_ID" in clusters.columns else pd.Series(dtype=str)
    piezo = g["piezo"].first()
    out = pd.DataFrame({
        TABLE_S7_2_COLUMNS[0]: g.size().index,
        TABLE_S7_2_COLUMNS[1]: piezo.values,
        TABLE_S7_2_COLUMNS[2]: [str(cl.get(p, "Extended")) for p in piezo.values],   # extended-network wells carry no reference cluster
        TABLE_S7_2_COLUMNS[3]: g.size().values,
        TABLE_S7_2_COLUMNS[4]: [_fmt(v * 1000.0, 0) for v in g["datum_offset_m"].first().values],
        TABLE_S7_2_COLUMNS[5]: [_fmt(v * 1000.0, 1) for v in g["resid_m"].apply(lambda x: x.abs().mean()).values],
    })
    caption = (f"Table S7.2: Fixed datum offset between each van Willegen et al. (2025) vegetation quadrat's ground "
               f"surface and its dipwell's, from the pipeline's five-year mean spring level (MSL5) against their "
               f"published per-quadrat series at the same piezometer, paired on window-end year (n = window-ends). "
               f"Their series are this network's readings re-referenced to quadrat ground, so the offset is the "
               f"quadrat's height above (negative: below) the dipwell's ground datum; offset = mean of pipeline "
               f"minus published. Residual MAD is after the offset. {nums['vw_repro_n_quadrats']} quadrats at "
               f"{nums['vw_repro_n_piezometers']} piezometers, {nums['vw_repro_n_pairs']} pairs; offsets "
               f"{nums['vw_repro_datum_offset_min_mm']:+.0f} to {nums['vw_repro_datum_offset_max_mm']:+.0f} mm, up to "
               f"{nums['vw_repro_quadrat_relief_max_mm']:.0f} mm of relief between one dipwell's quadrats; residual MAD "
               f"{nums['vw_repro_mad_mm']:.1f} mm. A level quoted in this report cannot be compared with one referenced "
               f"to quadrat ground without applying that quadrat's offset.")
    return out, caption


def main() -> int:
    banner("26", "van Willegen MSL Projection", version=__version__)
    print("=" * 72)
    print("Script 26 — van Willegen et al. (2025) 5-year MSL aggregation")
    print("=" * 72)

    # Load inputs — all paths from utils.paths (canonical pipeline constants).
    wells_clean = pd.read_csv(paths.INT_WELLS_CLEAN)
    print(f"  {paths.INT_WELLS_CLEAN.name:<28s} : {wells_clean.shape[0]} rows × "
          f"{wells_clean.shape[1] - 1} wells")

    try:
        wells_ext = pd.read_csv(paths.INT_WELLS_EXTENDED)
        print(f"  {paths.INT_WELLS_EXTENDED.name:<28s} : {wells_ext.shape[0]} rows × "
              f"{wells_ext.shape[1] - 1} wells")
    except FileNotFoundError:
        wells_ext = None
        print(f"  {paths.INT_WELLS_EXTENDED.name:<28s} : not found (skipping extended network)")

    elev = pd.read_csv(paths.INT_WELL_ELEVATIONS)
    print(f"  {paths.INT_WELL_ELEVATIONS.name:<28s} : {elev.shape[0]} wells")

    locations = pd.read_csv(paths.INT_LOCATIONS)
    print(f"  {paths.INT_LOCATIONS.name:<28s} : {locations.shape[0]} wells")

    # Reference-network cluster source: the post-anchor-remap canonical
    # cluster store from Script 02. This is the same file Script 03 reads
    # into 03_master_data.csv, so cluster IDs match every downstream
    # consumer. Prior to v1.1.3 (2026-05-27) this read
    # 02_07_cluster_membership_k5.csv (a pre-remap bootstrap-sweep
    # diagnostic file with raw Ward IDs); that introduced a clean three-
    # way permutation between Script 26's cluster_id and the canonical
    # ID set, mislabelling 35 of the 66 reference wells. See
    # DIAGNOSTIC_REPORT_script_26_cluster_assignment.md (in CHANGELOG.md
    # under the 2026-05-27 entry).
    ref_clusters = pd.read_csv(paths.INT_CLUSTER_STATS)
    print(f"  {paths.INT_CLUSTER_STATS.name:<28s} : {ref_clusters.shape[0]} wells")

    ext_clusters = pd.read_csv(paths.INT_PEAR_AUDIT_SITEWIDE)
    print(f"  {paths.INT_PEAR_AUDIT_SITEWIDE.name:<28s} : "
          f"{ext_clusters.shape[0]} wells")

    # Provenance — defensive read because the file is optional (S.1 may not
    # have run yet on a fresh clone; the script falls back to n_interpolated = 0).
    try:
        prov = pd.read_csv(paths.INT_WELLS_PROVENANCE)
        # Provenance can be wide-form (rows=date, cols=well, values=flag)
        # or long-form. Handle both.
        if "well" in prov.columns and "was_interpolated" in prov.columns:
            prov["date"] = pd.to_datetime(prov["date"])
            prov_long = prov[["date", "well", "was_interpolated"]].copy()
        else:
            # wide form: pivot
            if prov.columns[0] in ("Unnamed: 0", "") or \
               prov.columns[0].lower().startswith("date"):
                prov.columns = ["date", *prov.columns[1:]]
            prov["date"] = pd.to_datetime(prov["date"])
            prov_long = prov.melt(id_vars="date", var_name="well",
                                  value_name="flag")
            prov_long["was_interpolated"] = prov_long["flag"].astype(str).str.lower().isin(
                ["interp", "interpolated", "true", "1"]
            )
        prov_long["well"] = prov_long["well"].astype(str).str.strip().str.lower().str.replace(" ", "")
        prov_long["month"] = prov_long["date"].dt.month
        prov_long["hydro_year"] = prov_long["date"].apply(hydrology_year)
        prov_long = prov_long[["well", "date", "month", "hydro_year", "was_interpolated"]]
        print(f"  {paths.INT_WELLS_PROVENANCE.name:<28s} : "
              f"{prov_long['well'].nunique()} wells, {len(prov_long)} (well,month) cells")
    except FileNotFoundError:
        prov_long = None
        print(f"  {paths.INT_WELLS_PROVENANCE.name:<28s} : not found (interp flag will be 0)")

    # ── Build long-form per well from reference + extended ────────────────
    long_ref = _to_long(wells_clean)
    long_ref["network"] = "Reference"
    if wells_ext is not None:
        long_ext = _to_long(wells_ext)
        long_ext["network"] = "Extended"
        long = pd.concat([long_ref, long_ext], ignore_index=True)
    else:
        long = long_ref

    # ── Pass 1 ────────────────────────────────────────────────────────────
    annual = annual_msl_max(long, prov_long)
    annual.to_csv(OUT_ANNUAL, index=False)
    print(f"\nPass 1 — annual MSL/MAX: {len(annual)} (well, hydro_year) rows; "
          f"{annual['valid'].sum()} valid (3/3 spring rule)")
    saved(f"{OUT_ANNUAL.name}")

    # ── Pass 2 ────────────────────────────────────────────────────────────
    per_well = rolling_5yr(annual)
    print(f"\nPass 2 — 5-year rolling MSL/MAX: "
          f"{len(per_well)} (well, end_year) rows across "
          f"{per_well['well'].nunique()} wells")

    # ── Cluster attach ─────────────────────────────────────────────────────
    per_well_with_cluster = attach_cluster_ids(per_well, ref_clusters, ext_clusters)

    # ── MSL5 well exclusion (whole-analysis, flagged) ──────────────────────
    # Ridge-flank forest wells whose slow, large-amplitude response makes the 5-year MSL
    # window unreliable (config.MSL5_EXCLUDED_WELLS). Rows are RETAINED in the
    # per-well CSV with an msl5_excluded flag; every derived MSL5 product uses
    # the included-only subset (per_well_incl). Method B centroid (Pass 3b) is a
    # separate regional-average construct and is intentionally not filtered here.
    _excl = {w.strip().lower() for w in config.MSL5_EXCLUDED_WELLS}
    _wl = per_well_with_cluster["well"].astype(str).str.strip().str.lower()
    per_well_with_cluster["msl5_excluded"] = _wl.isin(_excl)
    per_well_with_cluster["msl5_excluded_reason"] = _wl.map(
        lambda w: config.MSL5_EXCLUDED_WELLS.get(w, ""))
    per_well_with_cluster.to_csv(OUT_5YR, index=False)
    saved(f"{OUT_5YR.name}")
    _present = sorted(set(_wl[per_well_with_cluster["msl5_excluded"]]))
    if _present:
        print("  MSL5 exclusion (flagged in per-well CSV; removed from cluster "
              "trajectory / latest / map): " + ", ".join(w.upper() for w in _present))
    per_well_incl = per_well_with_cluster[~per_well_with_cluster["msl5_excluded"]].copy()

    # ── Pass 3 — Cluster trajectory (Method A: per-well aggregation) ───────
    per_cluster = cluster_trajectory(per_well_incl)
    per_cluster.to_csv(OUT_CLUSTER, index=False)
    print(f"\nPass 3 — cluster trajectories (Method A, per-well aggregation): "
          f"{len(per_cluster)} (cluster, year) rows")
    saved(f"{OUT_CLUSTER.name}")

    # ── Pass 3c — Curreli annual-minimum series (D-190) ────────────────────
    # The SD15b/SD16 values are four-year means of the annual minimum; this is
    # the like-for-like series they are applied to (Table 20, Figure 44b). No
    # MSL5 exclusion: D-146 scopes that set to the MSL5 analysis.
    _windows = (config.CURRELI_MIN_WINDOW_YEARS, *config.CURRELI_MIN_WINDOW_SENSITIVITY_YEARS)
    per_well_min = attach_cluster_ids(rolling_min(annual, _windows), ref_clusters, ext_clusters)
    per_well_min.to_csv(OUT_CURRELI_MIN_PER_WELL, index=False)
    per_cluster_min = cluster_min_trajectory(per_well_min)
    per_cluster_min.to_csv(OUT_CURRELI_MIN_PER_CLUSTER, index=False)
    _min_thr = curreli_min_cluster_threshold_summary(per_cluster_min, per_cluster, TRAJECTORY_START_YEAR)
    _min_thr.to_csv(OUT_CURRELI_MIN_THRESHOLD_SUMMARY, index=False)
    print(f"\nPass 3c — rolling annual minimum (Curreli 2013 quantity, windows {_windows}): "
          f"{len(per_well_min)} (well, window, end) rows; "
          f"{int(annual['min_valid'].sum())} valid annual minima "
          f"(all {len(config.SUMMER_MINIMUM_MONTHS)} summer months present)")
    for _, r in _min_thr[_min_thr["window_years"] == config.CURRELI_MIN_WINDOW_YEARS].iterrows():
        print(f"    {r['cluster_label']:<22s} MIN{int(r['window_years'])} {r['MINw_current_m_bg']:+.3f} m "
              f"({r['window_end_current']}, n={r['n_wells_current']}, {r['n_windows']} window-ends)   "
              f"MSL5 {r['MSL5_current_m_bg']:+.3f} m")
    saved(f"{OUT_CURRELI_MIN_PER_WELL.name}")
    saved(f"{OUT_CURRELI_MIN_PER_CLUSTER.name}")
    saved(f"{OUT_CURRELI_MIN_THRESHOLD_SUMMARY.name}")

    # ── Pass 3d — MSL5 against the five-year mean annual minimum (T-64) ────
    _m5_tbl, msl5_min5_nums = msl5_vs_min5(annual, per_well_incl, per_well_min, TRAJECTORY_START_YEAR)
    _m5_tbl.to_csv(OUT_MSL5_MIN5_PER_CLUSTER, index=False)
    print(f"\nPass 3d — MSL5 vs five-year mean annual minimum: annual r={msl5_min5_nums['msl5_min5_annual_r']:.3f} "
          f"(n={msl5_min5_nums['msl5_min5_annual_n']}); window r={msl5_min5_nums['msl5_min5_window_r']:.3f} "
          f"(n={msl5_min5_nums['msl5_min5_window_n']}, ends >= {TRAJECTORY_START_YEAR}); "
          f"MIN5 - MSL5 = {msl5_min5_nums['msl5_min5_offset_mean_m']:+.3f} ± {msl5_min5_nums['msl5_min5_offset_sd_m']:.3f} m")
    saved(f"{OUT_MSL5_MIN5_PER_CLUSTER.name}")

    # ── Pass 3b — Cluster-centroid trajectory (Method B) ───────────────────
    # Aggregates from Script 03's cluster-centroid monthly series (reference
    # network, LCSC partition) — internally consistent with the SSM
    # coefficients in 03_03_cluster_mechanistic_coefficients.csv, which is the
    # baseline that Script 11 Section 5 (Tool A) fits against and Script 26b
    # (Tool B) projects from. See the cluster_centroid_trajectory() docstring
    # for the rationale.
    per_cluster_centroid = cluster_centroid_trajectory(paths.INT_REGIONAL_AVG)
    per_cluster_centroid.to_csv(OUT_CLUSTER_CENTROID, index=False)
    print(f"\nPass 3b — cluster-centroid trajectories (Method B, reference "
          f"network): {len(per_cluster_centroid)} (cluster, year) rows")
    saved(f"{OUT_CLUSTER_CENTROID.name}")

    # T-91: Method A (plain per-well mean) vs Method B (cluster centroid)
    # divergence, committed for the Methods Supplement S.18b.5 sentence. Uses
    # MSL5_m_bg_plain_mean (not the D-202 fixed-effects MSL5_m_bg_mean) to
    # match the SSM-consistent centroid pathway's own network composition.
    _ab = per_cluster.merge(
        per_cluster_centroid, on=["cluster_id", "window_end_year"],
        suffixes=("_a", "_b"))
    if not _ab.empty:
        _abs_diff = (_ab["MSL5_m_bg_plain_mean"] - _ab["MSL5_m_bg_centroid"]).abs()
        _imax = _abs_diff.idxmax()
        report_nums_methodab = {
            "method_ab_mean_abs_diff_m": float(_abs_diff.mean()),
            "method_ab_max_abs_diff_m": float(_abs_diff.max()),
            "method_ab_max_abs_diff_cluster": str(_ab.loc[_imax, "cluster_label_a"]),
            "method_ab_max_abs_diff_window_end": int(_ab.loc[_imax, "window_end_year"]),
            "method_ab_n_pairs": int(len(_ab)),
        }
        print(f"\n  Method A vs Method B: mean |diff| "
              f"{report_nums_methodab['method_ab_mean_abs_diff_m']:.3f} m; "
              f"max {report_nums_methodab['method_ab_max_abs_diff_m']:.3f} m at "
              f"{report_nums_methodab['method_ab_max_abs_diff_cluster']} "
              f"({report_nums_methodab['method_ab_max_abs_diff_window_end']})")
    else:
        report_nums_methodab = {}

    # ── Pass 4 — Latest per well ───────────────────────────────────────────
    latest = (per_well_incl.sort_values("window_end_year")
                                    .groupby("well", as_index=False).tail(1))
    latest.to_csv(OUT_LATEST, index=False)
    print(f"\nPass 4 — latest MSL5 per well: {len(latest)} wells")
    saved(f"{OUT_LATEST.name}")

    # ── Pass 4b — MSL9, the handbook's nine-year mean spring level (1.27.0, T-131, D-291) ──
    _hb_table_agrees()
    per_well9 = attach_cluster_ids(rolling_msl9(annual), ref_clusters, ext_clusters)
    _wl9 = per_well9["well"].astype(str).str.strip().str.lower()
    per_well9["msl9_excluded"] = _wl9.isin(_excl)
    per_well9.to_csv(paths.OUT_26_MSL9_PER_WELL, index=False)
    per_well9_incl = per_well9[~per_well9["msl9_excluded"]].copy()
    per_cluster9 = msl9_cluster_trajectory(per_well9_incl)
    per_cluster9.to_csv(paths.OUT_26_MSL9_PER_CLUSTER, index=False)
    msl9_nums = msl9_report_numbers(per_cluster9)          # 1.32.0: no community table, no band figure (D-296)
    print(f"\nPass 4b — MSL9 ({config.MSL9_WINDOW_YEARS}-year rolling, >= {config.MSL9_MIN_YEARS_IN_WINDOW} valid "
          f"springs): {len(per_well9)} (well, end_year) rows across {per_well9['well'].nunique()} wells")
    saved(f"{paths.OUT_26_MSL9_PER_WELL.name}")
    saved(f"{paths.OUT_26_MSL9_PER_CLUSTER.name}")

    # ── Pass 5 — Equilibrium Wetness Index (v1.3.1) ────────────────────────
    print("\nPass 5 — equilibrium wetness index (EWI) from SSM coefficients")
    ewi = compute_equilibrium_wetness_index(elev, locations)
    if ewi.empty:
        warn("EWI produced no rows — check 03_master_data.csv β coefficients")
    else:
        ewi.to_csv(OUT_EWI, index=False)
        saved(f"{OUT_EWI.name}")
        for net in ["reference", "extended"]:
            sub = ewi[ewi["network"] == net]
            if len(sub):
                info(f"  {net:<10s} n={len(sub):>3d}  "
                     f"EWI mean={sub['EWI_m_bg'].mean():+.3f} m below ground")

    # ── Pass 6 — EWI-predicted MSL5 comparison (v1.3.1) ────────────────────
    print("\nPass 6 — EWI-predicted MSL5 vs observed (per-well comparison)")
    # Hoisted out of the Pass 6 block (v1.5.0) so Pass 9 can render from them.
    # report_nums accumulates across Passes 6 and 8 and is written once after
    # Pass 8, so the calibration constants reach a committed CSV even when the
    # Pass 8 diagnostics are skipped.
    comp = pd.DataFrame()
    calib: dict = {}
    report_nums: dict = {}
    report_nums.update(report_nums_methodab)  # T-91: Method A/B divergence (Pass 3b)
    report_nums.update(msl9_nums)             # Pass 4b (1.27.0, D-291)
    # MSL5 completeness counts (v1.7.0) — committed trace for the report
    # §3.7.5 gap-fill sentence. Counted over admitted (valid) annual spring
    # means and admitted 5-year windows; interpolated months are Script 01's
    # single-month bridges, tracked but not excluded.
    report_nums.update({
        # T-91: total (well, hydrology year) annual rows processed, ahead of
        # the strict 3/3 validity rule — the Methods Supplement network-
        # coverage sentence quotes this alongside msl5_n_annual_valid below.
        "msl5_n_annual_total":
            int(len(annual)),
        "msl5_n_annual_valid":
            int(annual["valid"].sum()),
        "msl5_n_annual_valid_with_interp":
            int((annual["valid"] & (annual["n_interpolated_spring"] > 0)).sum()),
        "msl5_n_windows_admitted":
            int(len(per_well)),
        "msl5_n_windows_with_interp":
            int((per_well["n_interp_in_window"] > 0).sum()),
        # 1.21.0: the shares report8 SS3.7.5 quotes beside the counts ("9 of 1272 ... (0.7%)",
        # "29 of 866 ... (3.3%)"), computed here so they trace (proof queue, 2026-09-30).
        "msl5_pct_annual_valid_with_interp":
            100.0 * float((annual["valid"] & (annual["n_interpolated_spring"] > 0)).sum())
            / max(float(annual["valid"].sum()), 1.0),
        "msl5_pct_windows_with_interp":
            100.0 * float((per_well["n_interp_in_window"] > 0).sum()) / max(float(len(per_well)), 1.0),
    })
    # Curreli annual-minimum series (D-190): completeness, and the per-well
    # rolling minimum at the van Willegen / Curreli piezometers (VW_NUMERIC_WELLS) over
    # Curreli's own window (config.CURRELI_WINDOW_END_YEAR) — the check that the metric rebuilt
    # here lands where Curreli's Table 4 puts those slacks. Cluster means of a
    # network that includes dune-flank wells sit deeper than slack-floor
    # quadrats by construction; these per-well values are the like-for-like.
    _hw = config.CURRELI_MIN_WINDOW_YEARS
    _qw = per_well_min[(per_well_min["window_years"] == _hw)
                       & per_well_min["well"].isin([w.lower() for w in VW_NUMERIC_WELLS])]
    _first_end = config.CURRELI_WINDOW_END_YEAR   # Curreli's own 2006-09 window (1.19.0)
    _q0 = _qw[_qw["window_end_year"] == _first_end]["MINw_m_bg"]
    report_nums.update({
        "curreli_min_window_years": _hw,
        "curreli_min_n_annual_valid": int(annual["min_valid"].sum()),
        "curreli_min_n_windows_admitted": int((per_well_min["window_years"] == _hw).sum()),
        "curreli_min_quadrat_wells_first_window_end": _first_end,
        "curreli_min_quadrat_wells_first_window_n": int(len(_q0)),
        "curreli_min_quadrat_wells_first_window_median_m_bg": float(_q0.median()) if len(_q0) else np.nan,
        "curreli_min_quadrat_wells_first_window_min_m_bg": float(_q0.min()) if len(_q0) else np.nan,
        "curreli_min_quadrat_wells_first_window_max_m_bg": float(_q0.max()) if len(_q0) else np.nan,
    })
    report_nums.update(msl5_min5_nums)   # Pass 3d (T-64)
    # 1.20.0 (T-96): the report9 §4.8.3 quantities that were differences of rows
    # or counts of rows, not rows. Map coverage: wells with any valid MSL5 window
    # (the D-146 exclusion not yet applied), wells mapped (Pass 4, exclusion
    # applied), and how many of those reach the latest window-end.
    _map_end = int(latest["window_end_year"].max())
    report_nums.update({
        "msl5_n_wells_any_window": int(per_well["well"].nunique()),
        "msl5_n_wells_mapped": int(len(latest)),
        "msl5_mapped_latest_window_end": _map_end,
        "msl5_n_wells_mapped_at_latest_window_end":
            int((latest["window_end_year"] == _map_end).sum()),
    })
    # Pairwise cluster gaps at the latest window-end every cluster reaches, on
    # the Method A MSL5 and on the headline Curreli rolling minimum: key
    # *_gap_c{i}_c{j}_m = value(Ci) - value(Cj), positive where Cj sits deeper.
    _gap_sources = (
        ("msl5", per_cluster, "MSL5_m_bg_mean"),
        ("curreli_min",
         per_cluster_min[per_cluster_min["window_years"] == config.CURRELI_MIN_WINDOW_YEARS],
         "MINw_m_bg_mean"),
    )
    for _stem, _tab, _col in _gap_sources:
        _end = int(_tab.groupby("cluster_id")["window_end_year"].max().min())
        _v = (_tab[_tab["window_end_year"] == _end]
              .set_index("cluster_id")[_col].sort_index())
        report_nums[f"{_stem}_gap_window_end"] = _end
        _cids = [int(c) for c in _v.index]
        for _i, _ci in enumerate(_cids):
            for _cj in _cids[_i + 1:]:
                report_nums[f"{_stem}_gap_c{_ci}_c{_cj}_m"] = float(_v.loc[_ci] - _v.loc[_cj])
    # Largest amount by which each cluster's headline rolling minimum sits below
    # SD16 over window-ends from MSL_TRAJECTORY_START_YEAR (the Table 20 span);
    # negative where the cluster never falls below it.
    _mh = per_cluster_min[(per_cluster_min["window_years"] == config.CURRELI_MIN_WINDOW_YEARS)
                          & (per_cluster_min["window_end_year"] >= TRAJECTORY_START_YEAR)]
    for _cid, _g in _mh.groupby("cluster_id"):
        _below = -config.SD16 - _g["MINw_m_bg_mean"]
        report_nums[f"curreli_min_max_below_sd16_m_c{int(_cid)}"] = float(_below.max())
        report_nums[f"curreli_min_max_below_sd16_window_end_c{int(_cid)}"] = \
            int(_g.loc[_below.idxmax(), "window_end_year"])
    # Cluster MSL5 step as the wet 2023-24 hydrological year enters the window:
    # window-end = config.MSL5_WET_STEP_WINDOW_END (1.20.1; was borrowed from
    # ENVELOPE_RECENT_WET_YEARS), less the window-end before it; mm, positive = wetter.
    _wet_end = int(config.MSL5_WET_STEP_WINDOW_END)
    _pc = (per_cluster.assign(cluster_id=per_cluster["cluster_id"].astype(int),
                              window_end_year=per_cluster["window_end_year"].astype(int))
           .set_index(["cluster_id", "window_end_year"])["MSL5_m_bg_mean"])
    report_nums["msl5_wet_step_window_end"] = _wet_end
    for _cid in sorted(per_cluster["cluster_id"].unique()):
        _a, _b = (int(_cid), _wet_end), (int(_cid), _wet_end - 1)
        if _a in _pc.index and _b in _pc.index:
            report_nums[f"msl5_wet_step_mm_c{int(_cid)}"] = float(_pc.loc[_a] - _pc.loc[_b]) * 1000.0
    # 1.22.0: the scraped well and its paired control on MSL5 (report9 SS4.5.4), over the
    # window-ends that carry at least two post-scrape springs and precede the second scraping.
    _t, _c = config.SCRAPE_PAIR_TREATMENT, config.SCRAPE_PAIR_CONTROL
    _first = int(config.MSL5_SCRAPE_PAIR_FIRST_WINDOW_END)
    _last = int(config.SCRAPING_DATE_2_ISO[:4])
    _pw = per_well.assign(well=per_well["well"].str.lower())
    _pw = _pw[_pw["window_end_year"].between(_first, _last)]
    _pair = _pw[_pw["well"].isin([_t, _c])].pivot(
        index="window_end_year", columns="well", values="MSL5_m_bg").dropna()
    if {_t, _c} <= set(_pair.columns) and len(_pair):
        report_nums["msl5_scrape_pair_first_window_end"] = int(_pair.index.min())
        report_nums["msl5_scrape_pair_last_window_end"] = int(_pair.index.max())
        _gap = _pair[_t] - _pair[_c]
        for _nm, _s in (("treatment", _pair[_t]), ("control", _pair[_c]), ("gap", _gap)):
            report_nums[f"msl5_scrape_pair_{_nm}_min_m"] = float(_s.min())
            report_nums[f"msl5_scrape_pair_{_nm}_max_m"] = float(_s.max())
            report_nums[f"msl5_scrape_pair_{_nm}_mean_m"] = float(_s.mean())
    # 1.26.0 (emit-first, report9 SS4.6.4): MSL5 deepening at the clearfell Edge wells
    # (utils.clearfell_common.EDGE_WELLS) from the window-end of the felling's hydrological
    # year (config.CLEARFELL_DATE_ISO) to the next; positive = deeper. Range over the wells.
    from utils.clearfell_common import EDGE_WELLS
    _fell_y = _intervention_to_hydro_year(pd.Timestamp(config.CLEARFELL_DATE_ISO))
    _ep = (per_well.assign(well=per_well["well"].str.lower())
           .pivot(index="well", columns="window_end_year", values="MSL5_m_bg"))
    if {_fell_y, _fell_y + 1} <= set(_ep.columns):
        _deep = (_ep.reindex([w.lower() for w in EDGE_WELLS])[_fell_y]
                 - _ep.reindex([w.lower() for w in EDGE_WELLS])[_fell_y + 1]).dropna()
        if len(_deep):
            report_nums[f"msl5_edge_deepening_{_fell_y + 1}_min_m"] = float(_deep.min())
            report_nums[f"msl5_edge_deepening_{_fell_y + 1}_max_m"] = float(_deep.max())
    # 1.26.0 (emit-first, report9 SS4.8.3 / Table 20): each cluster's wettest and driest
    # headline rolling annual minimum over window-ends from MSL_TRAJECTORY_START_YEAR (_mh).
    for _cid, _g in _mh.groupby("cluster_id"):
        _stem = f"curreli_min{int(config.CURRELI_MIN_WINDOW_YEARS)}_c{int(_cid)}"
        report_nums[f"{_stem}_max_m"] = float(_g["MINw_m_bg_mean"].max())
        report_nums[f"{_stem}_min_m"] = float(_g["MINw_m_bg_mean"].min())
    # 1.26.0 (emit-first, report9 SS3.6.4): cluster well counts over the early MSL5
    # window-ends, from the first window-end every cluster reaches to the trajectory start.
    _early_first = int(per_cluster.groupby("cluster_id")["window_end_year"].min().max())
    _early = per_cluster[per_cluster["window_end_year"].between(_early_first, TRAJECTORY_START_YEAR)]
    if len(_early):
        report_nums["msl5_early_first_window_end"] = _early_first
        report_nums["msl5_early_last_window_end"] = int(TRAJECTORY_START_YEAR)
        for _cid, _g in _early.groupby("cluster_id"):
            report_nums[f"msl5_early_nwells_c{int(_cid)}_min"] = int(_g["n_wells"].min())
            report_nums[f"msl5_early_nwells_c{int(_cid)}_max"] = int(_g["n_wells"].max())
    if not ewi.empty:
        comp, calib = compute_ewi_msl5_comparison(ewi, latest)
        if not comp.empty:
            comp.to_csv(OUT_EWI_COMPARISON, index=False)
            saved(f"{OUT_EWI_COMPARISON.name}")
            # The MSL5 = a + b·EWI constants are quoted in report §4.8.6 and in
            # the Table S7.1 caption; until v1.5.0 they reached only the run
            # transcript and so had no committed-CSV trace.
            report_nums.update({f"ewi_msl5_{k}": v for k, v in calib.items()})
            # 1.34.0 (D-332): Model B's index is the headline; the counted exclusions and Model A's
            # open-dune calibration beside it (ewi_msl5_*_model_a)
            report_nums["ewi_n_wells_model_b_excluded_datum"] = len(ewi.attrs.get("excluded_datum", {}))
            # 1.36.0: wells whose full EWI SE carries the alpha-beta_3 covariance
            report_nums["ewi_n_wells_se_alpha_beta3_cov"] = int(ewi.attrs.get("n_cov_carried", 0))
            if "EWI_m_bg_model_a" in ewi.columns:
                _ea = ewi.drop(columns=["EWI_m_bg"]).rename(columns={"EWI_m_bg_model_a": "EWI_m_bg"})
                _, _calib_a = compute_ewi_msl5_comparison(_ea, latest)
                report_nums.update({f"ewi_msl5_{k}_model_a": v for k, v in _calib_a.items()})
            info(f"  open-dune calibration  MSL5 = {calib['intercept_a']:+.3f} + "
                 f"{calib['slope_b']:.3f}·EWI   "
                 f"(n={calib['n_calibration']}, r={calib['r']:.3f}, "
                 f"RMSE={calib['rmse_mm_open_dune']:.0f} mm)")
            scoped = comp[comp["open_dune_scope"]].dropna(subset=["residual_mm"])
            am = scoped["residual_mm"].abs()
            for lab, m in [("≤50 mm", am <= 50), ("50–100 mm", (am > 50) & (am <= 100)),
                           ("100–200 mm", (am > 100) & (am <= 200)), (">200 mm", am > 200)]:
                info(f"    |residual| {lab:<10s}: {int(m.sum()):>2d} open-dune wells")
            vw = scoped[scoped["in_van_willegen"]]; nvw = scoped[~scoped["in_van_willegen"]]
            info(f"  generalization: RMSE {np.sqrt((nvw['residual_mm']**2).mean()):.0f} mm "
                 f"on {len(nvw)} non-van-Willegen open-dune wells vs "
                 f"{np.sqrt((vw['residual_mm']**2).mean()):.0f} mm on {len(vw)} calibration wells")
            # 1.17.0: the generalization pair as committed numbers (report9 §4.8.5 and
            # report10 §5.7 quote them; they reached only the transcript before).
            report_nums.update({
                "ewi_msl5_rmse_mm_non_vw_open_dune": float(np.sqrt((nvw["residual_mm"] ** 2).mean())),
                "ewi_msl5_n_non_vw_open_dune": int(len(nvw)),
                "ewi_msl5_rmse_mm_vw_open_dune": float(np.sqrt((vw["residual_mm"] ** 2).mean())),
                "ewi_msl5_n_vw_open_dune": int(len(vw)),
            })
            forest = comp[~comp["open_dune_scope"]].dropna(subset=["residual_mm"])
            if len(forest):
                info(f"  out-of-scope forest (C4/C3f, and the set-aside WMC3): n={len(forest)}, "
                     f"RMSE {np.sqrt((forest['residual_mm']**2).mean()):.0f} mm "
                     f"(predicted but flagged unreliable)")
                # T-91: committed trace for report §4.8.4 / Methods Supplement
                # S.18b.3 sentences quoting the forest holdout n/RMSE/bias and
                # the calibration-set worst-case reconstruction (max|residual|
                # on the open-dune, in-scope wells).
                report_nums.update({
                    "ewi_msl5_forest_holdout_n": int(len(forest)),
                    "ewi_msl5_forest_holdout_rmse_mm": float(
                        np.sqrt((forest["residual_mm"] ** 2).mean())),
                    "ewi_msl5_forest_holdout_mean_bias_mm": float(forest["residual_mm"].mean()),
                    "ewi_msl5_open_dune_max_abs_residual_mm": float(am.max()),
                })

    # ── Pass 7 — Ellenberg-F cross-validation (v1.3.3, external input) ─────
    print("\nPass 7 — Ellenberg-F cross-validation (MSL5 vs EWI; external dataset)")
    ebf_df, ebf_summary = compute_ebf_crossvalidation(elev)
    if ebf_df is not None:
        ebf_df.to_csv(paths.OUT_26_EBF_COMPARISON, index=False)
        saved(f"{paths.OUT_26_EBF_COMPARISON.name}")
        # Table 1.17 / 1.18 sources: the prediction stats and match bands that
        # already annotate the scatter figure, written to CSV (emission only).
        _mlab = {"MSL5": "MSL5", "EWI_annual": "EWI (annual)", "EWI_spring": "EWI (spring)"}
        _pred = []
        for _m, _fm in ebf_summary["fit"].items():
            _pred.append(dict(
                metric=_m, metric_label=_mlab.get(_m, _m), n=ebf_summary["n"],
                pearson_r=_fm["r"], r_ci_lo=_fm["r_lo"], r_ci_hi=_fm["r_hi"],
                rmse_ebf=_fm["rmse"], rmse_ci_lo=_fm["rmse_lo"], rmse_ci_hi=_fm["rmse_hi"],
                williams_t_vs_ewi_annual=(ebf_summary["williams_t"] if _m == "MSL5" else float("nan")),
                williams_p_vs_ewi_annual=(ebf_summary["williams_p"] if _m == "MSL5" else float("nan")),
            ))
        pd.DataFrame(_pred).to_csv(paths.OUT_26_EBF_PREDICTION_SUMMARY, index=False)
        saved(f"{paths.OUT_26_EBF_PREDICTION_SUMMARY.name}")
        _brange = {"A": "<= 0.15", "B": "0.15-0.30", "C": "0.30-0.50", "D": "> 0.50"}
        _blabel = {"A": "A (excellent)", "B": "B (good)", "C": "C (moderate)", "D": "D (poor)"}
        _bands = [dict(band=_b, band_label=_blabel.get(_b, _b),
                       abs_error_ebf_range=_brange.get(_b, ""),
                       n_wells_MSL5=int(_v[0]), n_wells_EWI=int(_v[1]))
                  for _b, _v in ebf_summary["bands"].items()]
        pd.DataFrame(_bands).to_csv(paths.OUT_26_EBF_BAND_SUMMARY, index=False)
        saved(f"{paths.OUT_26_EBF_BAND_SUMMARY.name}")
        # 1.20.0: EbF against each SSM coefficient (report9 §4.8.4, "best |r|").
        _cr = ebf_summary.get("coef_r", {})
        if _cr:
            _best = max(_cr, key=lambda k: abs(_cr[k]))
            report_nums.update({f"ebf_r_{k}": v for k, v in _cr.items()})
            report_nums.update({
                "ebf_coef_n": ebf_summary["coef_n"],
                "ebf_coef_max_abs_r": abs(_cr[_best]),
                "ebf_coef_max_abs_r_coefficient": _best,
            })
            info("  EbF ~ SSM coefficients: " +
                 ", ".join(f"{k} r={v:+.3f}" for k, v in _cr.items()))
        # 1.34.0 (D-332): Model A's annual index against Ellenberg-F, beside the Model B headline
        if "EWI_annual_model_a" in ebf_summary["fit"]:
            report_nums.update({
                "ebf_r_ewi_annual_model_a": ebf_summary["fit"]["EWI_annual_model_a"]["r"],
                "ebf_williams_t_model_a": ebf_summary["williams_t_model_a"],
                "ebf_williams_p_model_a": ebf_summary["williams_p_model_a"],
            })
        f = ebf_summary["fit"]
        info(f"  EbF ~ MSL5:  r={f['MSL5']['r']:+.3f} [{f['MSL5']['r_lo']:+.2f},{f['MSL5']['r_hi']:+.2f}]  "
             f"RMSE={f['MSL5']['rmse']:.3f} EbF-units")
        info(f"  EbF ~ EWI :  r={f['EWI_annual']['r']:+.3f} [{f['EWI_annual']['r_lo']:+.2f},{f['EWI_annual']['r_hi']:+.2f}]  "
             f"RMSE={f['EWI_annual']['rmse']:.3f} EbF-units")
        info(f"  Williams' test (MSL5 vs EWI): t={ebf_summary['williams_t']:+.3f}, "
             f"p={ebf_summary['williams_p']:.3f} "
             f"({'indistinguishable' if ebf_summary['williams_p'] >= 0.05 else 'distinguishable'})")
        info("  match bands (MSL5 / EWI): " +
             ", ".join(f"{k} {v[0]}/{v[1]}" for k, v in ebf_summary["bands"].items()))
        try:
            plot_ebf_scatter(ebf_df, ebf_summary, paths.OUT_26_EBF_SCATTER)
            saved(f"{paths.OUT_26_EBF_SCATTER.name}")
        except Exception as e:
            warn(f"EbF scatter (Fig XX) render failed ({type(e).__name__}: "
                 f"{str(e)[:80]}) — comparison CSV was written; figure not produced")

    # ── Pass 7d — the EWI calibration and Ellenberg-F test on MSL9 (1.33.0, sensitivity) ──
    print("\nPass 7d — EWI calibration and Ellenberg-F on MSL9 (sensitivity; MSL5 stays the target)")
    msl9_sens = ewi_msl9_sensitivity(comp, per_well9_incl, ebf_df)
    report_nums.update(msl9_sens)
    if msl9_sens:
        info(f"  open-dune MSL9 = {msl9_sens['ewi_msl9_intercept_a']:+.3f} + {msl9_sens['ewi_msl9_slope_b']:.3f}·EWI "
             f"(n={msl9_sens['ewi_msl9_n']}, r={msl9_sens['ewi_msl9_r']:.3f}, "
             f"RMSE={msl9_sens['ewi_msl9_rmse_mm']:.0f} mm); on the {msl9_sens['ewi_msl9_common_n']} common wells "
             f"r {msl9_sens['ewi_msl9_common_r_msl5']:.3f} (MSL5) / {msl9_sens['ewi_msl9_common_r_msl9']:.3f} (MSL9)"
             + (f"; EbF r = {msl9_sens['ebf_msl9_r']:+.3f} on MSL9 (n={msl9_sens['ebf_msl9_n']})"
                if "ebf_msl9_r" in msl9_sens else ""))

    # ── Pass 7b — reproduction of van Willegen's published MSL5 (v1.10.0) ──
    print("\nPass 7b — pipeline MSL5 against van Willegen's published five-year spring levels")
    repro_df, repro_nums = compute_vw_reproduction(per_well)
    if repro_df is not None:
        repro_df.to_csv(paths.OUT_26_VW_REPRODUCTION, index=False)
        saved(f"{paths.OUT_26_VW_REPRODUCTION.name}")
        report_nums.update(repro_nums)
        info(f"  {repro_nums['vw_repro_n_quadrats']} quadrats at {repro_nums['vw_repro_n_piezometers']} piezometers, "
             f"{repro_nums['vw_repro_n_pairs']} (quadrat, window-end) pairs; per-quadrat datum offsets "
             f"{repro_nums['vw_repro_datum_offset_min_mm']:+.0f} to {repro_nums['vw_repro_datum_offset_max_mm']:+.0f} mm "
             f"(mean {repro_nums['vw_repro_datum_offset_mean_mm']:+.0f}; up to {repro_nums['vw_repro_quadrat_relief_max_mm']:.0f} mm "
             f"of relief between one dipwell's quadrats); after removing them: mean |residual| "
             f"{repro_nums['vw_repro_mad_mm']:.1f} mm (median {repro_nums['vw_repro_median_abs_mm']:.1f}, "
             f"RMSE {repro_nums['vw_repro_rmse_mm']:.1f})")

        # Pass 7c (1.30.0, D-297): the community comparison at the quadrats, on their own ground
        qb, qb_nums = curreli_min_quadrat_bands(repro_df, per_well_min)
        if not qb.empty:
            qb.to_csv(paths.OUT_26_CURRELI_MIN_QUADRAT_BANDS, index=False)
            saved(f"{paths.OUT_26_CURRELI_MIN_QUADRAT_BANDS.name}")
            report_nums.update(qb_nums)
            s7_3, s7_3_caption = emit_supplementary_table_s7_3(qb, qb_nums)          # 1.31.0
            write_supplementary_table_s7_1(s7_3, s7_3_caption, paths.OUT_26_TABLE_S7_3_CSV, paths.OUT_26_TABLE_S7_3_MD)
            saved(f"{paths.OUT_26_TABLE_S7_3_CSV.name}")
            for _t in ("curreli_window", "latest"):
                info(f"  quadrats at window-end {qb_nums[f'curreli_quadrat_{_t}_window_end']}: "
                     + ", ".join(f"{b} {qb_nums[f'curreli_quadrat_{_t}_{b}']}" for b in band_names(CURRELI_SUMMER))
                     + f" (n={qb_nums[f'curreli_quadrat_{_t}_n_quadrats']} quadrats, "
                       f"{qb_nums[f'curreli_quadrat_{_t}_n_piezometers']} piezometers)")

        # Pass 7e (1.34.0, T-63): community reference values on Curreli's quadrats (Note S12)
        crv, crv_nums = community_reference_values(repro_df, annual, per_well)
        if not crv.empty:
            crv.to_csv(ct4.OUT_COMMUNITY_REFERENCE, index=False)
            saved(f"{ct4.OUT_COMMUNITY_REFERENCE.name}")
            report_nums.update(crv_nums)
            for _a in ("top", "agree", "top_group"):
                info(f"  T-63 reproduction ({_a}): {crv_nums.get(f'community_ref_repro_{_a}_n_within', 0)} of "
                     f"{crv_nums.get(f'community_ref_repro_{_a}_n_compared', 0)} community means within "
                     f"{ct4.CURRELI_REPRO_N_SE:g} SE of Curreli's Table 4 -> "
                     + ("spring rows written" if crv_nums.get(f"community_ref_repro_{_a}_passed") else "spring rows withheld"))

        # Supplementary Table S7.2 — the per-piezometer datum offsets (v1.11.0)
        s7_2, s7_2_caption = emit_supplementary_table_s7_2(repro_df, repro_nums, ref_clusters)
        write_supplementary_table_s7_1(s7_2, s7_2_caption, OUT_TABLE_S7_2_CSV, OUT_TABLE_S7_2_MD)
        saved(f"{OUT_TABLE_S7_2_CSV.name}")
        saved(f"{OUT_TABLE_S7_2_MD.name}")

    # ── Pass 8 — Metric diagnostics (v1.4.0) ───────────────────────────────
    print("\nPass 8 — metric diagnostics (window sensitivity and index precision)")
    diag = prec = pd.DataFrame()
    diag_nums = {}
    if ewi.empty:
        skipped("metric diagnostics — no EWI rows to characterize")
    else:
        diag, prec, diag_nums = compute_metric_diagnostics(annual, per_well, ewi)
        if diag.empty:
            warn("metric diagnostics produced no rows")
        else:
            diag.to_csv(paths.OUT_26_METRIC_DIAGNOSTICS, index=False)
            saved(f"{paths.OUT_26_METRIC_DIAGNOSTICS.name}")
            prec.to_csv(paths.OUT_26_INDEX_PRECISION, index=False)
            saved(f"{paths.OUT_26_INDEX_PRECISION.name}")
            report_nums.update(diag_nums)
            # 1.26.0 (emit-first, report9 SS4.8.6): range over the reference clusters of
            # the EWI-to-MSL5 standard-error ratio (beta_3-only EWI) at the cluster medians.
            _rp = prec.loc[prec["network_scope"] == "reference", "ewi_over_msl5_ratio_beta3"].dropna()
            if len(_rp):
                report_nums["ewi_msl5_se_ratio_beta3_min"] = float(_rp.min())
                report_nums["ewi_msl5_se_ratio_beta3_max"] = float(_rp.max())

            info(f"  autocorrelation (n={diag_nums.get('diag_n_wells', 0)} wells with "
                 f"≥{DIAG_MIN_SPRINGS} springs): observed lag-1 mean "
                 f"{diag_nums.get('rho_lag1_mean', float('nan')):+.3f} against an "
                 f"AR(1) expectation of {diag_nums.get('rho_ar1_expected_mean', float('nan')):.3f}")
            if "site_mean_spring_rho_lag1" in diag_nums:
                info(f"    site-mean spring series: ρ={diag_nums['site_mean_spring_rho_lag1']:+.3f} "
                     f"over {diag_nums['site_mean_spring_n_years']} years")
            info(f"    ρ vs recession time: Spearman "
                 f"r={diag_nums.get('rho_lag1_vs_tR_spearman_r', float('nan')):+.3f}, "
                 f"p={diag_nums.get('rho_lag1_vs_tR_spearman_p', float('nan')):.3f} (Model B)")
            info("  interannual spring SD (what drives window sensitivity):")
            info(f"    vs β₂ controlling for t_R: partial r="
                 f"{diag_nums.get('partial_springSD_vs_beta2_given_tR_r', float('nan')):+.3f}, "
                 f"p={diag_nums.get('partial_springSD_vs_beta2_given_tR_p', float('nan')):.2e}")
            info(f"    vs t_R controlling for β₂: partial r="
                 f"{diag_nums.get('partial_springSD_vs_tR_given_beta2_r', float('nan')):+.3f}, "
                 f"p={diag_nums.get('partial_springSD_vs_tR_given_beta2_p', float('nan')):.3f}")
            info(f"    (β₂ and t_R themselves correlate at Spearman "
                 f"{diag_nums.get('beta2_vs_tR_spearman_r', float('nan')):+.3f})")
            n_better = diag_nums.get("n_wells_ewi_more_precise_than_msl5")
            if n_better is not None:
                info(f"  index precision: the equilibrium index is more precise than a "
                     f"5-year MSL5 mean at {n_better}/"
                     f"{diag_nums.get('n_wells_index_comparison', 0)} wells")
            for _, r in prec[prec["network_scope"] == "reference"].iterrows():
                info(f"    {str(r['cluster_label']):<22s} MSL5 SE "
                     f"{r['msl5_window_se_mm_median']:>6.0f} mm | EWI SE "
                     f"{r['ewi_se_mm_beta3_median']:>7.0f} mm | ratio "
                     f"{r['ewi_over_msl5_ratio_beta3']:.2f}")
            try:
                plot_metric_diagnostics(diag, prec, paths.OUT_26_METRIC_DIAG_FIG)
                saved(f"{paths.OUT_26_METRIC_DIAG_FIG.name}")
            except Exception as e:
                warn(f"metric diagnostics figure render failed ({type(e).__name__}: "
                     f"{str(e)[:80]}) — CSVs were written; figure not produced")

    # Scalar statistics cited in §4.8.6 / §6.9, written once (v1.5.0) now that
    # the accumulator is filled by both Pass 6 and Pass 8.
    if report_nums:
        (pd.DataFrame(sorted(report_nums.items()), columns=["key", "value"])
           .to_csv(paths.OUT_26_REPORT_NUMBERS, index=False))
        saved(f"{paths.OUT_26_REPORT_NUMBERS.name}")
    else:
        skipped("report numbers — neither the calibration nor the diagnostics "
                "produced any statistics")

    # ── Pass 9 — Supplementary Table S7.1 (v1.5.0) ─────────────────────────
    print("\nPass 9 — Supplementary Table S7.1 (per-well EWI reconstruction)")
    if ewi.empty or comp.empty:
        skipped("Table S7.1 — the index or comparison frame is empty")
    else:
        s7_1, s7_1_caption = emit_supplementary_table_s7_1(ewi, comp, calib)
        if s7_1.empty:
            warn("Table S7.1 produced no rows")
        else:
            write_supplementary_table_s7_1(s7_1, s7_1_caption,
                                           OUT_TABLE_S7_1_CSV,
                                           OUT_TABLE_S7_1_MD)
            saved(f"{OUT_TABLE_S7_1_CSV.name}")
            saved(f"{OUT_TABLE_S7_1_MD.name}")
            counts = s7_1[TABLE_S7_1_COLUMNS[9]].value_counts()
            info(f"  {len(s7_1)} wells listed")
            for label in (STATUS_CALIBRATION, STATUS_RECONSTRUCTED,
                          STATUS_OUT_OF_SCOPE):
                info(f"    {label:<16s} {int(counts.get(label, 0)):>3d}")

    # ── Figures ────────────────────────────────────────────────────────────
    print("\nRendering figures...")
    plot_cluster_trajectory(per_cluster, OUT_TRAJ)
    saved(f"{OUT_TRAJ.name}")
    plot_quadrat_wells(per_well_incl, OUT_QUADRAT)
    saved(f"{OUT_QUADRAT.name}")
    plot_msl5_map(latest, locations, elev, OUT_MAP)
    saved(f"{OUT_MAP.name}")

    # ── Summary transcript ────────────────────────────────────────────────
    lines = []
    lines.append("Script 26 — van Willegen et al. (2025) 5-year MSL")
    lines.append("=" * 60)
    lines.append("")
    lines.append("Method parameters (strict per scoping decision 2026-05-20):")
    lines.append(f"  Spring months          : {MSL_SPRING_MONTHS}")
    lines.append(f"  Hydro year start month : {MSL_HYDRO_YEAR_START_MONTH}")
    lines.append(f"  Window length          : {MSL_DEFAULT_WINDOW_YEARS} years")
    lines.append(f"  Min months/spring      : {MSL_MIN_MONTHS_PER_SPRING} / 3")
    lines.append(f"  Min years/window       : {MSL_MIN_YEARS_IN_WINDOW} / 5")
    lines.append("")
    lines.append("Network coverage:")
    lines.append(f"  Annual rows total      : {len(annual)}")
    lines.append(f"  Annual rows valid      : {annual['valid'].sum()}")
    lines.append(f"  Wells with ≥1 MSL5     : {per_well['well'].nunique()}")
    lines.append(f"  Quadrat wells found    : "
                 f"{sum(w in per_well['well'].unique() for w in VW_NUMERIC_WELLS)}/{len(VW_NUMERIC_WELLS)}"
                 + (f" (location-only, not used: {', '.join(config.VW_LOCATION_ONLY_WELLS)})"
                    if config.VW_LOCATION_ONLY_WELLS else ""))
    lines.append("")
    lines.append("Most recent (window-end) MSL5 by cluster, m below ground:")
    latest_year = int(latest["window_end_year"].max())
    lines.append(f"  Window end year : {latest_year}")
    cl_summary = (latest.groupby(["cluster_id", "cluster_label"])
                          .agg(n=("well", "nunique"),
                               MSL5_mean=("MSL5_m_bg", "mean"),
                               MSL5_median=("MSL5_m_bg", "median"),
                               MAX5_mean=("MAX5_m_bg", "mean"))
                          .reset_index())
    for _, r in cl_summary.iterrows():
        lines.append(f"  {r['cluster_label']:<20s} n={int(r['n']):>3d}  "
                     f"MSL5 mean={r['MSL5_mean']:+.3f} m  median={r['MSL5_median']:+.3f} m  "
                     f"MAX5 mean={r['MAX5_mean']:+.3f} m")
    lines.append("")
    lines.append("Curreli (2013) reference values:")
    lines.append(f"  SD15b (wet slack)  : −{config.SD15b:.2f} m below ground")
    lines.append(f"  SD16  (dry slack)  : −{config.SD16:.2f} m below ground")
    lines.append("")
    lines.append("Coverage at van Willegen quadrat wells (calibrated EbF set):")
    for w in VW_NUMERIC_WELLS:
        if w in latest["well"].values:
            row = latest[latest["well"] == w].iloc[0]
            lines.append(f"  {w.upper():<6s}  MSL5={row['MSL5_m_bg']:+.3f} m  "
                         f"MAX5={row['MAX5_m_bg']:+.3f} m  window end={int(row['window_end_year'])}")
        else:
            lines.append(f"  {w.upper():<6s}  no valid MSL5 (insufficient data)")
    OUT_TXT.write_text("\n".join(lines), encoding="utf-8")
    print(f"\n   → {OUT_TXT.name}")
    print("\nDone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
