"""
03_state_space_model.py — Fits the state-space model (SSM) of the water table, per cluster centroid and per well.
=======================
State-space model (SSM) fits for the Newborough Warren pipeline.

Model (displacement formulation, per-cluster centroid and per-well):

    Δh(t) = β₁·P(t−k) + β₂·(−PET(t)) + β₃·(−h_disp_prev(t))

    where h_disp = DRAINAGE_DATUM + h_depth
          (displacement above a reference drainage base, in metres;
           DRAINAGE_DATUM below ground surface, from config.py)
          k = HEADLINE_LAG (from config.py; currently 0 after bucketing fix)

The displacement formulation was adopted after a sensitivity analysis found
that the depth-below-surface formulation produces negative β₃ for three of
five clusters (C3, C4, C5), making the drainage term Darcy-inconsistent.
Reformulating as displacement above the DRAINAGE_DATUM drainage base resolves this:
all five clusters produce positive, significant β₃ with comparable or
improved R². See section F.3 of the Methods Supplement
(docs/report/Supplementary_Material_Methods.pdf) for the drainage datum
rationale, and chapter S.3 for the datum sensitivity diagnostic outputs.

Rainfall lag: HEADLINE_LAG is imported from config.py. Originally set to 1
to compensate for a bucketing convention that assigned readings to the wrong
month; after fixing the bucketing in Script 01, HEADLINE_LAG = 0 gives
identical physical pairing. The lag diagnostic (03_04) tests lags 0–3
regardless of the headline setting.

Physical sign conventions (authoritative, per section F.3 of the Methods
Supplement):
    beta_1 > 0  — rainfall raises the water table              [hard assertion]
    beta_2 > 0  — PET draws the water table down               [hard assertion]
    beta_3 > 0  — drainage increases with head                 [reported, not asserted]

LCSC = 100 / beta_1   (Lumped Catchment Storage Coefficient, %).

Inputs:
    01_locations.csv, 01_climate.csv, 01_wells_clean.csv,
    01_wells_clean_maod.csv, 01_well_elevations.csv, 02_cluster_stats.csv

Outputs (intermediate — outputs/ root):
    03_master_data.csv           — per-well SSM coefficients
    03_regional_averages.csv     — cluster-centroid hydrographs + climate
    03_regional_averages_maod.csv— cluster-centroid maOD hydrographs + climate

Outputs (final — outputs/03_state_space_model/):
    03_01_mechanistic_signatures.png       — 3-panel bar chart with bootstrap CIs
    03_02_cluster_summary_table.csv        — headline per-cluster summary
    03_03_cluster_mechanistic_coefficients.csv — centroid coefficients + p-values
    03_04_lag_diagnostic.csv               — per-cluster fits at lags 0, 1, 2, 3
    03_05_bootstrap_ci.csv                 — B=1000 bootstrap CIs per cluster
    03_06_leave_one_out.csv                — per-cluster leave-one-well-out fits
    03_07_c1_split_window.csv              — C1 pre/post-2018 split-window fits
    03_08_datum_sensitivity.csv            — cluster-level datum sweep (DATUM_SWEEP_MIN_M
                                             to DATUM_SWEEP_MAX_M in DATUM_SWEEP_STEP_M steps)
    03_08_datum_sensitivity.png            — 3-panel datum sensitivity figure
    03_09_well_datum_sensitivity.csv       — per-well datum sweep (reference wells × swept depths)
    03_09_well_optimal_datums.csv          — per-well optimal datums (primary, secondary, R²-max)
    03_09_well_optimal_datums.png          — 4-panel per-well datum figure
    03_11_datum_confound_diagnostics.csv   — optimal datum vs mean water-table
                                             depth confound diagnostics
    03_10_well_datum_r2max_map.png         — spatial map: R²-max datum per well (report Fig.)
    03_10_well_r2_gain_map.png             — spatial map: R² gain vs uniform datum (report Fig.)
    03_12_partition_vs_datum.csv           — drainage flux and loss-partition share vs datum (regime diagnostic)
    03_12_datum_regime.png                 — 2-panel datum-regime figure (flux plateau + partition share)
    03_19_datum_zero_fit.csv               — each cluster centroid under Model A at
                                             DATUM_RAW_DEPTH_M (raw depth, no drainage base)
    03_18_datum_invariance.csv             — the datum sweep summarised per cluster (T-74):
                                             AIC-optimal datum, cost of DRAINAGE_DATUM (ΔR², ΔAIC),
                                             β₃ and drainage flux at the datum vs the deepest swept
                                             datum, flux-fraction plateau onset, Model B zero-drainage
                                             level, per-well R²-max datum spread; one all-clusters row
                                             with the β₃ / flux ranking-invariance onsets

Phase 1 validation (rebuild priorities):
    * beta_1 > 0 and beta_2 > 0 asserted on every centroid fit (hard-fail).
    * beta_3 reported with no hard assertion (see F.3 of the Methods Supplement).
    * Bootstrap-of-SSM-fits (B=1000) per cluster, fixed seed, for beta CIs.
    * Leave-one-out by well per cluster, to detect single-well domination.
    * R^2 and p-values reported per cluster.
    * Neutral cluster labels from utils.config.CLUSTER_LABELS throughout.
    * Lag diagnostic (lags 0, 1, 2, 3 months).
    * C1 Lake pre/post-2018 split-window diagnostic.
    * Upstand audit — flags wells with upstand > UPSTAND_AUDIT_THRESHOLD.

Full per-script methodology: see chapter S.3 of the Methods Supplement
(docs/report/Supplementary_Material_Methods.pdf).
"""

__version__ = "1.39.0"  # 2026-12-31 (changelog 2026-12-31d, D-399; Martin 2026-12-31: "Yes, apply the correction."): the half-life t½ is -ln(2)/ln(1 - beta_3), exact for the monthly step (utils.model_utils.half_life_from_beta3), no longer ln(2)/beta_3. Column and key names unchanged. Was "1.38.0"  # 2026-12-31 (changelog 2026-12-31c; Martin 2026-12-31: "go ahead with T-R on that basis and correct the 1/B3 [approximations] where necessary"): the persistence table and the per-cluster recession times: t_R is -1/ln(1 - beta_3), the exact monthly e-folding time (utils.model_utils.efold_from_beta3), no longer its small-beta_3 approximation 1/beta_3. Column and key names unchanged. Was "1.37.0"  # 2026-12-28 (P4, changelog 2026-12-28a; Martin's coordinator card on the Gemini review of PaperM_JoH v1_13, m4): per_well_window_sensitivity() appends fit_method, n_censored, fit_method_model_a and n_censored_model_a to 03_15 (the path each fit took, read from the fit), and _censored_fit_report_numbers() emits fit_ml_n_wells_<basis>_<form>, fit_ml_n_censored_months_<basis>_<form> and fit_ml_n_wells_fitted_<basis>, the wells named in the note. Additive: no coefficient moves. Was "1.36.0"  # 2026-12-10 (D-373; Martin: "Paper M version 1-7.1 should report the 0001 limit"): report number model_b_beta3_min, the bound MODEL_B_BETA3_MIN itself, so Paper M quotes it as a field. Additive: no existing key moves. Was "1.35.0"  # 2026-11-27 (D-349): every fit states start=RECORD_FIT_START (_fit_b requires it); the bootstrap, leave-one-out, C1 split and n_wells on cluster-level wells (A6); the m AOD series and mean elevations from cluster-level wells, the scalar from 2010 (A6). Was "1.34.0"  # 2026-11-27 (D-348): centroids, the composition check and the open-dune warren fit from cluster-level members only; 03_master_data.csv carries the D-348 membership columns. Was "1.33.0"  # Hollingham (2026) - 2026-11-22. cluster_well_median_beta_3_drainage per cluster (03_report_numbers):
#   report9 quotes the C4 per-well median beta_3 beside NW10's, and it had no key (Martin: "creae one").
__version_prev__ = "1.32.0"  # Hollingham (2026) - 2026-11-13 (J-9 phase 3, first step; Martin 2026-11-13 "Yes to both
#   questions"). Every Model B row also carries se_alpha and corr_alpha_beta_3 (fit_ssm's with_corr, now on for the
#   Model B fits), so Script 26's EWI standard error can carry the alpha-beta_3 covariance. Additive: no coefficient moves.
# 1.31.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b; Martin: "essentially everything moves to
#   model B"). The headline coefficient tables are Model B (fit_ssm(intercept=True), beta_3 bounded, model_utils 1.14.0):
#   03_master_data, 03_03, 03_02 (and its bootstrap 03_05), both bases 03_14/03_15 (D-034), 03_19, and the checks on the
#   headline (03_04 lag, 03_06 leave-one-out, 03_07 C1 split, 03_13 composition). Existing column names carry Model B;
#   each row gains alpha, pvalue_alpha, implied_datum_m (DRAINAGE_DATUM - alpha/beta_3, the base B drains to) and
#   beta_3_bound_binds; Model A is kept beside it as *_model_a columns. The datum family (03_08-03_12, 03_17-03_20) stays
#   Model A: it is the record of testing A's datum. 03_16 unchanged. New report numbers model_b_n_wells_beta3_bound,
#   model_b_n_wells_base_above_ground.
# 1.30.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2a; Martin: "the hindcast film should be a
#   special version of model b that is based on the median of the warren"). warren_open_dune_fit(): the film's one rule is
#   Model B (fit_ssm_intercept) on the MEDIAN hydrograph of the warren's member wells (was Model A on their mean); the
#   seed comes from the same median. 03_22 gains form, alpha, pvalue_alpha, implied_datum_m, beta_3_bound_binds;
#   warren_open_alpha / _implied_datum report numbers; every warren_open_* value moves. No other output changes.
# 1.29.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.29.0  # Hollingham (2026) - 2026-10-29 (T-129, D-289; Martin 2026-10-29 "Script 03", "One run").
#   warren_open_dune_fit(): one Model A fit, at the project datum and HEADLINE_LAG on the full record, to the centroid
#   of every member well of config.FILM_WARREN_CLUSTERS, built from the same dry-filled frame as the cluster centroids
#   (D-281). Written to OUT_03_WARREN (03_22) with its fit span, the member-well count and the seed Script 47 starts
#   from (the mean over years of the centroid's HINDCAST_SEED_MONTHS minimum); warren_open_* report numbers. Additive:
#   03_03 and every other output unchanged.
# 1.28.0  # Hollingham (2026) - 2026-10-27 (D-281; Martin 01:53 "A your recommendation, B wells deepest
#   reading, c both"; 02:14 "use nearest neighbour to fill dry members with their censored expected level, then fit as
#   now"). Every per-well fit passes the well's dry-month bounds (fit_ssm(..., dry_bound=)), so a dry month is a level
#   below a bound, fitted by censored maximum likelihood, on both bases; a well never found dry fits as before. The
#   comparison window is a fixed calendar span (model_utils 1.12.0). The centroids, and the bootstrap, leave-one-out,
#   composition and C1 split fits built from members, average a frame in which each dry member-month is its expected
#   level below the bound, centred on its nearest cluster-mate read that month (fill_dry_members); 03_21_dry_member_fill.csv
#   records each one. The maOD centroids (Script 21's input) are not yet filled.
# 1.27.0  # Hollingham (2026) — 2026-10-10. _open_dune_r2_report_numbers(): the spread of per-well
#   SSM R2 over the open-dune wells at config.R2_SPREAD_PCTL, with n, min and max (report9 SS4.9.2,
#   Martin "2 a"). Emit-only.
# 1.26.0  # Hollingham (2026) — 2026-10-03 (Martin: "one, yes"). _datum_frame_report_numbers(): the
#   per-well frame test of 03_11 (each well's R2-max datum as an elevation, regressed on ground elevation) and
#   its confound (that datum against mean depth to water) emitted as datum_frame_* report numbers, so Paper M
#   section 4.6 and report8 can quote them as fields. Additive: 03_11 itself is unchanged.
# 1.25.0  # Hollingham (2026) — 2026-10-03 (T-99). datum_aod_sweep(): D-163 route 4 (the datum
#   fixed in elevation, z0 m AOD, a per-well datum of ground - z0) emitted as 03_20_datum_aod_sweep.csv and the
#   datum_aod_* report numbers report8 section 3.4.1 quotes. Additive: no existing output changes.
# 1.24.0  # Hollingham (2026) — 2026-10-01 (D-217). _partition_datum_range_report_numbers():
#   how far the water-balance partition depends on the drainage datum (Martin: "does the model A datum
#   choice affect the waterbalance?"). From 03_12 over the admissible datums (all_beta3_pos_sig_from_m
#   in 03_18 to the deepest swept), per cluster: the drainage share of losses and the drainage flux
#   at the shallowest admissible datum, at DRAINAGE_DATUM and at the deepest, and the flux at
#   DRAINAGE_DATUM as a fraction of the deepest. Emit-only.
# 1.23.0  # Hollingham (2026) — 2026-10-01. _window_beta3_ratio_report_numbers(): on
#   the comparison-window centroid fits (03_14), the ratio of every other cluster's beta_3 to the
#   smallest one's, emitted as window_beta3_ratio_to_min per cluster and its _min / _max
#   (report9 SS4.2.2 "3.6 to 8.4 times smaller than any other cluster's"; the proof page could
#   only match coincidences, Martin 2026-10-01 "surely it can be checked"). Emit-only.
# 1.22.0  # Hollingham (2026) — 2026-09-30. datum_zero_fit(): each cluster centroid
#   fitted under Model A at config.DATUM_RAW_DEPTH_M (raw depth below ground, no drainage base) into
#   03_19_datum_zero_fit.csv, with the same fit_ssm call, AIC and sign/significance flags as the
#   03_08 sweep; 03_report_numbers.csv gains datum0_n_clusters_beta3_negative and
#   datum0_n_clusters_beta3_pos_sig. report8 SS3.4 states the sign of beta_3 on raw depth and had no
#   committed source (sweep 2026-09-30, CHANGELOG 30n; Martin: "make a 0 datum csv"). Emit-only:
#   the 03_08 grid starts at DATUM_SWEEP_MIN_M as before, so 03_08 / 03_09 / 03_18 do not move.
# 1.21.0  # Hollingham (2026) — 2026-09-29. T-96 emit list: 03_report_numbers.csv gains
#   datum_R2_span_admissible per cluster and its _max (report8 §3.4), well_median_max_R2_datum_network
#   and well_median_R2_gain_network (report9 §4.9.1), cluster_well_median_beta_1_recharge /
#   _beta_2_atmospheric_draw (report10 §5.6.3), cluster_well_recession_time_min/_median/_max_months
#   (report10 §5.8.1) and C{n}_mean_elevation_aod_excl_network_min (report9 §4.2.1), from
#   _t96_report_numbers() through export_regional_averages_maod()'s existing writer. Emit-only.
# 1.20.0  # Hollingham (2026) — 2026-09-28. T-91: export_regional_averages_maod()
#   emits C{n}_mean_elevation_aod to 03_report_numbers.csv — each cluster's mean
#   water-table elevation (mean of member wells' own full-record mean AOD), the
#   report9 §4.2.1 per-cluster m-AOD figures. Current cluster membership; the
#   text's 7.50 m AOD for C2 traces to the PRE-D-196 partition (see T-91 handover)
#   — flagged, not corrected here. No existing output changes.
# 1.19.0  Hollingham (2026) — 2026-09-25. D-195 (a monthly change is one calendar month): the empirical-LCSC frame (df_emp) is
#   differenced on the joined monthly calendar before incomplete months drop; it had
#   dropna()'d first and so diffed across missing months. The SSM fits themselves change
#   through model_utils 1.7.0 and Script 01 1.23.0.
# 1.18.0  Hollingham (2026) — 2026-09-24. D-192: per_well_recession_table()
#   emits 03_19_per_well_recession_full_record.csv — every reference well's β₃, its
#   p-value, t½ = ln(2)/β₃ and 1/β₃ on the FULL record (the full_record rows of the
#   03_15 fit, so it is the same fit), with n, fit span, the significance flag and,
#   when Script 48 has run, its identifiability flag (read live from 48_01; NaN with
#   a warning on a first pass). Script 18 reads it under PER_WELL_RECESSION_BASIS.
#   A well with β₃ ≤ 0 carries NaN constants and a reason. Existing outputs unchanged.
# v1.17.0  # Hollingham (2026) — 2026-09-24. datum_confound_diagnostics()
#   emits the datum-frame test to 03_11: each well's R²-max datum as an elevation
#   regressed on its ground elevation (block datum_vs_elevation: slope, p, r², the
#   elevation range). report8 §3.4.1 has quoted the slope (+0.864) since the frame
#   paragraph was written and nothing emitted it. Existing rows unchanged.
# v1.16.0  # Hollingham (2026) — 2026-09-23. T-74: the datum sweep
#   summarised per cluster into 03_18_datum_invariance.csv — the AIC-optimal
#   datum and the cost of DRAINAGE_DATUM against it (ΔR², ΔAIC), β₃ and the
#   drainage flux at the datum against the deepest swept datum, the shallowest
#   datum from which the flux fraction stays ≥ 0.8 / ≥ 0.9, the zero-drainage
#   level Model B's intercept implies, and the per-well R²-max datum spread;
#   plus one all-clusters row carrying the datum from which the β₃ and flux
#   rankings of the five clusters no longer change and the datum from which
#   every β₃ is positive and significant (the DRAINAGE_DATUM selection rule,
#   re-derived). The two np.arange sweep literals in datum_sensitivity_analysis
#   and well_datum_sensitivity are replaced by _datum_sweep(), built from the
#   config DATUM_SWEEP_* constants and numerically identical to the old grid, so
#   03_08 / 03_09 do not move. Existing outputs unchanged.
# v1.15.0  # Martin, 2026-09-23: a script that runs past 30 s shows
#   progress (T-76). Two loops now report: well_datum_sensitivity's per-well
#   datum sweep (~66 wells, in-place bar — the loop body prints nothing) and
#   bootstrap_centroid_fits's n_boot resampling draw (1000 per cluster,
#   in-place bar — also silent per iteration). No output changes.
# v1.14.1  # Hollingham (2026) — 2026-09-16. Corrects 1.14.0 the
#   same day: the outer join was unclipped, so it pulled in the WHOLE of
#   01_climate.csv back to 1930-12 and the file went from 250 rows to 1,143, 893
#   of them climate with no head. Script 14 fits trends on this file and Script 16
#   sums its P and PET, so that was a worse fault than the two months it recovered.
#   The climate is now clipped to the centroid span before the join: 252 rows,
#   2005-06 and 2022-12 recovered, nothing else added.
# v1.14.0  # Hollingham (2026) — 2026-09-16. T-33 / D-171:
#   export_regional_averages joins the climate OUTER rather than left. The frame
#   is indexed on the cluster centroids, which exist only for months with dipwell
#   readings, so the climate of any unmeasured month was dropped with it: 2005-06
#   and 2022-12 were absent from 03_regional_averages.csv altogether — 250 rows
#   where the span needs 252 — and 2022-12 carried 91.8 mm of rain. Both are
#   present in the raw record and in 01_climate.csv; the loss was here. The file
#   gains two rows whose cluster columns are NaN, which is what "no observed
#   head" should look like. THIS MOVES NUMBERS in Scripts 14, 16, 17 and 28,
#   which read this file for climate; see D-171.
# v1.13.0  # Hollingham (2026) — 2026-09-09. The three upstand
#   correlations now emit their two-sided p-values beside them
#   (corr_upstand_vs_d_beta_*_p), so the Methods Supplement sentence traces to
#   committed cells end to end rather than half-and-half. scipy_stats.pearsonr
#   replaces np.corrcoef and returns both; the r values are unchanged.
#
# v1.12.0 (2026-09-09): Level-frame (upstand)
#   sensitivity basis fixed and stated. 1.11.0 emitted
#   03_17_upstand_frame_sensitivity.csv but its call site passed a lookup built
#   from every wells_clean column, so it fitted 78 series — the reference
#   network, the surviving extended wells AND the Llyn Rhos-Ddu lake gauge,
#   which is not a dipwell and has no upstand to subtract. Martin's ruling
#   (2026-09-09): the basis is the REFERENCE NETWORK, which is what both
#   documents already claim and what the original v1.3.0 measurement used. The
#   loop now takes its keys from cluster_df, so this analysis and the per-well
#   store (RB-04) stand on one basis and cannot drift apart. The conclusion is
#   basis-insensitive — r(upstand, d_beta_3) is -0.853 here against -0.852 over
#   all 78 — which is why the mismatch survived unnoticed.
# v1.10.0  # Hollingham (2026) — 2026-09-07. Model B persistence
#   committed (03_16_model_b_persistence.csv): every centroid (full record,
#   RB-03 basis) and every reference well (comparison window, RB-04 basis)
#   fitted with fit_ssm_intercept() beside the Model A fit of the same series,
#   emitting the datum-free beta_3, its e-folding time and half-life, and the
#   A/B half-life ratio. D-109 states that the persistence of a spring anomaly
#   is a datum-free quantity distinct from t½ at the datum and put it at ~4-5
#   months from a working note; this makes it a committed number the documents
#   can quote (R3 route a; spec NRG_spec_model_b_persistence_2026-09-07). Model
#   A outputs are untouched; nothing downstream consumes the new file.
#
# v1.9.4  # Hollingham (2026) — 2026-08-18. Per-well beta_3 <= 0 is
#   now reported by name. assert_physical_signs() carries the soft warning but
#   runs only on the centroid fits, so CEH14's negative drainage coefficient
#   passed through silently - and it is the direct cause of the SSM scoring
#   worse than the linear model at that well. Earlier: BOOTSTRAP_SEED now
#   imported as config.SSM_BOOT_SEED (same value, own name). Earlier: 03_14 and 03_15
#   gain fit_start and fit_end, the first and last month entering each fit,
#   read off the residual index. The scenario viewer labels its basis toggle
#   with real dates rather than "recent 8 years", and the record-basis table
#   can quote spans that trace to a committed CSV. Records are not uniform:
#   whole-record fits start anywhere between 2005 and 2014, and the
#   comparison window reaches back past its nominal span wherever a well has
#   gaps, so a single typed date range would have been wrong for most wells.
#
# v1.9.1  # Hollingham (2026) — 2026-08-18. 03_14 and 03_15 now
#   use paths.py constants, since Script 19 reads them too.
#
# v1.9.0  # Hollingham (2026) — 2026-08-18. Adds the per-well
#   window sensitivity (03_15): every reference well fitted on both the full
#   record and the comparison window, the per-well counterpart of 03_14. The
#   window rows are re-fitted rather than copied from 03_master_data.csv and are
#   checked against it at run time, so the two cannot drift apart unnoticed.
#   Prerequisite for the scenario viewer's basis toggle, which switches the
#   per-well layer as well as the cluster layer (D-034).
#
# v1.8.0  # Hollingham (2026) — 2026-08-16. Adds the centroid
#   window sensitivity (03_14): every cluster centroid fitted on BOTH the full
#   record and the trailing comparison window, with standard errors, so Table 3
#   can print the two side by side instead of the report resting on one basis
#   while the atlas rests on another (D-034). Diagnostic only - the headline
#   mechanistic table is untouched. C4 is the cluster this exists for: its
#   drainage term is small enough that the shorter window cannot resolve it,
#   while its standard error is unremarkable.
#
# v1.7.0  # Hollingham (2026) — 2026-08-16. LCSC_DATA_LIMIT and the
#   per-well minimum-observations floor are imported from config.py instead of
#   being declared module-locally; both values are unchanged (100 and 30), and
#   MIN_OBS_PER_WELL is retained as a local alias so the four call sites are
#   untouched. The window comment attributed the per-well window to "Script 07's
#   LCSC analysis"; Script 07 performs no fit — the LCSC stats table is written
#   by Script 08. See D-016.
#
# v1.6.0  # Hollingham (2026) — 2026-08-16. Adds the centroid
#   composition sensitivity (03_13): each cluster centroid refitted from the
#   report8 §3.4.1 reference date and from its own stable-membership start,
#   against the published full-record fit. Diagnostic only — the headline
#   mechanistic table is unchanged. Supports the corrected §3.4.1 disclosure
#   (C4 moves ~20%, not "a few per cent").
#
# v1.5.0  # Hollingham (2026) — 2026-08-13
# v1.5.0 (2026-08-13): datum-regime diagnostic added (03_12). Two-panel figure:
#   (a) fitted drainage flux β₃·(D+h̄_prev) vs datum — rises through the
#   shallow mean-reversion regime, then plateaus in the Darcy regime;
#   (b) drainage share of modelled losses vs datum. Regime boundary computed
#   live from the sweep's own β₃ positivity/significance flags (no hardcoded
#   depth). Companion CSV 03_12_partition_vs_datum.csv traces every plotted
#   value. Supports the §3.7.2/§4.9 datum-regime justification of the 3.7 m
#   datum: the loss partition is insensitive to the exact datum once outside
#   the water-table fluctuation range. No change to any pre-existing output.
# v1.4.0 (2026-08-10): see CHANGELOG_delta_2026-08-10.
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
    hr, skipped, track,
)
del _sys, _os

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy import stats as scipy_stats

from utils.data_utils import normalize_well_name
from utils.cluster_series import in_cluster_level   # 1.34.0 (D-348)
from utils.paths import (
    make_all_dirs,
    INT_LOCATIONS, INT_CLIMATE, INT_WELLS_CLEAN, INT_WELL_ELEVATIONS,
    INT_CLUSTER_STATS,
    INT_MASTER_DATA, INT_REGIONAL_AVG, INT_CLUSTER_AVG_MAOD,
    INT_WELLS_CLEAN_MAOD,
    OUT_03_SIGNATURES, OUT_03_CLUSTER_SUMMARY, OUT_03_MECHANISTIC_TABLE,
    OUT_03_DATUM_CONFOUND, OUT_03_PARTITION_VS_DATUM, OUT_03_DATUM_REGIME_FIG,
    OUT_03_CENTROID_WINDOW_SENS, OUT_03_PER_WELL_WINDOW_SENS,
    OUT_03_MODEL_B_PERSISTENCE, OUT_03_UPSTAND_FRAME_SENS,
    OUT_03_DATUM_INVARIANCE, OUT_03_DATUM_ZERO, OUT_03_PER_WELL_RECESSION, OUT_48_PER_WELL, OUT_03_DATUM_AOD, OUT_03_DRY_FILL, OUT_03_WARREN,
    DIR_03,
    OUT_02_AMP_PER_WELL,
    DATA_DIR,
)
from utils.config import (
    FOREST_CIDS, R2_SPREAD_PCTL, MODEL_B_BETA3_MIN, FILM_WARREN_CLUSTERS, HINDCAST_SEED_MONTHS,
    SSM_BOOT_SEED,
    CLUSTER_LABELS, CLUSTER_COLOURS, CLUSTER_COLOURS_BW, DRAINAGE_DATUM,
    HEADLINE_LAG, BW_MODE, BW_LINESTYLES, CENTROID_COMPOSITION_REF_DATE,
    LCSC_DATA_LIMIT, SSM_MIN_OBS, RECORD_FIT_START,
    DATUM_SWEEP_MIN_M, DATUM_SWEEP_MAX_M, DATUM_SWEEP_STEP_M, DATUM_RAW_DEPTH_M,
    DATUM_AOD_SWEEP_MIN_M, DATUM_AOD_SWEEP_MAX_M, DATUM_AOD_SWEEP_STEP_M, DATUM_AOD_NONPOS_CHECK_M, LAKE_GAUGE_KEYS,
)
from utils.model_utils import (efold_from_beta3, half_life_from_beta3, fit_ssm, fit_ssm_intercept, assert_physical_signs,
                               build_ssm_frame, dry_bounds, donor_censored_fill)
from utils.render_utils import render_figure


# ==========================================================================
# CONFIGURATION
# ==========================================================================

# LCSC_DATA_LIMIT — the most-recent-months window for per-well fits and the
# per-well datum sweep — is imported from config.py (see its comment there for
# the window policy). Centroid fits deliberately pass window=None and use the
# full record, so the cluster-level coefficients are estimated over the longest
# available record; the per-well window keeps wells that joined the network at
# different dates comparable with each other. It is also the window Script 08
# benchmarks on and writes into 08_lcsc_model_stats.csv.

# Minimum observations required for a per-well SSM fit (first-differences).
# Sourced from config.SSM_MIN_OBS; the local alias is retained so the call sites
# below read unchanged. Passed through to fit_ssm() at each call site so a change
# in config propagates.
MIN_OBS_PER_WELL = SSM_MIN_OBS

# HEADLINE_LAG imported from config.py (currently 0 after bucketing fix).
# History: originally set to 1 to compensate for a bucketing convention that
# assigned readings to the wrong month. After fixing the bucketing in
# Script 01 (day ≤ 15 → previous month), lag-0 gives the correct physical
# pairing. It does not give identical coefficients: 42.4% of reading dates fall
# after the 15th, keep their bucket, and so pair with rainfall a month later
# than they did under lag-1 — which is the correction. Pre-fix and post-fix
# coefficients are not comparable. See utils/config.py HEADLINE_LAG.
# The lag diagnostic (03_04) tests lags 0–3 regardless of the headline value.

# Bootstrap configuration — well-level resampling within each cluster.
N_BOOTSTRAP = 1000
# Imported rather than typed: it equals CLUSTER_BOOT_SEED in value, which made
# it look like a re-typed constant to pipeline_lint. It is a different
# resampling, so it gets its own name in config rather than borrowing that one.
BOOTSTRAP_SEED = SSM_BOOT_SEED

# Lag diagnostic — fit the centroid SSM with rainfall at P(t-k) for k in LAGS.
LAGS = (0, 1, 2, 3)

# Upstand audit threshold. CEH2 (~71 cm) is deliberately tall-for-visibility
# in the forest understorey — listed but not a data-quality flag. NW2 (59 cm)
# and t41a (40 cm) are the other two cases above threshold.
UPSTAND_AUDIT_THRESHOLD = 0.30

# C1 Lake split-window diagnostic — separates the record at 2018-01-01.
# Rationale (from the amplitude analysis in Script 02): the Lake cluster
# shows a ~15% post-2018 amplitude enlargement in four of its seven wells
# even after climate normalisation. This diagnostic tests whether fitting a
# single beta set across the whole record averages over two regimes.
# Full context: chapter S.2 of the Methods Supplement (amplitude descriptors)
# and chapter S.3 (C1 split-window diagnostic).
C1_SPLIT_DATE = pd.Timestamp("2018-01-01")

# Block aggregation — one label per cluster under the current Option-A
# partition. Lake Edge (C1) and Eastern Block (C2 Dune) may be grouped in
# the final report if SSM results confirm they are closely related (as in
# the original analysis). For now they are reported separately so the
# evidence can be evaluated first.
BLOCK_MAP = {
    1: "Lake Edge",
    2: "Eastern Block",
    3: "Western Block",
    4: "Forest",
    5: "Coastal Forest",
}

# Amplitude heterogeneity — hard-coded fallback values from the brief.
# These are only used if Script 02's per-well amplitude output
# (OUT_02_AMP_PER_WELL) does not exist yet. When it does, the values
# are computed from the data.
_AMPLITUDE_FALLBACK = {
    1: (True,  0.85, 1.23),   # C1 Lake — post-2018 amplitude range
    2: (True,  0.78, 1.37),   # C2 Dune
    3: (True,  0.64, 1.27),   # C3 Western Residual
    4: (False, np.nan, np.nan),  # C4 Main Forest — tighter, no flag
    5: (False, np.nan, np.nan),  # C5 Coastal Forest — tighter, no flag
}


def load_amplitude_heterogeneity(cluster_ids: list[int],
                                  cluster_df: pd.DataFrame) -> dict:
    """
    Load per-cluster amplitude heterogeneity from Script 02's per-well
    amplitude output (OUT_02_AMP_PER_WELL) if available. Falls back to
    hard-coded values (defined as _AMPLITUDE_FALLBACK in this module)
    if the file does not exist.

    The amplitude file's 'cluster' column may use a different numbering
    scheme if it came from an older Script 02 run (pre-Option-A). To handle
    this safely, we join on normalised well name via cluster_df (which has the
    authoritative Option-A assignments) rather than trusting the amplitude
    file's cluster column.

    Schema (from 02_clustering.py amplitude descriptor block):
        well, cluster, n_months_pre, n_months_post,
        p90_p10_full, p90_p10_pre2018, p90_p10_post2018,
        p90_p10_pre2018_climnorm, p90_p10_post2018_climnorm,
        std_full, summer_min_post2018

    Returns {cluster_id: (heterogeneous_bool, amp_lo_m, amp_hi_m)}.
    """
    if not OUT_02_AMP_PER_WELL.exists():
        warn(f"{OUT_02_AMP_PER_WELL.name} not found \u2014 falling back to "
             "HARD-CODED amplitude values (_AMPLITUDE_FALLBACK). These are "
             "static values from the brief and may be stale relative to the "
             "current partition; the cluster amplitude-heterogeneity flags in "
             "this run are NOT data-derived. Run Script 02 first to compute "
             "them from the data.")
        return {cid: _AMPLITUDE_FALLBACK.get(cid, (False, np.nan, np.nan))
                for cid in cluster_ids}

    try:
        amp_df = pd.read_csv(OUT_02_AMP_PER_WELL)

        amp_col = "p90_p10_post2018"
        if amp_col not in amp_df.columns:
            print(f"    [WARNING] {OUT_02_AMP_PER_WELL.name} found but no "
                  f"'{amp_col}' column \u2014 using fallback values.")
            return {cid: _AMPLITUDE_FALLBACK.get(cid, (False, np.nan, np.nan))
                    for cid in cluster_ids}

        # Join on well name so we use Option-A cluster IDs from cluster_df,
        # not the possibly-stale IDs in the amplitude file.
        amp_df["_well_norm"] = amp_df["well"].apply(
            lambda w: normalize_well_name(str(w))
        )
        cdf = cluster_df[in_cluster_level(cluster_df)][["Match_ID", "Cluster"]].copy()   # D-348: cluster-level wells
        cdf["_well_norm"] = cdf["Match_ID"].apply(normalize_well_name)
        merged = amp_df.merge(cdf[["_well_norm", "Cluster"]],
                               on="_well_norm", how="left",
                               suffixes=("_amp", ""))

        result = {}
        for cid in cluster_ids:
            sub = merged[pd.to_numeric(merged["Cluster"],
                                        errors="coerce") == cid][amp_col]
            sub = sub.dropna()
            if len(sub) >= 2:
                lo, hi = float(sub.min()), float(sub.max())
                ratio = hi / lo if lo > 0 else np.inf
                result[cid] = (ratio > 1.5, lo, hi)
            else:
                result[cid] = (False, np.nan, np.nan)

        print(f"    Loaded amplitude heterogeneity from "
              f"{OUT_02_AMP_PER_WELL.name} ({len(merged)} wells matched).")
        return result

    except Exception as exc:
        warn(f"Could not read {OUT_02_AMP_PER_WELL.name}: {exc} \u2014 using fallback values.")
        return {cid: _AMPLITUDE_FALLBACK.get(cid, (False, np.nan, np.nan))
                for cid in cluster_ids}


# ==========================================================================
# CORE FIT — imported from utils.model_utils
# ==========================================================================
# fit_ssm() and assert_physical_signs() are imported from model_utils.
# model_utils is the single source of truth for the SSM specification.
# The functions were originally defined here and moved during modularisation.


# ==========================================================================
# CENTROID CONSTRUCTION — cluster averaging
# ==========================================================================

def build_upstand_lookup(elev_path) -> dict[str, float]:
    """Return {normalised_well_name: upstand_m} from the elevation file."""
    lookup = {}
    if not elev_path.exists():
        warn("Elevation file not found. Upstand audit skipped.")
        return lookup

    elev_df = pd.read_csv(elev_path)
    elev_df.columns = [c.strip() for c in elev_df.columns]
    if "Name_norm" in elev_df.columns and "Upstand_m" in elev_df.columns:
        for _, row in elev_df.iterrows():
            if pd.notna(row.get("Upstand_m")):
                lookup[str(row["Name_norm"])] = float(row["Upstand_m"])
    step(f"Upstand lookup loaded: {len(lookup)} wells.")
    return lookup


def upstand_audit(cluster_df: pd.DataFrame,
                  upstand_lookup: dict[str, float]) -> None:
    """
    Print any reference-network wells with upstand above the audit threshold,
    grouped by cluster. Diagnostic — does not filter or alter anything.
    """
    print(f"\n -> Upstand audit (threshold > {UPSTAND_AUDIT_THRESHOLD:.2f} m):")
    flagged = []
    for _, row in cluster_df.iterrows():
        norm = normalize_well_name(str(row["Match_ID"]))
        u = upstand_lookup.get(norm)
        if u is not None and u > UPSTAND_AUDIT_THRESHOLD:
            flagged.append((row["Cluster"], row["Match_ID"], u))

    if not flagged:
        print("    (no wells exceed threshold)")
        return

    flagged.sort(key=lambda t: (t[0], -t[2]))
    for cid, name, u in flagged:
        print(f"    C{cid}: {name:10s}  upstand = {u:.3f} m")


# ── Dry months (1.28.0, D-281) ────────────────────────────────────────────────
# A month a well was found dry is a level below a bound, not a missing value. Every per-well
# fit here passes the well's bounds (fit_ssm(..., dry_bound=)), which makes it the censored
# fit; a well never found dry fits exactly as before. The centroids average member levels,
# and a mean of levels cannot be censored, so each dry member-month is filled first with its
# expected level below the bound, centred on its nearest cluster-mate read that month
# (fill_dry_members).
_DRY: dict[str, pd.Series] = {}


def _db(name, shift: float = 0.0):
    """The dry-month bounds of the well whose series is `name`, or None if it was never dry.
    `shift` moves them with the series (the pipe-top frame subtracts the upstand)."""
    b = _DRY.get(str(name))
    if b is None or b.empty:
        return None
    return b - shift if shift else b


def fill_dry_members(cluster_df: pd.DataFrame, wells_clean: pd.DataFrame,
                     climate: pd.DataFrame, well_col_lookup: dict[str, str],
                     locs: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The level frame the centroids are built from: wells_clean with every dry month of a
    reference well replaced by its expected level below the bound (D-281). The centre is the
    nearest cluster-mate read that month, carried across by the straight line over the months
    both were read (Script 51's donor rule: DONOR_MIN_OVERLAP_MONTHS and DONOR_MIN_R); a
    month no qualifying mate was read in takes the well's own censored full-record fit.
    Returns (filled frame, audit rows)."""
    xy = locs.drop_duplicates("Match_ID").set_index("Match_ID")[["E", "N"]]
    clus = pd.to_numeric(cluster_df["Cluster"], errors="coerce")
    members = {}
    for w, c in zip(cluster_df["Match_ID"], clus):
        col = well_col_lookup.get(normalize_well_name(w))
        if col is not None and pd.notna(c):
            members[col] = int(c)

    def blank(col):
        h = pd.to_numeric(wells_clean[col], errors="coerce").copy()
        b = _db(col)
        if b is not None:
            h.loc[h.index.intersection(b.index)] = np.nan
        return h

    def dist(a, b):
        na, nb = normalize_well_name(a), normalize_well_name(b)
        if na not in xy.index or nb not in xy.index:
            return np.inf
        return float(np.hypot(*(xy.loc[na].values - xy.loc[nb].values)))

    filled = wells_clean.copy()
    audit = []
    for col, c in members.items():
        b = _db(col)
        if b is None:
            continue
        mates = sorted((m for m, k in members.items() if k == c and m != col), key=lambda m: dist(col, m))
        donors = [(m, blank(m)) for m in mates]
        own = fit_ssm(wells_clean[col], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None,
                      min_obs=MIN_OBS_PER_WELL, dry_bound=b)
        h_f, a = donor_censored_fill(wells_clean[col], b, donors, fit=own, climate=climate)
        filled[col] = h_f
        if len(a):
            a.insert(0, "Cluster", c)
            a.insert(0, "well", col)
            a["donor_distance_m"] = [dist(col, d) if d else np.nan for d in a["donor"]]
            audit.append(a)
    aud = pd.concat(audit, ignore_index=True) if audit else pd.DataFrame()
    if len(aud):
        aud["month"] = pd.to_datetime(aud["month"]).dt.strftime("%Y-%m")
    return filled, aud


def build_cluster_centroids(cluster_df: pd.DataFrame,
                            wells_clean: pd.DataFrame,
                            well_col_lookup: dict[str, str]
                            ) -> dict[int, pd.Series]:
    """
    For each cluster, build the mean hydrograph.

    01_wells_clean.csv carries the master's `depth from surface` values
    (level = upstand - dip) and is already referenced to the ground surface,
    so cluster members share a common datum with no correction applied
    (GEOMETRY_ARCHITECTURE_SPEC.md §3).

    Note: the headline SSM is fitted WITHOUT an intercept, so a constant
    offset in h_disp_prev does not cancel — it redistributes across beta_1,
    beta_2 and beta_3. Datum and upstand conventions are not inert.

    Returns {cluster_id: pd.Series of monthly cluster-mean h}.
    """
    centroids: dict[int, pd.Series] = {}
    for cid in sorted(pd.to_numeric(cluster_df["Cluster"],
                                     errors="coerce").dropna().astype(int).unique()):
        c_wells = cluster_df[
            pd.to_numeric(cluster_df["Cluster"], errors="coerce") == cid
        ]["Match_ID"].astype(str).values

        available = [
            well_col_lookup.get(normalize_well_name(w))
            for w in c_wells
            if well_col_lookup.get(normalize_well_name(w)) is not None
        ]
        if not available:
            continue

        centroids[cid] = wells_clean[available].mean(axis=1)

    return centroids


def _fit_b(h_series, climate, *, start, **kw):
    """The headline fit (1.31.0, D-332): Model B, fit_ssm(intercept=True), beta_3 bounded below at
    MODEL_B_BETA3_MIN inside model_utils. Same arguments as the Model A call it replaces.
    1.32.0: with_corr on by default, so the alpha-beta_3 correlation reaches _b_extra.
    1.35.0 (D-349 (1)): `start` is required, as it is in fit_ssm; every caller here passes RECORD_FIT_START."""
    kw.setdefault("with_corr", True)
    return fit_ssm(h_series, climate, start=start, intercept=True, **kw)


def _b_extra(fit) -> dict:
    """Model B's own columns (1.31.0): alpha, its p-value, the implied drainage base
    DRAINAGE_DATUM - alpha/beta_3 (metres below ground; Model B is Model A at that datum, so a
    consumer that uses beta_3 with a datum passes this in its place) and the bound flag."""
    if fit is None:
        return {"alpha": np.nan, "pvalue_alpha": np.nan, "se_alpha": np.nan, "corr_alpha_beta_3": np.nan,
                "implied_datum_m": np.nan, "beta_3_bound_binds": np.nan}
    b3, a = fit["beta_3_drainage"], fit.get("alpha", np.nan)
    # 1.32.0 (Martin 2026-11-13): se_alpha and the alpha-beta_3 correlation of the fit, so a consumer that
    # propagates error through alpha and beta_3 together (Script 26's EWI) can carry their covariance
    # (cov = corr * se_alpha * se_beta_3). NaN where beta_3 sits at the bound (it is then not estimated).
    return {"alpha": a, "pvalue_alpha": fit.get("pvalue_alpha", np.nan),
            "se_alpha": fit.get("se_alpha", np.nan),
            "corr_alpha_beta_3": fit.get("corr_alpha_beta_3", np.nan),
            "implied_datum_m": (DRAINAGE_DATUM - a / b3) if (np.isfinite(b3) and b3 > 0) else np.nan,
            "beta_3_bound_binds": bool(fit.get("beta_3_bound_binds", False))}


def _a_cols(fit_a, r2_key: str = "R2", lcsc_key: str | None = "LCSC_percent") -> dict:
    """Model A beside Model B (1.31.0, D-332): the same coefficients suffixed _model_a."""
    g = (lambda k: fit_a[k] if (fit_a is not None and k in fit_a) else np.nan)
    out = {"beta_1_recharge_model_a": g("beta_1_recharge"),
           "beta_2_atmospheric_draw_model_a": g("beta_2_atmospheric_draw"),
           "beta_3_drainage_model_a": g("beta_3_drainage"),
           "se_beta_3_model_a": g("se_beta_3"),
           "pvalue_beta_1_model_a": g("pvalue_beta_1"),
           "pvalue_beta_2_model_a": g("pvalue_beta_2"),
           "pvalue_beta_3_model_a": g("pvalue_beta_3"),
           f"{r2_key}_model_a": g("R2")}
    if lcsc_key:
        b1 = g("beta_1_recharge")
        out[f"{lcsc_key}_model_a"] = (100.0 / b1) if (np.isfinite(b1) and b1 > 0) else np.nan
    return out


def _fit_span(fit: dict) -> tuple[str, str]:
    """
    First and last month actually entering a fit, as YYYY-MM.

    Read off the residual index rather than recomputed from the window
    argument, so the span cannot disagree with what was fitted: gaps mean the
    trailing-N-observation window reaches further back at some wells than at
    others, and only the frame knows how far. Consumed by the scenario viewer,
    which dates its basis toggle from these columns instead of carrying dates
    of its own.
    """
    idx = fit["resid"].index
    return idx.min().strftime("%Y-%m"), idx.max().strftime("%Y-%m")


def per_well_window_sensitivity(master_df: pd.DataFrame,
                                wells_clean: pd.DataFrame,
                                well_col_lookup: dict[str, str],
                                climate: pd.DataFrame) -> pd.DataFrame:
    """
    Every reference well fitted on BOTH bases (D-034), the per-well counterpart
    of centroid_window_sensitivity().

    03_master_data.csv is the comparison-window store: n = 100 at every well, so
    wells are comparable with each other, which is what the coefficient atlas and
    the SSM-vs-TLM benchmark need. Nothing emitted the same wells on their full
    records, so the per-well side of the window question — 60 of 66 wells with a
    significant positive beta_3 on the window against 64 of 66 on full records —
    could only ever be quoted from a session probe. It is a committed output now.

    Two consumers. The scenario viewer switches basis for the per-well layer as
    well as the cluster layer, and a toggle that moved one and not the other
    would be a mix rather than a choice. And the coefficient-atlas sensitivity —
    what the maps look like on the full record — becomes producible without
    re-cutting the published store.

    The window basis here is re-fitted rather than read from master_df, so this
    output stands alone and any divergence between the two is visible rather
    than assumed. They should agree exactly.
    """
    rows = []
    for _, r in master_df.iterrows():
        well_name = r["Name_Original"]
        target_col = well_col_lookup.get(normalize_well_name(well_name))
        if target_col is None:
            continue
        h_series = wells_clean[target_col]
        for basis, window in (("full_record", None),
                              ("comparison_window", LCSC_DATA_LIMIT)):
            fit = _fit_b(h_series, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=window,
                         min_obs=MIN_OBS_PER_WELL, dry_bound=_db(target_col))
            if fit is None:
                continue
            fit_a = fit_ssm(h_series, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=window,
                            min_obs=MIN_OBS_PER_WELL, dry_bound=_db(target_col))
            fit_start, fit_end = _fit_span(fit)
            rows.append({
                "Name_Original": well_name,
                "Cluster": r.get("Cluster"),
                "basis": basis,
                "window_months": ("" if window is None else window),
                "n": fit["n"],
                "fit_start": fit_start,
                "fit_end": fit_end,
                "beta_1_recharge": fit["beta_1_recharge"],
                "pvalue_beta_1": fit["pvalue_beta_1"],
                "beta_2_atmospheric_draw": fit["beta_2_atmospheric_draw"],
                "pvalue_beta_2": fit["pvalue_beta_2"],
                "beta_3_drainage": fit["beta_3_drainage"],
                "se_beta_3": fit["se_beta_3"],
                "pvalue_beta_3": fit["pvalue_beta_3"],
                "R2": fit["R2"],
                "LCSC_percent": 100.0 / fit["beta_1_recharge"],
                "beta_3_significant_positive": bool(
                    fit["beta_3_drainage"] > 0 and fit["pvalue_beta_3"] < 0.05),
                **_b_extra(fit), **_a_cols(fit_a),
                # 1.37.0 (P4, changelog 2026-12-28a): which path the fitter took. "censored_ml_ghk" where a month the
                # well was found dry (model_utils.CENSORED_STATES) falls inside the window and the fit is the censored
                # maximum likelihood; "ols" otherwise. Read from the fit itself, never re-derived from the dry rule.
                "fit_method": fit.get("method", "ols"), "n_censored": int(fit.get("n_censored", 0) or 0),
                "fit_method_model_a": (fit_a.get("method", "ols") if fit_a else ""),
                "n_censored_model_a": (int(fit_a.get("n_censored", 0) or 0) if fit_a else 0),
            })
    return pd.DataFrame(rows)


def _censored_fit_report_numbers(rpt, pw_df: pd.DataFrame) -> None:
    """1.37.0 (P4, changelog 2026-12-28a; Gemini m4 on PaperM_JoH v1_13: "State how many reference wells, and which
    fits, actually triggered censoring"). Per basis of 03_15 (the comparison window and the full record) and per form,
    the number of reference wells whose fit took the censored maximum-likelihood path (fit_method), the wells named,
    and the dry months entered as bounds. RULE: a well counts when its own fit reports method "censored_ml_ghk",
    i.e. at least one month in CENSORED_STATES lies inside the window the fit used; a one-month dry spell is filled by
    Script 01 (D-387) and is no longer a bound. The split tests are not censored (Script 48; D-281 tier 2), so they
    are not counted here; Script 48's modelab_nsecens_n_wells_dry_train_* count wells with a dry month on a split's
    training side, a different window."""
    if pw_df is None or pw_df.empty or "fit_method" not in pw_df.columns:
        return
    for basis in ("comparison_window", "full_record"):
        g = pw_df[pw_df["basis"] == basis]
        for form, mcol, ncol in (("B", "fit_method", "n_censored"), ("A", "fit_method_model_a", "n_censored_model_a")):
            ml = g[g[mcol] == "censored_ml_ghk"]
            rpt.add(f"fit_ml_n_wells_{basis}_{form}", len(ml), unit="count",
                    note=f"reference wells (of {len(g)}) whose {basis.replace('_', ' ')} Model {form} fit is the censored "
                         f"maximum likelihood (a dry month inside the window): {', '.join(ml['Name_Original'].astype(str)) or 'none'}")
            rpt.add(f"fit_ml_n_censored_months_{basis}_{form}", int(pd.to_numeric(ml[ncol], errors="coerce").sum()),
                    unit="months", note=f"dry months entered as bounds in those fits ({basis}, Model {form})")
        rpt.add(f"fit_ml_n_wells_fitted_{basis}", len(g), unit="count", note=f"reference wells fitted on the {basis.replace('_', ' ')}")


def centroid_window_sensitivity(centroids: dict[int, pd.Series],
                                climate: pd.DataFrame) -> pd.DataFrame:
    """
    Each cluster centroid fitted on BOTH bases, side by side (D-034).

    The headline table is the full-record fit: the centroid is where a
    coefficient is identified, and identification wants every month available.
    The per-well layer, the coefficient atlas and the SSM-vs-TLM benchmark use
    the trailing LCSC_DATA_LIMIT window, because those compare wells with each
    other and an equal record is what makes them comparable.

    Two bases is a defensible design, but only if it is visible. This emits both
    so Table 3 can print them side by side rather than the report asserting one
    and quietly resting on the other.

    The contrast is not uniform, and C4 is the reason this output exists: its
    drainage term is small — two to five times smaller than any other cluster —
    so the shorter window cannot resolve it from zero, while its standard error
    is unremarkable. That is an effect-size result, not a data-quality one, and
    the columns below carry the standard errors so a reader can see which it is.

    Nothing here revises anything. OUT_03_MECHANISTIC_TABLE remains the headline.
    """
    rows = []
    for cid in sorted(centroids):
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        for basis, window in (("full_record", None),
                              ("comparison_window", LCSC_DATA_LIMIT)):
            fit = _fit_b(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=window)
            if fit is None:
                warn(f"  {label}: no fit on the {basis} basis")
                continue
            fit_a = fit_ssm(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=window)
            fit_start, fit_end = _fit_span(fit)
            rows.append({
                "Cluster": cid,
                "Cluster_Label": label,
                "basis": basis,
                "window_months": ("" if window is None else window),
                "n": fit["n"],
                "fit_start": fit_start,
                "fit_end": fit_end,
                "beta_1_recharge": fit["beta_1_recharge"],
                "pvalue_beta_1": fit["pvalue_beta_1"],
                "beta_2_atmospheric_draw": fit["beta_2_atmospheric_draw"],
                "pvalue_beta_2": fit["pvalue_beta_2"],
                "beta_3_drainage": fit["beta_3_drainage"],
                "se_beta_3": fit["se_beta_3"],
                "pvalue_beta_3": fit["pvalue_beta_3"],
                "R2": fit["R2"],
                "LCSC_percent": 100.0 / fit["beta_1_recharge"],
                **_b_extra(fit), **_a_cols(fit_a),
            })
    df = pd.DataFrame(rows)

    # Paired contrast per cluster, so the table can be read without arithmetic.
    if not df.empty:
        wide = df.pivot(index="Cluster", columns="basis", values="beta_3_drainage")
        df["beta_3_pct_vs_full_record"] = df.apply(
            lambda r: np.nan if r["basis"] == "full_record"
            else 100.0 * (r["beta_3_drainage"] - wide.loc[r["Cluster"], "full_record"])
            / wide.loc[r["Cluster"], "full_record"], axis=1)
    return df


def centroid_composition_sensitivity(cluster_df: pd.DataFrame,
                                      wells_clean: pd.DataFrame,
                                      well_col_lookup: dict[str, str],
                                      centroids: dict[int, pd.Series],
                                      climate: pd.DataFrame) -> pd.DataFrame:
    """
    Sensitivity of each centroid fit to growing cluster membership.

    Monitoring points came online between 2005 and 2014, so in the early years a
    cluster mean is formed from a growing subset of its members rather than the
    full complement. A member joining shifts the mean by its level offset, which
    enters the SSM as spurious Δh. This quantifies that effect; it does NOT
    revise anything. The headline table (OUT_03_MECHANISTIC_TABLE) is the
    canonical source and is written before this runs.

    Three bases per cluster:
      published — the full record, reproducing centroid_headline_fits exactly
      ref_date  — from CENTROID_COMPOSITION_REF_DATE, the date the report's
                  §3.4.1 stable-membership check cites
      stable    — from the cluster's own stable-membership start, the latest
                  first-observation date across its members (the stricter,
                  derived version of the same check)

    The centroid is a row-wise mean, so restricting rows on the prebuilt
    centroid series is identical to restricting the member frame and
    re-averaging — the prebuilt series is used so construction cannot drift
    from build_cluster_centroids.

    Returns a long DataFrame, one row per cluster × basis.
    """
    ref_start = pd.Timestamp(CENTROID_COMPOSITION_REF_DATE)
    rows = []

    for cid in sorted(centroids):
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        c_wells = cluster_df[
            pd.to_numeric(cluster_df["Cluster"], errors="coerce") == cid
        ]["Match_ID"].astype(str).values
        available = [
            well_col_lookup.get(normalize_well_name(w))
            for w in c_wells
            if well_col_lookup.get(normalize_well_name(w)) is not None
        ]
        if not available:
            continue

        # Stable-membership start: the cluster is composition-complete only
        # once its last member has come online.
        stable_start = max(
            pd.to_datetime(wells_clean[col].dropna().index.min())
            for col in available
        )

        series = centroids[cid]
        bases = [
            ("published", None),
            ("ref_date", ref_start),
            ("stable", stable_start),
        ]

        published_b3 = np.nan
        for basis, start in bases:
            s = series if start is None else series[series.index >= start]
            fit = _fit_b(s, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
            if fit is None:
                continue
            b3 = fit["beta_3_drainage"]
            if basis == "published":
                published_b3 = b3
            rows.append({
                "Cluster": cid,
                "Cluster_Label": label,
                "basis": basis,
                "start_date": ("" if start is None
                               else pd.Timestamp(start).strftime("%Y-%m")),
                "n_members": len(available),
                "n": fit["n"],
                "beta_1_recharge": fit["beta_1_recharge"],
                "beta_2_atmospheric_draw": fit["beta_2_atmospheric_draw"],
                "beta_3_drainage": b3,
                "pvalue_beta_3": fit["pvalue_beta_3"],
                "R2": fit["R2"],
                "beta_3_delta_vs_published": (
                    np.nan if basis == "published" else b3 - published_b3),
                "beta_3_pct_delta_vs_published": (
                    np.nan if basis == "published"
                    else 100.0 * (b3 - published_b3) / published_b3),
            })

    return pd.DataFrame(rows)


# ==========================================================================
# PER-WELL FIT LOOP (unchanged convention from the old pipeline, but using
# the shared fit_ssm function for consistency with the centroid fit)
# ==========================================================================

def per_well_fits(cluster_df: pd.DataFrame,
                  locs_clean: pd.DataFrame,
                  wells_clean: pd.DataFrame,
                  climate: pd.DataFrame,
                  well_col_lookup: dict[str, str]) -> pd.DataFrame:
    """
    Fit the SSM to every reference well individually.

    Each well's series is used as read; it is already ground-referenced, so
    the DRAINAGE_DATUM displacement is relative to the ground surface for
    every well. This is required for physical consistency of the β₃
    coefficient under the displacement formulation.

    Produces the per-well master table (INT_MASTER_DATA). Per-well LCSC uses
    the regression beta_1 when beta_1 > 0; otherwise LCSC is NaN.
    """
    # Ensure Match_ID is normalised for the merge.
    cluster_df = cluster_df.copy()
    cluster_df["Match_ID"] = cluster_df["Match_ID"].apply(normalize_well_name)

    if "Name_Original" not in cluster_df.columns:
        cluster_df = cluster_df.merge(
            locs_clean[["Match_ID", "Name"]], on="Match_ID", how="left"
        )
        cluster_df = cluster_df.rename(columns={"Name": "Name_Original"})

    map_data = pd.merge(cluster_df, locs_clean, on="Match_ID", how="inner")

    results = []
    for _, row in map_data.iterrows():
        well_name = row["Name_Original"]
        target_col = well_col_lookup.get(normalize_well_name(well_name))
        if target_col is None:
            continue

        h_series = wells_clean[target_col]

        # 1.31.0 (D-332): the headline is Model B; Model A beside it as *_model_a columns.
        fit = _fit_b(h_series, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG,
                     window=LCSC_DATA_LIMIT,
                     min_obs=MIN_OBS_PER_WELL, dry_bound=_db(target_col))
        fit_a = fit_ssm(h_series, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG,
                        window=LCSC_DATA_LIMIT,
                        min_obs=MIN_OBS_PER_WELL, dry_bound=_db(target_col))

        # Empirical LCSC — ratio of rainfall to water-table rise during
        # unambiguous recharge events. Kept for cross-comparison with the
        # regression LCSC; uses the full available record for each well.
        # Differenced BEFORE incomplete months are dropped, on the joined monthly
        # calendar, so a change across a gap is NaN and drops, never read as
        # one month (D-195; it used to dropna() first and diff the survivors).
        df_emp = pd.DataFrame({
            "h":  pd.to_numeric(wells_clean[target_col], errors="coerce"),
            "P":  pd.to_numeric(climate["P_m"], errors="coerce"),
        }).sort_index()
        df_emp["Delta_h"] = df_emp["h"].diff()
        df_emp = df_emp.dropna()
        if len(df_emp) > LCSC_DATA_LIMIT:
            df_emp = df_emp.iloc[-LCSC_DATA_LIMIT:]

        lcsc_empirical = np.nan
        recharge_events = df_emp[df_emp["Delta_h"] > 0.02].copy()
        if len(recharge_events) > 10:
            recharge_events["LCSC_raw"] = (
                recharge_events["P"] / recharge_events["Delta_h"]
            )
            valid = recharge_events[
                (recharge_events["LCSC_raw"] > 0.05) &
                (recharge_events["LCSC_raw"] <= 1.0)
            ]
            if len(valid) > 0:
                lcsc_empirical = float(valid["LCSC_raw"].mean() * 100)

        if fit is not None:
            lcsc_reg = (100.0 / fit["beta_1_recharge"]) if fit["beta_1_recharge"] > 0 else np.nan
            results.append({
                "Name_Original":           target_col,
                "Cluster":                 row["Cluster"],
                "Easting":                 row["E"],
                "Northing":                row["N"],
                "LCSC_Empirical_Percent":  lcsc_empirical,
                "LCSC_Regression_Percent": lcsc_reg,
                "beta_1_recharge":         fit["beta_1_recharge"],
                "beta_2_atmospheric_draw": fit["beta_2_atmospheric_draw"],
                "beta_3_drainage":         fit["beta_3_drainage"],
                "pvalue_beta_1":           fit["pvalue_beta_1"],
                "pvalue_beta_2":           fit["pvalue_beta_2"],
                "pvalue_beta_3":           fit["pvalue_beta_3"],
                "Model_R2":                fit["R2"],
                "n":                       fit["n"],
                **_b_extra(fit),
                **_a_cols(fit_a, r2_key="Model_R2", lcsc_key="LCSC_Regression_Percent"),
            })
        else:
            results.append({
                "Name_Original":           target_col,
                "Cluster":                 row["Cluster"],
                "Easting":                 row["E"],
                "Northing":                row["N"],
                "LCSC_Empirical_Percent":  lcsc_empirical,
                "LCSC_Regression_Percent": np.nan,
                "beta_1_recharge":         np.nan,
                "beta_2_atmospheric_draw": np.nan,
                "beta_3_drainage":         np.nan,
                "pvalue_beta_1":           np.nan,
                "pvalue_beta_2":           np.nan,
                "pvalue_beta_3":           np.nan,
                "Model_R2":                np.nan,
                "n":                       0,
                **_b_extra(None),
                **_a_cols(fit_a, r2_key="Model_R2", lcsc_key="LCSC_Regression_Percent"),
            })

    return pd.DataFrame(results)


# ==========================================================================
# CENTROID FITS — HEADLINE + DIAGNOSTICS
# ==========================================================================

def centroid_headline_fits(centroids: dict[int, pd.Series],
                            climate: pd.DataFrame
                            ) -> tuple[pd.DataFrame, list[str], list[str]]:
    """
    Headline centroid SSM fit (displacement formulation), per cluster.

    Returns:
        mech_df    — long-form table of coefficients, p-values, R², n
                     with labels from config.CLUSTER_LABELS
        violations — list of hard sign-violation messages (β₁, β₂)
        warnings   — list of soft sign-warning messages (β₃)
    """
    rows = []
    violations = []
    warnings = []
    for cid in sorted(centroids):
        fit = _fit_b(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)   # 1.31.0: Model B
        fit_a = fit_ssm(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
        label = CLUSTER_LABELS.get(cid, f"C{cid}")

        if fit is None:
            rows.append({
                "Cluster": cid, "Cluster_Label": label,
                "beta_1_recharge": np.nan, "pvalue_beta_1": np.nan,
                "beta_2_atmospheric_draw": np.nan, "pvalue_beta_2": np.nan,
                "beta_3_drainage": np.nan, "pvalue_beta_3": np.nan,
                "R2": np.nan, "n": 0,
                "LCSC_percent": np.nan,
                "drainage_datum_m": DRAINAGE_DATUM,
                **_b_extra(None), **_a_cols(fit_a),
            })
            continue

        lcsc = (100.0 / fit["beta_1_recharge"]) if fit["beta_1_recharge"] > 0 else np.nan
        rows.append({
            "Cluster":       cid,
            "Cluster_Label": label,
            "beta_1_recharge":        fit["beta_1_recharge"],
            "pvalue_beta_1": fit["pvalue_beta_1"],
            "beta_2_atmospheric_draw":        fit["beta_2_atmospheric_draw"],
            "pvalue_beta_2": fit["pvalue_beta_2"],
            "beta_3_drainage":        fit["beta_3_drainage"],
            "pvalue_beta_3": fit["pvalue_beta_3"],
            "R2":            fit["R2"],
            "n":             fit["n"],
            "LCSC_percent":  lcsc,
            "drainage_datum_m": DRAINAGE_DATUM,
            **_b_extra(fit), **_a_cols(fit_a),
        })
        hard, soft = assert_physical_signs(fit, f"C{cid} {label}")
        violations.extend(hard)
        warnings.extend(soft)

    return pd.DataFrame(rows), violations, warnings


def _persistence_row(fit_a, fit_b) -> dict:
    """The A/B comparison columns for one series. NA where a coefficient is
    non-positive (a half-life of a non-decaying term is undefined) — the
    CEH13/CEH14 rule: keep the row, never guess."""
    def _hl(b3):
        return float(half_life_from_beta3(b3)) if b3 is not None else np.nan
    def _ef(b3):
        return float(efold_from_beta3(b3)) if b3 is not None else np.nan
    b3a = fit_a["beta_3_drainage"] if fit_a else np.nan
    b3b = fit_b["beta_3_drainage"] if fit_b else np.nan
    row = {
        "beta_3_A": b3a, "pvalue_beta_3_A": fit_a["pvalue_beta_3"] if fit_a else np.nan,
        "t_half_A_months": _hl(b3a), "R2_A": fit_a["R2"] if fit_a else np.nan,
        "alpha_B": fit_b["alpha"] if fit_b else np.nan,
        "pvalue_alpha_B": fit_b["pvalue_alpha"] if fit_b else np.nan,
        "beta_1_B": fit_b["beta_1_recharge"] if fit_b else np.nan,
        "beta_2_B": fit_b["beta_2_atmospheric_draw"] if fit_b else np.nan,
        "beta_3_B": b3b, "pvalue_beta_3_B": fit_b["pvalue_beta_3"] if fit_b else np.nan,
        "t_efold_B_months": _ef(b3b), "t_half_B_months": _hl(b3b),
        "R2_B": fit_b["R2"] if fit_b else np.nan,
        "drainage_datum_m": DRAINAGE_DATUM,
    }
    row["ratio_t_half_A_over_B"] = (row["t_half_A_months"] / row["t_half_B_months"]
                                    if np.isfinite(row["t_half_A_months"]) and np.isfinite(row["t_half_B_months"])
                                    else np.nan)
    notes = []
    if fit_a is None:
        notes.append("Model A fit unavailable")
    elif not (np.isfinite(b3a) and b3a > 0):
        notes.append("Model A beta_3 <= 0: t_half_A undefined")
    if fit_b is None:
        notes.append("Model B fit unavailable")
    elif not (np.isfinite(b3b) and b3b > 0):
        notes.append("Model B beta_3 <= 0: persistence undefined")
    row["note"] = "; ".join(notes)
    return row


def model_b_persistence(centroids: dict[int, pd.Series],
                        master_df: pd.DataFrame,
                        wells_clean: pd.DataFrame,
                        well_col_lookup: dict[str, str],
                        climate: pd.DataFrame) -> pd.DataFrame:
    """
    Datum-free persistence beside the datum-carried one (D-109; R3 route a).

    Model A (no intercept, the published form) carries the datum in beta_3, so
    t½ = -ln2/ln(1 - beta_3) is the recession constant of the drainage term AT the
    datum. Model B frees the intercept, which absorbs the datum shift, and its
    beta_3 is datum-invariant: -ln2/ln(1 - beta_3_B) is the persistence of a fluctuation
    about the mean, which is what "how long a spring anomaly lasts" asks. Both
    are fitted here on the SAME series and the SAME basis as the committed
    Model A fits - centroids on the full record (RB-03), wells on the
    comparison window (RB-04) - so the A columns reproduce 03_03 / 03_master_data
    exactly and the only difference between A and B in a row is the intercept.
    """
    rows = []
    for cid in sorted(centroids):
        fit_a = fit_ssm(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
        fit_b = fit_ssm_intercept(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
        span = _fit_span(fit_a) if fit_a else ("", "")
        rows.append({"level": "centroid", "Cluster": cid,
                     "Cluster_Label": CLUSTER_LABELS.get(cid, f"C{cid}"), "well": "",
                     "fit_basis": "full_record", "n": fit_a["n"] if fit_a else 0,
                     "fit_start": span[0], "fit_end": span[1], **_persistence_row(fit_a, fit_b)})
    for _, r in master_df.iterrows():
        target_col = well_col_lookup.get(normalize_well_name(r["Name_Original"]))
        if target_col is None:
            continue
        h_series = wells_clean[target_col]
        fit_a = fit_ssm(h_series, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT,
                        min_obs=MIN_OBS_PER_WELL, dry_bound=_db(target_col))
        fit_b = fit_ssm_intercept(h_series, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT,
                                  min_obs=MIN_OBS_PER_WELL, dry_bound=_db(target_col))
        span = _fit_span(fit_a) if fit_a else ("", "")
        cid = r.get("Cluster")
        try:
            cid_i = int(cid)
        except (TypeError, ValueError):
            cid_i = cid
        rows.append({"level": "well", "Cluster": cid_i,
                     "Cluster_Label": CLUSTER_LABELS.get(cid_i, f"C{cid_i}"),
                     "well": r["Name_Original"], "fit_basis": "comparison_window",
                     "n": fit_a["n"] if fit_a else 0,
                     "fit_start": span[0], "fit_end": span[1], **_persistence_row(fit_a, fit_b)})
    return pd.DataFrame(rows)


def lag_diagnostic(centroids: dict[int, pd.Series],
                   climate: pd.DataFrame) -> pd.DataFrame:
    """
    Fit the centroid SSM at rainfall lags 0, 1, 2, 3 months, per cluster.

    Addresses the question "does the centroid water-level series respond to
    this month's or last month's rainfall?" — relevant because forest wells
    may show lagged recharge, and because the prior (pre-rebuild) lag finding
    may have been an artefact of the Script 01 bucketing bug.

    Read this table alongside the bootstrap CIs: a lag-1 fit with a much
    higher R^2 than lag-0, and physically-coherent sign, is evidence the
    headline model should use that lag instead.
    """
    rows = []
    for cid in sorted(centroids):
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        for lag in LAGS:
            fit = _fit_b(centroids[cid], climate, start=RECORD_FIT_START, lag=lag, window=None)
            if fit is None:
                rows.append({
                    "Cluster": cid, "Cluster_Label": label, "Lag_months": lag,
                    "beta_1_recharge": np.nan, "pvalue_beta_1": np.nan,
                    "beta_2_atmospheric_draw": np.nan, "pvalue_beta_2": np.nan,
                    "beta_3_drainage": np.nan, "pvalue_beta_3": np.nan,
                    "R2": np.nan, "n": 0,
                    "beta_1_physically_coherent": np.nan,
                    "beta_2_physically_coherent": np.nan,
                })
                continue
            rows.append({
                "Cluster":       cid,
                "Cluster_Label": label,
                "Lag_months":    lag,
                "beta_1_recharge":        fit["beta_1_recharge"],
                "pvalue_beta_1": fit["pvalue_beta_1"],
                "beta_2_atmospheric_draw":        fit["beta_2_atmospheric_draw"],
                "pvalue_beta_2": fit["pvalue_beta_2"],
                "beta_3_drainage":        fit["beta_3_drainage"],
                "pvalue_beta_3": fit["pvalue_beta_3"],
                "R2":            fit["R2"],
                "n":             fit["n"],
                "beta_1_physically_coherent": fit["beta_1_recharge"] > 0,
                "beta_2_physically_coherent": fit["beta_2_atmospheric_draw"] > 0,
            })

    return pd.DataFrame(rows)


def bootstrap_centroid_fits(cluster_df: pd.DataFrame,
                             wells_clean: pd.DataFrame,
                             climate: pd.DataFrame,
                             well_col_lookup: dict[str, str],
                             n_boot: int = N_BOOTSTRAP,
                             seed: int = BOOTSTRAP_SEED) -> pd.DataFrame:
    """
    Bootstrap the centroid SSM fit per cluster by resampling member wells
    with replacement. For each bootstrap replicate:
        - draw n_cluster wells from the cluster with replacement,
        - build the centroid hydrograph over the resample,
        - refit the SSM at lag 0.

    Reports median and (2.5%, 97.5%) percentile CI per cluster for beta_1,
    beta_2, beta_3, R^2, and LCSC_percent. Phase 1 validation diagnostic.
    """
    rng = np.random.default_rng(seed)
    rows = []

    for cid in sorted(pd.to_numeric(cluster_df["Cluster"],
                                     errors="coerce").dropna().astype(int).unique()):
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        c_wells_raw = cluster_df[
            pd.to_numeric(cluster_df["Cluster"], errors="coerce") == cid
        ]["Match_ID"].astype(str).values

        # Resolve to actual wells_clean columns up front; skip members not present.
        resolved = [
            well_col_lookup.get(normalize_well_name(w))
            for w in c_wells_raw
            if well_col_lookup.get(normalize_well_name(w)) is not None
        ]
        if len(resolved) < 2:
            continue

        beta_1s, beta_2s, beta_3s, r2s, lcscs = [], [], [], [], []
        n_success = 0
        for _ in track(range(n_boot), f"{label} bootstrap"):
            idx = rng.integers(0, len(resolved), size=len(resolved))
            sampled = [resolved[i] for i in idx]

            cols = {}
            for i, col in enumerate(sampled):
                cols[f"{col}__{i}"] = wells_clean[col]  # dedup with replacement
            centroid = pd.DataFrame(cols).mean(axis=1)

            fit = _fit_b(centroid, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
            if fit is None:
                continue
            beta_1s.append(fit["beta_1_recharge"])
            beta_2s.append(fit["beta_2_atmospheric_draw"])
            beta_3s.append(fit["beta_3_drainage"])
            r2s.append(fit["R2"])
            lcsc = (100.0 / fit["beta_1_recharge"]) if fit["beta_1_recharge"] > 0 else np.nan
            lcscs.append(lcsc)
            n_success += 1

        def pct(arr, q):
            a = np.asarray([x for x in arr if np.isfinite(x)])
            return float(np.percentile(a, q)) if len(a) else np.nan

        rows.append({
            "Cluster": cid, "Cluster_Label": label,
            "n_wells": len(resolved),
            "n_boot_success": n_success,
            "beta_1_median":  float(np.median(beta_1s)) if beta_1s else np.nan,
            "beta_1_lo":      pct(beta_1s, 2.5),
            "beta_1_hi":      pct(beta_1s, 97.5),
            "beta_2_median":  float(np.median(beta_2s)) if beta_2s else np.nan,
            "beta_2_lo":      pct(beta_2s, 2.5),
            "beta_2_hi":      pct(beta_2s, 97.5),
            "beta_3_median":  float(np.median(beta_3s)) if beta_3s else np.nan,
            "beta_3_lo":      pct(beta_3s, 2.5),
            "beta_3_hi":      pct(beta_3s, 97.5),
            "R2_median":      float(np.median(r2s)) if r2s else np.nan,
            "LCSC_median":    float(np.nanmedian(lcscs)) if lcscs else np.nan,
            "LCSC_lo":        pct(lcscs, 2.5),
            "LCSC_hi":        pct(lcscs, 97.5),
            "beta_1_frac_positive": (
                float(np.mean(np.asarray(beta_1s) > 0)) if beta_1s else np.nan
            ),
        })

    return pd.DataFrame(rows)


def leave_one_out_fits(cluster_df: pd.DataFrame,
                        wells_clean: pd.DataFrame,
                        climate: pd.DataFrame,
                        well_col_lookup: dict[str, str]) -> pd.DataFrame:
    """
    Per-cluster leave-one-well-out centroid fits.

    For each cluster with >= 4 members, refit the centroid SSM with each
    member excluded in turn. Useful for detecting single-well domination —
    if beta_1 flips sign or changes by a large factor when a particular
    well is removed, that well is anchoring the cluster's fit.
    """
    rows = []
    for cid in sorted(pd.to_numeric(cluster_df["Cluster"],
                                     errors="coerce").dropna().astype(int).unique()):
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        c_wells = cluster_df[
            pd.to_numeric(cluster_df["Cluster"], errors="coerce") == cid
        ]["Match_ID"].astype(str).values

        resolved = [
            (w, well_col_lookup.get(normalize_well_name(w)))
            for w in c_wells
        ]
        resolved = [(w, c) for w, c in resolved if c is not None]
        if len(resolved) < 4:
            continue

        for exclude_name, _ in resolved:
            kept = [c for w, c in resolved if w != exclude_name]
            cols = {}
            for col in kept:
                cols[col] = wells_clean[col]
            centroid = pd.DataFrame(cols).mean(axis=1)

            fit = _fit_b(centroid, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
            if fit is None:
                rows.append({
                    "Cluster": cid, "Cluster_Label": label,
                    "Excluded_Well": exclude_name,
                    "beta_1_recharge": np.nan, "beta_2_atmospheric_draw": np.nan, "beta_3_drainage": np.nan,
                    "R2": np.nan, "n": 0,
                })
                continue
            rows.append({
                "Cluster":       cid,
                "Cluster_Label": label,
                "Excluded_Well": exclude_name,
                "beta_1_recharge":        fit["beta_1_recharge"],
                "beta_2_atmospheric_draw":        fit["beta_2_atmospheric_draw"],
                "beta_3_drainage":        fit["beta_3_drainage"],
                "R2":            fit["R2"],
                "n":             fit["n"],
            })

    return pd.DataFrame(rows)


def c1_split_window_diagnostic(centroids: dict[int, pd.Series],
                                cluster_df: pd.DataFrame,
                                wells_clean: pd.DataFrame,
                                climate: pd.DataFrame,
                                well_col_lookup: dict[str, str],
                                split_date: pd.Timestamp = C1_SPLIT_DATE,
                                n_boot: int = N_BOOTSTRAP,
                                seed: int = BOOTSTRAP_SEED + 1
                                ) -> pd.DataFrame:
    """
    C1 Lake split-window diagnostic.

    Fits the C1 centroid SSM separately on pre-`split_date` and post-
    `split_date` windows, and bootstraps each side by well-resampling.
    If the two beta sets are non-overlapping (CI disjoint), the single-beta
    Lake fit averages over two regimes — see chapter S.3 of the Methods
    Supplement (C1 split-window discussion) and S.2 (amplitude descriptors
    showing four of seven Lake wells enlarge post-2018 even after climate
    normalisation) for the physical context.
    """
    if 1 not in centroids:
        return pd.DataFrame()

    c1_series = centroids[1]
    pre  = c1_series[c1_series.index <  split_date]
    post = c1_series[c1_series.index >= split_date]

    def fit_and_boot(series_window: pd.Series,
                      window_label: str,
                      bs_seed: int) -> dict:
        headline = _fit_b(series_window, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
        if headline is None:
            return {"window": window_label,
                    "beta_1_recharge": np.nan, "beta_2_atmospheric_draw": np.nan, "beta_3_drainage": np.nan,
                    "R2": np.nan, "n": 0,
                    "beta_1_lo": np.nan, "beta_1_hi": np.nan,
                    "beta_2_lo": np.nan, "beta_2_hi": np.nan,
                    "beta_3_lo": np.nan, "beta_3_hi": np.nan}

        # Bootstrap: resample C1 wells with replacement, build centroid over
        # that window, refit.
        c_wells = cluster_df[
            pd.to_numeric(cluster_df["Cluster"], errors="coerce") == 1
        ]["Match_ID"].astype(str).values
        resolved = [
            well_col_lookup.get(normalize_well_name(w))
            for w in c_wells
            if well_col_lookup.get(normalize_well_name(w)) is not None
        ]

        rng = np.random.default_rng(bs_seed)
        b1s, b2s, b3s = [], [], []
        for _ in range(n_boot):
            idx = rng.integers(0, len(resolved), size=len(resolved))
            sampled = [resolved[i] for i in idx]
            cols = {}
            for i, col in enumerate(sampled):
                series = wells_clean[col]
                if window_label == "pre_2018":
                    series = series[series.index < split_date]
                else:
                    series = series[series.index >= split_date]
                cols[f"{col}__{i}"] = series
            centroid = pd.DataFrame(cols).mean(axis=1)
            fit = _fit_b(centroid, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)
            if fit is None:
                continue
            b1s.append(fit["beta_1_recharge"])
            b2s.append(fit["beta_2_atmospheric_draw"])
            b3s.append(fit["beta_3_drainage"])

        def pct(arr, q):
            a = np.asarray([x for x in arr if np.isfinite(x)])
            return float(np.percentile(a, q)) if len(a) else np.nan

        return {
            "window":   window_label,
            "beta_1_recharge":   headline["beta_1_recharge"],
            "beta_2_atmospheric_draw":   headline["beta_2_atmospheric_draw"],
            "beta_3_drainage":   headline["beta_3_drainage"],
            "R2":       headline["R2"],
            "n":        headline["n"],
            "beta_1_lo": pct(b1s, 2.5),  "beta_1_hi": pct(b1s, 97.5),
            "beta_2_lo": pct(b2s, 2.5),  "beta_2_hi": pct(b2s, 97.5),
            "beta_3_lo": pct(b3s, 2.5),  "beta_3_hi": pct(b3s, 97.5),
        }

    return pd.DataFrame([
        fit_and_boot(pre,  "pre_2018",  seed),
        fit_and_boot(post, "post_2018", seed + 100),
    ])


# ==========================================================================
# DATUM SENSITIVITY ANALYSIS
# ==========================================================================

def _datum_sweep() -> np.ndarray:
    """
    The swept datum grid shared by the centroid sweep (03_08) and the per-well
    sweep (03_09): DATUM_SWEEP_MIN_M to DATUM_SWEEP_MAX_M inclusive in steps of
    DATUM_SWEEP_STEP_M (config). The half-step added to the stop is what makes
    np.arange include the endpoint; with the config values it reproduces the
    grid the two sweeps carried as literals before v1.16.0 exactly (same
    length, np.array_equal True), so 03_08 / 03_09 do not move.
    """
    return np.arange(DATUM_SWEEP_MIN_M,
                     DATUM_SWEEP_MAX_M + DATUM_SWEEP_STEP_M / 2,
                     DATUM_SWEEP_STEP_M)


def datum_sensitivity_analysis(centroids: dict[int, pd.Series],
                                climate: pd.DataFrame) -> pd.DataFrame:
    """
    Sweep reference datum depths from DATUM_SWEEP_MIN_M to DATUM_SWEEP_MAX_M
    in DATUM_SWEEP_STEP_M steps (_datum_sweep()).
    At each depth, fit the centroid SSM for all five clusters and record
    β₁, β₂, β₃, p-values, R², AIC.

    Selection criterion: the minimum depth at which β₃ is positive AND
    significant (p < 0.05) for all five clusters simultaneously.

    Output: DataFrame with columns (ref_depth, Cluster, Cluster_Label,
    beta_1..3, pvalue_beta_1..3, R2, AIC, beta_3_positive, beta_3_sig).
    """
    datums = _datum_sweep()
    rows = []
    for d in datums:
        for cid in sorted(centroids):
            label = CLUSTER_LABELS.get(cid, f"C{cid}")
            fit = fit_ssm(centroids[cid], climate, start=RECORD_FIT_START,
                          lag=HEADLINE_LAG, window=None,
                          drainage_datum=d)
            if fit is None:
                rows.append({
                    "ref_depth": round(d, 1), "Cluster": cid,
                    "Cluster_Label": label,
                    "beta_1_recharge": np.nan, "beta_2_atmospheric_draw": np.nan, "beta_3_drainage": np.nan,
                    "pvalue_beta_1": np.nan, "pvalue_beta_2": np.nan,
                    "pvalue_beta_3": np.nan,
                    "R2": np.nan, "AIC": np.nan,
                    "beta_3_positive": False, "beta_3_sig": False,
                })
                continue

            # Compute AIC from residuals (OLS, no intercept, k=3 params).
            n = fit["n"]
            rss = float((fit["resid"] ** 2).sum())
            aic = n * np.log(rss / n) + 2 * 3 if n > 0 else np.nan

            rows.append({
                "ref_depth":       round(d, 1),
                "Cluster":         cid,
                "Cluster_Label":   label,
                "beta_1_recharge":          fit["beta_1_recharge"],
                "beta_2_atmospheric_draw":          fit["beta_2_atmospheric_draw"],
                "beta_3_drainage":          fit["beta_3_drainage"],
                "pvalue_beta_1":   fit["pvalue_beta_1"],
                "pvalue_beta_2":   fit["pvalue_beta_2"],
                "pvalue_beta_3":   fit["pvalue_beta_3"],
                "R2":              fit["R2"],
                "AIC":             aic,
                "beta_3_positive": fit["beta_3_drainage"] > 0,
                "beta_3_sig":      fit["pvalue_beta_3"] < 0.05,
            })

    return pd.DataFrame(rows)


def datum_zero_fit(centroids: dict[int, pd.Series],
                   climate: pd.DataFrame) -> pd.DataFrame:
    """
    Each cluster centroid fitted under Model A at config.DATUM_RAW_DEPTH_M: displacement
    measured from the ground surface itself, with no drainage base. The same fit_ssm call,
    AIC (OLS, no intercept, k = 3) and sign/significance flags as one row of the 03_08
    sweep, at a depth the sweep deliberately does not reach. It answers the report8 SS3.4
    question of what beta_3 does on raw depth, from a committed file.
    """
    rows = []
    for cid in sorted(centroids):
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        fit = fit_ssm(centroids[cid], climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None,
                      drainage_datum=DATUM_RAW_DEPTH_M)
        if fit is None:
            rows.append({"ref_depth": DATUM_RAW_DEPTH_M, "Cluster": cid,
                         "Cluster_Label": label, "n": np.nan,
                         "beta_1_recharge": np.nan, "beta_2_atmospheric_draw": np.nan,
                         "beta_3_drainage": np.nan, "pvalue_beta_1": np.nan,
                         "pvalue_beta_2": np.nan, "pvalue_beta_3": np.nan,
                         "R2": np.nan, "AIC": np.nan,
                         "beta_3_positive": False, "beta_3_sig": False})
            continue
        n = fit["n"]
        rss = float((fit["resid"] ** 2).sum())
        aic = n * np.log(rss / n) + 2 * 3 if n > 0 else np.nan
        rows.append({
            "ref_depth":               DATUM_RAW_DEPTH_M,
            "Cluster":                 cid,
            "Cluster_Label":           label,
            "n":                       n,
            "beta_1_recharge":         fit["beta_1_recharge"],
            "beta_2_atmospheric_draw": fit["beta_2_atmospheric_draw"],
            "beta_3_drainage":         fit["beta_3_drainage"],
            "pvalue_beta_1":           fit["pvalue_beta_1"],
            "pvalue_beta_2":           fit["pvalue_beta_2"],
            "pvalue_beta_3":           fit["pvalue_beta_3"],
            "R2":                      fit["R2"],
            "AIC":                     aic,
            "beta_3_positive":         fit["beta_3_drainage"] > 0,
            "beta_3_sig":              fit["pvalue_beta_3"] < 0.05,
        })
    return pd.DataFrame(rows)


def _datum_zero_report_numbers(rpt, zero_df: pd.DataFrame) -> None:
    """03_report_numbers.csv rows for 03_19: how many cluster centroids return a
    negative beta_3, and a positive significant one, on raw depth."""
    neg = zero_df[zero_df["beta_3_drainage"] < 0]
    pos_sig = zero_df[zero_df["beta_3_positive"] & zero_df["beta_3_sig"]]
    rpt.add("datum0_n_clusters_beta3_negative", float(len(neg)), unit="count",
            note="cluster centroids with beta_3 < 0 under Model A at DATUM_RAW_DEPTH_M "
                 "(raw depth, no drainage base): "
                 + (", ".join(f"C{int(c)}" for c in neg["Cluster"]) or "none")
                 + " (03_19_datum_zero_fit.csv)")
    rpt.add("datum0_n_clusters_beta3_pos_sig", float(len(pos_sig)), unit="count",
            note="cluster centroids with beta_3 > 0 and p < 0.05 at DATUM_RAW_DEPTH_M "
                 "(03_19_datum_zero_fit.csv)")


def _window_beta3_ratio_report_numbers(rpt, win_df: pd.DataFrame) -> None:
    """03_report_numbers.csv rows for 03_14 (1.23.0): each cluster's comparison-window
    beta_3 as a multiple of the smallest cluster's, and the min / max of those multiples."""
    w = win_df[win_df["basis"] == "comparison_window"].set_index("Cluster")["beta_3_drainage"]
    w = pd.to_numeric(w, errors="coerce").dropna()
    if len(w) < 2 or float(w.min()) <= 0:
        return
    cmin = int(w.idxmin())
    lab_min = CLUSTER_LABELS.get(cmin, f"C{cmin}")
    ratios = {int(c): float(v / w.loc[cmin]) for c, v in w.items() if int(c) != cmin}
    for c, r in ratios.items():
        rpt.add("window_beta3_ratio_to_min", r, unit="ratio", well=CLUSTER_LABELS.get(c, f"C{c}"),
                note=f"comparison-window centroid beta_3 of this cluster / that of {lab_min}, the "
                     f"smallest (03_14_centroid_window_sensitivity.csv)")
    for stat, fn in (("min", min), ("max", max)):
        c = fn(ratios, key=ratios.get)
        rpt.add(f"window_beta3_ratio_to_min_{stat}", ratios[c], unit="ratio",
                well=CLUSTER_LABELS.get(c, f"C{c}"),
                note=f"{stat} over the other clusters of window_beta3_ratio_to_min (relative to "
                     f"{lab_min}); the Well cell is the cluster")


def datum_aod_sweep(wells_clean: pd.DataFrame, climate: pd.DataFrame, locs: pd.DataFrame) -> pd.DataFrame:
    """T-99 / D-163 route 4: every well's head referred to ONE level z0 above Ordnance Datum instead of a
    depth below its own ground. In the SSM that is a per-well datum of (ground - z0), so Model A is refitted
    with fit_ssm at each z0 of DATUM_AOD_SWEEP_*, over each well's full record, the lake gauge excluded. One
    row per z0 (median R2, wells fitted, wells with beta_3 <= 0), plus the depth-datum row (z0 NaN,
    datum_kind "depth") for comparison. D-163 found an interior optimum that fits worse than the depth datum
    at every level; this emits the numbers report8 section 3.4.1 quotes."""
    loc = locs.copy()
    loc["_k"] = loc["Name"].astype(str).apply(normalize_well_name)
    loc = loc.drop_duplicates("_k").set_index("_k")
    lake = {normalize_well_name(x) for x in LAKE_GAUGE_KEYS} | set(LAKE_GAUGE_KEYS)
    wells = []
    for c in wells_clean.columns:
        k = normalize_well_name(c)
        if k in lake or k not in loc.index or pd.isna(loc.loc[k, "ground_elev_m"]):
            continue
        wells.append((c, float(loc.loc[k, "ground_elev_m"])))

    def _row(kind, z0, datum_of):
        r2, nonpos, n = [], 0, 0
        for c, g in wells:
            try:
                r = fit_ssm(wells_clean[c].dropna(), climate, start=RECORD_FIT_START, drainage_datum=datum_of(g), dry_bound=_db(c))
            except Exception:
                r = None
            if not r:
                continue
            n += 1
            r2.append(r["R2"])
            nonpos += int(r["beta_3_drainage"] <= 0)
        return {"datum_kind": kind, "z0_m_aod": z0, "n_wells": n,
                "r2_median": float(np.median(r2)) if r2 else np.nan, "n_beta3_nonpositive": nonpos}

    rows = [_row("depth", np.nan, lambda g: DRAINAGE_DATUM)]
    grid = np.arange(DATUM_AOD_SWEEP_MIN_M, DATUM_AOD_SWEEP_MAX_M + DATUM_AOD_SWEEP_STEP_M / 2,
                     DATUM_AOD_SWEEP_STEP_M)
    for z in grid:
        z = round(float(z), 6)
        rows.append(_row("elevation", z, lambda g, z=z: g - z))
    return pd.DataFrame(rows)


def _datum_aod_report_numbers(rpt, aod_df: pd.DataFrame) -> None:
    """The D-163 route-4 numbers report8 section 3.4.1 quotes (T-99)."""
    dep = aod_df[aod_df["datum_kind"] == "depth"].iloc[0]
    el = aod_df[aod_df["datum_kind"] == "elevation"]
    best = el.loc[el["r2_median"].idxmax()]
    chk = el.loc[(el["z0_m_aod"] - DATUM_AOD_NONPOS_CHECK_M).abs().idxmin()]
    rpt.add("datum_aod_optimum_m", float(best["z0_m_aod"]), unit="m AOD",
            note=f"the common elevation datum maximizing the median per-well R2, Model A, full record "
                 f"(grid {DATUM_AOD_SWEEP_MIN_M:g} to {DATUM_AOD_SWEEP_MAX_M:g} m AOD in {DATUM_AOD_SWEEP_STEP_M:g} m; D-163 route 4; 03_20)")
    rpt.add("datum_aod_r2_median_at_optimum", float(best["r2_median"]), unit="-",
            note="median per-well R2 at that elevation datum (03_20)")
    rpt.add("datum_aod_r2_median_depth_datum", float(dep["r2_median"]), unit="-",
            note=f"median per-well R2 at the depth datum DRAINAGE_DATUM = {DRAINAGE_DATUM:g} m, same wells (03_20)")
    rpt.add("datum_aod_worse_than_depth_everywhere", float((el["r2_median"] < dep["r2_median"]).all()), unit="flag",
            note="1 if the elevation datum fits worse (median R2) than the depth datum at every z0 of the grid")
    rpt.add("datum_aod_n_wells", int(dep["n_wells"]), unit="count", note="wells fitted (full record, lake gauge excluded)")
    rpt.add("datum_aod_nonpos_beta3_at_check", int(chk["n_beta3_nonpositive"]), unit="count",
            note=f"wells with beta_3 <= 0 at z0 = {float(chk['z0_m_aod']):g} m AOD (DATUM_AOD_NONPOS_CHECK_M)")
    rpt.add("datum_aod_nonpos_beta3_depth_datum", int(dep["n_beta3_nonpositive"]), unit="count",
            note="wells with beta_3 <= 0 at the depth datum")


def _datum_frame_report_numbers(rpt, conf_df: pd.DataFrame) -> None:
    """03_report_numbers.csv rows for the 03_11 frame test (1.26.0): the slope of each well's
    R2-max datum, as an elevation, on its ground elevation, and the datum's correlation with the
    well's mean depth to water - the confound that makes the slope descriptive."""
    def _get(block, metric):
        r = conf_df[(conf_df["block"] == block) & (conf_df["metric"] == metric)]
        return (float(r["value"].iloc[0]), int(r["n"].iloc[0])) if len(r) else (None, None)
    slope, n = _get("datum_vs_elevation", "slope_base_on_ground")
    if slope is None:
        return
    r2, _ = _get("datum_vs_elevation", "r2")
    rng, _ = _get("datum_vs_elevation", "ground_elev_range_m")
    rr, nr = _get("corr_datum_meandepth", "r")
    rpt.add("datum_frame_slope_base_on_ground", slope, unit="m/m",
            note="each well's R2-max datum as an elevation (ground - depth) regressed on its ground elevation: "
                 "0 = a fixed elevation, 1 = a base that follows the surface (03_11)")
    rpt.add("datum_frame_r2", r2, unit="-", note="R2 of that regression (03_11)")
    rpt.add("datum_frame_n_wells", n, unit="count", note="reference wells with an R2-max datum and a ground elevation (03_11)")
    rpt.add("datum_frame_ground_range_m", rng, unit="m", note="spread of ground elevation across those wells (03_11)")
    if rr is not None:
        rpt.add("datum_frame_corr_datum_meandepth_r", rr, unit="Pearson r",
                note=f"R2-max datum against the well's mean depth to water, n = {nr} (03_11): the confound")


def _partition_datum_range_report_numbers(rpt, part_df: pd.DataFrame, inv_df: pd.DataFrame) -> None:
    """03_report_numbers.csv rows for 03_12 (1.24.0, D-217): the loss partition across the
    admissible datum range, per cluster."""
    lo = pd.to_numeric(inv_df.loc[inv_df["Cluster"] == 0, "all_beta3_pos_sig_from_m"],
                       errors="coerce").dropna()
    if lo.empty or part_df.empty:
        return
    lo = float(lo.iloc[0])
    win = part_df[part_df["ref_depth"] >= lo - 1e-9]
    hi = float(win["ref_depth"].max())
    for cid, g in win.groupby("Cluster"):
        g = g.set_index("ref_depth").sort_index()
        lab = CLUSTER_LABELS.get(int(cid), f"C{int(cid)}")
        at = {"min_datum": g.index.min(), "datum": g.index[np.argmin(np.abs(g.index - DRAINAGE_DATUM))],
              "max_datum": g.index.max()}
        for k, d in at.items():
            rpt.add(f"partition_drainage_share_pct_at_{k}", float(g.loc[d, "drainage_share_pct"]), unit="%",
                    well=lab, era=f"datum {d:g} m",
                    note=f"drainage share of losses (drainage / (drainage + atmospheric draw)), centroid, "
                         f"Model A at {d:g} m; admissible range {lo:g}-{hi:g} m (03_12, 03_18)")
            rpt.add(f"partition_drainage_flux_m_month_at_{k}", float(g.loc[d, "drainage_flux_m_month"]),
                    unit="m/month", well=lab, era=f"datum {d:g} m",
                    note=f"mean drainage flux beta_3 * mean h_disp_prev, centroid, Model A at {d:g} m (03_12)")
        rpt.add("partition_drainage_flux_ratio_datum_to_deepest",
                float(g.loc[at["datum"], "drainage_flux_m_month"] / g.loc[at["max_datum"], "drainage_flux_m_month"]),
                unit="ratio", well=lab, era=f"{at['datum']:g} m / {hi:g} m",
                note="drainage flux at DRAINAGE_DATUM as a fraction of its value at the deepest swept datum (03_12)")


def make_datum_sensitivity_figure(sens_df: pd.DataFrame,
                                   selected_datum: float,
                                   out_path) -> None:
    """
    3-panel figure:
      Top:    β₃ vs reference depth per cluster (with p < 0.05 markers)
      Middle: R² vs reference depth per cluster
      Bottom: mean R² and sum AIC vs reference depth
      Vertical line at selected datum.
    """
    fig, axes = plt.subplots(3, 1, figsize=(12, 14), dpi=300, sharex=True)
    fig.suptitle("Datum Sensitivity Analysis — SSM Displacement Formulation",
                 fontsize=16, fontweight="bold", y=0.98)

    cids = sorted(sens_df["Cluster"].unique())

    # Top: β₃ per cluster
    ax = axes[0]
    for i, cid in enumerate(cids):
        sub = sens_df[sens_df.Cluster == cid].sort_values("ref_depth")
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        colour = (CLUSTER_COLOURS_BW if BW_MODE else CLUSTER_COLOURS).get(cid, "#888888")
        _ls_kw = BW_LINESTYLES[i % len(BW_LINESTYLES)] if BW_MODE else {"linestyle": "-", "linewidth": 1.5}
        ax.plot(sub["ref_depth"], sub["beta_3_drainage"], color=colour, label=label,
                **_ls_kw)
        # Mark where p < 0.05
        sig = sub[sub["beta_3_sig"]]
        ax.scatter(sig["ref_depth"], sig["beta_3_drainage"], color=colour, s=8,
                   zorder=5, alpha=0.4)
    ax.axhline(0, color="black", linewidth=0.8, linestyle="--", alpha=0.6)
    ax.axvline(selected_datum, color="black", linewidth=1.2, linestyle=":",
               label=f"Selected datum ({selected_datum} m)")
    ax.set_ylabel(r"$\beta_3$ (drainage coefficient)", fontsize=12)
    ax.set_title(r"$\beta_3$ vs reference depth (dots = p < 0.05)", fontsize=13)
    ax.legend(fontsize=9, loc="upper right")
    ax.grid(alpha=0.3)

    # Middle: R² per cluster
    ax = axes[1]
    for i, cid in enumerate(cids):
        sub = sens_df[sens_df.Cluster == cid].sort_values("ref_depth")
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        colour = (CLUSTER_COLOURS_BW if BW_MODE else CLUSTER_COLOURS).get(cid, "#888888")
        _ls_kw = BW_LINESTYLES[i % len(BW_LINESTYLES)] if BW_MODE else {"linestyle": "-", "linewidth": 1.5}
        ax.plot(sub["ref_depth"], sub["R2"], color=colour, label=label,
                **_ls_kw)
    ax.axvline(selected_datum, color="black", linewidth=1.2, linestyle=":")
    ax.set_ylabel("R²", fontsize=12)
    ax.set_title("R² vs reference depth per cluster", fontsize=13)
    ax.legend(fontsize=9, loc="lower right")
    ax.grid(alpha=0.3)

    # Bottom: mean R² and sum AIC
    ax = axes[2]
    agg = sens_df.groupby("ref_depth").agg(
        mean_R2=("R2", "mean"),
        sum_AIC=("AIC", "sum"),
    ).reset_index()
    ax.plot(agg["ref_depth"], agg["mean_R2"], color="#333333",
            linewidth=2, label="Mean R²")
    ax.axvline(selected_datum, color="black", linewidth=1.2, linestyle=":")
    ax.set_ylabel("Mean R²", fontsize=12, color="#333333")
    ax.set_xlabel("Reference depth (m below ground surface)", fontsize=12)
    ax.tick_params(axis="y", labelcolor="#333333")

    ax2 = ax.twinx()
    ax2.plot(agg["ref_depth"], agg["sum_AIC"], color="#cc6600",
             linewidth=1.5, linestyle="--", label="Sum AIC")
    ax2.set_ylabel("Sum AIC (lower = better)", fontsize=12, color="#cc6600")
    ax2.tick_params(axis="y", labelcolor="#cc6600")

    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, fontsize=9, loc="center right")
    ax.set_title("Aggregate fit quality vs reference depth", fontsize=13)
    ax.grid(alpha=0.3)

    # Mark the band where all β₃ positive + sig
    all_pos_sig = sens_df.groupby("ref_depth").agg(
        all_pos=("beta_3_positive", "all"),
        all_sig=("beta_3_sig", "all"),
    ).reset_index()
    valid = all_pos_sig[all_pos_sig["all_pos"] & all_pos_sig["all_sig"]]
    if len(valid) > 0:
        lo, hi = valid["ref_depth"].min(), valid["ref_depth"].max()
        for a in axes:
            a.axvspan(lo, hi, alpha=0.08, color="green",
                      label=f"All β₃ > 0 & sig [{lo:.1f}–{hi:.1f} m]")

    plt.tight_layout()
    render_figure(plt.gcf(), out_path)
    plt.close()
    saved(f"{out_path.name}")


def compute_partition_vs_datum(sens_df: pd.DataFrame,
                               centroids: dict[int, pd.Series],
                               climate: pd.DataFrame) -> pd.DataFrame:
    """
    Datum-regime diagnostic table (v1.5.0). For every swept datum D and
    cluster, combine the sweep coefficients with the cluster-mean forcing to
    give the fitted drainage flux and the drainage share of modelled losses:

        drainage_flux(D) = β₃(D) · (D + h̄_prev)
        et_flux(D)       = β₂(D) · PET̄
        share(D)         = 100 · drainage_flux / (drainage_flux + et_flux)

    h̄_prev is the mean end-of-previous-month water level over the aligned SSM
    frame (the drainage term's own regressor, Section 3.4) and PET̄ the mean
    monthly PET over the same rows; both are datum-independent, so the datum
    dependence of the fluxes comes entirely from the fitted coefficients.
    The per-depth all-clusters β₃-validity flag from the sweep marks the
    regime boundary: depths where any cluster's β₃ is non-positive or
    non-significant are the mean-reversion regime; the remainder is the
    Darcy regime, where the partition stabilises. Values at DRAINAGE_DATUM
    reproduce the Script 16 partition up to the h̄ window convention.
    """
    means = {}
    for cid in sorted(centroids):
        frame = build_ssm_frame(centroids[cid], climate, lag=HEADLINE_LAG,
                                window=None, drainage_datum=DRAINAGE_DATUM)
        means[cid] = {
            "hbar_prev": float(frame["h_disp_prev"].mean()) - DRAINAGE_DATUM,
            "petbar": float(frame["PET"].mean()),
        }

    valid_by_depth = sens_df.groupby("ref_depth").agg(
        all_pos=("beta_3_positive", "all"),
        all_sig=("beta_3_sig", "all"),
    )
    valid_by_depth["all_valid"] = valid_by_depth["all_pos"] & valid_by_depth["all_sig"]

    rows = []
    for _, r in sens_df.iterrows():
        cid = int(r["Cluster"])
        d = float(r["ref_depth"])
        b2, b3 = r["beta_2_atmospheric_draw"], r["beta_3_drainage"]
        hd = d + means[cid]["hbar_prev"]
        drain = b3 * hd if np.isfinite(b3) else np.nan
        et = b2 * means[cid]["petbar"] if np.isfinite(b2) else np.nan
        tot = (drain + et) if np.isfinite(drain) and np.isfinite(et) else np.nan
        share = 100.0 * drain / tot if np.isfinite(tot) and tot > 0 else np.nan
        rows.append({
            "ref_depth": round(d, 1),
            "Cluster": cid,
            "Cluster_Label": r["Cluster_Label"],
            "beta_2_atmospheric_draw": b2,
            "beta_3_drainage": b3,
            "mean_h_prev_m": round(means[cid]["hbar_prev"], 4),
            "mean_PET_m_month": round(means[cid]["petbar"], 4),
            "h_disp_prev_mean_m": round(hd, 4),
            "drainage_flux_m_month": drain,
            "et_flux_m_month": et,
            "drainage_share_pct": share,
            "all_beta3_pos_sig": bool(valid_by_depth.loc[round(d, 1), "all_valid"]),
        })
    return pd.DataFrame(rows)


def make_datum_regime_figure(part_df: pd.DataFrame,
                             selected_datum: float,
                             out_path) -> None:
    """
    2-panel datum-regime figure (v1.5.0):
      Top:    fitted drainage flux β₃·(D+h̄_prev) vs reference depth
      Bottom: drainage share of modelled losses vs reference depth
    The shallow region where any cluster β₃ is non-positive or non-significant
    (computed live from the sweep flags) is shaded as the mean-reversion
    regime; the unshaded remainder is the Darcy regime. Vertical line at the
    selected datum. No triangulation overlay: the C4 triangulation is a
    reported-only bracket (see report §4.2.2) and is deliberately not drawn.
    """
    fig, axes = plt.subplots(2, 1, figsize=(12, 10), dpi=300, sharex=True)
    fig.suptitle("Datum Regime — Drainage Flux and Loss Partition vs Reference Depth",
                 fontsize=15, fontweight="bold", y=0.98)

    cids = sorted(part_df["Cluster"].unique())

    # Regime boundary from the per-depth validity flag.
    vd = part_df.drop_duplicates("ref_depth")[["ref_depth", "all_beta3_pos_sig"]]
    valid = vd[vd["all_beta3_pos_sig"]]
    boundary = float(valid["ref_depth"].min()) if len(valid) else None
    xmin = float(vd["ref_depth"].min())

    for panel, (col, ylab, title) in enumerate([
        ("drainage_flux_m_month", "Drainage flux (m/month)",
         "Fitted drainage flux β₃·(D+h̄) — plateaus in the Darcy regime"),
        ("drainage_share_pct", "Drainage share of losses (%)",
         "Drainage share of modelled losses (drainage / (drainage + ET))"),
    ]):
        ax = axes[panel]
        for i, cid in enumerate(cids):
            sub = part_df[part_df.Cluster == cid].sort_values("ref_depth")
            label = CLUSTER_LABELS.get(cid, f"C{cid}")
            colour = (CLUSTER_COLOURS_BW if BW_MODE else CLUSTER_COLOURS).get(cid, "#888888")
            _ls_kw = (BW_LINESTYLES[i % len(BW_LINESTYLES)] if BW_MODE
                      else {"linestyle": "-", "linewidth": 1.5})
            ax.plot(sub["ref_depth"], sub[col], color=colour, label=label, **_ls_kw)
        if boundary is not None and boundary > xmin:
            ax.axvspan(xmin, boundary, alpha=0.10, color="#8a6d1a",
                       label=("Mean-reversion regime (some β₃ ≤ 0 or n.s.)"
                              if panel == 0 else None))
        ax.axvline(selected_datum, color="black", linewidth=1.2, linestyle=":",
                   label=(f"Selected datum ({selected_datum} m)"
                          if panel == 0 else None))
        ax.set_ylabel(ylab, fontsize=12)
        ax.set_title(title, fontsize=13)
        ax.grid(alpha=0.3)
    axes[0].legend(fontsize=9, loc="center right")
    axes[1].legend(fontsize=9, loc="lower right")
    axes[1].set_ylim(0, 100)
    axes[1].set_xlabel("Reference depth (m below ground surface)", fontsize=12)

    plt.tight_layout()
    render_figure(plt.gcf(), out_path)
    plt.close()
    saved(f"{out_path.name}")


# ==========================================================================
# PER-WELL DATUM SENSITIVITY ANALYSIS
# ==========================================================================

def well_datum_sensitivity(wells_clean: pd.DataFrame,
                            climate: pd.DataFrame,
                            cluster_df: pd.DataFrame,
                            upstand_lookup: dict[str, float],
                            well_col_lookup: dict[str, str]
                            ) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Sweep reference datum depths over _datum_sweep() (DATUM_SWEEP_MIN_M to
    DATUM_SWEEP_MAX_M) per individual well.

    For each well, finds:
      - primary optimal datum: minimum depth where β₃ > 0 AND p < 0.05
      - secondary optimal datum: minimum depth where β₃ > 0 (any p)
      - R²-max datum: depth that maximises R² (regardless of β₃ sign)

    Returns (full_df, optimal_df):
      full_df    — all (well × depth) results
      optimal_df — one row per well with all three datum measures
    """

    datums = _datum_sweep()
    full_rows, optimal_rows = [], []

    # Build the work list first, then run it. The list follows cluster_df order and the
    # results are consumed in that order, so an emitted row cannot depend on which worker
    # finished first -- which is what keeps the output byte-identical.
    jobs, labels = [], []
    for _, row in cluster_df.iterrows():
        wn = normalize_well_name(str(row['Match_ID']))
        target_col = well_col_lookup.get(wn)
        if target_col is None:
            continue
        r = dict(row)
        r['_upstand'] = upstand_lookup.get(wn.lower().replace(' ', '').replace('_', ''), 0.0)
        # The dry bound travels IN the job. _db() reads the module-level _DRY dict, which
        # main() fills and a worker process inherits only by fork. Under spawn a worker
        # would read an empty _DRY, get dry_bound=None, and silently take fit_ssm's OLS
        # path instead of fit_ssm_censored -- no error, no gate, 22 wells quietly refitted
        # by the wrong estimator. That mistake was made by hand in this session's test
        # harness and produced plausible numbers that were wrong, so it is not theoretical.
        jobs.append((r, wells_clean[target_col], climate, datums, _db(target_col)))
        labels.append(str(row['Match_ID']))

    for full, opt in _map_wells(jobs, labels):
        full_rows.extend(full)
        if opt is not None:
            optimal_rows.append(opt)

    return pd.DataFrame(full_rows), pd.DataFrame(optimal_rows)


def _n_workers() -> int:
    """How many wells to fit at once.

    NRG_WORKERS set -> that, exactly; 1 disables parallelism and takes the serial path,
    which is what --check-parallel compares against. Unset -> leave one core free, capped,
    because the pipeline often runs beside a gate or a figure build.

    THIS DOES NOT TOUCH THE D-227 THREAD PIN. Each worker inherits OMP_NUM_THREADS=1 and
    OPENBLAS_NUM_THREADS=1 from the environment, so every fit is the same single-threaded
    arithmetic it was before -- the concurrency is between WELLS, never inside a solve.
    """
    import os                      # the module header does `del _sys, _os` after importing
    env = os.environ.get("NRG_WORKERS", "").strip()
    if env:
        try:
            return max(1, int(env))
        except ValueError:
            pass
    return max(1, min((os.cpu_count() or 1) - 1, 8))


def _map_wells(jobs, labels):
    """Run _well_datum_one over `jobs`, yielding results in INPUT order.

    Order is the whole of the correctness argument: ProcessPoolExecutor.map preserves it,
    so the rows land exactly where the serial loop put them and the output file is
    byte-identical. Never switch this to as_completed().
    """
    n = _n_workers()
    if n <= 1 or len(jobs) < 2:
        for job, lab in zip(track(jobs, lambda j: "", total=len(jobs)), labels):
            yield _well_datum_one(job)
        return
    import concurrent.futures as _cf
    info(f"      per-well datum sweep: {len(jobs)} wells across {n} worker process(es)")
    with _cf.ProcessPoolExecutor(max_workers=n) as ex:
        yield from track(ex.map(_well_datum_one, jobs), lambda _: "", total=len(jobs))


def _well_datum_one(args):
    """One well's datum sweep -- the body of well_datum_sensitivity's loop, extracted.

    Extracted so wells can run in parallel PROCESSES. The arithmetic is untouched: each
    well is fitted exactly as before, each worker inherits the D-227 BLAS pin of one
    thread, and results are consumed in INPUT order, so every value and every row position
    is what the serial loop produced. Parallelism buys wall-clock only; it must not buy a
    different answer, and --check-parallel proves it.
    """
    row, h_series, climate, datums, dry_bound = args
    full_rows = []
    u = row['_upstand']
    well_name = str(row["Match_ID"])
    well_norm = normalize_well_name(well_name)

    cid = int(row["Cluster"])
    label = CLUSTER_LABELS.get(cid, f"C{cid}")

    # upstand is REPORTED (the `upstand_m` column of
    # 03_09_well_optimal_datums.csv), not applied — the series is already
    # ground-referenced. Reading the carrier is allowed; re-deriving is not.

    best_primary = None    # min datum with β₃ > 0 AND p < 0.05
    best_secondary = None  # min datum with β₃ > 0 (any p)
    best_r2 = -999.0       # R²-maximising datum (any β₃ sign)
    best_r2_datum = np.nan
    best_r2_fit = None

    for d in datums:
        fit = fit_ssm(h_series, climate, start=RECORD_FIT_START,
                      lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT,
                      drainage_datum=d, min_obs=MIN_OBS_PER_WELL,
                      dry_bound=dry_bound)
        if fit is None:
            full_rows.append({
                "well": well_name, "Cluster": cid,
                "Cluster_Label": label, "ref_depth": round(d, 1),
                "beta_1_recharge": np.nan, "beta_2_atmospheric_draw": np.nan, "beta_3_drainage": np.nan,
                "pvalue_beta_3": np.nan, "R2": np.nan,
                "beta_3_positive": False, "beta_3_sig": False,
            })
            continue

        b3_pos = fit["beta_3_drainage"] > 0
        b3_sig = fit["pvalue_beta_3"] < 0.05
        full_rows.append({
            "well": well_name, "Cluster": cid,
            "Cluster_Label": label, "ref_depth": round(d, 1),
            "beta_1_recharge": fit["beta_1_recharge"], "beta_2_atmospheric_draw": fit["beta_2_atmospheric_draw"],
            "beta_3_drainage": fit["beta_3_drainage"], "pvalue_beta_3": fit["pvalue_beta_3"],
            "R2": fit["R2"],
            "beta_3_positive": b3_pos, "beta_3_sig": b3_sig,
        })

        if b3_pos and best_secondary is None:
            best_secondary = (round(d, 1), fit)
        if b3_pos and b3_sig and best_primary is None:
            best_primary = (round(d, 1), fit)
        if fit["R2"] > best_r2:
            best_r2 = fit["R2"]
            best_r2_datum = round(d, 1)
            best_r2_fit = fit

    # Record optimal for this well
    opt = {}
    opt["well"] = well_name
    opt["Cluster"] = cid
    opt["Cluster_Label"] = label
    opt["upstand_m"] = u

    if best_primary is not None:
        d_p, f_p = best_primary
        opt["optimal_datum_primary"] = d_p
        opt["beta_1_at_primary"] = f_p["beta_1_recharge"]
        opt["beta_2_at_primary"] = f_p["beta_2_atmospheric_draw"]
        opt["beta_3_at_primary"] = f_p["beta_3_drainage"]
        opt["pvalue_beta_3_primary"] = f_p["pvalue_beta_3"]
        opt["R2_at_primary"] = f_p["R2"]
    else:
        opt["optimal_datum_primary"] = np.nan
        opt["beta_1_at_primary"] = np.nan
        opt["beta_2_at_primary"] = np.nan
        opt["beta_3_at_primary"] = np.nan
        opt["pvalue_beta_3_primary"] = np.nan
        opt["R2_at_primary"] = np.nan

    if best_secondary is not None:
        d_s, f_s = best_secondary
        opt["optimal_datum_secondary"] = d_s
        opt["beta_3_at_secondary"] = f_s["beta_3_drainage"]
        opt["pvalue_beta_3_secondary"] = f_s["pvalue_beta_3"]
        opt["R2_at_secondary"] = f_s["R2"]
    else:
        opt["optimal_datum_secondary"] = np.nan
        opt["beta_3_at_secondary"] = np.nan
        opt["pvalue_beta_3_secondary"] = np.nan
        opt["R2_at_secondary"] = np.nan

    # R²-maximising datum (regardless of β₃ sign)
    if best_r2_fit is not None:
        opt["max_R2_datum"] = best_r2_datum
        opt["R2_at_max"] = best_r2_fit["R2"]
        opt["beta_1_at_max"] = best_r2_fit["beta_1_recharge"]
        opt["beta_2_at_max"] = best_r2_fit["beta_2_atmospheric_draw"]
        opt["beta_3_at_max"] = best_r2_fit["beta_3_drainage"]
        opt["pvalue_beta_3_at_max"] = best_r2_fit["pvalue_beta_3"]
        opt["beta_3_positive_at_max"] = best_r2_fit["beta_3_drainage"] > 0
    else:
        opt["max_R2_datum"] = np.nan
        opt["R2_at_max"] = np.nan
        opt["beta_1_at_max"] = np.nan
        opt["beta_2_at_max"] = np.nan
        opt["beta_3_at_max"] = np.nan
        opt["pvalue_beta_3_at_max"] = np.nan
        opt["beta_3_positive_at_max"] = np.nan

    # Also record fit at uniform datum for direct comparison
    fit_uniform = fit_ssm(h_series, climate, start=RECORD_FIT_START,
                           lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT,
                           drainage_datum=DRAINAGE_DATUM,
                           min_obs=MIN_OBS_PER_WELL,
                           dry_bound=dry_bound)
    if fit_uniform is not None:
        opt["R2_at_uniform"] = fit_uniform["R2"]
        opt["beta_3_at_uniform"] = fit_uniform["beta_3_drainage"]
        opt["R2_gain_max_vs_uniform"] = (
            opt["R2_at_max"] - fit_uniform["R2"]
            if np.isfinite(opt.get("R2_at_max", np.nan)) else np.nan
        )
    else:
        opt["R2_at_uniform"] = np.nan
        opt["beta_3_at_uniform"] = np.nan
        opt["R2_gain_max_vs_uniform"] = np.nan

    return full_rows, opt


def make_well_datum_figure(optimal_df: pd.DataFrame,
                            selected_datum: float,
                            out_path) -> None:
    """
    Four-panel figure:
      Top-left:     histogram of per-well optimal datums (primary: β₃>0 & sig)
      Top-right:    histogram of per-well R²-maximising datums
      Bottom-left:  boxplot of primary optimal datums by cluster
      Bottom-right: boxplot of R²-max datums by cluster
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12), dpi=300)
    fig.suptitle("Per-Well Drainage Datum Analysis",
                 fontsize=16, fontweight="bold", y=0.98)

    cids = sorted(optimal_df["Cluster"].unique())
    bins = np.arange(0.25, 8.25, 0.25)

    # ---------- Top-left: primary optimal histogram ----------
    ax = axes[0, 0]
    valid_p = optimal_df.dropna(subset=["optimal_datum_primary"])
    for cid in cids:
        sub = valid_p[valid_p.Cluster == cid]["optimal_datum_primary"]
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        colour = CLUSTER_COLOURS.get(cid, "#888888")
        ax.hist(sub, bins=bins, alpha=0.55, color=colour, label=label,
                edgecolor="white", linewidth=0.5)
    ax.axvline(selected_datum, color="black", linewidth=1.5, linestyle=":",
               label=f"Uniform datum ({selected_datum} m)")
    if len(valid_p) > 0:
        med = float(valid_p["optimal_datum_primary"].median())
        ax.axvline(med, color="grey", linewidth=1.5, linestyle="--",
                   label=f"Median ({med:.1f} m)")
    ax.set_xlabel("Datum depth (m)", fontsize=11)
    ax.set_ylabel("Number of wells", fontsize=11)
    ax.set_title("Min datum for β₃ > 0 & p < 0.05", fontsize=13)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # ---------- Top-right: R²-max histogram ----------
    ax = axes[0, 1]
    valid_r = optimal_df.dropna(subset=["max_R2_datum"])
    for cid in cids:
        sub = valid_r[valid_r.Cluster == cid]["max_R2_datum"]
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        colour = CLUSTER_COLOURS.get(cid, "#888888")
        ax.hist(sub, bins=bins, alpha=0.55, color=colour, label=label,
                edgecolor="white", linewidth=0.5)
    ax.axvline(selected_datum, color="black", linewidth=1.5, linestyle=":",
               label=f"Uniform datum ({selected_datum} m)")
    if len(valid_r) > 0:
        med = float(valid_r["max_R2_datum"].median())
        ax.axvline(med, color="grey", linewidth=1.5, linestyle="--",
                   label=f"Median ({med:.1f} m)")
    ax.set_xlabel("Datum depth (m)", fontsize=11)
    ax.set_ylabel("Number of wells", fontsize=11)
    ax.set_title("R²-maximising datum", fontsize=13)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)

    # ---------- Bottom-left: primary boxplot ----------
    ax = axes[1, 0]
    box_data, box_labels, box_colours = [], [], []
    for cid in cids:
        sub = valid_p[valid_p.Cluster == cid]["optimal_datum_primary"].dropna()
        if len(sub) > 0:
            box_data.append(sub.values)
            box_labels.append(CLUSTER_LABELS.get(cid, f"C{cid}"))
            box_colours.append(CLUSTER_COLOURS.get(cid, "#888888"))
    if box_data:
        bp = ax.boxplot(box_data, tick_labels=box_labels, patch_artist=True,
                        widths=0.6, showmeans=True,
                        meanprops=dict(marker="D", markerfacecolor="black",
                                       markersize=5))
        for patch, colour in zip(bp["boxes"], box_colours):
            patch.set_facecolor(colour)
            patch.set_alpha(0.5)
    ax.axhline(selected_datum, color="black", linewidth=1.5, linestyle=":")
    ax.set_ylabel("Datum depth (m)", fontsize=11)
    ax.set_title("Min β₃-significant datum by cluster", fontsize=13)
    ax.grid(alpha=0.3, axis="y")
    ax.tick_params(axis="x", rotation=15)

    # ---------- Bottom-right: R²-max boxplot ----------
    ax = axes[1, 1]
    box_data, box_labels, box_colours = [], [], []
    for cid in cids:
        sub = valid_r[valid_r.Cluster == cid]["max_R2_datum"].dropna()
        if len(sub) > 0:
            box_data.append(sub.values)
            box_labels.append(CLUSTER_LABELS.get(cid, f"C{cid}"))
            box_colours.append(CLUSTER_COLOURS.get(cid, "#888888"))
    if box_data:
        bp = ax.boxplot(box_data, tick_labels=box_labels, patch_artist=True,
                        widths=0.6, showmeans=True,
                        meanprops=dict(marker="D", markerfacecolor="black",
                                       markersize=5))
        for patch, colour in zip(bp["boxes"], box_colours):
            patch.set_facecolor(colour)
            patch.set_alpha(0.5)
    ax.axhline(selected_datum, color="black", linewidth=1.5, linestyle=":")
    ax.set_ylabel("Datum depth (m)", fontsize=11)
    ax.set_title("R²-maximising datum by cluster", fontsize=13)
    ax.grid(alpha=0.3, axis="y")
    ax.tick_params(axis="x", rotation=15)

    plt.tight_layout()
    render_figure(plt.gcf(), out_path)
    plt.close()
    saved(f"{out_path.name}")


# ==========================================================================
# SPATIAL DATUM MAPS (using map_utils.plot_metric_map)
# ==========================================================================

def datum_confound_diagnostics(optimal_df: pd.DataFrame,
                                wells_clean: pd.DataFrame,
                                locs_clean: pd.DataFrame,
                                well_col_lookup: dict[str, str]
                                ) -> pd.DataFrame:
    """
    Quantify the confounding of the per-well R²-maximising datum with local
    mean water-table depth.

    The R²-max datum deepens westward across the network, which invites reading
    it as a proxy for a west-dipping impermeable base. It is not one. The datum
    is bounded below by the mean water table (the drainage term is undefined
    above it), the mean water table is itself deeper in the west, and the
    apparent spatial gradient does not survive control for that depth.

    This function emits the numbers that support that statement so that
    Section 4.7 of the manuscript cites committed pipeline output rather than
    an assertion:

      corr_datum_meandepth   Pearson r and p between the R²-max datum and the
                             per-well mean water-table depth.
      datum_vs_easting       OLS slope of datum on easting (metres of datum per
                             kilometre east) with no control.
      datum_vs_easting_ctrl  The same slope with mean water-table depth entered
                             as a covariate. Collapse of this term is the
                             result of interest.
      datum_vs_elevation     OLS slope of the R²-max datum expressed as an
                             elevation on ground elevation: 0 for a fixed
                             absolute base, 1 for a surface-following base.
      below_mean_wt          Count of wells whose optimum lies below their own
                             mean water table, with the exception named.

    Depths are positive downward from ground level, matching the datum sweep.
    """
    opt = optimal_df.copy()
    opt["_n"] = opt["well"].apply(normalize_well_name)

    # Per-well mean water-table depth (positive downward)
    depths = {}
    for _, row in opt.iterrows():
        col = well_col_lookup.get(row["_n"])
        if col is None or col not in wells_clean.columns:
            continue
        series = wells_clean[col].dropna()
        if len(series) < MIN_OBS_PER_WELL:
            continue
        depths[row["_n"]] = -float(series.mean())
    opt["mean_wt_depth"] = opt["_n"].map(depths)

    loc = locs_clean.copy()
    loc["_n"] = loc["Match_ID"].apply(normalize_well_name)
    opt = opt.merge(loc[["_n", "E", "ground_elev_m"]], on="_n", how="left")

    d = opt.dropna(subset=["max_R2_datum", "mean_wt_depth", "E"]).copy()
    if len(d) < 10:
        warn("Too few wells for datum confound diagnostics — block skipped")
        return pd.DataFrame()

    d["E_km"] = (d["E"] - d["E"].mean()) / 1000.0

    rows = []

    def _add(block, metric, value, n, unit):
        rows.append({"block": block, "metric": metric,
                     "value": round(float(value), 6), "n": int(n), "unit": unit})

    r, pv = scipy_stats.pearsonr(d["max_R2_datum"], d["mean_wt_depth"])
    _add("corr_datum_meandepth", "r", r, len(d), "Pearson r")
    _add("corr_datum_meandepth", "p", pv, len(d), "p")

    f1 = sm.OLS(d["max_R2_datum"], sm.add_constant(d[["E_km"]])).fit()
    _add("datum_vs_easting", "slope_m_per_km", f1.params["E_km"], len(d), "m/km")
    _add("datum_vs_easting", "p", f1.pvalues["E_km"], len(d), "p")
    _add("datum_vs_easting", "r2", f1.rsquared, len(d), "-")

    f2 = sm.OLS(d["max_R2_datum"],
                sm.add_constant(d[["E_km", "mean_wt_depth"]])).fit()
    _add("datum_vs_easting_ctrl", "slope_m_per_km", f2.params["E_km"], len(d), "m/km")
    _add("datum_vs_easting_ctrl", "p", f2.pvalues["E_km"], len(d), "p")
    _add("datum_vs_easting_ctrl", "p_mean_wt_depth",
         f2.pvalues["mean_wt_depth"], len(d), "p")
    _add("datum_vs_easting_ctrl", "r2", f2.rsquared, len(d), "-")

    # Fixed elevation or surface-following base? Each well's R²-max datum as an
    # ELEVATION (ground − depth) regressed on its ground elevation: a fixed
    # absolute base predicts slope 0, a base that follows the surface slope 1.
    # report8 §3.4.1 quotes this slope; until v1.17.0 it was typed by hand.
    g = d.dropna(subset=["ground_elev_m"])
    if len(g) >= 10:
        f3 = sm.OLS(g["ground_elev_m"] - g["max_R2_datum"],
                    sm.add_constant(g[["ground_elev_m"]])).fit()
        _add("datum_vs_elevation", "slope_base_on_ground",
             f3.params["ground_elev_m"], len(g), "m/m")
        _add("datum_vs_elevation", "p", f3.pvalues["ground_elev_m"], len(g), "p")
        _add("datum_vs_elevation", "r2", f3.rsquared, len(g), "-")
        _add("datum_vs_elevation", "ground_elev_range_m",
             g["ground_elev_m"].max() - g["ground_elev_m"].min(), len(g), "m")
    else:
        warn("Too few wells with a ground elevation for the datum-frame slope")
    below = d["max_R2_datum"] > d["mean_wt_depth"]
    _add("below_mean_wt", "n_below", int(below.sum()), len(d), "wells")
    _add("below_mean_wt", "n_total", len(d), len(d), "wells")
    for _, ex in d[~below].iterrows():
        rows.append({"block": "below_mean_wt",
                     "metric": f"exception_{ex['well']}_pvalue_beta_3_at_max",
                     "value": round(float(ex["pvalue_beta_3_at_max"]), 6)
                     if pd.notna(ex["pvalue_beta_3_at_max"]) else np.nan,
                     "n": len(d), "unit": "p"})

    result("Datum vs mean water-table depth",
           f"r={r:+.3f}; easting slope {f1.params['E_km']:+.3f} m/km "
           f"(p={f1.pvalues['E_km']:.4f}) -> {f2.params['E_km']:+.3f} m/km "
           f"(p={f2.pvalues['E_km']:.3f}) with depth controlled")
    result("Optimum below mean water table",
           f"{int(below.sum())}/{len(d)} wells")

    return pd.DataFrame(rows)


def _invariant_from(depths: np.ndarray, ok: np.ndarray) -> float:
    """
    The shallowest swept datum from which a per-depth condition holds at
    EVERY deeper datum, the deepest included. `depths` ascending, `ok` the
    condition at each. NaN when the condition fails at the deepest datum
    itself (there is then no such onset).
    """
    if len(depths) == 0 or not bool(ok[-1]):
        return np.nan
    onset = depths[-1]
    for d, flag in zip(depths[::-1], ok[::-1]):
        if not bool(flag):
            break
        onset = d
    return float(onset)


def datum_invariance_summary(sens_df: pd.DataFrame,
                             part_df: pd.DataFrame,
                             mb_df: pd.DataFrame,
                             well_opt_df: pd.DataFrame) -> pd.DataFrame:
    """
    The datum sweep summarised per cluster (T-74, v1.16.0). Nothing here is
    fitted afresh: every value is read off the four sweep products already in
    memory — 03_08 (sens_df: β, p, R², AIC per swept datum and centroid),
    03_12 (part_df: fitted drainage flux per swept datum and centroid), 03_16
    (mb_df: the Model B centroid rows) and 03_09 (well_opt_df: per-well
    optimal datums) — and the swept grid is the one those products carry.

    One row per cluster, plus a Cluster = 0 "all clusters" row for the
    network-wide invariance onsets. Per cluster:

      * aic_optimal_datum_m — the swept datum minimising the centroid AIC;
        R2 / AIC there and at DRAINAGE_DATUM, and their differences
        (delta_R2_datum_vs_optimum ≤ 0, delta_AIC_datum_vs_optimum ≥ 0: the
        fit cost of the shared datum against the cluster's own optimum).
      * beta_3 and the fitted drainage flux at DRAINAGE_DATUM against their
        values at the deepest swept datum (DATUM_SWEEP_MAX_M), with
        flux_fraction_of_deepest = flux(datum) / flux(deepest); the plateau
        onsets flux_frac_ge_80pct_from_m / flux_frac_ge_90pct_from_m are the
        shallowest datum from which that fraction stays ≥ 0.8 / ≥ 0.9 at
        every deeper datum.
      * model_b_zero_drainage_level_m — the level (m below ground) at which
        Model B's fitted drainage α − β₃·(D + h) is zero, D − α_B/β₃_B: the
        datum the freed intercept implies, set beside the AIC optimum as
        model_b_minus_aic_optimum_m.
      * the spread of the per-well R²-max datum in the cluster (median, min,
        max), the largest and median R² gain over the shared datum, n_wells.

    All-clusters row only (NaN elsewhere): beta3_order_invariant_from_m and
    flux_order_invariant_from_m, the shallowest datum from which the ranking
    of the clusters by β₃ / by drainage flux is the same at every deeper datum;
    beta3_order_at_datum, that ranking at DRAINAGE_DATUM as "1>2>3>5>4"; and
    all_beta3_pos_sig_from_m, the shallowest datum from which every cluster's
    β₃ is positive with p < 0.05 at every deeper datum — the DRAINAGE_DATUM
    selection rule re-derived from the sweep.
    """
    depths = np.array(sorted(sens_df["ref_depth"].unique()), dtype=float)
    d_datum = round(float(DRAINAGE_DATUM), 1)
    d_deep = round(float(DATUM_SWEEP_MAX_M), 1)
    if not np.isclose(depths, d_datum).any():
        warn(f"DRAINAGE_DATUM ({DRAINAGE_DATUM} m) is not on the swept grid; "
             "03_18 at-datum columns will be NaN")
    if not np.isclose(depths, d_deep).any():
        warn(f"DATUM_SWEEP_MAX_M ({DATUM_SWEEP_MAX_M} m) is not in the sweep; "
             "03_18 at-deepest columns will be NaN")

    def _at(df: pd.DataFrame, depth: float, col: str) -> float:
        hit = df[np.isclose(df["ref_depth"].astype(float), depth)]
        return float(hit[col].iloc[0]) if len(hit) and pd.notna(hit[col].iloc[0]) else np.nan

    # Per-depth β₃ / flux tables, clusters as columns, ascending depth.
    b3_wide = (sens_df.pivot(index="ref_depth", columns="Cluster",
                             values="beta_3_drainage").sort_index())
    flux_wide = (part_df.pivot(index="ref_depth", columns="Cluster",
                               values="drainage_flux_m_month").sort_index())
    b3_wide.index = b3_wide.index.astype(float)
    flux_wide.index = flux_wide.index.astype(float)

    mb_cent = mb_df[mb_df["level"] == "centroid"].set_index("Cluster")

    rows = []
    for cid in sorted(sens_df["Cluster"].unique()):
        cid = int(cid)
        sub = sens_df[sens_df["Cluster"] == cid].sort_values("ref_depth")
        psub = part_df[part_df["Cluster"] == cid].sort_values("ref_depth")
        wsub = well_opt_df[well_opt_df["Cluster"] == cid]

        aic_ok = sub.dropna(subset=["AIC"])
        d_opt = (round(float(aic_ok.loc[aic_ok["AIC"].idxmin(), "ref_depth"]), 1)
                 if len(aic_ok) else np.nan)

        r2_opt, r2_dat = _at(sub, d_opt, "R2"), _at(sub, d_datum, "R2")
        aic_opt, aic_dat = _at(sub, d_opt, "AIC"), _at(sub, d_datum, "AIC")
        b3_dat, b3_deep = _at(sub, d_datum, "beta_3_drainage"), _at(sub, d_deep, "beta_3_drainage")
        fl_dat = _at(psub, d_datum, "drainage_flux_m_month")
        fl_deep = _at(psub, d_deep, "drainage_flux_m_month")

        # Flux fraction vs the deepest swept datum, at every swept datum.
        pdepths = psub["ref_depth"].astype(float).to_numpy()
        frac = psub["drainage_flux_m_month"].to_numpy(dtype=float) / fl_deep \
            if np.isfinite(fl_deep) and fl_deep != 0 else np.full(len(psub), np.nan)
        frac_ok = np.isfinite(frac)
        ge80 = _invariant_from(pdepths, frac_ok & (frac >= 0.8))
        ge90 = _invariant_from(pdepths, frac_ok & (frac >= 0.9))

        if cid in mb_cent.index:
            a_b = float(mb_cent.loc[cid, "alpha_B"])
            b3_b = float(mb_cent.loc[cid, "beta_3_B"])
            d_b = float(mb_cent.loc[cid, "drainage_datum_m"])
            zero_lvl = (d_b - a_b / b3_b) if (np.isfinite(b3_b) and b3_b != 0) else np.nan
        else:
            zero_lvl = np.nan

        rows.append({
            "Cluster": cid,
            "Cluster_Label": CLUSTER_LABELS.get(cid, f"C{cid}"),
            "datum_sweep_min_m": DATUM_SWEEP_MIN_M,
            "datum_sweep_max_m": DATUM_SWEEP_MAX_M,
            "datum_sweep_step_m": DATUM_SWEEP_STEP_M,
            "drainage_datum_m": DRAINAGE_DATUM,
            "aic_optimal_datum_m": d_opt,
            "R2_at_optimum": r2_opt,
            "R2_at_datum": r2_dat,
            "delta_R2_datum_vs_optimum": r2_dat - r2_opt,
            "AIC_at_optimum": aic_opt,
            "AIC_at_datum": aic_dat,
            "delta_AIC_datum_vs_optimum": aic_dat - aic_opt,
            "beta_3_at_datum": b3_dat,
            "beta_3_at_deepest": b3_deep,
            "flux_at_datum_m_month": fl_dat,
            "flux_at_deepest_m_month": fl_deep,
            "flux_fraction_of_deepest": (fl_dat / fl_deep
                                         if np.isfinite(fl_deep) and fl_deep != 0 else np.nan),
            "flux_frac_ge_80pct_from_m": ge80,
            "flux_frac_ge_90pct_from_m": ge90,
            "model_b_zero_drainage_level_m": zero_lvl,
            "model_b_minus_aic_optimum_m": zero_lvl - d_opt,
            "well_median_max_R2_datum_m": float(wsub["max_R2_datum"].median()) if len(wsub) else np.nan,
            "well_min_max_R2_datum_m": float(wsub["max_R2_datum"].min()) if len(wsub) else np.nan,
            "well_max_max_R2_datum_m": float(wsub["max_R2_datum"].max()) if len(wsub) else np.nan,
            "well_max_R2_gain": float(wsub["R2_gain_max_vs_uniform"].max()) if len(wsub) else np.nan,
            "well_median_R2_gain": float(wsub["R2_gain_max_vs_uniform"].median()) if len(wsub) else np.nan,
            "n_wells": int(len(wsub)),
            "beta3_order_invariant_from_m": np.nan,
            "flux_order_invariant_from_m": np.nan,
            "beta3_order_at_datum": "",
            "all_beta3_pos_sig_from_m": np.nan,
        })

    # ---- All-clusters row: ranking invariance and the selection rule ----
    def _order(wide: pd.DataFrame, depth: float) -> tuple:
        r = wide.loc[np.isclose(wide.index.to_numpy(), depth)]
        if len(r) == 0 or r.iloc[0].isna().any():
            return ()
        return tuple(int(c) for c in r.iloc[0].sort_values(ascending=False).index)

    def _order_invariant_from(wide: pd.DataFrame) -> float:
        wd = wide.index.to_numpy(dtype=float)
        ref = _order(wide, wd[-1])
        if not ref:
            return np.nan
        ok = np.array([_order(wide, d) == ref for d in wd], dtype=bool)
        return _invariant_from(wd, ok)

    valid_by_depth = (sens_df.groupby("ref_depth")
                      .agg(all_pos=("beta_3_positive", "all"),
                           all_sig=("beta_3_sig", "all"))
                      .sort_index())
    vd = valid_by_depth.index.to_numpy(dtype=float)
    all_valid = (valid_by_depth["all_pos"] & valid_by_depth["all_sig"]).to_numpy()

    order_at_datum = _order(b3_wide, d_datum)
    all_row = {k: np.nan for k in rows[0]} if rows else {}
    all_row.update({
        "Cluster": 0,
        "Cluster_Label": "all clusters",
        "datum_sweep_min_m": DATUM_SWEEP_MIN_M,
        "datum_sweep_max_m": DATUM_SWEEP_MAX_M,
        "datum_sweep_step_m": DATUM_SWEEP_STEP_M,
        "drainage_datum_m": DRAINAGE_DATUM,
        "n_wells": int(len(well_opt_df)),
        "beta3_order_invariant_from_m": _order_invariant_from(b3_wide),
        "flux_order_invariant_from_m": _order_invariant_from(flux_wide),
        "beta3_order_at_datum": ">".join(str(c) for c in order_at_datum),
        "all_beta3_pos_sig_from_m": _invariant_from(vd, all_valid),
    })
    rows.append(all_row)
    return pd.DataFrame(rows)


def make_well_datum_maps(optimal_df: pd.DataFrame,
                          locs_clean: pd.DataFrame,
                          selected_datum: float) -> None:
    """
    Two publication-quality spatial maps of per-well optimal datums:
      1. R²-maximising datum per well
      2. R² gain from per-well optimisation vs uniform datum

    Uses plot_metric_map from map_utils for DEM background, KML overlays,
    and cluster-shape markers. Degrades gracefully if DEM/KML files are absent.

    Report destination: Section 3.4 (SSM methods, displacement datum justification).
    """
    try:
        from utils.map_utils import plot_metric_map
    except ImportError:
        warn("map_utils not available — skipping spatial datum maps.")
        return

    if not DATA_DIR.exists():
        warn(f"Data directory {DATA_DIR} not found — skipping spatial datum maps.")
        return

    # Merge well locations with optimal datums
    opt = optimal_df.copy()
    opt["_n"] = opt["well"].apply(normalize_well_name)
    loc = locs_clean.copy()
    loc["_n"] = loc["Match_ID"].apply(normalize_well_name)
    merged = opt.merge(loc[["_n", "E", "N"]], on="_n", how="left")
    merged = merged.dropna(subset=["E", "N"])
    map_df = merged.rename(columns={"E": "Easting", "N": "Northing",
                                     "Cluster": "Cluster_ID"})

    if map_df.empty:
        warn("No wells with locations — skipping spatial datum maps.")
        return

    # Map 1: R²-maximising datum
    out1 = DIR_03 / "03_10_well_datum_r2max_map.png"
    plot_metric_map(
        map_df, "max_R2_datum",
        title="Per-Well R²-Maximising Drainage Datum (m below ground)",
        output_path=out1, cmap="RdYlBu",
        data_dir=DATA_DIR, vmin=0.5, vmax=5.0,
    )
    saved(f"{out1.name}")

    # Map 2: R² gain vs uniform datum
    out2 = DIR_03 / "03_10_well_r2_gain_map.png"
    plot_metric_map(
        map_df, "R2_gain_max_vs_uniform",
        title=f"R² Gain: Per-Well Optimal vs Uniform {selected_datum} m Datum",
        output_path=out2, cmap="RdYlGn",
        data_dir=DATA_DIR, vmin=-0.02, vmax=0.10,
    )
    saved(f"{out2.name}")


# ==========================================================================
# SUMMARY TABLE + FIGURE
# ==========================================================================

def build_summary_table(mech_df: pd.DataFrame,
                         boot_df: pd.DataFrame,
                         cluster_df: pd.DataFrame) -> pd.DataFrame:
    """
    Headline per-cluster summary. Merges centroid mechanistic table with
    bootstrap CIs and the amplitude-heterogeneity flag.

    Columns:
        Cluster, Cluster_Label, Block, n_wells,
        beta_1..3 (centroid),  LCSC_percent (centroid),
        beta_1_lo, beta_1_hi, LCSC_lo, LCSC_hi (bootstrap),
        R2, beta_1_frac_positive,
        amplitude_heterogeneous, post2018_amp_lo_m, post2018_amp_hi_m.
    """
    counts = (pd.to_numeric(cluster_df["Cluster"], errors="coerce")
              .dropna().astype(int).value_counts()
              .rename_axis("Cluster").rename("n_wells").reset_index())

    m = mech_df.copy()
    m = m.merge(counts, on="Cluster", how="left")
    m["Block"] = m["Cluster"].map(BLOCK_MAP)

    b = boot_df[[
        "Cluster", "beta_1_lo", "beta_1_hi",
        "LCSC_lo", "LCSC_hi", "beta_1_frac_positive",
    ]].rename(columns={
        "beta_1_lo": "beta_1_boot_lo",
        "beta_1_hi": "beta_1_boot_hi",
        "LCSC_lo":   "LCSC_boot_lo",
        "LCSC_hi":   "LCSC_boot_hi",
    })
    m = m.merge(b, on="Cluster", how="left")

    cluster_ids = sorted(m["Cluster"].astype(int).unique())
    amp_het = load_amplitude_heterogeneity(cluster_ids, cluster_df)
    het_rows = []
    for cid, (het, lo, hi) in amp_het.items():
        het_rows.append({"Cluster": cid,
                         "amplitude_heterogeneous": het,
                         "post2018_amp_lo_m": lo,
                         "post2018_amp_hi_m": hi})
    m = m.merge(pd.DataFrame(het_rows), on="Cluster", how="left")

    col_order = [
        "Cluster", "Cluster_Label", "Block", "n_wells",
        "beta_1_recharge", "beta_1_boot_lo", "beta_1_boot_hi", "pvalue_beta_1",
        "beta_2_atmospheric_draw", "pvalue_beta_2",
        "beta_3_drainage", "pvalue_beta_3",
        "R2",
        "LCSC_percent", "LCSC_boot_lo", "LCSC_boot_hi",
        "beta_1_frac_positive",
        "amplitude_heterogeneous", "post2018_amp_lo_m", "post2018_amp_hi_m",
        "n",
        # 1.31.0 (D-332): Model B's own terms, and Model A beside it
        "alpha", "pvalue_alpha", "implied_datum_m", "beta_3_bound_binds",
        "se_alpha", "corr_alpha_beta_3",                                  # 1.32.0
        "beta_1_recharge_model_a", "beta_2_atmospheric_draw_model_a", "beta_3_drainage_model_a",
        "R2_model_a", "LCSC_percent_model_a",
    ]
    col_order = [c for c in col_order if c in m.columns]
    return m[col_order].sort_values("Cluster").reset_index(drop=True)


def make_signatures_figure(mech_df: pd.DataFrame,
                            boot_df: pd.DataFrame,
                            out_path) -> None:
    """3-panel beta bar chart with bootstrap CI error bars."""
    df = mech_df.merge(
        boot_df[["Cluster", "beta_1_lo", "beta_1_hi",
                 "beta_2_lo", "beta_2_hi",
                 "beta_3_lo", "beta_3_hi"]],
        on="Cluster", how="left",
    ).sort_values("Cluster")

    cids = df["Cluster"].astype(int).tolist()
    labels = [CLUSTER_LABELS.get(c, f"C{c}") for c in cids]
    colors = [CLUSTER_COLOURS.get(c, "#888888") for c in cids]

    fig, axes = plt.subplots(1, 3, figsize=(15, 6), dpi=300)
    fig.suptitle("State-Space Mechanistic Signatures by Hydrogeological Cluster",
                 fontsize=18, fontweight="bold", y=1.02)

    panels = [
        ("beta_1_recharge", "beta_1_lo", "beta_1_hi",
         r"Recharge Sensitivity ($\beta_1$)", "Water table rise per mm rain"),
        ("beta_2_atmospheric_draw", "beta_2_lo", "beta_2_hi",
         r"Atmospheric Draw ($\beta_2$)",     "Water table drop per mm PET"),
        ("beta_3_drainage", "beta_3_lo", "beta_3_hi",
         r"Internal Drainage ($\beta_3$)",    "Proportional decay rate"),
    ]

    for ax, (col, lo_col, hi_col, title, ylabel) in zip(axes, panels):
        vals = df[col].values.astype(float)
        lo = df[lo_col].values.astype(float)
        hi = df[hi_col].values.astype(float)
        # Error bars are distances from centre, not absolute bounds.
        yerr_lo = np.where(np.isfinite(lo), vals - lo, 0)
        yerr_hi = np.where(np.isfinite(hi), hi - vals, 0)
        ax.bar(labels, vals, color=colors, edgecolor="black",
               linewidth=1.0, zorder=3,
               yerr=[yerr_lo, yerr_hi], capsize=5, ecolor="black")
        ax.axhline(0, color="black", linewidth=0.8, linestyle="-", alpha=0.7)
        ax.set_title(title, fontsize=14, pad=10)
        ax.set_ylabel(ylabel, fontsize=12)
        ax.grid(axis="y", linestyle="--", alpha=0.6, zorder=0)
        ax.tick_params(axis="x", rotation=25)
        ax.set_facecolor("#f8f9fa")
        for i, v in enumerate(vals):
            if np.isfinite(v):
                offset = (hi[i] - lo[i]) * 0.05 if np.isfinite(hi[i]) and \
                         np.isfinite(lo[i]) else abs(v) * 0.05 + 1e-6
                ax.text(i, v + np.sign(v) * offset if v != 0 else offset,
                        f"{v:.3f}", ha="center",
                        va="bottom" if v >= 0 else "top",
                        fontsize=9, fontweight="bold")

    plt.tight_layout()
    render_figure(plt.gcf(), out_path)
    plt.close()
    saved(f"{out_path.name}")


# ==========================================================================
# REGIONAL AVERAGE EXPORTS
# ==========================================================================

def export_regional_averages(centroids: dict[int, pd.Series],
                              climate: pd.DataFrame,
                              master_df: pd.DataFrame) -> None:
    """
    Build the cluster-centroid + per-block average hydrograph export.

    Under the Option-A partition, each cluster is its own block (C1 Lake is
    reported separately per Martin's call, not folded into Eastern Block).
    So the block columns are simple aliases of the cluster columns, with
    readable names.
    """
    df_export = pd.DataFrame({f"C{cid}": centroids[cid]
                              for cid in sorted(centroids)})
    df_export.index.name = "Date"

    # One block per cluster under Option A — names from BLOCK_MAP.
    for cid, block_name in BLOCK_MAP.items():
        c_col = f"C{cid}"
        if c_col in df_export.columns:
            # Sanitise the block name for use as a column name (spaces -> _)
            df_export[block_name.replace(" ", "_")] = df_export[c_col]

    # Final manuscript LCSC print — per cluster now, not per merged block.
    master_df = master_df.copy()
    master_df["Block"] = pd.to_numeric(master_df["Cluster"],
                                        errors="coerce").map(BLOCK_MAP)
    block_stats = master_df.groupby("Block")["LCSC_Regression_Percent"]\
                            .mean().sort_index()
    print("\n" + "=" * 50)
    print("   FINAL MANUSCRIPT LCSC PERCENTAGES")
    print("=" * 50)
    for block, val in block_stats.items():
        if pd.notna(block):
            print(f" {block:16s} : {val:.1f}%")
    print("=" * 50)

    # OUTER, not left (T-33, D-171). df_export is indexed on the cluster
    # CENTROIDS, which exist only for months with dipwell readings. A left join
    # therefore DROPPED THE CLIMATE of any month nobody measured: 2005-06 and
    # 2022-12 vanished from this file entirely — 250 rows where the span needs
    # 252 — and 2022-12 carried 91.8 mm of rain. Both months are present in the
    # raw RAF Valley record and in 01_climate.csv, so nothing was ever missing
    # upstream; it was lost here. Anything iterating months from this file
    # inherited the hole, including the flood work's climate loader.
    #
    # The cluster columns are NaN in such a month, which is correct and honest:
    # there is no observed head to report. Consumers that need a complete
    # climate series should prefer 01_climate.csv (D-171); this file remains a
    # WELL-INDEXED frame that also carries climate.
    # ... BUT CLIPPED TO THE CENTROIDS' OWN SPAN. A bare outer join brought in the
    # WHOLE climate record — 01_climate.csv begins in 1930-12, so the file went
    # from 250 rows to 1,143, with 893 of them carrying climate and no head at
    # all. Measured 2026-09-16, on the first run after the outer join went in:
    # that is a far worse fault than the two months it was meant to recover,
    # because Script 14 fits climate TRENDS on this file and Script 16 sums its
    # P and PET. The intent was never "every month of climate ever recorded" but
    # "every month of the STUDY PERIOD, whether or not a well was read". So the
    # climate is clipped to the centroid span before the join, which recovers
    # 2005-06 and 2022-12 and nothing else.
    clim = climate[["P_m", "PET"]]
    if len(df_export.index):
        lo, hi = df_export.index.min(), df_export.index.max()
        clim = clim[(clim.index >= lo) & (clim.index <= hi)]
    df_export = df_export.join(clim, how="outer")
    df_export = df_export.sort_index()
    df_export = df_export.rename(columns={"P_m": "P_mm", "PET": "PET_mm"})
    df_export["P_mm"]   *= 1000
    df_export["PET_mm"] *= 1000
    df_export.to_csv(INT_REGIONAL_AVG)
    saved(f"{INT_REGIONAL_AVG.name}")


def _model_b_count_report_numbers(rpt, master_df: pd.DataFrame) -> None:
    """1.31.0 (D-332): the per-well Model B fits (comparison window, 03_master_data) whose beta_3 sits at
    the bound MODEL_B_BETA3_MIN, and those whose implied drainage base DRAINAGE_DATUM - alpha/beta_3 is
    not below ground (left out of the forward uses downstream, as Scripts 39 and 44 do; coefficients kept)."""
    _n = len(master_df)
    bind = master_df["beta_3_bound_binds"].fillna(False).astype(bool)
    above = pd.to_numeric(master_df["implied_datum_m"], errors="coerce") <= 0
    rpt.add("model_b_n_wells_beta3_bound", int(bind.sum()), unit="wells",
            note=f"reference wells whose Model B beta_3 sits at the lower bound {MODEL_B_BETA3_MIN} "
                 f"(comparison window, 03_master_data; of {_n}); fit kept")
    # 1.36.0 (D-373; Martin 2026-12-10, "Paper M version 1-7.1 should report the 0001 limit"): the bound itself,
    # so Paper M section 3.2 quotes it as a field rather than as typed text.
    rpt.add("model_b_beta3_min", float(MODEL_B_BETA3_MIN), unit="per month",
            note="lower bound on Model B's beta_3 (config MODEL_B_BETA3_MIN; model_utils fit_ssm refits with "
                 "beta_3 held there when the least-squares estimate falls below it); D-332")
    rpt.add("model_b_n_wells_base_above_ground", int(above.sum()), unit="wells",
            note=f"reference wells whose Model B implied drainage base (DRAINAGE_DATUM - alpha/beta_3) is "
                 f"not below ground, of {_n}: "
                 + (", ".join(master_df.loc[above, "Name_Original"].astype(str)) or "none")
                 + "; coefficients published, left out of forward uses")


def _open_dune_r2_report_numbers(rpt, master_df: pd.DataFrame) -> None:
    """1.27.0: the spread of per-well SSM R2 across the open-dune wells (clusters not in
    FOREST_CIDS), at config.R2_SPREAD_PCTL, with the well count and the full range; the
    comparison-window fits of 03_master_data (report9 SS4.9.2)."""
    _c = pd.to_numeric(master_df["Cluster"], errors="coerce")
    r2 = pd.to_numeric(master_df.loc[_c.notna() & ~_c.isin(FOREST_CIDS), "Model_R2"],
                       errors="coerce").dropna()
    if r2.empty:
        return
    lo, hi = R2_SPREAD_PCTL
    _n = f"per-well SSM R2 (comparison window, 03_master_data) over the {len(r2)} open-dune wells (clusters not in FOREST_CIDS)"
    rpt.add("open_dune_r2_n_wells", int(len(r2)), unit="wells", note=_n)
    rpt.add(f"open_dune_r2_p{lo}", float(r2.quantile(lo / 100)), unit="", note=f"{lo}th percentile of {_n}")
    rpt.add(f"open_dune_r2_p{hi}", float(r2.quantile(hi / 100)), unit="", note=f"{hi}th percentile of {_n}")
    rpt.add("open_dune_r2_min", float(r2.min()), unit="", note=f"minimum of {_n}")
    rpt.add("open_dune_r2_max", float(r2.max()), unit="", note=f"maximum of {_n}")


def warren_open_dune_fit(cluster_df: pd.DataFrame, wells_filled: pd.DataFrame,
                         well_col_lookup: dict[str, str],
                         climate: pd.DataFrame) -> pd.DataFrame:
    """
    The film's one rule (T-129, D-289; 1.30.0 D-332): Model B - the free-intercept form,
    Model A at the datum DRAINAGE_DATUM - alpha/beta_3 - full record, HEADLINE_LAG, fitted
    to the MEDIAN hydrograph of EVERY member well of config.FILM_WARREN_CLUSTERS (Martin,
    2026-11-12: "the hindcast film should be a special version of model b that is based on
    the median of the warren"). Pooled over wells, not over the cluster centroids, so each
    well counts once. Built from the dry-filled frame the cluster centroids use (D-281).
    Until 1.30.0 it was Model A on the MEAN of the same wells.

    Also carries the seed Script 47 starts its run from: the mean over years of the
    median hydrograph's minimum across HINDCAST_SEED_MONTHS. One row.
    """
    cl = pd.to_numeric(cluster_df["Cluster"], errors="coerce")
    members = cluster_df.loc[cl.isin(FILM_WARREN_CLUSTERS), "Match_ID"].astype(str)
    cols = [well_col_lookup.get(normalize_well_name(w)) for w in members]
    cols = [c for c in cols if c is not None]
    median_h = wells_filled[cols].median(axis=1)          # 1.30.0: the median hydrograph (was the mean)
    fit = fit_ssm_intercept(median_h, climate, start=RECORD_FIT_START, lag=HEADLINE_LAG, window=None)   # 1.30.0: Model B (was A)
    c = median_h.dropna()
    seed_months = c[c.index.month.isin(HINDCAST_SEED_MONTHS)]
    seed = float(seed_months.groupby(seed_months.index.year).min().mean())
    row = {"clusters": "+".join(f"C{k}" for k in FILM_WARREN_CLUSTERS),
           "n_wells": len(cols), "form": "model_b_median", "drainage_datum_m": DRAINAGE_DATUM,
           "seed_level_m": seed}
    keys = ("alpha", "pvalue_alpha", "beta_1_recharge", "pvalue_beta_1", "beta_2_atmospheric_draw",
            "pvalue_beta_2", "beta_3_drainage", "pvalue_beta_3", "R2")
    if fit is None:
        row.update({k: np.nan for k in keys})
        row.update({"implied_datum_m": np.nan, "beta_3_bound_binds": False,
                    "n": 0, "fit_start": "", "fit_end": ""})
    else:
        fs, fe = _fit_span(fit)
        row.update({k: fit[k] for k in keys})
        # Model B is Model A at the datum DRAINAGE_DATUM - alpha/beta_3 (utils/hindcast_utils.py)
        row["implied_datum_m"] = DRAINAGE_DATUM - fit["alpha"] / fit["beta_3_drainage"]
        row["beta_3_bound_binds"] = bool(fit.get("beta_3_bound_binds", False))
        row.update({"n": fit["n"], "fit_start": fs, "fit_end": fe})
    return pd.DataFrame([row])


def _warren_report_numbers(rpt, warren_df: pd.DataFrame) -> None:
    """1.29.0: the film's one rule (03_22), for Paper M and the film's method slide."""
    r = warren_df.iloc[0]
    _n = (f"Model B (free intercept), full record, on the median hydrograph of every member well of "
          f"{r['clusters']} (03_22, T-129; D-332)")
    rpt.add("warren_open_beta_1", float(r["beta_1_recharge"]), unit="", note=f"beta_1, {_n}")
    rpt.add("warren_open_beta_2", float(r["beta_2_atmospheric_draw"]), unit="", note=f"beta_2, {_n}")
    rpt.add("warren_open_beta_3", float(r["beta_3_drainage"]), unit="/month", note=f"beta_3, {_n}")
    rpt.add("warren_open_r2", float(r["R2"]), unit="", note=f"R2, {_n}")
    rpt.add("warren_open_n_wells", int(r["n_wells"]), unit="wells", note=f"member wells, {_n}")
    rpt.add("warren_open_n_months", int(r["n"]), unit="months", note=f"months fitted, {_n}")
    rpt.add("warren_open_alpha", float(r["alpha"]), unit="m/month", note=f"intercept alpha, {_n}")
    rpt.add("warren_open_implied_datum", float(r["implied_datum_m"]), unit="m",
            note=f"implied drainage base DRAINAGE_DATUM - alpha/beta_3 below ground, {_n}")


def _t96_report_numbers(rpt, master_df: pd.DataFrame, sens_df: pd.DataFrame,
                        inv_df: pd.DataFrame, well_opt_df: pd.DataFrame,
                        well_mean_aod: pd.Series, cluster_df: pd.DataFrame) -> None:
    """The T-96 emit-list rows (1.21.0): quantities the documents quote that were
    column statistics or hand arithmetic on this script's own frames. Added to the
    same accumulator as C{n}_mean_elevation_aod, so 03_report_numbers.csv stays the
    one writer.

    - datum_R2_span_admissible (per cluster) and its maximum: the change in centroid
      R² across the admissible datum range — from the all-clusters
      all_beta3_pos_sig_from_m of 03_18 (the selection rule's lower bound) to the
      deepest swept datum (report8 §3.4 "spans at most about 0.09").
    - well_median_max_R2_datum_network / well_median_R2_gain_network: the
      all-clusters medians 03_18 leaves blank (report9 §4.9.1 "1.45 m", "0.014").
    - cluster_well_median_beta_1_recharge / _beta_2_atmospheric_draw / _beta_3_drainage per cluster
      (report10 §5.6.3, the C4 per-well medians), comparison window (03_master_data).
    - cluster_well_recession_time_min/_median/_max_months per cluster: 1/β₃ over the
      member wells with β₃ > 0 (report10 §5.8.1, "t_r ≈ 8-10 months" at C1).
    - C{n}_mean_elevation_aod_excl_network_min: the mean elevation of the cluster that
      holds the network's lowest-mean well, without that well (report9 §4.2.1,
      "excluding CEH11 ... rises to 9.37 m AOD").
    """
    labels = {int(c): CLUSTER_LABELS.get(int(c), f"C{int(c)}") for c in CLUSTER_LABELS}

    # Admissible-datum R² span
    lo = pd.to_numeric(inv_df.loc[inv_df["Cluster"] == 0, "all_beta3_pos_sig_from_m"],
                       errors="coerce").dropna()
    if len(lo) and not sens_df.empty:
        lo = float(lo.iloc[0])
        hi = float(sens_df["ref_depth"].max())
        win = sens_df[sens_df["ref_depth"] >= lo - 1e-9]
        era = f"datum {lo:g} to {hi:g} m"
        spans = {}
        for cid, g in win.groupby("Cluster"):
            r2 = pd.to_numeric(g["R2"], errors="coerce").dropna()
            if len(r2):
                spans[int(cid)] = float(r2.max() - r2.min())
                rpt.add("datum_R2_span_admissible", spans[int(cid)], unit="",
                        well=labels.get(int(cid), f"C{int(cid)}"), era=era,
                        note=f"max minus min centroid R² over the admissible datum range (03_08, "
                             f"{len(r2)} datums); lower bound = all_beta3_pos_sig_from_m (03_18)")
        if spans:
            cmax = max(spans, key=spans.get)
            rpt.add("datum_R2_span_admissible_max", spans[cmax], unit="",
                    well=labels.get(cmax, f"C{cmax}"), era=era,
                    note="the widest per-cluster datum_R2_span_admissible; the Well cell is the cluster")

    # Network medians of the per-well datum optimisation
    w = well_opt_df.dropna(subset=["max_R2_datum"])
    rpt.add("well_median_max_R2_datum_network", float(w["max_R2_datum"].median()), unit="m",
            note=f"median over all {len(w)} reference wells of the per-well R²-maximizing datum "
                 f"(03_09_well_optimal_datums.csv); the all-clusters cell 03_18 leaves blank")
    g_ = pd.to_numeric(well_opt_df["R2_gain_max_vs_uniform"], errors="coerce").dropna()
    rpt.add("well_median_R2_gain_network", float(g_.median()), unit="",
            note=f"median over all {len(g_)} reference wells of the R² gain of the per-well optimum over "
                 f"the uniform DRAINAGE_DATUM (03_09)")

    # Per-cluster medians of the per-well coefficients, and the per-well recession time
    for cid, g in master_df.groupby("Cluster"):
        lab = labels.get(int(cid), f"C{int(cid)}")
        for col in ("beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage"):   # 1.33.0: beta_3 (report9 NW10 sentence)
            v = pd.to_numeric(g[col], errors="coerce").dropna()
            rpt.add(f"cluster_well_median_{col}", float(v.median()), unit="", well=lab,
                    note=f"median of per-well {col} over the {len(v)} member wells, comparison "
                         f"window (03_master_data.csv)")
        b3 = pd.to_numeric(g["beta_3_drainage"], errors="coerce")
        tr = pd.Series(efold_from_beta3(b3), index=b3.index).dropna()
        if len(tr):
            for stat, val in (("min", tr.min()), ("median", tr.median()), ("max", tr.max())):
                rpt.add(f"cluster_well_recession_time_{stat}_months", float(val), unit="months", well=lab,
                        note=f"{stat} of t_R = -1/ln(1 - beta_3_drainage) over the {len(tr)} member wells with "
                             f"beta_3 > 0 (of {len(b3)}), comparison window (03_master_data.csv)")

    # The cluster that holds the network's lowest-mean well, without it
    if well_mean_aod is not None and len(well_mean_aod):
        wmin = str(well_mean_aod.idxmin())
        memb = cluster_df.assign(_w=cluster_df["Match_ID"].astype(str).map(normalize_well_name))
        hit = memb[memb["_w"] == wmin]
        if len(hit):
            cid = int(pd.to_numeric(hit["Cluster"]).iloc[0])
            # 1.35.0 (D-349 A6): the companion of C{n}_mean_elevation_aod, so over the same cluster-level members
            others = [x for x in memb.loc[(pd.to_numeric(memb["Cluster"]) == cid) & in_cluster_level(memb), "_w"]
                      if x != wmin and x in well_mean_aod.index]
            if others:
                lab = labels.get(cid, f"C{cid}")
                rpt.add(f"C{cid}_mean_elevation_aod_excl_network_min",
                        float(well_mean_aod.loc[others].mean()), unit="m AOD", well=lab,
                        era=f"excluding {wmin}",
                        note=f"C{cid}_mean_elevation_aod without {wmin}, the reference well with the "
                             f"lowest mean water-table elevation ({well_mean_aod.loc[wmin]:.3f} m AOD); "
                             f"n={len(others)} wells")


def export_regional_averages_maod(cluster_df: pd.DataFrame,
                                   climate: pd.DataFrame,
                                   extra: dict | None = None) -> None:
    """maOD cluster-centroid export — unchanged logic from the pre-rebuild
    script. Consumed by Script 21 (forestry scenarios) and other scripts
    needing absolute head values. ``extra`` (1.21.0) carries the frames the
    T-96 report-number rows are computed from (see _t96_report_numbers)."""
    if not INT_WELLS_CLEAN_MAOD.exists():
        warn(f"{INT_WELLS_CLEAN_MAOD.name} not found — Script 21 will fail without maOD file.")
        return

    try:
        maod_df = pd.read_csv(INT_WELLS_CLEAN_MAOD, index_col=0,
                               parse_dates=True)
        maod_df.columns = [normalize_well_name(c) for c in maod_df.columns]
    except Exception as exc:
        warn(f"maOD cluster averages not written: {exc}")
        return

    # 1.35.0 (D-349 A6): the cluster series and the mean elevations are cluster-level quantities, so they are built
    # from each group's In_Cluster_Level members (boundary and set-aside wells out), as the centroids are; the scalar
    # is taken over D-347's window (RECORD_FIT_START onward). The monthly series keeps every month: its readers
    # (Script 21) set their own windows.
    cluster_lvl = cluster_df[in_cluster_level(cluster_df)]
    maod_fit = maod_df[maod_df.index >= pd.Timestamp(RECORD_FIT_START)]
    cluster_maod_ts = {}
    for cid in sorted(pd.to_numeric(cluster_lvl["Cluster"],
                                     errors="coerce").dropna().astype(int).unique()):
        c_wells = cluster_lvl[
            pd.to_numeric(cluster_lvl["Cluster"], errors="coerce") == cid
        ]["Match_ID"].astype(str).values
        available = [normalize_well_name(w) for w in c_wells
                     if normalize_well_name(w) in maod_df.columns]
        if available:
            cluster_maod_ts[f"C{cid}"] = maod_df[available].mean(axis=1)

    if not cluster_maod_ts:
        warn("No maOD cluster averages computed — check well-name matching.")
        return

    # T-91: report9 §4.2.1 cites each cluster's MEAN water-table ELEVATION as a
    # single full-record scalar — the mean, over cluster members, of each
    # well's OWN full-record mean AOD. This is a different quantity from
    # cluster_maod_ts above, which averages ACROSS wells per month (a monthly
    # centroid timeseries); the two are not interchangeable when membership
    # sizes or per-well record lengths differ. Computed from maod_df already
    # loaded above — no re-read of a file this function wrote.
    from utils.paths import OUT_03_REPORT_NUMBERS
    from utils.report_numbers_utils import ReportNumbers
    cluster_mean_elev, _elev_n = {}, {}
    for cid in sorted(pd.to_numeric(cluster_lvl["Cluster"],
                                     errors="coerce").dropna().astype(int).unique()):
        c_wells = cluster_lvl[
            pd.to_numeric(cluster_lvl["Cluster"], errors="coerce") == cid
        ]["Match_ID"].astype(str).values
        avail = [normalize_well_name(w) for w in c_wells
                 if normalize_well_name(w) in maod_fit.columns]
        if avail:
            cluster_mean_elev[cid] = float(maod_fit[avail].mean().mean())
            _elev_n[cid] = len(avail)
    if cluster_mean_elev:
        rpt = ReportNumbers()
        for cid, val in cluster_mean_elev.items():
            label = CLUSTER_LABELS.get(cid, f"C{cid}")
            rpt.add(f"C{cid}_mean_elevation_aod", val, unit="m AOD", well=label,
                    era=f"{RECORD_FIT_START[:7]} onward",
                    note=f"mean water-table elevation, {label}, {RECORD_FIT_START[:4]} onward (D-347) — "
                         f"mean of each cluster-level member well's own mean AOD over that window "
                         f"(D-348: {_elev_n.get(cid, 0)} In_Cluster_Level wells; boundary and set-aside wells out)")
        if extra:
            _ref = [normalize_well_name(w) for w in cluster_df["Match_ID"].astype(str)]
            _ref = [w for w in _ref if w in maod_df.columns]
            _t96_report_numbers(rpt, extra["master_df"], extra["sens_df"], extra["inv_df"],
                                extra["well_opt_df"], maod_fit[_ref].mean(), cluster_df)   # 1.35.0: D-347 window
            _open_dune_r2_report_numbers(rpt, extra["master_df"])
            _model_b_count_report_numbers(rpt, extra["master_df"])
            if extra.get("pw_df") is not None:
                _censored_fit_report_numbers(rpt, extra["pw_df"])      # 1.37.0 (P4)
            if extra.get("zero_df") is not None:
                _datum_zero_report_numbers(rpt, extra["zero_df"])
            if extra.get("win_df") is not None:
                _window_beta3_ratio_report_numbers(rpt, extra["win_df"])
            if extra.get("part_df") is not None:
                _partition_datum_range_report_numbers(rpt, extra["part_df"], extra["inv_df"])
            if extra.get("aod_df") is not None:
                _datum_aod_report_numbers(rpt, extra["aod_df"])
            if extra.get("confound_df") is not None and not extra["confound_df"].empty:
                _datum_frame_report_numbers(rpt, extra["confound_df"])
            if extra.get("warren_df") is not None:
                _warren_report_numbers(rpt, extra["warren_df"])
        n_saved = rpt.save(OUT_03_REPORT_NUMBERS)
        saved(f"{OUT_03_REPORT_NUMBERS.name} ({n_saved} report numbers)")

    df_maod = pd.DataFrame(cluster_maod_ts)
    df_maod.index.name = "Date"
    df_maod = df_maod.join(climate[["P_m", "PET"]])
    df_maod = df_maod.rename(columns={"P_m": "P_mm", "PET": "PET_mm"})
    df_maod["P_mm"]   *= 1000
    df_maod["PET_mm"] *= 1000
    df_maod.to_csv(INT_CLUSTER_AVG_MAOD)
    saved(f"{INT_CLUSTER_AVG_MAOD.name}")


def export_cluster_peak_months(centroids: dict[int, pd.Series]) -> None:
    """Derive each cluster's peak water-table month and write to CSV.

    The peak month is the calendar month (1–12) with the highest long-term
    mean depth (shallowest water table) in the cluster-centroid hydrograph.
    This determines the forecasting horizon endpoint in Script 11.

    Writes: INT_CLUSTER_PEAK_MONTHS (03_cluster_peak_months.csv)
    Columns: Cluster, cluster_label, peak_month
    """
    from utils.paths import INT_CLUSTER_PEAK_MONTHS
    from utils.config import CLUSTER_LABELS

    rows = []
    for cid in sorted(centroids):
        ts = centroids[cid].dropna()
        if len(ts) < 12:
            continue
        # Monthly mean — depth is negative, so the maximum (least negative)
        # is the shallowest / peak water table
        monthly_mean = ts.groupby(ts.index.month).mean()
        peak_month = int(monthly_mean.idxmax())
        label = CLUSTER_LABELS.get(cid, f"C{cid}")
        rows.append({
            "cluster_id": cid,
            "cluster_label": f"C{cid}",
            "peak_month": peak_month,
        })
        print(f"  C{cid} ({label}): peak month = {peak_month}")

    df = pd.DataFrame(rows)
    df.to_csv(INT_CLUSTER_PEAK_MONTHS, index=False)
    saved(f"{INT_CLUSTER_PEAK_MONTHS.name}")

    # Update consolidated pipeline params with peak months
    try:
        from utils.pipeline_params import update_peak_months
        pm_dict = {int(r["cluster_id"]): int(r["peak_month"]) for r in rows}
        update_peak_months(pm_dict)
    except Exception as e:
        note(f"Pipeline params peak_month update skipped: {e}")


# ==========================================================================
# MAIN
# ==========================================================================

def upstand_frame_sensitivity(wells_clean, climate, well_col_lookup,
                              upstand_lookup, cluster_df) -> pd.DataFrame:
    """How far does the LEVEL FRAME move the coefficients? (2026-09-09)

    The series arrives ground-referenced — the master applies each well's
    upstand on export — and no script re-applies it. That is a specification
    choice, not a presentational one, because the headline SSM is fitted WITHOUT
    an intercept: a constant offset in h_disp_prev has no free term to absorb it
    and redistributes across beta_1, beta_2 and beta_3 instead.

    This measures the size of that. Each REFERENCE well is fitted twice on the
    comparison window — once as it stands, once with its own upstand subtracted,
    which is the retired pipe-top frame — and each coefficient difference is
    correlated against the upstand itself. The basis is the reference network,
    taken from cluster_df so that it is RB-04's basis by construction rather
    than by coincidence; extended wells and the Llyn Rhos-Ddu lake gauge are
    out. Read n_wells out of the emitted summary block rather than typing a
    count.

    WHY IT IS COMPUTED RATHER THAN QUOTED. The result was measured once, when
    the residual per-well subtraction was removed in v1.3.0, and the three
    correlations have been carried in the Methods Supplement and report8 §3.1.1
    ever since as typed numbers: r = +0.789, -0.724 and -0.846. Recomputed on
    2026-09-09 against the grown record the method reproduces exactly and the
    values have drifted with the trailing window, while nothing was comparing
    the two. Emitting them lets the documents quote a committed cell, which is
    the rule everywhere else in this project.
    """
    reference = {normalize_well_name(k) for k in cluster_df["Match_ID"]}

    rows = []
    for norm, col in well_col_lookup.items():
        if norm not in reference:
            continue                      # reference network only — RB-04's basis
        u = upstand_lookup.get(norm)
        if u is None or not np.isfinite(u):
            continue
        series = wells_clean[col].dropna()
        try:
            ground = fit_ssm(h_series=series, climate=climate, start=RECORD_FIT_START,
                             lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT, dry_bound=_db(col))
            pipe = fit_ssm(h_series=series - u, climate=climate, start=RECORD_FIT_START,
                           lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT, dry_bound=_db(col, shift=u))
        except Exception:
            continue
        if not ground or not pipe:
            continue
        rows.append({
            "block": "per_well",
            "key": col,
            "upstand_m": u,
            "d_beta_1": ground["beta_1_recharge"] - pipe["beta_1_recharge"],
            "d_beta_2": ground["beta_2_atmospheric_draw"] - pipe["beta_2_atmospheric_draw"],
            "d_beta_3": ground["beta_3_drainage"] - pipe["beta_3_drainage"],
            "beta_3_ground_frame": ground["beta_3_drainage"],
            "value": np.nan,
        })
    per_well = pd.DataFrame(rows)
    if per_well.empty:
        return per_well

    stats = []

    def _stat(key, value):
        stats.append({"block": "summary", "key": key, "upstand_m": np.nan,
                      "d_beta_1": np.nan, "d_beta_2": np.nan, "d_beta_3": np.nan,
                      "beta_3_ground_frame": np.nan, "value": float(value)})

    # Correlation AND its two-sided p-value. The p-values are quoted in the
    # Methods Supplement beside the r values; until 2026-09-09 they were typed
    # from a v1.3.0 measurement while only the r values were emitted, so half
    # the sentence traced to a committed cell and half did not.
    for col, name in (("d_beta_1", "beta_1"), ("d_beta_2", "beta_2"),
                      ("d_beta_3", "beta_3")):
        r_val, p_val = scipy_stats.pearsonr(per_well["upstand_m"], per_well[col])
        _stat(f"corr_upstand_vs_d_{name}", r_val)
        _stat(f"corr_upstand_vs_d_{name}_p", p_val)
    pct = (per_well["d_beta_3"].abs() / per_well["beta_3_ground_frame"].abs()) * 100.0
    _stat("beta_3_shift_pct_median", pct.median())
    _stat("beta_3_shift_pct_max", pct.max())
    _stat("n_wells", len(per_well))
    return pd.concat([per_well, pd.DataFrame(stats)], ignore_index=True)



def per_well_recession_table(pw_df: pd.DataFrame, master_df: pd.DataFrame) -> pd.DataFrame:
    """
    D-192: the per-well recession constants on the FULL record.

    A recession slower than the comparison window cannot be seen in the window —
    on 100 months none of the nine C4 wells identifies a response time, on the
    full record six do (Script 48) — so t½ = −ln(2)/ln(1 − β₃) and t_R are reported at
    each well on its own record. This is the full_record half of the 03_15 fit,
    not a new fit: the same rows, with the constants derived and the Script 48
    identifiability flag joined when 48_01 exists. Script 18 reads this file
    for its half-life map, its cluster summaries and the storage–drainage index
    when PER_WELL_RECESSION_BASIS == "full_record" (config). Wells whose β₃ is
    not positive carry NaN constants and a reason rather than a number.
    """
    full = pw_df[pw_df["basis"] == "full_record"].copy()
    if full.empty:
        return full
    out = full[["Name_Original", "Cluster", "n", "fit_start", "fit_end",
                "beta_3_drainage", "se_beta_3", "pvalue_beta_3",
                "beta_3_significant_positive"]].copy()
    out["basis"] = "full_record"
    out["Cluster_Label"] = out["Cluster"].map(lambda c: CLUSTER_LABELS.get(int(c), f"C{c}"))
    geo = master_df.set_index("Name_Original")[["Easting", "Northing"]]
    out = out.join(geo, on="Name_Original")
    pos = out["beta_3_drainage"] > 0
    out["t_half_months"] = half_life_from_beta3(out["beta_3_drainage"])
    out["t_efold_months"] = efold_from_beta3(out["beta_3_drainage"])
    out["reason"] = np.where(pos, "", "beta_3 <= 0: recession undefined")
    # Script 48's identifiability flag (a second-pass read: 48 runs after 03)
    out["pastas_identified"] = np.nan
    if OUT_48_PER_WELL.exists():
        try:
            p48 = pd.read_csv(OUT_48_PER_WELL)
            p48 = p48[p48["basis"] == "full_record"]
            flag = p48.set_index(p48["well"].astype(str).str.lower().str.strip())["identified"]
            out["pastas_identified"] = out["Name_Original"].str.lower().str.strip().map(flag).astype("float")
        except (OSError, KeyError, ValueError) as exc:
            warn(f"  48_01 present but unreadable ({exc}); pastas_identified left NaN")
    else:
        warn("  48_01_pastas_per_well.csv absent (first pass): pastas_identified left NaN — "
             "run Script 48, then Script 03 again, for the flag")
    cols = ["Name_Original", "Cluster", "Cluster_Label", "Easting", "Northing", "basis",
            "n", "fit_start", "fit_end", "beta_3_drainage", "se_beta_3", "pvalue_beta_3",
            "beta_3_significant_positive", "t_half_months", "t_efold_months",
            "pastas_identified", "reason"]
    return out[cols].sort_values(["Cluster", "Name_Original"]).reset_index(drop=True)



# ── phase timing (2026-11-08) ────────────────────────────────────────────────
# Script 03 is 2018 s of a 2600 s pipeline -- 78 % of the whole run and 16x the next
# step -- but its ~20 sub-steps printed no times, so there was no way to tell which of
# them held the 33 minutes. Measured, not guessed: _tick() closes the running phase and
# opens the next, and _tick_report() prints them slowest-first at the end.
_PHASES: list = []
_PHASE: list = [None, 0.0]


def _tick(label):
    """Close the running phase and start `label`; None just closes.

    Each phase's time is printed AS IT CLOSES, not only in the summary at the end. The
    summary alone is useless on a machine that kills long runs: this script was killed
    three times on 2026-11-08 and the report never printed once, so nothing was learned
    from forty minutes of work. A line per phase means a killed run still says where its
    time went up to the moment it died.
    """
    import time as _t
    now = _t.perf_counter()
    if _PHASE[0] is not None:
        dt = now - _PHASE[1]
        _PHASES.append((_PHASE[0], dt))
        if dt >= 1.0:                      # a sub-second phase is noise, not information
            print(f"      [{dt:7.1f}s] {_PHASE[0]}", flush=True)
    _PHASE[0] = label
    _PHASE[1] = now


def _tick_report():
    _tick(None)
    if not _PHASES:
        return
    total = sum(d for _, d in _PHASES)
    print(f"\n   phase timings (total {total:.0f}s), slowest first:")
    for name, d in sorted(_PHASES, key=lambda x: -x[1]):
        print(f"     {d:8.1f}s  {100 * d / total:5.1f}%  {name}")


def main() -> None:
    banner("03", "State-Space Regression & LCSC", version=__version__)
    make_all_dirs()
    print("Starting 03: State-Space Regression & LCSC...")

    # ---- Load ----
    locs_clean  = pd.read_csv(INT_LOCATIONS)
    cluster_df  = pd.read_csv(INT_CLUSTER_STATS)
    climate     = pd.read_csv(INT_CLIMATE,     index_col=0, parse_dates=True)
    wells_clean = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)

    # ---- Validate cluster partition against config.CLUSTER_LABELS ----
    cluster_ids_in_file = sorted(pd.to_numeric(cluster_df["Cluster"],
                                                 errors="coerce")
                                  .dropna().astype(int).unique())
    cluster_ids_in_config = sorted(CLUSTER_LABELS.keys())
    if cluster_ids_in_file != cluster_ids_in_config:
        raise AssertionError(
            f"Cluster IDs in {INT_CLUSTER_STATS.name} ({cluster_ids_in_file}) "
            f"do not match config.CLUSTER_LABELS ({cluster_ids_in_config}). "
            "Re-run Script 02 or fix the partition file before proceeding."
        )
    print(f" -> Cluster partition verified: {cluster_ids_in_file} "
          f"matches config.CLUSTER_LABELS.")

    # ---- Locations and normalisation ----
    locs_clean["Match_ID"] = locs_clean["Match_ID"].apply(normalize_well_name)
    cluster_df["Match_ID"] = cluster_df["Match_ID"].apply(normalize_well_name)
    well_col_lookup = {normalize_well_name(c): c for c in wells_clean.columns}

    # ---- Upstand lookup + audit ----
    upstand_lookup = build_upstand_lookup(INT_WELL_ELEVATIONS)
    upstand_audit(cluster_df, upstand_lookup)

    # ---- Dry months: bounds for every well, censored in every per-well fit (D-281) ----
    _DRY.clear()
    _DRY.update({c: dry_bounds(c) for c in wells_clean.columns})
    n_dry_wells = sum(1 for b in _DRY.values() if len(b))
    info(f"  dry months: {sum(len(b) for b in _DRY.values())} at {n_dry_wells} wells, "
         f"censored in the per-well fits (D-281)")

    # ---- Per-well SSM fits ----
    _tick("Fitting per-well SSM and computing LCSC")
    print("\n -> Fitting per-well SSM and computing LCSC...")
    master_df = per_well_fits(cluster_df, locs_clean, wells_clean,
                               climate, well_col_lookup)
    # D-348: carry Script 02's membership columns into the master table every consumer reads
    _mcols = [c for c in ("Hydro_Cluster", "Ward_Cluster", "Land_Cover", "Consensus_Margin", "Boundary",
                          "In_Cluster_Level", "Subgroup_k7", "Hydro_Cluster_Label") if c in cluster_df.columns]
    if _mcols:
        _m = cluster_df[["Name_Original"] + _mcols].drop_duplicates("Name_Original")
        master_df = master_df.drop(columns=[c for c in _mcols if c in master_df.columns]).merge(
            _m, on="Name_Original", how="left")
    master_df.to_csv(INT_MASTER_DATA, index=False)
    print(f" -> Saved: {INT_MASTER_DATA.name} "
          f"({len(master_df)} wells)")

    # ---- Per-well window sensitivity: both bases (D-034) --------------------
    step("Per-well window sensitivity (full record vs comparison window)...")
    pw_df = per_well_window_sensitivity(master_df, wells_clean,
                                        well_col_lookup, climate)
    pw_path = OUT_03_PER_WELL_WINDOW_SENS
    pw_df.to_csv(pw_path, index=False)
    if not pw_df.empty:
        sig = pw_df.groupby("basis")["beta_3_significant_positive"].sum()
        tot = pw_df.groupby("basis")["beta_3_significant_positive"].count()
        for basis in ("comparison_window", "full_record"):
            if basis in sig.index:
                info(f"  {basis:18s}: {int(sig[basis])} of {int(tot[basis])} wells "
                     f"with a significant positive beta_3")
        # The window store must reproduce master_df exactly - it is the same fit.
        win = pw_df[pw_df["basis"] == "comparison_window"].set_index("Name_Original")
        ref = master_df.set_index("Name_Original")
        common = win.index.intersection(ref.index)
        if len(common):
            dmax = float((win.loc[common, "beta_3_drainage"]
                          - ref.loc[common, "beta_3_drainage"]).abs().max())
            if dmax > 1e-9:
                warn(f"  window basis differs from 03_master_data.csv by up to "
                     f"{dmax:.2e} - these are the same fit and should agree")
            else:
                info("  window basis reproduces 03_master_data.csv exactly")
    saved(f"{pw_path.name}")

    # ---- Per-well recession constants on the full record (D-192) ----------
    step("Per-well recession constants on the full record (D-192)...")
    rec_df = per_well_recession_table(pw_df, master_df)
    rec_df.to_csv(OUT_03_PER_WELL_RECESSION, index=False)
    if not rec_df.empty:
        for cid in sorted(rec_df["Cluster"].unique()):
            sub = rec_df[(rec_df["Cluster"] == cid) & rec_df["t_half_months"].notna()]
            if len(sub):
                info(f"  {CLUSTER_LABELS.get(int(cid), cid):22s} t½ full record: "
                     f"mean {sub['t_half_months'].mean():5.1f}, range "
                     f"{sub['t_half_months'].min():5.1f}–{sub['t_half_months'].max():5.1f} months "
                     f"(n = {len(sub)})")
        n_undef = int(rec_df["t_half_months"].isna().sum())
        if n_undef:
            info(f"  {n_undef} well(s) with beta_3 <= 0 carry no recession constant: "
                 f"{', '.join(rec_df.loc[rec_df['t_half_months'].isna(), 'Name_Original'])}")
    saved(f"{OUT_03_PER_WELL_RECESSION.name}")

    n_bad_b1 = int((master_df["beta_1_recharge"] < 0).sum())
    n_bad_b2 = int((master_df["beta_2_atmospheric_draw"] < 0).sum())
    if n_bad_b1 or n_bad_b2:
        print(f"    [INFO] Per-well sign violations: "
              f"beta_1<0 in {n_bad_b1} wells, beta_2<0 in {n_bad_b2} wells. "
              "Not halting — per-well violations are informational. "
              "Centroid-fit violations halt the pipeline.")

    # β₃ ≤ 0 is checked here because it was not checked anywhere in the per-well
    # layer until 2026-08-18. assert_physical_signs() carries the soft warning
    # but is only called on the centroid fits, so a well with negative drainage
    # passed through silently — and a negative β₃ is not merely odd. Script 08's
    # iterative simulation propagates β₃·(−h_disp_prev) forward without
    # observational correction, so a negative coefficient makes the recursion
    # divergent rather than decaying: the run-away is arithmetic, not physical.
    # CEH14 (β₃ = -0.021, p = 0.14) is the sole well where the SSM scores worse
    # than the linear model in the benchmark, at NSE -6.4 against the TLM's
    # +0.40, and it is the sole well in the network with a negative β₃.
    bad_b3 = master_df[master_df["beta_3_drainage"] <= 0]
    if len(bad_b3):
        names = ", ".join(f"{r.Name_Original} ({r.beta_3_drainage:+.4f}, "
                          f"p={r.pvalue_beta_3:.3f})"
                          for r in bad_b3.itertuples())
        warn(f"  beta_3 <= 0 at {len(bad_b3)} well(s): {names}")
        warn("  a non-positive drainage coefficient makes the iterative "
             "simulation in Script 08 divergent; expect a large negative NSE "
             "at these wells and do not read it as a physical result")

    print("\n   PER-WELL AVERAGE STATISTICS BY CLUSTER (window = "
          f"{LCSC_DATA_LIMIT} months)")
    print(master_df.groupby("Cluster")[
        ["beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage",
         "LCSC_Regression_Percent", "Model_R2"]
    ].mean().round(3))

    # ---- Build cluster centroids ----
    # Dry member-months are filled first (D-281): a centroid that let its dry members drop
    # out read wetter than its cluster in exactly the driest months.
    _tick("Filling dry member-months for the centroids (D-281)")
    print("\n -> Filling dry member-months for the centroids (D-281)...")
    wells_filled, fill_audit = fill_dry_members(cluster_df, wells_clean, climate,
                                                well_col_lookup, locs_clean)
    fill_audit.to_csv(OUT_03_DRY_FILL, index=False)
    if len(fill_audit):
        src_counts = fill_audit["source"].value_counts().to_dict()
        info(f"  {len(fill_audit)} dry member-months: " +
             ", ".join(f"{k} {v}" for k, v in src_counts.items()))
    saved(f"{OUT_03_DRY_FILL.name}")
    _tick("Building cluster centroids")
    print("\n -> Building cluster centroids...")
    # D-348: centroids from each group's cluster-level members (boundary and set-aside wells out)
    cluster_df_lvl = cluster_df[in_cluster_level(cluster_df)].copy()
    info(f"  cluster level: {len(cluster_df_lvl)} of {len(cluster_df)} wells (D-348: boundary and set-aside out)")
    centroids = build_cluster_centroids(cluster_df_lvl, wells_filled,
                                          well_col_lookup)

    # ---- Centroid headline fits (the CSV the report cites) ----
    _tick("Fitting cluster-centroid SSMs (headline, lag {HEADLINE_LAG})")
    print(f"\n -> Fitting cluster-centroid SSMs (headline, lag {HEADLINE_LAG})...")
    mech_df, violations, b3_warnings = centroid_headline_fits(centroids, climate)
    mech_df.to_csv(OUT_03_MECHANISTIC_TABLE, index=False)
    saved(f"{OUT_03_MECHANISTIC_TABLE.name}")

    # ---- The film's one rule: the open-dune warren (T-129, D-289) ----
    step("Open-dune warren fit for the film (one rule, pooled member wells)...")
    warren_df = warren_open_dune_fit(cluster_df_lvl, wells_filled, well_col_lookup, climate)   # D-348
    warren_df.to_csv(OUT_03_WARREN, index=False)
    _w = warren_df.iloc[0]
    info(f"  {_w['clusters']}: {int(_w['n_wells'])} wells, beta_1 {_w['beta_1_recharge']:.3f}, "
         f"beta_2 {_w['beta_2_atmospheric_draw']:.3f}, beta_3 {_w['beta_3_drainage']:.4f}, "
         f"R2 {_w['R2']:.3f}, n {int(_w['n'])}, seed {_w['seed_level_m']:.3f} m")
    saved(f"{OUT_03_WARREN.name}")

    # ---- Model B persistence beside Model A (D-109; R3 route a) --------------
    step("Model B (intercept) persistence beside Model A, same bases...")
    mb_df = model_b_persistence(centroids, master_df, wells_clean, well_col_lookup, climate)
    mb_df.to_csv(OUT_03_MODEL_B_PERSISTENCE, index=False)
    for _, r in mb_df[mb_df["level"] == "centroid"].iterrows():
        info(f"  {r['Cluster_Label']:22s} beta_3 A {r['beta_3_A']:.4f} -> t½ {r['t_half_A_months']:5.1f} mo"
             f"   |   B {r['beta_3_B']:.4f} -> t½ {r['t_half_B_months']:5.1f} mo"
             f"   (A/B {r['ratio_t_half_A_over_B']:.2f})")
    w = mb_df[(mb_df["level"] == "well") & mb_df["t_half_B_months"].notna()]
    if len(w):
        info(f"  wells: median t½  A {w['t_half_A_months'].median():.1f} mo,  B {w['t_half_B_months'].median():.1f} mo"
             f"  (n={len(w)}; B undefined at {int((mb_df['level'] == 'well').sum()) - len(w)})")
    saved(f"{OUT_03_MODEL_B_PERSISTENCE.name}")

    # ---- Centroid window sensitivity: both bases, side by side (D-034) -------
    step("Centroid window sensitivity (full record vs comparison window)...")
    win_df = centroid_window_sensitivity(centroids, climate)
    win_path = OUT_03_CENTROID_WINDOW_SENS
    win_df.to_csv(win_path, index=False)
    for cid in sorted(win_df["Cluster"].unique()):
        g = win_df[win_df["Cluster"] == cid].set_index("basis")
        f_, w_ = g.loc["full_record"], g.loc["comparison_window"]
        flag = "" if w_["pvalue_beta_3"] < 0.05 else "   <- not significant on the window"
        info(f"  {CLUSTER_LABELS.get(cid, f'C{cid}'):22s} "
             f"full {f_['beta_3_drainage']:.4f} (p={f_['pvalue_beta_3']:.3g}, n={int(f_['n'])})"
             f"  |  window {w_['beta_3_drainage']:.4f} (p={w_['pvalue_beta_3']:.3g})"
             f"  {w_['beta_3_pct_vs_full_record']:+.0f}%{flag}")
    saved(f"{win_path.name}")

    # ---- Centroid composition sensitivity (diagnostic; headline unchanged) ----
    step("Centroid composition sensitivity (growing vs stable membership)...")
    comp_df = centroid_composition_sensitivity(cluster_df_lvl, wells_filled,
                                                well_col_lookup, centroids,
                                                climate)
    # Inline DIR_03 path, matching this script's convention for its secondary
    # diagnostics (03_04, 03_08, 03_09, 03_10); the primary outputs are the ones
    # carrying paths.py constants.
    comp_path = DIR_03 / "03_13_centroid_composition_sensitivity.csv"
    comp_df.to_csv(comp_path, index=False)
    for cid in sorted(comp_df["Cluster"].unique()):
        g = comp_df[comp_df["Cluster"] == cid].set_index("basis")
        info(f"  {CLUSTER_LABELS.get(cid, f'C{cid}'):22s} "
             f"published {g.loc['published', 'beta_3_drainage']:.4f} -> "
             f"ref_date {g.loc['ref_date', 'beta_3_drainage']:.4f} "
             f"({g.loc['ref_date', 'beta_3_pct_delta_vs_published']:+.1f}%), "
             f"stable {g.loc['stable', 'beta_3_drainage']:.4f} "
             f"({g.loc['stable', 'beta_3_pct_delta_vs_published']:+.1f}%)")
    saved(f"{comp_path.name}")

    # Update consolidated pipeline params with β coefficients
    try:
        from utils.pipeline_params import update_beta_coefficients
        update_beta_coefficients(mech_df)
    except Exception as e:
        note(f"Pipeline params β update skipped: {e}")

    # Sign violations are reported loudly here but don't halt yet — the
    # diagnostics below (lag sweep, bootstrap, LOO, split-window) are the
    # tools for investigating *why* a fit violated. Halting before running
    # them defeats the purpose. Hard-halt is deferred to after all diagnostic
    # tables and the signatures figure are saved.
    if violations:
        print("\n" + "!" * 70)
        print("!! CENTROID SIGN ASSERTIONS FAILED — see diagnostics below. !!")
        print("!" * 70)
        for v in violations:
            print(v)
        print("!" * 70)

    if b3_warnings:
        print("\n" + "-" * 70)
        print("-- β₃ soft warnings (displacement formulation expects β₃ > 0) --")
        print("-" * 70)
        for w in b3_warnings:
            print(w)
        print("-" * 70)

    # ---- Lag diagnostic (lags 0..3) ----
    _tick("Lag diagnostic (lags 0, 1, 2, 3 months)")
    print("\n -> Lag diagnostic (lags 0, 1, 2, 3 months)...")
    lag_df = lag_diagnostic(centroids, climate)
    lag_path = DIR_03 / "03_04_lag_diagnostic.csv"
    lag_df.to_csv(lag_path, index=False)
    saved(f"{lag_path.name}")

    # ---- Datum sensitivity analysis ----
    _tick("Datum sensitivity analysis ({DATUM_SWEEP_MIN_M}–{DATUM_SWEEP")
    print(f"\n -> Datum sensitivity analysis ({DATUM_SWEEP_MIN_M}–{DATUM_SWEEP_MAX_M} m, "
          f"{DATUM_SWEEP_STEP_M} m steps, selected = {DRAINAGE_DATUM} m)...")
    sens_df = datum_sensitivity_analysis(centroids, climate)
    sens_path = DIR_03 / "03_08_datum_sensitivity.csv"
    sens_df.to_csv(sens_path, index=False)
    saved(f"{sens_path.name}")

    # ---- Raw-depth fit (1.22.0): Model A at DATUM_RAW_DEPTH_M ----
    zero_df = datum_zero_fit(centroids, climate)
    zero_df.to_csv(OUT_03_DATUM_ZERO, index=False)
    saved(f"{OUT_03_DATUM_ZERO.name} (beta_3 < 0 at "
          f"{int((zero_df['beta_3_drainage'] < 0).sum())} of {len(zero_df)} centroids)")

    # Find and report the actual minimum datum where all β₃ > 0 and sig.
    all_valid = sens_df.groupby("ref_depth").agg(
        all_pos=("beta_3_positive", "all"),
        all_sig=("beta_3_sig", "all"),
    ).reset_index()
    valid_datums = all_valid[all_valid["all_pos"] & all_valid["all_sig"]]
    if len(valid_datums) > 0:
        empirical_min = float(valid_datums["ref_depth"].min())
        print(f"    Minimum datum for all β₃ > 0 & p < 0.05: {empirical_min:.1f} m")
        if abs(empirical_min - DRAINAGE_DATUM) > 0.15:
            print(f"    [NOTE] Empirical minimum ({empirical_min:.1f} m) differs "
                  f"from DRAINAGE_DATUM ({DRAINAGE_DATUM:.1f} m) — consider "
                  "updating config.DRAINAGE_DATUM.")
    else:
        warn("No reference depth produces all-positive, all-significant β₃ — check datum sensitivity figure.")

    sens_fig_path = DIR_03 / "03_08_datum_sensitivity.png"
    make_datum_sensitivity_figure(sens_df, DRAINAGE_DATUM, sens_fig_path)

    # ---- Datum-regime diagnostic (v1.5.0): flux plateau + loss partition ----
    _tick("Datum-regime diagnostic (flux and partition vs datum)")
    print("\n -> Datum-regime diagnostic (flux and partition vs datum)...")
    part_df = compute_partition_vs_datum(sens_df, centroids, climate)
    part_df.to_csv(OUT_03_PARTITION_VS_DATUM, index=False)
    saved(f"{OUT_03_PARTITION_VS_DATUM.name}")
    make_datum_regime_figure(part_df, DRAINAGE_DATUM, OUT_03_DATUM_REGIME_FIG)

    # ---- Per-well datum sensitivity ----
    _tick("Per-well datum sensitivity ({DATUM_SWEEP_MIN_M}–{DATUM_SWEEP")
    print(f"\n -> Per-well datum sensitivity ({DATUM_SWEEP_MIN_M}–{DATUM_SWEEP_MAX_M} m, "
          f"{DATUM_SWEEP_STEP_M} m steps)...")
    well_sens_df, well_opt_df = well_datum_sensitivity(
        wells_clean, climate, cluster_df, upstand_lookup, well_col_lookup
    )
    well_sens_path = DIR_03 / "03_09_well_datum_sensitivity.csv"
    well_sens_df.to_csv(well_sens_path, index=False)
    saved(f"{well_sens_path.name}")

    well_opt_path = DIR_03 / "03_09_well_optimal_datums.csv"
    well_opt_df.to_csv(well_opt_path, index=False)
    saved(f"{well_opt_path.name}")

    # Report summary statistics
    valid_primary = well_opt_df.dropna(subset=["optimal_datum_primary"])
    n_valid = len(valid_primary)
    n_total = len(well_opt_df)
    if n_valid > 0:
        med = float(valid_primary["optimal_datum_primary"].median())
        q25 = float(valid_primary["optimal_datum_primary"].quantile(0.25))
        q75 = float(valid_primary["optimal_datum_primary"].quantile(0.75))
        print(f"    {n_valid}/{n_total} wells have β₃ > 0 & p < 0.05 at "
              f"some datum")
        print(f"    Median optimal datum: {med:.1f} m  "
              f"(IQR: {q25:.1f}–{q75:.1f} m)")
        # Per-cluster breakdown
        for cid in sorted(valid_primary["Cluster"].unique()):
            sub = valid_primary[valid_primary.Cluster == cid][
                "optimal_datum_primary"
            ]
            cl = CLUSTER_LABELS.get(cid, f"C{cid}")
            print(f"      {cl:25s}: median {sub.median():.1f} m  "
                  f"(range {sub.min():.1f}–{sub.max():.1f}, n={len(sub)})")
    else:
        warn("No wells achieved β₃ > 0 & p < 0.05 at any datum")

    n_no_primary = n_total - n_valid
    if n_no_primary > 0:
        no_primary = well_opt_df[well_opt_df["optimal_datum_primary"].isna()]
        has_secondary = no_primary.dropna(subset=["optimal_datum_secondary"])
        print(f"    {n_no_primary} wells never achieved p < 0.05 on β₃ "
              f"({len(has_secondary)} of these achieve β₃ > 0 without "
              f"significance)")

    # R²-maximising datum summary
    valid_r2max = well_opt_df.dropna(subset=["max_R2_datum"])
    if len(valid_r2max) > 0:
        print("\n    R²-maximising datum analysis:")
        med_r2d = float(valid_r2max["max_R2_datum"].median())
        mean_gain = float(valid_r2max["R2_gain_max_vs_uniform"].mean())
        n_b3_neg = int((~valid_r2max["beta_3_positive_at_max"]).sum())
        print(f"      Median R²-max datum: {med_r2d:.1f} m")
        print(f"      Mean R² gain vs uniform {DRAINAGE_DATUM} m: "
              f"{mean_gain:+.4f}")
        print(f"      β₃ negative at R²-max datum: {n_b3_neg}/{len(valid_r2max)} "
              f"wells")
        for cid in sorted(valid_r2max["Cluster"].unique()):
            sub = valid_r2max[valid_r2max.Cluster == cid]
            cl = CLUSTER_LABELS.get(cid, f"C{cid}")
            gain = sub["R2_gain_max_vs_uniform"].mean()
            med_d = sub["max_R2_datum"].median()
            n_neg = int((~sub["beta_3_positive_at_max"]).sum())
            print(f"        {cl:25s}: median datum {med_d:.1f} m, "
                  f"R² gain {gain:+.4f}, "
                  f"β₃<0 at max: {n_neg}/{len(sub)}")

    well_fig_path = DIR_03 / "03_09_well_optimal_datums.png"
    make_well_datum_figure(well_opt_df, DRAINAGE_DATUM, well_fig_path)

    # ---- Level-frame (upstand) sensitivity ----
    # The three correlations report8 §3.1.1 and the Methods Supplement quote for
    # the no-intercept datum argument. Emitted so they are read from a committed
    # cell rather than carried as numbers measured once in v1.3.0.
    _tick("Level-frame (upstand) sensitivity of the coefficients")
    print("\n -> Level-frame (upstand) sensitivity of the coefficients...")
    frame_df = upstand_frame_sensitivity(
        wells_clean, climate, well_col_lookup, upstand_lookup, cluster_df
    )
    if not frame_df.empty:
        frame_df.to_csv(OUT_03_UPSTAND_FRAME_SENS, index=False)
        saved(f"{OUT_03_UPSTAND_FRAME_SENS.name}")
        s = frame_df[frame_df["block"] == "summary"].set_index("key")["value"]
        info(f"upstand vs Δβ₁ r = {s['corr_upstand_vs_d_beta_1']:+.3f}, "
             f"Δβ₂ r = {s['corr_upstand_vs_d_beta_2']:+.3f}, "
             f"Δβ₃ r = {s['corr_upstand_vs_d_beta_3']:+.3f} "
             f"(n = {int(s['n_wells'])})")

    # ---- Datum / mean water-table depth confound diagnostics ----
    _tick("Datum confound diagnostics (vs mean water-table depth)")
    print("\n -> Datum confound diagnostics (vs mean water-table depth)...")
    confound_df = datum_confound_diagnostics(
        well_opt_df, wells_clean, locs_clean, well_col_lookup
    )
    if not confound_df.empty:
        confound_df.to_csv(OUT_03_DATUM_CONFOUND, index=False)
        saved(f"{OUT_03_DATUM_CONFOUND.name}")

    # ---- Datum invariance summary (T-74): the sweep, one row per cluster ----
    _tick("Datum invariance summary (sweep per cluster, ranking onsets)")
    print("\n -> Datum invariance summary (sweep per cluster, ranking onsets)...")
    inv_df = datum_invariance_summary(sens_df, part_df, mb_df, well_opt_df)
    inv_df.to_csv(OUT_03_DATUM_INVARIANCE, index=False)
    saved(f"{OUT_03_DATUM_INVARIANCE.name}")
    for _, r in inv_df.iterrows():
        if int(r["Cluster"]) == 0:
            step(f"{r['Cluster_Label']:25s}: β₃ order fixed from "
                 f"{r['beta3_order_invariant_from_m']:.1f} m, flux order from "
                 f"{r['flux_order_invariant_from_m']:.1f} m, all β₃ > 0 & sig from "
                 f"{r['all_beta3_pos_sig_from_m']:.1f} m; order at datum "
                 f"{r['beta3_order_at_datum']}")
            continue
        step(f"{r['Cluster_Label']:25s}: AIC-optimal {r['aic_optimal_datum_m']:.1f} m, "
             f"ΔAIC at datum {r['delta_AIC_datum_vs_optimum']:+.1f}, "
             f"R² {r['R2_at_optimum']:.3f} → {r['R2_at_datum']:.3f}, "
             f"flux fraction {r['flux_fraction_of_deepest']:.3f} "
             f"(≥ 0.8 from {r['flux_frac_ge_80pct_from_m']:.1f} m), "
             f"Model B zero-drainage level {r['model_b_zero_drainage_level_m']:.2f} m")
    all_row_rule = float(inv_df.loc[inv_df["Cluster"] == 0,
                                    "all_beta3_pos_sig_from_m"].iloc[0])
    if np.isfinite(all_row_rule):
        # DRAINAGE_DATUM is set by D-007 (the Darcy-regime argument, SI Note S9),
        # not by this significance rule; the rule's onset is emitted so the
        # documents can say how far below the datum it lies.
        info(f"every cluster's β₃ is positive and significant from {all_row_rule:.1f} m; "
             f"DRAINAGE_DATUM = {DRAINAGE_DATUM} m is set by D-007, not by that rule")

    # ---- Spatial datum maps (DEM + KML overlay) ----
    _tick("Generating spatial datum maps")
    print("\n -> Generating spatial datum maps...")
    make_well_datum_maps(well_opt_df, locs_clean, DRAINAGE_DATUM)

    # ---- Bootstrap CIs on centroid fits ----
    _tick("Bootstrapping centroid fits (B = {N_BOOTSTRAP}, ")
    print(f"\n -> Bootstrapping centroid fits (B = {N_BOOTSTRAP}, "
          f"seed = {BOOTSTRAP_SEED})...")
    boot_df = bootstrap_centroid_fits(cluster_df_lvl, wells_filled, climate,   # 1.35.0 (D-349 A6): cluster-level wells
                                        well_col_lookup)
    boot_path = DIR_03 / "03_05_bootstrap_ci.csv"
    boot_df.to_csv(boot_path, index=False)
    saved(f"{boot_path.name}")

    # ---- Leave-one-out per cluster ----
    _tick("Leave-one-well-out centroid fits")
    print("\n -> Leave-one-well-out centroid fits...")
    loo_df = leave_one_out_fits(cluster_df_lvl, wells_filled, climate,   # 1.35.0 (D-349 A6)
                                  well_col_lookup)
    loo_path = DIR_03 / "03_06_leave_one_out.csv"
    loo_df.to_csv(loo_path, index=False)
    saved(f"{loo_path.name}")

    # ---- C1 Lake pre/post-2018 split ----
    _tick("C1 Lake pre/post-2018 split-window diagnostic")
    print("\n -> C1 Lake pre/post-2018 split-window diagnostic...")
    split_df = c1_split_window_diagnostic(centroids, cluster_df_lvl, wells_filled,   # 1.35.0 (D-349 A6)
                                            climate, well_col_lookup)
    split_path = DIR_03 / "03_07_c1_split_window.csv"
    split_df.to_csv(split_path, index=False)
    saved(f"{split_path.name}")

    # ---- Summary table with heterogeneity flag ----
    summary_df = build_summary_table(mech_df, boot_df, cluster_df_lvl)   # 1.35.0 (D-349 A6): n_wells = cluster-level wells
    summary_df.to_csv(OUT_03_CLUSTER_SUMMARY, index=False)
    saved(f"{OUT_03_CLUSTER_SUMMARY.name}")

    # ---- Signatures figure (with bootstrap error bars) ----
    make_signatures_figure(mech_df, boot_df, OUT_03_SIGNATURES)

    # ---- Regional averages exports ----
    export_regional_averages(centroids, climate, master_df)
    # ---- T-99 / D-163 route 4: the datum fixed in elevation ----
    step("D-163 route 4: Model A per well with a common datum in m AOD")
    aod_df = datum_aod_sweep(wells_clean, climate, locs_clean)
    aod_df.to_csv(OUT_03_DATUM_AOD, index=False)
    saved(f"{OUT_03_DATUM_AOD.name} ({len(aod_df)} rows)")
    export_regional_averages_maod(cluster_df, climate,
                                  extra={"master_df": master_df, "sens_df": sens_df,
                                         "inv_df": inv_df, "well_opt_df": well_opt_df,
                                         "zero_df": zero_df, "win_df": win_df,
                                         "part_df": part_df, "aod_df": aod_df,
                                         "confound_df": confound_df,
                                         "warren_df": warren_df, "pw_df": pw_df})
    export_cluster_peak_months(centroids)

    # ---- Hard halt if centroid sign assertions failed ----
    # Deferred until here so the diagnostic tables (03_04/05/06/07) and the
    # signatures figure are saved — the whole point of the LOO and bootstrap
    # diagnostics is to investigate exactly this kind of failure. Downstream
    # scripts that try to consume a summary table containing a negative beta_1
    # should still fail loudly, but the investigator now has the diagnostic
    # outputs to work with.
    if violations:
        print("\n" + "!" * 70)
        print("!! CENTROID SIGN ASSERTIONS FAILED                               !!")
        print("!! (diagnostic tables and figure saved; summary reflects NaNs on  !!")
        print("!!  the LCSC column for the offending cluster — see stdout above) !!")
        print("!" * 70)
        raise AssertionError(
            f"{len(violations)} centroid SSM sign violation(s). "
            "See stdout above."
        )

    _tick_report()
    print("\n03 complete.")


if __name__ == "__main__":
    main()
