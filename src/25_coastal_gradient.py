"""
25_coastal_gradient.py — Coastal-Retreat Gradient Analysis

Coastal-retreat gradient analysis
=================================

Fits a network-scale, physics-based non-linear regression to per-well
water-table trends against perpendicular distance to the eroding
Caernarfon Bay shoreline. Two functional forms are fitted:

    Linear-with-cutoff (Dupuit–Forchheimer strip aquifer):
        δ(d) = max(δ_0 · (1 − d/L), 0) + c

    Exponential decay (diffusive / transient response):
        δ(d) = δ_0 · exp(−d/L) + c

where δ(d) is the rate of water-table change (mm/yr) at distance d (m)
from the western foreshore, δ_0 is the coast-edge anomaly above climate,
L is the inland reach, and c is the far-field climate background.

The fits are produced at three increasingly stringent specifications to
test the forest-cover confound:

    [1] Full network        — all clusters, clearfell-zone wells dropped
    [2] Forest-free network — open ground only (D-348: C1 + C2 + C3o; drops C4 + C3f)
    [3] C3 only             — single non-forested group (D-348: group 3, C3o, cluster-level
                              wells only), c held to the
                              network value because C3 contains no well
                              at d → 0 and a 3-parameter fit on this
                              restricted distance range is under-identified

The script then applies the headline (forest-free linear-capped) fit to:

    - Each cluster's observed seasonal-metric decline, producing a
      coastal-gradient / climate-CWB / far-field-offset / unexplained
      partition on a declared balanced observed basis
    - The BACI ANCOVA (Script 10a) easting × time absorption, producing
      a corroboration check showing whether the BACI's spatial
      covariate is absorbing the gradient signal the model predicts

This is a stand-alone analytic step — it reads pipeline intermediates
and a versioned distance-to-coast CSV (data/well_distance_to_coast.csv)
but does not feed downstream pipeline scripts.

Inputs
------
data/well_distance_to_coast.csv        OS perpendicular distances
outputs/01_wells_clean.csv             Reference network water levels
outputs/01_wells_extended.csv          Extended-network water levels
outputs/01_locations.csv               Well coordinates
outputs/01_climate.csv                 RAF Valley P, PET
outputs/03_master_data.csv             Cluster assignments
outputs/14_climate_projections/14_summer_trend_stats.csv
                                       Cluster-centroid summer-min slopes
outputs/10_clearfell_baci/10a_02_ancova_full_coefficients.csv
                                       BACI ANCOVA coefficients
outputs/20_spatial_figures/20_msl5_change_perwell.csv
                                       Raw 2017→2023 MSL5 change per well
                                       (for the §5.7.5 Check 2 correlation;
                                       Script 20 runs earlier in the pipeline)
outputs/40_shoreline_retreat/40_01_epoch_series.csv
                                       Shoreline retreat per epoch, for 25_20
                                       (Script 40 runs LATER: a guarded read of
                                       the committed file)
data/geo/clay.kml                      Mapped clay exposure (25_21 distances)
data/geo/newborough_dem.tif            LiDAR DTM: the 20 m ridge contour (open-dune buffer, 1.41.0)
data/geo/forest shore clearance April 2015.kml
                                       25_21 distance to the shore clearance (1.41.0; cleared between May
                                       2012 and March 2017 by the aerial imagery, the file name notwithstanding)

Outputs
-------
25_01_panel_fit_parameters.csv         All fits (3 specs × 2 forms), with
                                       n_obs and n_wells per row
25_15_covariate_specification_range.csv
                                       The forest-free linear-capped
                                       fit repeated against a family of
                                       climate covariates, with the
                                       range of delta_0 and L across
                                       them as two endpoint rows.
                                       Reported only; nothing adopted.
25_16_delta0_leave_one_out.csv         The headline fit refitted once per
                                       well with that well withheld: the
                                       leverage each well carries in
                                       delta_0 (D-046). + .png diagnostic.
25_02_per_well_summer_min_slopes.csv   Per-well OLS slopes
25_03_cluster_partition.csv            Cluster attribution table — the
                                       balanced annual-mean observed decline
                                       decomposed into coastal gradient,
                                       climate (CWB trend), far-field offset
                                       and unexplained remainder, with
                                       per-component %-of-basis columns.  The
                                       observed centroid and per-well-mean
                                       slopes are retained as context columns;
                                       decomposition_basis names the column the
                                       decomposition is computed against
25_04_baci_corroboration.csv           BACI absorption vs model prediction
25_14_correction_diagnostic.csv        can the gradient correct single wells?
25_05a_gradient_fits.jpg               Panel (a) of 25_05 alone (Paper C Figure 3; 1.39.0).
25_05_fit_diagnostic.jpg               Two-panel figure (a) per-well + fits,
                                       (b) cluster stacked bars
25_06_baci_corroboration_chart.jpg     Forest plot of corroboration
25_07_cluster_decomposition.png        Horizontal stacked-bar figure of the
                                       per-cluster decomposition (folded in
                                       from standalone Script 30, 2026-05-29)
25_10_record_length_composition.csv    Per-cluster record-length composition
                                       diagnostic — why a far-field decline
                                       appears in the per-well mean
25_11_matched_window_sensitivity.csv   REPORTED ONLY: headline spec refitted on
                                       the long-record well subset and on its
                                       complement.  Not adopted; delta_0 and L
                                       in 25_01 are unchanged
25_12_window_sweep.csv / .png          Fit-window sensitivity: the window END is
                                       pinned at the panel's last month and the
                                       START moves, well set held fixed
25_13_rolling_window.csv / .png        Fixed-length rolling-window sweep: a
                                       window of CONSTANT length, at each length
                                       in config.ROLLING_WINDOW_YEARS, slid along
                                       the record.  Separates window position
                                       from window length, which 25_12 varies
                                       together, and carries the CWB-covariate
                                       contribution beside the fitted constant
                                       so the two can be read against their sum
25_17_distance_band_decomposition.csv  Paper C (1.40.0): observed summer-minimum decline per
                                       distance band (all wells; fixed set >= 19 of 21 years)
                                       beside the headline coastal term at the wells' distances
25_17b_distance_band_wells.csv         every band well: distance, years, own slope, in_forest,
                                       short_record (< 19 years)
25_18_distance_band_series.csv         the yearly band means behind 25_17
25_19_distance_bands.png               (a) band series, (b) the coastal line with every well
25_20_split_2011.csv                   headline specification before / after the split year
                                       (2010, 2011, 2012), raw near-far contrast, retreat
25_21_step_vs_trend.csv                per well: one level shift vs a linear trend, CWB in both; and
                                       (1.41.0) a second step in Oct 2014 - Apr 2015 with the first held
25_22_drainage_change.csv              Model B beta_3 / implied floor before vs after the
                                       coastal wells' median step date
25_report_numbers.csv                  Headline numbers in standard format
                                       (incl. §5.7.5 Check 2: raw MSL5-change
                                       vs summer-min-slope Pearson/Spearman)

Provenance of well_distance_to_coast.csv
----------------------------------------
Computed once out-of-pipeline from OS Open Map Local TidalBoundary
(SH_TidalBoundary.shp), using the full Caernarfon Bay MHW (High Water
Mark) classification — two connected lines forming the 15.0 km eroding
shoreline. Menai Strait and Llanddwyn Island HWM excluded. Perpendicular
distance computed via shapely.geometry.Point.distance(LineString) in
EPSG:27700. See data/COASTLINE_PROVENANCE.md.
"""

from __future__ import annotations

__version__ = "1.56.1"  # 2026-12-30 (D-395): the decomposition bars stack by sign, legend below; three figure labels no longer say the far-field constant and the climate term are not separately identified: on the fading memory they do not offset each other (25_13). No value moves. Was "1.56.0"  # 2026-12-30 (D-395; Martin: "Yes, use a rain memory that fades"): published_covariate(), the water-balance anomaly with an 8-month half-life, replaces the cumulative water balance in every published fit. Was "1.55.0"  # 2026-12-19 (changelog 2026-12-19h): ForestFree_ref_mam_minus_allseason_lincap and C3only_minus_ForestFree_ref_lincap, the two reference-distance contrasts the Methods Supplement stated in words. Was "1.54.0"  # 2026-12-16 (2026-12-16q, NRG coordinator): the Era of the rows built on the headline fits is read from the fit window (headline_era), not typed "2005-2026", which it has not been since 1.48.0 (D-354). Label only; no value changes. Was "1.53.0"  # 2026-12-10 (N31, Martin: "Fix labels, keep ids"): 25_32 panel (a) names the sources by fall_decomposition.SOURCE_LABEL ("1993 fellings", "plantation edge"), not by their ids. Figure text only. Was "1.52.1"  # 2026-12-03 (J-48; Martin: "Drop the sign reason; AIC alone carries it"): the Headline_DeltaAIC_lincap_vs_exp note no longer gives the far-field sign ground, false on the 2010 window (exp c +6.80 vs observed +4.19). Note text only; no value changes. Was "1.52.0"  # 2026-12-03 (Martin, coordinator page: "Approve the test"): the recharge shift within the Western Dune cluster, C3f against C3o (fdec.recharge_within_cluster; keys fall_recharge_within_*); 25_32 panel (a) on a sequential scale; 25_35 the distance bands as a graph (b0064). Was "1.51.0"  # 2026-12-01 (Martin: "the interception graphs don't look that much different between periods.... They need to be averaged"): 25_34 leads with the group averages (geometric mean ratio, 95% bootstrap over wells, forest over open), the wells behind them in panel (b). Was "1.50.0"  # 2026-11-30 (Martin: "Could it be increased interception"; "make it a pipeline test. The only things I can see is that the canopy started to close around those dates"): 25_33/25_34 the recharge shift (fdec.recharge_shift: beta_1 after the fall over before it, forest against open, rule RECHARGE_* fixed before the run). Was "1.49.0"  # 2026-11-30 (Martin: "start with CEH11 and the source fit"): 25_30 reference check (fdec.reference_check: is each inland reference coast-affected?); 25_31/25_31b/25_31c/25_32 the 2009 drawdown as a diffusive arrival from the shore, the plantation edge, the 1998 fellings or a free point, against one drop everywhere at once (fdec.source_fit). Was "1.48.0"  # 2026-11-30 (D-354, Martin: "yes move to the 2010 window"): the headline coastal fits (full, forest-free, C3-only, canopy-controlled) and everything built on them - delete-one-well errors, covariate range, seasonality, cluster partition, distance bands - start at COASTAL_FIT_START (= RECORD_FIT_START, D-347). The window sweep, rolling windows, before/after-2011 split and step tests keep the whole record (their subject is the window or the step). Was "1.47.0"  # 2026-11-30 (Martin: "Could we shorten the comparison window to only where all wells have water in them during the summer"): the fall window sensitivity, 25_29 (utils/fall_decomposition 1.4.0 window_sensitivity; keys fall_win_*, fall_dry_summer_wells_*, fall_smin_n_dry_*). Additive. Was "1.46.0"  # 2026-11-30 (Martin: "The fall should be indexed by msl as summer minima are incomplete"): the fall decomposition (25_23/25_24, utils/fall_decomposition 1.2.0) is on the mean spring level; distance_band_decomposition takes a metric, and the spring band table is written beside the summer one (25_17c; keys band_spring_*). The summer tables and keys are unchanged. Was "1.45.0"  # 2026-11-30 (Martin: "Add every number marked into the pipeline"; the replacement Paper C): the 2009 fall decomposed by each well's own Model B run forward from its first reading (utils/fall_decomposition.py): 25_23 per well, 25_24 by distance band, 25_25 the monthly residual and its near-minus-far series (Script 40 reads it), 25_26 the headline panel fit with a per-well memory covariate; report keys fall_* and memcov_*. Was "1.44.0"  # 2026-11-29 (Martin: Paper 2's coastal section, "we need to do option A and option B"): the cluster partition is also written on the D-347 window (25_03_cluster_partition_from_2010.csv and the spring twin): the forest-free headline refitted, and the per-well and balanced-mean trends recomputed, from RECORD_FIT_START; the 2005-2025 partition is unchanged. Additive. Was "1.43.0"  # 2026-11-27 (D-348; Martin: "report 'not estimable'"): a partition row needs PARTITION_MIN_WELLS = 3 panel wells; C3f has two (NW9, NW11: four of its six wells are in the BACI clearfell zone) and is written not estimable. Was "1.42.0"  # 2026-11-27 (D-348): cluster partition rows (25_03 and the record-length table) and the C3-only fit from cluster-level wells (boundary and set-aside reference wells out); per-well panels keep every well; C5 rows annotated as C3f. Was "1.41.1"  # Hollingham (2026) — 2026-11-26 (D-347 (5)): the before/after-step fits keep the
#   whole record (start=None); their subject is the 2009 step. Nothing else changes.
# 1.41.0  # Hollingham (2026) - 2026-11-25 (later; Martin, Paper C). (1) THE RIDGE BUFFER ("We do have a
#   ridge outline - it's the 20 m contour. Use 200 m from the 20 m contour"): ridge_distances() takes the bedrock ridge as
#   the largest connected region of the LiDAR DTM (paths.DATA_DEM) at or above RIDGE_CONTOUR_M (holes filled; the ~150
#   other >= 20 m patches, each < 0.3 ha, are dune crests and are reported, not used), and the open-dune set now also
#   drops every well inside it or within RIDGE_BUFFER_M of it. 25_17b gains dist_ridge_m, inside_ridge,
#   dist_any_20m_m (distance to ANY ground >= 20 m, for comparison) and dem_ground_m; 25_17 gains ridge_buffer_m.
#   (2) 25_20's retreat reads Script 40 1.10.0's 2006-2009 and 2009-2017 epochs in place of 2006-2017
#   (RETREAT_EPOCH_PAIRS), so the before-window retreat is the measured 2006-2009 + 2009-2017 rates.
#   (3) THE 2014-15 SECOND STEP (Martin: the wells nearest the clearance should be the ones most affected):
#   two_step_test() adds to 25_21, for every tested well, a second level shift searched over STEP2_WINDOW
#   (2014-10 to 2015-04, the window Martin asked about) with the well's best single step held at its 25_21 date, its HAC
#   (Newey-West, STEP2_HAC_LAGS) standard error and t, AIC/BIC against the one-step model, the unrestricted best
#   second step, and the well's distance to the shore clearance; first_step_group labels the 2009 and 2014-15
#   groups; twostep_* report numbers summarise the 2009 coastal group. Additive except 25_20's retreat columns.
# 1.40.0  # Hollingham (2026) - 2026-11-25 (Martin, Paper C). Paper C drops clusters: the decline is split by
#   DISTANCE FROM THE SHORE (0-300, 300-600, 600-900, 900-1300, >1300 m; CEH11 is a member of 600-900 m and is not
#   reported on its own, Martin 2026-11-25): 25_17 / 25_18 / 25_19, band_* report numbers; 25_17b lists every band well (distance, years, own slope, in_forest, short_record) and
#   25_19 draws short-record wells open, because short rising records (LIS1, D25, CEH39) pull the 600-900 m all-wells
#   basis; 25_17 carries both bases (all wells; >= 19 years) side by side with their counts.
#   OPEN-DUNE sensitivity (Martin: "a dune only transect beyond the influence of the forest and rock ridge"): 25_17,
#   25_17b, 25_18 and 25_20 carry spec = network | open_dune; open dune = in_forest 0, CEH12 out, and beyond Script
#   20's drawdown_lambda of the forest_boundary.geojson edge; a band with < 3 wells on a basis is not computed. Band well set = the full panel with the clearfell COASTAL controls CEH17 / CEH19 back in
#   (load_panel(clearfell_zone=BAND_CLEARFELL_ZONE)); EDGE CEH16 / CEH31 stay out. Applied to the bands only: on the
#   whole panel it would move the full-network fit, 25_02 and 25_03; the forest-free headline drops both wells on land
#   cover either way (asserted in main()). 25_20: the headline specification before/after 2011 (split years 2010-2012),
#   with the raw <600 m less >1300 m contrast and Script 40's retreat (guarded read of 40_01) and a printed verdict;
#   split2011_* numbers. Breach tests (Martin: the pre-2011 fall as a breached low-permeability layer): 25_21 step vs
#   trend per well with the CWB covariate, step propagation against distance from the shore and from data/geo/clay.kml,
#   25_22 Model B beta_3 and implied floor before/after the coastal median step date; breach_* numbers and a printed
#   verdict. Additive: 25_01-25_16 and every existing report number are unchanged.
# 1.39.0  # Hollingham (2026) - 2026-11-23 (J-33). Also writes 25_05a_gradient_fits.jpg: panel (a) of
#   25_05 alone (summer minimum), for Paper C Figure 3, whose decomposition is a table. 25_05 itself is unchanged.
# 1.38.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). The beta3_recursion covariate of
#   25_15 runs Model B: Script 03's coefficients (Model B since 03 1.31.0) at the panel-median implied datum
#   (implied_datum_m = DRAINAGE_DATUM - alpha/beta_3) in place of DRAINAGE_DATUM; panel wells whose implied datum is
#   not below ground are left out of the medians and counted (basis implied_datum_m, n_wells_excluded_datum).
# 1.37.0  # Hollingham (2026) — 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 §4.10.3 quotes the window sweep's well count at the first window and its fewest, and the typical
#   reach once the window starts after the reach's step down; new rows window_sweep_n_wells_first,
#   window_sweep_n_wells_min (forest-free 25_12 windows) and window_sweep_L_median_after_2007_08 (median L_m over
#   the usable forest-free windows from the largest window-to-window fall in L onward; the last window
#   before it is carried in Era). The open-dune residual spread report9 quotes is already written as
#   OpenDune_balanced_less_coastal_spread (1.30.0); not duplicated. Emit-only; no value moves.
# 1.36.0  # Hollingham (2026) — 2026-10-09. The exponential form is refitted once per withheld
#   well as the linear-capped headline is (Martin 21:0x, "Compute it"): report9 §4.10.2 quotes the
#   exponential decay length with the NOMINAL L_se of 25_01, in a paragraph whose uncertainties are on
#   the well basis (D-147). New rows exp_loo_n_wells, exp_delta0_well_basis_se_mm_yr,
#   exp_L_well_basis_se_m, exp_c_far_well_basis_se_mm_yr (same jackknife, same delta0_leave_one_out()
#   with the exponential form, p0 and bounds of the ff_exp fit). Emit-only; no value moves.
# 1.35.0  # Hollingham (2026) — 2026-10-09. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09,
#   Martin 19:27 "go ahead"): every number report9 quotes comes from a key a script writes.
#   (a) c_far_well_basis_se_mm_yr (+ _ci_lo/_ci_hi): the delete-one standard error of the far-field
#   asymptote c, the same jackknife as delta_0, delta_ref and L (D-147). report9 §4.10.2 quoted the
#   NOMINAL c_se from 25_01 as its uncertainty, against the paragraph's own well-basis rule.
#   (b) Check2_slope_years_min/_median/_max: the record lengths (n_years) of the summer-minimum slopes
#   over the wells in the Check 2 join — report9 §4.12 "14 to 21 years (median 16)", until now
#   computed by hand (chat 2026-09-30, "False flags in artifact items"). Emit-only; no value moves.
# 1.34.0  # Hollingham (2026) — 2026-10-07. cluster_partition() also carries how far each
#   cluster's coastal component moves with the reach (Martin 2026-10-07, "New values, with the reach
#   range"): coastal_gradient_at_L_ci_lo/_hi_mm_yr (and _pct_of_basis) evaluate the per-well average at
#   the well-basis CI ends of L_cg with δ₀ held at the headline (one at a time, so an overstatement:
#   δ₀ and L covary), and coastal_gradient_loo_min/_max_mm_yr (and _pct) take the same average under
#   each delete-one-well refit of the headline (25_16), which moves δ₀ and L together. Additive
#   columns; no existing value moves.
# 1.33.0  # Hollingham (2026) — 2026-10-07. cluster_partition(): each cluster's
#   coastal component is the mean over its wells of the capped profile, not the profile at the
#   cluster's mean distance (Martin, 2026-10-07: "some of the C3 wells are clearly within the coastal
#   reach and some are without"; "Yes: per-well average, then rerun"). Same averaging as the
#   balanced-mean basis and as tier_profile(). The at-mean value stays beside it as
#   coastal_gradient_at_mean_dist_mm_yr, with n_wells_within_reach. 25_03 values move; 37b follows.
# 1.32.0  # Hollingham (2026) — 2026-09-29. T-96: 25_report_numbers.csv gains rows for
#   quantities the report quoted from a note, a comment or a difference of two rows:
#   far_field_c_vif_raw_series / far_field_c_r2_raw_series (report9 §4.10.3, the raw-series
#   collinearity, from the new raw_series_time_vif; the "about 151" in the fit_panel comment dates from
#   an earlier record), ForestFree_ref_disagreement_lincap_vs_exp (§4.10.2, the 150 m counterpart of
#   the d=0 row), delta0_loo_max_to_second_ratio (§4.10.2), Check2_msl5raw_vs_summermin_n (§4.12,
#   report10 §5.7.2), BACI_corroboration_<tier>_<zone>_distance_contrast (report10 §5.5), and
#   CorrectionDiag_r2_distance_pct / CorrectionDiag_resid_sd per donor fit (report10 §5.7.7, from
#   25_14). Emit-only; no existing row or output changes.
#
# 1.31.0  Hollingham (2026) — 2026-09-28. T-91: 25_report_numbers.csv also carries
#   (a) the fixed-length rolling-window sweep summary report9 §4.10.3 quotes — per window length, over
#   the USABLE windows of 25_13, the mean and SD of the far-field constant c, the window count and
#   corr(c, climate term) — and (b) the open-dune decomposition report10 §5.8.2 quotes — per cluster
#   outside FOREST_CIDS, the balanced observed decline less the modelled coastal gradient (summer
#   metric, the report basis) and its well count, plus the across-cluster mean and max-min spread.
#   Computed from the in-memory rolling frame and summer partition; no existing row or output changes.
#
# 1.30.0  Hollingham (2026) — 2026-09-28. T-91: build_report_numbers gains six
#   parameters the Methods Supplement cites but the emit did not cover: forest-free exponential c,
#   the exp-vs-lincap AIC delta on the full-network and C3-only specs (alongside the existing
#   forest-free one), the d=0 disagreement between the two forms, the exponential form's inland
#   zero-crossing distance, the C5 balanced-annual and per-well-mean observed rates, and the
#   window-sweep correlation/bias of c against the observed far-field trend. No existing row changed.
#
# 1.29.1  Hollingham (2026) — 2026-09-26. The category-wide warnings.filterwarnings
#   ignore (RuntimeWarning, FutureWarning) is removed, with its now-unused `import warnings`: no pipeline
#   module silences its warnings (T-81, D-155). Probed with the filter off
#   against the committed CSVs, this module raised no warning; outputs unchanged.
#
#   Prior 1.29.0: Hollingham (2026) — 2026-09-23. The three sweep-grid
#   loops that dominate this script's runtime now report progress through
#   console_utils.track(): the per-window refit loop in window_sweep()
#   (in-place bar), the per-window refit loop in rolling_window_sweep()
#   (in-place bar), and the per-well refit loop in delta0_leave_one_out()
#   (in-place bar, total=len(meta)) — none of their bodies print per
#   iteration. Martin, 2026-09-23: a script that runs past 30 s shows
#   progress (T-76). No output changes.
# 1.28.1  # Hollingham (2026) — 2026-09-21. Comment only: the spring window is
#   the readings dated March-May, months 2-4 in the bucketed frame (config, D-189).
# 1.28.0  # Hollingham (2026) — 2026-09-09. Panel SIZE becomes a
#   committed cell: 25_01_panel_fit_parameters.csv gains n_wells beside n_obs,
#   the count of distinct wells actually fitted in that row's panel. fit_panel()
#   has returned n_wells since the matched-window subsets needed it (25_11); the
#   parameters table simply never wrote it out, so the report described its own
#   panels in prose from a count no artefact held — which is how "72 wells"
#   survived D-046 and D-048 in report9 §4.10.2 and report8 (W141). Emission
#   only: one new column, no point estimate and no other output changes.
# v1.27.0  # Hollingham (2026) — 2026-09-09. Well-basis uncertainty (D-147):
#   the delete-one refits of 1.26.0 also give a standard error for delta_0, the
#   reference-distance rate and L_cg with the WELL as the unit of independence,
#   which is what the documents now quote. New report numbers
#   delta0_well_basis_se_mm_yr (renamed from delta0_loo_jackknife_se_mm_yr),
#   delta_ref_well_basis_se_mm_yr, L_well_basis_se_m and their *_ci_lo/_ci_hi at
#   +/-1.96 SE. The fitted (row-basis) SEs stay in 25_01 as the model's nominal
#   precision. Emission only; no point estimate and no other output changes.
#   Spec NRG_spec_well_based_se_2026-09-09.md.
# v1.26.0  # Hollingham (2026) — 2026-09-09. Leave-one-out leverage of
#   delta_0 on the headline panel: 25_16_delta0_leave_one_out.csv (one row per
#   forest-free well, the headline refitted with that well withheld) and eight
#   delta0_loo_* keys in 25_report_numbers.csv (highest-leverage well and shift,
#   runner-up, jackknife SE, range). D-046 requires the ceh3 sensitivity to be
#   stated wherever delta_0 is quoted; until now the figure lived in a changelog
#   working table and no document could quote it. Emission only; every existing
#   output is untouched (the LOO reads the fits, never writes them). A withhold-
#   nothing control must reproduce the headline to machine precision (assert).
#   Spec NRG_spec_script25_delta0_loo_2026-09-09.md.
# v1.25.0  # Hollingham (2026) — 2026-09-04. Emits
#   climate_plus_far_field_mm_yr = climate_cwb_mm_yr + far_field_offset_mm_yr in
#   25_03_cluster_partition.csv, the identified "climate + far-field" component
#   report9 Table 1.20 displays. Committed as a first-class pipeline number so the
#   table cell traces to a CSV column rather than being summed at render time
#   (D-126: the config never computes; the script emits derived quantities).
#   Emission only; no existing value changes. See CHANGELOG_delta 2026-09-04w.
# v1.24.0  # Hollingham (2026) — 2026-09-03. D-035: the 25_15
#   covariate-range fit outputs (delta_0/L/c, their SEs, AIC) are now STORED at
#   full precision — the 7 store-time round() calls removed, rounding left to the
#   display point. No cited number moves (the range is quoted coarsely, "about
#   -28.5 to -31.5 mm/yr" / "900 to 1050 m"); rounding_lint 40 -> 33 (= baseline).
# v1.23.0  # Hollingham (2026) — 2026-09-02. ADDS 25_15, THE
#   CLIMATE-COVARIATE SPECIFICATION RANGE (W136). The published fit conditions
#   on the cumulative water balance; 25_15 refits the SAME forest-free
#   linear-capped specification against five decayed-memory accumulators and
#   the SSM's own forward recursion, and publishes the spread of delta_0 and L
#   across them. Nothing is adopted — the CWB remains the published covariate.
#   The band the Methods Supplement quotes came from a working note no script
#   could regenerate, so it went stale on every run that touched the fit and no
#   gate could see it; under D-006 a sensitivity is citable only once it is a
#   pipeline output. The four endpoints are also registered in
#   25_report_numbers.csv. load_cwb is refactored onto _wb_anomaly and returns
#   an unchanged series.
#
# v1.22.0  # Hollingham (2026) — 2026-09-02. 25_04 EMITS THE
#   SCALE THE DRIFT COEFFICIENT MULTIPLIES — `drift_scale` with its units —
#   so the table carries all three of coefficient, scale and absorbed rate
#   rather than two of them and an arithmetic step the reader has to trust.
#   That step is precisely what v1.20.0 got wrong. Under the coastal design the
#   scale is the tier's coastal differential in mm/yr; under the easting design
#   it is the easting separation in metres.
#
#   This is what report9 Table 8 is rebuilt from. The table becomes s_coast-only
#   (Martin's ruling, this date): the published design is the coastal one, and
#   the report states what the analysis uses rather than carrying a
#   re-parameterisation the reader would then have to be told why they are
#   seeing. D-111's equivalence keeps its own artefact in
#   10a_02b_drift_design_equivalence.csv, cited by no document.
#
# v1.21.0  # Hollingham (2026) — 2026-09-02. THE DRIFT
#   COEFFICIENT'S UNITS, NOT ONLY ITS NAME. v1.20.0 resolved the column by
#   accessor and then fed the result into the easting design's conversion,
#   coef x dE x 12 x 1000. Under the coastal design the coefficient is the
#   DIMENSIONLESS amplitude s_coast, order 1, not a per-metre-easting slope of
#   order 1e-6 — so the script ran, wrote, and emitted
#   baci_absorbs_mm_yr = -309,628,313 mm/yr against a model prediction of +0.3,
#   every row `consistent = no`, into the file behind report9 Table 1.8.
#
#   THAT IS WORSE THAN THE CRASH IT REPLACED and it is worth saying why it got
#   through. v1.20.0 was "verified" by checking that the filter selected 8 rows
#   where the literal selected 0. The rule in CLAUDE.md is that a script is not
#   verified until the ARTEFACT has been read back, and the selection is not the
#   artefact. Resolving a column's NAME by accessor without resolving its UNITS
#   is half a fix, and the half that was done is the half that hides the other.
#
#   The conversion now branches on the resolved drift column: xi x the tier's
#   coastal differential (mm/yr, from coastal_differential_mm_yr, the helper
#   added under D-111 and not used here until now) under the coastal design;
#   the unchanged easting arithmetic otherwise. 25_04 gains a `drift_design`
#   column so the artefact records which question each row answers.
#
#   AND THE COMPARISON'S MEANING CHANGES WITH THE DESIGN — a caveat for the
#   documents, not just the code. Under the easting design 25_04 set two
#   independent constructions against each other. Under the coastal design the
#   covariate IS the gradient field, so the test is close to asking whether
#   s_coast = 1. Still not identical — the differential comes from 25_14 under
#   the donor fit while model_predicts_mm_yr is averaged over each side's wells
#   from the headline fit — but no longer independent corroboration.
#
# v1.20.0  # Hollingham (2026) — 2026-09-02. THE DRIFT
#   COEFFICIENT NAME IS NO LONGER TYPED HERE. baci_corroboration() filtered
#   Script 10a's coefficient table on the literal `easting_x_time`. D-111 made
#   the coastal design the published one, so 10a emits `coastal_x_time`, the
#   filter matched nothing, and the pipeline died at this script on a full run.
#
#   THE FAILURE MODE MATTERS MORE THAN THE FIX. The empty filter returned a
#   column-less DataFrame; the caller wrote it to 25_04_baci_corroboration.csv,
#   which `to_csv` renders as a SINGLE NEWLINE over a good committed artefact;
#   and only then did the next statement raise a KeyError on a column that no
#   longer existed. So the traceback named a display line while the cause was
#   forty lines earlier and a committed output had already been destroyed. That
#   is the W128 shape recurring in a script that was never swept for it.
#
#   Two changes, because the two faults are independent. (1) The filter now
#   asks `drift_term()` — the clearfell_common accessor added for exactly this
#   under D-111 — which returns whichever of DRIFT_COLUMNS is present and
#   RAISES, before any write, when none is. The accessor was applied to the
#   PRODUCER (10a, twelve sites) and the consumers were not swept; this is the
#   first of them. (2) The 25_04 write now refuses an empty frame outright
#   rather than overwriting, so a different cause of emptiness leaves the
#   committed file stale — visible to output_lag — instead of blank.
#
#   Still carrying the literal and NOT fixed here: `10h_synthetic_impact_baci.py`
#   (nine occurrences, reads fit coefficients the same way and will break the
#   moment its inputs come from a coastal-design fit) and
#   `10k_four_zone_baci.py` (two, but it BUILDS the column it reads, so it is
#   self-consistent). Registered rather than swept in a hotfix.
#
# v1.19.1  # Hollingham (2026) — 2026-09-02. DATED NOTE ON 1.13.0,
#   which is not rewritten: dated records in this project are not edited, and
#   1.13.0 is an accurate account of what was built and why it was built THEN.
#   Its stated reason is nevertheless overturned. It says 25_13 carries c, the
#   CWB contribution and their sum together "because the two are not separately
#   identified". They ARE separately identified — variance inflation 1.01 on the
#   within-well and month-demeaned design, r = +0.084, condition number 3.54 —
#   and D-105 (2026-08-31) settled what the spread actually is: c_far is a
#   WINDOW-AVERAGED far-field rate, correctly estimated on every subset, with no
#   composition effect. Crossing the window and well-set axes gives long-record
#   +6.76 ± 1.01 against short-record +7.22 ± 0.66, a difference of 0.46 ± 1.20;
#   the whole 15.3 mm/yr spread is the window axis.
#
#   THE EMISSION IS UNCHANGED AND STILL RIGHT, on the better reason: the sum is
#   the quantity that is stable across windows while its two parts compensate at
#   r = −0.60 to −0.82, so plotting all three is what makes the compensation
#   visible. What changes is why, not what. No value moves and nothing reruns.
#
# 1.19.0  # Hollingham (2026) — 2026-08-28.
#   Store-time rounding removed from the seven columns of correction_applicability(), the 25_14
#   diagnostic added at v1.16.0 (D-035): the store now
#   carries what the pipeline computed and rounding happens where the number
#   is displayed. No published value moves — the stored precision was at or
#   above the displayed precision at every site — but rounding_lint counts
#   these and the count had gone up, which is how 304 accepted sites
#   accumulated across the pipeline in the first place.
#
# v1.16.0  # Hollingham (2026) — 2026-08-21.  Adds
#         correction_applicability() and its output 25_14, which carries the
#         three quantities that decide whether the fitted gradient can be
#         applied to individual wells as a correction rather than only read as
#         a population relationship: how many wells of each BACI tier are in
#         the panel the gradient was fitted on, how much of the variation in
#         per-well trend the distance profile accounts for and how far wells
#         sit from it, and the differential the profile predicts between the
#         impact zone and each control tier.  The BACI clearfell zone is
#         withheld from the fit panel by design, so the first of those is not
#         a detail: a correction built from this gradient would be returned to
#         the population it was built to exclude.  Emitted per metric, since
#         the per-well slopes it reads are a seasonal quantity; the profile is
#         the all-season headline in both cases and is named in the columns.
#         Additive: no existing output changes.
#
# v1.15.0  # Hollingham (2026) — 2026-08-21.  baci_corroboration()
#         gains the FAR-FIELD control tier, and emits the per-control-well
#         spread behind every tier row.
#
#         The corroboration test lives in distance-to-coast, so its power is
#         set by the distance CONTRAST between the impact zone and the control
#         tier.  The Climate tier's contrast is a few tens of metres, at which
#         the gradient model predicts a differential indistinguishable from
#         zero: that row was never a failed test of the gradient, it was a test
#         the contrast could not carry.  The Forest tier's control mean sits
#         inside the fitted reach's confidence interval, so those controls may
#         carry a gradient component themselves, which biases the measured
#         contrast toward zero by an unquantified amount.  The far-field tier
#         is selected on distance and clears the reach's upper bound, so it is
#         the row that puts the gradient model at risk.  Membership and the
#         admission criterion live in clearfell_common; the reason NW4 is
#         excluded is recorded there too.
#
#         25_04 gains two rows and NOTHING ELSE — same columns, same values,
#         same order for the four rows already in it.  25_04b is new: every
#         control tier's members carried through the same comparison one at a
#         time, so a tier verdict is never read without the spread behind it.
#         The far-field tier spans a wide band of distances by construction and
#         its members need not respond alike; the spread is emitted for the
#         established tiers on the same footing, so it can be judged against
#         them rather than against zero.
#
# v1.14.0  # Hollingham (2026) — 2026-08-21.  Both window
#         sweeps gain an IDENTIFIABILITY test, and 25_13's figure loses its
#         confidence band.  The bound test alone passed fits whose fitted reach
#         ran past the far end of the network: beyond the observed distance
#         range the decay is near-linear in d, so delta_0, L and c stop being
#         separately identified and the search trades one against the others at
#         almost no cost in fit.  Nothing sits at a bound in that regime, so
#         at_bound cannot see it, and the Wald standard error on c goes to
#         millions of mm/yr while the row still reads usable.  New
#         sweep_usability(), shared by window_sweep and rolling_window_sweep so
#         the two outputs cannot come to mean different things, rejects a fit
#         whose reach exceeds the maximum distance in THAT window's own panel —
#         measured from the panel at run time, never typed, since it moves with
#         the well set.  Both CSVs gain reach_exceeds_panel and
#         panel_max_dist_m; rejected rows stay in the file with usable=False, as
#         before.  The guard is inert in 25_12 on the current well set and is
#         applied there for consistency, not because it bites.  In 25_13 it
#         moves the reported per-length means materially, which is the point of
#         adding it.  Figure: the 95% band on c is removed — one window with a
#         very wide interval filled a panel across a run of years and read as a
#         highlighted epoch rather than an interval — and is replaced by the
#         between-window spread of c against its median within-window standard
#         error, stated per panel and in the footnote.  Panels now scale to
#         every plotted value, rejected fits included, so no marker is clipped.
#
# 1.13.0 — Hollingham (2026) — 2026-08-20.  Adds the
#         fixed-length rolling-window sweep, 25_13_rolling_window.csv / .png,
#         beside the moving-start sweep in 25_12.  25_12 pins the window END at
#         the panel's last month and moves only the START, so the window also
#         gets shorter as the start moves later: where the window sits in the
#         record and how much record it contains are varied together, and a
#         parameter that moves across that sweep cannot be assigned to either.
#         The new sweep holds the length constant and slides the whole window,
#         repeating the slide at each length in config.ROLLING_WINDOW_YEARS
#         (new, with config.ROLLING_WINDOW_STEP_MONTHS for the step), so the
#         two axes are separated and the spread at one length can be compared
#         with the spread at another.  Each row carries the fitted constant c
#         AND the CWB-covariate contribution beta_cwb*d(CWB)/dt over the same
#         window, plus their sum, because the two are not separately identified
#         — the sum is the quantity the panel actually recovers, and the figure
#         plots all three against the window midpoint so their relationship is
#         visible rather than asserted.  New rolling_window_sweep() and
#         plot_rolling_window(), reusing fit_panel / build_design / cwb_trend
#         and the same at-bound rejection rule as window_sweep (fits on a
#         parameter bound are written out with usable=False, never dropped
#         silently).  Reported only: nothing downstream reads 25_13 and the
#         published delta_0 / L / c are unchanged.  New paths
#         OUT_25_ROLLING_WINDOW / _FIG.
#
# 1.12.0 — Hollingham (2026) — 2026-08-20.  ceh12 leaves the
#         coastal-gradient population on geological grounds (D-048, Martin's
#         ruling).  It sits on the northern bedrock ridge, roughly 20 m above
#         the next-highest well in the network, so a shoreline 1.1 km away
#         cannot drain it.  It was ALREADY absent from the forest-free headline
#         — but incidentally, as a canopy well, because its in_forest flag is
#         true.  That was the wrong reason and a fragile one: it would have
#         re-entered silently had the canopy flag changed, and it was still
#         inside the canopy-controlled fit, where a bedrock well contributed to
#         the estimate of extra drift under pine.  Excluded now via
#         config.COASTAL_GRADIENT_EXCLUDED_WELLS, before the cluster
#         restriction, so no specification can pick it up.  Measured effect:
#         the headline does not move at all; the full-network d0 moves 0.02 and
#         the canopy drift 0.12 mm/yr.  The change is for the well set to be
#         right, not for the numbers.
#
# 1.11.0 — Hollingham (2026) — 2026-08-20.  The headline
#         coast-edge trend is quoted at a reference distance the network
#         actually covers, not at d = 0 (D-047, Martin's ruling this session).
#         delta_0 is the decay amplitude at the shoreline, where no well sits,
#         so it is an extrapolation beyond the data — and it is the one
#         distance at which the two decay forms disagree materially, while over
#         the observed range they track each other closely.  A headline at
#         d = 0 is therefore a headline whose value is set by a functional-form
#         choice the data cannot make.  New config constant
#         COASTAL_REFERENCE_DISTANCE_M; new delta_at_distance(), which
#         propagates the FULL parameter covariance by the delta method rather
#         than the diagonal (delta_0 and L are strongly correlated in a decay
#         fit) and takes its gradient by central finite differences on the
#         decay function, so it works unchanged for either form or any form
#         added later.  25_01 gains ref_distance_m / delta_ref_mm_yr / _se /
#         _ci_lo / _ci_hi; 25_report_numbers gains
#         Headline_coastal_rate_at_ref and Headline_reference_distance, and
#         Headline_fit_delta_0's note now labels it an extrapolation and points
#         at the new key.  main() warns if a well-set change ever leaves the
#         reference distance inside the nearest well.  The cluster attribution
#         and the BACI corroboration already evaluated the fitted decay at a
#         cluster's mean distance, so this makes the headline consistent with
#         the quantities derived from it rather than adding a convention.
#         AIC NOTE: on this well set the exponential form is favoured on every
#         specification (forest-free -4.9, full -4.4, C3-only -15.5), not the
#         "delta-AIC 0.1, near-indistinguishable" the documents still assert.
#         The linear-capped form is retained as the headline form on the
#         Dupuit-Forchheimer strip-aquifer interpretation AND because the
#         exponential's far-field asymptote has the wrong sign against the
#         observed far-field trend; both are stated rather than the AIC margin
#         being claimed in its favour.
#
# 1.10.0 — Hollingham (2026) — 2026-08-20.  The forest-free
#         specification now excludes on LAND COVER, not on cluster (D-046,
#         Martin's ruling this session).  "Forest-free" filtered
#         ~cluster.isin(FOREST_CIDS), so it dropped ceh3, nw8 and lis1 —
#         open ground on the in_forest flag, excluded only because they cluster
#         with the forest — and retained ceh12 and nw11, which are under canopy
#         but cluster C2/C3.  The exclusion therefore selected on the very axis
#         being fitted: ceh3 sits 176 m from the shore, the second-nearest well
#         in the panel, and carries 2-4 mm/yr of delta_0 by itself.  The panel
#         goes 60 -> 61 wells and the headline delta_0 -26.42 -> -31.33, which
#         is where the uncontrolled full fit (-31.71) and the canopy-controlled
#         fit (-32.36) already sat.  The specification now means what its name
#         says.  Where Script 01 has not written in_forest, the C4/C5 proxy
#         stands in and reproduces the old exclusion exactly, so a first-pass
#         run degrades to the previous behaviour rather than to a third answer.
#
# 1.9.0 — Hollingham (2026) — 2026-08-20.  Wires the canopy x
#         time regressor into an EMITTED fit.  1.8.0 added forest_term to
#         fit_panel but never called it with forest_term=True, so the canopy
#         control existed in the code and reached no artefact: 25_01 carried no
#         canopy-controlled row and nothing downstream could read one.  main()
#         now fits the FULL network with forest cover controlled (source
#         "full_canopy", both decay forms) and fit_panel returns the absorbed
#         canopy drift as beta_forest_mm_yr, which is the quantity of interest —
#         how much faster the water table falls under canopy, net of distance to
#         the coast.  Reported in 25_report_numbers.csv.
#         AIC CAVEAT.  k counts the non-linear parameters only; the CWB slope,
#         the month fixed effects and the canopy term are absorbed by the FWL
#         step and are not counted.  AIC is therefore comparable only WITHIN a
#         linear block: full vs full_canopy must not be compared on it.
#
# 1.8.0 — Hollingham (2026) — 2026-08-20.  Adds the fit-window
#         sensitivity sweep (25_12) and an optional canopy x time regressor.
#         WINDOW SWEEP.  25_11 varies the WELL SET; 25_12 varies the WINDOW
#         with the well set held fixed, which is the axis that actually moves
#         the far-field constant.  Sweeping the first month from 2005-03 to
#         2014-02 on the forest-free panel moves c from -0.17 to +24.18 mm/yr
#         while delta_0 stays negative throughout — c is a property of the fit
#         window, not a rate, and is not quoted as one anywhere.  Each row
#         carries the OBSERVED far-field trend over the same window
#         (balanced annual mean, wells beyond WINDOW_SWEEP_FAR_FIELD_M), so
#         the constant is judged against an observable rather than asserted
#         meaningless: it tracks that trend (r about +0.5) but is biased high
#         by roughly 6 mm/yr and swings several times as far.  Fits sitting on
#         a parameter bound are written out with usable=False rather than
#         dropped silently.
#         CANOPY TERM.  fit_panel(forest_term=True) adds a canopy x time
#         regressor keyed on the in_forest LAND-COVER flag Script 01 v1.12.0
#         writes, so the full network can be fitted with forest cover
#         controlled explicitly instead of testing the confound by dropping
#         the forested clusters and comparing subsets.  load_panel falls back
#         to the C4/C5 cluster proxy with a warning until Script 01 is rerun;
#         the proxy disagrees with the footprint at six wells, so the fallback
#         is a degraded answer, not an equivalent one.
#
# 1.7.0 — Hollingham (2026) — 2026-08-20.  Two defects in the
#         panel well-set, both of which biased the headline coast-edge anomaly.
#         (a) EXTENDED-WELL CLUSTERS.  load_panel() took cluster from
#         03_master_data, which covers the reference network only, so all 18
#         extended wells arrived as NaN.  exclude_forested filters on cluster
#         and NaN.isin(FOREST_CIDS) is False, so no extended well was ever
#         excluded: the "forest-free" panel silently kept ceh3 and nw8
#         (best-match C5) and ceh15, lis1, nw12 (best-match C4), with ceh3 at
#         176 m one of the three nearest wells to the shore.  Cluster is now
#         filled from the sitewide Pearson audit, the same source Script 18
#         uses for extended wells (S.12).  Four wells best-matching C3
#         (ceh38, nw8b, p1, pe) correspondingly join the C3-only fit.
#         (b) SCRAPE EXCLUSION.  SCRAPED_WELLS = ["ceh36"] was a per-script
#         local contradicting config.SCRAPE_KML_FILES, which names six wells
#         inside scrape footprints.  Treatment now comes from
#         scraping_common.apply_scrape_treatment(): ceh40/41/42 were installed
#         after their scrape and are dropped; ceh18/ceh21 were scraped in
#         October 2023 only and are censored at that date, keeping 87% and 85%
#         of their records rather than losing two near-shore anchors.
#         Effect on the forest-free linear-capped fit: delta_0 -29.22 -> -26.42
#         (SE 1.91 -> 2.25), L 900.7 -> 963.9, c +0.18 -> -0.17, 68 -> 60
#         wells.  L is unmoved within one SE; delta_0 moves by 2.8 mm/yr.
#
# 1.6.2 — Hollingham (2026) — 2026-08-19.  Console/comment text
#         only: 25_11's "nothing downstream reads it" is true again — Script 09f
#         read it for one afternoon and no longer does (D-043).  The 1.6.1 text
#         is reverted; the module comment records the round trip so the next
#         reader does not have to.
#
# 1.6.1 — said 09f reads identified_sum_mm_yr for its far-field band (D-042).
#         Superseded by 1.6.2 the same day; the band was withdrawn.
#
# 1.6.0 — Cluster attribution rebuilt onto a declared, balanced observed basis.
#         25_03 previously subtracted (gradient + c) from the Script-14
#         cluster-CENTROID slope and called the remainder "residual", so three
#         different bases met in one table: the panel δ(d) is CWB-adjusted and
#         all-season, the 25_02 per-well slopes are raw annual seasonal-metric
#         OLS, and the observed column was a centroid slope.  The decomposition
#         is now computed against observed_balanced_annual_mean_mm_yr — the
#         slope of the annual cross-well mean of the per-well seasonal metric,
#         which uses the per-well well-set but is not an average of
#         differently-windowed fits — and decomposition_basis names that column
#         in the file.  c is NOT separately identified: it trades off against
#         the CWB covariate's trend contribution, so the fitted constant is
#         carried as far_field_offset_mm_yr (its literal meaning) beside a new
#         climate_cwb_mm_yr = 1000·β_cwb·d(CWB)/dt, and only their sum is
#         recoverable.  predicted_climate_mm_yr → far_field_offset_mm_yr,
#         predicted_total_mm_yr → modelled_total_mm_yr, residual_mm_yr →
#         unexplained_mm_yr, *_pct_of_observed → *_pct_of_basis: every rename is
#         a column whose meaning or basis changed, so a stale reader gets a
#         KeyError rather than a silently different quantity.  δ₀ and L are
#         untouched — no refit of the headline model.  New: 25_10 record-length
#         composition (why the old table looked plausible) and 25_11
#         matched-window sensitivity (REPORTED ONLY, not adopted).  fit_panel()
#         additionally returns the absorbed CWB coefficient; its search, popt,
#         perr and AIC are unchanged, so 25_01/25_02/25_04/25_09 reproduce.
#         Store-time rounding removed from 25_03 (D-035).
# 1.5.1 — Added fit_season_interaction(): a full-panel single-model test of
#         whether the coastal-retreat gradient is itself seasonal —
#         δ(d)·t·(1 + γ·spring), H0 γ=0 — emitting 25_09_season_interaction_test.csv
#         (forest-free lin-cap + exp).  fit_panel() is untouched (byte-identical).
#         Also moved the 25_08 comparison legend outside to the right.
# 1.5.0 — Added the spring mean (Mar–May) as a second per-well seasonal metric,
#         run through the identical partition code path as the summer minimum.
#         The panel fit / coastal-retreat gradient is ALL-SEASON
#         (metric-independent) and remains the headline; it is applied to BOTH
#         metrics.  compute_per_well_slopes() gains a metric argument (spring:
#         Mar–May calendar-year mean, strict 3-of-3 guard) and cluster_partition
#         is run per metric against the matching Script 14 CSV (summer vs the new
#         14_spring_trend_stats.csv).  main() runs both metrics in one pass
#         (optional --metric flag for ad-hoc single-metric runs).  New outputs:
#         25_02_per_well_spring_mean_slopes, 25_03_cluster_partition_spring,
#         25_05/25_07 spring figure analogues, and 25_08 spring-vs-summer
#         comparison (CSV + figure).  25_01 gains six MAM-only panel refits as
#         sensitivity rows beside the all-season rows.  25_04 (BACI
#         corroboration) is metric-independent and is NOT re-emitted.  All
#         committed summer outputs (25_01 prefix, 25_02, 25_03, 25_04, 25_05,
#         25_06, 25_07, 25_report_numbers) reproduce byte-identically.  Mirrors
#         the 09c/10d/10l/14 seasonal refactor; spring season/rule from config.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from scipy.optimize import least_squares
from scipy.stats import t as t_dist
from scipy.stats import pearsonr, spearmanr

# ── Pipeline imports ──────────────────────────────────────────────────────────
_HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(_HERE))

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped, track,
)
from utils import paths  # noqa: E402
from utils.fall_decomposition import SOURCE_LABEL as _fdec_label  # noqa: E402  # 1.53.0 (N31): source labels, not ids
from utils.config import (  # noqa: E402
    CLUSTER_COLOURS, CLUSTER_LABELS, FOREST_CIDS,
    MSL_SPRING_MONTHS, MSL_MIN_MONTHS_PER_SPRING,
    COASTAL_REFERENCE_DISTANCE_M, COASTAL_RAIN_MEMORY_HALF_LIFE_MO, COASTAL_GRADIENT_EXCLUDED_WELLS,
    ROLLING_WINDOW_YEARS, ROLLING_WINDOW_STEP_MONTHS,
    COVARIATE_SWEEP_HALF_LIVES_MO, RECORD_FIT_START, COASTAL_FIT_START,
)
from utils.clearfell_common import (  # noqa: E402
    IMPACT_WELLS, EDGE_WELLS, FOREST_CONTROL_WELLS,
    COASTAL_CONTROL_WELLS, CLIMATE_CONTROL_WELLS,
    FAR_FIELD_CONTROL_WELLS, FAR_FIELD_CONTROL_LABEL,
    drift_term, coastal_differential_mm_yr,
)
from utils.scraping_common import apply_scrape_treatment  # noqa: E402
from utils.render_utils import render_figure



# ── Constants ────────────────────────────────────────────────────────────────
# Wells excluded from the panel regression because they are subject to
# direct intervention effects that would contaminate the gradient signal.
FE_WELLS = ["fe1", "fe2", "fe3", "fe4"]
# CEH36 is the scraping study's own impact well and is dropped outright.
# The other five wells inside a scrape footprint are handled by
# scraping_common.apply_scrape_treatment(), which drops the three
# installed after their scrape and censors the two installed before it
# at the scrape date, rather than discarding their clean record.
SCRAPED_WELLS = ["ceh36"]
NON_DIPWELLS = ["llyn rhos"]

# BACI clearfell-zone wells (Impact + Edge + Forest controls + Coastal
# controls) — dropped from the full and forest-free panel fits so that
# the felling-induced water-table rise does not appear as a residual.
# These lists are imported from clearfell_common so any update to the
# BACI design propagates automatically.
CLEARFELL_ZONE = list(set(
    IMPACT_WELLS + EDGE_WELLS + FOREST_CONTROL_WELLS + COASTAL_CONTROL_WELLS
))

# Within the C3-only fit, only WMC3 (BACI Impact) is in C3 AND in the
# clearfell zone — drop it. CEH36 is also in C3 but already in
# SCRAPED_WELLS. All other C3 wells are retained.
# T-14 S15-3, 2026-08-28. Was:
#     list((set(CLEARFELL_ZONE) & {"wmc3", "ceh19", "ceh17"}) | {"wmc3"})
# Over-determined, and the name was not true. Verified against
# outputs/02_cluster_stats.csv: ceh17 and ceh19 are C5 (Coastal Forest), not
# C3. This list is consumed at ONE site, inside `if restrict_cluster == 3:`,
# AFTER the frame has been filtered to cluster 3 — so neither could ever match,
# and the `| {"wmc3"}` forced the only member that could. Behaviour-identical.
CLEARFELL_ZONE_IN_C3 = ["wmc3"]
# 1.43.0 (D-348): a cluster-level group with fewer panel wells than this has no row estimate in the partition
# (25_03); the row is written with estimable = False and the reason (Martin, 2026-11-27).
PARTITION_MIN_WELLS = 3

PANEL_OBS_MIN_YEARS = 8  # per-well seasonal slopes require ≥8 years

# ── Fit-window sensitivity sweep (25_12) ─────────────────────────────────────
# The far-field constant c is not a rate. Holding the well set fixed and
# moving only the first month of the fit window moves c across tens of
# mm/yr and changes its sign, while δ₀ stays negative throughout. The sweep
# measures that directly, and carries the OBSERVED far-field trend over the
# same window beside it — the quantity c is implicitly estimating — so the
# fitted constant can be judged against an observable rather than asserted
# to be meaningless.
WINDOW_SWEEP_MIN_YEARS   = 12.0    # shorter windows do not identify L
WINDOW_SWEEP_FAR_FIELD_M = 950.0   # "far field" = beyond the fitted reach
WINDOW_SWEEP_BOUND_TOL   = 0.01    # fraction of a bound's range; at-bound fits
                                   # are reported but flagged unusable

# ── Fixed-length rolling-window sweep (25_13) ────────────────────────────────
# The lengths swept and the step between windows are config constants
# (ROLLING_WINDOW_YEARS, ROLLING_WINDOW_STEP_MONTHS) — the sweep's geometry is
# a methodological choice and is declared with the others.  The only quantity
# kept here is a unit conversion: a length given in years is turned into a whole
# number of monthly observations, so a window covers the same number of months
# wherever in the record it sits.  The at-bound rejection rule is shared with
# window_sweep above rather than restated.
MONTHS_PER_YEAR = 12

# Matched-window sensitivity (v1.6.0) — REPORTED ONLY, never adopted.  The
# panel's record-start distribution has a twelve-month break between the last
# early-start well and the next one; this cutoff sits inside that break and so
# separates the long-record wells from those added later without splitting a
# cohort.  The refit it drives moves δ₀ and L, which are published results, so
# it is emitted to 25_11 for inspection and nothing downstream reads it
# (D-040).  Script 09f briefly did, for a far-field band that is now withdrawn
# (D-042 superseded by D-043); 25_11 is once again read by nothing.
MATCHED_WINDOW_RECORD_START = "2007-01-01"

# Spring (MAM) per-well metric, v1.5.0.  Season and 3-of-3 strictness come from
# config so "spring" has one definition across the pipeline.  The summer minimum
# is indexed by the Oct-start hydrological year; the spring mean sits wholly
# inside a calendar year and is indexed by calendar year (as Script 36 does).
SPRING_MONTHS = list(MSL_SPRING_MONTHS)          # the readings dated March-May (config; D-189)
SPRING_MIN_MONTHS = MSL_MIN_MONTHS_PER_SPRING    # 3-of-3

# ── Figure label sets (per metric) ─────────────────────────────────────────────
# The summer strings are the committed ones and must render unchanged; the
# figure functions default to _SUMMER_FIG so their existing call sites reproduce
# byte-identically.
_SUMMER_FIG = {
    "slope_ylabel": "Summer-minimum slope (mm yr⁻¹)",
    "diag_a_title": "(a) Per-well summer-minimum slopes vs distance to coast",
    "decomp_xlabel": "Summer-minimum slope (mm/yr)",
    "decomp_title": (
        "Per-cluster decomposition of the observed summer-minimum decline\n"
        "Balanced annual mean = coastal gradient + climate (CWB) "
        "+ far-field offset + unexplained"),
}
_SPRING_FIG = {
    "slope_ylabel": "Spring-mean slope (mm yr⁻¹)",
    "diag_a_title": "(a) Per-well spring-mean slopes vs distance to coast",
    "decomp_xlabel": "Spring-mean slope (mm/yr)",
    "decomp_title": (
        "Per-cluster decomposition of the observed spring-mean change\n"
        "Balanced annual mean = coastal gradient + climate (CWB) "
        "+ far-field offset + unexplained"),
}

# ── Per-metric specs ───────────────────────────────────────────────────────────
# Only the per-well metric and the Script-14 observed-centroid CSV differ; the
# panel fit / gradient is all-season (metric-independent) and is applied to both
# metrics as the headline.  25_04 (BACI corroboration) is metric-independent and
# is emitted once (summer only).
_METRICS = [
    {
        "key": "summer_min",
        "label": "summer-min",
        "s14_csv": paths.OUT_14_SUMMER_TREND_CSV,
        "out_per_well": paths.OUT_25_PER_WELL_SLOPES,
        "out_partition": paths.OUT_25_CLUSTER_PARTITION,
        "out_diag": paths.OUT_25_FIT_DIAGNOSTIC,
        "out_decomp": paths.OUT_25_CLUSTER_DECOMP_FIG,
        "out_composition": paths.OUT_25_RECORD_LENGTH_COMPOSITION,
        "out_correction": paths.OUT_25_CORRECTION_DIAGNOSTIC,
        "figlabels": _SUMMER_FIG,
    },
    {
        "key": "spring_mean",
        "label": "spring-mean",
        "s14_csv": paths.OUT_14_SPRING_TREND_CSV,
        "out_per_well": paths.OUT_25_PER_WELL_SLOPES_SPRING,
        "out_partition": paths.OUT_25_CLUSTER_PARTITION_SPRING,
        "out_diag": paths.OUT_25_FIT_DIAGNOSTIC_SPRING,
        "out_decomp": paths.OUT_25_CLUSTER_DECOMP_FIG_SPRING,
        "out_composition": paths.OUT_25_RECORD_LENGTH_COMPOSITION_SPRING,
        "out_correction": paths.OUT_25_CORRECTION_DIAGNOSTIC_SPRING,
        "figlabels": _SPRING_FIG,
    },
]


# ── Models ────────────────────────────────────────────────────────────────────

def model_exp(d, delta_0, L, c):
    """Exponential decay: δ(d) = δ_0 · exp(−d/L) + c."""
    return delta_0 * np.exp(-d / L) + c


def model_linear_capped(d, delta_0, L, c):
    """Linear-with-cutoff (Dupuit–Forchheimer strip):

        δ(d) = max(δ_0 · (1 − d/L), 0) + c    if δ_0 > 0
        δ(d) = min(δ_0 · (1 − d/L), 0) + c    if δ_0 < 0

    The clamp ensures the gradient does not change sign at d > L; it
    simply asymptotes to the climate background c.
    """
    inner = delta_0 * (1.0 - d / L)
    inner = np.where(delta_0 < 0, np.minimum(inner, 0), np.maximum(inner, 0))
    return inner + c


# ── Data loading ──────────────────────────────────────────────────────────────

def load_panel(distances: pd.DataFrame, exclude_forested: bool = False,
                restrict_cluster: int | None = None,
                clearfell_zone: list | None = None) -> pd.DataFrame:
    """Build the long-form monthly panel with all needed covariates.

    Parameters
    ----------
    distances : DataFrame with columns [well, dist_coast_m]
    exclude_forested : if True, drop wells under canopy — keyed on the
        in_forest LAND-COVER flag, not on cluster membership
        (the forest-free network specification)
    restrict_cluster : if set, restrict to a single cluster only
        (the C3-only specification expects 3)
    clearfell_zone : the wells dropped as clearfell-affected (1.40.0). None is
        CLEARFELL_ZONE, which every published fit uses; the distance-band
        decomposition passes BAND_CLEARFELL_ZONE instead.
    """
    wc = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    we = pd.read_csv(paths.INT_WELLS_EXTENDED, index_col=0, parse_dates=True)
    wc.columns = [c.strip().lower() for c in wc.columns]
    we.columns = [c.strip().lower() for c in we.columns]
    common = set(wc.columns) & set(we.columns)
    we_only = we[[c for c in we.columns if c not in common]]
    wells = pd.concat([wc, we_only], axis=1, sort=False)

    long = wells.reset_index()
    long = long.rename(columns={long.columns[0]: "date"})
    long = long.melt(id_vars="date", var_name="well", value_name="h_depth")
    long = long.dropna(subset=["h_depth"])

    locs = pd.read_csv(paths.INT_LOCATIONS)
    locs["well"] = locs["Name"].str.strip().str.lower()
    # in_forest is LAND COVER, written by Script 01 from the committed
    # plantation outline. Until Script 01 has been rerun the column is
    # absent, so fall back to the C4/C5 cluster proxy with a warning — the
    # same first-pass convention the Sy and lambda loaders use. The proxy
    # disagrees with the footprint at six wells, so the fallback is a
    # degraded answer, not an equivalent one.
    if "in_forest" not in locs.columns:
        warn("01_locations.csv carries no in_forest column (Script 01 predates "
             "v1.12.0); falling back to the C4/C3f group proxy for canopy.")
        _cols = ["well", "E", "N"]
    else:
        _cols = ["well", "E", "N", "in_forest"]
    locs = locs[_cols].rename(columns={"E": "easting", "N": "northing"})

    master = pd.read_csv(paths.INT_MASTER_DATA)
    master["well"] = master["Name_Original"].str.strip().str.lower()
    master = master[["well", "Cluster"]].rename(columns={"Cluster": "cluster"})

    long = long.merge(locs, on="well", how="left")
    long = long.merge(master, on="well", how="left")
    long = long.merge(distances[["well", "dist_coast_m"]], on="well", how="left")

    # 03_master_data covers the REFERENCE network only, so every
    # extended-network well arrives here with cluster = NaN.  That matters
    # because the forest-free specification below filters on cluster, and
    # NaN.isin(FOREST_CIDS) is False — so before this fill, no extended
    # well was ever excluded and the "forest-free" panel silently retained
    # ceh3 and nw8 (best-match C5) and ceh15, lis1, nw12 (best-match C4).
    # ceh3 sits 176 m from the shore, inside the fitted reach.  Extended
    # assignments come from the sitewide Pearson audit, which is the same
    # source Script 18 uses for its extended wells (S.12).
    audit = pd.read_csv(paths.INT_PEAR_AUDIT_SITEWIDE)
    audit["well"] = audit["Well_Normalised"].str.strip().str.lower()
    ext_cluster = dict(zip(audit["well"], audit["Best_Match_Cluster"]))
    long["cluster"] = long["cluster"].fillna(long["well"].map(ext_cluster))

    # Canopy flag, resolved BEFORE the exclusions because the forest-free
    # specification keys on it (v1.10.0).  Where Script 01 has not yet written
    # in_forest the C4/C5 cluster proxy stands in, which reproduces the
    # pre-v1.10.0 exclusion exactly — so the fallback is the old behaviour, not
    # a third answer.
    if "in_forest" not in long.columns:
        long["in_forest"] = long["cluster"].isin(FOREST_CIDS)
    long["in_forest"] = long["in_forest"].fillna(False).astype(float)

    # Exclusions
    long = long[~long["well"].isin(NON_DIPWELLS + FE_WELLS + SCRAPED_WELLS)]
    # Outside the coastal-gradient population on geological grounds — applied
    # to EVERY specification, before the cluster restriction, so no fit can
    # pick these wells up (D-048). config carries the reasoning.
    long = long[~long["well"].isin(COASTAL_GRADIENT_EXCLUDED_WELLS)]
    long = apply_scrape_treatment(long)
    if restrict_cluster is not None:
        long = long[long["cluster"] == restrict_cluster]
        long = long[~long["well"].isin(_off_cluster_level())]   # D-348: a group fit uses cluster-level wells
        if restrict_cluster == 3:
            long = long[~long["well"].isin(CLEARFELL_ZONE_IN_C3)]
    else:
        long = long[~long["well"].isin(CLEARFELL_ZONE if clearfell_zone is None
                                       else clearfell_zone)]
        if exclude_forested:
            # LAND COVER, not cluster.  Excluding on cluster dropped ceh3,
            # nw8 and lis1, which are open ground, and retained ceh12 and
            # nw11, which are under canopy.  ceh3 sits 176 m from the shore —
            # the second-nearest well in the panel — so excluding it thinned
            # the near-shore end of the very gradient being fitted.
            long = long[long["in_forest"] == 0]
    long = long[long["easting"].notna() & long["dist_coast_m"].notna()].copy()
    return long


def _climate_monthly() -> pd.DataFrame:
    """The monthly climate record over the panel window, P_m and PET in metres.

    Factored out of load_cwb so the covariate sweep (25_15) reads the SAME
    record the published covariate is built from. Every covariate in the sweep
    must be a transformation of this one series or the comparison is between
    two different climates rather than two different memories.
    """
    cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True).sort_index()
    return cl[(cl.index.year >= 2004) & (cl.index.year <= 2026)]


def _wb_anomaly() -> pd.Series:
    """Monthly water-balance anomaly (P − PET, demeaned), mm — the series the
    cumulative water balance accumulates."""
    cl = _climate_monthly()
    P_mm = pd.to_numeric(cl["P_m"], errors="coerce") * 1000
    PET_mm = pd.to_numeric(cl["PET"], errors="coerce") * 1000
    wb = (P_mm - PET_mm).dropna()
    return wb - wb.mean()


def load_cwb() -> pd.Series:
    """Centred cumulative water balance (P − PET anomaly cumsum), mm."""
    cwb = _wb_anomaly().cumsum()
    cwb.name = "cwb"
    return cwb


def accumulator_covariate(half_life_months: float) -> pd.Series:
    """Exponentially-decayed accumulation of the water-balance anomaly, mm.

        A(t) = φ·A(t−1) + (P − PET)′(t),   φ = 0.5 ** (1 / half_life)

    φ = 1 (an infinite half-life) is the cumulative water balance itself, so
    load_cwb is the limiting member of this family and not a different kind of
    covariate. Returned centred and named "cwb" so it is a drop-in for
    build_design: the panel fit absorbs well and month fixed effects by within
    demeaning, so the centring is cosmetic and the NAME is what the design
    keys on.
    """
    if not half_life_months > 0:
        raise ValueError("half_life_months must be positive")
    anom = _wb_anomaly()
    phi = 0.5 ** (1.0 / float(half_life_months))
    acc = np.zeros(len(anom), dtype=float)
    running = 0.0
    for i, v in enumerate(anom.values):
        running = phi * running + float(v)
        acc[i] = running
    out = pd.Series(acc, index=anom.index)
    out = out - out.mean()
    out.name = "cwb"
    return out


def published_covariate() -> pd.Series:
    """The climate covariate of every published coastal fit (1.56.0, D-395): the water-balance anomaly with a memory
    that fades, half of it gone in COASTAL_RAIN_MEMORY_HALF_LIFE_MO months. Until 1.55.0 it was load_cwb(), whose memory
    never fades: on the warren's own rain (D-394) that total falls steadily after 2010 while the wells do not, and the
    fit answered with a false rise of about 20 mm/yr everywhere, which moved the rate at the reference distance."""
    return accumulator_covariate(COASTAL_RAIN_MEMORY_HALF_LIFE_MO)


def beta3_recursion_covariate(panel_wells) -> tuple[pd.Series, dict]:
    """The project's own SSM stepped forward on climate alone, mm.

        h(t) = h(t−1) + β₁·P(t) − β₂·PET(t) − β₃·(D_B + h(t−1))

    with the MEDIAN coefficients of the panel's own wells. Since 1.38.0 (D-332)
    these are Model B's, and D_B is the panel-median implied datum
    (03 implied_datum_m = DRAINAGE_DATUM − α/β₃), so the recursion is Model B;
    a panel well whose implied datum is not below ground is left out of the
    medians and counted. It has no free
    parameter: every constant in it was fitted elsewhere, for another purpose,
    by Script 03. That is what makes it worth carrying alongside the tuned
    accumulators — it is the one alternative covariate whose memory is asserted
    by the model the report already publishes rather than chosen here.

    The medians are taken over the wells that are BOTH in the panel being
    fitted and in 03_master_data.csv, so the covariate moves with the panel
    rather than with the reference network. Returns the series and the basis,
    which is written into the emitted table so the row can be reproduced.
    """
    cl = _climate_monthly()
    P_m = pd.to_numeric(cl["P_m"], errors="coerce")
    PET_m = pd.to_numeric(cl["PET"], errors="coerce")
    idx = P_m.dropna().index.intersection(PET_m.dropna().index).sort_values()

    master = pd.read_csv(paths.INT_MASTER_DATA)
    key = master["Name_Original"].astype(str).str.strip().str.lower()
    sub = master[key.isin(set(panel_wells))]
    _dd = pd.to_numeric(sub["implied_datum_m"], errors="coerce")
    n_excl = int((~(_dd > 0)).sum())                 # 1.38.0 (D-332): no Model B below ground
    sub = sub[_dd > 0]
    if sub.empty:
        raise ValueError("no panel well appears in 03_master_data.csv — the "
                         "beta3-recursion covariate has no basis")
    b1 = float(sub["beta_1_recharge"].median())
    b2 = float(sub["beta_2_atmospheric_draw"].median())
    b3 = float(sub["beta_3_drainage"].median())
    d_b = float(pd.to_numeric(sub["implied_datum_m"], errors="coerce").median())

    h = 0.0
    vals = np.empty(len(idx), dtype=float)
    for i, d in enumerate(idx):
        h = h + b1 * float(P_m[d]) - b2 * float(PET_m[d]) \
            - b3 * (d_b + h)
        vals[i] = h * 1000.0            # m → mm, the units of the other covariates
    out = pd.Series(vals, index=idx)
    out = out - out.mean()
    out.name = "cwb"
    basis = {"n_wells": int(len(sub)),
             "beta_1_recharge": b1,
             "beta_2_atmospheric_draw": b2,
             "beta_3_drainage": b3,
             "implied_datum_m": d_b,
             "n_wells_excluded_datum": n_excl}
    return out, basis


def covariate_specification_range(long: pd.DataFrame, decay_func, p0, bounds,
                                  spec_label: str) -> pd.DataFrame:
    """Refit ONE specification against a family of climate covariates (W136).

    The published coastal fit conditions on the water-balance anomaly with a fading memory (D-395; until 1.55.0, on the
    cumulative water balance). That is a choice, and δ₀ and L move when it is made differently. The report's wording covers that spread, but
    until this function existed the spread itself came from a working note and
    no script could regenerate it, so it went stale on every run that touched
    the fit and nothing could see that it had (W136; D-006 makes a sensitivity
    citable only once it is a pipeline output).

    This measures how much the published parameters depend on the choice. D-395 (Martin, 2026-12-30) adopted the
    8-month half-life, the best on AIC of the family on the window the headline is fitted on (from 2010, so the
    2005–2010 objection behind W103 no longer applies), and kept the cumulative balance here as an alternative.

    Returns one row per covariate plus a final `specification_range` row
    carrying the min and max of δ₀ and L across the family, which is the
    quantity the documents quote.
    """
    panel_wells = set(long["well"].unique())
    covariates: list[tuple[str, str, pd.Series, dict]] = [
        ("cumulative_water_balance", "alternative",
         load_cwb(), {}),
    ]
    for hl in COVARIATE_SWEEP_HALF_LIVES_MO:
        covariates.append(
            (f"accumulator_half_life_{hl:g}mo",
             "published" if float(hl) == float(COASTAL_RAIN_MEMORY_HALF_LIFE_MO) else "alternative",
             accumulator_covariate(hl), {"half_life_months": float(hl)}))
    _rec, _basis = beta3_recursion_covariate(panel_wells)
    covariates.append(("beta3_recursion", "alternative", _rec, _basis))

    rows = []
    for name, role, cov, basis in covariates:
        df = build_design(long, cov)
        fit = fit_panel(df, decay_func, p0=p0, bounds=bounds, label=name)
        rows.append({
            "spec": spec_label,
            "covariate": name,
            "role": role,
            "n_obs": int(fit["n"]),
            "delta_0_mm_yr": float(fit["popt"][0]),
            "delta_0_se": float(fit["perr"][0]),
            "L_m": float(fit["popt"][1]),
            "L_se": float(fit["perr"][1]),
            "c_mm_yr": float(fit["popt"][2]),
            "c_se": float(fit["perr"][2]),
            "AIC": float(fit["aic"]),
            "basis": ("; ".join(f"{k}={v:g}" if isinstance(v, float) else f"{k}={v}"
                                for k, v in basis.items()) if basis else ""),
        })

    # The range is emitted as two explicit endpoint rows, not one row with the
    # minima in the value cells and the maxima in prose: a consumer that reads
    # delta_0_mm_yr off a row called "range" must get an endpoint, not a
    # silently-chosen end of one. δ₀ and L need not attain their extremes under
    # the same covariate, so each endpoint names the covariate that supplies it.
    n_cov = len(rows)
    d0 = {r["covariate"]: r["delta_0_mm_yr"] for r in rows}
    Lm = {r["covariate"]: r["L_m"] for r in rows}
    for end, pick in (("min", min), ("max", max)):
        d0_cov = pick(d0, key=d0.get)
        L_cov = pick(Lm, key=Lm.get)
        rows.append({
            "spec": spec_label,
            "covariate": f"specification_range_{end}",
            "role": "range",
            "n_obs": int(rows[0]["n_obs"]),
            "delta_0_mm_yr": d0[d0_cov],
            "delta_0_se": None,
            "L_m": Lm[L_cov],
            "L_se": None,
            "c_mm_yr": None,
            "c_se": None,
            "AIC": None,
            "basis": (f"{end} across {n_cov} covariates including the "
                      f"published one; delta_0 from {d0_cov}, L from {L_cov}"),
        })
    return pd.DataFrame(rows)


def build_design(long: pd.DataFrame, cwb: pd.Series) -> pd.DataFrame:
    """Merge CWB and add t_years / month covariates."""
    df = long.merge(cwb.to_frame(), left_on="date", right_index=True, how="inner")
    df = df.dropna(subset=["h_depth", "cwb", "dist_coast_m"]).copy()
    df["t_years"] = (df["date"] - df["date"].min()).dt.days / 365.25
    df["month"] = df["date"].dt.month
    return df


def raw_series_time_vif(long: pd.DataFrame) -> tuple[float, float]:
    """R² and VIF of elapsed time against the UN-centred cumulative water
    balance over the panel's own months (1.32.0, T-96).

    The counterpart of fit_panel's c_vif_vs_cwb before any fixed effect is
    taken out: the P − PET cumulative sum is built from the same
    _climate_monthly() record as load_cwb but without removing the mean, merged
    onto the panel through build_design exactly as the published covariate is,
    and t_years is regressed on it (with an intercept) across the distinct
    months. A cumulative sum of a near-constant-mean series is almost a
    straight line in time, which is what this measures; report9 §4.10.3 quotes
    it beside the demeaned VIF.
    """
    cl = _climate_monthly()
    wb = (pd.to_numeric(cl["P_m"], errors="coerce") * 1000
          - pd.to_numeric(cl["PET"], errors="coerce") * 1000).dropna()
    raw = wb.cumsum()
    raw.name = "cwb"
    months = build_design(long, raw).drop_duplicates("date")
    y = months["t_years"].to_numpy(dtype=float)
    X = np.column_stack([np.ones(len(y)), months["cwb"].to_numpy(dtype=float)])
    if len(y) < 3:
        return float("nan"), float("nan")
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ b
    ss_tot = float((y - y.mean()) @ (y - y.mean()))
    if not ss_tot > 0:
        return float("nan"), float("nan")
    r2 = 1.0 - float(r @ r) / ss_tot
    return r2, (1.0 / (1.0 - r2) if r2 < 1.0 else float("inf"))


# ── Panel fits ───────────────────────────────────────────────────────────────

def _within_demeaned_design(df: pd.DataFrame):
    """Construct the within-well-demeaned linear part of the design
    (CWB + month FE). Returns (h_dm, cwb_dm, M_dm, df_index).
    """
    grp = df.groupby("well")
    h_dm = (df["h_depth"] - grp["h_depth"].transform("mean")).values
    cwb_dm = (df["cwb"] - grp["cwb"].transform("mean")).values
    month_dums = pd.get_dummies(df["month"], prefix="m", drop_first=True)
    month_cols = []
    for c in month_dums.columns:
        dm = (month_dums[c].astype(float)
              - month_dums[c].astype(float).groupby(df["well"]).transform("mean"))
        month_cols.append(dm.values)
    M_dm = np.column_stack(month_cols)
    return h_dm, cwb_dm, M_dm


def fit_panel(df: pd.DataFrame, decay_func, p0, bounds,
              c_fixed: float | None = None, label: str = "",
              forest_term: bool = False) -> dict:
    """Fit a 3-parameter (or 2-parameter, if c_fixed) decay model to the
    panel by profile non-linear least squares.

    The well + month fixed effects and the CWB slope are absorbed by
    within-well demeaning (Frisch–Waugh–Lovell). The decay covariate
    δ(d_w) · t enters as a constrained term whose coefficient is fixed
    at 1; non-linear search runs over the parameters of δ(d_w).
    """
    h_dm, cwb_dm, M_dm = _within_demeaned_design(df)
    # ── Is the far-field constant separately identified from the climate term?
    # c enters the model as c·t, so its covariate IS elapsed time, and the
    # question is the variance inflation of demeaned t against the rest of the
    # linear design. Computed here because this is the only place the actual
    # demeaned design exists.
    #
    # THE NUMBER IS MEANINGLESS WITHOUT THE DESIGN IT IS COMPUTED ON, and the
    # difference is not marginal: on the RAW monthly series the cumulative water
    # balance is a near-straight line in time (R² = 0.993, VIF ≈ 151), because a
    # cumulative sum of a near-constant-mean series must be. After within-well
    # demeaning and month fixed effects most of that shared signal is absorbed
    # and the inflation is small. Both are reported: quoting only the small one
    # tells a reader the two covariates are nearly orthogonal when the raw pair
    # is anything but.
    _t_dm = (df["t_years"]
             - df.groupby("well")["t_years"].transform("mean")).values

    def _vif_of(y, X):
        y = np.asarray(y, dtype=float)
        if X is None or X.size == 0 or len(y) < 3:
            return float("nan")
        X = np.asarray(X, dtype=float)
        if X.ndim == 1:
            X = X.reshape(-1, 1)
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        r = y - X @ b
        ss_tot = float(y @ y)
        if not np.isfinite(ss_tot) or ss_tot <= 0:
            return float("nan")
        r2 = 1.0 - float(r @ r) / ss_tot
        r2 = min(max(r2, 0.0), 1.0 - 1e-12)
        return float(1.0 / (1.0 - r2))

    _vif_cwb = _vif_of(_t_dm, cwb_dm)
    _vif_design = _vif_of(_t_dm, np.column_stack([cwb_dm, M_dm]))

    d_w = df["dist_coast_m"].values
    t = df["t_years"].values

    # Optional canopy x time regressor. Lets the FULL network be fitted with
    # forest cover controlled explicitly, rather than testing the confound by
    # dropping the forested clusters and comparing subsets. It keys on land
    # cover (in_forest), not on cluster membership.
    if forest_term:
        _ft = pd.Series(df["in_forest"].values * t, index=df.index)
        lin_extra = [(_ft - _ft.groupby(df["well"]).transform("mean")).values]
    else:
        lin_extra = []

    def residuals(theta):
        if c_fixed is None:
            delta_0, L, c = theta
        else:
            delta_0, L = theta
            c = c_fixed
        delta_d = decay_func(d_w, delta_0, L, c)
        decay_t = delta_d * t / 1000.0  # mm/yr → m, since h_depth is in m
        decay_t_ser = pd.Series(decay_t, index=df.index)
        decay_t_dm = (decay_t_ser
                      - decay_t_ser.groupby(df["well"]).transform("mean")).values
        y = h_dm - decay_t_dm
        X = np.column_stack([cwb_dm, M_dm] + lin_extra)
        try:
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        except np.linalg.LinAlgError:
            return np.full(len(y), 1e6)
        return y - X @ beta

    result = least_squares(residuals, p0, bounds=bounds,
                            method="trf", max_nfev=5000)

    # Absorbed CWB slope at the solution, in m per mm of CWB.  The FWL step
    # inside residuals() forms it and throws it away; the cluster attribution
    # needs it, because the trend the CWB covariate carries is precisely the
    # quantity the constant c trades off against.  Recomputed here rather than
    # captured from the closure, so the search itself is untouched.
    if c_fixed is None:
        _d0_s, _L_s, _c_s = result.x
    else:
        _d0_s, _L_s = result.x
        _c_s = c_fixed
    _decay_t_s = pd.Series(decay_func(d_w, _d0_s, _L_s, _c_s) * t / 1000.0,
                            index=df.index)
    _decay_t_s_dm = (_decay_t_s
                      - _decay_t_s.groupby(df["well"]).transform("mean")).values
    _X_s = np.column_stack([cwb_dm, M_dm] + lin_extra)
    _beta_s, *_ = np.linalg.lstsq(_X_s, h_dm - _decay_t_s_dm, rcond=None)

    # Standard error on the absorbed canopy coefficient.  Clustered by well,
    # because the wells are the unit of independence — 12042 monthly rows come
    # from 68 wells, of which only a handful are under canopy, so an
    # observation-level SE would overstate the precision several-fold.
    # CONDITIONAL on the fitted decay parameters: the FWL step treats delta(d)
    # as known at the solution, so this does not carry the uncertainty in
    # delta_0, L and c through.  It is an indicative SE, not a joint one.
    _beta_forest_se = None
    if forest_term:
        _res_s = (h_dm - _decay_t_s_dm) - _X_s @ _beta_s
        try:
            _XtXi = np.linalg.inv(_X_s.T @ _X_s)
            _meat = np.zeros((_X_s.shape[1], _X_s.shape[1]))
            _wv = df["well"].values
            for _wl in np.unique(_wv):
                _m = _wv == _wl
                _u = _X_s[_m].T @ _res_s[_m]
                _meat += np.outer(_u, _u)
            _vcov = _XtXi @ _meat @ _XtXi
            _beta_forest_se = float(np.sqrt(np.diag(_vcov))[-1]) * 1000.0
        except np.linalg.LinAlgError:
            _beta_forest_se = None

    n = len(result.fun); k = len(result.x)
    rss = float(np.sum(result.fun ** 2))
    sigma2 = rss / max(n - k, 1)
    J = result.jac
    try:
        cov = sigma2 * np.linalg.inv(J.T @ J)
        perr = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        cov = None
        perr = np.full(k, np.nan)
    t_crit = t_dist.ppf(0.975, df=max(n - k, 1))
    ci = np.column_stack([result.x - t_crit * perr,
                            result.x + t_crit * perr])
    return {
        "label": label,
        "c_vif_vs_cwb": _vif_cwb,
        "c_vif_vs_design": _vif_design,
        "popt": result.x,
        "perr": perr,
        "ci": ci,
        "rss": rss,
        "n": n,
        "k": k,
        "aic": n * np.log(rss / n) + 2 * k,
        "c_fixed": c_fixed,
        # Full parameter covariance, retained so delta_at_distance() can
        # propagate the joint uncertainty. perr is only its diagonal, which
        # would ignore the strong delta_0 / L correlation and understate the
        # error on any quantity that depends on both.
        "cov": cov,
        "t_crit": float(t_crit),
        "forest_term": forest_term,
        "beta_cwb_m_per_mm": float(_beta_s[0]),
        # Absorbed canopy drift, mm/yr.  The extra column is appended last in
        # X, so its coefficient is _beta_s[-1]; h_depth is in m and t in years,
        # hence the 1000.  Negative = the table falls faster under canopy than
        # off it, once distance to the coast is already accounted for.
        "beta_forest_mm_yr": (float(_beta_s[-1]) * 1000.0
                              if forest_term else None),
        # Well-clustered, conditional on the fitted decay parameters.
        "beta_forest_se_mm_yr": _beta_forest_se,
        "date_min": df["date"].min(),
        "date_max": df["date"].max(),
        # Panel SIZE as fitted, alongside n (the row count). The two answer
        # different questions and the documents quote both; counting wells
        # anywhere but here invites a count taken before the exclusions.
        "n_wells": int(df["well"].nunique()),
    }


def delta_at_distance(fit: dict, decay_func, d_ref: float) -> dict:
    """Fitted trend at a reference distance, with a delta-method standard error.

    WHY THIS EXISTS, and why it is the headline rather than delta_0.

    delta_0 is the decay amplitude at d = 0 — the shoreline. No well sits
    there, so the shoreline value is an extrapolation beyond the data, and it
    is also where the two candidate decay forms diverge most; over the range
    the network actually covers they track each other closely. A headline
    quoted at d = 0 is therefore a headline whose value is set by a
    functional-form choice the data cannot make. Evaluating at a distance the
    network covers gives a number the observations constrain, and demotes the
    form choice to a methods footnote. main() emits the measured divergence
    and the observed minimum distance rather than asserting either here.

    The cluster attribution and the BACI corroboration already work this way —
    both evaluate the fitted decay at a cluster's mean distance — so this makes
    the headline consistent with the quantities derived from it rather than
    introducing a new convention.

    The standard error propagates the FULL covariance, not the diagonal:
    delta_0 and L are strongly correlated in a decay fit, and ignoring that
    would misstate the error at any distance. The gradient is taken by central
    finite differences on decay_func itself, so this works unchanged for either
    decay form and for any form added later — no per-form algebra to get wrong.

    Returns a dict with value, se, ci_lo, ci_hi (all mm/yr) — se and the
    interval are None where the fit returned no usable covariance.
    """
    popt = np.asarray(fit["popt"], dtype=float)
    c_fixed = fit.get("c_fixed")

    def _eval(theta):
        if c_fixed is None:
            d0, L, c = theta
        else:
            d0, L = theta[0], theta[1]
            c = c_fixed
        return float(decay_func(np.array([float(d_ref)]), d0, L, c)[0])

    value = _eval(popt)

    cov = fit.get("cov")
    if cov is None or not np.all(np.isfinite(cov)):
        return {"value": value, "se": None, "ci_lo": None, "ci_hi": None}

    # Central differences, stepped relative to each parameter's own scale so
    # the same code behaves for delta_0 (order 10) and L (order 1000).
    grad = np.zeros(len(popt))
    for i in range(len(popt)):
        h = max(abs(popt[i]) * 1e-5, 1e-6)
        up, dn = popt.copy(), popt.copy()
        up[i] += h
        dn[i] -= h
        grad[i] = (_eval(up) - _eval(dn)) / (2.0 * h)

    var = float(grad @ np.asarray(cov, dtype=float) @ grad)
    if not np.isfinite(var) or var < 0:
        return {"value": value, "se": None, "ci_lo": None, "ci_hi": None}
    se = float(np.sqrt(var))
    t_crit = float(fit.get("t_crit", 1.96))
    return {"value": value, "se": se,
            "ci_lo": value - t_crit * se, "ci_hi": value + t_crit * se}


def cwb_trend(cwb: pd.Series, start, end) -> float:
    """OLS trend in the centred cumulative water balance over a date span,
    in mm of CWB per year.

    Evaluated on every month of the CWB series between ``start`` and ``end``
    inclusive rather than only the months a particular panel happens to
    observe, so the number describes the covariate and not the sampling.  Over
    its own full span the CWB carries essentially no trend by construction — it
    is the cumulative sum of a CENTRED anomaly — but over a sub-span it can
    carry a substantial one, and it is that sub-span trend which the panel's
    fitted CWB coefficient converts into a drift rate.
    """
    seg = cwb.loc[start:end]
    t_yr = np.asarray((seg.index - seg.index[0]).days, dtype=float) / 365.25
    beta, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(seg)), t_yr]),
                                seg.values.astype(float), rcond=None)
    return float(beta[1])


# ── Season × δ(d)·t interaction test ─────────────────────────────────────────

def fit_season_interaction(df: pd.DataFrame, decay_func, p0, bounds,
                           c_fixed: float | None = None,
                           label: str = "") -> dict:
    """Full-panel single-model test of whether the coastal-retreat gradient is
    itself SEASONAL — the clean alternative to comparing two subset fits.

    Adds a spring modulation γ to the gradient drift term:

        δ(d)·t·(1 + γ·S) / 1000,     S = 1 if month ∈ Mar–May, else 0

    so γ is the fractional change in the distance-weighted drift RATE in spring
    relative to the rest of the year.  H0: γ = 0 (the gradient is
    season-independent — the headline all-season assumption).  Same FWL
    within-well demeaning and CWB + month-FE absorption as ``fit_panel``; the
    δ(d) parameters and γ are searched jointly by profile non-linear least
    squares, and γ's SE (hence t and p) come from the Jacobian covariance.  One
    model, the full panel — an actual p-value, not two overlapping CIs.
    """
    h_dm, cwb_dm, M_dm = _within_demeaned_design(df)
    d_w = df["dist_coast_m"].values
    t = df["t_years"].values
    spring = df["month"].isin(SPRING_MONTHS).astype(float).values

    def residuals(theta):
        if c_fixed is None:
            delta_0, L, c, gamma = theta
        else:
            delta_0, L, gamma = theta
            c = c_fixed
        delta_d = decay_func(d_w, delta_0, L, c)
        decay_t = delta_d * t * (1.0 + gamma * spring) / 1000.0
        decay_t_ser = pd.Series(decay_t, index=df.index)
        decay_t_dm = (decay_t_ser
                      - decay_t_ser.groupby(df["well"]).transform("mean")).values
        y = h_dm - decay_t_dm
        X = np.column_stack([cwb_dm, M_dm])
        try:
            beta, *_ = np.linalg.lstsq(X, y, rcond=None)
        except np.linalg.LinAlgError:
            return np.full(len(y), 1e6)
        return y - X @ beta

    result = least_squares(residuals, p0, bounds=bounds,
                           method="trf", max_nfev=5000)
    n = len(result.fun); k = len(result.x)
    rss = float(np.sum(result.fun ** 2))
    sigma2 = rss / max(n - k, 1)
    J = result.jac
    try:
        cov = sigma2 * np.linalg.inv(J.T @ J)
        perr = np.sqrt(np.diag(cov))
    except np.linalg.LinAlgError:
        perr = np.full(k, np.nan)
    gamma = float(result.x[-1])
    gamma_se = float(perr[-1])
    dfree = max(n - k, 1)
    tstat = gamma / gamma_se if gamma_se and np.isfinite(gamma_se) else np.nan
    pval = float(2 * t_dist.sf(abs(tstat), df=dfree)) if np.isfinite(tstat) else np.nan
    return {
        "label": label, "popt": result.x, "perr": perr,
        "gamma": gamma, "gamma_se": gamma_se, "gamma_t": tstat,
        "gamma_p": pval, "n": n, "k": k, "rss": rss, "c_fixed": c_fixed,
    }


# ── Per-well summer-min slopes ───────────────────────────────────────────────

def annual_metric_by_well(long: pd.DataFrame,
                          metric: str = "summer_min") -> tuple[pd.DataFrame, str]:
    """Annual per-well seasonal-metric values, and the name of the year column.

    Split out of ``compute_per_well_slopes`` at v1.6.0 so the same annual
    values can serve two purposes: the per-well OLS slopes written to 25_02,
    and the balanced annual cross-well mean the cluster attribution is now
    computed against.  Both therefore rest on one aggregation rather than two
    that could drift apart.

    ``metric="summer_min"``: annual minimum over the Script-14 summer window
    (Apr-Sep) indexed by HYDROLOGICAL year.  ``metric="spring_mean"``: annual
    Mar-May mean indexed by CALENDAR year, carrying ``n_months`` so the strict
    3-of-3 completeness guard can be applied.
    """
    df = long.copy()
    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month

    if metric == "summer_min":
        SUMMER = [4, 5, 6, 7, 8, 9]
        df["hydro_year"] = df["year"] + (df["month"] >= 10).astype(int)
        df = df[df["month"].isin(SUMMER)]
        agg = df.groupby(["well", "hydro_year"]).agg(
            value=("h_depth", "min"),
            easting=("easting", "first"),
            northing=("northing", "first"),
            cluster=("cluster", "first"),
            dist_coast_m=("dist_coast_m", "first"),
        ).reset_index()
        agg = agg[(agg["hydro_year"] >= 2004) & (agg["hydro_year"] <= 2025)]
        year_col = "hydro_year"
    elif metric == "spring_mean":
        df = df[df["month"].isin(SPRING_MONTHS)]
        agg = df.groupby(["well", "year"]).agg(
            value=("h_depth", "mean"),
            n_months=("month", "nunique"),
            easting=("easting", "first"),
            northing=("northing", "first"),
            cluster=("cluster", "first"),
            dist_coast_m=("dist_coast_m", "first"),
        ).reset_index()
        # Strict 3-of-3 rule: keep only well-years with all Mar-May months.
        agg = agg[agg["n_months"] >= SPRING_MIN_MONTHS]
        agg = agg[(agg["year"] >= 2004) & (agg["year"] <= 2025)]
        year_col = "year"
    else:
        raise ValueError(f"annual_metric_by_well: unknown metric {metric!r}")
    return agg, year_col


def compute_per_well_slopes(long: pd.DataFrame,
                            metric: str = "summer_min") -> pd.DataFrame:
    """Per-well annual seasonal-metric OLS slope.

    Both metrics use the same OLS, the same PANEL_OBS_MIN_YEARS guard, and the
    same output columns; they differ only in the annual aggregation, which
    ``annual_metric_by_well`` supplies.  Note that each well is fitted over its
    OWN record window, so a mean of these slopes mixes windows — which is why
    the cluster attribution uses the balanced annual mean instead.
    """
    agg, year_col = annual_metric_by_well(long, metric)

    out = []
    for well, g in agg.groupby("well"):
        if g[year_col].nunique() < PANEL_OBS_MIN_YEARS:
            continue
        x = g[year_col].astype(float).values
        y = g["value"].astype(float).values
        try:
            res = sm.OLS(y, sm.add_constant(x)).fit()
            out.append({
                "well": well,
                "easting": g["easting"].iloc[0],
                "northing": g["northing"].iloc[0],
                "cluster": (int(g["cluster"].iloc[0])
                             if pd.notna(g["cluster"].iloc[0]) else None),
                "dist_coast_m": g["dist_coast_m"].iloc[0],
                "slope_m_yr": float(res.params[1]),
                "slope_se": float(res.bse[1]),
                "slope_p": float(res.pvalues[1]),
                "r2": float(res.rsquared),
                "n_years": int(len(g)),
            })
        except Exception:
            continue
    return pd.DataFrame(out)


# ── Cluster partition ────────────────────────────────────────────────────────

# The observed column the decomposition is computed against.  It is written
# into every row as `decomposition_basis` so the basis travels with the table
# and a reader never has to infer which of the three observed columns the
# components were subtracted from.
DECOMPOSITION_BASIS_COLUMN = "observed_balanced_annual_mean_mm_yr"


def _off_cluster_level() -> set:
    """D-348: reference wells left out of cluster-level quantities (In_Cluster_Level false in 03_master_data:
    the boundary wells and the set-aside WMC3), lower case. Extended wells, which Script 02 does not classify,
    are not in it and stay as before."""
    from utils.cluster_series import in_cluster_level
    m = pd.read_csv(paths.INT_MASTER_DATA)
    return set(m.loc[~in_cluster_level(m), "Name_Original"].astype(str).str.strip().str.lower())


def balanced_annual_mean_slope(annual: pd.DataFrame, year_col: str,
                               wells: set) -> float:
    """Slope of the annual cross-well MEAN of the per-well seasonal metric,
    mm/yr, for a given set of wells.

    This is the declared basis of the cluster decomposition (v1.6.0).  It uses
    the same well-set as the per-well slopes, but it is a single OLS on one
    annual series rather than an average of per-well fits taken over different
    record windows — so it cannot inherit the record-length composition effect
    that makes a mean of per-well slopes swing by more than 10 mm/yr depending
    on which wells happen to be long (see ``record_length_composition``).
    """
    a = annual[annual["well"].isin(wells)]
    ann = a.groupby(year_col)["value"].mean().sort_index()
    if len(ann) < 2:
        return np.nan
    res = sm.OLS(ann.values.astype(float),
                 sm.add_constant(ann.index.values.astype(float))).fit()
    return float(res.params[1]) * 1000.0


def cluster_partition(per_well: pd.DataFrame,
                      annual: pd.DataFrame,
                      year_col: str,
                      fit_headline: dict,
                      script14_slopes: pd.DataFrame,
                      cwb_trend_mm_yr: float,
                      L_ci: tuple | None = None,
                      loo: pd.DataFrame | None = None) -> pd.DataFrame:
    """Decompose each cluster's observed decline under the headline
    (forest-free linear-capped) fit.

    Rebuilt at v1.6.0.  The previous table subtracted (gradient + c) from the
    Script-14 cluster-CENTROID slope and called the remainder a residual, which
    put three different bases in one subtraction: the panel δ(d) is
    CWB-adjusted and all-season, the 25_02 per-well slopes are raw annual
    seasonal-metric OLS, and the observed column was a centroid slope.  The
    decomposition is now computed against ``DECOMPOSITION_BASIS_COLUMN`` — the
    balanced annual cross-well mean over the per-well well-set — and the
    centroid and per-well-mean slopes are retained beside it as context, not as
    the basis.

    The far-field constant is reported for what it is.  ``c`` is NOT separately
    identified in this panel: the CWB covariate carries its own trend over the
    fitted span, and a constant drift and that trend contribution trade off, so
    only their SUM is recovered.  The table therefore carries the fitted
    constant as ``far_field_offset_mm_yr`` — its literal meaning, an offset —
    beside ``climate_cwb_mm_yr`` = 1000·β_cwb·d(CWB)/dt, the drift the climate
    covariate actually contributes.  Neither number should be read on its own.
    """
    d0, L, c = fit_headline["popt"]
    beta_cwb = fit_headline["beta_cwb_m_per_mm"]
    # β_cwb is m of water table per mm of CWB and d(CWB)/dt is mm of CWB per
    # year, so the product is m/yr; ×1000 puts it in the mm/yr of every other
    # column in this table.
    climate_cwb = 1000.0 * beta_cwb * cwb_trend_mm_yr

    s14 = {}
    for _, r in script14_slopes.iterrows():
        cnum = int(str(r["Cluster"]).replace("C", ""))
        s14[cnum] = float(r["Slope_m_per_yr"])

    rows = []
    _off = _off_cluster_level()                     # D-348: cluster rows from cluster-level wells
    for cn, lbl in CLUSTER_LABELS.items():
        sub = per_well[(per_well["cluster"] == cn) & ~per_well["well"].isin(_off)]
        if sub.empty:
            continue
        if len(sub) < PARTITION_MIN_WELLS:
            # 1.43.0 (D-348; Martin 2026-11-27, "report 'not estimable'"): too few of the group's wells are left in
            # the panel for a cluster row. For C3f, four of its six wells are in the BACI clearfell zone (CEH16,
            # CEH31 edge; CEH17, CEH19 coastal controls), dropped from every panel fit, leaving NW9 and NW11.
            rows.append({"cluster_id": cn, "cluster_label": lbl, "n_wells": int(len(sub)), "estimable": False,
                         "not_estimable_reason": f"{len(sub)} of the group's wells in the panel (fewer than "
                                                 f"{PARTITION_MIN_WELLS}): " + ", ".join(sorted(sub["well"]))})
            continue
        wells = set(sub["well"])
        mean_d = float(sub["dist_coast_m"].mean())
        per_well_mean = float(sub["slope_m_yr"].mean() * 1000)      # mm/yr
        observed_s14 = s14.get(cn, np.nan) * 1000                   # mm/yr
        basis = balanced_annual_mean_slope(annual, year_col, wells)  # mm/yr

        # 1.33.0: the cluster's coastal component is the MEAN of its wells' components, the same
        # averaging as the balanced-mean basis it is set against. The profile is capped at zero
        # beyond L, so its value at the mean distance is not the mean of its values: C3's mean
        # distance sits just beyond L while half its wells sit inside it (Martin, 2026-10-07).
        grad_only = float(np.mean([float(model_linear_capped(d, d0, L, 0))
                                   for d in sub["dist_coast_m"]]))
        grad_at_mean = float(model_linear_capped(mean_d, d0, L, 0))
        n_in_reach = int((sub["dist_coast_m"] < L).sum())

        def comp_at(dd0, LL):
            return float(np.mean([float(model_linear_capped(d, dd0, LL, 0))
                                  for d in sub["dist_coast_m"]]))
        at_lo = comp_at(d0, L_ci[0]) if L_ci else np.nan
        at_hi = comp_at(d0, L_ci[1]) if L_ci else np.nan
        if loo is not None and len(loo):
            _lc = [comp_at(r.delta_0_loo_mm_yr, r.L_loo_m) for r in loo.itertuples()]
            loo_min, loo_max = float(np.min(_lc)), float(np.max(_lc))
        else:
            loo_min = loo_max = np.nan
        modelled_total = grad_only + climate_cwb + c
        unexplained = basis - modelled_total

        def pct(x):
            return 100.0 * x / basis if (basis and not np.isnan(basis)) else np.nan

        rows.append({
            "cluster_id": cn,
            "cluster_label": lbl,
            "n_wells": int(len(sub)),
            "estimable": True,
            "not_estimable_reason": "",
            "mean_dist_coast_m": mean_d,
            "observed_centroid_mm_yr": observed_s14,
            "observed_per_well_mean_mm_yr": per_well_mean,
            DECOMPOSITION_BASIS_COLUMN: basis,
            "decomposition_basis": DECOMPOSITION_BASIS_COLUMN,
            "coastal_gradient_mm_yr": grad_only,
            "coastal_gradient_at_mean_dist_mm_yr": grad_at_mean,
            "n_wells_within_reach": n_in_reach,
            "coastal_gradient_at_L_ci_lo_mm_yr": at_lo,
            "coastal_gradient_at_L_ci_hi_mm_yr": at_hi,
            "coastal_gradient_loo_min_mm_yr": loo_min,
            "coastal_gradient_loo_max_mm_yr": loo_max,
            "climate_cwb_mm_yr": climate_cwb,
            "far_field_offset_mm_yr": c,
            "climate_plus_far_field_mm_yr": climate_cwb + c,
            "modelled_total_mm_yr": modelled_total,
            "unexplained_mm_yr": unexplained,
            "coastal_gradient_pct_of_basis": pct(grad_only),
            "climate_cwb_pct_of_basis": pct(climate_cwb),
            "far_field_offset_pct_of_basis": pct(c),
            "unexplained_pct_of_basis": pct(unexplained),
            "coastal_gradient_at_L_ci_lo_pct_of_basis": pct(at_lo),
            "coastal_gradient_at_L_ci_hi_pct_of_basis": pct(at_hi),
            "coastal_gradient_loo_min_pct_of_basis": pct(loo_min),
            "coastal_gradient_loo_max_pct_of_basis": pct(loo_max),
        })
    return pd.DataFrame(rows)


# ── Record-length composition diagnostic ─────────────────────────────────────

def record_length_composition(per_well: pd.DataFrame,
                              annual: pd.DataFrame,
                              year_col: str) -> pd.DataFrame:
    """Why a far-field background of several mm/yr appears in a mean of
    per-well slopes when the panel constant is ~0.

    Each per-well slope is fitted over that well's own record, and the wells
    with the longest records decline much faster than the wells added later.
    A mean over per-well slopes therefore reports a composition of record
    lengths as if it were a rate, and the deficit it carries relative to the
    balanced annual mean is the size of that artefact.

    The long/short split is taken at the widest gap in the cluster's own sorted
    record lengths — a natural break in the data rather than a threshold — and
    the break is written into the table so the split is auditable.  Where a
    cluster's wells all share one record length there is no break and the short
    side is empty.
    """
    rows = []
    _off = _off_cluster_level()                     # D-348: cluster rows from cluster-level wells
    for cn, lbl in CLUSTER_LABELS.items():
        sub = per_well[(per_well["cluster"] == cn) & ~per_well["well"].isin(_off)]
        if sub.empty:
            continue
        slopes = sub["slope_m_yr"].values * 1000.0
        n_years = sub["n_years"].values.astype(float)
        uniq = np.unique(n_years)
        if uniq.size >= 2:
            gaps = np.diff(uniq)
            brk = float(uniq[int(np.argmax(gaps)) + 1])
        else:
            brk = float(uniq[0])
        long_m = n_years >= brk
        short_m = ~long_m
        if len(uniq) >= 3:
            fit = sm.OLS(slopes, sm.add_constant(n_years)).fit()
            slope_vs_len = float(fit.params[1])
            slope_vs_len_p = float(fit.pvalues[1])
        else:
            slope_vs_len = slope_vs_len_p = np.nan
        per_well_mean = float(slopes.mean())
        basis = balanced_annual_mean_slope(annual, year_col, set(sub["well"]))
        rows.append({
            "cluster_id": cn,
            "cluster_label": lbl,
            "n_wells": int(len(sub)),
            "n_years_min": float(n_years.min()),
            "n_years_median": float(np.median(n_years)),
            "n_years_max": float(n_years.max()),
            "record_length_break_years": brk,
            "n_wells_long": int(long_m.sum()),
            "n_years_long_min": (float(n_years[long_m].min())
                                 if long_m.any() else np.nan),
            "n_years_long_max": (float(n_years[long_m].max())
                                 if long_m.any() else np.nan),
            "mean_slope_long_mm_yr": (float(slopes[long_m].mean())
                                      if long_m.any() else np.nan),
            "n_wells_short": int(short_m.sum()),
            "n_years_short_min": (float(n_years[short_m].min())
                                  if short_m.any() else np.nan),
            "n_years_short_max": (float(n_years[short_m].max())
                                  if short_m.any() else np.nan),
            "mean_slope_short_mm_yr": (float(slopes[short_m].mean())
                                       if short_m.any() else np.nan),
            "slope_vs_record_length_mm_yr_per_year": slope_vs_len,
            "slope_vs_record_length_p": slope_vs_len_p,
            "observed_per_well_mean_mm_yr": per_well_mean,
            DECOMPOSITION_BASIS_COLUMN: basis,
            "composition_gap_mm_yr": per_well_mean - basis,
        })
    return pd.DataFrame(rows)


# ── Matched-window sensitivity (REPORTED ONLY) ───────────────────────────────

def matched_window_sensitivity(df_panel: pd.DataFrame, cwb: pd.Series,
                               decay_func, p0, bounds) -> pd.DataFrame:
    """Refit the headline specification on the long-record wells and on their
    complement, and report what that does to δ₀, L and c.

    REPORTED ONLY.  Nothing downstream reads this table: δ₀ and L in 25_01 and
    the gradient used in 25_03 remain the full-panel values.  The point of the
    table is that the fitted constant c moves by well over 10 mm/yr between the
    two subsets while β_cwb·d(CWB)/dt barely moves — the far-field constant is
    tracking which wells are in the panel, not a background climate rate — and
    that δ₀ and L move too, which is why a matched-window refit is a decision
    to be taken deliberately rather than a correction to be applied quietly.
    """
    cutoff = pd.Timestamp(MATCHED_WINDOW_RECORD_START)
    starts = df_panel.groupby("well")["date"].min()
    subsets = [
        ("full_panel", set(starts.index)),
        ("long_record", set(starts[starts <= cutoff].index)),
        ("short_record", set(starts[starts > cutoff].index)),
    ]
    rows = []
    for name, wells in subsets:
        sub = df_panel[df_panel["well"].isin(wells)].copy()
        if sub["well"].nunique() < 2:
            continue
        fit = fit_panel(sub, decay_func, p0=p0, bounds=bounds, label=name)
        d0, L, c = fit["popt"]
        trend = cwb_trend(cwb, fit["date_min"], fit["date_max"])
        cwb_term = 1000.0 * fit["beta_cwb_m_per_mm"] * trend
        rows.append({
            "subset": name,
            "record_start_cutoff": MATCHED_WINDOW_RECORD_START,
            "n_wells": fit["n_wells"],
            "n_obs": fit["n"],
            "span_start": fit["date_min"].strftime("%Y-%m"),
            "span_end": fit["date_max"].strftime("%Y-%m"),
            "delta_0_mm_yr": float(d0),
            "delta_0_se": float(fit["perr"][0]),
            "L_m": float(L),
            "L_se": float(fit["perr"][1]),
            "c_mm_yr": float(c),
            "c_se": float(fit["perr"][2]),
            "beta_cwb_m_per_mm": fit["beta_cwb_m_per_mm"],
            "cwb_trend_mm_per_yr": trend,
            "climate_cwb_mm_yr": cwb_term,
            "identified_sum_mm_yr": cwb_term + float(c),
            "status": "reported_only_not_adopted",
        })
    return pd.DataFrame(rows)


# ── BACI corroboration ──────────────────────────────────────────────────────


def sweep_usability(popt, perr, panel_max_dist_m: float,
                    lo, hi, span) -> dict:
    """The rejection rules both window sweeps apply to a single fit.

    Shared by ``window_sweep`` and ``rolling_window_sweep`` so the two outputs
    cannot come to mean different things through the flag being tightened in
    one and not the other.

    ``at_bound``
        A fitted parameter sits within WINDOW_SWEEP_BOUND_TOL of its search
        bound, i.e. the optimiser stopped against the edge of the search space
        rather than at an interior optimum.

    ``reach_exceeds_panel``
        The fitted inland reach L is longer than the greatest distance any well
        in THAT window's panel actually covers. Outside the observed range the
        decay is close to linear in d, so delta_0, L and c stop being separately
        identified: the search can trade a longer reach against a larger
        amplitude and a shifted constant with almost no change in fit, and the
        Wald standard errors blow up accordingly. A fit like that is not a
        measurement of a long reach — it is the fit telling us the data cannot
        locate one. The comparison is against the distance range measured from
        the panel at run time, never a typed distance: it moves with the well
        set, and typing it would freeze a result into the code.

    A non-finite covariance is folded into ``usable`` without a column of its
    own, as it always was — it is a failure of the fit rather than a diagnosis
    of it. Callers write the returned flags out beside the fit and set
    ``usable`` from them; no sweep drops a fit silently.
    """
    popt = np.asarray(popt, dtype=float)
    perr = np.asarray(perr, dtype=float)
    at_bound = bool(np.any((np.abs(popt - lo) <= WINDOW_SWEEP_BOUND_TOL * span)
                           | (np.abs(popt - hi) <= WINDOW_SWEEP_BOUND_TOL * span)))
    bad_cov = bool(not np.all(np.isfinite(perr)))
    # popt[1] is L in every specification: the c_fixed fits drop the constant,
    # not the reach.
    reach_exceeds = bool(np.isfinite(panel_max_dist_m)
                         and float(popt[1]) > float(panel_max_dist_m))
    return {
        "at_bound": at_bound,
        "reach_exceeds_panel": reach_exceeds,
        "usable": bool(not (at_bound or bad_cov or reach_exceeds)),
    }


def window_sweep(specs: dict, cwb: pd.Series, decay_func, p0, bounds) -> pd.DataFrame:
    """Refit each specification over a moving window start, well set fixed.

    ``specs`` maps a label to the long-form panel for that specification. The
    window END is held at the panel's last month throughout; only the first
    month moves, one month at a time, until fewer than
    ``WINDOW_SWEEP_MIN_YEARS`` remain. Nothing about the well set changes, so
    a parameter that moves across the sweep is responding to the window and
    to nothing else — which is what separates this from
    ``matched_window_sensitivity``, where the well set is what varies.

    Each row also carries ``far_field_observed_mm_yr``: the balanced annual
    cross-well mean slope of the wells beyond WINDOW_SWEEP_FAR_FIELD_M over
    the same window, computed through ``balanced_annual_mean_slope`` so it
    rests on the same annual aggregation as the cluster decomposition.

    ``usable`` is set by ``sweep_usability`` — False at a parameter bound, on a
    non-finite covariance, or where the fitted reach exceeds the distance range
    the window's own panel covers. Such fits are written out rather than dropped
    silently. The reach test is shared with ``rolling_window_sweep`` for
    consistency rather than because it bites here.
    """
    lo, hi = np.asarray(bounds[0], dtype=float), np.asarray(bounds[1], dtype=float)
    span = hi - lo
    rows = []

    for label, long in specs.items():
        design = build_design(long, cwb)
        if design.empty:
            continue
        annual, year_col = annual_metric_by_well(long)
        far_wells = set(
            long.loc[long["dist_coast_m"] > WINDOW_SWEEP_FAR_FIELD_M, "well"].unique())
        end = design["date"].max()
        starts = pd.date_range(design["date"].min(), end, freq="MS")

        for start in track(starts, lambda s: f"{label}@{s:%Y-%m}"):
            years = (end - start).days / 365.25
            if years < WINDOW_SWEEP_MIN_YEARS:
                continue
            sub = design[design["date"] >= start]
            if sub.empty or sub["well"].nunique() < 3:
                continue
            try:
                fit = fit_panel(sub, decay_func, p0=p0, bounds=bounds,
                                label=f"{label}@{start:%Y-%m}")
            except Exception:                        # a window that will not fit
                continue
            popt, perr = np.asarray(fit["popt"]), np.asarray(fit["perr"])
            d_max = float(sub["dist_coast_m"].max())
            flags = sweep_usability(popt, perr, d_max, lo, hi, span)
            obs = balanced_annual_mean_slope(
                annual[annual[year_col] >= start.year + 1], year_col, far_wells)
            rows.append({
                "spec": label,
                "window_start": f"{start:%Y-%m}",
                "window_end": f"{end:%Y-%m}",
                "window_years": years,
                "n_obs": int(fit["n"]),
                "n_wells": int(sub["well"].nunique()),
                "delta_0_mm_yr": float(popt[0]), "delta_0_se": float(perr[0]),
                "L_m": float(popt[1]),           "L_se": float(perr[1]),
                "c_mm_yr": float(popt[2]),       "c_se": float(perr[2]),
                "far_field_observed_mm_yr": obs,
                "n_far_field_wells": len(far_wells),
                "panel_max_dist_m": d_max,
                "at_bound": flags["at_bound"],
                "reach_exceeds_panel": flags["reach_exceeds_panel"],
                "usable": flags["usable"],
            })

    out = pd.DataFrame(rows)
    if not out.empty:
        n_bad = int((~out["usable"]).sum())
        info(f"window sweep: {len(out)} fits, {len(out) - n_bad} usable, "
             f"{n_bad} rejected "
             f"({int(out['at_bound'].sum())} at a parameter bound, "
             f"{int(out['reach_exceeds_panel'].sum())} with a reach beyond the "
             f"panel's distance range)")
        for label, g in out.groupby("spec"):
            u = g[g["usable"]]
            if len(u):
                info(f"  {label}: c {u['c_mm_yr'].min():+.2f} to "
                     f"{u['c_mm_yr'].max():+.2f}  |  delta_0 "
                     f"{u['delta_0_mm_yr'].min():.2f} to "
                     f"{u['delta_0_mm_yr'].max():.2f} mm/yr")
    return out


def plot_window_sweep(sweep: pd.DataFrame, fig_path: Path) -> None:
    """Three stacked panels: δ₀, L and c against the window's first month.

    The well set is identical in every fit, so any movement is the window's
    doing. Panel (c) overlays the OBSERVED far-field trend, which is what c is
    implicitly estimating — the gap between the two lines is the fitted
    constant's bias, and their differing spread is its over-dispersion.
    At-bound fits are drawn as open markers rather than dropped.
    """
    if sweep.empty:
        warn("window sweep is empty; figure not drawn.")
        return

    sweep = sweep.copy()
    sweep["x"] = pd.to_datetime(sweep["window_start"] + "-01")
    specs = list(dict.fromkeys(sweep["spec"]))
    colours = ["#1f4e79", "#c1440e", "#3f7a3f"]
    panels = [
        ("delta_0_mm_yr", "delta_0_se", r"$\delta_0$  (mm yr$^{-1}$)",
         "(a) coast-edge anomaly"),
        ("L_m", "L_se", r"$L$  (m)", "(b) inland reach"),
        ("c_mm_yr", "c_se", r"$c$  (mm yr$^{-1}$)",
         "(c) far-field constant, against the observed far-field trend"),
    ]

    fig, axes = plt.subplots(3, 1, figsize=(9.6, 9.8), sharex=True)
    for ax, (key, se_key, ylab, title) in zip(axes, panels):
        for colour, spec in zip(colours, specs):
            g = sweep[(sweep["spec"] == spec) & sweep["usable"]].sort_values("x")
            if g.empty:
                continue
            ax.fill_between(g["x"], g[key] - 1.96 * g[se_key],
                            g[key] + 1.96 * g[se_key],
                            color=colour, alpha=0.16, lw=0)
            ax.plot(g["x"], g[key], color=colour, lw=1.9, label=spec)
            bad = sweep[(sweep["spec"] == spec) & ~sweep["usable"]]
            if len(bad):
                ax.plot(bad["x"], bad[key], "o", ms=7, mfc="none",
                        mec="k", mew=1.3, zorder=5)
        if key == "c_mm_yr":
            ax.axhline(0, color="k", lw=0.9, alpha=0.45)
            obs = (sweep[sweep["usable"]]
                   .dropna(subset=["far_field_observed_mm_yr"])
                   .groupby("x")["far_field_observed_mm_yr"].mean().sort_index())
            if len(obs):
                ax.plot(obs.index, obs.values, color="#444", lw=2.0, ls="--",
                        label="observed far-field trend")
        ax.set_ylabel(ylab)
        ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
        ax.grid(alpha=0.25)
        ax.margins(x=0.03)

    axes[0].legend(loc="lower left", frameon=True, fontsize=9.5)
    axes[2].legend(loc="upper left", frameon=True, fontsize=9.5)
    axes[2].set_xlabel("first month included in the fit "
                       "(the window end and the well set are held fixed)")
    n_bad = int((~sweep["usable"]).sum())
    fig.suptitle("Window sensitivity of the cross-shore decay fit",
                 x=0.05, ha="left", fontsize=14, fontweight="bold", y=0.985)
    fig.text(0.05, 0.947,
             "same wells throughout; only the first month of the fit window moves",
             ha="left", fontsize=10, color="#666")
    fig.text(0.05, 0.012,
             f"Bands are 95% Wald intervals. Open markers: {n_bad} fit(s) rejected "
             f"for sitting on a parameter bound. Windows shorter than "
             f"{WINDOW_SWEEP_MIN_YEARS:.0f} years are not fitted.",
             ha="left", fontsize=8.6, color="#444")
    fig.tight_layout(rect=[0, 0.04, 1, 0.935])
    render_figure(fig, fig_path)
    plt.close(fig)


def rolling_window_sweep(specs: dict, cwb: pd.Series, decay_func, p0, bounds,
                         lengths=ROLLING_WINDOW_YEARS,
                         step_months: int = ROLLING_WINDOW_STEP_MONTHS
                         ) -> pd.DataFrame:
    """Refit each specification on a window of FIXED length slid along the
    record, well set fixed, repeating the slide at every length in ``lengths``.

    ``specs`` maps a label to the long-form panel for that specification, as in
    ``window_sweep``.  The difference is the window geometry.  ``window_sweep``
    pins the window END at the panel's last month and moves only the START, so
    the window shortens as the start moves later — window POSITION and window
    LENGTH are varied together, and a parameter that moves across that sweep
    cannot be attributed to either.  Here the length is held constant and the
    whole window is advanced ``step_months`` at a time, so position moves and
    length does not; sweeping several lengths then puts a spread measured at one
    length beside the spread at another, which is what makes length itself
    testable.  Both constants come from ``config`` so the sweep's geometry is
    declared in one place.

    Each row carries the fitted far-field constant ``c_mm_yr``, the drift the
    CWB covariate contributes over the SAME window
    (``climate_term_mm_yr`` = 1000 * beta_cwb * d(CWB)/dt, as in
    ``matched_window_sensitivity``), and their sum.  The two are not separately
    identified in this panel — only the sum is recovered — so reporting c alone
    would describe a split the fit does not make.  Values are stored unrounded
    (D-035); rounding belongs where they are displayed.

    ``usable`` comes from ``sweep_usability``, shared with ``window_sweep``:
    False at a parameter bound, on a non-finite covariance, or where the fitted
    reach exceeds the distance range that window's own panel covers.  The last
    of those is what bites here — a short window can put the search into a
    regime where the reach runs past the far end of the network and delta_0, L
    and c are no longer separately identified, which no bound test can see
    because no parameter is at its bound.  ``reach_exceeds_panel`` and
    ``panel_max_dist_m`` are written out beside the fit so the rejection can be
    audited, and rejected rows stay in the file rather than being dropped
    silently.

    REPORTED ONLY: nothing downstream reads 25_13, and the published delta_0, L
    and c in 25_01 are not refitted here.
    """
    lo, hi = np.asarray(bounds[0], dtype=float), np.asarray(bounds[1], dtype=float)
    span = hi - lo
    rows = []

    for label, long in specs.items():
        design = build_design(long, cwb)
        if design.empty:
            continue
        first, last = design["date"].min(), design["date"].max()

        for years in lengths:
            # Whole months, so the window covers the same NUMBER of monthly
            # observations wherever it sits; a day-count length would drift
            # across month boundaries and change the row count with position.
            n_months = int(round(float(years) * MONTHS_PER_YEAR))
            for start in track(pd.date_range(first, last, freq=f"{int(step_months)}MS"),
                               lambda s: f"{label}@{s:%Y-%m}+{years:g}y"):
                end = start + pd.DateOffset(months=n_months - 1)
                if end > last:
                    break
                sub = design[(design["date"] >= start) & (design["date"] <= end)]
                if sub.empty or sub["well"].nunique() < 3:
                    continue
                try:
                    fit = fit_panel(sub, decay_func, p0=p0, bounds=bounds,
                                    label=f"{label}@{start:%Y-%m}+{years:g}y")
                except Exception:                    # a window that will not fit
                    continue
                popt, perr = np.asarray(fit["popt"]), np.asarray(fit["perr"])
                d_max = float(sub["dist_coast_m"].max())
                flags = sweep_usability(popt, perr, d_max, lo, hi, span)
                trend = cwb_trend(cwb, fit["date_min"], fit["date_max"])
                # h_depth is in metres and the reported rates are mm/yr.
                climate_term = 1000.0 * fit["beta_cwb_m_per_mm"] * trend
                mid = start + (end - start) / 2
                rows.append({
                    "spec": label,
                    # The REQUESTED length — the sweep's grouping variable.
                    # observed_span_years is what the fitted rows actually cover,
                    # which is shorter wherever a month carries no reading.
                    "window_years": float(years),
                    "window_start": f"{start:%Y-%m}",
                    "window_end": f"{end:%Y-%m}",
                    "window_mid": f"{mid:%Y-%m}",
                    "observed_span_years": (fit["date_max"]
                                            - fit["date_min"]).days / 365.25,
                    "n_obs": int(fit["n"]),
                    "n_wells": int(sub["well"].nunique()),
                    "delta_0_mm_yr": float(popt[0]), "delta_0_se": float(perr[0]),
                    "L_m": float(popt[1]),           "L_se": float(perr[1]),
                    "c_mm_yr": float(popt[2]),       "c_se": float(perr[2]),
                    "beta_cwb_m_per_mm": float(fit["beta_cwb_m_per_mm"]),
                    "cwb_trend_mm_yr": float(trend),
                    "climate_term_mm_yr": float(climate_term),
                    "identified_sum_mm_yr": float(popt[2]) + float(climate_term),
                    "panel_max_dist_m": d_max,
                    "at_bound": flags["at_bound"],
                    "reach_exceeds_panel": flags["reach_exceeds_panel"],
                    "usable": flags["usable"],
                })

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    n_bad = int((~out["usable"]).sum())
    info(f"rolling window sweep: {len(out)} fits, {len(out) - n_bad} usable, "
         f"{n_bad} rejected "
         f"({int(out['at_bound'].sum())} at a parameter bound, "
         f"{int(out['reach_exceeds_panel'].sum())} with a fitted reach beyond "
         f"the panel's own distance range) "
         f"(step {int(step_months)} months)")
    for (label, years), g in out[out["usable"]].groupby(["spec", "window_years"]):
        if len(g) < 2:
            continue
        r = float(np.corrcoef(g["c_mm_yr"], g["climate_term_mm_yr"])[0, 1])
        info(f"  {label} {years:g}y  n={len(g):>3d}  "
             f"c {g['c_mm_yr'].mean():+6.2f} (sd {g['c_mm_yr'].std():5.2f})  "
             f"climate {g['climate_term_mm_yr'].mean():+6.2f} "
             f"(sd {g['climate_term_mm_yr'].std():5.2f})  "
             f"sum {g['identified_sum_mm_yr'].mean():+6.2f} "
             f"(sd {g['identified_sum_mm_yr'].std():5.2f})  "
             f"corr(c, climate) {r:+.3f}")
    return out


def plot_rolling_window(rolling: pd.DataFrame, fig_path: Path,
                        spec: str | None = None) -> None:
    """One panel per window length: c, the climate term and their sum against
    the window MIDPOINT, with the window length held constant along each panel.

    Plotting the three together is the point of the figure.  c and
    beta_cwb*d(CWB)/dt are not separately identified in this panel, so each
    panel's caption carries the correlation between them and the spread of each
    of the three series, and the reader can see how the sum behaves relative to
    its parts rather than being told.  Reading DOWN the panels holds the slide
    fixed and changes only the length, which is the comparison 25_12 cannot
    make.

    NO confidence band is drawn, deliberately.  A single window with a very wide
    Wald interval on c fills the panel from top to bottom across a run of years,
    and a filled block spanning a date range reads as a highlighted epoch — an
    annotation about that period — not as an interval about a line.  The band
    was also the wrong statistic for the argument: what matters here is that the
    spread of c BETWEEN windows is many times its standard error WITHIN any one
    of them, and that ratio is stated per panel and summarised in the footnote,
    which says it plainly where a band only implied it.

    Rejected fits are drawn as open markers rather than dropped, as in
    ``plot_window_sweep``, and the axis is scaled to include them so no marker
    is clipped at a panel edge.
    """
    if rolling.empty:
        warn("rolling window sweep is empty; figure not drawn.")
        return

    rolling = rolling.copy()
    specs = list(dict.fromkeys(rolling["spec"]))
    if spec is None:
        spec = specs[0]
    if len(specs) > 1:
        warn(f"rolling window figure drawn for '{spec}' only; "
             f"{len(specs) - 1} further specification(s) are in the CSV")
    rolling = rolling[rolling["spec"] == spec]
    if rolling.empty:
        warn(f"no rolling-window rows for '{spec}'; figure not drawn.")
        return

    rolling["x"] = pd.to_datetime(rolling["window_mid"] + "-01")
    lengths = sorted(rolling["window_years"].unique())
    _rs = pd.to_datetime(rolling["window_start"]).min()
    _re = pd.to_datetime(rolling["window_end"]).max()
    record_years = (_re - _rs).days / 365.25
    series = [
        ("c_mm_yr", "#1f4e79", r"far-field constant $c$"),
        ("climate_term_mm_yr", "#c1440e",
         r"climate term  $\beta_{\mathrm{cwb}}\cdot$d(CWB)/d$t$"),
        ("identified_sum_mm_yr", "#222222", "sum of the two"),
    ]

    # 2.95 rather than 2.6: each panel now carries a bold label plus two
    # statistics lines, and at 2.6 the header of one panel touched the
    # axis of the one above it.
    fig_h = 3.25 * len(lengths) + 1.7
    fig, axes = plt.subplots(len(lengths), 1, figsize=(9.6, fig_h),
                             sharex=True, squeeze=False)
    axes = axes[:, 0]
    ratios = []
    for i, (ax, years) in enumerate(zip(axes, lengths)):
        g_all = rolling[rolling["window_years"] == years].sort_values("x")
        g = g_all[g_all["usable"]]
        bad = g_all[~g_all["usable"]]
        for key, colour, lab in series:
            # Rejected fits are drawn, but drawn quietly and UNDER the accepted
            # series: at the short lengths they outnumber the accepted fits, and
            # at full weight a cloud of markers reads as a fourth series rather
            # than as the fits the sweep declined to use.
            if len(bad):
                ax.plot(bad["x"], bad[key], "o", ms=4.5, mfc="none",
                        mec="#8c8c8c", mew=1.0, zorder=1.5,
                        label=("fit rejected (bound hit, or fitted reach "
                               "beyond the panel's wells)")
                        if (i == 0 and key == series[0][0]) else None)
            # Masked, NOT subset. Plotting only the usable rows joins the
            # last accepted window to the next one across a run of rejected
            # ones, and matplotlib draws that as a straight segment — which
            # reads as a smooth trend through the very windows the sweep
            # declined to use. In the 10-year panel that produced a long
            # straight run from 2012 to 2015 across twelve rejected fits.
            # Masking breaks the line at the gap, so a gap looks like a gap.
            y = g_all[key].where(g_all["usable"])
            if y.notna().any():
                ax.plot(g_all["x"], y, color=colour, lw=1.9, zorder=3,
                        label=lab if i == 0 else None)
        ax.axhline(0, color="k", lw=0.9, alpha=0.45)
        ax.set_ylabel("mm yr$^{-1}$")
        # Scaled to EVERY plotted value, rejected fits included, so no marker
        # sits on a panel edge.
        vals = pd.concat([g_all[k] for k, _, _ in series]).astype(float)
        vals = vals[np.isfinite(vals)]
        if len(vals):
            span_v = max(float(vals.max() - vals.min()), 1.0)
            ax.set_ylim(float(vals.min()) - 0.12 * span_v,
                        float(vals.max()) + 0.12 * span_v)
        if len(g) > 1:
            r = float(np.corrcoef(g["c_mm_yr"], g["climate_term_mm_yr"])[0, 1])
            sd_c = float(g["c_mm_yr"].std())
            se_c = float(g["c_se"].median())
            if np.isfinite(se_c) and se_c > 0:
                ratios.append(sd_c / se_c)
            # Two grouped lines, not one long one, and not blind wrapping.
            # The three spreads belong together — they are the same statistic
            # for the three series — and the correlation and the within-window
            # SE belong together, because the argument is that the spread
            # BETWEEN windows dwarfs the SE WITHIN one. Running all six across a
            # single title line ran it off the panel in the report (Martin,
            # 2026-08-23) and buried that pairing in the middle of a sentence.
            sub = (f"n = {len(g)} windows    "
                   f"sd(c) = {sd_c:.2f}    "
                   f"sd(climate) = {g['climate_term_mm_yr'].std():.2f}    "
                   f"sd(sum) = {g['identified_sum_mm_yr'].std():.2f}")
            sub2 = (f"corr(c, climate) = {r:+.2f}    "
                    f"median SE(c) = {se_c:.2f}")
        else:
            sub = f"n = {len(g)} windows"
            sub2 = ""
        # The achievable span of midpoints is arithmetic, not evidence: a
        # record of R years admits only (R - W) years of slide at window length
        # W, centred on the record's own midpoint. Without this stated, the
        # 18-year panel's three-year span reads as missing data rather than as
        # the only span that exists — which is exactly how it was read on first
        # showing (Martin, 2026-08-23).
        span_lo, span_hi = g_all["x"].min(), g_all["x"].max()
        sub3 = (f"midpoints {span_lo:%b %Y} to {span_hi:%b %Y} — a "
                f"{record_years:.0f}-year record admits "
                f"{max(record_years - years, 0):.0f} year(s) of slide at this "
                f"length")
        # The panel label is bold; the statistics are not. Statistics set in
        # bold read as a headline, and they are supporting detail.
        # Three stacked left-aligned lines under a bold label. The span note was
        # first put right-aligned on the same line as the statistics and simply
        # printed on top of them — right alignment is not a layout strategy when
        # the left-hand string has no fixed width.
        ax.set_title(f"({chr(97 + i)}) {years:g}-year window",
                     loc="left", fontsize=11.5, fontweight="bold",
                     pad=46 if sub2 else 24)
        ax.text(0.0, 1.125, sub3, transform=ax.transAxes, ha="left",
                va="bottom", fontsize=8.4, color="#777", style="italic")
        ax.text(0.0, 1.062, sub, transform=ax.transAxes, ha="left",
                va="bottom", fontsize=8.8, color="#444")
        if sub2:
            ax.text(0.0, 1.004, sub2, transform=ax.transAxes, ha="left",
                    va="bottom", fontsize=8.8, color="#444")
        ax.grid(alpha=0.25)
        ax.margins(x=0.03)

    axes[-1].set_xlabel("window midpoint (the well set is held fixed)")
    n_bad = int((~rolling["usable"]).sum())
    # Header and footer heights are fixed in INCHES and converted to figure
    # fractions, because the figure grows with the number of window lengths —
    # a fraction that suits four panels crowds the title at two.
    def _fy(inches_from_top):
        return 1.0 - inches_from_top / fig_h
    fig.suptitle("Fixed-length rolling-window sensitivity of the "
                 "cross-shore decay fit",
                 x=0.05, ha="left", fontsize=14, fontweight="bold",
                 y=_fy(0.30))
    # va="top": the strap-line is two lines now, and anchored by its baseline
    # the first line climbed into the title.
    fig.text(0.05, _fy(0.52),
             f"{spec} panel; record {_rs:%b %Y} to {_re:%b %Y} "
             f"({record_years:.0f} years).\nWindow length is fixed within a "
             "row; the window slides along the record.",
             ha="left", va="top", fontsize=10, color="#666")
    handles, labels = axes[0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc="upper left",
                   bbox_to_anchor=(0.05, _fy(1.06)), ncol=2,
                   frameon=True, fontsize=9.5)
    if ratios:
        spread = (f"{min(ratios):.0f} to {max(ratios):.0f} times"
                  if max(ratios) - min(ratios) >= 1.0
                  else f"about {min(ratios):.0f} times")
        band_note = (f"No interval is drawn: between windows, c moves {spread} "
                     f"its own within-window standard error (per-panel sd and "
                     f"median SE above). ")
    else:
        band_note = "No interval is drawn. "
    # Wrapped, not one line. Unwrapped it ran off the right edge of the canvas
    # and the last clause was lost entirely (Martin, 2026-08-23). Wrapping in
    # CHARACTERS is crude but stable across backends; the width is set from the
    # figure width so it holds if the panel count changes.
    import textwrap as _tw
    _foot = (f"{band_note}Grey open markers: {n_bad} fit(s) rejected for "
             f"sitting on a parameter bound or for a fitted reach beyond the "
             f"panel's own distance range. Windows advance in "
             f"{int(ROLLING_WINDOW_STEP_MONTHS)}-month steps.")
    _lines = _tw.wrap(_foot, width=125)
    fig.text(0.05, 0.20 / fig_h, "\n".join(_lines),
             ha="left", va="bottom", fontsize=8.6, color="#444")
    fig.tight_layout(rect=[0, (0.30 + 0.18 * len(_lines)) / fig_h, 1, _fy(1.66)])
    render_figure(fig, fig_path)
    plt.close(fig)


def baci_corroboration(distances: pd.DataFrame,
                        fit_headline: dict,
                        baci_csv_path: Path) -> pd.DataFrame:
    """Compare the BACI drift coefficient's absorption to the gradient
    model's predicted differential between each impact zone and each
    control tier.

    WHICH COVARIATE, AND WHAT ITS COEFFICIENT MEANS, IS SET BY
    `BACI_DRIFT_DESIGN`. Under the easting design the BACI fits
    `delta_easting × months_since`, whose coefficient is metres of head per
    metre of easting per month, and the absorbed differential rate is
    coef × ΔE × 12 × 1000 mm/yr. Under the coastal design (D-111, the
    published one) it fits the fitted coastal profile differenced between
    target and control and already scaled by that differential, so the
    coefficient is the dimensionless amplitude s_coast and the absorbed rate
    is coef × the tier's coastal differential in mm/yr, with no ΔE in it.

    WHAT THE COMPARISON MEANS ALSO CHANGES WITH THE DESIGN, and this is a
    scientific caveat rather than a coding one. Under the easting design the
    two sides are independent constructions: an easting proxy fitted by the
    BACI against a distance-decay field fitted network-wide. Under the coastal
    design the covariate IS that field, so the comparison is close to asking
    whether s_coast = 1 — a weaker test, and not the independent corroboration
    the easting version provided. The two sides are still not identical: the
    differential here comes from 25_14 under the donor fit, while
    model_predicts_mm_yr is averaged over each side's wells from the headline
    fit. Read the verdict with that in mind, and read `drift_design` in the
    emitted CSV to know which question a given row answers.

    The gradient model predicts a differential of
        mean_w∈impact δ(d_w) − mean_w∈control δ(d_w)
    where δ is the headline linear-capped form. Note the averaging is over
    the WELLS of each side, not over their mean distance: δ is capped, so
    the two differ wherever a tier straddles the reach, and the Forest
    control tier does. See mean_grad() below.

    If the two agree, the BACI's easting × time correction is
    accounting for coastal-retreat drift consistently with the
    independently-fitted gradient. If the BACI absorbs much more,
    its easting × time term is doing more than just coastal-retreat
    correction (likely absorbing other monotonic spatial drift).

    The comparison lives in distance-to-coast, so its power is set by the
    distance CONTRAST between the impact zone and the control tier, and a
    verdict is only as informative as that contrast. Read the ``d_target_m``
    and ``d_control_m`` columns before reading ``consistent``: where the two
    are close the gradient model predicts a differential near zero and the row
    cannot discriminate, whatever verdict it carries. This is a property of
    how each tier was chosen, not a defect in the tier — a control sited to
    match its impact zone's setting necessarily matches its distance from the
    shore.

    Every row is a tier MEAN, and ``baci_tier_spread()`` carries the same
    comparison through one control well at a time so a reader can see how much
    of a verdict rests on that mean.
    """
    d0_h, L_h, c_h = fit_headline["popt"]
    dists = distances.set_index("well")["dist_coast_m"].to_dict()

    def mean_d(wells):
        return float(np.mean([dists[w] for w in wells if w in dists]))

    def grad_only(d):
        return float(model_linear_capped(d, d0_h, L_h, 0))

    # THE MEAN OF THE DECAY, NOT THE DECAY OF THE MEAN.
    #
    # delta(d) is linear-CAPPED, so it is not a linear function of distance
    # and delta(mean d) != mean delta(d) whenever a tier straddles the cap.
    # The Forest control tier does exactly that: its five wells average
    # 955 m against a fitted reach L = 895 m, so evaluating the tier at its
    # mean distance returns ZERO and credits the controls with no coastal
    # drift at all — while three of the five sit inside the reach and
    # 25_14_correction_diagnostic.csv, computed in this same script by
    # averaging over the members, puts their mean at -1.93 mm/yr.
    #
    # The consequence was a published number. model_predicts_mm_yr read
    # -12.0 mm/yr for Forest x Impact where the tier's own members give
    # -10.15, and z_test_baci_vs_model read -1.07 where it should read
    # -1.46. The verdict did not flip (both are inside |z| < 2), which is
    # why it survived: a wrong number carrying a right verdict.
    #
    # Same defect class as D-046 — a nonlinear function evaluated at an
    # aggregate instead of aggregated over members. Found 2026-08-28 while
    # M14 computed the same differential the other way and the two tables
    # disagreed by 15%.
    #
    # The other tiers are unaffected: Climate sits wholly inside the reach
    # (where delta IS linear, so the two agree) and the far-field tier lies
    # wholly beyond it (where both give zero).
    def mean_grad(wells):
        vals = [grad_only(dists[w]) for w in wells if w in dists]
        return float(np.mean(vals)) if vals else float("nan")

    # Easting too (BACI uses easting, not distance to coast)
    locs = pd.read_csv(paths.INT_LOCATIONS)
    locs["well"] = locs["Name"].str.strip().str.lower()
    E = dict(zip(locs["well"], locs["E"]))

    def mean_E(wells):
        return float(np.mean([E[w] for w in wells if w in E]))

    # BACI coefficients.
    #
    # THE DRIFT COEFFICIENT IS NAMED BY THE DESIGN, NOT BY THIS SCRIPT. Under
    # BACI_DRIFT_DESIGN = "coastal_free" Script 10a writes `coastal_x_time`;
    # under the easting design it writes `easting_x_time`. This line carried
    # the literal `easting_x_time` and so matched nothing after D-111 switched
    # the published design — and the failure was silent in the worst way: the
    # filter returned an EMPTY, COLUMN-LESS frame, the caller wrote it over the
    # committed 25_04 with a bare newline, and only THEN did the next line
    # raise a KeyError on a column that no longer existed. A destroyed artefact
    # and a traceback pointing away from the cause.
    #
    # The irony is four lines below: the tier names are imported from
    # clearfell_common precisely "so the two scripts cannot drift apart", while
    # the coefficient name sat here as a string. drift_term() is the accessor
    # that closes it, and it RAISES when no drift column is present — before
    # anything is written — because under a design that declares a drift term
    # its absence is a build fault, not a case to skip.
    baci = pd.read_csv(baci_csv_path)
    drift_col = drift_term(baci["Coefficient"].unique(), required=True)
    baci = baci[baci["Coefficient"] == drift_col].copy()

    # Control tiers and impact zones, iterated tier-outer / zone-inner so the
    # rows the four published comparisons occupy keep their order and the new
    # tier is appended after them.  The tier names are the values Script 10a
    # writes into the `Control` column; they come from clearfell_common rather
    # than being typed here, so the two scripts cannot drift apart.
    control_tiers = {
        "Forest":  FOREST_CONTROL_WELLS,
        "Climate": CLIMATE_CONTROL_WELLS,
        # Selected for distance contrast rather than for matching the impact
        # zone's setting — the only one of the three whose contrast is large
        # enough to put the gradient model at risk.  See clearfell_common.
        FAR_FIELD_CONTROL_LABEL: FAR_FIELD_CONTROL_WELLS,
    }
    impact_zones = {
        "Impact": IMPACT_WELLS,
        "Edge":   EDGE_WELLS,
    }

    rows = []
    pairs = [
        (ctl_name, zone_name,
         mean_d(zone_wells), mean_E(zone_wells),
         mean_d(ctl_wells), mean_E(ctl_wells),
         zone_wells, ctl_wells)
        for ctl_name, ctl_wells in control_tiers.items()
        for zone_name, zone_wells in impact_zones.items()
    ]
    for (ctl_name, zone_name, d_tgt, E_tgt, d_ctl, E_ctl,
         zone_wells, ctl_wells) in pairs:
        # Gradient-model differential (target − control), gradient only,
        # averaged over each side's WELLS rather than evaluated at each
        # side's mean distance — see mean_grad() above.
        grad_tgt = mean_grad(zone_wells)
        grad_ctl = mean_grad(ctl_wells)
        model_pred = grad_tgt - grad_ctl  # mm/yr
        # BACI coefficient
        match = baci[(baci["Control"] == ctl_name) & (baci["Zone"] == zone_name)]
        if match.empty:
            continue
        coef = float(match["Value"].iloc[0])
        coef_se = float(match["SE"].iloc[0])
        coef_p = float(match["p"].iloc[0])
        dE = E_tgt - E_ctl

        # THE TWO DESIGNS PUT DIFFERENT QUANTITIES IN THIS COLUMN, AND THE
        # CONVERSION IS NOT SHARED.
        #
        #   easting_x_time  the coefficient is a SLOPE, metres of head per
        #                   metre of easting per month — order 1e-6. It becomes
        #                   a differential rate through the easting separation:
        #                   coef x dE x 12 months x 1000 mm.
        #   coastal_x_time  the design column was already scaled by the tier's
        #                   coastal differential in 10a, so the coefficient is
        #                   the DIMENSIONLESS AMPLITUDE s_coast (xi) — order 1,
        #                   and 1 means "exactly the network-scale field". It
        #                   becomes a rate by multiplying that differential
        #                   back in, and dE must not appear at all.
        #
        # Feeding xi into the easting formula multiplies an order-1 number by
        # an easting separation of thousands of metres and by 12000, and this
        # is not hypothetical: v1.20.0 did exactly that and emitted
        # baci_absorbs_mm_yr = -309,628,313 against a model prediction of +0.3,
        # with every row reading `consistent = no`. It ran, it wrote, and the
        # table was nonsense — which is worse than the crash it replaced,
        # because 25_04 is report9 Table 1.8. Resolving the column NAME by
        # accessor without resolving its UNITS is half a fix.
        if drift_col == "coastal_x_time":
            diff_mm_yr = coastal_differential_mm_yr(ctl_name, zone_name)
            baci_absorb = coef * diff_mm_yr
            baci_absorb_se = coef_se * abs(diff_mm_yr)
            drift_scale, drift_scale_units = diff_mm_yr, "mm/yr (tier differential)"
        else:
            baci_absorb = coef * dE * 12 * 1000
            baci_absorb_se = coef_se * abs(dE) * 12 * 1000
            drift_scale, drift_scale_units = dE, "m (easting separation)"
        # z-test against model prediction (treating model pred as known)
        z = ((baci_absorb - model_pred) / baci_absorb_se
              if baci_absorb_se > 0 else np.nan)
        rows.append({
            "control_tier": ctl_name,
            "impact_zone": zone_name,
            "d_target_m": round(d_tgt, 0),
            "d_control_m": round(d_ctl, 0),
            "delta_E_m": round(dE, 0),
            "drift_design": drift_col,
            # THE SCALE THE COEFFICIENT MULTIPLIES, emitted rather than left
            # implicit. Under the coastal design the absorbed rate is
            # coefficient x this; under the easting design it is
            # coefficient x this x 12 x 1000. A reader — or a report table —
            # that has the coefficient and the absorbed rate but not the scale
            # between them cannot check the arithmetic, and the arithmetic is
            # exactly what went wrong in v1.20.0. Units travel with it, in the
            # column, because the two designs put different quantities here.
            "drift_scale": drift_scale,
            "drift_scale_units": drift_scale_units,
            "baci_coef": coef,
            "baci_coef_se": coef_se,
            "baci_coef_p": coef_p,
            "baci_absorbs_mm_yr": round(baci_absorb, 1),
            "baci_absorbs_se_mm_yr": round(baci_absorb_se, 1),
            "model_predicts_mm_yr": round(model_pred, 1),
            "z_test_baci_vs_model": (round(z, 2)
                                      if not np.isnan(z) else None),
            "consistent": ("yes" if (not np.isnan(z)) and abs(z) < 2
                            else "no"),
        })
    return pd.DataFrame(rows)


def baci_tier_spread(distances: pd.DataFrame,
                      fit_headline: dict,
                      spread_csv_path: Path,
                      baci_corr: pd.DataFrame) -> pd.DataFrame:
    """Per-control-well breakdown of the rows in ``baci_corroboration``.

    Every row of 25_04 is a tier mean: one control centroid, one easting ×
    time coefficient, one verdict.  That summary is silent about whether the
    tier's members agree, which matters most for a tier selected on distance,
    whose members can sit a long way apart and need not respond alike.

    Script 10a refits the same ANCOVA specification with each control well
    used singly; this reads those fits and carries each one through the same
    comparison the tier row makes — its own distance, its own easting
    differential, its own predicted differential from the gradient model, its
    own z.  The spread across a tier's members is then visible beside the tier
    verdict instead of being folded into it.

    The breakdown is produced for EVERY control tier, not only the far-field
    one: a spread is interpretable only against the spread the established
    tiers show.

    Returns an empty frame (and warns) when the Script 10a spread table has
    not been written yet — the first-pass case, since 10a runs earlier in the
    same pass and the file is present on any complete run.
    """
    if not Path(spread_csv_path).exists():
        warn(f"{Path(spread_csv_path).name} not found — the per-control-well "
             f"spread needs Script 10a to have run in this pass; emitting an "
             f"empty spread table")
        return pd.DataFrame()

    sp = pd.read_csv(spread_csv_path)
    d0_h, L_h, c_h = fit_headline["popt"]
    dists = distances.set_index("well")["dist_coast_m"].to_dict()
    locs = pd.read_csv(paths.INT_LOCATIONS)
    locs["well"] = locs["Name"].str.strip().str.lower()
    E = dict(zip(locs["well"], locs["E"]))

    def grad_only(d):
        return float(model_linear_capped(d, d0_h, L_h, 0))

    # The CONTROL side here is a single well, so grad_only(d_ctl) is already
    # a member evaluation. The TARGET side is a zone, and Edge has four
    # wells, so it needs the same mean-of-the-decay treatment as the tier
    # rows — otherwise a member breakdown would not reconcile with the tier
    # row it sits under. Impact is one well and is unaffected either way.
    _ZONE_WELLS = {"Impact": IMPACT_WELLS, "Edge": EDGE_WELLS}

    def mean_grad(wells):
        vals = [grad_only(dists[w]) for w in wells if w in dists]
        return float(np.mean(vals)) if vals else float("nan")

    rows = []
    for tier_row in baci_corr.itertuples():
        members = sp[(sp["Control"] == tier_row.control_tier)
                      & (sp["Zone"] == tier_row.impact_zone)]
        if members.empty:
            continue
        # The target zone's mean easting, recovered from the tier row rather
        # than recomputed, so the per-well differential is referenced to
        # exactly the target the tier row used.
        tier_members = members["Control_well"].str.lower().tolist()
        E_ctl_mean = float(np.mean([E[w] for w in tier_members if w in E]))
        E_tgt = tier_row.delta_E_m + E_ctl_mean
        for m in members.itertuples():
            w = m.Control_well.lower()
            d_ctl = dists.get(w, np.nan)
            model_pred = (mean_grad(_ZONE_WELLS[tier_row.impact_zone])
                          - grad_only(d_ctl))
            dE = E_tgt - E.get(w, np.nan)
            absorb = m.Easting_coef * dE * 12 * 1000
            absorb_se = m.Easting_se * abs(dE) * 12 * 1000
            z = ((absorb - model_pred) / absorb_se
                  if np.isfinite(absorb_se) and absorb_se > 0 else np.nan)
            # Stored at the precision they were computed (D-035); the tier
            # columns beside them carry 25_04's rounding because they are
            # copied from that table rather than recomputed here.
            rows.append({
                "control_tier": tier_row.control_tier,
                "impact_zone": tier_row.impact_zone,
                "control_well": m.Control_well,
                "d_target_m": tier_row.d_target_m,
                "d_control_m": d_ctl,
                "delta_E_m": dE,
                "baci_coef": m.Easting_coef,
                "baci_coef_se": m.Easting_se,
                "baci_coef_p": m.Easting_p,
                "baci_absorbs_mm_yr": absorb,
                "baci_absorbs_se_mm_yr": absorb_se,
                "model_predicts_mm_yr": model_pred,
                "z_test_baci_vs_model": (z if np.isfinite(z) else None),
                # Three states, not two.  Script 10a drops the easting x time
                # term when the easting range across the target and the single
                # control well is too small to identify it, and a member with
                # no coefficient has not failed the test — it was never given
                # one.  Recording that as "no" would count an absent
                # measurement as a disagreement.
                "consistent": ("not estimated" if not np.isfinite(z)
                                else "yes" if abs(z) < 2 else "no"),
                "clearfell_step_m": m.Clearfell_step_m,
                "n_months": m.N,
                # The tier row this member belongs to, repeated so the
                # comparison travels with the breakdown.
                "tier_d_control_m": tier_row.d_control_m,
                "tier_baci_absorbs_mm_yr": tier_row.baci_absorbs_mm_yr,
                "tier_model_predicts_mm_yr": tier_row.model_predicts_mm_yr,
                "tier_z_test_baci_vs_model": tier_row.z_test_baci_vs_model,
                "tier_consistent": tier_row.consistent,
            })
    return pd.DataFrame(rows)


# ── Figures ──────────────────────────────────────────────────────────────────

def correction_applicability(distances: pd.DataFrame,
                             fit_headline: dict,
                             decay_func,
                             panel_wells: set,
                             per_well: pd.DataFrame,
                             metric_label: str) -> pd.DataFrame:
    """Whether the fitted gradient can be applied to individual wells.

    The gradient is estimated by pooling wells; a correction is applied one
    well at a time, and the second does not follow from the first. Three
    quantities decide it, and this table carries all three so the answer
    traces to a committed file rather than to an argument:

      * MEMBERSHIP — how many wells of each BACI tier sit in the panel the
        gradient was fitted on. The clearfell zone is withheld from that panel
        by design (see the exclusions above), so a correction built from this
        gradient would be returned to the population it was built to exclude.
      * DISPERSION — how much of the variation in per-well trend the distance
        profile accounts for, and how far individual wells sit from it. A
        correction smaller than that spread carries more scatter than signal,
        however well determined the pooled relationship is.
      * MAGNITUDE — the differential the profile predicts between the impact
        zone and each control tier, which is the correction that would be
        applied, expressed both in mm/yr and as a fraction of the dispersion.

    Emitted per metric because the per-well slopes it reads are a seasonal
    quantity; the profile is the all-season headline in both cases, and the
    fit it comes from is named in every row. Nothing here is a verdict: the
    table reports the three quantities and lets the reader take the decision.
    """
    dists = distances.set_index("well")["dist_coast_m"].to_dict()
    popt = fit_headline["popt"]

    pw = per_well.copy()
    pw["well"] = pw["well"].astype(str).str.lower().str.strip()
    pw = pw[pw["well"].isin(panel_wells)]
    obs = pw["slope_m_yr"].values * 1000.0   # m/yr -> mm/yr, as elsewhere here
    pred_w = np.asarray([float(decay_func(d, *popt))
                         for d in pw["dist_coast_m"].values])
    resid = obs - pred_w
    var_obs = float(np.var(obs, ddof=1)) if len(obs) > 1 else np.nan
    var_res = float(np.var(resid, ddof=1)) if len(resid) > 1 else np.nan
    r2 = (1.0 - var_res / var_obs
          if np.isfinite(var_obs) and var_obs > 0 else np.nan)
    resid_sd = float(np.std(resid, ddof=1)) if len(resid) > 1 else np.nan
    med_se = (float(np.nanmedian(pw["slope_se"].values)) * 1000.0
              if len(pw) else np.nan)

    tiers = {
        "Impact": IMPACT_WELLS,
        "Edge": EDGE_WELLS,
        "Forest": FOREST_CONTROL_WELLS,
        "Coastal": COASTAL_CONTROL_WELLS,
        "Climate": CLIMATE_CONTROL_WELLS,
        FAR_FIELD_CONTROL_LABEL: FAR_FIELD_CONTROL_WELLS,
    }

    def tier_profile(wells):
        ds = [dists[w.lower()] for w in wells if w.lower() in dists]
        if not ds:
            return np.nan, np.nan
        return (float(np.mean([float(decay_func(d, *popt)) for d in ds])),
                float(np.mean(ds)))

    ref_pred, _ = tier_profile(IMPACT_WELLS)

    rows = []
    for tier, wells in tiers.items():
        pred, mean_d = tier_profile(wells)
        n_in = sum(1 for w in wells if w.lower() in panel_wells)
        diff = ref_pred - pred
        rows.append({
            "metric": metric_label,
            "fit_label": fit_headline.get("label", ""),
            "tier": tier,
            "n_wells": len(wells),
            "n_in_fit_panel": n_in,
            "all_in_fit_panel": bool(n_in == len(wells)),
            "mean_dist_coast_m": mean_d,
            "predicted_trend_mm_yr": pred,
            "predicted_diff_vs_impact_mm_yr": diff,
            "abs_diff_over_resid_sd": (abs(diff) / resid_sd
                                       if np.isfinite(resid_sd) and resid_sd > 0
                                       else np.nan),
            "n_panel_wells": len(panel_wells),
            "n_slopes_used": len(pw),
            "r2_distance": r2 if np.isfinite(r2) else np.nan,
            "resid_sd_mm_yr": resid_sd if np.isfinite(resid_sd) else np.nan,
            "median_slope_se_mm_yr": (med_se
                                      if np.isfinite(med_se) else np.nan),
        })
    return pd.DataFrame(rows)


def plot_fit_diagnostic(per_well: pd.DataFrame,
                          fit_full_l: dict, fit_ff_l: dict, fit_c3_l: dict,
                          cluster_partition_df: pd.DataFrame,
                          fig_path: Path,
                          fit_ff_e: dict | None = None,
                          figlabels: dict | None = None,
                          single_panel: bool = False) -> None:
    """Two-panel diagnostic (single_panel=True draws panel (a) alone, 1.39.0):
        (a) per-well summer-min slope vs distance, with the three lin-cap
            fits (full network, forest-free, C3 only) overlaid; if the
            forest-free exponential fit (fit_ff_e) is supplied it is also
            overlaid (dashed) to show the two functional forms are near-
            indistinguishable over the observed distance range
        (b) per-cluster stacked decomposition: the balanced annual-mean
            observed decline against coastal gradient + climate (CWB) +
            far-field offset + unexplained
    """
    if figlabels is None:
        figlabels = _SUMMER_FIG
    if single_panel:
        fig, ax1 = plt.subplots(1, 1, figsize=(8.5, 6.0))
        ax2 = None
    else:
        fig, axes = plt.subplots(1, 2, figsize=(15, 6.0))
        ax1, ax2 = axes

    # ── Panel (a) — per-well scatter and fitted curves ──
    for cn, lbl in CLUSTER_LABELS.items():
        sub = per_well[per_well["cluster"] == cn]
        if sub.empty:
            continue
        ax1.errorbar(sub["dist_coast_m"], sub["slope_m_yr"] * 1000,
                      yerr=sub["slope_se"] * 1000,
                      fmt="o", color=CLUSTER_COLOURS[cn], markersize=6,
                      capsize=2, elinewidth=0.5,
                      markeredgecolor="black", markeredgewidth=0.3,
                      label=lbl, alpha=0.9, zorder=3)
    unc = per_well[per_well["cluster"].isna()]
    if not unc.empty:
        ax1.errorbar(unc["dist_coast_m"], unc["slope_m_yr"] * 1000,
                      yerr=unc["slope_se"] * 1000,
                      fmt="o", color="lightgrey", markersize=4,
                      capsize=2, elinewidth=0.4, alpha=0.6,
                      markeredgecolor="grey", markeredgewidth=0.3,
                      label="Unclustered", zorder=2)

    d_grid = np.linspace(0, 2400, 300)

    # Full network
    y_full = model_linear_capped(d_grid, *fit_full_l["popt"])
    d0, L, c = fit_full_l["popt"]
    ax1.plot(d_grid, y_full, "-", color="#222222", linewidth=2.0,
              label=f"Full network: δ₀={d0:+.1f}, L={L:.0f}, c={c:+.1f}",
              zorder=6)
    # Forest-free
    y_ff = model_linear_capped(d_grid, *fit_ff_l["popt"])
    d0, L, c = fit_ff_l["popt"]
    ax1.plot(d_grid, y_ff, "-", color="#2ca02c", linewidth=2.4,
              label=f"Forest-free: δ₀={d0:+.1f}, L={L:.0f}, c={c:+.1f}",
              zorder=7)
    # C3 only (c fixed)
    y_c3 = model_linear_capped(d_grid, fit_c3_l["popt"][0],
                                  fit_c3_l["popt"][1], fit_c3_l["c_fixed"])
    d0, L = fit_c3_l["popt"]
    ax1.plot(d_grid, y_c3, "--", color="#d62728", linewidth=1.8,
              label=f"C3 only (c fixed): δ₀={d0:+.1f}, L={L:.0f}",
              zorder=5)

    # Forest-free exponential (alternative functional form) — overlaid to
    # show the two forms are near-indistinguishable over the data range.
    if fit_ff_e is not None:
        y_ff_e = model_exp(d_grid, *fit_ff_e["popt"])
        d0, L, c = fit_ff_e["popt"]
        ax1.plot(d_grid, y_ff_e, ":", color="#7f4fbf", linewidth=2.0,
                  label=f"Forest-free (exp): δ₀={d0:+.1f}, L={L:.0f}, c={c:+.1f}",
                  zorder=6)
        delta_aic = fit_ff_e["aic"] - fit_ff_l["aic"]
        ax1.text(0.015, 0.97,
                  f"forest-free ΔAIC (exp − lin-cap) = {delta_aic:+.1f}",
                  transform=ax1.transAxes, ha="left", va="top",
                  fontsize=8,
                  bbox=dict(boxstyle="round,pad=0.35", facecolor="white",
                            edgecolor="grey", alpha=0.85), zorder=8)

    ax1.axhline(0, color="black", linewidth=0.4, alpha=0.6)
    ax1.set_xlabel("Perpendicular distance to Caernarfon Bay MHW (m)")
    ax1.set_ylabel(figlabels["slope_ylabel"])
    ax1.set_title(figlabels["diag_a_title"],
                   fontsize=11, loc="left")
    ax1.legend(loc="lower right", fontsize=8, framealpha=0.9)
    ax1.grid(alpha=0.3)

    if single_panel:
        # Paper C Figure 3 (J-33): the fits alone; the decomposition is Paper C's Table 1.
        fig.tight_layout()
        render_figure(fig, fig_path, pil_kwargs={"quality": 85})
        plt.close(fig)
        return

    # ── Panel (b) — cluster decomposition ──
    p = cluster_partition_df.sort_values("mean_dist_coast_m").reset_index(drop=True)
    x = np.arange(len(p))
    obs = p[DECOMPOSITION_BASIS_COLUMN].values
    grad = p["coastal_gradient_mm_yr"].values
    cli = p["climate_cwb_mm_yr"].values
    off = p["far_field_offset_mm_yr"].values
    unx = p["unexplained_mm_yr"].values

    width = 0.38
    ax2.bar(x - width / 2, obs, width,
             color="#333333", alpha=0.9,
             label="Observed (balanced annual mean)",
             edgecolor="black", linewidth=0.5)

    # SIGNED stacking. The components have mixed signs — at C5 the climate term
    # is +2.9 while the coastal gradient is −18.3 — and a naive cumulative
    # `bottom=` stack DRAWS THE NEGATIVE SEGMENT BACK OVER THE POSITIVE ONE it
    # was stacked on. That is what happened here: C5's orange gradient bar was
    # drawn from +2.9 downward to −15.4, painting over the blue climate bar
    # entirely, so the figure showed an orange bar apparently running 0 to +3
    # when the quantity it stood for was −18.3. The arithmetic was right — the
    # stack still terminated at the modelled total — but nothing a reader could
    # see was. Found by Martin, 2026-08-23, asking what the straddling bar meant.
    #
    # Positives now accumulate upward from zero and negatives downward from
    # zero, each on its own running baseline, so every segment is drawn at its
    # own magnitude and none is occluded. The modelled total is then the
    # ALGEBRAIC sum rather than the top of the stack, so it is marked
    # explicitly — otherwise a signed stack shows the parts and hides the whole.
    # The far-field offset is NOT drawn as a segment of its own. Two reasons,
    # and the second is the real one.
    #
    #   It is invisible. c = -0.10 mm/yr against a coastal term of -18.3 at C5
    #   is a sliver a reader cannot see or measure (Martin, 2026-08-23).
    #
    #   More importantly, drawing it separately CONTRADICTS the caption of the
    #   table it illustrates. Table 16 states that the climate contribution and
    #   the fitted constant are "the identified sum ... which trade off against
    #   one another and are not separately identified", and section 4.10.3's
    #   whole argument is that c is a window statistic rather than a rate. A
    #   figure that gives c its own labelled block asserts a separability the
    #   text spends a subsection denying. Summed, it says what the analysis
    #   actually supports.
    comps = [(cli + off, "#4488cc",
              "Climate + far-field offset"),
             (grad, "#cc5500", "Coastal-retreat gradient"),
             (unx,  "#bbbbbb", "Unexplained")]
    pos_base = np.zeros(len(p))
    neg_base = np.zeros(len(p))
    for vals, colour, lab in comps:
        vals = np.asarray(vals, dtype=float)
        up = np.where(vals > 0, vals, 0.0)
        dn = np.where(vals < 0, vals, 0.0)
        ax2.bar(x + width / 2, up, width, bottom=pos_base,
                color=colour, alpha=0.85, label=lab,
                edgecolor="black", linewidth=0.5)
        ax2.bar(x + width / 2, dn, width, bottom=neg_base,
                color=colour, alpha=0.85,
                edgecolor="black", linewidth=0.5)
        pos_base = pos_base + up
        neg_base = neg_base + dn

    # The MODELLED total — climate + coastal gradient + far-field offset, and
    # deliberately NOT including the unexplained term. Marking the sum of all
    # four would have been a tautology: `unexplained` is defined as observed
    # minus modelled, so the four always sum to the observed bar exactly and a
    # tick there tells the reader nothing they can act on. Drawn without it, the
    # tick is what the model claims and the distance from it to the top of the
    # observed bar IS the unexplained term, made visible as a gap rather than
    # asserted as a grey block.
    modelled = cli + grad + off
    ax2.hlines(modelled, x + width / 2 - width / 2, x + width / 2 + width / 2,
               color="black", linewidth=2.0, zorder=6,
               label="Modelled (climate + far-field + coastal)")

    ax2.axhline(0, color="black", linewidth=0.5)
    ax2.set_xticks(x)
    short_labels = p["cluster_label"].str.extract(r"^(C\d+)")[0]
    ax2.set_xticklabels(short_labels, fontsize=10)
    ax2.set_xlabel("Cluster (coastal → inland)")
    ax2.set_ylabel(figlabels["slope_ylabel"])
    ax2.set_title("(b) Per-cluster decomposition under forest-free lin-cap fit",
                   fontsize=11, loc="left")
    ax2.legend(loc="lower right", fontsize=8.5, framealpha=0.9)
    ax2.grid(alpha=0.3, axis="y")

    fig.tight_layout()
    render_figure(fig, fig_path, pil_kwargs={"quality": 85})
    plt.close(fig)


def plot_baci_corroboration(baci_df: pd.DataFrame, fig_path: Path) -> None:
    """Forest plot of BACI easting × time absorption vs gradient-model
    prediction, per impact-zone × control-tier comparison.
    """
    # Height derives from the number of comparisons so the rows keep a
    # constant pitch as tiers are added, rather than compressing into a fixed
    # canvas until the labels collide.
    fig, ax = plt.subplots(figsize=(10, 2.3 + 0.55 * len(baci_df)))
    labels = [f"{r.control_tier} {r.impact_zone}"
              for r in baci_df.itertuples()]
    y_pos = np.arange(len(baci_df))[::-1]
    for i, r in enumerate(baci_df.itertuples()):
        # BACI absorbed (with SE)
        ax.errorbar(r.baci_absorbs_mm_yr, y_pos[i],
                     xerr=r.baci_absorbs_se_mm_yr,
                     fmt="o", color="#1f77b4", markersize=8, capsize=4,
                     linewidth=1.5,
                     label="BACI easting × time absorbs"
                     if i == 0 else None)
        # Model predicts (point, no error bar)
        ax.scatter(r.model_predicts_mm_yr, y_pos[i],
                    marker="D", color="#cc5500", s=80, zorder=5,
                    edgecolor="black", linewidth=0.5,
                    label="Gradient model predicts" if i == 0 else None)
        # Verdict
        ax.text(0.99, y_pos[i],
                 f"  z = {r.z_test_baci_vs_model:+.2f}  ({r.consistent})",
                 transform=ax.get_yaxis_transform(),
                 va="center", fontsize=9, family="monospace")

    ax.axvline(0, color="grey", linewidth=0.5, alpha=0.6)
    ax.set_yticks(y_pos)
    ax.set_yticklabels(labels, fontsize=10)
    ax.set_xlabel("Differential deepening rate at target zone "
                   "vs control tier (mm yr⁻¹)")
    ax.set_title("BACI easting × time absorption vs coastal-retreat gradient prediction",
                  fontsize=11, loc="left")
    ax.legend(loc="upper left", fontsize=9, framealpha=0.9)
    ax.grid(alpha=0.3, axis="x")

    fig.tight_layout()
    render_figure(fig, fig_path, pil_kwargs={"quality": 85})
    plt.close(fig)


def plot_cluster_decomposition(partition: pd.DataFrame, fig_path: Path,
                               figlabels: dict | None = None) -> None:
    """Stacked-bar figure decomposing each cluster's balanced annual-mean
    seasonal-metric decline into climate (CWB trend) + coastal-retreat gradient
    + far-field offset + unexplained remainder.  The offset and the CWB term
    are drawn as separate bars because they are not separately identified: only
    their sum is recovered by the panel fit, and showing one alone would invite
    exactly the reading the rebuild removed.
    Folded in from the standalone ``30_cluster_slope_decomposition.py``
    (2026-05-29) so the decomposition lives alongside the partition it
    visualises. Reads the same cluster-partition columns this script writes —
    no new data, only a new view of it.
    """
    if figlabels is None:
        figlabels = _SUMMER_FIG
    df = partition.sort_values("cluster_id").reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(10.5, 5.5))

    clusters = df["cluster_label"].tolist()
    y        = np.arange(len(clusters))
    clim     = df["climate_cwb_mm_yr"].values
    coast    = df["coastal_gradient_mm_yr"].values
    offset   = df["far_field_offset_mm_yr"].values
    unexpl   = df["unexplained_mm_yr"].values
    obs      = df[DECOMPOSITION_BASIS_COLUMN].values

    COLOURS = {
        "climate":  "#5b8bce",
        "coastal":  "#d62728",
        "offset":   "#7f4fbf",
        "unexpl":   "#888888",
    }
    bar_h = 0.55
    # Terms of opposite sign stack away from zero on their own side (1.56.1): a single running
    # total draws one bar over another as soon as the signs differ.
    pos = np.zeros(len(clusters))
    neg = np.zeros(len(clusters))
    c_label = (f"Climate (CWB trend, {clim[0]:+.1f} mm/yr)"
               if len(clim) else "Climate (CWB trend)")
    o_label = (f"Far-field offset c ({offset[0]:+.1f} mm/yr; "
               f"a value that depends on the years fitted)"
               if len(offset) else "Far-field offset c")
    for vals, colour, label in ((clim, "climate", c_label), (coast, "coastal", "Coastal-retreat gradient"),
                                (offset, "offset", o_label), (unexpl, "unexpl", "Unexplained")):
        v = np.nan_to_num(np.asarray(vals, dtype=float))
        ax.barh(y, v, height=bar_h, color=COLOURS[colour], label=label,
                left=np.where(v >= 0, pos, neg), edgecolor="white", linewidth=0.6)
        pos += np.clip(v, 0, None)
        neg += np.clip(v, None, 0)

    ax.scatter(obs, y, marker="D", color="black", s=85, zorder=5,
                label="Observed balanced annual mean")

    ax.axvline(0, color="black", lw=0.8)
    ax.set_yticks(y)
    ax.set_yticklabels(clusters, fontsize=10)
    ax.invert_yaxis()
    ax.set_xlabel(figlabels["decomp_xlabel"], fontsize=10.5)
    ax.set_title(figlabels["decomp_title"],
                  fontsize=11)
    ax.grid(axis="x", alpha=0.3, linewidth=0.4)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, fontsize=8.5, frameon=False)

    # Right-side per-cluster annotation: mean dist_coast and n
    for i, r in df.iterrows():
        ax.text(1.02, i,
                 f"  ⌀d = {r['mean_dist_coast_m']:.0f} m   (n = {r['n_wells']})",
                 transform=ax.get_yaxis_transform(),
                 va="center", fontsize=8.5, color="#333")

    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


# ── Spring-vs-summer comparison ────────────────────────────────────────────────

def build_spring_vs_summer_comparison(summer_partition: pd.DataFrame,
                                      spring_partition: pd.DataFrame) -> pd.DataFrame:
    """Merge the summer and spring cluster partitions into a side-by-side
    comparison table.  Both partitions apply the SAME all-season gradient fit;
    they differ in the observed centroid slope (Script 14 summer vs spring) and
    in each cluster's per-well set (different wells clear the ≥8-year guard in
    each season), so the mean distance and predicted gradient can differ
    slightly between seasons.  The climate (CWB) term and the far-field offset
    are the same all-season values in both.
    """
    keep = ["cluster_id", "cluster_label", "n_wells", "mean_dist_coast_m",
            "observed_centroid_mm_yr", DECOMPOSITION_BASIS_COLUMN,
            "coastal_gradient_mm_yr", "climate_cwb_mm_yr",
            "far_field_offset_mm_yr", "unexplained_mm_yr",
            "coastal_gradient_pct_of_basis"]
    s = summer_partition[keep].copy()
    p = spring_partition[keep].copy()
    merged = s.merge(p, on=["cluster_id", "cluster_label"],
                     suffixes=("_summer", "_spring"), how="outer")
    merged = merged.sort_values("cluster_id").reset_index(drop=True)
    return merged


def plot_spring_vs_summer(comparison: pd.DataFrame, fig_path: Path) -> None:
    """Grouped-bar comparison of the observed centroid slope, summer minimum vs
    spring mean, by cluster, with each season's predicted coastal-retreat
    gradient marked."""
    df = comparison.sort_values("mean_dist_coast_m_summer").reset_index(drop=True)
    x = np.arange(len(df))
    width = 0.38

    fig, ax = plt.subplots(figsize=(11, 5.5))
    ax.bar(x - width / 2, df["observed_centroid_mm_yr_summer"], width,
           color="#cc5500", alpha=0.9, edgecolor="black", linewidth=0.5,
           label="Observed summer minimum (Script 14)")
    ax.bar(x + width / 2, df["observed_centroid_mm_yr_spring"], width,
           color="#4488cc", alpha=0.9, edgecolor="black", linewidth=0.5,
           label="Observed spring mean (Script 14)")
    # Predicted all-season gradient markers (same fit, per-season mean dist).
    ax.scatter(x - width / 2, df["coastal_gradient_mm_yr_summer"],
               marker="D", color="black", s=42, zorder=5,
               label="Predicted coastal gradient (all-season fit)")
    ax.scatter(x + width / 2, df["coastal_gradient_mm_yr_spring"],
               marker="D", color="black", s=42, zorder=5)

    ax.axhline(0, color="black", linewidth=0.6)
    ax.set_xticks(x)
    short = df["cluster_label"].str.extract(r"^(C\d+)")[0]
    ax.set_xticklabels(short, fontsize=10)
    ax.set_xlabel("Cluster (coastal → inland)")
    ax.set_ylabel("Observed centroid slope (mm yr⁻¹)")
    ax.set_title("Observed centroid slope by cluster: summer minimum vs spring mean\n"
                 "same all-season coastal-retreat gradient applied to both metrics",
                 fontsize=11, loc="left")
    # Legend inside, lower-right — sits under the rightmost (C1, most inland)
    # column, where the bars are small.
    ax.legend(loc="lower right", fontsize=8.5, framealpha=0.9)
    ax.grid(alpha=0.3, axis="y")

    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


# ── Output assembly ──────────────────────────────────────────────────────────

def build_fit_parameters_table(fits: dict, decay_funcs: dict) -> pd.DataFrame:
    """Assemble every fit into a tidy parameter table.

    decay_funcs maps each (source, model) key to the decay function that fit
    used, so the reference-distance trend can be evaluated per row without
    guessing the form from the model name.
    """
    rows = []
    for key, fit in fits.items():
        source, model = key
        ref = (delta_at_distance(fit, decay_funcs[key],
                                 COASTAL_REFERENCE_DISTANCE_M)
               if key in decay_funcs else
               {"value": None, "se": None, "ci_lo": None, "ci_hi": None})
        d0, L = fit["popt"][0], fit["popt"][1]
        d0_se, L_se = fit["perr"][0], fit["perr"][1]
        ci = fit["ci"]
        if fit["c_fixed"] is None:
            c_val = float(fit["popt"][2])
            c_se = float(fit["perr"][2])
        else:
            c_val = float(fit["c_fixed"])
            c_se = np.nan
        rows.append({
            "source": source,
            "model": model,
            "n_obs": fit["n"],
            "n_wells": fit["n_wells"],
            "AIC": round(fit["aic"], 1),
            "delta_0_mm_yr": round(float(d0), 2),
            "delta_0_se": round(float(d0_se), 2),
            "delta_0_ci_lo": round(float(ci[0, 0]), 2),
            "delta_0_ci_hi": round(float(ci[0, 1]), 2),
            "L_m": round(float(L), 0),
            "L_se": round(float(L_se), 0),
            "L_ci_lo": round(float(ci[1, 0]), 0),
            "L_ci_hi": round(float(ci[1, 1]), 0),
            "c_mm_yr": round(c_val, 2),
            "c_se": (round(c_se, 2) if not np.isnan(c_se) else None),
            # Populated on canopy-controlled rows only; blank elsewhere,
            # because those fits carry no canopy term to report.
            # Stored unrounded (D-035): the columns above carry legacy
            # store-time rounding that the lint baseline grandfathers, but new
            # columns store what the pipeline computed and round at the point
            # of display — the console line and the report-numbers notes.
            "beta_forest_mm_yr": fit.get("beta_forest_mm_yr"),
            "beta_forest_se_mm_yr": fit.get("beta_forest_se_mm_yr"),
            # Headline quantity (D-047): the fitted trend at a distance the
            # network covers, rather than the d = 0 extrapolation above.
            "ref_distance_m": COASTAL_REFERENCE_DISTANCE_M,
            "delta_ref_mm_yr": ref["value"],
            "delta_ref_se": ref["se"],
            "delta_ref_ci_lo": ref["ci_lo"],
            "delta_ref_ci_hi": ref["ci_hi"],
        })
    return pd.DataFrame(rows)


def _check2_correlation_rows(per_well: pd.DataFrame) -> list[dict]:
    """§5.7.5 Check 2 (raw): correlate the raw 2017→2023 MSL5 change (Script 20)
    with the per-well summer-minimum slope computed in this script.

    Returns rows in the project-standard report-numbers format (Pearson r/p,
    Spearman r/p), or an empty list if Script 20's change CSV is not yet on disk
    (Script 20 runs earlier in the pipeline, so on a full run it is present).
    """
    chg_path = paths.OUT_20_MSL5_CHANGE_PERWELL
    if not Path(chg_path).exists():
        note(f"Check 2 skipped: {chg_path.name} not found "
             f"(run Script 20 first); no correlation rows emitted")
        return []
    chg = pd.read_csv(chg_path)
    chg["well"] = chg["well"].astype(str).str.lower().str.strip()
    slp = per_well.copy()
    slp["well"] = slp["well"].astype(str).str.lower().str.strip()
    slp["slope_mm_yr"] = slp["slope_m_yr"] * 1000.0
    m = (chg[["well", "raw_change_mm"]]
         .merge(slp[["well", "slope_mm_yr", "n_years"]], on="well", how="inner")
         .dropna(subset=["raw_change_mm", "slope_mm_yr"]))
    n = len(m)
    if n < 3:
        note(f"Check 2 skipped: only {n} wells common to MSL5 change and "
             f"summer-min slope; no correlation rows emitted")
        return []
    pr, pp = pearsonr(m["raw_change_mm"], m["slope_mm_yr"])
    sr, sp = spearmanr(m["raw_change_mm"], m["slope_mm_yr"])
    note(f"Check 2 (raw): Pearson r={pr:+.3f} (p={pp:.4f}), "
         f"Spearman r={sr:+.3f} (p={sp:.4f}), n={n}")
    base_note = (f"§5.7.5 Check 2: raw 2017→2023 MSL5 change "
                 f"(20_msl5_change_perwell.csv) vs summer-min slope; n={n} wells")
    return [
        {"Parameter": "Check2_msl5raw_vs_summermin_pearson_r",
         "Well": "", "Era": "2017-2023 vs full record",
         "Value": round(float(pr), 3), "Unit": "r", "Note": base_note},
        {"Parameter": "Check2_msl5raw_vs_summermin_pearson_p",
         "Well": "", "Era": "2017-2023 vs full record",
         "Value": round(float(pp), 4), "Unit": "p", "Note": base_note},
        {"Parameter": "Check2_msl5raw_vs_summermin_spearman_r",
         "Well": "", "Era": "2017-2023 vs full record",
         "Value": round(float(sr), 3), "Unit": "r", "Note": base_note},
        {"Parameter": "Check2_msl5raw_vs_summermin_spearman_p",
         "Well": "", "Era": "2017-2023 vs full record",
         "Value": round(float(sp), 4), "Unit": "p", "Note": base_note},
        # 1.32.0 (T-96): n as a row, not only in the note (report9 §4.12,
        # report10 §5.7.2).
        {"Parameter": "Check2_msl5raw_vs_summermin_n",
         "Well": "", "Era": "2017-2023 vs full record",
         "Value": int(n), "Unit": "wells",
         "Note": base_note + " (wells in the inner join of the two files)"},
    ] + [
        # 1.35.0: the record lengths behind the slopes in the join (report9 §4.12).
        {"Parameter": f"Check2_slope_years_{stat}",
         "Well": "", "Era": "2017-2023 vs full record",
         "Value": float(getattr(m["n_years"], stat)()), "Unit": "years",
         "Note": (f"{stat} record length (hydrological years with an April-September minimum) of the "
                  f"per-well summer-minimum slopes over the {n} wells in the Check 2 join "
                  f"(25_02_per_well_summer_min_slopes.csv n_years)")}
        for stat in ("min", "median", "max")
    ]


def delta0_leave_one_out(df: pd.DataFrame, fit_ref: dict, decay_func, p0, bounds,
                         d_ref: float) -> pd.DataFrame:
    """Refit the headline specification once per well with that well withheld.

    WHY THIS EXISTS

      D-046 moved the forest-free panel from the cluster rule to the land-cover
      flag, which admitted ceh3 - 176 m from the shore, the second-nearest well
      - and moved delta_0 by several mm/yr. The entry requires that sensitivity
      to be STATED wherever delta_0 is quoted: one well carrying that much of a
      headline is a fact about a network with few near-shore wells, not a defect
      to hide. It could not be quoted because it existed only in a changelog's
      working table. This makes it a committed number that moves with the fit.

    WHAT IT DOES

      For each well in `df`, drop that well's rows and call fit_panel() with the
      SAME decay form, starting values and bounds as the headline; evaluate the
      reference-distance rate with delta_at_distance(). Nothing is reimplemented
      and nothing about the headline fit is touched. A withhold-nothing control
      is fitted first and must reproduce `fit_ref` to machine precision - the
      guard against the loop silently fitting something other than the headline.

    Returns one row per well: the refit parameters, the shift each withholding
    produces (d_delta_0 = delta_0_loo - delta_0_headline), and a rank by |shift|.
    The jackknife standard error over the rows is a model-free SE on delta_0 to
    set beside the fitted one; it is computed by the caller from this table.
    """
    import time as _time
    t0 = _time.time()
    d0_ref = float(fit_ref["popt"][0])
    control = fit_panel(df, decay_func, p0=p0, bounds=bounds, label="loo_control")
    if not np.allclose(control["popt"], fit_ref["popt"], rtol=0, atol=1e-9):
        raise RuntimeError(
            "delta0_leave_one_out: the withhold-nothing control does not reproduce "
            f"the headline fit ({control['popt']} vs {fit_ref['popt']}); the loop would "
            "not be measuring leverage on the headline. Nothing written.")
    meta = (df.groupby("well")
              .agg(cluster=("cluster", "first"), dist_coast_m=("dist_coast_m", "first"),
                   n_obs=("h_depth", "size"))
              .reset_index())
    rows = []
    for _, m in track(meta.iterrows(), lambda im: im[1]["well"], total=len(meta)):
        w = m["well"]
        sub = df[df["well"] != w]
        fit = fit_panel(sub, decay_func, p0=p0, bounds=bounds, label=f"loo_{w}")
        ref = delta_at_distance(fit, decay_func, d_ref)
        rows.append({
            "well": w,
            "cluster": int(m["cluster"]) if pd.notna(m["cluster"]) else None,
            "dist_coast_m": float(m["dist_coast_m"]),
            "n_obs_withheld": int(m["n_obs"]),
            "delta_0_loo_mm_yr": float(fit["popt"][0]),
            "delta_0_loo_se": float(fit["perr"][0]),
            "L_loo_m": float(fit["popt"][1]),
            "c_loo_mm_yr": float(fit["popt"][2]) if fit["c_fixed"] is None else float(fit["c_fixed"]),
            "delta_ref_loo_mm_yr": float(ref["value"]),
            "d_delta_0_mm_yr": float(fit["popt"][0]) - d0_ref,
        })
    out = pd.DataFrame(rows)
    ref_all = delta_at_distance(fit_ref, decay_func, d_ref)
    out["d_delta_ref_mm_yr"] = out["delta_ref_loo_mm_yr"] - float(ref_all["value"])
    out["abs_rank"] = out["d_delta_0_mm_yr"].abs().rank(ascending=False, method="first").astype(int)
    out = out.sort_values("abs_rank").reset_index(drop=True)
    out.attrs["elapsed_s"] = _time.time() - t0
    out.attrs["delta_0_headline"] = d0_ref
    out.attrs["delta_0_headline_se"] = float(fit_ref["perr"][0])
    out.attrs["delta_ref_headline"] = float(ref_all["value"])
    out.attrs["L_headline"] = float(fit_ref["popt"][1])
    out.attrs["c_headline"] = float(fit_ref["popt"][2])   # 1.35.0
    return out


def loo_summary(loo: pd.DataFrame, d_ref: float) -> dict:
    """The eight quantities the documents quote, from the LOO table."""
    n = len(loo)
    d0 = loo["delta_0_loo_mm_yr"].to_numpy(dtype=float)

    def _well_se(x):
        # delete-one estimate of the standard error, the well as the unit of
        # independence: sqrt((n-1)/n * sum((x_i - mean)^2))
        return float(np.sqrt((n - 1) / n * np.sum((x - x.mean()) ** 2)))
    jk_se = _well_se(d0)
    ref_se = _well_se(loo["delta_ref_loo_mm_yr"].to_numpy(dtype=float))
    L_se = _well_se(loo["L_loo_m"].to_numpy(dtype=float))
    c_se = _well_se(loo["c_loo_mm_yr"].to_numpy(dtype=float))   # 1.35.0
    d0_hat = float(loo.attrs.get("delta_0_headline", np.nan))
    ref_hat = float(loo.attrs.get("delta_ref_headline", np.nan))
    L_hat = float(loo.attrs.get("L_headline", np.nan))
    c_hat = float(loo.attrs.get("c_headline", np.nan))
    top = loo.iloc[0]
    second = loo.iloc[1] if n > 1 else top
    return {
        "delta0_loo_n_wells": n,
        "delta0_loo_max_well": str(top["well"]),
        "delta0_loo_max_well_dist_m": float(top["dist_coast_m"]),
        "delta0_loo_max_shift_mm_yr": float(top["d_delta_0_mm_yr"]),
        "delta0_loo_second_well": str(second["well"]),
        "delta0_loo_second_shift_mm_yr": float(second["d_delta_0_mm_yr"]),
        "delta0_well_basis_se_mm_yr": jk_se,
        "delta0_well_basis_ci_lo_mm_yr": d0_hat - 1.96 * jk_se,
        "delta0_well_basis_ci_hi_mm_yr": d0_hat + 1.96 * jk_se,
        "delta_ref_well_basis_se_mm_yr": ref_se,
        "delta_ref_well_basis_ci_lo_mm_yr": ref_hat - 1.96 * ref_se,
        "delta_ref_well_basis_ci_hi_mm_yr": ref_hat + 1.96 * ref_se,
        "L_well_basis_se_m": L_se,
        "L_well_basis_ci_lo_m": L_hat - 1.96 * L_se,
        "L_well_basis_ci_hi_m": L_hat + 1.96 * L_se,
        "c_far_well_basis_se_mm_yr": c_se,
        "c_far_well_basis_ci_lo_mm_yr": c_hat - 1.96 * c_se,
        "c_far_well_basis_ci_hi_mm_yr": c_hat + 1.96 * c_se,
        "delta0_loo_range_mm_yr": float(d0.max() - d0.min()),
        "delta_ref_loo_max_shift_mm_yr": float(
            loo.loc[loo["d_delta_ref_mm_yr"].abs().idxmax(), "d_delta_ref_mm_yr"]),
        "delta_ref_loo_max_shift_well": str(
            loo.loc[loo["d_delta_ref_mm_yr"].abs().idxmax(), "well"]),
        "d_ref_m": float(d_ref),
    }


def plot_delta0_leave_one_out(loo: pd.DataFrame, fig_path: Path) -> None:
    """Shift in delta_0 from withholding each well, against its distance to the coast."""
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    se = float(loo.attrs.get("delta_0_headline_se", np.nan))
    ax.axhline(0.0, color="grey", lw=0.8)
    if np.isfinite(se):
        for sgn in (-1, 1):
            ax.axhline(sgn * se, color="grey", lw=0.8, ls="--")
        ax.text(loo["dist_coast_m"].max(), se, "  ± fitted SE", va="bottom", ha="right",
                fontsize=8, color="grey")
    ax.scatter(loo["dist_coast_m"], loo["d_delta_0_mm_yr"], s=22, color="#1B9E77", zorder=3)
    for _, r in loo.head(3).iterrows():
        ax.annotate(f"{r['well']} ({r['dist_coast_m']:.0f} m)",
                    (r["dist_coast_m"], r["d_delta_0_mm_yr"]),
                    textcoords="offset points", xytext=(6, 4), fontsize=8)
    ax.set_xlabel("Distance to coast (m)")
    ax.set_ylabel("Shift in δ₀ when the well is withheld (mm/yr)")
    ax.set_title("Leave-one-out leverage of δ₀, forest-free linear-capped headline panel",
                 fontsize=9, loc="left")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    render_figure(fig, fig_path)


def headline_era(fits: dict) -> str:
    """The headline fit window as 'YYYY-YYYY', read from the forest-free linear-capped fit itself.

    1.54.0: the rows built on the headline fits carried a typed "2005-2026" after 1.48.0 (D-354) moved
    those fits to COASTAL_FIT_START; the label now follows the window the fit was run on.
    """
    f = fits[("forest_free", "linear_capped")]
    return f"{pd.Timestamp(f['date_min']):%Y}-{pd.Timestamp(f['date_max']):%Y}"


def build_report_numbers(fits: dict,
                          partition: pd.DataFrame,
                          baci_corr: pd.DataFrame,
                          per_well: pd.DataFrame,
                          decay_funcs: dict | None = None,
                          cov_range: pd.DataFrame | None = None,
                          loo: pd.DataFrame | None = None,
                          window_sweep_df: pd.DataFrame | None = None,
                          loo_exp: pd.DataFrame | None = None) -> pd.DataFrame:
    """Headline numbers in the project-standard
    `Parameter, Well, Era, Value, Unit, Note` format.

    ``cov_range`` is the 25_15 table; when given, the four endpoints of the
    climate-covariate specification range are registered here as well, so the
    band the documents quote is addressable as a named parameter and not only
    as a row in a sensitivity table.
    """
    rows = []
    decay_funcs = decay_funcs or {}
    _era = headline_era(fits)   # 1.54.0
    # Headline fit (forest-free linear-capped)
    ff = fits[("forest_free", "linear_capped")]

    # Far-field identifiability — the numbers section 4.10.3 rests on. Both are
    # emitted because the pair is the finding: the constant is separable within
    # a window (small VIF on the demeaned design) while its covariate is very
    # nearly collinear with the climate term before the fixed effects are taken
    # out. Quoting either alone misleads in the opposite direction.
    for _k, _u, _note in (
            ("c_vif_vs_cwb", "",
             "VIF of the far-field constant's covariate (elapsed time) against "
             "the CWB covariate ALONE, on the within-well demeaned design. Not "
             "comparable with a VIF computed on the raw monthly series, where "
             "cumulative water balance is a near-straight line in time."),
            ("c_vif_vs_design", "",
             "the same, against the full linear design (CWB + month fixed "
             "effects, within-well demeaned)"),
            ("c_vif_raw_series", "",
             "VIF of elapsed time against the UN-centred cumulative water "
             "balance (P - PET cumulative sum) over the distinct months of the "
             "forest-free headline panel, before any fixed effect is removed "
             "(raw_series_time_vif). The raw-series counterpart of "
             "far_field_c_vif_vs_cwb; quote the two together."),
            ("c_r2_raw_series", "R2",
             "R-squared of the same raw-series regression (elapsed time on "
             "the un-centred cumulative water balance).")):
        _v = ff.get(_k)
        if _v is not None and np.isfinite(_v):
            rows.append({"Parameter": f"far_field_{_k}", "Well": "", "Era": "",
                         "Value": float(_v), "Unit": _u, "Note": _note})

    # THE HEADLINE COAST-EDGE RATE (D-047). Quoted at a distance the network
    # covers, not at d = 0. delta_0 follows below as the fitted amplitude it
    # is, explicitly labelled an extrapolation, so nothing downstream mistakes
    # one for the other.
    _ffk = ("forest_free", "linear_capped")
    if _ffk in decay_funcs:
        _ref = delta_at_distance(ff, decay_funcs[_ffk],
                                 COASTAL_REFERENCE_DISTANCE_M)
        _exk = ("forest_free", "exponential")
        _spread = ""
        if _exk in fits and _exk in decay_funcs:
            _rex = delta_at_distance(fits[_exk], decay_funcs[_exk],
                                     COASTAL_REFERENCE_DISTANCE_M)
            _spread = (f" Exponential form gives {_rex['value']:+.2f} at the "
                       f"same distance, a spread of "
                       f"{abs(_rex['value'] - _ref['value']):.2f} mm/yr against "
                       f"{abs(fits[_exk]['popt'][0] - ff['popt'][0]):.2f} at "
                       f"d=0 — which is why the headline is quoted here.")
        _se = (f"SE={_ref['se']:.2f}, 95% CI [{_ref['ci_lo']:.1f}, "
               f"{_ref['ci_hi']:.1f}], " if _ref["se"] is not None else "")
        rows.append({"Parameter": "Headline_coastal_rate_at_ref",
                      "Well": "", "Era": _era,
                      "Value": _ref["value"],
                      "Unit": "mm/yr",
                      "Note": (f"HEADLINE coast-edge trend, evaluated at "
                               f"{COASTAL_REFERENCE_DISTANCE_M:.0f} m from the "
                               f"eroding shoreline. Forest-free linear-capped, "
                               f"n_wells={ff['n_wells']}, {_se}"
                               f"well-basis SE and CI in delta_ref_well_basis_se_mm_yr / _ci_lo / _ci_hi (D-147: the quoted uncertainty); "
                               f"delta-method SE over the full parameter "
                               f"covariance.{_spread}")})
        rows.append({"Parameter": "Headline_reference_distance",
                      "Well": "", "Era": _era,
                      "Value": float(COASTAL_REFERENCE_DISTANCE_M),
                      "Unit": "m",
                      "Note": ("config.COASTAL_REFERENCE_DISTANCE_M — the "
                               "nearest round distance inside the observed "
                               "range, so the headline is interpolated. Script "
                               "25 warns if a well-set change ever leaves it "
                               "outside the data")})

    rows.append({"Parameter": "Headline_fit_delta_0",
                  "Well": "", "Era": _era,
                  "Value": round(float(ff["popt"][0]), 2),
                  "Unit": "mm/yr",
                  "Note": (f"Fitted decay AMPLITUDE at d=0, not the headline "
                            f"(D-047): no well sits at the shoreline, so this "
                            f"is an extrapolation beyond the network and is "
                            f"the one distance at which the two decay forms "
                            f"disagree materially. Quote "
                            f"Headline_coastal_rate_at_ref instead. Forest-free "
                            f"linear-capped, n_wells={ff['n_wells']}, "
                            f"SE={ff['perr'][0]:.2f}, "
                            f"95% CI [{ff['ci'][0, 0]:.1f}, "
                            f"{ff['ci'][0, 1]:.1f}]. Forest-free = not under "
                            f"canopy on the in_forest LAND-COVER flag (D-046); "
                            f"before v1.10.0 it meant not in cluster C4/C5, "
                            f"which dropped three open-ground wells including "
                            f"ceh3 at 176 m")})
    rows.append({"Parameter": "Headline_fit_L",
                  "Well": "", "Era": _era,
                  "Value": round(float(ff["popt"][1]), 0),
                  "Unit": "m",
                  "Note": (f"Forest-free linear-capped, "
                            f"SE={ff['perr'][1]:.0f}")})
    rows.append({"Parameter": "Headline_fit_c",
                  "Well": "", "Era": _era,
                  "Value": round(float(ff["popt"][2]), 2),
                  "Unit": "mm/yr",
                  "Note": (f"Forest-free linear-capped far-field asymptote, "
                            f"SE={ff['perr'][2]:.2f}. NOT a climate background "
                            f"and not quoted as a rate: with the well set held "
                            f"fixed it moves across the range in "
                            f"25_12_window_sweep.csv as the fit window start "
                            f"moves, so it reports the slope of whatever "
                            f"excursion its window spans")})
    # AIC comparison
    fe = fits[("forest_free", "exponential")]
    rows.append({"Parameter": "Headline_DeltaAIC_lincap_vs_exp",
                  "Well": "", "Era": _era,
                  "Value": round(fe["aic"] - ff["aic"], 1),
                  "Unit": "",
                  "Note": (f"exp − lin-cap; positive favours lin-cap, negative "
                            f"favours the exponential. Currently "
                            f"{fe['aic'] - ff['aic']:+.1f}, i.e. AIC favours "
                            f"the "
                            f"{'exponential' if fe['aic'] < ff['aic'] else 'linear-capped'}"
                            f" form. The linear-capped form is the headline "
                            f"form on the AIC margin and the Dupuit-Forchheimer "
                            f"strip-aquifer interpretation (the far-field sign "
                            f"ground was dropped on the 2010 window, Martin "
                            f"2026-12-03: 'AIC alone carries it'). Documents asserting "
                            f"the forms are near-indistinguishable at "
                            f"delta-AIC 0.1 are stale (D-047)")})
    # Canopy-controlled full-network fit.  Reported beside the headline so the
    # two ways of handling the forest — drop the wells, or measure the canopy
    # drift and keep them — can be compared directly.
    can = fits.get(("full_canopy", "linear_capped"))
    if can is not None:
        rows.append({"Parameter": "Canopy_controlled_delta_0",
                      "Well": "", "Era": _era,
                      "Value": float(can["popt"][0]),   # unrounded, D-035
                      "Unit": "mm/yr",
                      "Note": (f"Full network, linear-capped, canopy x time "
                                f"controlled on the in_forest LAND-COVER flag "
                                f"(Script 01), n_wells={can['n_wells']}, "
                                f"SE={can['perr'][0]:.2f}. Compare the "
                                f"forest-free headline, which drops the "
                                f"forested wells instead of measuring them")})
        rows.append({"Parameter": "Canopy_extra_drift",
                      "Well": "", "Era": _era,
                      "Value": float(can["beta_forest_mm_yr"]),  # unrounded, D-035
                      "Unit": "mm/yr",
                      "Note": (f"Absorbed canopy x time coefficient: extra fall "
                                f"under pine net of distance to the coast. "
                                f"Negative = the table falls faster under "
                                f"canopy. Well-clustered SE="
                                f"{can['beta_forest_se_mm_yr']:.2f}, "
                                f"t={can['beta_forest_mm_yr'] / can['beta_forest_se_mm_yr']:+.2f}, "
                                f"conditional on the fitted decay parameters. "
                                f"Land cover, not cluster membership — the two "
                                f"disagree at six wells")})
    # C5 attribution (D-348: key C5 = group 5, C3f)
    c5 = partition[partition["cluster_id"] == 5]
    if not c5.empty:
        r = c5.iloc[0]
        rows.append({"Parameter": "C5_gradient_pct_of_basis",
                      "Well": "", "Era": _era,
                      "Value": float(r["coastal_gradient_pct_of_basis"]),
                      "Unit": "%",
                      "Note": (f"basis = {r['decomposition_basis']} "
                                f"{r[DECOMPOSITION_BASIS_COLUMN]:+.1f} mm/yr; "
                                f"coastal gradient "
                                f"{r['coastal_gradient_mm_yr']:+.1f}, "
                                f"climate (CWB) {r['climate_cwb_mm_yr']:+.1f}, "
                                f"far-field offset "
                                f"{r['far_field_offset_mm_yr']:+.1f} "
                                f"(offset and CWB trend not separately "
                                f"identified), unexplained "
                                f"{r['unexplained_mm_yr']:+.1f}")})
        # T-91: the two raw observed C5 rates the Methods Supplement quotes
        # directly (current decomposition basis, and the per-well mean given
        # alongside it as a second, non-basis reading). Unrounded (D-035).
        rows.append({"Parameter": "C5_observed_balanced_annual_mean",
                      "Well": "C5", "Era": _era,
                      "Value": float(r["observed_balanced_annual_mean_mm_yr"]),
                      "Unit": "mm/yr",
                      "Note": ("C5 = C3f (Western Dune, forest; D-348) observed_balanced_annual_"
                               "mean_mm_yr — the current decomposition basis "
                               "(25_03_cluster_partition.csv). Superseded a "
                               "pre-D-196 basis of about -16.15 mm/yr under "
                               "the earlier k=5 partition; do not cite the "
                               "old figure.")})
        rows.append({"Parameter": "C5_observed_per_well_mean",
                      "Well": "C5", "Era": _era,
                      "Value": float(r["observed_per_well_mean_mm_yr"]),
                      "Unit": "mm/yr",
                      "Note": ("C5 = C3f (Western Dune, forest; D-348) observed_per_well_mean_"
                               "mm_yr, retained as a context column beside "
                               "the balanced-annual basis and the "
                               "Script-14 centroid rate (not the "
                               "decomposition basis itself).")})

    # Forest-free exponential far-field asymptote c (D-035, unrounded).
    # Headline_fit_c above is the linear-capped form's c; the exponential
    # form's c is quoted beside it wherever both are compared and had no
    # named row of its own.
    _ff_exp_key = ("forest_free", "exponential")
    if _ff_exp_key in fits:
        _fe_c = fits[_ff_exp_key]
        rows.append({"Parameter": "ForestFree_exponential_c",
                      "Well": "", "Era": _era,
                      "Value": float(_fe_c["popt"][2]),
                      "Unit": "mm/yr",
                      "Note": (f"Forest-free EXPONENTIAL far-field asymptote "
                               f"(compare Headline_fit_c, the linear-capped "
                               f"form's c), SE={_fe_c['perr'][2]:.2f}. Same "
                               f"non-quotable-as-a-rate caveat as "
                               f"Headline_fit_c.")})
        rows.append({"Parameter": "ForestFree_d0_disagreement_lincap_vs_exp",
                      "Well": "", "Era": _era,
                      "Value": abs(float(ff["popt"][0]) - float(_fe_c["popt"][0])),
                      "Unit": "mm/yr",
                      "Note": ("Absolute difference between the two decay "
                               "forms' delta_0 (d=0 amplitude) on the "
                               "forest-free panel — the distance at which "
                               "linear-capped and exponential disagree "
                               "materially (25_01_panel_fit_parameters.csv).")})
        # 1.32.0 (T-96): the same disagreement at the reference distance, the
        # small spread report9 §4.10.2 sets against the d=0 one.
        if _ffk in decay_funcs and _ff_exp_key in decay_funcs:
            _ref_lc = delta_at_distance(ff, decay_funcs[_ffk],
                                        COASTAL_REFERENCE_DISTANCE_M)["value"]
            _ref_ex = delta_at_distance(_fe_c, decay_funcs[_ff_exp_key],
                                        COASTAL_REFERENCE_DISTANCE_M)["value"]
            rows.append({"Parameter": "ForestFree_ref_disagreement_lincap_vs_exp",
                         "Well": "", "Era": _era,
                         "Value": abs(float(_ref_lc) - float(_ref_ex)),
                         "Unit": "mm/yr",
                         "Note": (f"Absolute difference between the two decay "
                                  f"forms' rate at the "
                                  f"{COASTAL_REFERENCE_DISTANCE_M:.0f} m "
                                  f"reference distance on the forest-free panel "
                                  f"(delta_ref_mm_yr in "
                                  f"25_01_panel_fit_parameters.csv); the "
                                  f"counterpart of "
                                  f"ForestFree_d0_disagreement_lincap_vs_exp.")})
        # 1.55.0 (changelog 2026-12-19h): the two reference-distance contrasts the Methods
        # Supplement states in words (spring refit vs all-season; C3-only vs forest-free),
        # typed there until now. Martin, 2026-12-19: "Make every number a traceable field."
        for _pname, _ka, _kb, _what in (
                ("ForestFree_ref_mam_minus_allseason_lincap",
                 ("forest_free_mam", "linear_capped"), _ffk,
                 "the Mar-May-only forest-free linear-capped refit minus the all-season fit"),
                ("C3only_minus_ForestFree_ref_lincap",
                 ("c3_only", "linear_capped_cfix"), _ffk,
                 "the C3-only linear-capped (c fixed) fit minus the forest-free linear-capped fit")):
            if (_ka in fits and _kb in fits and _ka in decay_funcs
                    and _kb in decay_funcs):
                _va = delta_at_distance(fits[_ka], decay_funcs[_ka],
                                        COASTAL_REFERENCE_DISTANCE_M)["value"]
                _vb = delta_at_distance(fits[_kb], decay_funcs[_kb],
                                        COASTAL_REFERENCE_DISTANCE_M)["value"]
                rows.append({"Parameter": _pname, "Well": "", "Era": _era,
                             "Value": abs(float(_va) - float(_vb)), "Unit": "mm/yr",
                             "Note": (f"Absolute difference in the rate at the "
                                      f"{COASTAL_REFERENCE_DISTANCE_M:.0f} m reference "
                                      f"distance: {_what} (delta_ref_mm_yr in "
                                      f"25_01_panel_fit_parameters.csv).")})
        _d0e, _Le, _ce =(float(_fe_c["popt"][0]), float(_fe_c["popt"][1]),
                          float(_fe_c["popt"][2]))
        if _d0e < 0 < _ce:
            _x0 = -_Le * np.log(-_ce / _d0e)
            rows.append({"Parameter": "ForestFree_exponential_zero_crossing",
                          "Well": "", "Era": _era,
                          "Value": _x0,
                          "Unit": "m",
                          "Note": ("Distance at which the forest-free "
                                   "exponential fit (delta_0*exp(-x/L)+c) "
                                   "crosses zero, predicting the inland "
                                   "water table to shallow beyond this "
                                   "point. Solved from the committed "
                                   "delta_0, L, c in "
                                   "25_01_panel_fit_parameters.csv.")})

    # ΔAIC (exp − lin-cap) on the full-network and C3-only specs, alongside
    # the existing forest-free row (Headline_DeltaAIC_lincap_vs_exp) — the
    # Methods Supplement quotes all three together.
    for _spec, _lc_key, _exp_key, _label in (
            ("full", ("full", "linear_capped"), ("full", "exponential"),
             "full network"),
            ("c3_only", ("c3_only", "linear_capped_cfix"),
             ("c3_only", "exponential_cfix"), "C3-only")):
        if _lc_key in fits and _exp_key in fits:
            _delta = fits[_exp_key]["aic"] - fits[_lc_key]["aic"]
            rows.append({"Parameter": f"DeltaAIC_lincap_vs_exp_{_spec}",
                          "Well": "", "Era": _era,
                          "Value": float(_delta),
                          "Unit": "",
                          "Note": (f"exp − lin-cap AIC on the {_label} spec "
                                   f"(compare Headline_DeltaAIC_lincap_vs_exp, "
                                   f"the forest-free spec); positive favours "
                                   f"lin-cap, negative favours exponential.")})

    # Fit-window sensitivity sweep (25_12): how loosely the fitted far-field
    # constant c tracks the OBSERVED far-field trend across refit windows,
    # and the observed trend at the full (widest) window.
    if window_sweep_df is not None and not window_sweep_df.empty:
        _sw = window_sweep_df[(window_sweep_df["spec"] == "forest_free")
                              & (window_sweep_df["usable"])]
        if len(_sw) >= 2:
            _r = float(np.corrcoef(_sw["c_mm_yr"],
                                   _sw["far_field_observed_mm_yr"])[0, 1])
            _bias = float((_sw["c_mm_yr"] - _sw["far_field_observed_mm_yr"]).mean())
            rows.append({"Parameter": "WindowSweep_c_vs_farfield_observed_r",
                          "Well": "", "Era": "",
                          "Value": _r, "Unit": "",
                          "Note": (f"Pearson r between the fitted far-field "
                                   f"constant c and the observed far-field "
                                   f"trend, across {len(_sw)} usable "
                                   f"forest-free windows in "
                                   f"25_12_window_sweep.csv.")})
            rpt_note_bias = (f"Mean of (c - observed far-field trend) across "
                             f"the same {len(_sw)} windows: c is biased high "
                             f"relative to the observation it is meant to "
                             f"track.")
            rows.append({"Parameter": "WindowSweep_c_vs_farfield_observed_bias",
                          "Well": "", "Era": "",
                          "Value": _bias, "Unit": "mm/yr",
                          "Note": rpt_note_bias})
        # 1.37.0 (emit-first, report9 §4.10.3): the sweep's well set and the reach's step.
        _ff = window_sweep_df[window_sweep_df["spec"] == "forest_free"].sort_values("window_start")
        if not _ff.empty:
            rows.append({"Parameter": "window_sweep_n_wells_first", "Well": "",
                          "Era": str(_ff["window_start"].iloc[0]),
                          "Value": int(_ff["n_wells"].iloc[0]), "Unit": "wells",
                          "Note": ("Wells in the forest-free window-sweep panel at the first "
                                   "(earliest-start) window of 25_12_window_sweep.csv.")})
            rows.append({"Parameter": "window_sweep_n_wells_min", "Well": "",
                          "Era": str(_ff.loc[_ff["n_wells"].idxmin(), "window_start"]),
                          "Value": int(_ff["n_wells"].min()), "Unit": "wells",
                          "Note": ("Fewest wells in any forest-free window of 25_12; Era is the "
                                   "first window start with that count.")})
        _swo = _sw.sort_values("window_start").reset_index(drop=True)
        if len(_swo) >= 2:
            _i_step = int(_swo["L_m"].diff().idxmin())
            rows.append({"Parameter": "window_sweep_L_median_after_2007_08", "Well": "",
                          "Era": f"window start after {_swo['window_start'].iloc[_i_step - 1]}",
                          "Value": float(_swo["L_m"].iloc[_i_step:].median()), "Unit": "m",
                          "Note": ("Typical reach after the step: median L_m over usable forest-free "
                                   "windows from the largest window-to-window fall in L onward; Era "
                                   "names the last start before the fall.")})
        if not _sw.empty:
            _wide = _sw.loc[_sw["window_years"].idxmax()]
            rows.append({"Parameter": "WindowSweep_farfield_observed_full_window",
                          "Well": f"{int(_wide['n_far_field_wells'])} wells beyond "
                                  f"the far-field distance threshold",
                          "Era": f"{_wide['window_start']} to {_wide['window_end']}",
                          "Value": float(_wide["far_field_observed_mm_yr"]),
                          "Unit": "mm/yr",
                          "Note": ("Observed far-field trend at the full "
                                   "(widest) forest-free window in "
                                   "25_12_window_sweep.csv.")})
    # BACI corroboration — one row per control tier x impact zone.  Every
    # tier is emitted, not just the Forest headline: a tier whose distance
    # contrast cannot carry the test and a tier selected to carry it are both
    # part of what the corroboration says, and reporting one without the
    # others is what made the Climate row read as a failed test rather than an
    # underpowered one.  The contrast is carried in the note so no verdict is
    # quoted without it.
    for r in baci_corr.itertuples():
        # 1.32.0 (T-96): the distance contrast as a row of its own, not only
        # inside the z row's note (report10 §5.5 quotes it).
        rows.append({"Parameter": (f"BACI_corroboration_{r.control_tier}_"
                                    f"{r.impact_zone}_distance_contrast"),
                      "Well": "", "Era": "BACI window",
                      "Value": float(r.d_control_m - r.d_target_m),
                      "Unit": "m",
                      "Note": (f"d_control_m minus d_target_m in "
                               f"25_04_baci_corroboration.csv: mean distance "
                               f"to the shore of the {r.control_tier} control "
                               f"({r.d_control_m:.0f} m) less the "
                               f"{r.impact_zone} zone ({r.d_target_m:.0f} m).")})
        if not np.isfinite(pd.to_numeric(r.z_test_baci_vs_model,
                                          errors="coerce")):
            continue
        rows.append({"Parameter": (f"BACI_corroboration_{r.control_tier}_"
                                    f"{r.impact_zone}_z"),
                      "Well": "", "Era": "BACI window",
                      "Value": float(r.z_test_baci_vs_model),
                      "Unit": "z",
                      "Note": (f"BACI absorbs {r.baci_absorbs_mm_yr:+.1f} "
                                f"mm/yr, model predicts "
                                f"{r.model_predicts_mm_yr:+.1f} mm/yr; "
                                f"consistent={r.consistent}; distance "
                                f"contrast {r.d_control_m - r.d_target_m:+.0f} "
                                f"m (target {r.d_target_m:.0f} m, control "
                                f"{r.d_control_m:.0f} m)")})
    # §5.7.5 Check 2 (raw): MSL5 raw change vs summer-min slope correlation
    rows.extend(_check2_correlation_rows(per_well))

    # Climate-covariate specification range (25_15, W136). Registered here so
    # the band the documents quote has a named parameter to trace to, rather
    # than the reader having to know which two rows of a sensitivity table to
    # read and in which direction.
    if cov_range is not None and not cov_range.empty:
        _n_cov = int((cov_range["role"] != "range").sum())
        for _end in ("min", "max"):
            _sel = cov_range[cov_range["covariate"]
                             == f"specification_range_{_end}"]
            if _sel.empty:
                continue
            _r = _sel.iloc[0]
            for _param, _col, _unit in (
                    ("coastal_spec_range_delta0", "delta_0_mm_yr", "mm/yr"),
                    ("coastal_spec_range_L", "L_m", "m")):
                rows.append({
                    "Parameter": f"{_param}_{_end}",
                    "Well": "", "Era": "",
                    "Value": float(_r[_col]),
                    "Unit": _unit,
                    "Note": (f"{_end} of the fitted value across {_n_cov} "
                             f"climate covariates (a water balance with a "
                             f"running total, {_n_cov - 2} fading memories "
                             f"(one of them published) and the SSM recursion), "
                             f"forest-free linear-capped "
                             f"specification. NOT an uncertainty on the "
                             f"published fit and not a confidence interval: "
                             f"it is how far the parameter moves when the "
                             f"climate covariate is chosen differently. "
                             f"Source {paths.OUT_25_COVARIATE_SPEC_RANGE.name}; "
                             f"{_r['basis']}.")})
    # 1.36.0: the exponential form's well-basis SEs, the same delete-one jackknife.
    if loo_exp is not None and len(loo_exp):
        _le = loo_summary(loo_exp, COASTAL_REFERENCE_DISTANCE_M)
        _eb = (f"forest-free EXPONENTIAL fit refitted once per well with that well withheld, "
               f"{_le['delta0_loo_n_wells']} wells, same starting values, bounds and covariate as "
               f"the ff_exp fit; sqrt((n-1)/n * sum((x_i - mean)^2)) over the refits (D-147). "
               f"The refits are not written to a file; 25_16 holds the linear-capped ones.")
        for _k, _src, _u, _what in (
                ("exp_loo_n_wells", "delta0_loo_n_wells", "wells", "wells refitted"),
                ("exp_delta0_well_basis_se_mm_yr", "delta0_well_basis_se_mm_yr", "mm/yr", "well-basis SE of the exponential delta_0"),
                ("exp_L_well_basis_se_m", "L_well_basis_se_m", "m", "well-basis SE of the exponential decay length L"),
                ("exp_c_far_well_basis_se_mm_yr", "c_far_well_basis_se_mm_yr", "mm/yr", "well-basis SE of the exponential far-field asymptote c")):
            rows.append({"Parameter": _k, "Well": "", "Era": "", "Value": _le[_src], "Unit": _u,
                         "Note": f"{_what}: {_eb}"})
    # Leave-one-out leverage of delta_0 (D-046). Each key names its source file
    # and basis so the documents can quote it and cite_check can hold it.
    if loo is not None and len(loo):
        _ls = loo_summary(loo, COASTAL_REFERENCE_DISTANCE_M)
        _base = (f"Source {paths.OUT_25_DELTA0_LOO.name}: the forest-free linear-capped "
                 f"headline fit refitted once per well with that well withheld, "
                 f"{_ls['delta0_loo_n_wells']} wells, same starting values, bounds and "
                 f"covariate as the headline. ")
        _units = {"delta0_loo_n_wells": "wells", "delta0_loo_max_well": "well",
                  "delta0_loo_max_well_dist_m": "m", "delta0_loo_max_shift_mm_yr": "mm/yr",
                  "delta0_loo_second_well": "well", "delta0_loo_second_shift_mm_yr": "mm/yr",
                  "delta0_well_basis_se_mm_yr": "mm/yr", "delta0_well_basis_ci_lo_mm_yr": "mm/yr",
                  "delta0_well_basis_ci_hi_mm_yr": "mm/yr", "delta_ref_well_basis_se_mm_yr": "mm/yr",
                  "delta_ref_well_basis_ci_lo_mm_yr": "mm/yr", "delta_ref_well_basis_ci_hi_mm_yr": "mm/yr",
                  "L_well_basis_se_m": "m", "L_well_basis_ci_lo_m": "m", "L_well_basis_ci_hi_m": "m",
                  "c_far_well_basis_se_mm_yr": "mm/yr", "c_far_well_basis_ci_lo_mm_yr": "mm/yr",
                  "c_far_well_basis_ci_hi_mm_yr": "mm/yr",
                  "delta0_loo_range_mm_yr": "mm/yr",
                  "delta_ref_loo_max_shift_mm_yr": "mm/yr", "delta_ref_loo_max_shift_well": "well"}
        _notes = {
            "delta0_loo_max_shift_mm_yr": "delta_0 with the highest-leverage well withheld minus the headline delta_0: the single-well shift D-046 requires to be stated wherever delta_0 is quoted.",
            "delta0_loo_second_shift_mm_yr": "the runner-up single-well shift, so the leader can be stated as a multiple of the next.",
            "delta0_well_basis_se_mm_yr": "sqrt((n-1)/n * sum((delta_0_i - mean)^2)) over the delete-one refits: the standard error on delta_0 with the WELL as the unit of independence. THIS is the uncertainty the documents quote (D-147); the fitted SE in 25_01 treats the monthly rows as independent and is the model's nominal precision, not quoted as an uncertainty.",
            "delta_ref_well_basis_se_mm_yr": "the same delete-one standard error for the headline rate at the reference distance; the quoted uncertainty on the headline (D-147).",
            "L_well_basis_se_m": "the same delete-one standard error for the inland reach L_cg (D-147).",
            "c_far_well_basis_se_mm_yr": "the same delete-one standard error for the far-field asymptote c_far (D-147); the c_se in 25_01 is its nominal precision and is not quoted.",
            "c_far_well_basis_ci_lo_mm_yr": "headline c_far minus 1.96 well-basis SE.", "c_far_well_basis_ci_hi_mm_yr": "headline c_far plus 1.96 well-basis SE.",
            "delta0_well_basis_ci_lo_mm_yr": "headline delta_0 minus 1.96 well-basis SE.", "delta0_well_basis_ci_hi_mm_yr": "headline delta_0 plus 1.96 well-basis SE.",
            "delta_ref_well_basis_ci_lo_mm_yr": "headline reference-distance rate minus 1.96 well-basis SE.", "delta_ref_well_basis_ci_hi_mm_yr": "headline reference-distance rate plus 1.96 well-basis SE.",
            "L_well_basis_ci_lo_m": "headline L_cg minus 1.96 well-basis SE.", "L_well_basis_ci_hi_m": "headline L_cg plus 1.96 well-basis SE.",
            "delta0_loo_range_mm_yr": "max minus min of the LOO delta_0 estimates.",
            "delta_ref_loo_max_shift_mm_yr": f"largest single-well shift in the rate at the {_ls['d_ref_m']:.0f} m reference distance (the quoted headline), delta-method value from each refit.",
        }
        for _k, _v in _ls.items():
            if _k == "d_ref_m":
                continue
            rows.append({"Parameter": _k, "Well": "", "Era": "",
                         "Value": _v, "Unit": _units.get(_k, ""),
                         "Note": _base + _notes.get(_k, "")})
        # 1.32.0 (T-96): the leader as a multiple of the runner-up (report9
        # §4.10.2), for delta_0 only: the ranking in the LOO table is by the
        # delta_0 shift, and the reference-distance shifts rank differently.
        _second = abs(float(_ls["delta0_loo_second_shift_mm_yr"]))
        if _second > 0:
            rows.append({"Parameter": "delta0_loo_max_to_second_ratio",
                         "Well": "", "Era": "",
                         "Value": abs(float(_ls["delta0_loo_max_shift_mm_yr"])) / _second,
                         "Unit": "ratio",
                         "Note": _base + ("|delta0_loo_max_shift_mm_yr| / "
                                          "|delta0_loo_second_shift_mm_yr|: the "
                                          "highest-leverage well's delta_0 shift as "
                                          "a multiple of the next-largest. Applies "
                                          "to delta_0, not to the reference-distance "
                                          "rate.")})
    return pd.DataFrame(rows)


def t91_rolling_and_open_dune_rows(rolling: pd.DataFrame,
                                   partition: pd.DataFrame) -> list[dict]:
    """T-91 report-number rows, in build_report_numbers' schema.

    (a) The 25_13 fixed-length rolling-window sweep, per specification and
    window length, over the USABLE windows only (the same subset the 25_13
    figure summarises per panel): mean and SD (pandas default, ddof=1) of the
    far-field constant c, the number of windows, and corr(c, climate term).
    report9 §4.10.3 quotes the SD at the shortest and longest lengths and the
    mean at the longest.

    (b) The open-dune decomposition report10 §5.8.2 quotes: for each cluster
    NOT in FOREST_CIDS, the balanced observed decline (DECOMPOSITION_BASIS_COLUMN)
    less the modelled coastal gradient, from the summer partition passed in
    (the report basis), with its well count; then the unweighted mean across
    those clusters and the max-min spread.
    """
    rows: list[dict] = []
    if rolling is not None and not rolling.empty:
        use = rolling[rolling["usable"]]
        for (spec, years), g in use.groupby(["spec", "window_years"]):
            era = f"{years:g}-year windows"
            base = (f"25_13 rolling-window sweep, spec {spec}, window length "
                    f"{years:g} yr, usable windows only (n={len(g)}); ")
            rows.append({"Parameter": "RollingWindow_c_mean", "Well": spec,
                         "Era": era, "Value": float(g["c_mm_yr"].mean()),
                         "Unit": "mm/yr",
                         "Note": base + "mean of the fitted far-field constant c."})
            rows.append({"Parameter": "RollingWindow_c_sd", "Well": spec,
                         "Era": era, "Value": float(g["c_mm_yr"].std()),
                         "Unit": "mm/yr",
                         "Note": base + "SD (ddof=1) of c across window positions."})
            rows.append({"Parameter": "RollingWindow_n_windows", "Well": spec,
                         "Era": era, "Value": int(len(g)), "Unit": "windows",
                         "Note": base + "number of usable windows."})
            if len(g) > 1:
                rows.append({"Parameter": "RollingWindow_corr_c_climate",
                             "Well": spec, "Era": era,
                             "Value": float(np.corrcoef(
                                 g["c_mm_yr"], g["climate_term_mm_yr"])[0, 1]),
                             "Unit": "r",
                             "Note": base + "Pearson r between c and the CWB "
                                            "climate term over the same windows."})
    if partition is not None and not partition.empty:
        od = partition[~partition["cluster_id"].isin(FOREST_CIDS)].copy()
        if not od.empty:
            od["less_coastal_mm_yr"] = (od[DECOMPOSITION_BASIS_COLUMN]
                           - od["coastal_gradient_mm_yr"])
            for r in od.itertuples():
                rows.append({"Parameter": "OpenDune_balanced_less_coastal",
                             "Well": r.cluster_label, "Era": "",
                             "Value": float(r.less_coastal_mm_yr), "Unit": "mm/yr",
                             "Note": f"{DECOMPOSITION_BASIS_COLUMN} minus "
                                     "coastal_gradient_mm_yr, summer-minimum "
                                     "partition (25_03)."})
                rows.append({"Parameter": "OpenDune_n_wells",
                             "Well": r.cluster_label, "Era": "",
                             "Value": int(r.n_wells), "Unit": "wells",
                             "Note": "wells in the cluster's summer-minimum "
                                     "decomposition (25_03)."})
            _lab = ", ".join(od["cluster_label"].astype(str))
            rows.append({"Parameter": "OpenDune_balanced_less_coastal_mean",
                         "Well": "", "Era": "",
                         "Value": float(od["less_coastal_mm_yr"].mean()), "Unit": "mm/yr",
                         "Note": "unweighted mean across the clusters outside "
                                 f"FOREST_CIDS ({_lab}) of the balanced observed "
                                 "decline less the modelled coastal gradient."})
            rows.append({"Parameter": "OpenDune_balanced_less_coastal_spread",
                         "Well": "", "Era": "",
                         "Value": float(od["less_coastal_mm_yr"].max() - od["less_coastal_mm_yr"].min()),
                         "Unit": "mm/yr",
                         "Note": f"max minus min of the same quantity ({_lab})."})
    return rows


def correction_dispersion_rows(corr_diag: pd.DataFrame, _era: str = "") -> list[dict]:
    """T-96 report-number rows, in build_report_numbers' schema: per donor fit
    in the 25_14 correction diagnostic, the share of the variance in per-well
    trend that the distance profile accounts for (r2_distance, as a percentage)
    and the SD of the per-well departures from it (resid_sd_mm_yr). report10
    §5.7.7 quotes both for the forest-free headline donor. The two are constant
    across a donor's tier rows, so the first row of each donor is read.
    """
    rows: list[dict] = []
    if corr_diag is None or corr_diag.empty:
        return rows
    for fit_label, g in corr_diag.groupby("fit_label", sort=False):
        r0 = g.iloc[0]
        base = (f"25_14 correction diagnostic, metric {r0['metric']}, donor fit "
                f"{fit_label}, {int(r0['n_slopes_used'])} per-well slopes; ")
        rows.append({"Parameter": "CorrectionDiag_r2_distance_pct",
                     "Well": fit_label, "Era": _era,
                     "Value": 100.0 * float(r0["r2_distance"]), "Unit": "%",
                     "Note": base + "share of the variance in per-well trend "
                                    "accounted for by the distance profile "
                                    "(r2_distance x 100)."})
        rows.append({"Parameter": "CorrectionDiag_resid_sd",
                     "Well": fit_label, "Era": _era,
                     "Value": float(r0["resid_sd_mm_yr"]), "Unit": "mm/yr",
                     "Note": base + "SD (ddof=1) of per-well trend about the "
                                    "fitted profile (resid_sd_mm_yr)."})
    return rows


# ── Paper C: distance bands, the 2011 split and the breach tests (1.40.0) ────
# Martin, 2026-11-25: Paper C drops clusters and splits the decline by DISTANCE
# FROM THE SHORE. Everything below is additive: no published fit is refitted
# with a different well set, and 25_01 / 25_03 are untouched.
#
# The well set. The bands use Script 25's full panel (load_panel) with ONE
# change: the two clearfell COASTAL controls, CEH17 and CEH19, come back in.
# They were dropped as BACI clearfell-zone wells, but they are coastal-forest
# controls that were not felled; the EDGE wells CEH16 and CEH31 carry the
# felling step and stay out. The change is made only for the bands, through
# load_panel(clearfell_zone=BAND_CLEARFELL_ZONE): applied to the whole panel it
# would move the full-network fit, the canopy-controlled fit, 25_02 and the
# cluster partition (all of which read long_full), which are published. The
# forest-free headline would NOT move either way — CEH17 and CEH19 are under
# canopy (in_forest = 1) and the forest-free specification drops them on land
# cover — and main() asserts that, so the claim cannot go stale.
BAND_CLEARFELL_ZONE = sorted(set(CLEARFELL_ZONE) - set(COASTAL_CONTROL_WELLS))
DISTANCE_BANDS_M = [(0.0, 300.0), (300.0, 600.0), (600.0, 900.0),
                    (900.0, 1300.0), (1300.0, np.inf)]
# A fixed well set per band: wells read in at least this many of the panel's
# hydrological years (21, 2005-2025), so the band mean is not moved by wells
# entering and leaving it.
BAND_FIXED_MIN_YEARS = 19

# The before/after-2011 test. A split year S puts the hydrological years up to
# and including S in BEFORE (monthly fit window panel start .. S-12) and those
# from S+1 in AFTER (S+1-01 .. panel end): the windows do not overlap, so the
# two fits are independent, and the 2011 summer minimum — the last of the steep
# fall in the raw band series — sits in BEFORE only. S = 2011 is the headline;
# 2010 and 2012 are its sensitivity.
SPLIT_YEARS = (2010, 2011, 2012)
SPLIT_HEADLINE_YEAR = 2011
SPLIT_NEAR_MAX_M = 600.0     # raw contrast: mean of wells within 600 m ...
SPLIT_FAR_MIN_M = 1300.0     # ... less the mean of wells beyond 1300 m
# The model contrast δ(150 m) − δ(1300 m) is the coastal differential the fit
# implies between the reference distance and the far band. It is identified
# inside the panel's distance range even when L runs past it (where δ₀, L and c
# separately are not), so it is the quantity set against the retreat.
SPLIT_CONTRAST_FAR_M = 1300.0

# Breach tests (Martin 2026-11-25: the pre-2011 fall as the breach of a
# low-permeability layer at the coast — a STEP that settles, not a trend).
STEP_COASTAL_MAX_M = 900.0       # wells tested as coastal: within 900 m
STEP_INLAND_MIN_M = 1300.0       # controls: beyond 1300 m
STEP_MIN_SEGMENT_MONTHS = 24     # observed months each side of a candidate step
STEP_MIN_OBS = 96                # observed months for a well to be tested
STEP_DELTA_IC = 2.0              # AIC and BIC must both favour the step by this
# 1.41.0: the second step (Martin 2026-11-25: do the 2009-step wells, nearest the
# shore clearance and the sand movement, drop again in Oct 2014 - Apr 2015?). The
# clearance itself is dated only to May 2012 - March 2017 (aerial imagery, Martin
# 2026-11-25); the window below is the question as asked, not the clearance date.
# The window is Oct 2014 - Apr 2015 as Martin asked it: the Landsat bracket of the
# shore clearance (GEO_PROVENANCE, 2026-10-03) and the window in which Script 50's
# E8f first found the near wells' steps. It is NOT config.E8F_STEP_WINDOW, which
# Script 50d 1.1.0 widened the same day to 2012-06..2017-03 (the aerial-imagery
# bracket) so that E8f estimates the date; this test asks about one window.
STEP2_WINDOW = ("2014-10-01", "2015-04-01")
STEP_FIRST_GROUPS = {"2009": ("2009-01-01", "2009-12-31"),       # 25_21 best-step date
                     "2014-15": ("2014-01-01", "2015-06-30")}     # ranges that label a group
STEP2_HAC_LAGS = 12              # Newey-West lags (months) for the second step's SE


# Open-dune sensitivity (Martin 2026-11-25: "a dune only transect beyond the
# influence of the forest and rock ridge"). Open ground by the land-cover flag
# the headline uses (in_forest = 0); the bedrock-ridge well(s) of
# COASTAL_GRADIENT_EXCLUDED_WELLS kept out (load_panel already does; the
# project holds NO bedrock-ridge polygon — Script 07's ridge mask is a DEM
# threshold on dune ridges and sea_ridge.kml is nearshore seabed, so neither is
# the rock ridge); and wells within the plantation drawdown reach of the
# forest_boundary.geojson edge dropped. That reach is Script 20's fitted
# e-folding length drawdown_lambda (20_report_numbers.csv), not a config
# constant: none is defined there. A band left with fewer than
# OPEN_DUNE_MIN_WELLS wells on a basis is reported as not computed.
OPEN_DUNE_MIN_WELLS = 3
# 1.41.0 (Martin 2026-11-25: "We do have a ridge outline - it's the 20 m
# contour. Use 200 m from the 20 m contour"). The ridge is the largest connected
# region of the LiDAR DTM at or above RIDGE_CONTOUR_M; open dune excludes every
# well inside it or within RIDGE_BUFFER_M of its edge.
RIDGE_CONTOUR_M = 20.0
RIDGE_BUFFER_M = 200.0


def ridge_distances(wells: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Distance of each well (index = well, columns E, N in EPSG:27700) to the
    20 m ground contour of the bedrock ridge, from the project DTM
    (paths.DATA_DEM, 2 m). The ridge is the LARGEST connected region at or
    above RIDGE_CONTOUR_M (holes filled): the other regions above that height
    are isolated dune crests a fraction of a hectare across, so they are not
    the ridge; the distance to ANY ground >= RIDGE_CONTOUR_M is returned beside
    it for comparison only. Distances are pixel-centre to pixel-centre (+/- one
    2 m pixel); a well inside the ridge reads 0 and inside_ridge True."""
    import rasterio
    from scipy import ndimage
    with rasterio.open(paths.DATA_DEM) as src:
        z = src.read(1, masked=True).astype(float).filled(np.nan)
        tr = src.transform
    res = abs(float(tr.a))
    high = np.isfinite(z) & (z >= RIDGE_CONTOUR_M)
    lab, n = ndimage.label(high)
    sizes = ndimage.sum(high, lab, range(1, n + 1))
    k = int(np.argmax(sizes)) + 1
    ridge = ndimage.binary_fill_holes(lab == k)
    d_ridge = ndimage.distance_transform_edt(~ridge) * res
    d_any = ndimage.distance_transform_edt(~high) * res
    col = np.floor((wells["E"].to_numpy(float) - tr.c) / tr.a).astype(int)
    row = np.floor((wells["N"].to_numpy(float) - tr.f) / tr.e).astype(int)
    inside = (row >= 0) & (row < z.shape[0]) & (col >= 0) & (col < z.shape[1])
    if not inside.all():
        warn(f"{int((~inside).sum())} well(s) outside the DTM: ridge distance NaN "
             f"({' '.join(wells.index[~inside])})")
    rr, cc = np.where(inside, row, 0), np.where(inside, col, 0)
    out = pd.DataFrame({
        "dist_ridge_m": np.where(inside, d_ridge[rr, cc], np.nan),
        "inside_ridge": np.where(inside, ridge[rr, cc], False).astype(bool),
        "dist_any_20m_m": np.where(inside, d_any[rr, cc], np.nan),
        "dem_ground_m": np.where(inside, z[rr, cc], np.nan),
    }, index=wells.index)
    others = np.sort(np.delete(sizes, k - 1))[::-1] * res * res / 1e4
    basis = {"ridge_area_ha": float(ridge.sum() * res * res / 1e4),
             "n_other_patches": int(n - 1),
             "largest_other_ha": float(others[0]) if len(others) else 0.0}
    return out, basis


def open_dune_wells(long: pd.DataFrame) -> tuple[set, dict]:
    """The open-dune well set and its basis (see OPEN_DUNE_MIN_WELLS)."""
    import json
    from shapely.geometry import Point, Polygon
    lam = np.nan
    rn20 = paths.OUT_20_REPORT_NUMBERS
    if rn20.exists():
        _r = pd.read_csv(rn20)
        _v = _r.loc[_r["Parameter"] == "drawdown_lambda", "Value"]
        lam = float(_v.iloc[0]) if len(_v) else np.nan
    if not np.isfinite(lam):
        warn("drawdown_lambda not found in Script 20's report numbers: the open-dune set "
             "is NOT buffered from the plantation edge")
    ring = json.loads(paths.DATA_FOREST_BOUNDARY.read_text())["features"][0]["geometry"]["coordinates"][0]
    edge = Polygon(ring).exterior
    w = long.groupby("well").agg(E=("easting", "first"), N=("northing", "first"),
                                 in_forest=("in_forest", "first"))
    w["dist_plantation_edge_m"] = [edge.distance(Point(e, n)) for e, n in zip(w["E"], w["N"])]
    rd, rbasis = ridge_distances(w[["E", "N"]])
    w = w.join(rd)
    keep = w[(w["in_forest"] == 0) & ~w.index.isin(COASTAL_GRADIENT_EXCLUDED_WELLS)]
    if np.isfinite(lam):
        keep = keep[keep["dist_plantation_edge_m"] > lam]
    near_ridge = keep.index[~(keep["dist_ridge_m"] > RIDGE_BUFFER_M)]
    keep = keep[keep["dist_ridge_m"] > RIDGE_BUFFER_M]
    basis = {"buffer_m": lam, "n_open_ground": int((w["in_forest"] == 0).sum()),
             "n_wells": int(len(keep)), "dist_edge": w["dist_plantation_edge_m"],
             "ridge": rd, "ridge_removed": sorted(near_ridge),
             "ridge_within_buffer_all": sorted(w.index[~(w["dist_ridge_m"] > RIDGE_BUFFER_M)]),
             **rbasis}
    return set(keep.index), basis


def _band_key(lo: float, hi: float) -> str:
    """'0_300' ... '1300_plus' — the report-number key of a band."""
    return f"{lo:.0f}_plus" if not np.isfinite(hi) else f"{lo:.0f}_{hi:.0f}"


def _annual_mean_ols(annual: pd.DataFrame, year_col: str, wells) -> dict:
    """The balanced annual cross-well mean of ``wells`` and its OLS slope.

    The same aggregation and OLS as ``balanced_annual_mean_slope`` (the 25_03
    basis), returning the series and the slope's standard error as well."""
    a = annual[annual["well"].isin(set(wells))]
    ann = a.groupby(year_col)["value"].mean().sort_index()
    n_w = a.groupby(year_col)["well"].nunique().reindex(ann.index)
    out = {"series": ann, "n_wells_by_year": n_w, "slope_mm_yr": np.nan,
           "se_mm_yr": np.nan, "n_years": int(len(ann))}
    if len(ann) >= 3:
        res = sm.OLS(ann.values.astype(float),
                     sm.add_constant(ann.index.values.astype(float))).fit()
        out["slope_mm_yr"] = float(res.params[1]) * 1000.0
        out["se_mm_yr"] = float(res.bse[1]) * 1000.0
    return out


def _coastal_term(d, fit: dict) -> np.ndarray:
    """δ(d) = δ₀·max(1 − d/L, 0) (the clamp keeps the sign of δ₀): the coastal
    part of the headline linear-capped fit, c left out."""
    d0, L = float(fit["popt"][0]), float(fit["popt"][1])
    return model_linear_capped(np.asarray(d, dtype=float), d0, L, 0.0)


def distance_band_decomposition(long_band: pd.DataFrame, fit_headline: dict,
                                spec: str = "network", min_wells: int = 0,
                                metric: str = "summer_min",
                                ) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """25_17 and 25_18: the observed summer-minimum decline per distance band
    beside the coastal term the headline fit assigns to the band's wells.

    Observed: annual_metric_by_well summer_min -> mean across the band's wells
    each hydrological year -> one OLS slope (mm/yr), for ALL band wells and for
    the FIXED set read in >= BAND_FIXED_MIN_YEARS years. Coastal: mean over the
    band's wells of δ₀·max(1 − d/L, 0) at each well's distance, δ₀ and L from
    the forest-free linear-capped headline (25_01).

    The third frame (25_17b) lists every band well: distance, years read, its
    own summer-minimum OLS slope, land cover (in_forest) and short_record
    (< BAND_FIXED_MIN_YEARS years) — the wells that separate the two bases.
    """
    # 1.46.0: metric "spring_mean" (the mean spring level, 3-of-3) gives the 25_17c table; the series columns keep
    # their summer names for the summer metric only, which is what 25_18 and the figure read.
    annual, year_col = annual_metric_by_well(long_band, metric)
    n_years_panel = int(annual[year_col].nunique())
    yrs_per_well = annual.groupby("well")[year_col].nunique()
    dist = annual.groupby("well")["dist_coast_m"].first()
    d0, L = float(fit_headline["popt"][0]), float(fit_headline["popt"][1])

    groups = [(f"{lo:.0f}-{hi:.0f} m" if np.isfinite(hi) else f">{lo:.0f} m",
               _band_key(lo, hi), lo, hi,
               sorted(dist[(dist >= lo) & (dist < hi)].index))
              for lo, hi in DISTANCE_BANDS_M]

    rows, series = [], []
    for label, key, lo, hi, wells in groups:
        fixed = [w for w in wells if yrs_per_well.get(w, 0) >= BAND_FIXED_MIN_YEARS]
        o_all = _annual_mean_ols(annual, year_col, wells if len(wells) >= min_wells else [])
        o_fix = _annual_mean_ols(annual, year_col, fixed if len(fixed) >= min_wells else [])
        _skip = [b for b, ws in (("all wells", wells), (">= 19 years", fixed))
                 if len(ws) < min_wells]
        coastal = float(np.mean(_coastal_term(dist[wells].values, fit_headline))) \
            if wells else np.nan
        rows.append({
            "spec": spec, "band": label, "key": key,
            "d_lo_m": lo, "d_hi_m": hi,
            "n_wells": len(wells),
            "mean_dist_coast_m": float(dist[wells].mean()) if wells else np.nan,
            "observed_mm_yr": o_all["slope_mm_yr"],
            "observed_se_mm_yr": o_all["se_mm_yr"],
            "n_years": o_all["n_years"],
            "n_wells_fixed": len(fixed),
            "observed_fixed_mm_yr": o_fix["slope_mm_yr"],
            "observed_fixed_se_mm_yr": o_fix["se_mm_yr"],
            "coastal_mm_yr": coastal,
            "observed_less_coastal_mm_yr": o_all["slope_mm_yr"] - coastal,
            "delta_0_mm_yr": d0, "L_m": L,
            "fixed_min_years": BAND_FIXED_MIN_YEARS,
            "n_years_panel": n_years_panel,
            "wells": " ".join(wells),
            "wells_fixed": " ".join(fixed),
            "not_computed": ("; ".join(f"{x}: fewer than {min_wells} wells" for x in _skip)
                             if _skip else ""),
        })
        s_all, s_fix = o_all["series"], o_fix["series"]
        yrs = sorted(set(s_all.index) | set(s_fix.index))
        for y in yrs:
            mf = s_fix.get(y, np.nan)
            series.append({
                "spec": spec, "band": label, "key": key, year_col: int(y),
                "n_wells_all": int(o_all["n_wells_by_year"].get(y, 0) or 0),
                "mean_summer_min_all_m": s_all.get(y, np.nan),
                "n_wells_fixed": int(o_fix["n_wells_by_year"].get(y, 0) or 0)
                    if len(s_fix) else 0,
                "mean_summer_min_fixed_m": mf,
                "mean_summer_min_fixed_rel_m": (mf - float(s_fix.mean()))
                    if len(s_fix) else np.nan,
            })
    cover = long_band.groupby("well")["in_forest"].first()
    wrows = []
    for label, key, lo, hi, wells in groups:
        for w in wells:
            g = annual[annual["well"] == w]
            slope = (float(np.polyfit(g[year_col].astype(float), g["value"].astype(float), 1)[0])
                     * 1000.0 if len(g) >= 3 else np.nan)
            wrows.append({"spec": spec, "band": label, "key": key, "well": w,
                          "dist_coast_m": float(dist[w]),
                          "n_years": int(yrs_per_well.get(w, 0)),
                          "first_year": int(g[year_col].min()),
                          "last_year": int(g[year_col].max()),
                          "slope_mm_yr": slope,
                          "in_forest": int(cover.get(w, 0)),
                          "short_record": bool(yrs_per_well.get(w, 0) < BAND_FIXED_MIN_YEARS),
                          "coastal_mm_yr": float(_coastal_term([dist[w]], fit_headline)[0])})
    return pd.DataFrame(rows), pd.DataFrame(series), pd.DataFrame(wrows)


def distance_band_rows(bands: pd.DataFrame) -> list[dict]:
    """Report-number rows for 25_17 (band_<key>_*; open_dune_band_<key>_*)."""
    rows: list[dict] = []
    src = "25_17 distance-band decomposition, summer minimum, balanced annual mean"
    for r in bands.itertuples():
        pre = f"band_{r.key}_"
        if r.spec != "network":
            pre = f"{r.spec}_" + pre
        src = ("25_17 distance-band decomposition, summer minimum, balanced annual mean"
               + ("" if r.spec == "network" else f", {r.spec} well set"))
        what = f"band {r.band}"
        for k, v, u, note in (
            ("n_wells", r.n_wells, "wells", "wells in the band (Script 25 panel with CEH17/CEH19)"),
            ("observed_mm_yr", r.observed_mm_yr, "mm/yr",
             "OLS slope of the yearly mean summer minimum across all the band's wells"),
            ("observed_se_mm_yr", r.observed_se_mm_yr, "mm/yr", "standard error of that slope"),
            ("n_wells_fixed", r.n_wells_fixed, "wells",
             f"wells read in >= {BAND_FIXED_MIN_YEARS} of the {r.n_years_panel} years"),
            ("observed_fixed_mm_yr", r.observed_fixed_mm_yr, "mm/yr",
             "the same slope over the fixed well set"),
            ("coastal_mm_yr", r.coastal_mm_yr, "mm/yr",
             "mean over the wells of delta_0*max(1-d/L,0), forest-free linear-capped headline (25_01)"),
            ("observed_less_coastal_mm_yr", r.observed_less_coastal_mm_yr, "mm/yr",
             "observed (all wells) less the coastal term"),
        ):
            rows.append({"Parameter": pre + k, "Well": "", "Era": "2005-2025",
                         "Value": float(v) if pd.notna(v) else np.nan, "Unit": u,
                         "Note": f"{src}; {what}: {note}."})
    return rows


def _fit_contrast(fit: dict, decay_func, d_a: float, d_b: float) -> tuple[float, float]:
    """δ(d_a) − δ(d_b) from a panel fit, with a delta-method SE on the full
    covariance (c cancels). As delta_at_distance, by central differences."""
    popt = np.asarray(fit["popt"], dtype=float)

    def _ev(th):
        return float(decay_func(np.array([d_a]), th[0], th[1], th[2])[0]
                     - decay_func(np.array([d_b]), th[0], th[1], th[2])[0])
    val = _ev(popt)
    cov = fit.get("cov")
    if cov is None or not np.all(np.isfinite(cov)):
        return val, np.nan
    g = np.zeros(len(popt))
    for i in range(len(popt)):
        h = max(abs(popt[i]) * 1e-5, 1e-6)
        up, dn = popt.copy(), popt.copy()
        up[i] += h
        dn[i] -= h
        g[i] = (_ev(up) - _ev(dn)) / (2.0 * h)
    var = float(g @ np.asarray(cov, dtype=float) @ g)
    return val, (float(np.sqrt(var)) if np.isfinite(var) and var >= 0 else np.nan)


# Script 40's consecutive modern epochs; 2006-2026 spans them and is not used.
# 1.41.0: Script 40 1.10.0 splits 2006-2017 at the 20 April 2009 line, so the
# two halves replace it (2006-2017 would double-count them).
RETREAT_EPOCH_PAIRS = ("2006-2009", "2009-2017", "2017-2021", "2021-2026")


def _retreat_over(epochs: pd.DataFrame | None, start, end) -> dict:
    """Time-weighted shoreline retreat over [start, end] from Script 40's
    consecutive modern_common_frontage epochs (RETREAT_EPOCH_PAIRS: 2006-2009,
    2009-2017, 2017-2021, 2021-2026).
    Reports the epochs used and the share of the window they cover (none
    covers 2005, so a window starting there is partly uncovered)."""
    out = {"retreat_rate_m_yr": np.nan, "retreat_epochs": "",
           "retreat_cover_frac": np.nan}
    if epochs is None or epochs.empty:
        return out
    pair = epochs["from_epoch"].astype(str) + "-" + epochs["to_epoch"].astype(str)
    e = epochs[(epochs["basis"] == "modern_common_frontage")
               & pair.isin(RETREAT_EPOCH_PAIRS)].copy()
    e = e[pd.notna(e["rate_m_yr"])]
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    num = den = 0.0
    used = []
    for r in e.itertuples():
        a, b = pd.Timestamp(r.from_date), pd.Timestamp(r.to_date)
        ov = (min(b, end) - max(a, start)).days / 365.25
        if ov > 0:
            num += ov * float(r.rate_m_yr)
            den += ov
            used.append(f"{r.from_epoch}-{r.to_epoch} {float(r.rate_m_yr):.2f} m/yr ({ov:.1f} yr)")
    if den > 0:
        out["retreat_rate_m_yr"] = num / den
        out["retreat_epochs"] = "; ".join(used)
        out["retreat_cover_frac"] = den / max((end - start).days / 365.25, 1e-9)
    return out


def split_2011_test(long_ff: pd.DataFrame, long_band: pd.DataFrame,
                    cwb: pd.Series, epochs: pd.DataFrame | None,
                    p0, bounds, spec: str = "network") -> pd.DataFrame:
    """25_20: the HEADLINE specification (forest-free, linear-capped, CWB
    covariate; fit_panel on build_design, as rolling_window_sweep does) fitted
    before and after each split year, with the raw no-model contrast and the
    shoreline retreat over each window.

    Raw contrast: OLS slope of (mean summer minimum of the band-panel wells
    within SPLIT_NEAR_MAX_M) − (mean of those beyond SPLIT_FAR_MIN_M), over
    the hydrological years of each window; for all wells and for the fixed set
    (>= BAND_FIXED_MIN_YEARS years). Retreat: _retreat_over the same window.
    """
    lo_b, hi_b = np.asarray(bounds[0], float), np.asarray(bounds[1], float)
    design = build_design(long_ff, cwb)
    annual, year_col = annual_metric_by_well(long_band, "summer_min")
    yrs_per_well = annual.groupby("well")[year_col].nunique()
    fixed = set(yrs_per_well[yrs_per_well >= BAND_FIXED_MIN_YEARS].index)
    near = annual[annual["dist_coast_m"] < SPLIT_NEAR_MAX_M]
    far = annual[annual["dist_coast_m"] >= SPLIT_FAR_MIN_M]

    def _contrast(wells_ok):
        n = near[near["well"].isin(wells_ok)].groupby(year_col)["value"].mean()
        f = far[far["well"].isin(wells_ok)].groupby(year_col)["value"].mean()
        return (n - f).dropna()
    con_all = _contrast(set(annual["well"]))
    con_fix = _contrast(fixed)

    def _ols(s):
        if len(s) < 3:
            return np.nan, np.nan, int(len(s))
        r = sm.OLS(s.values.astype(float),
                   sm.add_constant(s.index.values.astype(float))).fit()
        return float(r.params[1]) * 1000.0, float(r.bse[1]) * 1000.0, int(len(s))

    rows = []
    for S in SPLIT_YEARS:
        for window in ("before", "after"):
            if window == "before":
                sub = design[design["date"] < pd.Timestamp(f"{S + 1}-01-01")]
                ymask = lambda s: s[s.index <= S]          # noqa: E731
            else:
                sub = design[design["date"] >= pd.Timestamp(f"{S + 1}-01-01")]
                ymask = lambda s: s[s.index > S]           # noqa: E731
            row = {"spec": spec, "split_year": S, "window": window,
                   "headline_split": S == SPLIT_HEADLINE_YEAR}
            fit = fit_panel(sub, model_linear_capped, p0=p0, bounds=bounds,
                            label=f"split{S}_{window}")
            popt, perr = np.asarray(fit["popt"]), np.asarray(fit["perr"])
            d_max = float(sub["dist_coast_m"].max())
            flags = sweep_usability(popt, perr, d_max, lo_b, hi_b, hi_b - lo_b)
            trend = cwb_trend(cwb, fit["date_min"], fit["date_max"])
            ref = delta_at_distance(fit, model_linear_capped, COASTAL_REFERENCE_DISTANCE_M)
            con_v, con_se = _fit_contrast(fit, model_linear_capped,
                                          COASTAL_REFERENCE_DISTANCE_M, SPLIT_CONTRAST_FAR_M)
            r_all = _ols(ymask(con_all))
            r_fix = _ols(ymask(con_fix))
            ret = _retreat_over(epochs, fit["date_min"], fit["date_max"])
            row.update({
                "window_start": f"{fit['date_min']:%Y-%m}",
                "window_end": f"{fit['date_max']:%Y-%m}",
                "n_wells": int(fit["n_wells"]), "n_obs": int(fit["n"]),
                "delta_0_mm_yr": float(popt[0]), "delta_0_se": float(perr[0]),
                "L_m": float(popt[1]), "L_se": float(perr[1]),
                "c_mm_yr": float(popt[2]), "c_se": float(perr[2]),
                "panel_max_dist_m": d_max,
                "at_bound": flags["at_bound"],
                "reach_exceeds_panel": flags["reach_exceeds_panel"],
                "usable": flags["usable"],
                "beta_cwb_m_per_mm": float(fit["beta_cwb_m_per_mm"]),
                "cwb_trend_mm_yr": float(trend),
                "climate_term_mm_yr": 1000.0 * float(fit["beta_cwb_m_per_mm"]) * float(trend),
                "rate_150m_mm_yr": ref["value"],
                "rate_150m_se": ref["se"] if ref["se"] is not None else np.nan,
                "coastal_150m_mm_yr": float(_coastal_term([COASTAL_REFERENCE_DISTANCE_M], fit)[0]),
                "contrast_150_1300_mm_yr": con_v,
                "contrast_150_1300_se": con_se,
                "raw_contrast_mm_yr": r_all[0], "raw_contrast_se": r_all[1],
                "raw_contrast_n_years": r_all[2],
                "raw_contrast_fixed_mm_yr": r_fix[0], "raw_contrast_fixed_se": r_fix[1],
                "raw_contrast_n_wells_near": int(near["well"].nunique()),
                "raw_contrast_n_wells_far": int(far["well"].nunique()),
                "raw_contrast_n_wells_fixed": int(len(fixed)),
            })
            row.update(ret)
            rr = row["retreat_rate_m_yr"]
            row["contrast_per_m_retreat_mm"] = (con_v / rr if np.isfinite(rr) and rr > 0
                                                else np.nan)
            row["raw_contrast_per_m_retreat_mm"] = (r_all[0] / rr
                                                    if np.isfinite(rr) and rr > 0 else np.nan)
            rows.append(row)
    return pd.DataFrame(rows)


def split_2011_verdict(split: pd.DataFrame) -> str:
    """The plain-English verdict on the headline split, built from 25_20.

    A window SHOWS the coastal deepening when its quantity is negative by more
    than twice its SE. The rates are CONSISTENT with the retreat when the
    deepening per metre of retreat differs between the windows by less than
    twice the combined SE (retreat taken as exact)."""
    h = split[split["headline_split"] & (split["spec"] == "network")].set_index("window")
    b, a = h.loc["before"], h.loc["after"]

    def _shows(v, se):
        return bool(np.isfinite(v) and np.isfinite(se) and v + 2.0 * se < 0)

    def _consistent(vb, sb, va, sa, rb, ra):
        if not all(np.isfinite([vb, sb, va, sa, rb, ra])) or rb <= 0 or ra <= 0:
            return None
        z = (vb / rb - va / ra) / np.hypot(sb / rb, sa / ra)
        return bool(abs(z) < 2.0)

    def _say(name, vb, sb, va, sa):
        sb_, sa_ = _shows(vb, sb), _shows(va, sa)
        where = ("in both windows" if sb_ and sa_ else
                 f"only in the window to {SPLIT_HEADLINE_YEAR}" if sb_ else
                 f"only in the window from {SPLIT_HEADLINE_YEAR + 1}" if sa_ else "in neither window")
        cons = _consistent(vb, sb, va, sa, b["retreat_rate_m_yr"], a["retreat_rate_m_yr"])
        tail = ("" if cons is None else
                ", at rates per metre of retreat that agree" if cons else
                ", at rates per metre of retreat that do NOT agree")
        return (f"{name}: {vb:+.1f} ± {sb:.1f} mm/yr before, {va:+.1f} ± {sa:.1f} after "
                f"-> the coastal deepening appears {where}{tail}."), sb_, sa_, cons

    s_raw, rb_, ra_, rc = _say("Raw contrast (<600 m less >1300 m, summer minimum)",
                               b["raw_contrast_mm_yr"], b["raw_contrast_se"],
                               a["raw_contrast_mm_yr"], a["raw_contrast_se"])
    s_mod, mb_, ma_, mc = _say("Headline model, delta(150 m) - delta(1300 m)",
                               b["contrast_150_1300_mm_yr"], b["contrast_150_1300_se"],
                               a["contrast_150_1300_mm_yr"], a["contrast_150_1300_se"])
    usable = (f"The before-window fit is {'usable' if b['usable'] else 'NOT usable'} "
              f"(L {b['L_m']:.0f} m against a panel reaching {b['panel_max_dist_m']:.0f} m), "
              f"the after-window fit {'usable' if a['usable'] else 'NOT usable'} "
              f"(L {a['L_m']:.0f} m).")
    ret = (f"Shoreline retreat {b['retreat_rate_m_yr']:.2f} m/yr over the before window "
           f"({b['retreat_epochs']}; covers {100 * b['retreat_cover_frac']:.0f}%) and "
           f"{a['retreat_rate_m_yr']:.2f} m/yr after ({a['retreat_epochs']}).")
    if rb_ and not ra_:
        overall = (f"VERDICT: the coastal deepening is concentrated in the years to "
                   f"{SPLIT_HEADLINE_YEAR} in the raw data while the shore kept "
                   f"retreating at least as fast afterwards — it does not track the "
                   f"retreat at a steady rate."
                   + (" The model still finds a smaller coastal term after the split."
                      if ma_ else ""))
    elif rb_ and ra_ and rc:
        overall = ("VERDICT: the coastal deepening appears in both windows at rates "
                   "consistent with the retreat.")
    elif rb_ and ra_:
        overall = ("VERDICT: the coastal deepening appears in both windows, but not at "
                   "rates consistent with the retreat.")
    else:
        overall = ("VERDICT: the raw contrast does not show the pattern the split asks "
                   "about; read the rows of 25_20.")
    lines = [s_raw, s_mod, usable, ret, overall]
    od = split[split["headline_split"] & (split["spec"] == "open_dune")]
    if not od.empty:
        o = od.set_index("window")
        ob, oa = o.loc["before"], o.loc["after"]
        s_o, ob_, oa_, _ = _say("OPEN DUNE raw contrast",
                                ob["raw_contrast_mm_yr"], ob["raw_contrast_se"],
                                oa["raw_contrast_mm_yr"], oa["raw_contrast_se"])
        s_m, mb2, ma2, _ = _say("OPEN DUNE model, delta(150 m) - delta(1300 m)",
                                ob["contrast_150_1300_mm_yr"], ob["contrast_150_1300_se"],
                                oa["contrast_150_1300_mm_yr"], oa["contrast_150_1300_se"])
        holds = (ob_ == rb_) and (oa_ == ra_)
        lines += [s_o, s_m,
                  f"OPEN DUNE ({int(ob['n_wells'])} wells in the before fit, "
                  f"{int(oa['n_wells'])} after; fits {'usable' if ob['usable'] else 'NOT usable'} / "
                  f"{'usable' if oa['usable'] else 'NOT usable'}): the coastal pattern and its "
                  f"timing {'HOLD' if holds else 'do NOT hold'} on open dune alone "
                  f"(raw contrast {'significant' if ob_ else 'not significant'} before, on "
                  f"{int(ob['raw_contrast_n_years'])} years with {int(ob['raw_contrast_n_wells_near'])} "
                  f"near wells in all; {'significant' if oa_ else 'not significant'} after, on "
                  f"{int(oa['raw_contrast_n_years'])} years)."]
    return "\n".join(lines)


def split_2011_rows(split: pd.DataFrame) -> list[dict]:
    """Report-number rows split2011_<window>_<quantity> for the headline split,
    and split2011_s<year>_<window>_<quantity> for every split year."""
    rows: list[dict] = []
    cols = (("delta_0_mm_yr", "mm/yr"), ("delta_0_se", "mm/yr"), ("L_m", "m"),
            ("L_se", "m"), ("c_mm_yr", "mm/yr"), ("c_se", "mm/yr"),
            ("usable", "flag"), ("n_wells", "wells"),
            ("climate_term_mm_yr", "mm/yr"), ("rate_150m_mm_yr", "mm/yr"),
            ("rate_150m_se", "mm/yr"), ("coastal_150m_mm_yr", "mm/yr"),
            ("contrast_150_1300_mm_yr", "mm/yr"), ("contrast_150_1300_se", "mm/yr"),
            ("raw_contrast_mm_yr", "mm/yr"), ("raw_contrast_se", "mm/yr"),
            ("raw_contrast_fixed_mm_yr", "mm/yr"), ("retreat_rate_m_yr", "m/yr"),
            ("contrast_per_m_retreat_mm", "mm per m"),
            ("raw_contrast_per_m_retreat_mm", "mm per m"))
    for r in split.itertuples():
        sp = "" if r.spec == "network" else f"{r.spec}_"
        tags = [f"split2011_{sp}s{r.split_year}_{r.window}_"]
        if r.headline_split:
            tags.insert(0, f"split2011_{sp}{r.window}_")
        for tag in tags:
            for c, u in cols:
                v = getattr(r, c)
                rows.append({"Parameter": tag + c, "Well": "",
                             "Era": f"{r.window_start} to {r.window_end}",
                             "Value": float(v) if pd.notna(v) else np.nan, "Unit": u,
                             "Note": f"25_20 split {r.split_year} ({r.window}), spec {r.spec}; forest-free "
                                     f"linear-capped headline specification refitted on the "
                                     f"window; column {c}."})
    return rows


def _clay_line_osgb():
    """The mapped clay exposure (data/geo/clay.kml) as a shapely geometry in
    EPSG:27700, or None if the file is absent (the distance column is then NaN
    and the console says so)."""
    import re
    from pyproj import Transformer
    from shapely.geometry import LineString, MultiLineString
    if not paths.DATA_KML_CLAY.exists():
        warn(f"{paths.DATA_KML_CLAY.name} not found: distance to the clay exposure not computed")
        return None
    raw = paths.DATA_KML_CLAY.read_text(encoding="utf-8", errors="replace")
    tr = Transformer.from_crs("EPSG:4326", "EPSG:27700", always_xy=True)
    lines = []
    for block in re.findall(r"<coordinates>(.*?)</coordinates>", raw, re.S):
        pts = [tuple(float(v) for v in tok.split(",")[:2]) for tok in block.split()
               if len(tok.split(",")) >= 2]
        if len(pts) >= 2:
            lines.append(LineString([tr.transform(*p) for p in pts]))
    if not lines:
        warn(f"{paths.DATA_KML_CLAY.name} carries no usable coordinates")
        return None
    return lines[0] if len(lines) == 1 else MultiLineString(lines)


def _ic(rss: float, n: int, k: int) -> tuple[float, float]:
    """Gaussian AIC and BIC from a residual sum of squares."""
    ll = n * np.log(max(rss, 1e-300) / n)
    return ll + 2.0 * k, ll + k * np.log(n)


def step_vs_trend(long_band: pd.DataFrame, cwb: pd.Series) -> pd.DataFrame:
    """25_21: per well, a single level shift against a linear trend, climate in
    both (breach test 1).

    For each band-panel well within STEP_COASTAL_MAX_M of the shore, and each
    beyond STEP_INLAND_MIN_M as a control, with >= STEP_MIN_OBS observed
    months: monthly h on month fixed effects + the CWB covariate (the panel's
    climate term) + EITHER t (trend) OR 1[t >= t*] (step). t* is searched over
    every month leaving >= STEP_MIN_SEGMENT_MONTHS observed months each side,
    and counts as a parameter of the step model (k = 14 + 1 against 14). The
    step is PREFERRED when AIC and BIC both favour it by STEP_DELTA_IC: monthly
    residuals are autocorrelated, so AIC alone over-rewards the searched step.
    """
    from shapely.geometry import Point
    df = long_band.merge(cwb.to_frame(), left_on="date", right_index=True, how="inner")
    df = df.dropna(subset=["h_depth", "cwb", "dist_coast_m"])
    clay = _clay_line_osgb()
    rows = []
    for well, g in df.groupby("well"):
        d = float(g["dist_coast_m"].iloc[0])
        group = ("coastal" if d < STEP_COASTAL_MAX_M else
                 "inland" if d >= STEP_INLAND_MIN_M else None)
        if group is None or len(g) < STEP_MIN_OBS:
            continue
        g = g.sort_values("date")
        y = g["h_depth"].values.astype(float)
        n = len(y)
        months = pd.get_dummies(g["date"].dt.month, prefix="m", drop_first=True).values.astype(float)
        base = np.column_stack([np.ones(n), months, g["cwb"].values.astype(float)])
        t = ((g["date"] - g["date"].iloc[0]).dt.days / 365.25).values
        Xt = np.column_stack([base, t])
        bt, *_ = np.linalg.lstsq(Xt, y, rcond=None)
        rss_t = float(np.sum((y - Xt @ bt) ** 2))
        k_t = Xt.shape[1] + 1
        aic_t, bic_t = _ic(rss_t, n, k_t)
        best = (np.inf, None, np.nan)
        for i in range(STEP_MIN_SEGMENT_MONTHS, n - STEP_MIN_SEGMENT_MONTHS + 1):
            Xs = np.column_stack([base, (np.arange(n) >= i).astype(float)])
            bs, *_ = np.linalg.lstsq(Xs, y, rcond=None)
            rss = float(np.sum((y - Xs @ bs) ** 2))
            if rss < best[0]:
                best = (rss, i, float(bs[-1]))
        rss_s, i_s, size = best
        k_s = base.shape[1] + 1 + 1 + 1          # + step coef + t* + sigma
        aic_s, bic_s = _ic(rss_s, n, k_s)
        step_date = g["date"].iloc[i_s]
        e, nn = float(g["easting"].iloc[0]), float(g["northing"].iloc[0])
        d_clay = float(clay.distance(Point(e, nn))) if clay is not None else np.nan
        rows.append({
            "well": well, "group": group, "dist_coast_m": d,
            "dist_clay_m": d_clay,
            "record_start": f"{g['date'].iloc[0]:%Y-%m}",
            "record_end": f"{g['date'].iloc[-1]:%Y-%m}",
            "n_obs": n,
            "trend_mm_yr": float(bt[-1]) * 1000.0,
            "step_date": f"{step_date:%Y-%m}",
            "step_date_decimal": step_date.year + (step_date.month - 0.5) / 12.0,
            "step_size_mm": size * 1000.0,
            "aic_trend": aic_t, "aic_step": aic_s,
            "bic_trend": bic_t, "bic_step": bic_s,
            "delta_aic_trend_minus_step": aic_t - aic_s,
            "delta_bic_trend_minus_step": bic_t - bic_s,
            "prefers_step": bool((aic_t - aic_s) > STEP_DELTA_IC
                                 and (bic_t - bic_s) > STEP_DELTA_IC),
            # A breach lowers the table: only a preferred step DOWN is one.
            "prefers_drop": bool((aic_t - aic_s) > STEP_DELTA_IC
                                 and (bic_t - bic_s) > STEP_DELTA_IC and size < 0),
        })
    return pd.DataFrame(rows)


def two_step_test(long_band: pd.DataFrame, cwb: pd.Series,
                  steps: pd.DataFrame) -> pd.DataFrame:
    """25_21 (1.41.0): a SECOND level shift, with the well's best single step
    held at its 25_21 date.

    Same design as step_vs_trend (monthly h on month fixed effects + CWB + the
    first step). The second step 1[t >= t2] is searched (a) over STEP2_WINDOW
    (Oct 2014 - Apr 2015, the window asked about: the Landsat bracket, not the
    clearance date, which the aerial imagery puts in May 2012 - March 2017) and
    (b) over every month, each
    keeping >= STEP_MIN_SEGMENT_MONTHS observed months from the first step and
    from either end of the record. For (a): the step size, its HAC (Newey-West,
    STEP2_HAC_LAGS) standard error and t, and AIC/BIC of the two-step model
    against the one-step model, the searched t2 counted as a parameter.
    s2win_prefers_drop is AIC and BIC both favouring it by STEP_DELTA_IC with a
    negative size and |t_HAC| >= 2 (monthly residuals are autocorrelated, so the
    plain OLS SE is not used). A well whose first step lies within
    STEP_MIN_SEGMENT_MONTHS of the window has no window candidate (NaN)."""
    from shapely.geometry import Point
    from utils.kml_io import read_kml
    try:
        strip = read_kml(paths.DATA_SHORE_CLEARANCE_2015, quiet=True).geometry.union_all()
    except Exception as exc:                                   # noqa: BLE001
        warn(f"shore clearance unreadable ({exc}): dist_shore_clearance_m NaN")
        strip = None
    df = long_band.merge(cwb.to_frame(), left_on="date", right_index=True, how="inner")
    df = df.dropna(subset=["h_depth", "cwb", "dist_coast_m"])
    w0, w1 = (pd.Timestamp(x) for x in STEP2_WINDOW)
    first = steps.set_index("well")
    rows = []
    for well, g in df.groupby("well"):
        if well not in first.index:
            continue
        g = g.sort_values("date").reset_index(drop=True)
        y = g["h_depth"].values.astype(float)
        n = len(y)
        months = pd.get_dummies(g["date"].dt.month, prefix="m", drop_first=True).values.astype(float)
        base = np.column_stack([np.ones(n), months, g["cwb"].values.astype(float)])
        d1 = pd.Timestamp(str(first.loc[well, "step_date"]) + "-01")
        i1 = int(np.searchsorted(g["date"].values, np.datetime64(d1)))
        s1 = (np.arange(n) >= i1).astype(float)
        X1 = np.column_stack([base, s1])
        b1, *_ = np.linalg.lstsq(X1, y, rcond=None)
        rss1 = float(np.sum((y - X1 @ b1) ** 2))
        aic1, bic1 = _ic(rss1, n, X1.shape[1] + 2)        # + t1 + sigma, as 25_21
        grp = ""
        for lab, (a, b) in STEP_FIRST_GROUPS.items():
            if pd.Timestamp(a) <= d1 <= pd.Timestamp(b):
                grp = lab
        e, nn = float(g["easting"].iloc[0]), float(g["northing"].iloc[0])
        row = {"well": well, "first_step_group": grp,
               "dist_shore_clearance_m": (float(strip.distance(Point(e, nn)))
                                         if strip is not None else np.nan)}
        ok_i = [i for i in range(STEP_MIN_SEGMENT_MONTHS, n - STEP_MIN_SEGMENT_MONTHS + 1)
                if abs(i - i1) >= STEP_MIN_SEGMENT_MONTHS]

        def _best(cands):
            best = (np.inf, None)
            for i in cands:
                X = np.column_stack([X1, (np.arange(n) >= i).astype(float)])
                bb, *_ = np.linalg.lstsq(X, y, rcond=None)
                r = float(np.sum((y - X @ bb) ** 2))
                if r < best[0]:
                    best = (r, i)
            return best
        win = [i for i in ok_i if w0 <= g["date"].iloc[i] <= w1]
        rss_w, iw = _best(win)
        if iw is not None:
            X = np.column_stack([X1, (np.arange(n) >= iw).astype(float)])
            fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": STEP2_HAC_LAGS})
            aic2, bic2 = _ic(rss_w, n, X.shape[1] + 3)     # + t1 + t2 + sigma
            size, se = float(fit.params[-1]), float(fit.bse[-1])
            row.update({
                "s2win_date": f"{g['date'].iloc[iw]:%Y-%m}",
                "s2win_size_mm": size * 1000.0, "s2win_se_hac_mm": se * 1000.0,
                "s2win_t_hac": size / se if se > 0 else np.nan,
                "s2win_first_step_mm": float(fit.params[-2]) * 1000.0,
                "s2win_delta_aic": aic1 - aic2, "s2win_delta_bic": bic1 - bic2,
                "s2win_prefers_drop": bool((aic1 - aic2) > STEP_DELTA_IC
                                           and (bic1 - bic2) > STEP_DELTA_IC
                                           and size < 0 and abs(size / se) >= 2.0),
            })
        else:
            row["s2win_prefers_drop"] = False
        rss_b, ib = _best(ok_i)
        if ib is not None:
            X = np.column_stack([X1, (np.arange(n) >= ib).astype(float)])
            bb, *_ = np.linalg.lstsq(X, y, rcond=None)
            aic2, bic2 = _ic(rss_b, n, X.shape[1] + 3)
            db = g["date"].iloc[ib]
            row.update({"s2best_date": f"{db:%Y-%m}", "s2best_size_mm": float(bb[-1]) * 1000.0,
                        "s2best_delta_bic": bic1 - bic2,
                        "s2best_in_window": bool(w0 <= db <= w1)})
        rows.append(row)
    return pd.DataFrame(rows)


def two_step_rows(two: pd.DataFrame) -> list[dict]:
    """Report numbers twostep_<group>_* for the 2009 coastal group (and the
    2009 inland wells) from the 25_21 second-step columns."""
    rows: list[dict] = []
    for lab, sub in (("2009_coastal", two[(two["first_step_group"] == "2009")
                                          & (two["group"] == "coastal")]),
                     ("2009_inland", two[(two["first_step_group"] == "2009")
                                         & (two["group"] == "inland")])):
        t = sub.dropna(subset=["s2win_size_mm"])
        for k, v, u, note in (
                ("n_wells", len(sub), "wells", "wells whose 25_21 best single step falls in 2009"),
                ("n_tested", len(t), "wells", f"of those, with a candidate second step in {STEP2_WINDOW[0][:7]}..{STEP2_WINDOW[1][:7]}"),
                ("n_prefer_drop", int(t["s2win_prefers_drop"].sum()), "wells",
                 f"second step in the window a drop favoured by AIC and BIC (> {STEP_DELTA_IC:g}) with |t_HAC| >= 2"),
                ("n_negative", int((t["s2win_size_mm"] < 0).sum()), "wells", "second step in the window negative"),
                ("size_median_mm", t["s2win_size_mm"].median(), "mm", "median second-step size in the window"),
                ("size_min_mm", t["s2win_size_mm"].min(), "mm", "most negative second-step size in the window"),
                ("size_max_mm", t["s2win_size_mm"].max(), "mm", "least negative / largest second-step size in the window"),
                ("n_best_in_window", int(sub["s2best_in_window"].fillna(False).astype(bool).sum()), "wells",
                 "unrestricted best second step falls in the window")):
            rows.append({"Parameter": f"twostep_{lab}_{k}", "Well": "", "Era": "",
                         "Value": float(v) if pd.notna(v) else np.nan, "Unit": u,
                         "Note": f"25_21 two-step test (1.41.0): {note}."})
    return rows


def step_propagation(steps: pd.DataFrame) -> pd.DataFrame:
    """Breach test 2: step date and step size against distance from the shore
    and from the clay exposure (OLS slope and p). The test subset is the wells
    whose preferred step is a DROP (a breach lowers the table); the wells
    preferring any step, and every tested well, are carried for comparison —
    they mix the coastal drops with the network-wide rises of 2020 and so test
    two events at once."""
    from scipy.stats import linregress
    rows = []
    for subset, s in (("prefers_drop", steps[steps["prefers_drop"]]),
                      ("prefers_step", steps[steps["prefers_step"]]),
                      ("all_tested", steps)):
        for xcol, xlab in (("dist_coast_m", "shore"), ("dist_clay_m", "clay")):
            for ycol, ylab, scale, unit in (("step_date_decimal", "date", 1000.0, "yr per km"),
                                            ("step_size_mm", "size", 1000.0, "mm per km")):
                ok = s[[xcol, ycol]].dropna()
                if len(ok) < 4 or ok[xcol].nunique() < 3:
                    rows.append({"subset": subset, "x": xlab, "y": ylab, "n": len(ok),
                                 "slope": np.nan, "slope_se": np.nan, "p": np.nan,
                                 "unit": unit})
                    continue
                lr = linregress(ok[xcol].values, ok[ycol].values)
                rows.append({"subset": subset, "x": xlab, "y": ylab, "n": len(ok),
                             "slope": lr.slope * scale, "slope_se": lr.stderr * scale,
                             "p": lr.pvalue, "r": lr.rvalue, "unit": unit})
    return pd.DataFrame(rows)


def drainage_change(long_band: pd.DataFrame, steps: pd.DataFrame
                    ) -> tuple[pd.DataFrame, pd.Timestamp | None]:
    """25_22: Model B (fit_ssm intercept=True, with each well's dry-month
    bounds, as Script 03's headline) fitted before and after ONE common date —
    the median step date of the coastal wells whose preferred step is a drop — for every
    tested well (breach test 3). A common date makes the inland wells a control
    over the same two periods. Reported: β₃, α and the implied floor
    z_B = DRAINAGE_DATUM − α/β₃ (m below ground) in each period, and the change."""
    from utils.model_utils import fit_ssm, dry_bounds
    from utils.config import DRAINAGE_DATUM
    pref = steps[(steps["group"] == "coastal") & steps["prefers_drop"]]
    if pref.empty:
        warn("no coastal well prefers a drop: 25_22 has no common date and is empty")
        return pd.DataFrame(), None
    t0 = pd.Timestamp(pd.to_datetime(pref["step_date"]).sort_values()
                      .iloc[len(pref) // 2]).to_period("M").to_timestamp()
    cl = _climate_monthly()
    rows = []
    for r in steps.itertuples():
        h = (long_band[long_band["well"] == r.well].set_index("date")["h_depth"]
             .sort_index())
        h = h[~h.index.duplicated(keep="first")]
        bound = dry_bounds(r.well)
        if len(bound):
            bound.index = pd.DatetimeIndex(bound.index)
        out = {"well": r.well, "group": r.group, "dist_coast_m": r.dist_coast_m,
               "prefers_step": r.prefers_step, "split_date": f"{t0:%Y-%m}"}
        for per, hs in (("before", h[h.index < t0]), ("after", h[h.index >= t0])):
            bd = (bound if not len(bound) else
                  bound[bound.index < t0] if per == "before" else bound[bound.index >= t0])
            fit = fit_ssm(hs, cl, intercept=True,
                          dry_bound=(bd if len(bd) else None),
                          start=None)   # D-347 (5): the 2009 step is this test's subject; its "before" lies in 2005-09
            if fit is None:
                out.update({f"{per}_n": 0, f"{per}_beta_3": np.nan,
                            f"{per}_beta_3_se": np.nan, f"{per}_alpha": np.nan,
                            f"{per}_floor_m": np.nan})
                continue
            b3, a = float(fit["beta_3_drainage"]), float(fit.get("alpha", np.nan))
            out.update({f"{per}_n": int(fit["n"]), f"{per}_beta_3": b3,
                        f"{per}_beta_3_se": float(fit.get("se_beta_3", np.nan)),
                        f"{per}_alpha": a,
                        f"{per}_floor_m": (DRAINAGE_DATUM - a / b3) if b3 > 0 else np.nan,
                        f"{per}_beta_3_bound_binds": bool(fit.get("beta_3_bound_binds", False))})
        out["d_beta_3"] = out.get("after_beta_3", np.nan) - out.get("before_beta_3", np.nan)
        out["d_floor_m"] = out.get("after_floor_m", np.nan) - out.get("before_floor_m", np.nan)
        rows.append(out)
    return pd.DataFrame(rows), t0


def breach_rows(steps: pd.DataFrame, prop: pd.DataFrame,
                drain: pd.DataFrame, t0) -> list[dict]:
    """Report-number rows breach_* for 25_21 / 25_22 and the propagation test."""
    rows: list[dict] = []

    def _r(k, v, u, note):
        rows.append({"Parameter": k, "Well": "", "Era": "", "Unit": u,
                     "Value": float(v) if pd.notna(v) else np.nan,
                     "Note": note})
    for grp in ("coastal", "inland"):
        g = steps[steps["group"] == grp]
        _r(f"breach_{grp}_n_prefer_any_step", int(g["prefers_step"].sum()), "wells",
           f"25_21: {grp} wells where AIC and BIC both favour a step (up or down) by > {STEP_DELTA_IC:g}")
        p = g[g["prefers_drop"]]
        dates = pd.to_numeric(p["step_date_decimal"])
        _r(f"breach_{grp}_n_tested", len(g), "wells",
           f"25_21: {grp} wells tested (step vs trend, CWB in both)")
        _r(f"breach_{grp}_n_prefer_drop", len(p), "wells",
           f"25_21: of those, wells whose favoured step is a drop")
        _r(f"breach_{grp}_step_date_median", dates.median() if len(p) else np.nan,
           "decimal year", f"25_21: median step date, {grp} wells preferring a drop")
        _r(f"breach_{grp}_step_date_q25", dates.quantile(0.25) if len(p) else np.nan,
           "decimal year", "25_21: lower quartile of the same")
        _r(f"breach_{grp}_step_date_q75", dates.quantile(0.75) if len(p) else np.nan,
           "decimal year", "25_21: upper quartile of the same")
        _r(f"breach_{grp}_step_size_median_mm", p["step_size_mm"].median() if len(p) else np.nan,
           "mm", f"25_21: median step size, {grp} wells preferring a drop")
    for r in prop.itertuples():
        base = f"breach_{r.subset}_step{r.y}_vs_d{r.x}"
        _r(base + "_slope", r.slope, r.unit,
           f"OLS slope of step {r.y} on distance from the {r.x} ({r.subset}, n={r.n})")
        _r(base + "_p", r.p, "p", "p-value of that slope")
    if drain is not None and not drain.empty:
        for grp in ("coastal", "inland"):
            g = drain[drain["group"] == grp]
            _r(f"breach_{grp}_d_beta_3_median", g["d_beta_3"].median(), "1/month",
               f"25_22: median after - before Model B beta_3, split at {t0:%Y-%m}")
            _r(f"breach_{grp}_d_floor_median_m", g["d_floor_m"].median(), "m",
               "25_22: median after - before implied floor (m below ground; + = deeper)")
            _r(f"breach_{grp}_n_beta_3_up", int((g["d_beta_3"] > 0).sum()), "wells",
               "25_22: wells whose beta_3 rose after the split")
            _r(f"breach_{grp}_n_drain_fitted", int(g["d_beta_3"].notna().sum()), "wells",
               "25_22: wells fitted in both periods")
    return rows


def breach_verdict(steps: pd.DataFrame, prop: pd.DataFrame,
                   drain: pd.DataFrame, t0) -> str:
    """Plain-English verdict for the breach hypothesis from the three tests.

    Support needs (1) a larger share of coastal than inland wells preferring a
    DROP over a trend, one-sided Fisher p < 0.05 (nearly every well prefers
    SOME step, so "any step" does not discriminate); (2) step date later and step smaller (less
    negative) with distance from the shore, either slope significant at 0.05
    and neither significantly the wrong way; (3) β₃ rising, or the implied
    floor deepening, near the coast, and by more than inland: a one-sided
    Mann-Whitney test (coastal > inland) on the change, p < 0.05, over the wells
    fitted in both periods (inland wells deepened too, so "more than inland"
    has to be shown, not read off two medians). All three: supports; none:
    does not; otherwise mixed."""
    c = steps[steps["group"] == "coastal"]
    i = steps[steps["group"] == "inland"]
    fc = c["prefers_drop"].mean() if len(c) else np.nan
    fi = i["prefers_drop"].mean() if len(i) else np.nan
    from scipy.stats import fisher_exact
    p_t1 = (float(fisher_exact([[int(c["prefers_drop"].sum()), int((~c["prefers_drop"]).sum())],
                                [int(i["prefers_drop"].sum()), int((~i["prefers_drop"]).sum())]],
                               alternative="greater")[1]) if len(c) and len(i) else np.nan)
    t1 = bool(np.isfinite(fc) and np.isfinite(fi) and fc > fi
              and np.isfinite(p_t1) and p_t1 < 0.05)
    pr = prop[(prop["subset"] == "prefers_drop") & (prop["x"] == "shore")].set_index("y")
    sd, ss = pr.loc["date"], pr.loc["size"]
    right_d = bool(np.isfinite(sd["slope"]) and sd["slope"] > 0 and sd["p"] < 0.05)
    right_s = bool(np.isfinite(ss["slope"]) and ss["slope"] > 0 and ss["p"] < 0.05)
    wrong = bool((np.isfinite(sd["slope"]) and sd["slope"] < 0 and sd["p"] < 0.05)
                 or (np.isfinite(ss["slope"]) and ss["slope"] < 0 and ss["p"] < 0.05))
    t2 = (right_d or right_s) and not wrong
    t3 = False
    b3_ok = fl_ok = False
    if drain is not None and not drain.empty:
        _g = drain.groupby("group")
        dc, di = (_g["d_beta_3"].median().get(k, np.nan) for k in ("coastal", "inland"))
        fc, fi = (_g["d_floor_m"].median().get(k, np.nan) for k in ("coastal", "inland"))
        from scipy.stats import mannwhitneyu

        def _mw(col):
            x = drain.loc[drain["group"] == "coastal", col].dropna()
            y = drain.loc[drain["group"] == "inland", col].dropna()
            if len(x) < 3 or len(y) < 3:
                return np.nan
            return float(mannwhitneyu(x, y, alternative="greater").pvalue)
        p_b3, p_fl = _mw("d_beta_3"), _mw("d_floor_m")
        b3_ok = bool(np.isfinite(dc) and dc > 0 and np.isfinite(p_b3) and p_b3 < 0.05)
        fl_ok = bool(np.isfinite(fc) and fc > 0 and np.isfinite(p_fl) and p_fl < 0.05)
        t3 = b3_ok or fl_ok
    lines = [
        f"(1) step vs trend: {int(c['prefers_drop'].sum())}/{len(c)} coastal and "
        f"{int(i['prefers_drop'].sum())}/{len(i)} inland wells prefer a DROP over a trend "
        f"(any step: {int(c['prefers_step'].sum())}/{len(c)} and "
        f"{int(i['prefers_step'].sum())}/{len(i)}; coastal > inland one-sided Fisher p={p_t1:.4f}) "
        f"-> {'supports' if t1 else 'does not support'}.",
        f"(2) propagation (wells preferring a drop): step date {sd['slope']:+.2f} yr/km (p={sd['p']:.3f}), step size "
        f"{ss['slope']:+.1f} mm/km (p={ss['p']:.3f}) with distance from the shore "
        f"-> {'supports' if t2 else 'does not support'}.",
        (f"(3) drainage about {t0:%Y-%m} ({int(drain['d_beta_3'].notna().sum())} wells fitted "
         f"in both periods): median change in beta_3 coastal {dc:+.4f}, inland {di:+.4f} /month "
         f"(coastal > inland one-sided Mann-Whitney p={p_b3:.3f}); "
         f"implied floor coastal {fc:+.2f} m, inland {fi:+.2f} m deeper (p={p_fl:.3f}) "
         f"-> {'supports' if t3 else 'does not support'}.")
        if drain is not None and not drain.empty else "(3) drainage: not computed.",
    ]
    n = sum([t1, t2, t3])
    lines.append("BREACH VERDICT: " + ("SUPPORTS" if n == 3 else
                                       "DOES NOT SUPPORT" if n == 0 else "MIXED")
                 + f" ({n} of 3 tests point towards a breach).")
    return "\n".join(lines)


def plot_distance_bands(series: pd.DataFrame, bands: pd.DataFrame,
                        long_band: pd.DataFrame, fit_headline: dict,
                        fig_path: Path, band_wells: pd.DataFrame | None = None) -> None:
    """25_19: (a) the yearly mean summer minimum per band (fixed well set, each
    relative to its own mean) with the OLS line through the nearest band; (b)
    the fitted coastal line δ₀·max(1 − d/L, 0) with every band-panel well at
    its distance, coloured by band (records < BAND_FIXED_MIN_YEARS drawn open)."""
    band_rows = bands.reset_index(drop=True)
    cmap = plt.get_cmap("viridis")
    colours = {r.key: cmap(i / max(len(band_rows) - 1, 1) * 0.9)
               for i, r in enumerate(band_rows.itertuples())}
    fig, (ax_a, ax_b) = plt.subplots(2, 1, figsize=(7.5, 9.5), facecolor="white")
    ycol = [c for c in series.columns if c in ("hydro_year", "year")][0]
    for r in band_rows.itertuples():
        s = series[(series["key"] == r.key)].dropna(subset=["mean_summer_min_fixed_rel_m"])
        if s.empty:
            continue
        ax_a.plot(s[ycol], s["mean_summer_min_fixed_rel_m"] * 1000.0, "-o", ms=3.5,
                  lw=1.6, color=colours[r.key],
                  label=f"{r.band} ({r.n_wells_fixed} wells; "
                        f"{r.observed_fixed_mm_yr:+.1f} mm/yr)")
    near = band_rows.iloc[0]
    s0 = series[series["key"] == near["key"]].dropna(subset=["mean_summer_min_fixed_rel_m"])
    if len(s0) >= 3:
        k = np.polyfit(s0[ycol].astype(float), s0["mean_summer_min_fixed_rel_m"] * 1000.0, 1)
        xx = np.array([s0[ycol].min(), s0[ycol].max()], dtype=float)
        ax_a.plot(xx, np.polyval(k, xx), "--", color=colours[near["key"]], lw=1.4,
                  label=f"straight line, {near['band']}")
    ax_a.axvline(SPLIT_HEADLINE_YEAR + 0.5, color="0.5", lw=1.0, ls=":")
    ax_a.text(SPLIT_HEADLINE_YEAR + 0.6, ax_a.get_ylim()[0], f" split {SPLIT_HEADLINE_YEAR}/{SPLIT_HEADLINE_YEAR + 1}",
              fontsize=8.5, color="0.35", va="bottom")
    ax_a.xaxis.set_major_locator(plt.MaxNLocator(integer=True))
    ax_a.set_xlabel("Hydrological year", fontsize=11)
    ax_a.set_ylabel("Summer minimum relative to band mean (mm)", fontsize=11)
    ax_a.set_title("(a) Yearly mean summer minimum by distance band\n(fixed well set)",
                   fontsize=12)
    ax_a.legend(fontsize=8.5, frameon=False, loc="upper right", ncol=2)
    _lo, _hi = ax_a.get_ylim()
    ax_a.set_ylim(_lo, _hi + 0.35 * (_hi - _lo))     # head-room for the legend
    ax_a.tick_params(labelsize=9.5)

    d_all = long_band.groupby("well")["dist_coast_m"].first()
    dd = np.linspace(0.0, float(d_all.max()) * 1.02, 400)
    ax_b.plot(dd, _coastal_term(dd, fit_headline), color="black", lw=1.6,
              label=(f"coastal term, δ₀ {fit_headline['popt'][0]:+.1f} mm/yr, "
                     f"L {fit_headline['popt'][1]:.0f} m"))
    for r in band_rows.itertuples():
        w = [x for x in str(r.wells).split() if x in d_all.index]
        if not w:
            continue
        short = (set(band_wells.loc[band_wells["short_record"], "well"])
                 if band_wells is not None else set())
        wl = [x for x in w if x not in short]
        ws = [x for x in w if x in short]
        ax_b.scatter(d_all[wl], _coastal_term(d_all[wl].values, fit_headline), s=30,
                     color=colours[r.key], edgecolor="black", lw=0.4, zorder=3,
                     label=f"{r.band}: {len(w)} wells ({len(ws)} short), "
                           f"mean {r.coastal_mm_yr:+.1f} mm/yr")
        if ws:
            ax_b.scatter(d_all[ws], _coastal_term(d_all[ws].values, fit_headline), s=46,
                         facecolor="white", edgecolor=colours[r.key], lw=1.6, zorder=3.5)
        if np.isfinite(r.d_hi_m):
            ax_b.axvline(r.d_hi_m, color="0.85", lw=0.8, zorder=0)
    if band_wells is not None and band_wells["short_record"].any():
        ax_b.scatter([], [], s=46, facecolor="white", edgecolor="0.3", lw=1.6,
                     label=f"open marker: record < {BAND_FIXED_MIN_YEARS} years")
    ax_b.set_xlabel("Distance from the shore (m)", fontsize=11)
    ax_b.set_ylabel("Coastal term δ(d) (mm/yr)", fontsize=11)
    ax_b.set_title("(b) Headline coastal line at each well's distance", fontsize=12)
    ax_b.legend(fontsize=8.5, frameon=False, loc="lower right")
    ax_b.tick_params(labelsize=9.5)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


# ── Main ─────────────────────────────────────────────────────────────────────


def memory_covariate_fit(distances: pd.DataFrame, fdec) -> tuple[list[dict], pd.DataFrame]:
    """1.45.0. The headline coastal fit (forest-free and full; linear-capped and exponential, the published p0 and
    bounds) with the common cumulative water balance replaced by a covariate whose memory differs by well
    (fdec.memory_covariates). Does delta_0 survive a climate term that carries each well's own memory?"""
    _f0 = pd.Timestamp(COASTAL_FIT_START)   # 1.48.0 (D-354): the robustness test of the headline is on its window
    specs = {k: v[v["date"] >= _f0] for k, v in
             (("forest_free", load_panel(distances, exclude_forested=True)),
              ("full", load_panel(distances, exclude_forested=False)))}
    shapes = (("linear_capped", model_linear_capped, [-30.0, 1000.0, -5.0], ([-200, 100, -30], [50, 10000, 30])),
              ("exponential", model_exp, [-40.0, 600.0, -5.0], ([-200, 50, -30], [50, 5000, 30])))
    rows, tab = [], []
    for spec, long in specs.items():
        cov = fdec.memory_covariates(sorted(long["well"].unique()), _wb_anomaly())
        have = set(cov["own_ssm_response"])
        L0 = long[long["well"].isin(have)]
        for cname, cmap in [("common_cwb", None)] + list(cov.items()):
            if cmap is None:
                df = build_design(L0, published_covariate())
            else:
                parts = []
                for w, g in L0.groupby("well"):
                    g = g.copy()
                    g["cwb"] = g["date"].map(cmap[w])
                    parts.append(g)
                L = pd.concat(parts).dropna(subset=["h_depth", "cwb", "dist_coast_m"]).copy()
                L["t_years"] = (L["date"] - L["date"].min()).dt.days / 365.25
                L["month"] = L["date"].dt.month
                df = L
            for shape, fn, p0, bd in shapes:
                f = fit_panel(df, fn, p0=p0, bounds=bd, label=f"memcov_{spec}_{cname}_{shape}")
                tab.append({"spec": spec, "covariate": cname, "model": shape, "n_wells": int(df["well"].nunique()),
                            "n_wells_panel": int(long["well"].nunique()), "n_obs": int(f["n"]),
                            "delta_0_mm_yr": float(f["popt"][0]), "delta_0_se": float(f["perr"][0]),
                            "L_m": float(f["popt"][1]), "c_mm_yr": float(f["popt"][2]), "rss": float(f["rss"])})
    T = pd.DataFrame(tab)
    for _, r in T[T["model"] == "linear_capped"].iterrows():
        k = f"memcov_{r['spec']}_{r['covariate']}"
        for col, unit, note in (("delta_0_mm_yr", "mm/yr", "delta_0"), ("delta_0_se", "mm/yr", "its standard error"),
                                ("L_m", "m", "reach L"), ("rss", "m2", "residual sum of squares"),
                                ("n_wells", "wells", "wells with a Model B fit (the panel used)")):
            rows.append({"Parameter": f"{k}_{col}", "Well": "", "Era": "", "Value": float(r[col]), "Unit": unit,
                         "Note": f"25_26 memory-covariate fit (1.45.0): {r['spec']}, {r['covariate']}, linear-capped: {note}."})
    return rows, T


def scrape_free_after_split(long_ff: pd.DataFrame, long_od_ff: pd.DataFrame, cwb: pd.Series,
                            start: str) -> tuple[list[dict], pd.DataFrame]:
    """1.45.0 (D-344's test, Paper C). The headline fit (forest-free panel and the open-dune set; linear-capped, the
    published p0/bounds) on the window from `start` (the 25_20 headline split's after-window), with and without
    every well within SCRAPE_NEAR_BUFFER_M of an April 2015 scrape footprint (SCRAPES_APRIL_2015_KML). Rate at the
    reference distance and its error, as 25_20."""
    from shapely.geometry import Point
    from utils.kml_io import read_kml
    from utils.config import SCRAPES_APRIL_2015_KML, SCRAPE_NEAR_BUFFER_M
    geoms = [read_kml(paths.data_geo(f), quiet=True).to_crs(27700).geometry.union_all() for f in SCRAPES_APRIL_2015_KML]
    loc = long_ff.groupby("well")[["easting", "northing"]].first()
    near = {w for w, r in loc.iterrows() if min(g.distance(Point(r["easting"], r["northing"])) for g in geoms) <= SCRAPE_NEAR_BUFFER_M}
    p0, bd = [-30.0, 1000.0, -5.0], ([-200, 100, -30], [50, 10000, 30])
    rows, tab = [], []
    for spec, long in (("network", long_ff), ("open_dune", long_od_ff)):
        d = build_design(long, cwb)
        d = d[d["date"] >= pd.Timestamp(start)]
        for variant, sub in (("all", d), ("no_scrape_near", d[~d["well"].isin(near)])):
            f = fit_panel(sub, model_linear_capped, p0=p0, bounds=bd, label=f"scrapefree_{spec}_{variant}")
            ref = delta_at_distance(f, model_linear_capped, COASTAL_REFERENCE_DISTANCE_M)
            r = {"spec": spec, "variant": variant, "start": start, "n_wells": int(sub["well"].nunique()),
                 "n_obs": int(f["n"]), "delta_0_mm_yr": float(f["popt"][0]), "delta_0_se": float(f["perr"][0]),
                 "L_m": float(f["popt"][1]), "rate_ref_mm_yr": float(ref["value"]),
                 "rate_ref_se": float(ref["se"]) if ref["se"] is not None else np.nan,
                 "wells_dropped": " ".join(sorted(near & set(long["well"]))) if variant != "all" else ""}
            tab.append(r)
            for k, u in (("rate_ref_mm_yr", "mm/yr"), ("rate_ref_se", "mm/yr"), ("L_m", "m"), ("n_wells", "wells")):
                rows.append({"Parameter": f"scrapefree_{spec}_{variant}_{k}", "Well": "", "Era": "", "Value": r[k], "Unit": u,
                             "Note": f"25_27 (1.45.0): {spec}, {variant.replace('_', ' ')}, from {start[:7]}: {k} "
                                     f"(rate at {COASTAL_REFERENCE_DISTANCE_M:g} m; buffer {SCRAPE_NEAR_BUFFER_M:g} m from the April 2015 scrapes)."})
    rows.append({"Parameter": "scrapefree_n_wells_near", "Well": "", "Era": "", "Value": float(len(near & set(long_ff["well"]))),
                 "Unit": "wells", "Note": f"25_27 (1.45.0): headline-panel wells within {SCRAPE_NEAR_BUFFER_M:g} m of an April 2015 scrape."})
    return rows, pd.DataFrame(tab)


def plot_band_decline(fig_path) -> None:
    """1.52.0 (J-42; Martin's review note b0064: "I think this would be better as a graph"). The decline from 2010 by
    distance band, in the summer minimum (25_17) and the mean spring level (25_17c), each band's slope with +/-1 SE,
    beside the coastal term of the fit from 2010 read at the band's wells."""
    sm = pd.read_csv(paths.OUT_25_DISTANCE_BANDS)
    sp = pd.read_csv(paths.OUT_25_DISTANCE_BANDS_SPRING)
    sm, sp = sm[sm["spec"] == "network"], sp[sp["spec"] == "network"]
    x = (sm["d_lo_m"] + sm["d_hi_m"].clip(upper=sm["d_lo_m"].max() + 600)) / 2
    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    ax.errorbar(x - 25, sm["observed_mm_yr"], yerr=sm["observed_se_mm_yr"], fmt="o-", color="tab:blue", capsize=3,
                label="observed, summer minimum")
    xs = (sp["d_lo_m"] + sp["d_hi_m"].clip(upper=sp["d_lo_m"].max() + 600)) / 2
    ax.errorbar(xs + 25, sp["observed_mm_yr"], yerr=sp["observed_se_mm_yr"], fmt="s-", color="tab:green", capsize=3,
                label="observed, mean spring level")
    ax.plot(x, sm["coastal_mm_yr"], "k--", marker="^", label="coastal term of the fit from 2010")
    ax.axhline(0, color="0.5", lw=0.8)
    ax.set_xticks(x); ax.set_xticklabels(sm["band"], fontsize=9)
    for xi, n in zip(x, sm["n_wells"]):
        ax.annotate(f"n={int(n)}", (xi, ax.get_ylim()[0]), xytext=(0, 4), textcoords="offset points", ha="center", fontsize=8)
    ax.set_xlabel("Distance from the shore"); ax.set_ylabel("Decline from 2010 (mm/yr; negative = falling)")
    ax.set_title("The decline by distance from the shore since 2010, and the coastal term", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(fig_path, dpi=200); plt.close(fig)


def plot_recharge_shift(R: pd.DataFrame, fig_path) -> None:
    """1.51.0 (Martin: "They need to be averaged"). (a) The group averages: each group's geometric mean of the beta_1
    ratio (after the fall over before it) with its 95% bootstrap interval over wells, for both later windows, and the
    forest over the open; (b) the wells behind them against distance from the plantation edge, 2010-2014."""
    V = R.attrs.get("groups", {})
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 4.9), gridspec_kw={"width_ratios": [1, 1.3]})
    labels = {"post": "2010-2014", "late": "2015-Nov 2017"}
    for i, tag in enumerate(("post", "late")):
        g = V.get(tag)
        if not g:
            continue
        for k, (key, col, lab) in enumerate((("forest", "darkgreen", "inside the plantation"), ("open", "goldenrod", "open ground"))):
            x = i + (k - 0.5) * 0.28
            m, lo, hi = g[f"gmean_{key}"], g[f"gmean_{key}_lo"], g[f"gmean_{key}_hi"]
            ax[0].errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt="o", ms=9, color=col, capsize=5, lw=2,
                           label=lab if i == 0 else None)
            ax[0].annotate(f"{m:.2f}", (x, hi), textcoords="offset points", xytext=(0, 4), ha="center", fontsize=8)
        ax[0].text(i, ax[0].get_ylim()[0] if False else 0.66, f"forest/open {g['forest_over_open']:.2f}\n"
                   f"({g['forest_over_open_lo']:.2f}-{g['forest_over_open_hi']:.2f}); p {g['p']:.3f}",
                   ha="center", fontsize=8)
    ax[0].axhline(1, color="k", lw=0.8)
    ax[0].set_xticks([0, 1]); ax[0].set_xticklabels([f"{labels['post']}\nagainst 2005-mid 2009", f"{labels['late']}\nagainst 2005-mid 2009"])
    ax[0].set_ylim(0.6, 1.6); ax[0].set_ylabel("beta_1 after / before (geometric mean, 95% interval)")
    ax[0].set_title("(a) Recharge per unit of rain after the fall, by group", fontsize=9)
    ax[0].legend(fontsize=8, loc="upper left"); ax[0].grid(alpha=0.3, axis="y")
    U = R.dropna(subset=["ratio_post"])
    for forest, col in ((True, "darkgreen"), (False, "goldenrod")):
        Vw = U[U["in_forest"] == forest]
        x = Vw["dist_forest_edge_m"] * (-1 if forest else 1)
        ax[1].errorbar(x, Vw["ratio_post"], yerr=[Vw["ratio_post"] - Vw["ratio_post_lo"], Vw["ratio_post_hi"] - Vw["ratio_post"]],
                       fmt="o", color=col, ecolor=col, alpha=0.6, capsize=2)
    ax[1].axhline(1, color="k", lw=0.8); ax[1].axvline(0, color="grey", lw=0.8, ls="--"); ax[1].set_yscale("log")
    ax[1].set_xlabel("Distance from the plantation edge (m; negative = inside)"); ax[1].set_ylabel("beta_1 after / before, per well")
    ax[1].set_title("(b) The wells behind (a), 2010-2014, each with its own 95% interval", fontsize=9); ax[1].grid(alpha=0.3)
    fig.tight_layout(); fig.savefig(fig_path, dpi=200); plt.close(fig)


def plot_drawdown_source(M: pd.DataFrame, G: pd.DataFrame, W: pd.DataFrame, dist: pd.DataFrame, fig_path) -> None:
    """1.49.0 (Martin: "if we find the source of this drawdown, where it's coming from"). (a) Map: BIC of a diffusive
    arrival from each free point, less the null's (one drop everywhere at once; negative = the point explains the
    timing better), with the shoreline, the plantation boundary and the wells sized by the excess that drained.
    (b) The drained excess against distance from the plantation edge and from the shore."""
    import json
    from shapely.geometry import shape
    fig, ax = plt.subplots(1, 2, figsize=(12.5, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
    P = G.pivot(index="N", columns="E", values="dbic_vs_null")
    # 1.52.0 (J-42): a sequential scale over the grid's own range; a diverging one centred on zero read as one colour
    # when every point is worse than the single drop.
    lo_, hi_ = float(np.nanmin(P.values)), float(np.nanmax(P.values))
    cf = ax[0].contourf(P.columns, P.index, P.values, levels=np.linspace(lo_, hi_, 16), cmap="viridis_r")
    fig.colorbar(cf, ax=ax[0], format="%.1f", label="BIC less the single drop's (higher = worse; " + ("all points worse" if lo_ > 0 else "below 0 = better") + ")")
    for path, kw in ((paths.DATA_FOREST_BOUNDARY, {"color": "darkgreen", "lw": 2.0, "label": "plantation boundary"}),
                     (paths.DATA_COASTLINE_HWM, {"color": "navy", "lw": 1.6, "label": "high-water mark"})):
        for f in json.loads(path.read_text())["features"]:
            g = shape(f["geometry"])
            for part in getattr(g, "geoms", [g]):
                xy = np.asarray(part.exterior.coords if hasattr(part, "exterior") else part.coords)
                ax[0].plot(xy[:, 0], xy[:, 1], **kw); kw = {k: v for k, v in kw.items() if k != "label"}
    xy = dist.loc[W["well"], ["E", "N"]].values
    ax[0].scatter(xy[:, 0], xy[:, 1], s=20 + 400 * W["A_null_m"].clip(lower=0), facecolor="orange", edgecolor="k", lw=0.5,
                  zorder=3, label="well (size = excess drained)")
    pt = M[M["model"] == "point"].iloc[0]
    ax[0].plot(pt["E"], pt["N"], "k*", ms=14, zorder=4, label=f"best free point (dBIC {pt['dbic_vs_null']:+.1f})")
    ax[0].set_xlim(P.columns.min(), P.columns.max()); ax[0].set_ylim(P.index.min(), P.index.max())
    ax[0].set_aspect("equal"); ax[0].set_xlabel("Easting (m, OSGB36)"); ax[0].set_ylabel("Northing (m, OSGB36)")
    ax[0].legend(loc="lower left", fontsize=7.5)
    lines = M[M["model"] == "line"].set_index("source")["dbic_vs_null"]
    ax[0].set_title("(a) Where a source would explain the timing\n" + ", ".join(f"{_fdec_label.get(k, k.replace('_', ' '))} {v:+.1f}" for k, v in lines.items())
                    + " (BIC less the null's)", fontsize=9)
    for c, col, lab in (("dist_forest_edge_m", "darkgreen", "plantation edge"), ("dist_coast_m", "navy", "shore")):
        ax[1].scatter(W[c], W["A_null_m"], color=col, s=28, alpha=0.8, label=f"distance from the {lab}")
    ax[1].set_xlabel("Distance (m)"); ax[1].set_ylabel("Excess that drained in 2009-10 (m)")
    ax[1].legend(fontsize=8); ax[1].grid(alpha=0.3)
    ax[1].set_title("(b) The excess against distance from the plantation edge and the shore", fontsize=9)
    fig.tight_layout(); fig.savefig(fig_path, dpi=200); plt.close(fig)


def plot_fall_decomposition(T: pd.DataFrame, fig_path) -> None:
    """1.45.0 (Paper C Figures 3-4). (a) The early excess of each well against distance from the shore, coloured by
    the well's beta_3, with the OLS line on distance; (b) the half-way date of the residual against distance, with
    the delays a boundary propagating inland would show (FALL_DIFFUSION_DELAY_YR) drawn from the shore-most date."""
    from utils.config import FALL_DIFFUSION_DELAY_YR
    U = T[~T["degenerate"].astype(bool)]
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
    sc = ax[0].scatter(U["dist_coast_m"], U["early_excess_m"], c=U["beta_3"], cmap="viridis", s=36, edgecolor="k", lw=0.4)
    b = np.polyfit(U["dist_coast_m"], U["early_excess_m"], 1)
    xx = np.linspace(0, U["dist_coast_m"].max(), 50)
    ax[0].plot(xx, np.polyval(b, xx), color="0.3", lw=1)
    ax[0].axhline(0, color="0.6", lw=0.6)
    for w, r in U.iterrows():
        if r["dist_coast_m"] < 300 or r["early_excess_m"] > 0.42:
            ax[0].annotate(w.upper(), (r["dist_coast_m"], r["early_excess_m"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
    fig.colorbar(sc, ax=ax[0], label="β₃ (month⁻¹)")
    ax[0].set_xlabel("Distance from the eroding shoreline (m)")
    ax[0].set_ylabel("Early excess, 2006–08 minus 2012–23 (m)")
    ax[0].set_title("(a) What each well's own model cannot hold up", fontsize=10)
    v = U.dropna(subset=["t_half_decimal"])
    ax[1].scatter(v["dist_coast_m"], v["t_half_decimal"], s=36, color="C0", edgecolor="k", lw=0.4, label="half-way date")
    if len(v) > 2:
        b2 = np.polyfit(v["dist_coast_m"], v["t_half_decimal"], 1)
        ax[1].plot(xx, np.polyval(b2, xx), color="C0", lw=1, label="fitted drift")
        t0 = float(np.polyval(b2, 0.0))
        d = [0.0] + sorted(FALL_DIFFUSION_DELAY_YR)
        ax[1].plot(d, [t0] + [t0 + FALL_DIFFUSION_DELAY_YR[k] for k in sorted(FALL_DIFFUSION_DELAY_YR)], "--", color="C3",
                   label="a front propagating inland")
    ax[1].set_xlabel("Distance from the eroding shoreline (m)")
    ax[1].set_ylabel("Year")
    ax[1].set_title("(b) When the excess drained", fontsize=10)
    ax[1].legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)

def main() -> None:
    banner("25", "Coastal Gradient Analysis", version=__version__)
    paths.make_all_dirs()
    paths.DIR_25.mkdir(parents=True, exist_ok=True)

    print("\n" + "=" * 72)
    print(" Script 25 — Coastal-retreat gradient analysis")
    print("=" * 72)

    # ── Load distance CSV ──
    if not paths.DATA_DIST_COAST.exists():
        raise FileNotFoundError(
            f"Distance-to-coast CSV not found: {paths.DATA_DIST_COAST}\n"
            "See data/COASTLINE_PROVENANCE.md for how to regenerate from "
            "OS Open Map Local TidalBoundary.")
    distances = pd.read_csv(paths.DATA_DIST_COAST).rename(columns={"Name": "well"})
    distances["well"] = distances["well"].str.strip().str.lower()
    print(f"\n  Distance source: {paths.DATA_DIST_COAST.name}  "
          f"({len(distances)} wells, "
          f"d range {distances['dist_coast_m'].min():.0f}–"
          f"{distances['dist_coast_m'].max():.0f} m)")

    cwb = published_covariate()

    # ── Fits ──
    # 1.48.0 (D-354, Martin 2026-11-30: "yes move to the 2010 window"): every headline fit, and everything built on it,
    # starts at COASTAL_FIT_START (= RECORD_FIT_START, D-347). On the whole record the fitted reach (~900 m) is the
    # footprint of the 2009-10 fall. The whole-record panels (*_rec) are kept for the analyses whose subject is the
    # window or the step: the window sweep, the rolling windows, the before/after-2011 split and the step tests.
    _fit0 = pd.Timestamp(COASTAL_FIT_START)
    print(f"\n  Fitting [1/4] Full network (from {_fit0:%Y-%m}) ...")
    long_full = load_panel(distances, exclude_forested=False)
    long_full_rec, long_full = long_full, long_full[long_full["date"] >= _fit0]
    df_full = build_design(long_full, cwb)
    fit_full_l = fit_panel(df_full, model_linear_capped,
                            p0=[-30.0, 1000.0, -5.0],
                            bounds=([-200, 100, -30], [50, 10000, 30]),
                            label="full_lincap")
    fit_full_e = fit_panel(df_full, model_exp,
                            p0=[-40.0, 600.0, -5.0],
                            bounds=([-200, 50, -30], [50, 5000, 30]),
                            label="full_exp")

    print("  Fitting [2/4] Forest-free network ...")
    long_ff = load_panel(distances, exclude_forested=True)
    long_ff_rec, long_ff = long_ff, long_ff[long_ff["date"] >= _fit0]
    df_ff = build_design(long_ff, cwb)
    fit_ff_l = fit_panel(df_ff, model_linear_capped,
                          p0=[-30.0, 1000.0, -5.0],
                          bounds=([-200, 100, -30], [50, 10000, 30]),
                          label="ff_lincap")
    # 1.32.0 (T-96): the raw-series collinearity report9 §4.10.3 quotes beside
    # the demeaned VIF; carried on the headline fit so build_report_numbers
    # emits it in the same far_field_* group.
    fit_ff_l["c_r2_raw_series"], fit_ff_l["c_vif_raw_series"] = raw_series_time_vif(long_ff)
    fit_ff_e = fit_panel(df_ff, model_exp,
                          p0=[-40.0, 600.0, -5.0],
                          bounds=([-200, 50, -30], [50, 5000, 30]),
                          label="ff_exp")

    print("  Fitting [3/4] C3 only (c fixed to forest-free network) ...")
    long_c3 = load_panel(distances, restrict_cluster=3)
    long_c3_rec, long_c3 = long_c3, long_c3[long_c3["date"] >= _fit0]
    df_c3 = build_design(long_c3, cwb)
    c_fix_l = float(fit_ff_l["popt"][2])
    c_fix_e = float(fit_ff_e["popt"][2])
    fit_c3_l = fit_panel(df_c3, model_linear_capped,
                          p0=[-30.0, 1000.0],
                          bounds=([-200, 100], [50, 10000]),
                          c_fixed=c_fix_l, label="c3_lincap_cfix")
    fit_c3_e = fit_panel(df_c3, model_exp,
                          p0=[-40.0, 600.0],
                          bounds=([-200, 50], [50, 5000]),
                          c_fixed=c_fix_e, label="c3_exp_cfix")

    # ── Fits [4/4] Canopy-controlled full network ──
    # The forest-free and C3-only panels test the canopy confound by REMOVING
    # wells; this tests it by MEASURING it, on the whole network.  in_forest is
    # land cover, not cluster membership, so a well under pine that clusters
    # with the dune is treated as forested here and is not in either of the
    # subsets above.  The canopy x time coefficient is the extra drift under
    # canopy net of distance to the coast; delta_0 is then the coastal gradient
    # with that drift already removed rather than with the forested wells
    # dropped.
    print("  Fitting [4/4] Full network, canopy controlled ...")
    fit_full_l_can = fit_panel(df_full, model_linear_capped,
                               p0=[-30.0, 1000.0, -5.0],
                               bounds=([-200, 100, -30], [50, 10000, 30]),
                               label="full_lincap_canopy", forest_term=True)
    fit_full_e_can = fit_panel(df_full, model_exp,
                               p0=[-40.0, 600.0, -5.0],
                               bounds=([-200, 50, -30], [50, 5000, 30]),
                               label="full_exp_canopy", forest_term=True)

    # ── Print summary to console ──
    print("\n  Fitted parameters (linear-capped form):")
    print(f"    {'Source':<14} {'δ₀ (mm/yr)':>14} {'L (m)':>10} {'c (mm/yr)':>14}")
    for name, fit in [("Full",         fit_full_l),
                       ("Forest-free",  fit_ff_l),
                       ("C3 only",      fit_c3_l),
                       ("Full +canopy", fit_full_l_can)]:
        d0 = fit["popt"][0]; L = fit["popt"][1]
        c = (fit["c_fixed"] if fit["c_fixed"] is not None
              else fit["popt"][2])
        print(f"    {name:<14} {d0:>+7.2f} ± {fit['perr'][0]:.2f}"
              f"   {L:>4.0f} ± {fit['perr'][1]:.0f}"
              f"   {c:>+7.2f}")
    print(f"    canopy x time drift = "
          f"{fit_full_l_can['beta_forest_mm_yr']:+.2f} "
          f"± {fit_full_l_can['beta_forest_se_mm_yr']:.2f} mm/yr "
          f"(extra fall under pine, net of distance to the coast; "
          f"well-clustered SE)")

    delta_aic = fit_ff_e["aic"] - fit_ff_l["aic"]
    print(f"\n  ΔAIC (forest-free, exp − lin-cap) = {delta_aic:+.1f}  "
          f"({'lin-cap preferred' if delta_aic > 0 else 'exp preferred'})")

    # ── Matched-window sensitivity — REPORTED ONLY, NOT ADOPTED ──
    # The headline δ₀ and L above are the published values and are not
    # refitted here.  This table exists so the effect of a matched-window
    # refit on them is visible before anyone decides to take one.
    print("\n  Matched-window sensitivity (reported only, not adopted) ...")
    mw = matched_window_sensitivity(
        df_ff, cwb, model_linear_capped,
        p0=[-30.0, 1000.0, -5.0],            # as the headline fit above
        bounds=([-200, 100, -30], [50, 10000, 30]))
    mw.to_csv(paths.OUT_25_MATCHED_WINDOW_SENS, index=False)
    for _, r in mw.iterrows():
        print(f"    {r['subset']:<13} n_wells={r['n_wells']:>3d}  "
              f"δ₀={r['delta_0_mm_yr']:+7.2f} ± {r['delta_0_se']:.2f}  "
              f"L={r['L_m']:6.0f} ± {r['L_se']:.0f}  "
              f"c={r['c_mm_yr']:+6.2f} ± {r['c_se']:.2f}  "
              f"β_cwb·dCWB/dt={r['climate_cwb_mm_yr']:+5.2f}  "
              f"sum={r['identified_sum_mm_yr']:+6.2f}")
    warn("25_11 is a sensitivity: nothing downstream reads it and the "
         "published δ₀ / L are unchanged")

    # ── Fit-window sensitivity sweep (25_12) ──
    # 25_11 varies the WELL SET; this varies the WINDOW with the well set
    # held fixed, which is the axis that actually moves c. Reported beside
    # the observed far-field trend so the constant can be judged against an
    # observable instead of being asserted meaningless.
    step("Fit-window sensitivity sweep")
    sweep = window_sweep(
        {"forest_free": long_ff_rec, "c3_only": long_c3_rec},   # 1.48.0: the sweep's subject is the window
        cwb, model_linear_capped,
        p0=[-30.0, 1000.0, -5.0],
        bounds=([-200, 100, -30], [50, 10000, 30]))
    sweep.to_csv(paths.OUT_25_WINDOW_SWEEP, index=False)
    saved(paths.OUT_25_WINDOW_SWEEP.name)
    plot_window_sweep(sweep, paths.OUT_25_WINDOW_SWEEP_FIG)
    saved(paths.OUT_25_WINDOW_SWEEP_FIG.name)
    _usable = sweep[sweep["usable"]] if not sweep.empty else sweep
    if len(_usable):
        _ff = _usable[_usable["spec"] == "forest_free"]
        if len(_ff):
            warn(f"c spans {_ff['c_mm_yr'].min():+.2f} to "
                 f"{_ff['c_mm_yr'].max():+.2f} mm/yr on the forest-free panel "
                 "with the well set unchanged — it is a property of the fit "
                 "window, not a rate, and is not quoted as one")

    # ── Fixed-length rolling-window sweep (25_13) ──
    # 25_12 above pins the window end and moves the start, so the window also
    # shortens as the start moves later: position and length are varied
    # together.  This holds the length fixed and slides the whole window,
    # repeating the slide at each length in ROLLING_WINDOW_YEARS, so the two
    # can be told apart.  Reuses the forest-free panel already loaded above;
    # the CWB term is carried beside c because only their sum is identified.
    step("Fixed-length rolling-window sweep")
    rolling = rolling_window_sweep(
        {"forest_free": long_ff_rec},        # 1.48.0: whole record, the rolling windows' subject
        cwb, model_linear_capped,
        p0=[-30.0, 1000.0, -5.0],            # as the headline fit above
        bounds=([-200, 100, -30], [50, 10000, 30]))
    rolling.to_csv(paths.OUT_25_ROLLING_WINDOW, index=False)
    saved(paths.OUT_25_ROLLING_WINDOW.name)
    plot_rolling_window(rolling, paths.OUT_25_ROLLING_WINDOW_FIG)
    saved(paths.OUT_25_ROLLING_WINDOW_FIG.name)
    warn("25_13 is a sensitivity: nothing downstream reads it and the "
         "published δ₀ / L / c are unchanged")

    # ── MAM-only sensitivity fits (panel refit on Mar–May rows only) ──
    # The HEADLINE gradient is the all-season fit above; these MAM-restricted
    # refits are a SENSITIVITY, appended to 25_01 beside the all-season rows.
    # Restricting to Mar–May drops the panel to ≈¼ of its rows and collapses the
    # month fixed effects from 11 dummies to 2, so δ₀ SE roughly doubles and L
    # loosens considerably — expected sampling behaviour, not a seasonal finding.
    # (Whether the gradient is genuinely seasonal is better answered by a
    # season × δ(d)·t interaction on the full panel — see the build design; not
    # in this build.)
    print("\n  Fitting MAM-only sensitivity (Mar–May rows) ...")
    df_full_mam = df_full[df_full["month"].isin(SPRING_MONTHS)].copy()
    df_ff_mam = df_ff[df_ff["month"].isin(SPRING_MONTHS)].copy()
    df_c3_mam = df_c3[df_c3["month"].isin(SPRING_MONTHS)].copy()
    fit_full_l_mam = fit_panel(df_full_mam, model_linear_capped,
                               p0=[-30.0, 1000.0, -5.0],
                               bounds=([-200, 100, -30], [50, 10000, 30]),
                               label="full_lincap_mam")
    fit_full_e_mam = fit_panel(df_full_mam, model_exp,
                               p0=[-40.0, 600.0, -5.0],
                               bounds=([-200, 50, -30], [50, 5000, 30]),
                               label="full_exp_mam")
    fit_ff_l_mam = fit_panel(df_ff_mam, model_linear_capped,
                             p0=[-30.0, 1000.0, -5.0],
                             bounds=([-200, 100, -30], [50, 10000, 30]),
                             label="ff_lincap_mam")
    fit_ff_e_mam = fit_panel(df_ff_mam, model_exp,
                             p0=[-40.0, 600.0, -5.0],
                             bounds=([-200, 50, -30], [50, 5000, 30]),
                             label="ff_exp_mam")
    c_fix_l_mam = float(fit_ff_l_mam["popt"][2])
    c_fix_e_mam = float(fit_ff_e_mam["popt"][2])
    fit_c3_l_mam = fit_panel(df_c3_mam, model_linear_capped,
                             p0=[-30.0, 1000.0],
                             bounds=([-200, 100], [50, 10000]),
                             c_fixed=c_fix_l_mam, label="c3_lincap_cfix_mam")
    fit_c3_e_mam = fit_panel(df_c3_mam, model_exp,
                             p0=[-40.0, 600.0],
                             bounds=([-200, 50], [50, 5000]),
                             c_fixed=c_fix_e_mam, label="c3_exp_cfix_mam")
    print(f"    forest-free lin-cap MAM: δ₀={fit_ff_l_mam['popt'][0]:+.2f} "
          f"± {fit_ff_l_mam['perr'][0]:.2f} mm/yr, "
          f"L={fit_ff_l_mam['popt'][1]:.0f} ± {fit_ff_l_mam['perr'][1]:.0f} m "
          f"(all-season headline: δ₀={fit_ff_l['popt'][0]:+.2f} "
          f"± {fit_ff_l['perr'][0]:.2f}, L={fit_ff_l['popt'][1]:.0f})")

    # ── Parameters table (all-season headline + MAM-only sensitivity) ──
    # All-season rows first (byte-identical to the committed table); the six
    # MAM-only sensitivity rows are appended after them.
    fits = {
        ("full", "linear_capped"):         fit_full_l,
        ("full", "exponential"):           fit_full_e,
        ("forest_free", "linear_capped"):  fit_ff_l,
        ("forest_free", "exponential"):    fit_ff_e,
        ("c3_only", "linear_capped_cfix"): fit_c3_l,
        ("c3_only", "exponential_cfix"):   fit_c3_e,
        # Canopy-controlled full network. AIC is NOT comparable with the rows
        # above: these carry one more absorbed regressor and k counts only the
        # non-linear parameters.
        ("full_canopy", "linear_capped"):  fit_full_l_can,
        ("full_canopy", "exponential"):    fit_full_e_can,
        ("full_mam", "linear_capped"):         fit_full_l_mam,
        ("full_mam", "exponential"):           fit_full_e_mam,
        ("forest_free_mam", "linear_capped"):  fit_ff_l_mam,
        ("forest_free_mam", "exponential"):    fit_ff_e_mam,
        ("c3_only_mam", "linear_capped_cfix"): fit_c3_l_mam,
        ("c3_only_mam", "exponential_cfix"):   fit_c3_e_mam,
    }
    # Which decay function produced each row, so the reference-distance trend
    # is evaluated with the right form rather than inferred from the label.
    decay_funcs = {k: (model_linear_capped if k[1].startswith("linear")
                       else model_exp) for k in fits}
    params = build_fit_parameters_table(fits, decay_funcs)
    params.to_csv(paths.OUT_25_FIT_PARAMETERS, index=False)

    # ── Headline at the reference distance (D-047) ──
    # The headline is the fitted trend where the network has wells, not the
    # d = 0 amplitude. Guard it: if a change to the well set ever leaves the
    # reference distance outside the observed range the number silently becomes
    # an extrapolation again, which is the failure this convention exists to
    # prevent.
    _d_min = float(long_ff["dist_coast_m"].min())
    if COASTAL_REFERENCE_DISTANCE_M < _d_min:
        warn(f"COASTAL_REFERENCE_DISTANCE_M = "
             f"{COASTAL_REFERENCE_DISTANCE_M:.0f} m is INSIDE the nearest "
             f"forest-free well at {_d_min:.0f} m — the headline is an "
             f"extrapolation. Move the constant or explain why not.")
    _ref_l = delta_at_distance(fit_ff_l, model_linear_capped,
                               COASTAL_REFERENCE_DISTANCE_M)
    _ref_e = delta_at_distance(fit_ff_e, model_exp,
                               COASTAL_REFERENCE_DISTANCE_M)
    _d0_l = float(fit_ff_l["popt"][0])
    _d0_e = float(fit_ff_e["popt"][0])
    print(f"\n  Headline coast-edge trend at "
          f"{COASTAL_REFERENCE_DISTANCE_M:.0f} m "
          f"(nearest forest-free well {_d_min:.0f} m):")
    print(f"    lin-cap {_ref_l['value']:+7.2f}"
          + (f" ± {_ref_l['se']:.2f}" if _ref_l["se"] is not None else "")
          + f"   exp {_ref_e['value']:+7.2f}"
          + (f" ± {_ref_e['se']:.2f}" if _ref_e["se"] is not None else ""))
    print(f"    form spread {abs(_ref_e['value'] - _ref_l['value']):.2f} mm/yr "
          f"here against {abs(_d0_e - _d0_l):.2f} at d=0 — the headline is "
          f"quoted where the forms agree and the data constrains them")

    # ── Season × δ(d)·t interaction test (is the gradient itself seasonal?) ──
    # One model on the full forest-free panel: δ(d)·t·(1 + γ·spring).  γ is the
    # fractional change in the gradient drift rate in Mar–May; H0: γ = 0
    # (season-independent, the headline assumption).  This is the clean single-
    # model test the build design flagged — an actual p-value, not two subset
    # fits with overlapping CIs.
    print("\n  Season × gradient interaction test (forest-free panel) ...")
    si_lincap = fit_season_interaction(
        df_ff, model_linear_capped,
        p0=[fit_ff_l["popt"][0], fit_ff_l["popt"][1], fit_ff_l["popt"][2], 0.0],
        bounds=([-200, 100, -30, -3.0], [50, 10000, 30, 3.0]),
        label="forest_free_lincap")
    si_exp = fit_season_interaction(
        df_ff, model_exp,
        p0=[fit_ff_e["popt"][0], fit_ff_e["popt"][1], fit_ff_e["popt"][2], 0.0],
        bounds=([-200, 50, -30, -3.0], [50, 5000, 30, 3.0]),
        label="forest_free_exp")
    si_rows = []
    for si, model in [(si_lincap, "linear_capped"), (si_exp, "exponential")]:
        seasonal = (np.isfinite(si["gamma_p"]) and si["gamma_p"] < 0.05)
        si_rows.append({
            "source": "forest_free",
            "model": model,
            "n_obs": si["n"],
            "delta_0_mm_yr": round(float(si["popt"][0]), 2),
            "L_m": round(float(si["popt"][1]), 0),
            "c_mm_yr": round(float(si["popt"][2]), 2),
            "gamma_spring_modulation": round(si["gamma"], 3),
            "gamma_se": round(si["gamma_se"], 3),
            "gamma_t": (round(si["gamma_t"], 2)
                        if np.isfinite(si["gamma_t"]) else None),
            "gamma_p": (round(si["gamma_p"], 4)
                        if np.isfinite(si["gamma_p"]) else None),
            "gradient_seasonal_at_0.05": ("yes" if seasonal else "no"),
            "interpretation": (
                "gamma = fractional change in the coastal-gradient drift rate "
                "in Mar-May vs the rest of the year; H0: gamma=0 "
                "(season-independent). gamma>0 = steeper gradient in spring."),
        })
    pd.DataFrame(si_rows).to_csv(paths.OUT_25_SEASON_INTERACTION, index=False)
    for si, model in [(si_lincap, "lin-cap"), (si_exp, "exp")]:
        print(f"    [{model}] γ = {si['gamma']:+.3f} ± {si['gamma_se']:.3f}  "
              f"(t = {si['gamma_t']:+.2f}, p = {si['gamma_p']:.4f})  →  "
              f"gradient {'IS' if (np.isfinite(si['gamma_p']) and si['gamma_p']<0.05) else 'is NOT'} "
              f"seasonal at 0.05")

    # ── Climate-covariate specification range (25_15, W136) ──
    # How far the published δ₀ and L depend on the CHOICE of climate covariate,
    # measured on the specification the documents quote (forest-free,
    # linear-capped, all-season). The published covariate is the fading
    # memory of D-395. The point is that the spread is now a committed
    # number that moves with the fit, instead of a working-note table that went
    # stale on every run and that no gate could see.
    print("\n  Climate-covariate specification range (forest-free lin-cap) ...")
    cov_range = covariate_specification_range(
        long_ff, model_linear_capped,
        p0=[-30.0, 1000.0, -5.0],
        bounds=([-200, 100, -30], [50, 10000, 30]),
        spec_label="forest_free_linear_capped")
    if cov_range is None or cov_range.empty:
        raise RuntimeError(
            "covariate_specification_range() produced no rows; "
            f"{paths.OUT_25_COVARIATE_SPEC_RANGE.name} has been LEFT ALONE.")
    cov_range.to_csv(paths.OUT_25_COVARIATE_SPEC_RANGE, index=False)
    saved(paths.OUT_25_COVARIATE_SPEC_RANGE.name)

    # ── Leave-one-out leverage of delta_0 on the headline panel (D-046) ──
    # The same p0/bounds as the headline call above, passed through unchanged.
    print("\n  Leave-one-out leverage of δ₀ (forest-free lin-cap) ...")
    loo = delta0_leave_one_out(df_ff, fit_ff_l, model_linear_capped,
                               p0=[-30.0, 1000.0, -5.0],
                               bounds=([-200, 100, -30], [50, 10000, 30]),
                               d_ref=COASTAL_REFERENCE_DISTANCE_M)
    loo.to_csv(paths.OUT_25_DELTA0_LOO, index=False)
    saved(paths.OUT_25_DELTA0_LOO.name)
    plot_delta0_leave_one_out(loo, paths.OUT_25_DELTA0_LOO_FIG)
    saved(paths.OUT_25_DELTA0_LOO_FIG.name)
    # 1.36.0: the same for the exponential form, for its well-basis SEs (D-147)
    loo_exp = delta0_leave_one_out(df_ff, fit_ff_e, model_exp,
                                   p0=[-40.0, 600.0, -5.0],
                                   bounds=([-200, 50, -30], [50, 5000, 30]),
                                   d_ref=COASTAL_REFERENCE_DISTANCE_M)
    _le = loo_summary(loo_exp, COASTAL_REFERENCE_DISTANCE_M)
    print(f"    exponential: {len(loo_exp)} refits in {loo_exp.attrs['elapsed_s']:.0f} s; well-basis SE "
          f"L {_le['L_well_basis_se_m']:.0f} m (fitted {fit_ff_e['perr'][1]:.0f}), "
          f"δ₀ {_le['delta0_well_basis_se_mm_yr']:.2f}, c {_le['c_far_well_basis_se_mm_yr']:.2f} mm/yr")
    _ls = loo_summary(loo, COASTAL_REFERENCE_DISTANCE_M)
    print(f"    {len(loo)} refits in {loo.attrs['elapsed_s']:.0f} s; highest leverage "
          f"{_ls['delta0_loo_max_well']} ({_ls['delta0_loo_max_well_dist_m']:.0f} m): "
          f"δ₀ shifts {_ls['delta0_loo_max_shift_mm_yr']:+.2f} mm/yr when withheld "
          f"(next {_ls['delta0_loo_second_well']} {_ls['delta0_loo_second_shift_mm_yr']:+.2f}); "
          f"well-basis SE {_ls['delta0_well_basis_se_mm_yr']:.2f} against fitted "
          f"{loo.attrs['delta_0_headline_se']:.2f}; reference rate SE "
          f"{_ls['delta_ref_well_basis_se_mm_yr']:.2f}, L SE {_ls['L_well_basis_se_m']:.0f} m")
    _lo = cov_range[cov_range["covariate"] == "specification_range_min"].iloc[0]
    _hi = cov_range[cov_range["covariate"] == "specification_range_max"].iloc[0]
    print(f"    δ₀ spans {_lo['delta_0_mm_yr']:+.2f} to "
          f"{_hi['delta_0_mm_yr']:+.2f} mm/yr and L spans "
          f"{_lo['L_m']:.0f} to {_hi['L_m']:.0f} m across "
          f"{len(cov_range) - 2} climate covariates "
          f"(published: δ₀ {fit_ff_l['popt'][0]:+.2f}, "
          f"L {fit_ff_l['popt'][1]:.0f})")

    # ── BACI corroboration (all-season gradient; metric-independent) ──
    # 25_04 is not re-emitted per metric — the BACI easting × time coefficient
    # it reads is the same regardless of the seasonal response variable.
    print("\n  Running BACI corroboration check ...")
    baci_corr = baci_corroboration(distances, fit_ff_l,
                                     paths.OUT_10A_FULL_COEFFS)
    # A SECOND CAUSE OF EMPTINESS MUST NOT DESTROY THE FILE EITHER. The named
    # cause above is fixed at source, but `to_csv` on a column-less frame
    # writes a single newline over a committed output and reports success — the
    # W128 shape, and this is where it recurred. Refuse instead: a stale
    # artefact is visible to output_lag and to a reader, an empty one is not.
    if baci_corr is None or baci_corr.empty:
        raise RuntimeError(
            "baci_corroboration() produced no rows. The committed "
            f"{paths.OUT_25_BACI_CORROBORATION.name} has been LEFT ALONE "
            "rather than overwritten. Check that "
            f"{paths.OUT_10A_FULL_COEFFS.name} carries a drift coefficient "
            "and that the control tiers still match Script 10a's Control "
            "column.")
    baci_corr.to_csv(paths.OUT_25_BACI_CORROBORATION, index=False)
    print(baci_corr[["control_tier", "impact_zone",
                       "d_target_m", "d_control_m",
                       "baci_absorbs_mm_yr", "model_predicts_mm_yr",
                       "z_test_baci_vs_model", "consistent"]].to_string(index=False))
    print("    (read d_target_m against d_control_m before reading the "
          "verdict: a tier with little distance contrast cannot carry the "
          "test, whichever way its row falls)")
    plot_baci_corroboration(baci_corr, paths.OUT_25_BACI_CHART)

    # ── Per-control-well spread behind each tier row (25_04b) ──
    baci_spread = baci_tier_spread(distances, fit_ff_l,
                                    paths.OUT_10A_CONTROL_WELL_SPREAD,
                                    baci_corr)
    baci_spread.to_csv(paths.OUT_25_BACI_TIER_SPREAD, index=False)
    if not baci_spread.empty:
        print("\n  Per-control-well spread behind each tier row:")
        for (ctl, zone), g in baci_spread.groupby(
                ["control_tier", "impact_zone"], sort=False):
            zs = pd.to_numeric(g["z_test_baci_vs_model"], errors="coerce")
            ab = pd.to_numeric(g["baci_absorbs_mm_yr"], errors="coerce")
            tier_z = g["tier_z_test_baci_vs_model"].iloc[0]
            n_est = int(zs.notna().sum())
            n_consistent = int((g["consistent"] == "yes").sum())
            if n_est == 0:
                print(f"    {ctl:<9} {zone:<7} tier z = {tier_z:+.2f}   "
                      f"no member carries an easting x time term")
                continue
            missing = ("" if n_est == len(g)
                       else f"  [{len(g) - n_est} member(s) carry no "
                            f"easting x time term]")
            print(f"    {ctl:<9} {zone:<7} tier z = {tier_z:+.2f}   "
                  f"per-well z {zs.min():+.2f} to {zs.max():+.2f}   "
                  f"absorbs {ab.min():+.1f} to {ab.max():+.1f} mm/yr   "
                  f"{n_consistent}/{n_est} estimated members consistent"
                  f"{missing}")

    # ── Per-metric: per-well slopes, cluster partition, diagnostic figures ──
    # The all-season gradient (fit_ff_l) is the headline and is applied to BOTH
    # seasonal metrics; only the per-well response and the Script-14 observed
    # centroid CSV differ.  --metric {summer_min,spring_mean} runs a single
    # metric for ad-hoc use; the default (both) is what the pipeline runs.
    requested = None
    for _i, _a in enumerate(sys.argv):
        if _a == "--metric" and _i + 1 < len(sys.argv):
            requested = sys.argv[_i + 1]
        elif _a.startswith("--metric="):
            requested = _a.split("=", 1)[1]
    valid_keys = {m["key"] for m in _METRICS}
    if requested is not None and requested not in valid_keys:
        warn(f"--metric {requested!r} not in {sorted(valid_keys)}; "
             f"running all metrics")
        requested = None
    metrics_to_run = [m for m in _METRICS
                      if requested is None or m["key"] == requested]

    # The trend the CWB covariate carries over the headline panel's span.
    # β_cwb from the fit and this trend give the drift the climate covariate
    # contributes; the fitted constant c trades off against it, so 25_03
    # carries both and neither alone.
    cwb_trend_ff = cwb_trend(cwb, fit_ff_l["date_min"], fit_ff_l["date_max"])
    print(f"\n  CWB trend over the headline panel span "
          f"({fit_ff_l['date_min']:%Y-%m}–{fit_ff_l['date_max']:%Y-%m}): "
          f"{cwb_trend_ff:+.3f} mm/yr; β_cwb = "
          f"{fit_ff_l['beta_cwb_m_per_mm']:.4e} m per mm  →  climate term "
          f"{1000 * fit_ff_l['beta_cwb_m_per_mm'] * cwb_trend_ff:+.2f} mm/yr "
          f"(c = {fit_ff_l['popt'][2]:+.2f}; only the sum is identified)")

    partitions = {}
    per_wells = {}
    corr_diags = {}   # 1.32.0 (T-96): per metric, for the dispersion rows
    for m in metrics_to_run:
        print(f"\n  [{m['label']}] Computing per-well slopes ...")
        pw = compute_per_well_slopes(long_full, m["key"])
        pw.to_csv(m["out_per_well"], index=False)
        info(f"{len(pw)} wells with ≥{PANEL_OBS_MIN_YEARS} years "
             f"({m['out_per_well'].name})")

        # 25_14 — can this gradient correct individual wells? Membership of
        # the fit panel, dispersion about the fitted profile, and the
        # differential the profile predicts between the impact zone and each
        # control tier. The panel is the forest-free headline panel, so
        # `panel_wells` is taken from the frame that fit was run on rather
        # than assumed from the per-well table.
        corr_diag = correction_applicability(
            distances, fit_ff_l, model_linear_capped,
            set(long_ff["well"].astype(str).str.lower().str.strip().unique()),
            pw, m["key"])
        # M14 — the canopy-controlled fit as a SECOND donor, appended rather
        # than substituted. The BACI panel is 12/17 under canopy, so the
        # forest-free headline estimates the gradient on the wells that panel
        # mostly excludes; the canopy-controlled fit measures the canopy drift
        # instead of dropping the wells, and its delta_0 / L are therefore net
        # of it. Which donor a correction should use is a judgement, so both
        # are committed and the row carries the fit label that produced it.
        #
        # beta_forest is deliberately NOT evaluated here. It is the donor fit's
        # canopy term, not part of the coastal field; folding it into a
        # "coastal" correction would put the canopy effect inside the number
        # M14 exists to separate from it. The BACI's own tier structure —
        # clearfelled Impact against under-canopy Forest controls — is what
        # carries canopy.
        corr_diag_can = correction_applicability(
            distances, fit_full_l_can, model_linear_capped,
            set(long_full["well"].astype(str).str.lower().str.strip().unique()),
            pw, m["key"])
        corr_diag = pd.concat([corr_diag, corr_diag_can], ignore_index=True)
        corr_diag.to_csv(m["out_correction"], index=False)
        corr_diags[m["key"]] = corr_diag
        saved(m["out_correction"].name)
        if not corr_diag.empty:
            _r0 = corr_diag.iloc[0]
            info(f"distance accounts for {_r0['r2_distance']:.3f} of the "
                 f"variation in per-well trend; wells sit "
                 f"{_r0['resid_sd_mm_yr']:.2f} mm/yr from the profile "
                 f"(median per-well slope SE {_r0['median_slope_se_mm_yr']:.2f})")
            for _r in corr_diag.itertuples():
                if _r.tier == "Impact":
                    continue
                # The fit label goes in the line, not just the file: the table
                # now carries two donors and an unlabelled tier name would read
                # as one set of numbers stated twice.
                info(f"  [{_r.fit_label}] {_r.tier:<14} "
                     f"{_r.n_in_fit_panel}/{_r.n_wells} in the "
                     f"fit panel; profile predicts "
                     f"{_r.predicted_diff_vs_impact_mm_yr:+.2f} mm/yr vs Impact "
                     f"({_r.abs_diff_over_resid_sd:.2f} x the dispersion)")

        print(f"  [{m['label']}] Computing per-cluster attribution "
              f"(all-season gradient × balanced annual mean; "
              f"{m['s14_csv'].name} retained as context) ...")
        s14 = pd.read_csv(m["s14_csv"])
        annual, year_col = annual_metric_by_well(long_full, m["key"])
        part = cluster_partition(pw, annual, year_col, fit_ff_l, s14,
                                 cwb_trend_ff,
                                 L_ci=(_ls["L_well_basis_ci_lo_m"], _ls["L_well_basis_ci_hi_m"]),
                                 loo=loo)
        part.to_csv(m["out_partition"], index=False)
        # 1.44.0 (Martin, 2026-11-29: Paper 2's coastal section, "option A and option B"): the same decomposition on
        # the D-347 window. The 2005-2025 partition above keeps the 2005-09 high stand (D-347 (5)), so its balanced
        # decline is dominated by the 2009 step; this one refits the forest-free headline and recomputes every trend
        # from RECORD_FIT_START, so the two can be quoted side by side.
        _w0 = pd.Timestamp(RECORD_FIT_START)
        _ff10 = long_ff[long_ff["date"] >= _w0]
        _full10 = long_full[long_full["date"] >= _w0]
        try:
            _fit10 = fit_panel(build_design(_ff10, cwb), model_linear_capped, p0=[-30.0, 1000.0, -5.0],
                               bounds=([-200, 100, -30], [50, 10000, 30]), label=f"ff_lincap_from_{_w0:%Y}")
            _pw10 = compute_per_well_slopes(_full10, m["key"])
            _ann10, _yc10 = annual_metric_by_well(_full10, m["key"])
            _part10 = cluster_partition(_pw10, _ann10, _yc10, _fit10, s14,
                                        cwb_trend(cwb, _fit10["date_min"], _fit10["date_max"]))
            _part10.insert(0, "window", f"{_fit10['date_min']:%Y-%m} to {_fit10['date_max']:%Y-%m}")
            _out10 = m["out_partition"].with_name(m["out_partition"].stem + f"_from_{_w0:%Y}.csv")
            _part10.to_csv(_out10, index=False)
            saved(_out10.name)
            for _, _r in _part10[_part10["estimable"].astype(bool)].iterrows():
                info(f"  from {_w0:%Y}: {_r['cluster_label']}: balanced {_r[DECOMPOSITION_BASIS_COLUMN]:+.1f} mm/yr, "
                     f"coastal {_r['coastal_gradient_mm_yr']:+.1f}, unexplained {_r['unexplained_mm_yr']:+.1f}")
        except Exception as _e:   # noqa: BLE001 - the 2005-2025 partition stands without it; say so loudly
            warn(f"the from-{_w0:%Y} partition failed ({m['key']}): {_e}")
        _ne = part[~part["estimable"].astype(bool)]
        for _, _r in _ne.iterrows():
            info(f"  {_r['cluster_label']}: not estimable ({_r['not_estimable_reason']})")
        part = part[part["estimable"].astype(bool)].reset_index(drop=True)   # 1.43.0: figures and numbers
        print(part[["cluster_label", "mean_dist_coast_m",
                     "observed_centroid_mm_yr",
                     "observed_per_well_mean_mm_yr",
                     DECOMPOSITION_BASIS_COLUMN,
                     "coastal_gradient_mm_yr",
                     "climate_cwb_mm_yr",
                     "far_field_offset_mm_yr",
                     "unexplained_mm_yr",
                     "coastal_gradient_pct_of_basis"]]
              .round(2).to_string(index=False))

        comp = record_length_composition(pw, annual, year_col)
        comp.to_csv(m["out_composition"], index=False)
        info(f"record-length composition → {m['out_composition'].name}")
        print(comp[["cluster_label", "n_wells", "record_length_break_years",
                     "n_wells_long", "mean_slope_long_mm_yr",
                     "n_wells_short", "mean_slope_short_mm_yr",
                     "observed_per_well_mean_mm_yr",
                     DECOMPOSITION_BASIS_COLUMN,
                     "composition_gap_mm_yr"]]
              .round(2).to_string(index=False))

        plot_fit_diagnostic(pw, fit_full_l, fit_ff_l, fit_c3_l,
                            part, m["out_diag"], fit_ff_e=fit_ff_e,
                            figlabels=m["figlabels"])
        if m["key"] == "summer_min":
            # 1.39.0 (J-33): panel (a) alone, for Paper C Figure 3.
            plot_fit_diagnostic(pw, fit_full_l, fit_ff_l, fit_c3_l,
                                part, paths.OUT_25_FIT_DIAGNOSTIC_A, fit_ff_e=fit_ff_e,
                                figlabels=m["figlabels"], single_panel=True)
        plot_cluster_decomposition(part, m["out_decomp"],
                                   figlabels=m["figlabels"])
        partitions[m["key"]] = part
        per_wells[m["key"]] = pw

    # ── Paper C: distance bands, the 2011 split, the breach tests (1.40.0) ──
    # The band well set is the full panel with CEH17 / CEH19 back in. The
    # forest-free headline drops them on land cover either way; asserted, so a
    # change to in_forest that let them into the headline would stop the run
    # rather than move a published value unannounced.
    step("Paper C: decline by distance from the shore")
    long_band_rec = load_panel(distances, clearfell_zone=BAND_CLEARFELL_ZONE)
    long_band = long_band_rec[long_band_rec["date"] >= _fit0]   # 1.48.0 (D-354): bands on the headline window
    _ff_band = load_panel(distances, exclude_forested=True,
                          clearfell_zone=BAND_CLEARFELL_ZONE)
    _ff_band = _ff_band[_ff_band["date"] >= _fit0]
    if set(_ff_band["well"]) != set(long_ff["well"]):
        raise RuntimeError(
            "restoring CEH17/CEH19 would change the forest-free headline panel "
            f"({sorted(set(_ff_band['well']) ^ set(long_ff['well']))}); the band "
            "well set is no longer separable from the headline")
    info(f"band panel {long_band['well'].nunique()} wells (full panel "
         f"{long_full['well'].nunique()} + {', '.join(sorted(set(long_band['well']) - set(long_full['well'])))}); "
         "forest-free headline panel unchanged")
    bands, band_series, band_wells = distance_band_decomposition(long_band, fit_ff_l)
    # Open-dune sensitivity (Martin 2026-11-25): same decomposition, open-dune wells only.
    od_set, od_basis = open_dune_wells(long_band_rec)
    long_od_band = long_band[long_band["well"].isin(od_set)]
    long_od_ff = long_ff[long_ff["well"].isin(od_set)]
    long_od_band_rec = long_band_rec[long_band_rec["well"].isin(od_set)]
    long_od_ff_rec = long_ff_rec[long_ff_rec["well"].isin(od_set)]
    info(f"open-dune set: {len(od_set)} wells (open ground {od_basis['n_open_ground']}, "
         f"outside {od_basis['buffer_m']:.0f} m of the plantation edge and {RIDGE_BUFFER_M:.0f} m of "
         f"the {RIDGE_CONTOUR_M:.0f} m ridge contour; CEH12 out): {' '.join(sorted(od_set))}")
    info(f"ridge: {od_basis['ridge_area_ha']:.0f} ha of DTM >= {RIDGE_CONTOUR_M:.0f} m in one region; "
         f"{od_basis['n_other_patches']} other patches (largest {od_basis['largest_other_ha']:.2f} ha, "
         f"dune crests) not used. Band wells within {RIDGE_BUFFER_M:.0f} m of it: "
         f"{' '.join(od_basis['ridge_within_buffer_all']) or 'none'}; removed from open dune by it "
         f"(after the land-cover and plantation tests): {' '.join(od_basis['ridge_removed']) or 'none'}")
    _rd = od_basis["ridge"]
    _crest = sorted(set(od_set) & set(_rd.index[_rd["dist_any_20m_m"] <= RIDGE_BUFFER_M]))
    info(f"for comparison only: buffering ANY ground >= {RIDGE_CONTOUR_M:.0f} m (dune crests too) would "
         f"also remove {len(_crest)} open-dune wells: {' '.join(_crest) or 'none'}")
    _b_od, _s_od, _w_od = distance_band_decomposition(long_od_band, fit_ff_l,
                                                      spec="open_dune",
                                                      min_wells=OPEN_DUNE_MIN_WELLS)
    _b_od["plantation_buffer_m"] = od_basis["buffer_m"]
    _b_od["ridge_buffer_m"] = RIDGE_BUFFER_M
    for _r in _b_od[_b_od["not_computed"] != ""].itertuples():
        warn(f"open dune, {_r.band}: {_r.not_computed} — not computed")
    band_wells["dist_plantation_edge_m"] = band_wells["well"].map(od_basis["dist_edge"])
    band_wells["open_dune"] = band_wells["well"].isin(od_set)
    _w_od["dist_plantation_edge_m"] = _w_od["well"].map(od_basis["dist_edge"])
    _w_od["open_dune"] = True
    for _c in ("dist_ridge_m", "inside_ridge", "dist_any_20m_m", "dem_ground_m"):
        band_wells[_c] = band_wells["well"].map(od_basis["ridge"][_c])
        _w_od[_c] = _w_od["well"].map(od_basis["ridge"][_c])
    bands_net, band_series_net = bands, band_series
    bands = pd.concat([bands, _b_od], ignore_index=True)
    band_series = pd.concat([band_series, _s_od], ignore_index=True)
    band_wells = pd.concat([band_wells, _w_od], ignore_index=True)
    bands.to_csv(paths.OUT_25_DISTANCE_BANDS, index=False)
    saved(paths.OUT_25_DISTANCE_BANDS.name)
    band_wells.to_csv(paths.OUT_25_DISTANCE_BAND_WELLS, index=False)
    saved(paths.OUT_25_DISTANCE_BAND_WELLS.name,
          f"{len(band_wells)} wells, {int(band_wells['short_record'].sum())} short records")
    band_series.to_csv(paths.OUT_25_DISTANCE_BAND_SERIES, index=False)
    saved(paths.OUT_25_DISTANCE_BAND_SERIES.name)
    print(bands[["spec", "band", "n_wells", "observed_mm_yr", "n_wells_fixed",
                 "observed_fixed_mm_yr", "coastal_mm_yr"]].round(1).to_string(index=False))
    plot_distance_bands(band_series_net, bands_net, long_band, fit_ff_l,
                        paths.OUT_25_DISTANCE_BAND_FIG,
                        band_wells=band_wells[band_wells["spec"] == "network"])
    saved(paths.OUT_25_DISTANCE_BAND_FIG.name)

    step("Paper C: the headline specification before and after 2011")
    # Script 40 runs LATER in the pipeline; its committed epoch series is read
    # if present (a guarded backward read: the series is fixed by the
    # digitised coastlines, so it does not change from run to run).
    if paths.OUT_40_EPOCH_SERIES.exists():
        _epochs = pd.read_csv(paths.OUT_40_EPOCH_SERIES)
    else:
        warn(f"{paths.OUT_40_EPOCH_SERIES.name} not found (Script 40 has not run): "
             "the retreat columns of 25_20 are NaN")
        _epochs = None
    split = split_2011_test(long_ff_rec, long_band_rec, cwb, _epochs,   # 1.48.0: before/after needs the whole record
                            p0=[-30.0, 1000.0, -5.0],      # as the headline fit
                            bounds=([-200, 100, -30], [50, 10000, 30]))
    split = pd.concat([split, split_2011_test(
        long_od_ff_rec, long_od_band_rec, cwb, _epochs,
        p0=[-30.0, 1000.0, -5.0], bounds=([-200, 100, -30], [50, 10000, 30]),
        spec="open_dune")], ignore_index=True)
    split.to_csv(paths.OUT_25_SPLIT_2011, index=False)
    saved(paths.OUT_25_SPLIT_2011.name)
    print(split[["spec", "split_year", "window", "window_start", "window_end", "n_wells",
                 "delta_0_mm_yr", "L_m", "c_mm_yr", "usable", "climate_term_mm_yr",
                 "rate_150m_mm_yr", "contrast_150_1300_mm_yr", "raw_contrast_mm_yr",
                 "retreat_rate_m_yr"]].round(2).to_string(index=False))
    for _line in split_2011_verdict(split).splitlines():
        result("split 2011", _line)

    step("Paper C: breach tests (step vs trend, propagation, drainage)")
    steps = step_vs_trend(long_band_rec, cwb)   # 1.48.0: the step is the subject; whole record
    _two = two_step_test(long_band_rec, cwb, steps)
    steps = steps.merge(_two, on="well", how="left")
    steps.to_csv(paths.OUT_25_STEP_VS_TREND, index=False)
    _g9 = steps[steps["first_step_group"] != ""].sort_values(["first_step_group", "dist_coast_m"])
    print(_g9[["well", "group", "first_step_group", "dist_coast_m", "dist_shore_clearance_m", "step_date",
               "step_size_mm", "s2win_date", "s2win_size_mm", "s2win_se_hac_mm", "s2win_t_hac",
               "s2win_delta_bic", "s2win_prefers_drop", "s2best_date", "s2best_size_mm"]]
          .round(1).to_string(index=False))
    saved(paths.OUT_25_STEP_VS_TREND.name, f"{len(steps)} wells")
    prop = step_propagation(steps)
    print(prop.round(4).to_string(index=False))
    drain, t_split = drainage_change(long_band_rec, steps)
    drain.to_csv(paths.OUT_25_DRAINAGE_CHANGE, index=False)
    saved(paths.OUT_25_DRAINAGE_CHANGE.name, f"{len(drain)} wells")
    for _line in breach_verdict(steps, prop, drain, t_split).splitlines():
        result("breach", _line)
    paper_c_rows = (distance_band_rows(bands) + split_2011_rows(split)
                    + breach_rows(steps, prop, drain, t_split) + two_step_rows(steps))

    # 1.45.0: the 2009 fall decomposed (utils/fall_decomposition.py) and the coastal fit with a per-well memory.
    step("Paper C: the 2009 fall — each well's own model run forward from its first reading")
    from utils import fall_decomposition as fdec
    _wm = pd.read_csv(paths.DATA_DIST_COAST).rename(columns={"Name": "well"})
    _wm["well"] = _wm["well"].str.strip().str.lower()
    _wm = _wm.drop_duplicates("well").set_index("well")[["E", "N", "dist_coast_m"]]
    fall_wells, fall_resid = fdec.decompose(_wm, ridge_distances, _clay_line_osgb(), RIDGE_CONTOUR_M)
    fall_rows, fall_bands = fdec.summary_rows(fall_wells, DISTANCE_BANDS_M)
    fall_wells, _shore_rows = fdec.local_shore(fall_wells, _wm)
    # 1.47.0 (Martin: "shorten the comparison window to only where all wells have water in them"): window sensitivity.
    win_rows, win_tab = fdec.window_sensitivity(fall_wells)
    win_tab.to_csv(paths.OUT_25_FALL_WINDOWS, index=False)
    saved(paths.OUT_25_FALL_WINDOWS.name, f"{win_tab['window'].nunique()} windows x 2 measures")
    print(win_tab.round(3).to_string(index=False))
    _shore_rows = _shore_rows + win_rows
    # 1.49.0 (Martin: "use ceh11. I think we can test if it's coast affected"): each inland reference against the others.
    from utils.config import CASE_REFERENCES
    ref_rows, ref_tab = fdec.reference_check(fall_resid, CASE_REFERENCES, _wm)
    ref_tab.to_csv(paths.OUT_25_REF_CHECK, index=False)
    saved(paths.OUT_25_REF_CHECK.name, f"{len(ref_tab)} references, {int(ref_tab['coast_affected'].sum())} coast-affected")
    print(ref_tab[["well", "slope_mm_yr", "others_min_mm_yr", "p1_below_every_other", "p2_excess_follows_retreat",
                   "coast_affected"]].round(2).to_string(index=False))
    # 1.49.0 (Martin: "if we find the source of this drawdown, where it's coming from"): the diffusive-arrival source fit.
    src_rows, src_mod, src_grid, src_wells = fdec.source_fit(fall_wells, fall_resid, _wm)
    src_mod.to_csv(paths.OUT_25_SOURCE_MODELS, index=False)
    src_grid.to_csv(paths.OUT_25_SOURCE_GRID, index=False)
    src_wells.to_csv(paths.OUT_25_SOURCE_WELLS, index=False)
    saved(paths.OUT_25_SOURCE_MODELS.name, f"{len(src_mod)} models, {int(src_mod['supported'].sum())} beat the null")
    print(src_mod[["model", "source", "t0", "w_yr", "D_km2_yr", "dbic_vs_null", "supported"]].round(3).to_string(index=False))
    plot_drawdown_source(src_mod, src_grid, src_wells, _wm, paths.OUT_25_SOURCE_FIG)
    saved(paths.OUT_25_SOURCE_FIG.name)
    # 1.50.0 (Martin: "Could it be increased interception"; "make it a pipeline test"): the recharge shift.
    rch_rows, rch_tab = fdec.recharge_shift(fall_wells, _wm)
    rch_rows = rch_rows + fdec.recharge_within_cluster(rch_tab)   # 1.52.0 (Martin: "Approve the test")
    rch_tab.to_csv(paths.OUT_25_RECHARGE_SHIFT, index=False)
    saved(paths.OUT_25_RECHARGE_SHIFT.name, f"{len(rch_tab)} wells")
    plot_recharge_shift(rch_tab, paths.OUT_25_RECHARGE_FIG)
    saved(paths.OUT_25_RECHARGE_FIG.name)
    for r_ in rch_rows:
        result(r_["Parameter"], f"{r_['Value']:.3f}")
    _shore_rows = _shore_rows + ref_rows + src_rows + rch_rows
    fall_rows = fall_rows + _shore_rows
    fall_wells.reset_index().to_csv(paths.OUT_25_FALL_PER_WELL, index=False)
    fall_bands.to_csv(paths.OUT_25_FALL_BANDS, index=False)
    fall_resid.to_csv(paths.OUT_25_FALL_RESIDUAL, index_label="date")
    saved(paths.OUT_25_FALL_PER_WELL.name, f"{len(fall_wells)} wells, {int(fall_wells['degenerate'].sum())} degenerate")
    print(fall_bands.round(3).to_string(index=False))
    plot_fall_decomposition(fall_wells, paths.OUT_25_FALL_FIG)
    saved(paths.OUT_25_FALL_FIG.name)
    memcov_rows, memcov_tab = memory_covariate_fit(distances, fdec)
    memcov_tab.to_csv(paths.OUT_25_FALL_MEMORY_COVARIATE, index=False)
    saved(paths.OUT_25_FALL_MEMORY_COVARIATE.name, f"{len(memcov_tab)} fits")
    print(memcov_tab.round(2).to_string(index=False))
    sf_rows, sf_tab = scrape_free_after_split(long_ff, long_od_ff, cwb, f"{SPLIT_HEADLINE_YEAR + 1}-01-01")
    sf_tab.to_csv(paths.OUT_25_SCRAPE_FREE_SPLIT, index=False)
    saved(paths.OUT_25_SCRAPE_FREE_SPLIT.name, f"{len(sf_tab)} fits")
    print(sf_tab.drop(columns=["wells_dropped"]).round(2).to_string(index=False))
    paper_c_rows = paper_c_rows + fall_rows + memcov_rows + sf_rows
    # 1.46.0: the decline by distance band on the mean spring level (Martin: summer minima are incomplete).
    bands_sp, _bs_sp, _bw_sp = distance_band_decomposition(long_band, fit_ff_l, spec="network", metric="spring_mean")
    bands_sp.to_csv(paths.OUT_25_DISTANCE_BANDS_SPRING, index=False)
    saved(paths.OUT_25_DISTANCE_BANDS_SPRING.name)
    plot_band_decline(paths.OUT_25_DISTANCE_BANDS_FIG)   # 1.52.0 (J-42, b0064)
    saved(paths.OUT_25_DISTANCE_BANDS_FIG.name)
    print(bands_sp[["band", "n_wells", "observed_mm_yr", "coastal_mm_yr", "observed_less_coastal_mm_yr"]].round(1).to_string(index=False))
    for r in bands_sp.itertuples():
        for col, unit in (("n_wells", "wells"), ("observed_mm_yr", "mm/yr"), ("observed_se_mm_yr", "mm/yr"),
                          ("coastal_mm_yr", "mm/yr"), ("observed_less_coastal_mm_yr", "mm/yr")):
            paper_c_rows.append({"Parameter": f"band_spring_{r.key}_{col}", "Well": "", "Era": "",
                                 "Value": float(getattr(r, col)), "Unit": unit,
                                 "Note": "25_17c distance-band decomposition, mean spring level (3-of-3), balanced annual mean (1.46.0)."})

    # ── Spring-vs-summer comparison (needs both metrics) ──
    if "summer_min" in partitions and "spring_mean" in partitions:
        print("\n  Building spring-vs-summer comparison ...")
        comp = build_spring_vs_summer_comparison(
            partitions["summer_min"], partitions["spring_mean"])
        comp.to_csv(paths.OUT_25_SPRING_VS_SUMMER_CSV, index=False)
        plot_spring_vs_summer(comp, paths.OUT_25_SPRING_VS_SUMMER_FIG)

    # ── Report numbers (all-season headline fit + summer attribution) ──
    # Emitted from the summer metric (the report headline); unchanged.
    if "summer_min" in partitions:
        report = build_report_numbers(
            fits, partitions["summer_min"], baci_corr, per_wells["summer_min"],
            decay_funcs=decay_funcs, cov_range=cov_range, loo=loo,
            window_sweep_df=sweep, loo_exp=loo_exp)
        # T-91: rolling-window summary (§4.10.3) and open-dune decomposition (§5.8.2).
        report = pd.concat(
            [report, pd.DataFrame(t91_rolling_and_open_dune_rows(
                rolling, partitions["summer_min"]))],
            ignore_index=True)
        # T-96: distance-profile dispersion from 25_14 (report10 §5.7.7).
        report = pd.concat(
            [report, pd.DataFrame(correction_dispersion_rows(
                corr_diags.get("summer_min"), headline_era(fits)))],
            ignore_index=True)
        # 1.40.0: Paper C distance bands, split-2011 and breach tests.
        report = pd.concat([report, pd.DataFrame(paper_c_rows)], ignore_index=True)
        report.to_csv(paths.OUT_25_REPORT_NUMBERS, index=False)

    print(f"\n  Outputs written to: {paths.DIR_25}/")
    print("    25_01_panel_fit_parameters.csv  (all-season + MAM sensitivity)")
    print("    25_15_covariate_specification_range.csv  (climate-covariate range)")
    print("    25_16_delta0_leave_one_out.csv + .png  (δ₀ leverage per well, D-046)")
    print("    25_02_per_well_summer_min_slopes.csv / _spring_mean_slopes.csv")
    print("    25_03_cluster_partition.csv / _spring.csv")
    print("    25_04_baci_corroboration.csv")
    print("    25_14_correction_diagnostic.csv (+ _spring)")
    print("    25_04b_baci_corroboration_spread.csv")
    print("    25_05_fit_diagnostic.jpg / _spring.jpg; 25_05a_gradient_fits.jpg (panel a)")
    print("    25_06_baci_corroboration_chart.jpg")
    print("    25_07_cluster_decomposition.png / _spring.png")
    print("    25_08_spring_vs_summer_comparison.csv + .png")
    print("    25_09_season_interaction_test.csv")
    print("    25_10_record_length_composition.csv / _spring.csv")
    print("    25_11_matched_window_sensitivity.csv  (reported only)")
    print("    25_17_distance_band_decomposition.csv / 25_18_distance_band_series.csv / 25_19_distance_bands.png")
    print("    25_17b_distance_band_wells.csv")
    print("    25_20_split_2011.csv")
    print("    25_21_step_vs_trend.csv / 25_22_drainage_change.csv")
    print("    25_report_numbers.csv")
    info("Script 25 complete.\n")


if __name__ == "__main__":
    main()
