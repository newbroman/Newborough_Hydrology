#!/usr/bin/env python3
"""
cite_check.py
=============
Standing check that the document corpus still agrees with the committed
pipeline outputs.

tools/audit_number_drift.py is CHANGE-triggered: it diffs two git refs and
hunts for renderings of the value that just changed. It cannot see a number
that went stale before anyone was watching — which is how report9 and Paper 1
both carried five superseded cluster coefficients for weeks while the tooling
reported clean.

This tool is STANDING: it asks, of every value the pipeline currently publishes,
whether the corpus still quotes it — and, where it does not, whether the corpus
quotes a NEAR MISS instead. A near miss is the signature of a stale citation:
0.090 where the CSV now says 0.088, VIF 1.11 where it says 1.09.

It also evaluates a small register of CLAIMS — the assertions that carry no
number and so no numeric tool can check. "C4 has the lowest VIF in the network"
is either true of the committed CSV or it is not; the register makes that
machine-decidable and names every document asserting it.

Usage:
    python3 tools/cite_check.py                  # everything; takes minutes
    python3 tools/cite_check.py --out /tmp/cite.log      # ...and keep the log
    python3 tools/cite_check.py --claims-only    # ~1s; what check_all runs
    python3 tools/cite_check.py --dp 2 3 4 --near 2

  Five sections. Four cost about a second each; NUMBERS costs minutes, because
  it scans every mirror for every committed value at three precisions. Run them
  separately when that matters:

    --section columns   are the named value columns still in the CSVs?   ~1s
    --section index     the exact citation-index check                   ~1s
    --section numbers   every published value against the corpus         MINUTES
    --section spread    one quantity, several renderings                 ~1s
    --section claims    assertions with no number                        ~1s

  --section is repeatable. --docs SUBSTR restricts the corpus and is repeatable
  too, matched as OR, which is what makes NUMBERS runnable in pieces:

    python3 tools/cite_check.py --section numbers --docs report_edits
    python3 tools/cite_check.py --section numbers --docs docs/ --docs readme
"""
from __future__ import annotations

__version__ = "1.60.0"  # 2026-12-25 (T-49 step 2, Martin 2026-12-25: "start"; changelog 2026-12-25f): EXTRA_VALUE_TABLES gains 19_scenario_presets, keyed on scenario, whose rainfall, PET, interception and beta_2 multipliers the Methods Supplement's scenario-viewer presets table quotes cell by cell; the other 23 files of the 74 new work-list rows were read and sorted as coincidences or derived quantities (working/updates/t49_proposals/b5, b6). Additive. Was "1.59.0"  # 2026-12-22 (changelog 2026-12-22h; Paper M v1_126, Martin: "b" - the main-forest line in §4.1): 08_wellset_nse_medians median_ModelA_NSE / median_ModelB_NSE join the per-row values, so the fixed and fitted floors' main-forest NSE are fields. Additive. Was "1.58.0"  # 2026-12-21 (changelog 2026-12-21k; Martin: "approve all three, push both and build v1_119"): 08_perwell_nse WB_NSE and 08_wellset_nse_medians median_WB_NSE / median_TLM_NSE join the per-row values, so Paper M v1_119 quotes the water budget's CEH14 and main-forest NSE as fields. Additive. Was "1.57.0"  # 2026-12-19 (changelog 2026-12-19h): 37b_driver_footing publishes the SD15b/SD16 crossing counts, for MS S.20.6. Was "1.56.0"  # 2026-12-19 (changelog 2026-12-19g; Martin: "apply all ten items as written"): 03_04 lag diagnostic adds beta_1_recharge and pvalue_beta_1, for report10's lag-1 sentence; 23_ridge_lag_fits adds peak_r, for SM S5.4. Was "1.55.0"  # 2026-12-16 (report N21–N28; Martin, card report-N21-N28-draft "Approve all as drafted"): 25_04 d_target_m, d_control_m, model_predicts_mm_yr; 25_14 (summer) predicted_diff_vs_impact_mm_yr keyed metric / fit_label / tier; 11 threshold equations implied_datum_m join the registered values. Additive. Was "1.54.0"  # 2026-12-10 (Paper M v1_71, every number a field): 08_perwell_nse MHW_NSE joins the per-well values, for the scorecard's CEH14 cell at mean high water (v1_70 printed -0.90 as untraced text; Script 08 gives -0.37). Was "1.53.0"  # 2026-12-08 (T-49; Martin 2026-12-08: "starts T16 and T49"): EXTRA_VALUE_TABLES gains 15 tables quoted by Paper 1, its SI, the Methods Supplement and the Supplementary Material, from the four-batch registration pass (scratch/t49/proposals; changelog 2026-12-08p). Was "1.52.2"  # 2026-12-08 (T-82, Martin answer D): NUMBER_LEDGER.md leaves HISTORY_DOCS; the file is retired. Was "1.52.1"  # 2026-12-08 (T-233; Martin 12:09-12:15Z "1. Approve all as drafted" on cards B3 and C1): value columns 09b_01 baci_db3 and baci_db3_model_a, and 10a_09 p_vs_zero, so the approved sentences quote them as fields. Additive. Was "1.52.0"  # 2026-12-06 (T-19, J-54): the drift net covers every output the citation index names. 10f_02 (synthetic control) and 03_19 (t_half_months) join EXTRA_VALUE_TABLES; LONG_VALUE_TABLES (key, metric, value) takes 03_11; the columns section FAULTs on an index source that exists and is not loaded, and notes one that no longer exists. Was "1.51.0"  # 2026-12-05 (J-49, card review-2026-12-04-ms-c1): value columns 03_03 pvalue_alpha and 03_16 ratio_t_half_A_over_B, so the Methods Supplement's Model B persistence sentence quotes them as fields. Additive. Was "1.50.0"  # 2026-12-04 (J-16): value columns std_P_winter, std_h_min (11 winter transfer functions) and Slope_m_per_yr_robust (14 winter trends). Was "1.49.1"  # 2026-12-03 (J-48, D-350): 09b_02 also yields baci_db3, baci_db3_se and baci_db3_model_a, 25_10 composition_gap_mm_yr, and 03_05 beta_1_frac_positive, so the Methods Supplement quotes the uphill beta_3 shifts in units with their errors, never as percentages. Was "1.49.0"  # 2026-11-29 (numbers pass, Martin: "every number should be a field and traceable"). CONSTANT_SOURCES
#   gains src/utils/document_register.py; a module-level dict, list or tuple of numbers in a constant source registers
#   each member (NAME["k"][i], NAME[i]; dict(k=v) too) through ast, not a regex; and EXTRA_VALUE_TABLES gains the
#   columns the wave-1 reading pass bound and nothing held (block "numbers pass 2026-11-29"). Was "1.48.0"  # 2026-11-27 (D-349 B2): 09d/09b columns Delta_storage_sustained_mm / _summer_mm (were Delta_vol_mm_per_month / _summer_). Was "1.47.0"  # Hollingham (2026) — 2026-11-25 (D-343, changelog 2026-11-25f). 14_summer_trend_stats robust_start and
#   25_13_rolling_window.csv (spec, window_years, window_start: delta_0_mm_yr, L_m) registered, for Paper C v1_2 and its SI v1_1.
# "1.46.0"  # Hollingham (2026) — 2026-11-25 (changelog 2026-11-25e). 22_05 publishes its beta_3 p-values
#   (OLS and HAC): on the fitted floor (Script 22 1.7.0) the one HAC flip is CEH20's beta_3, quoted in the MS and Paper 1 SI.
# "1.45.0"  # Hollingham (2026) — 2026-11-24 (D-341 draft). CONSTANT_SOURCES gains
#   src/utils/publication.py, the publication years of the cited works (citation years become fields).
# 1.44.0  # Hollingham (2026) — 2026-11-24 (J-15, T-208). The two Script 50 tables move with the split: 50_36 to
#   50e_drier_epochs/, 50_24 to 50d_two_stores/. 1.43.0: 2026-11-23 (J-32). 25_03 n_wells_within_reach and 25_02_per_well_summer_min_slopes.csv
#   (keyed by well) registered, for Paper C SI S1.5.
# 1.42.1  # Hollingham (2026) — 2026-11-22 (2026-11-22f). 03_06_leave_one_out.csv registered, keyed (Cluster_Label, Excluded_Well)
#   (basis, pet, quantity), so Paper M §3 can bind the year Penman–Monteith inputs begin (first_year, 1957) as a
#   field (Martin 2026-11-21: "all dates should be fields!"; a year is a number).
__version_prev2__ = "1.41.0"  # Hollingham (2026) — 2026-11-17 (D-334, T-213). 16_water_bal_table.csv registers Model B's
#   head-space columns (Recharge_B ... ET_B_pct, LCSC_B_pct): Table 5 and report9's recharge sentence quote them.
__version_prev__ = "1.40.0"  # Hollingham (2026) — 2026-11-13 (D-332, J-9 phase 3). Model A's beside-columns become citable:
#   09b_02 baci_db3_pct_model_a and 08_perwell_nse SSM_NSE_model_a, so the Methods Supplement's Model A clauses bind as fields.
# 1.39.0  # Hollingham (2026) — 2026-11-13 (D-332, J-9 phase 2b). Script 08 2.0.0 renamed 08_lcsc_04's columns:
#   Traditional_Model_A -> TLM, StateSpace_Model_B -> SSM_Model_B (now Model B; it held Model A), Delta_B_minus_A ->
#   Delta_SSM_minus_TLM. Rebound to the successors so the documents' numbers surface as drift for phase 3.
# 1.38.0  # Hollingham (2026) — 2026-11-03 (D-296 retirement pass). 14_winter_exceedance.csv and
#   14b_year_of_crossing.csv are no longer published, and the cluster threshold summary has lost its two count
#   columns; their registrations are removed.
# 1.37.0  # Hollingham (2026) — 2026-10-28. 16_water_bal_rec_table and _vol_table register B_drain_frac,
#   B_ET_frac, Lo_drain_frac, Hi_drain_frac (Script 16 1.12.0, D-283), so the partition can be quoted as fields.
# 1.36.0  # Hollingham (2026) — 2026-10-17. Three Paper 2 values registered for its fields
# conversion (T-125): 10a_09 p_vs_one, 10a_10 clearfell_step_fixed1_p, and 10f_01's per-well Step_m (by Well);
# a constant defined as A +/- B of two constants registers its value (CURRELI_SD16_SD15B_GAP_M; Martin 22:12).
# 1.35.0 — 2026-10-15. Claims register: range and comparison rules whose
# bounds are pipeline values, not typed numbers (spec NRG_spec_claims_range_rules_2026-10-15; Martin 05:57 "i approve
# include the first optional rule"): outside:<col>:<lo_col>:<hi_col>, inside:<col>:<lo_col>:<hi_col> (bounds read
# from the same row, in either order) and cmp:<col>:<gt|lt>:<expect2> (the selected row against another row's value
# in the same column). --selftest-claims proves each rule can come out false.
# 1.34.2  # Hollingham (2026) — 2026-10-14 (D-262). 16_water_bal_vol_table ET_total_mid/lo/hi_mm_yr
# (I + ET, Script 16 1.10.0) registered.
# 1.34.1  # Hollingham (2026) — 2026-10-10. 26_msl_5yr_per_cluster MSL5_m_bg_std registered (report9 §4.8.3,
#   Martin "5 a": the within-cluster spread per cluster).
# 1.34.0  # Hollingham (2026) — 2026-10-10. Emit-first report9 (spec NRG_spec_emit_first_report9_2026-10-09):
#   EXTRA_VALUE_TABLES gains the cells report9 quotes that no value table covered (38 files, columns only; a column
#   already registered is never registered twice), so they can be bound as number fields and checked for drift.
# 1.33.0  # Hollingham (2026) — 2026-10-08. Script 08 1.7.0 (D-244) columns registered so Paper M's
#   benchmark section can cite them: 08_cluster_nse_medians median_SSM_NSE, median_ModelB_NSE, median_dNSE_ModelB,
#   positive_{TLM,SSM,ModelB}_NSE; 08_perwell_nse ModelB_NSE, dNSE_ModelB.
# 1.32.0  # Hollingham (2026) — 2026-10-01. D-216: Script 26b 2.0.0 replaced the one-month
#   spring rate with the sustained Model B response, renaming its columns. The two 26b tables register
#   msl5_shift_sustained_m and spring_one_month_rate_model_a_m (summary) and msl5_shift_sustained_mean_m /
#   _median_m (per well) in place of spring_delta_h_mean_m / _median_m.
# 1.31.0  # Hollingham (2026) — 2026-09-30. Tuple constants in config.py register their
#   members as NAME[i] (PEARSON_DELTA_SENS[0] = 0.03 …), so a sentence quoting a sensitivity threshold
#   can trace to it (Martin, proof queue: the 0.03 "same as the 0.05 in this sentence").
# 1.30.0  # Hollingham (2026) — 2026-09-28. T-91: twelve tables the report and the
#   Methods Supplement quote cell by cell are registered (25_12, 25_15, 25_10, 26_ewi_msl5_comparison,
#   22_05, 22_model_b_fits, 23_ridge_lag_fits, 06_pear_membership_audit_sitewide, 03_master_data,
#   14_annual_extremes, 29_headline_models, 10n_04_pretrend).
# 1.29.0  # Hollingham (2026) — 2026-09-27. 26_ebf_prediction_summary.csv
#   registered (metric: n, pearson_r, r_ci_lo, r_ci_hi) — the Figure 48 caption quotes each
#   metric's r, and 19_scenario_perwell.csv (scenario, season, well: dh_m, we_mm) (T-84).
# 1.28.9  # Hollingham (2026) — 2026-09-26. 09b_01/09b_02 baci_db3_pct
#   registered (T-84): the Methods Supplement quotes the per-well and centroid shifts.
# 1.28.8  # Hollingham (2026) — 2026-09-26. 09d_01/09d_02 scenario comparison
#   tables registered (T-84): report9 §4.5.6 and the MS quote every bar.
# 1.28.7  # Hollingham (2026) — 2026-09-24. 03_18_datum_invariance.csv (T-74) and
#   07_05_clusters_vs_covariates.csv (T-73) registered: report8 §3.4.1 / §3.2 and report9
#   §4.9.1 / Figure 50 quote them.
# 1.28.6  # Hollingham (2026) — 2026-09-23. A quoted value with a thousands
#   separator (1,269) compares equal to the pipeline's 1269: the separator is a rendering.
# 1.28.5  # Hollingham (2026) — 2026-09-22. 26_msl5_vs_min5_per_cluster.csv registered (T-64).
# 1.28.4  # Hollingham (2026) — 2026-09-22. 25_09_season_interaction_test.csv
#   (γ) and 25_08_spring_vs_summer_comparison.csv registered: the spring modulation
#   of the coastal gradient went 0.126 -> 0.323 under D-189 and nothing gated it.
# 1.28.3  # Hollingham (2026) — 2026-09-22. check_index resolves a row's
#   value by (source_csv, key) before falling back to the key alone: a label
#   repeated across files (the seasonal trend and transfer-function tables) no
#   longer reads as drifted because another file's row won the label-only map.
# 1.28.2  # Hollingham (2026) — 2026-09-22. 32_cluster_summary.csv and
#   33_cluster_summary.csv registered (the §4.12 cluster means, Scripts 32 1.6.0 /
#   33 1.5.0); 32_site_mean_trend's p_ar and bootstrap bounds join its columns.
# 1.28.1  # Hollingham (2026) — 2026-09-21. Table 20 source is
#   26_curreli_min_cluster_threshold_summary.csv, keyed (window_years, cluster_label) (D-190).
# 1.28.0  # Hollingham (2026) — 2026-09-21. A report-numbers Parameter that
#   repeats within its file (one row per cluster or well: cluster_stability_median,
#   Tier2_BACI_shift, water_balance_residual_pct) is labelled "Parameter · Well · Era"
#   so each row is its own value. Until now the five rows shared one label and
#   check_index kept the FIRST — "Main Forest (stability 1.00)" was checked against
#   C1, and the proof copy could not tell C1's elevation range from C4's.
#   Single-row Parameters keep their bare label; nothing already indexed moves.
# 1.27.0  # Hollingham (2026) — 2026-09-21. Script 02's partition diagnostics
#   registered: 02_04_bootstrap_stability_summary keyed (k, cluster_label) — the
#   new canonical label column, so "Main Forest (stability 1.00)" reaches the right
#   row — and 02_06_k_sweep_validation keyed k (report8 §3.2.3; Martin: "these are
#   all to do with the clustering, the numbers cant be that hard to allocate").
# 1.26.0  # Hollingham (2026) — 2026-09-21. 03_17_upstand_frame_sensitivity
#   registered, keyed (block, key): report8 §3.1.1 quotes its summary row
#   corr_upstand_vs_d_beta_3 (−0.853) and it traced to nothing (Martin: "I am most
#   concerned about" it). Recomputed from the per-well block: −0.8527, n = 66.
# 1.25.0  # Hollingham (2026) — 2026-09-20. E22 closed: report9 §4.8.3 and
#   §4.9.6's interannual spring-level SDs (175/251/315/277/404 mm) and the five-year
#   window SEs are `26_index_precision_by_cluster.csv`, REFERENCE scope (the "all"
#   scope gives C5 273/122) — batch 3 reported them as tracing to no file. Keyed on
#   (network_scope, cluster_label). Also 44_04_hindcast_metrics keyed (site_no, well): report6
#   §1 quotes its headline-pairing r and NSE as ranges.
# 1.24.0 — 2026-09-20. Registration pass, batches 2-5
#   (scripts 07-11b, 14-29, 24-26, 30-47; four Sonnet subagents under the same brief,
#   proposals in working/updates/registration_pass_2026-09-20/, applied by the
#   orchestrator after verifying every key unique and every column present): 51
#   more tables the report quotes cell by cell. Batch 1 below. The same check found
#   six EXISTING registrations keyed on a column that does not name a row —
#   10a_01 on Control alone (Forest Impact and Forest Edge collapsed under "Forest",
#   which is how "Forest · Clearfell_p" was ambiguous on the proof page), 10a_09 and
#   10a_10 on control_tier, 10k_03 on zone, 03_04 on Cluster_Label (four lags per
#   cluster), 32_site_mean_trend on period (two bases) — re-keyed on the pair that is
#   unique; no confirmed citation_index row referenced any of them.
#   10c_forest_zone_correlations stays on Coefficient: its two stacked blocks
#   populate disjoint columns, so labels collide but values do not (see 1.8.x note).
# v1.23.0  # Hollingham (2026) — 2026-09-20. Registration pass, batch 1
#   (scripts 00-03; proposals from a Sonnet subagent under
#   working/updates/NRG_brief_registration_pass_2026-09-20.md, applied by the
#   orchestrator): nine tables the report quotes and the value map did not know —
#   00_01 annual climate (both windows) by Year, 00_03 summer warming by year (its
#   trailing stat rows included), 00_04 climatology by month, 01_locations and
#   01_dist_coast_validation by Name, 02_09 amplitude summary by cluster_name,
#   03_09 optimal datums by well, 03_16 Model B persistence by (level, Cluster_Label,
#   well). 02_04_bootstrap_stability_summary was NOT registered: its cluster column
#   is the raw Ward id, non-canonical (as 02_07's is) — E17.
# v1.22.0  # Hollingham (2026) — 2026-09-20. 00_06_pet_monthly_trends joins
#   the value map keyed (window, month): the May/June/July PET trends the abstract
#   and report10 §5.6 quote, emitted by Script 00 1.7.0 (E12).
# v1.21.0  # Hollingham (2026) — 2026-09-20. 09b_04_scenario_comparison
#   joins the value map, keyed (Scenario, Cluster): the abstract's forestry and
#   dry/wet climate figures come from it (Martin: "take the current csvs as
#   up-to-date, revert to 09b numbers"), and it was registered nowhere.
# v1.20.0  # Hollingham (2026) — 2026-09-20. 19_scenario_summary is
#   keyed on (scenario, season, cluster), not cluster alone: keyed on "C4" its
#   25 rows per cluster collapsed under one label, so the abstract's stale
#   "+8.6 mm" clearfell figure could match ANY C4 cell and its corrected "+6.1"
#   (C5 thinning, annual) matched a C4 winter row and read as "same row". The
#   stray second `__version__` assignment below is retired to a comment: it had
#   shadowed this one at runtime since 1.10.0.
# v1.19.0  # Hollingham (2026) — 2026-09-20. _CONSTANT_RE admits a
#   lowercase letter in a constant's name: SD15b, SD15b_REC and SD15b_WINTER
#   (the wet-slack thresholds) join the value map. Three names in config.py
#   are affected, no other file. (The stray second `__version__` below still
#   shadows this one at runtime — flagged by 1.18.0, still not fixed here.)
# v1.18.0  # Hollingham (2026) — 2026-09-04. T7: check_claims
#   now searches a claim's phrase (asserted-and-false) and its `contradicts`
#   wordings in the outputs' note-like CSV columns, not only in documents — a
#   retired claim written into a report_numbers Note is the D-011 failure one
#   step downstream. (NB a pre-existing stray second `__version__` assignment
#   below makes the runtime value stale; flagged, not fixed here.)
# v1.17.0  # Hollingham (2026) — 2026-09-03. The unregistered
#   backlog closes: 28, 14, 11, 35, 11b and 24b and 34 registered, and 33,
#   11b's two per-well tables and 36 deliberately NOT — about 1,400 values
#   for the four lowest quoted ratios, and the NUMBERS section is
#   O(values x corpus). Two directories therefore remain unregistered ON
#   PURPOSE, which is a different state from overlooked and is recorded as
#   such beside the 35 entry.
#
# v1.16.0   # Hollingham (2026) — 2026-09-03. 10c, 26b and 31
#   enter EXTRA_VALUE_TABLES, and collect_values SKIPS NON-FINITE CELLS. A
#   blank numeric cell is "" to csv and NaN to pandas, and float(NaN)
#   succeeds — so where two rows shared a key label the NaN overwrote the
#   real value. 10c stacks two blocks separated by a blank row; every R2 in
#   it read back as nan and four true citations were reported as drifted.
#
# v1.15.0   # Hollingham (2026) — 2026-09-03. Scripts 17 and 38
#   enter EXTRA_VALUE_TABLES, and HISTORY_DOCS stops the CITATION check reading
#   the Decision Log and PARTITION_HISTORY — documents whose job is to record
#   what a value used to be, and which the spread check had always excluded.
#   Script 17 is keyed on (Cluster, Corrected); Script 38 registers only its
#   coast-minus-inland difference, its quoted trend being in a .txt no value
#   table can reach.
#
# v1.14.0   # Hollingham (2026) — 2026-09-03. Script 37 enters
#   EXTRA_VALUE_TABLES. It has no report-numbers file and was in no value table,
#   so collect_values() never read it and not one of its numbers had ever been
#   checked. D-104 corrected its fit on 2026-08-31 and retired every earlier
#   scale factor; the corpus went on quoting them for three days, with report9
#   and the Supplement disagreeing about one of them, and every gate green.
#   Keyed on (window, variant) because 2018_2025 appears twice. W101.
#
# v1.13.0   # Hollingham (2026) — 2026-08-31. The claims register
#   gains a threshold rule, a self-consistency check, and a hard failure for any
#   row it cannot evaluate. Martin: "I don't like the sound of numbers that
#   aren't being checked."
#
#   WHAT WENT WRONG. Paper 1's numbered conclusion 5 said "roughly 29 mm/yr"
#   and "around a third" while Paper 1's own §4.11 and §5 said "roughly 26 mm/yr
#   at 150 m" and "about a quarter", and the committed CSVs agreed with the
#   results section throughout — δ₀ −31.33, the 150 m rate −26.18 ± 1.45, C3's
#   coastal share 22.81%. Nothing fired, and three separate gaps are why.
#
#   (1) `band:<col>:<lo>:<hi>`. The register could express "C4 has the lowest
#   β₃" but not "C3's coastal share is about a quarter", because the rule
#   vocabulary was argmin/argmax only. A share is a threshold claim.
#   `expect` names the row, the band is checked against it, and the selection
#   must match EXACTLY ONE row or the entry faults — a band silently evaluated
#   against the first of several matching rows is worse than no band.
#
#   (2) COMPOSITE KEYS, `key_col = "source+model"`. 25_01_panel_fit_parameters
#   has no single identifying column: `source` matches two models, `model`
#   matches four sources. So the headline coastal fit could not be registered as
#   a claim AT ALL. That is why the coast-edge rate was unwatched.
#
#   (3) `contradicts`, and this is the one that would have caught it. Every
#   other check here asks whether the corpus matches the DATA. No committed
#   value had moved, so that question was answered correctly and the corpus was
#   still contradicting itself. `contradicts` is a pipe-separated list of
#   literal phrasings known to be wrong — in practice, wordings that were in the
#   corpus and were corrected. Their reappearance is a breach whatever the CSV
#   says. Enumerating wrong values in the abstract would be fragile; enumerating
#   the ones that actually occurred is not, and it is the same discipline as
#   keeping a falsified claim in the register so it cannot come back unnoticed.
#
#   AND THE SKIP IS GONE. An unrecognised rule, an absent column, a missing CSV
#   or an ambiguous key used to print SKIP and pass. That left rows sitting in
#   the register looking like cover while nothing evaluated them — the same
#   silent-gap failure as a renamed value column (check_value_columns) and the
#   swallowed git error in push_working. All four now FAULT and gate.

# v1.12.0  # Hollingham (2026) — 2026-08-31. The net is extended
#   on evidence rather than on recollection, and the key may now be composite.
#
#   WHAT WAS MEASURED. Every CSV under outputs/ that no report-numbers file and
#   no value table reaches was tested against the corpus: does a DISTINCTIVE
#   rendering of one of its values appear literally in a swept document?
#   Distinctive means four or more SIGNIFICANT digits — trailing zeros stripped,
#   not just leading ones, so 1.000, 2.000 and 11.00 are rejected. That
#   distinction is the whole difference between a shortlist and a list of
#   everything: with only leading zeros stripped, "1.000" reads as four digits
#   and every table in the tree looks quoted.
#
#   Candidates were then ranked by HIT RATE, not hit count. A per-well table
#   with 400 distinctive values collects chance matches in a 20-Mchar corpus
#   whatever it contains; a five-row summary table whose values keep appearing
#   is being quoted. Ranking by count put a file written the same day, cited
#   nowhere, at the top of the list.
#
#   AND THE FILTER THAT MATTERS MOST: a table is added only for the columns
#   carrying quantities NOT already watched elsewhere. Several of the highest-
#   scoring candidates score highly because they REPEAT the cluster betas, which
#   HEADLINE_TABLES already covers; adding those columns would inflate the index
#   and check the same number five times. The betas are excluded from every
#   table added below.
#
#   COMPOSITE KEYS. Three of the best candidates key on a pair — cluster and
#   scenario, zone and phase, cluster and basis — and the loop assumed a single
#   column, so every second row overwrote the first in the report's vocabulary.
#   `kcol` may now be a tuple, joined with " / ". Backward compatible: a string
#   behaves exactly as before, so no existing entry changes.

# v1.11.0  # Hollingham (2026) — 2026-08-23. M31: a value stored
#   in metres and quoted in millimetres could never match, because check_numbers
#   renders the stored value in its stored unit and no conversion existed. That
#   is not a rare shape: 22 metre-stored keys are quoted in mm at 105 places
#   across 7 documents, including the +113 mm clearfell headline, and NONE of
#   those 105 was covered by any index row or by this scan.
#
#   The pass added below is ADDITIVE — it runs after the same-unit scan and can
#   only add hits, so nothing that passes today can be broken by it. Two guards
#   decide whether it is usable, and both were measured before it shipped:
#
#     >= 3 significant digits   at 2 digits or fewer the mm rendering of a metre
#                               value collides constantly (0, 1, 7, 29 mm) and
#                               admits 160+ noise pairs. searchable() already
#                               enforces MIN_SIG_DIGITS = 3, so it is reused.
#     strict anchoring          at >= 3 digits with the permissive exact-hit
#                               anchor precision is 42%; with the strict anchor
#                               (subject AND quantity) it is 86% on 28 hand-
#                               adjudicated candidates. The strict anchor is not
#                               optional here, and this is also the answer to
#                               M23: the tightening M23 wanted is worth having
#                               exactly where this pass needs it, and nowhere
#                               else — applied to the existing exact-hit path it
#                               loses 102 recognitions and makes triage worse.
#
#   The unit token is also required: the matched number must be followed by mm.
#   Without that the pass is a bare 1000x sweep, which is the collision trap.
#
# v1.10.0  # Hollingham (2026) — 2026-08-22. near_misses() was
#   generating the value's own rendering as a near miss of itself. It excluded
#   k = 0 but not the STRING: 2.0865 renders at 3 dp as "2.087", and so does
#   2.0865 + 0.001, because in binary that sum is 2.08749999999999991. Every
#   document quoting such a number CORRECTLY was reported as drifted. This is
#   the bulk of what made the triage list unreadable (M23).
#
# v1.9.0  # Hollingham (2026) — 2026-08-22. The sweep could tell
#   whether the corpus quotes the COMMITTED value. It could not tell whether the
#   corpus quotes the SAME value in every document, and that is the question that
#   bit: the forest reach was quoted at 220, 223, 225, 228 and 230 m across five
#   documents while the figure rendered 226 and the CSV held 226.442. None of
#   those matched at any searched precision, so the quantity sat in the "not
#   cited anywhere" bin, which is exactly where every deliberately-rounded prose
#   figure lives and where nothing had ever looked.
#
#   Two changes, both asked for by Martin on 2026-08-22:
#     (a) values of magnitude >= LARGE_VALUE_MIN are also searched at dp = 0, so
#         a quantity of order hundreds is findable in the form prose writes it;
#     (b) a new SPREAD check — for a registered quantity, collect EVERY rendering
#         near its anchor across the whole corpus and report the distinct set.
#         It fires on disagreement between documents, whether or not any of the
#         renderings matches the CSV, which is the case the other checks cannot
#         see. Advisory unless --spread-gate.
#
# v1.8.0  # Hollingham (2026) — 2026-08-21. EXTRA_VALUE_TABLES —
#   the third hole. collect_values() reads only *report_numbers*.csv, so any
#   script publishing into the documents without one was never checked at all.
#   Twenty-four output directories carry CSVs and no report-numbers file; the
#   register names the ones whose numbers are quoted, starting with Script 15,
#   which was stale in four of five values and had flipped a published ranking
#   while the gate stayed green.
#
# v1.7.0  # Hollingham (2026) — 2026-08-21. Manifest counts are
#   registered only where a phrase anchor exists. A small integer without one
#   cannot be distinguished from a step index, so the sub-step counts and
#   analytical_phases — the latter cited in no document by standing rule — were
#   reporting every occurrence of "11", "13" and "15" in the corpus as a stale
#   count. Checking a number badly is worse than not checking it: it fills the
#   triage list with noise and the real hits stop being read.
#
# v1.6.1  # Hollingham (2026) — 2026-08-21. The tier and exec
#   phrases needed the number in them. "analytical" and "default pass" sit
#   beside step indices as well as counts — "steps 36-41/50, all analytical-
#   default" — so the loose phrases matched indices and reported 38 and 41 as
#   stale counts. Every manifest phrase now pins {n}.
#
# v1.6.0  # Hollingham (2026) — 2026-08-21. Phrase anchors for the
#   manifest counts. A token anchor cannot separate "50 steps" from "step 50" —
#   both sit beside the word "steps" — so the counts fired on step indices and
#   the triage list was unusable. ANCHOR_PHRASES requires a phrase, in a 60-
#   character window rather than a 400-character one, with the number's own
#   value substituted into the phrase where it belongs.
#
# v1.5.0  # Hollingham (2026) — 2026-08-21. Integer-valued
#   quantities are searched at zero decimal places. The default precision set
#   is [2, 3, 4], so the step count was rendered "50.00" and matched nothing:
#   the manifest counts were registered, anchored and admitted, and still never
#   searched for. Whole numbers now get dp=0 added automatically.
#
# v1.4.0  # Hollingham (2026) — 2026-08-21. Adds the MIXED class,
#   which is where the corpus's real drift has been hiding. check_numbers()
#   stopped at the first document quoting a value correctly and called it
#   settled — so a number corrected in three documents and left stale in seven
#   reported as "cited and current". The scan now continues past that hit and
#   reports the stale occurrences as MIXED, sorted ahead of everything else: a
#   value that is right in one document and wrong in another is a sweep that
#   was started and not finished, which is more urgent than a value uniformly
#   out of date.
#
# v1.3.0  # Hollingham (2026) — 2026-08-21. The manifest counts
#   registered in v1.2.0 still did not fire, for two reasons found by probing
#   rather than by reading: the keys' anchors were the manifest's own field
#   names ("total", "registered") and not the words the documents use, and
#   searchable() rejects two-digit values outright, so "49" was never even
#   searched for. Keys are now named for the document vocabulary, and short
#   values are admitted for anchored manifest keys only. With both in place the
#   step count is found, anchored, in ten documents.
#
# v1.2.0  # Hollingham (2026) — 2026-08-21. Closes the two holes
#   that let stale numbers sit behind a clean gate.
#
#   (1) EVERY OCCURRENCE, not the indexed one. check_index() walks index ROWS,
#   and the index carries one row per (key, document). A value repeated across
#   documents was therefore checked in one of them: the clearfell step was
#   flagged in the Methods Supplement while the same stale figure stood in
#   report10 and in the Conclusions. sweep_repeats() now takes every stale
#   string the index check found and searches the WHOLE corpus for it, so a
#   number that appears in five documents is reported five times.
#
#   (2) THE MANIFEST COUNTS. A number with no key was never checked at all, and
#   the most-repeated numbers in the corpus - the registered step count, the
#   phase count, the tier and exec splits - had none. Registering Script 39
#   moved the step count from 49 to 50 and nine documents went stale in silence.
#   collect_values() now reads outputs/pipeline_manifest.json, so the counts
#   run_analysis.py already guards internally are guarded in the documents too.
#
# v1.1.0  # Hollingham (2026) — 2026-08-20. Matching is now
#        numeric-boundary aware and context aware, and the citation index's
#        stored `before`/`after` slices are finally used for what they were
#        recorded for. Every place that asked `needle in text` asked a
#        substring question and got a substring answer: 0.135 "found" inside
#        the frame height 10.135cm, 1.29 inside 11.298cm, 1.76 inside the
#        summer minimum -1.766 m, 30 inside "Figure 30" and inside "R2 <= 0.30",
#        15.45 inside width="15.45cm". Those matches drove both directions of
#        verdict - a phantom hit reported a value as "cited and current" when
#        no document quotes it, and a phantom near miss put a healthy value on
#        the triage list. `number_spans()` now yields only occurrences that are
#        whole numbers in a citable context, `quotes()` replaces the bare `in`
#        test, and `locate()` picks the occurrence an index row points at by
#        scoring the stored context against the document. No behaviour outside
#        matching changes: the anchor window, the near-miss span, the claims
#        rules and the exit codes are untouched.
#
# 1.0.0  marks the module's state before this change; it carried no
#        __version__ constant previously.

import argparse
import csv
import json
import math
import re
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]

# Mirrors, plus the documents that are already text. Never the ODTs. Keep in
# step with refresh_mirrors.py.
#
# "docs/**/text/*.md" replaces the two narrower docs globs so that adding a
# mirror directory to refresh_mirrors.py is enough - the corpus follows, and a
# document cannot be mirrored but unchecked.
#
# The repo's own markdown and index.html need no mirror: they are text already,
# and strip_markup() handles index.html's HTML. index.html is the only published
# page that states pipeline numbers, and only its step and phase counts were
# protected before 2026-08-18, via the PL markers.
# DOC_GLOBS now lives in tools/doc_globs.py. This file and symbol_check
# each carried a copy, symbol_check's asserting the two 'should never
# diverge' -- and they had: INTERCEPTION_TREATMENT.md was swept here and
# not there. A comment asking for two lists to agree is a request; one
# list is a guarantee.
from doc_globs import DOC_GLOBS


# Paths the report sweeps must never read, whatever the globs above match.
#
# living/ is a separate operational lane (D-063): the Water Watch newsletter and
# the live forecaster feeds. Its hub, readings_living.csv, GROWS EVERY MONTH by
# design, while the report is fitted to a record that record_basis.csv declares.
# A sweep that read living/ would compare corpus numbers against a moving target
# and report drift that is not drift.
#
# It is excluded today only because no glob happens to reach it. That is not a
# guarantee — widening "docs/**/text/*.md" to "**/text/*.md" would pull it in
# silently — so the exclusion is stated here and enforced, rather than left to
# the accident of a pattern.
EXCLUDE_PREFIXES = ("living/",)


def _excluded(rel: str) -> bool:
    return any(rel.startswith(p) for p in EXCLUDE_PREFIXES)

# Headline tables whose values are cited directly rather than via a
# report-numbers key. (csv path, key column, value columns).
# Declared CONSTANTS. config.py and pipeline_params.py hold the pipeline's
# inputs — retreat rates, reference distances, datums, thresholds — and 60 of
# them are quoted somewhere in the corpus while none was a value this check
# could see. pipeline_lint asks whether a constant is a real parameter rather
# than a leftover default; nothing asked whether the PROSE still agrees with it.
#
# Fitted results do NOT belong here and are not read from here. A δ₀ written
# into a constants file would be a hard-coded result that could drift from its
# own fit, which is the thing pipeline_lint --check literals exists to catch.
# Inputs live in config.py; results live in report-numbers files. That is the
# same line the report draws between Methods and Results (D-075).
# 1.45.0 (D-341 draft): src/utils/publication.py holds the publication year of each of Martin's cited works, so a
# citation year can be a field. No pipeline script imports it, so editing it re-runs nothing (code_signature).
CONSTANT_SOURCES = ["src/utils/config.py", "src/utils/pipeline_params.py", "src/utils/publication.py",
                    "src/utils/document_register.py"]   # 2026-11-29: the documents' registered numbers (Martin: "every number should be a field and traceable")
# A constant is a module-level name beginning with a capital that is assigned a
# bare number. It used to require ALL CAPS, which silently dropped the wet-slack
# threshold family — `SD15b = 0.61`, `SD15b_REC`, `SD15b_WINTER` — from the value
# map, so the most-quoted threshold in the corpus was in no citation check
# (found 2026-09-20 by proof_copy; Martin: "can you correct for SD15b?").
_CONSTANT_RE = re.compile(r"(?m)^([A-Z][A-Za-z0-9_]{2,})\s*=\s*(-?\d+(?:\.\d+)?)\s*(?:#|$)")
# 1.31.0: a tuple of numbers registers each member as NAME[i] — PEARSON_DELTA_SENS = (0.03, 0.10),
# DRAWDOWN_K_RANGE_MDAY, DRAWDOWN_B_RANGE_M; the report quotes the members and nothing held them.
_CONSTANT_TUPLE_RE = re.compile(r"(?m)^([A-Z][A-Za-z0-9_]{2,})\s*=\s*\(\s*(-?\d+(?:\.\d+)?(?:\s*,\s*-?\d+(?:\.\d+)?)+)\s*,?\s*\)\s*(?:#|$)")
_CONSTANT_DERIVED_RE = re.compile(r"(?m)^([A-Z][A-Za-z0-9_]{2,})\s*=\s*([A-Z][A-Za-z0-9_]*)\s*([-+])\s*([A-Z][A-Za-z0-9_]*)\s*(?:#|$)")


def _constant_members(txt: str):
    """(NAME[...], value) for every number inside a module-level dict, list or tuple literal (or dict(k=v) call)."""
    import ast
    try:
        tree = ast.parse(txt)
    except SyntaxError:
        return []
    out = []

    def walk(node, key):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict" and not node.args:
            for kw in node.keywords:
                if kw.arg:
                    walk(kw.value, f'{key}["{kw.arg}"]')
        elif isinstance(node, ast.Dict):
            for k, v in zip(node.keys, node.values):
                if isinstance(k, ast.Constant) and isinstance(k.value, (str, int)):
                    walk(v, f'{key}["{k.value}"]' if isinstance(k.value, str) else f"{key}[{k.value}]")
        elif isinstance(node, (ast.List, ast.Tuple)):
            for i, v in enumerate(node.elts):
                walk(v, f"{key}[{i}]")
        elif isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub) and isinstance(node.operand, ast.Constant):
            if isinstance(node.operand.value, (int, float)) and not isinstance(node.operand.value, bool):
                out.append((key, -float(node.operand.value)))
        elif isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if "[" in key:
                out.append((key, float(node.value)))

    for st in tree.body:
        tgt = st.targets[0] if isinstance(st, ast.Assign) and len(st.targets) == 1 else (st.target if isinstance(st, ast.AnnAssign) else None)
        if isinstance(tgt, ast.Name) and re.fullmatch(r"[A-Z][A-Za-z0-9_]{2,}", tgt.id) and st.value is not None:
            if isinstance(st.value, (ast.Dict, ast.List, ast.Tuple, ast.Call)):
                walk(st.value, tgt.id)
    return out


HEADLINE_TABLES = [
    ("outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv",
     "Cluster_Label",
     # Every column the mechanistic table renders, so the whole table is
     # covered rather than four of its six numeric columns.
     ["beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage",
      "R2", "LCSC_percent"]),
]

# LONG tables (T-19, 2026-12-06): one row per (key, metric) with the number in a value column. A
# report line names such a cell "<key> · <metric>", which is how the citation index already keys
# them, so the metric cell takes the place of the column name in the label. (csv path, key
# column, metric column, value column).
LONG_VALUE_TABLES = [
    # report8 §3.1 (datum vs elevation) and report9 (datum vs mean depth); four confirmed index rows
    # that had never been checked.
    ("outputs/03_state_space_model/03_11_datum_confound_diagnostics.csv", "block", "metric", "value"),
]

# Value tables that are NOT report-numbers files but whose numbers reach the
# documents. collect_values() reads outputs/**/*report_numbers*.csv, so a script
# that publishes into the prose without one is invisible to the whole check —
# not "not cited", never looked at. Script 15 was stale in four of five lambda
# values and four of five NSE improvements, and had flipped a published ranking,
# with the gate green throughout. Twenty-four output directories carry CSVs and
# no report-numbers file; these are the ones whose values are quoted.
#   (csv path, key column, value columns)  — same shape as HEADLINE_TABLES.
EXTRA_VALUE_TABLES = [
    ("outputs/15_depth_dependent_pet/15_04_best_params.csv", "Cluster",
     # Best_inv_L_E: the fitted INVERSE attenuation length 1/L_E (D-316, 2026-11-07). The
     # column has been renamed twice — Best_Lambda -> Best_Kappa on 2026-08-27, and
     # Best_Kappa -> Best_inv_L_E now that the published symbol is the LENGTH L_E and not a
     # rate (κ collided with K, saturated hydraulic conductivity, and with Cohen's κ in
     # Script 31). Both renames fail this gate until Script 15 is rerun, because the
     # committed CSV carries the old header until then; that is the gate working.
     ["Best_inv_L_E", "NSE_Iterative", "SSM_NSE", "R2_OneStep"]),
    # Script 19's scenario table. Added 2026-08-28 after the D-046 interception
    # fix moved 69 cells in it and the corpus turned out to quote them in seven
    # documents — none of it visible to any check, because this file has no
    # report-numbers counterpart and was in no value table. The forestry
    # scenarios moved 23-118%; nothing would have said so.
    ("outputs/19_spatial_groundwater/19_scenario_summary.csv", ("scenario", "season", "cluster"),
     ["dh_mean_m", "dh_median_m", "we_mean_mm", "we_median_mm"]),
    # 1.60.0 (T-49, 2026-12-25): the scenario viewer's presets, one row per scenario; MS Sub-script 19
    # (scenario viewer) quotes every multiplier pair, including the C3f interception after clearfell and thinning
    ("outputs/19_spatial_groundwater/19_scenario_presets.csv", "scenario",
     ["p_winter", "p_summer", "pet_winter", "pet_summer", "interception_c4", "interception_c3f",
      "b2_winter", "b2_summer"]),
    ("outputs/09_scraping_intervention/09b_04_scenario_comparison.csv", ("Scenario", "Cluster"),
     ["Delta_storage_sustained_mm"]),
    ("outputs/00_climate_summary/00_06_pet_monthly_trends.csv", ("window", "month"),
     ["slope_mm_per_yr", "p_value", "r2", "n_years"]),
    # J-27 (1.42.0): Script 50's PET comparison, one row per (basis, pet, quantity); Paper M §3 binds
    # all / first_year (the first year Penman–Monteith can be computed) as a field.
    ("outputs/50e_drier_epochs/50_36_pet_comparison.csv", ("basis", "pet", "quantity"),
     ["value"]),
    # 2026-11-22f (1.42.1): Script 03's leave-one-out sweep, one row per (cluster, excluded well); the MS
    # quotes the C4 R² recoveries and the per-cluster beta_1 widths from it
    ("outputs/03_state_space_model/03_06_leave_one_out.csv", ("Cluster_Label", "Excluded_Well"),
     ["beta_1_recharge", "R2"]),
    # --- registration pass batch 1 (2026-09-20): tables the report quotes cell by cell
    ("outputs/00_climate_summary/00_01_annual_climate_summary.csv", "Year",            # report9 §4.1.1 wettest/driest years
     ["Annual_P_mm", "Annual_PET_mm", "P_PET_ratio", "Months_complete"]),
    ("outputs/00_climate_summary/00_01_annual_climate_summary_short.csv", "Year",
     ["Annual_P_mm", "Annual_PET_mm", "P_PET_ratio", "Months_complete"]),
    ("outputs/00_climate_summary/00_03_summer_warming_stats.csv", "year",             # abstract, §4.1.1: post-2013 anomaly; stat rows keyed by name
     ["summer_max_mean", "anomaly_vs_pre2013"]),
    ("outputs/00_climate_summary/00_04_climatology.csv", "month",                     # §4.1.1 monthly P / PET climatology
     ["P_mm", "PET_mm"]),
    ("outputs/01_dist_coast_validation.csv", "Name",                                  # report8 §3.5.3
     ["dist_coast_m", "dist_recomputed_m", "abs_diff_m"]),
    ("outputs/01_locations.csv", "Name",                                              # report8 §3.1.1, §3.2.3, §3.5.5 (no coordinates)
     ["DEM_Ground_Elev", "Upstand_m", "dist_1998_replant_m", "dist_broadleaf_restock_m"]),
    ("outputs/02_clustering/02_09_cluster_amplitude_summary.csv", "cluster_name",     # report9 §4.2.1
     ["amplitude_damping_pct", "amplitude_damping_pct_climnorm", "median_summer_min_post2018"]),
    ("outputs/03_state_space_model/03_09_well_optimal_datums.csv", "well",            # report10 §5.6.3
     ["optimal_datum_primary", "beta_1_at_max", "beta_2_at_max", "beta_3_at_max", "beta_3_at_uniform",
      "R2_gain_max_vs_uniform", "optimal_datum_secondary", "beta_3_at_secondary"]),
    ("outputs/03_state_space_model/03_18_datum_invariance.csv", "Cluster_Label",     # report8 §3.4.1, report9 §4.9.1 / Figure 50 (T-74)
     ["aic_optimal_datum_m", "R2_at_optimum", "R2_at_datum", "delta_R2_datum_vs_optimum",
      "delta_AIC_datum_vs_optimum", "flux_fraction_of_deepest", "flux_frac_ge_80pct_from_m",
      "flux_frac_ge_90pct_from_m", "model_b_zero_drainage_level_m", "well_median_max_R2_datum_m",
      "well_min_max_R2_datum_m", "well_max_max_R2_datum_m", "well_max_R2_gain", "well_median_R2_gain",
      "beta3_order_invariant_from_m", "flux_order_invariant_from_m", "all_beta3_pos_sig_from_m"]),
    ("outputs/07_spatial_coefficients/07_05_clusters_vs_covariates.csv", ("panel", "coefficient"),   # report8 §3.2 (T-73)
     ["R2_adj_covariates", "R2_adj_with_clusters", "delta_AIC", "F_pvalue", "n"]),
    ("outputs/03_state_space_model/03_16_model_b_persistence.csv", ("level", "Cluster_Label", "well"),   # report12 §7
     ["t_half_A_months", "t_efold_B_months", "t_half_B_months", "alpha_B",
      "ratio_t_half_A_over_B"]),   # 1.51.0: the MS S.3 A/B half-life ratios (J-49, card ms-c1)
    ("outputs/03_state_space_model/03_17_upstand_frame_sensitivity.csv", ("block", "key"),   # report8 §3.1.1 (RB-03c)
     ["value", "upstand_m", "d_beta_1", "d_beta_2", "d_beta_3", "beta_3_ground_frame"]),
    ("outputs/02_clustering/02_04_bootstrap_stability_summary.csv", ("k", "cluster_label"),   # report8 §3.2.3
     ["n_wells", "median_stability", "min_stability"]),
    ("outputs/02_clustering/02_06_k_sweep_validation.csv", "k",                             # report8 §3.2.3, Figure 6
     ["silhouette", "calinski_harabasz", "merge_distance", "min_cluster_size", "max_cluster_size", "n_singletons"]),
    # --- registration pass batches 2-5 (2026-09-20): tables the report quotes cell by cell
    ("outputs/07_spatial_coefficients/07_coeff_maps_data.csv", "Name_Original",    # report8 3.2.3, report9 4.2.2, report9 4.9.2
     ["dem", "beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage", "pvalue_beta_1", "pvalue_beta_2", "pvalue_beta_3", "Model_R2"]),
    ("outputs/08_model_benchmarking/08_cluster_nse_medians.csv", "Cluster",    # report9 4.4, report10 5.2.4
     ["median_dNSE", "median_TLM_NSE", "median_SSM_NSE", "median_ModelB_NSE", "median_dNSE_ModelB",
      "positive_TLM_NSE", "positive_SSM_NSE", "positive_ModelB_NSE"]),
    ("outputs/08_model_benchmarking/08_lcsc_04_table3_benchmark_summary.csv", "Metric",    # report9 4.4, report10 5.2.4, report10 5.7.8
     ["TLM", "SSM_Model_B", "Delta_SSM_minus_TLM"]),
    ("outputs/08_model_benchmarking/08_perwell_nse.csv", "Well",    # report6 1, report9 4.4
     ["TLM_NSE", "SSM_NSE", "dNSE", "ModelB_NSE", "dNSE_ModelB", "SSM_NSE_model_a",
      "MHW_NSE", "WB_NSE"]),    # 1.54.0: Paper M v1_71's scorecard (CEH14 at mean high water); 1.58.0: WB_NSE, Paper M v1_119's Table 4
    ("outputs/08_model_benchmarking/08_wellset_nse_medians.csv", "well_set",    # 1.58.0: Paper M v1_119 §4.1 (main forest)
     ["median_WB_NSE", "median_TLM_NSE", "median_ModelA_NSE", "median_ModelB_NSE"]),   # 1.59.0: Paper M v1_126 §4.1
    ("outputs/09_scraping_intervention/09_scrape_02_beta3_significance.csv", ("Well", "Era"),    # report9 4.5.3, report10 5.8.2
     ["beta_3_drainage", "P_Value", "Conf_Low", "Conf_High"]),
    ("outputs/09_scraping_intervention/09b_01_individual_well_baci.csv", "well",    # report10 5.3.1, report10 5.4.3, report10 5.8.2
     ["dist_m"]),
    ("outputs/09_scraping_intervention/09c_01_summer_minima.csv", ("Well", "Year"),    # report9 4.11, report10 5.4.1
     ["Summer_min_m", "Climate_ctrl_centroid_m", "Gap_climate_m", "Paired_ctrl_m", "Gap_paired_m"]),
    ("outputs/09_scraping_intervention/09c_02_summer_minima_shifts.csv", ("Well", "Control"),    # report8 3.5.3, report9 4.5.4
     ["Pre_mean_gap_m", "Post_mean_gap_m", "Shift_m", "Shift_mm", "t_stat", "p_value"]),
    ("outputs/09_scraping_intervention/09c_05_spring_means.csv", ("Well", "Year"),    # report9 4.5.2, report9 4.5.4, report10 5.7.2
     ["Spring_mean_m", "Climate_ctrl_centroid_m", "Gap_climate_m", "Paired_ctrl_m", "Gap_paired_m"]),
    ("outputs/09_scraping_intervention/09c_06_spring_means_shifts.csv", ("Well", "Control"),    # report8 3.1.1, report9 4.11
     ["Pre_mean_gap_m", "Post_mean_gap_m", "Shift_m", "Shift_mm", "t_stat", "p_value"]),
    ("outputs/09_scraping_intervention/09d_02_summer_scenario_comparison.csv", "Scenario",    # report9 4.5.6
     ["Delta_storage_sustained_summer_mm"]),
    ("outputs/10_clearfell_baci/10a_12_control_subset_sensitivity.csv", ("subset", "drift_variant"),    # report8 3.5.4, report9 4.6.8
     ["step_mm", "se_mm", "p"]),
    ("outputs/10_clearfell_baci/10a_13_era_split.csv", ("contrast", "drift_mode", "era"),    # report9 4.6.8
     ["step_mm", "se_mm", "p"]),
    ("outputs/10_clearfell_baci/10d_02_summer_minima_shifts.csv", ("Well", "Tier", "Control"),    # report9 4.6.4
     ["Pre_mean_gap_m", "Post_mean_gap_m", "Shift_m", "Shift_mm", "t_stat", "p_value"]),
    ("outputs/10_clearfell_baci/10d_08_spring_mixed_model_results.csv", ("Control", "Tier"),    # report9 4.6.7
     ["Clearfell_coef_m", "Clearfell_SE_m", "Clearfell_p", "Scraping_coef_m", "Scraping_p"]),
    ("outputs/10_clearfell_baci/10g_03_clearfell_transect_steps.csv", "Well",    # report8 3.5.4
     ["Distance_m", "Scrape_era_mean_m", "Post_fell_mean_m", "Step_change_m"]),
    ("outputs/10_clearfell_baci/10h_01_synthetic_calibration.csv", "Well",    # report8 3.5.4
     ["N_cal", "R2_cal", "RMSE_mm", "Hindcast_months", "PreScraping_months_gained", "PostFell_divergence_mm", "PostFell_divergence_p", "PostFell_divergence_n"]),
    ("outputs/10_clearfell_baci/10j_01_monthly_contrast_results.csv", "estimator",    # report9 4.6.3
     ["clearfell_step_m", "clearfell_step_se_m", "clearfell_ci_lo_m", "clearfell_ci_hi_m", "clearfell_p", "scraping_step_m", "scraping_step_se_m", "scraping_p", "edge_post_b_m", "edge_post_p", "edge_scraping_b_m", "edge_scraping_p"]),
    ("outputs/10_clearfell_baci/10l_01_four_zone_summer_results.csv", "zone",    # report9 4.6.4
     ["clearfell_step_m", "clearfell_step_se_m", "clearfell_ci_lo_m", "clearfell_ci_hi_m", "clearfell_p", "R2", "N"]),
    ("outputs/10_clearfell_baci/10l_06_four_zone_spring_results.csv", "zone",    # report9 4.6.4
     ["clearfell_step_m", "clearfell_step_se_m", "clearfell_ci_lo_m", "clearfell_ci_hi_m", "clearfell_p", "R2", "N"]),
    ("outputs/10_clearfell_baci/10l_08_c3warren_spring_means.csv", ("Well", "Year"),    # report9 4.12
     ["Spring_mean_m"]),
    ("outputs/11b_spatial_thresholds/11b_03_pflood_per_well.csv", "well",    # report9 4.7.4, report10 5.9
     ["depth_bg", "pflood_mm"]),
    ("outputs/11b_spatial_thresholds/11b_06_pflood_cluster_summary.csv", "Cluster_Label",    # report9 4.7.4, report10 5.9
     ["pflood_min", "pflood_max", "pflood_median", "m_P"]),
    ("outputs/16_water_balance/16_water_bal_rec_table.csv", "Label",    # report9 4.2.3
     ["Winter_dh_mm_month", "N_winter", "Summer_dh_mm_month", "N_summer", "ET_mm_month", "Rec_drain_frac", "Rec_ET_frac", "SSM_drain_frac", "SSM_ET_frac", "Mid_drain_frac", "Spread_pp",
      "B_drain_frac", "B_ET_frac", "Lo_drain_frac", "Hi_drain_frac"]),   # Script 16 1.12.0 (D-283)
    ("outputs/16_water_balance/16_water_bal_vol_table.csv", "Label",    # report9 4.2.3
     ["P_mm_yr", "PET_mm_yr", "I_mm_yr", "P_net_mm_yr", "P_minus_PET_mm_yr", "ET_mid_mm_yr", "ET_lo_mm_yr", "ET_hi_mm_yr", "Drain_mid_mm_yr", "Drain_lo_mm_yr", "Drain_hi_mm_yr", "ET_total_mid_mm_yr", "ET_total_lo_mm_yr", "ET_total_hi_mm_yr",
      "B_drain_frac", "B_ET_frac", "Lo_drain_frac", "Hi_drain_frac"]),   # Script 16 1.12.0 (D-283)
    ("outputs/15_depth_dependent_pet/15_03_benchmark_table.csv", "Cluster",    # report10 5.2.2
     ["Delta_NSE"]),
    ("outputs/20_spatial_figures/20_drawdown_perwell.csv", "well",    # report9 4.11
     ["dd_mm", "dist_forest_m", "dist_cost_m"]),
    ("outputs/20_spatial_figures/20_msl5_change_perwell.csv", "well",    # report9 4.12, report8 3.8.1, report (front matter)
     ["MSL5_bg_2017_m", "MSL5_bg_2023_m", "raw_change_mm"]),
    ("outputs/20_spatial_figures/20_residual_perwell.csv", "well",    # report9 4.9.6
     ["residual_wb"]),
    ("outputs/21_forestry_scenarios/21_forestry_02_distributions_means.csv", ("Group", "Phase"),    # report10 5.8.1
     ["N_summers", "Mean_depth_m", "Median_depth_m", "SD_depth_m", "Min_depth_m", "Max_depth_m", "Pct_below_SD16"]),
    ("outputs/21_forestry_scenarios/21_forestry_03_scraping_era_means.csv", ("Well", "Era"),    # report9 4.5.4
     ["N_summers", "Mean_depth_m", "SD_depth_m", "Min_depth_m", "Max_depth_m"]),
    ("outputs/29_within_c3_variance/29_within_c3_variance.csv", "Match_ID",    # report10 5.4.2
     ["dist_ceh36_m", "dist_forest_m", "slope_m_yr", "slope_r2", "delta_coast_exp_m_yr", "model_R2", "recession_time_months", "mean_head_maod", "depth_to_water_m", "summer_min_mean_maod", "winter_max_mean_maod", "seasonal_amplitude_m", "summer_min_depth_m", "winter_max_depth_m"]),
    ("outputs/25_coastal_gradient/25_01_panel_fit_parameters.csv", ("source", "model"),    # report9 4.10.2, report12 7, report8 3.7.4
     ["n_obs", "n_wells", "delta_0_mm_yr", "delta_0_se", "L_m", "L_se", "c_mm_yr", "beta_forest_mm_yr", "beta_forest_se_mm_yr", "ref_distance_m", "delta_ref_mm_yr", "delta_ref_se"]),
    ("outputs/25_coastal_gradient/25_03_cluster_partition.csv", "cluster_label",    # report9 4.10.2, report9 4.10.3, report12 7
     ["coastal_gradient_mm_yr", "climate_cwb_mm_yr", "far_field_offset_mm_yr", "climate_plus_far_field_mm_yr", "unexplained_mm_yr"]),
    ("outputs/25_coastal_gradient/25_04_baci_corroboration.csv", ("control_tier", "impact_zone"),    # report9 4.10.2
     ["drift_scale", "d_target_m", "d_control_m", "model_predicts_mm_yr"]),    # 1.55.0: report N26/N28
    ("outputs/25_coastal_gradient/25_14_correction_diagnostic.csv", ("metric", "fit_label", "tier"),    # report10 5.7.x (N28b)
     ["predicted_diff_vs_impact_mm_yr"]),
    ("outputs/11_forecasting_thresholds/11_forecast_pflood_threshold_equations.csv", "Cluster",    # report8 3.6.1 (N21g)
     ["implied_datum_m"]),
    ("outputs/25_coastal_gradient/25_14_correction_diagnostic_spring.csv", ("fit_label", "tier"),    # report10 5.7.5, report10 5.7.7
     ["n_slopes_used", "predicted_diff_vs_impact_mm_yr"]),
    ("outputs/25_coastal_gradient/25_16_delta0_leave_one_out.csv", "well",    # report9 4.10.2
     ["d_delta_0_mm_yr", "d_delta_ref_mm_yr"]),
    ("outputs/26_van_willegen_msl/26_ebf_prediction_summary.csv", "metric",    # report (front matter), report10 5.7.6, report12 7
     ["n", "pearson_r", "williams_p_vs_ewi_annual"]),
    ("outputs/26_van_willegen_msl/26_index_precision_by_cluster.csv",    # report9 4.8.3, 4.9.6 (reference scope)
     ("network_scope", "cluster_label"),
     ["n_wells_with_springs", "t_R_months_median", "rho_lag1_mean", "spring_sd_mm_median",
      "msl5_window_se_mm_median"]),
    ("outputs/26_van_willegen_msl/26_curreli_min_cluster_threshold_summary.csv",    # report9 4.8.3, Table 20 (D-190)
     ("window_years", "cluster_label"),
     ["MINw_current_m_bg", "MSL5_current_m_bg"]),
    ("outputs/26_van_willegen_msl/26_msl_5yr_per_cluster.csv", ("cluster_label", "window_end_year"),    # report9 4.8.3
     ["MSL5_m_bg_mean", "MSL5_m_bg_median", "MAX5_m_bg_mean", "MAX5_m_bg_median"]),
    ("outputs/30_c4_drainage_identifiability/30_c4_centroid_sensitivity.csv", "basis",    # report10 §5.2.3
     ["beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage", "se_beta_3", "pvalue_beta_3", "recession_1_over_b3_months", "half_life_months", "R2"]),
    ("outputs/30_c4_drainage_identifiability/30_c4_identifiability_by_cluster.csv", "cluster",    # report10 §5.2.3
     ["beta3", "se3", "p3", "VIF", "corr_PET_hd", "cond", "hd_mean", "hd_sd", "hd_range", "rec_headdep", "rec_p"]),
    ("outputs/30_c4_drainage_identifiability/30_c4_perwell_beta3.csv", "well",    # report10 §5.2.3
     ["beta3", "se3", "p3", "VIF", "hd_sd", "beta3_full", "se3_full", "p3_full", "VIF_full", "hd_sd_full"]),
    ("outputs/32_differential_movement/32_differential_movement_per_well.csv", "key",    # report8 §3.1, report9 §4.12
     ["slope_mm_yr_2011_2025", "p_ar_2011_2025", "boot_lo_mm_yr_2011_2025", "boot_hi_mm_yr_2011_2025", "slope_mm_yr_2005_2025", "p_ar_2005_2025", "boot_lo_mm_yr_2005_2025", "boot_hi_mm_yr_2005_2025"]),
    ("outputs/33_envelope_amplification/33_envelope_per_well.csv", "key",    # report9 §4.12, report10 §5.3.2
     ["dry_m", "wet_m", "swing_mm", "amplification"]),
    ("outputs/33_envelope_amplification/33_envelope_per_well_recent.csv", "key",    # report9 §4.12
     ["dry_m", "wet_m", "swing_mm", "amplification"]),
    ("outputs/40_shoreline_retreat/40_01_epoch_series.csv", ("from_epoch", "to_epoch", "basis"),    # report8 §3.8.2
     ["rate_m_yr", "min_rate_m_yr", "years", "n"]),
    ("outputs/40_shoreline_retreat/40_03_control.csv", "pair",    # report8 §3.8.2
     ["median_abs_m", "p90_abs_m", "p95_abs_m", "max_abs_m", "n"]),
    ("outputs/41_canopy_cover/41_01_canopy_index.csv", ("region", "imagery_date", "frame"),    # report9 §4.6.8, report10 §5.5
     ["index", "ratio_to_conifer"]),
    ("outputs/44_ranwell_hindcast/44_04_hindcast_metrics.csv", ("site_no", "well"),    # report6 §1, report10 §5.7.9 (r 0.74--0.91; NSE 0.32--0.80)
     ["r", "nse_after_offset", "offset_m", "n", "range_obs_m", "range_model_m"]),
    ("outputs/44_ranwell_hindcast/44_05_level_change.csv", ("row", "site_no"),    # report10 §5.7.9
     ["nearest_well_m", "delta_m", "z", "sigma_total_m", "chi2_per_dof"]),
    ("outputs/45_wet_area/45_01_wet_area_model.csv", "cls",    # report9 §4.8.5
     ["a", "b", "h_min", "h_max"]),
    ("outputs/03_state_space_model/03_04_lag_diagnostic.csv", ("Cluster_Label", "Lag_months"),    # report10 §4.4 lag-1 (2026-12-19g)
     ["R2", "beta_1_recharge", "pvalue_beta_1"]),
    ("outputs/32_differential_movement/32_site_mean_trend.csv", ("basis", "period"),
     ["slope_mm_yr", "resid_sd_mm", "min_detectable_mm_yr", "p_ar", "boot_lo_mm_yr", "boot_hi_mm_yr"]),
    ("outputs/26_van_willegen_msl/26_msl5_vs_min5_per_cluster.csv", "cluster_label",    # MS S.18 (Script 26 1.14.0, T-64)
     ["n_wells", "MSL5_m_bg_mean", "MIN5_m_bg_mean", "MIN5_minus_MSL5_m"]),
    ("outputs/25_coastal_gradient/25_09_season_interaction_test.csv", "model",    # MS S.15, SM S8.4, Paper 1 §4, SI (the γ nobody gated: 0.126 -> 0.323 under D-189)
     ["gamma_spring_modulation", "gamma_se", "gamma_t", "gamma_p"]),
    ("outputs/25_coastal_gradient/25_08_spring_vs_summer_comparison.csv", "cluster_label",    # SM S8.4 / Table S8.2
     ["observed_centroid_mm_yr_summer", "observed_centroid_mm_yr_spring", "observed_balanced_annual_mean_mm_yr_summer",
      "observed_balanced_annual_mean_mm_yr_spring", "coastal_gradient_mm_yr_spring", "unexplained_mm_yr_spring",
      "coastal_gradient_pct_of_basis_spring"]),
    ("outputs/32_differential_movement/32_cluster_summary.csv", ("period", "cluster_label"),    # report9 §4.12, report10 §5.7.5 (Script 32 1.6.0)
     ["slope_mean_mm_yr", "slope_min_mm_yr", "slope_max_mm_yr", "n_wells", "n_sig_ar"]),
    ("outputs/33_envelope_amplification/33_cluster_summary.csv", ("panel", "cluster_label"),    # report9 §4.12, report10 §5.1, report12 (Script 33 1.5.0)
     ["dry_m_mean", "wet_m_mean", "swing_mm_mean", "amplification_mean", "n_wells"]),
    ("outputs/22_residual_lag_analysis/22_06_ssm_cluster_mean_inference.csv",
     "Cluster_Label", ["R2", "durbin_watson", "ar1_phi"]),
    ("outputs/39_ccw_hindcast/39_01_hindcast_per_well.csv", "well",
     ["nse", "pearson_r", "bias_m", "epoch_shift_m"]),

    # ── Added 2026-09-03 (W101). SCRIPT 37 WAS IN NO VALUE TABLE AND HAS NO
    # report-numbers FILE, so not one of its numbers had ever been looked at.
    # D-104 corrected the fit on 2026-08-31 — 29 of 59 wells had reached it
    # with fabricated zero predictors and four had defeated the C1 sluice
    # exclusion — and explicitly retired every pre-correction scale factor, CI,
    # R2 and n. The corpus went on quoting them for three days: report9 carried
    # s_cf 3.72 against a committed 1.65 and an intercept of -559 against -593,
    # while the Supplement carried s_coast 0.53 against report9's own 0.51 —
    # two documents disagreeing about one number, with every gate green,
    # because nothing was watching this file.
    # The key is (window, variant): 2018_2025 appears twice, once as the
    # primary fit and once as the broadleaf-covariate sensitivity, and keying
    # on the window alone would silently collapse them.
    # ── Added 2026-09-03: the remaining nine, closing the backlog of output
    # directories that publish into the documents with no report-numbers file.
    #
    # Three rules applied throughout, each learned earlier the same day:
    #   - a composite key wherever the rows need one (Script 37's window/variant,
    #     Script 17's Cluster/Corrected);
    #   - columns that REPUBLISH a value another table already carries are
    #     omitted — beta_1/2/3, Sy, and the E/N/Cluster identifiers — because
    #     registering them checks one number twice under two keys;
    #   - a large raw series is not registered: a per-month or per-year working
    #     table proposes coincidences, not citations.

    # 28, 31.6% quoted. The per-well de-trending record behind D-104's C2/C3
    # test. dist_coast_m is omitted: it is well_metadata's number, restated.
    ("outputs/28_c3_detrend/28_c3_detrend.csv", "Match_ID",
     ["empirical_slope_m_yr", "model_delta_mm_yr", "total_drift_m", "obs_years"]),

    # 14, 17.1%. The seasonal trend tables are quoted cluster by cluster in
    # report10's ecology sections; 14b's crossing years are quoted with their
    # bootstrap bounds. 14_annual_extremes (204 rows of Cluster x Season x year)
    # is the raw series behind them and is left out.
    ("outputs/14_climate_projections/14_spring_trend_stats.csv", "Cluster",
     ["n_years", "Slope_m_per_yr", "R2", "p_value"]),
    ("outputs/14_climate_projections/14_summer_trend_stats.csv", "Cluster",
     ["n_years", "Slope_m_per_yr", "R2", "p_value"]),
    ("outputs/14_climate_projections/14_winter_trend_stats.csv", "Cluster",
     ["n_years", "Slope_m_per_yr", "R2", "p_value"]),

    # 11, 15.9%. The forecast transfer functions — the a_P / a_h / a_E
    # coefficients W130 renamed, quoted in both Web Tools documents and the
    # Methods Supplement. The SSM betas in the P_flood tables are omitted for
    # the usual reason.
    ("outputs/11_forecasting_thresholds/11_forecast_spring_transfer_functions.csv",
     "Block",
     ["alpha_W_h_max_winter", "a_P_win_to_spr", "a_PET_win_to_spr", "intercept",
      "R2", "n_hydrological_years", "p_value_h_max_winter",
      "p_value_P_win_to_spr", "p_value_PET_win_to_spr", "p_value_intercept"]),
    ("outputs/11_forecasting_thresholds/11_forecast_summer_transfer_functions.csv",
     "Block",
     ["a_P_summer", "a_h_max_winter", "intercept", "R2",
      "n_hydrological_years", "p_value_P_summer", "p_value_h_max_winter",
      "p_value_intercept"]),
    ("outputs/11_forecasting_thresholds/11_forecast_winter_transfer_functions.csv",
     "Block",
     ["a_P_winter", "a_h_min", "intercept", "R2", "n_hydrological_years",
      "p_value_P_winter", "p_value_h_min", "p_value_intercept",
      "std_P_winter", "std_h_min"]),                  # 1.50.0: Script 11 1.9.0's weights (report9 SS4.7.2, J-16 Q6)
    ("outputs/11_forecasting_thresholds/11_forecast_pflood_summary.csv", "Cluster",
     ["alpha", "horizon_n_months", "h_0_m", "P_flood_mm", "lambda_multiplier",
      "slope_A", "intercept_B", "P_clim_mm"]),

    # 35, 15.8%. Per-well amplification, keyed on the well id — which is also
    # the anchor, and a distinctive one.
    #
    # WHAT IS DELIBERATELY NOT HERE, AND WHY. 33's two envelope tables, 11b's
    # two per-well P_flood tables and 36's per-well trend were registered on
    # 2026-09-03 and taken straight back out. Between them they added about
    # 1,400 values — 81% of that day's additions — for the four lowest quoted
    # ratios of the twelve (9.1%, 8.4%, 5.1%), and cite_check's NUMBERS section
    # is O(values x corpus): the full run stopped finishing inside three
    # minutes. T-14 already records that this section "costs minutes and so
    # runs only when someone remembers"; tripling it makes that worse, and a
    # check nobody can afford to run is not a check. The rule stated at the top
    # of this block — a large raw series is not registered — applies to a
    # per-well series too, and these are per-well series with a headline
    # elsewhere. 11b's five-row Table 10 row stays.
    ("outputs/35_amplification_metric/35_per_well_amplification.csv", "key",
     ["swing_mm", "amp_coefficient", "ci_lo", "ci_hi", "se"]),

    # 11b, 8.4%. The per-well P_flood field and the Table 10 spreadsheet row.
    ("outputs/11b_spatial_thresholds/11b_05_table10_pflood_spreadsheet.csv",
     "Cluster", ["Sum_P_clim_mm"]),

    # 24b, 5.8%. Only the five-row cluster contrast: the 60-row monthly
    # climatology and the 62-row per-well table are the working series behind it.
    ("outputs/24b_residual_climatology/24b_02_peak_winter_minus_summer.csv",
     "cluster_label",
     ["n_wells", "winter_mean_m", "summer_mean_m", "winter_minus_summer_m",
      "ci_low", "ci_high", "p_value"]),

    # 36, 5.1%. The absolute climate-removed trend, both windows, with the
    # bootstrap bounds the report quotes beside each well.

    # 34, 1.7% — the lowest of the twelve, registered for completeness rather
    # than because much of it is quoted. Keyed on the window pair: `change_mm`
    # happens to be unique across these 66 rows, but it is the VALUE, and a key
    # that is also a value stops being unique the moment two windows agree.
    ("outputs/34_window_sensitivity/34_window_matrix.csv",
     ("baseline_end", "current_end"), ["change_mm", "n_common"]),

    # ── Added 2026-09-03, the next three of the twelve, ranked by how much of
    # each table the corpus actually quotes (a screen re-run AFTER the builder's
    # minus blindness was fixed, since the first ranking could not see a
    # negative number).
    #
    # 10c, 50.7% quoted. Two tables. The correlations file stacks TWO blocks
    # separated by a blank row, so beta_2 and beta_3 each appear twice as a
    # Coefficient — but the blocks populate disjoint columns, so keying on
    # Coefficient alone emits 26 distinct (label, column) keys and collides on
    # none of them. Checked rather than assumed, because the composite-key trap
    # has now bitten in Script 37 and Script 17.
    ("outputs/10c_forest_zone_analysis/10c_forest_zone_cluster_summary.csv",
     "Metric",
     ["C4_mean", "C4_sd", "C4_min", "C4_max",
      "C5_mean", "C5_sd", "C5_min", "C5_max", "t_statistic", "p_value"]),
    ("outputs/10c_forest_zone_analysis/10c_forest_zone_correlations.csv",
     "Coefficient",
     ["r_vs_Elevation", "p_vs_Elevation", "r_vs_Dist_from_ridge",
      "p_vs_Dist_from_ridge", "r_vs_Easting", "p_vs_Easting",
      "R2_elevation_only", "R2_elevation_plus_dist", "Marginal_gain",
      "R2_elevation_only_LOO"]),

    # 26b, 43.4%. Keyed on (cluster_label, scenario): ten rows are five
    # clusters times two UKCP18 scenarios, and the scenario is exactly what a
    # document means when it says "under the 2080s trajectory". The per-well
    # sibling adds `aggregation` for the same reason. The 120-row monthly
    # delta_h table is deliberately NOT registered — a per-month series is
    # working data, and registering it would propose noise rather than
    # citations.
    ("outputs/26b_van_willegen_msl_projections/26b_msl5_ukcp18_projection_summary.csv",
     ("cluster_label", "scenario"),
     # beta_1_recharge and beta_2_atmospheric_draw are OMITTED, following the
     # precedent above: 26b republishes the cluster SSM coefficients that
     # HEADLINE_TABLES already carries, and registering them here would check
     # one number twice under two keys. Left in, they were 176 of this table's
     # 181 proposals — the table's own quantities are the five MSL5 ones.
     ["msl5_shift_sustained_m", "spring_one_month_rate_model_a_m",
      "msl5_observed_window_mean_m", "msl5_perturbed_window_mean_m",
      "msl5_shift_mean_m", "n_common_window_ends"]),
    ("outputs/26b_van_willegen_msl_projections/26b_msl5_ukcp18_projection_summary_perwell.csv",
     ("cluster_label", "scenario", "aggregation"),
     # same omission, same reason
     ["msl5_shift_sustained_mean_m", "msl5_shift_sustained_median_m", "n_wells"]),

    # 31, 39.4%. The validation summary is keyed on all three of tier, test and
    # descriptor: one descriptor is tested several ways and one test is applied
    # to several descriptors, so any pair of them collides. The k = 6 / linkage
    # robustness table is keyed on the whole specification for the same reason.
    ("outputs/31_cluster_validation/31_validation_summary.csv",
     ("tier", "test", "descriptor"), ["statistic", "p_value"]),
    ("outputs/31_cluster_validation/31_method_robustness_ari.csv",
     ("distance", "linkage", "k"), ["n_wells", "ARI_vs_canonical"]),
    ("outputs/31_cluster_validation/31b_separation_vs_recoverability.csv",
     ("descriptor", "column"), ["eta2_separation", "ari_recoverability"]),

    # ── 2026-12-06 (T-19, J-54). Two files the citation index names as sources and this check
    # never loaded, so their rows read "key(s) no longer published" and were never compared:
    # 10f's synthetic-control table (report9's CEH36 robustness passage) and 03_19's per-well
    # full-record recession (report8 quotes CEH13's half-life). 03_19 is a per-well series, so
    # only the quoted column is registered (66 values), under the rule above. The third,
    # 03_11, is a long table and is in LONG_VALUE_TABLES below.
    ("outputs/10_clearfell_baci/10f_02_synthetic_control_results.csv", "Zone",
     ["Gap_scrape_m", "Gap_fell_m", "Step_m", "P_value", "P_value_hac"]),
    ("outputs/03_state_space_model/03_19_per_well_recession_full_record.csv", "Name_Original",
     ["t_half_months"]),
    ("outputs/31_cluster_validation/31_forest_borderline.csv",
     "well", ["signed_dist_m"]),

    # ── Added 2026-09-03 (W101 follow-on). Two of the fourteen remaining
    # unregistered directories, taken first on RISK rather than on how many of
    # their numbers appear in the corpus.
    #
    # Script 17's specific yield is the file the project rules single out: two
    # Approach B aggregations exist and are NOT interchangeable — the
    # cluster-level Sy_event_median here, and the median of per-well event
    # estimates in Script 18 — and Sy is the only quantity lambda consumes
    # absolutely. A document quoting the wrong aggregation is a scientific
    # error, not a stale value, and nothing was watching either file.
    # Keyed on (Cluster, Corrected): the table carries seven rows, five
    # uncorrected and two corrected, so keying on Cluster alone would collapse
    # two different estimates of the same cluster onto one key — the Script 37
    # (window, variant) trap again.
    ("outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv",
     ("Cluster", "Corrected"),
     ["Sy_assumed", "Sy_OLS_winter", "Sy_OLS_SE", "Sy_OLS_R2",
      "Sy_event_median", "Sy_event_Q25", "Sy_event_Q75",
      "Sy_rapid_median", "Sy_rapid_CI_lo", "Sy_rapid_CI_hi"]),

    # Script 38's transect. Only the coast-minus-inland difference is
    # registered; the five per-well level columns are a working series, not
    # quoted values, and registering them would propose noise.
    #
    # This row used to carry a limit: the number the documents actually quote
    # from Script 38 — the AR(1)-corrected trend of -28.16 mm/yr, one of the
    # three grounds of the far-field ruling (D-105) — was in 38_results.txt, a
    # TEXT file no value table can reach. Script 38 v1.6.0 now emits
    # 38_report_numbers.csv, which collect_values() picks up by glob without
    # needing a row here, so the trend is gated and this entry covers only the
    # difference series it always did.
    ("outputs/38_coastal_transect/38_transect.csv", "year",
     ["diff_coast_inland_m"]),

    ("outputs/37_driver_validation/37_scale_factors_by_window.csv",
     ("window", "variant"),
     ["s_coast", "s_coast_ci_lo", "s_coast_ci_hi",
      "s_cf", "s_cf_ci_lo", "s_cf_ci_hi",
      "s_bl", "s_bl_ci_lo", "s_bl_ci_hi",
      "c", "c_ci_lo", "c_ci_hi", "r_squared", "n"]),

    # ── Added 2026-09-02 (T13). THE HEADLINE ANALYSIS WAS IN NO VALUE TABLE.
    # Of the whole Script 10 clearfell family only 10e_01 was registered, so
    # the +113 mm step, its CI, its p-value and the four-zone contrasts were
    # watched by nothing. Three stale numbers were found by hand on 2026-09-02
    # — report12's Edge step +33 against a committed 30, report10's pooled step
    # +28 against 24.1, and six report9 four-zone values whose R2 and N matched
    # the committed run while every coefficient and p-value did not. A full
    # cite_check run would have caught none of them.
    ("outputs/10_clearfell_baci/10a_01_ancova_comparison_table.csv", ("Control", "Zone"),
     ["Clearfell_step_m", "Clearfell_CI_lo_m", "Clearfell_CI_hi_m", "Clearfell_p"]),
    ("outputs/10_clearfell_baci/10k_01_four_zone_results.csv", "zone",
     ["clearfell_step_m", "clearfell_ci_lo_m", "clearfell_ci_hi_m", "clearfell_p"]),
    ("outputs/10_clearfell_baci/10k_03_easting_sensitivity.csv", ("zone", "specification"),
     ["clearfell_step_m", "clearfell_p"]),
    ("outputs/10_clearfell_baci/10a_09_coastal_scale_factor.csv", ("control_tier", "zone"),
     ["s_coast", "s_coast_se", "coastal_differential_mm_yr", "p_vs_one", "p_vs_zero"]),  # 1.52.1 (T-233 B3)
    ("outputs/10_clearfell_baci/10a_10_coastal_fixed1_sensitivity.csv", ("control_tier", "zone"),
     ["clearfell_step_free_m", "clearfell_step_fixed1_m", "s_coast_fitted", "clearfell_step_fixed1_p"]),
    ("outputs/10_clearfell_baci/10f_01_ssm_residual_results.csv", "Well", ["Step_m"]),

    # ── Added 2026-08-31 by the coverage sweep described in the v1.12.0 note.
    # Seven tables, each carrying quantities watched nowhere else. The cluster
    # betas are deliberately EXCLUDED from every one of them: they are already
    # in HEADLINE_TABLES, and re-registering them here would check one number
    # five times and tell the reader nothing.

    # The scenario parameter block. This is the file W100 caught carrying a
    # value that could not reproduce its own formula — thinning_b2_mult stored
    # at sixteen significant figures where seventeen were needed — and it had
    # no watcher of any kind at the time. The multipliers and Sy are quoted in
    # three documents. beta_1/2/3 and h_disp are omitted: HEADLINE_TABLES and
    # the Sy tables already carry them.
    ("outputs/01_data_prep/pipeline_scenario_params.csv", "Cluster",
     ["clearfell_b2_mult", "thinning_b2_mult",
      "broadleaf_b2_summer", "broadleaf_b2_winter"]),

    # The water-balance partition. The betas in this table are copies; the
    # partition itself — recharge, ET draw, drainage, residual and the two
    # percentages — exists only here and is quoted in report9 and report10.
    ("outputs/16_water_balance/16_water_bal_table.csv", "Label",
     ["Recharge_m_month", "ET_draw_m_month", "Drainage_m_month",
      "Total_loss_m_month", "Residual_m_month", "Drainage_pct", "ET_pct",
      # 1.41.0 (D-334, T-213): Table 5 is Model B's since Script 16 1.14.0; its partition is quoted in report9
      "Recharge_B_m_month", "ET_draw_B_m_month", "Drainage_B_m_month", "Total_loss_B_m_month",
      "Residual_B_m_month", "Drainage_B_pct", "ET_B_pct", "LCSC_B_pct"]),

    # Per-well coefficient shifts across the clearfell. The SHIFTS are the
    # quantity — db1, db2, db3 — and they are quoted in report9; the before and
    # after levels are not, and registering them would triple the index for no
    # gain.
    ("outputs/10_clearfell_baci/10e_01_coefficient_shifts.csv", "Well",
     ["db1", "db2", "db3"]),

    # The driver footing table: peak, area-normalised and volumetric magnitudes
    # per driver, quoted in report9 and report13. Nothing else carries them.
    ("outputs/37b_driver_footing/37b_driver_footing.csv", "component",
     ["peak_mm", "area_mm_ha", "volume_m3", "sd16_crossings_worsen", "sd16_crossings_relieve",
      "sd15b_crossings_worsen", "sd15b_crossings_relieve"]),

    # ── Composite keys (the v1.12.0 change). Each of these has two rows per
    # label, so a single-column key silently collapsed them.
    ("outputs/03_state_space_model/03_14_centroid_window_sensitivity.csv",
     ("Cluster_Label", "basis"),
     ["R2", "LCSC_percent", "beta_3_pct_vs_full_record"]),
    ("outputs/26b_van_willegen_msl_projections/"
     "26b_msl5_ukcp18_projection_summary.csv",
     ("cluster_label", "scenario"),
     ["msl5_shift_sustained_m", "msl5_observed_window_mean_m",
      "msl5_perturbed_window_mean_m", "msl5_shift_mean_m"]),
    ("outputs/21_forestry_scenarios/21_forestry_04_baci_zone_means.csv",
     ("Zone", "Phase"),
     ["Mean_depth_m", "Median_depth_m", "SD_depth_m",
      "Min_depth_m", "Max_depth_m"]),
    # Script 09d's CEH36 scenario bars (T-84, 2026-09-26).
    ("outputs/09_scraping_intervention/09d_01_scenario_comparison.csv", "Scenario",
     ["Delta_storage_sustained_mm"]),
    ("outputs/09_scraping_intervention/09d_02_summer_scenario_comparison.csv", "Scenario",
     ["Delta_storage_sustained_summer_mm"]),
    # Script 09b's uphill propagation shifts, per well and per centroid (T-84, 2026-09-26).
    ("outputs/09_scraping_intervention/09b_01_individual_well_baci.csv", "well",
     ["baci_db3_pct", "baci_db3", "baci_db3_model_a"]),  # 1.52.1 (T-233 C1): WMC3's shift in units, both models (D-350)
    # 1.49.1 (J-48): the MS's "beta_1 frac positive" was bound to Script 32's n_sig_ar, which printed 1.000 by coincidence.
    ("outputs/03_state_space_model/03_05_bootstrap_ci.csv", "Cluster_Label", ["beta_1_frac_positive"]),
    ("outputs/09_scraping_intervention/09b_02_centroid_summaries.csv", "group",
     ["baci_db3_pct", "baci_db3_pct_model_a", "baci_db3", "baci_db3_se", "baci_db3_model_a"]),  # 1.49.1: units (D-350)
    # Script 26's vegetation-prediction summary: the Figure 48 caption quotes each
    # metric's Pearson r and the sample size (T-84, 2026-09-27).
    ("outputs/26_van_willegen_msl/26_ebf_prediction_summary.csv", "metric",
     ["n", "pearson_r", "r_ci_lo", "r_ci_hi"]),
    # Script 19's per-well scenario responses (T-84, 2026-09-27): report9 §4.13.2
    # quotes the C3 wells beneath the canopy.
    ("outputs/19_spatial_groundwater/19_scenario_perwell.csv", ("scenario", "season", "well"),
     ["dh_m", "we_mm"]),
    # --- T-91 (2026-09-28): tables the number sweep found quoted cell by cell
    ("outputs/25_coastal_gradient/25_12_window_sweep.csv", ("spec", "window_start", "window_end"),
     ["delta_0_mm_yr", "L_m", "c_mm_yr", "far_field_observed_mm_yr"]),
    ("outputs/25_coastal_gradient/25_15_covariate_specification_range.csv", ("spec", "covariate"),
     ["delta_0_mm_yr", "L_m", "c_mm_yr"]),
    ("outputs/25_coastal_gradient/25_10_record_length_composition.csv", "cluster_label",
     ["n_years_min", "n_years_median", "n_years_max", "mean_slope_long_mm_yr", "mean_slope_short_mm_yr",
      "composition_gap_mm_yr"]),  # 1.49.1: the MS quotes C2's composition gap (J-48)
    ("outputs/26_van_willegen_msl/26_ewi_msl5_comparison.csv", "well",
     ["EWI_m_bg", "MSL5_obs_m_bg", "MSL5_pred_m_bg", "residual_mm"]),
    ("outputs/22_residual_lag_analysis/22_05_ssm_residual_autocorrelation.csv", "Well",
     ["ar1_phi", "durbin_watson", "p_beta_2_ols", "p_beta_2_hac",
      "p_beta_3_ols", "p_beta_3_hac"]),   # 1.46.0: Script 22 1.7.0's one flip is a beta_3 (CEH20)
    ("outputs/22_model_b_fits.csv", "Well", ["alpha", "ar1_phi", "R2"]),
    ("outputs/23_ridge_lag_fits.csv", "Well", ["alpha", "beta_10", "beta_11", "peak_lag", "peak_r", "phi_resid"]),
    ("outputs/06_pear_membership_audit_sitewide.csv", "Well_Normalised",
     ["Best_r", "Delta", "r_C1", "r_C2", "r_C3", "r_C4"]),   # 2026-11-28 (D-348): r_C5 gone, four clusters
    ("outputs/03_master_data.csv", "Name_Original",
     ["beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage", "Model_R2"]),
    ("outputs/14_climate_projections/14_annual_extremes.csv", ("Cluster", "HydroYear", "Season"), ["Value_m"]),
    ("outputs/29_within_c3_variance/29_headline_models.csv", "metric",
     ["full_R2", "full_adj_R2", "strongest_unique_delta_R2"]),
    ("outputs/10_clearfell_baci/10n_04_pretrend.csv", ("Contrast", "Test"), ["slope_m_yr", "p_hac"]),
    # --- registration pass (2026-10-10, emit-first report9, spec NRG_spec_emit_first_report9_2026-10-09): cells
    #     report9 quotes in prose or tables that no value table covered; columns only, never a column already registered
    ('outputs/02_clustering/02_09_cluster_amplitude_summary.csv', 'cluster_name',
     ['median_p90_p10_post2018', 'median_p90_p10_pre2018', 'n_wells']),
    ('outputs/03_state_space_model/03_13_centroid_composition_sensitivity.csv', ('Cluster', 'basis'),
     ['beta_3_pct_delta_vs_published']),
    ('outputs/03_state_space_model/03_15_per_well_window_sensitivity.csv', ('Name_Original', 'basis'),
     ['pvalue_beta_2']),
    ('outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv', 'Cluster_Label',
     ['n', 'pvalue_beta_3', 'pvalue_alpha']),   # 1.51.0: Model B intercept p, MS S.3 (J-49, card ms-c1)
    ('outputs/03_state_space_model/03_14_centroid_window_sensitivity.csv', ('Cluster_Label', 'basis'),
     ['beta_1_recharge', 'beta_2_atmospheric_draw', 'beta_3_drainage', 'n', 'pvalue_beta_2', 'pvalue_beta_3', 'window_months']),
    ('outputs/07_spatial_coefficients/07_coeff_05_cluster_ranges.csv', 'Cluster_ID',
     ['beta_1_recharge_max', 'beta_1_recharge_min', 'beta_2_atmospheric_draw_max', 'beta_2_atmospheric_draw_min', 'beta_3_drainage_max', 'beta_3_drainage_min', 'n']),
    ('outputs/16_water_balance/16_water_bal_rec_table.csv', 'Label',
     ['Datum_max_m', 'Datum_min_m', 'SSM_drain_frac_max_datum', 'SSM_drain_frac_min_datum']),
    ('outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv', ('Cluster', 'Corrected'),
     ['Sy_OLS_n', 'Sy_event_median_unclipped', 'Sy_event_n', 'Sy_event_pct_censored', 'Sy_rapid_n']),
    ('outputs/17_wtf_specific_yield/17_wtf_06_interception_sweep.csv', ('cluster', 'F'),
     ['open_dune_max', 'open_dune_min']),
    ('outputs/18_wtf_spatial/18_wtf_01_well_sy_estimates.csv', 'Well',
     ['Sy_median']),
    ('outputs/10_clearfell_baci/10h_03_ancova_full_coefficients.csv', ('Variant', 'Control', 'Coefficient'),
     ['p']),
    ('outputs/10_clearfell_baci/10a_01_ancova_comparison_table.csv', ('Control', 'Zone'),
     ['Scraping_p']),
    ('outputs/25_coastal_gradient/25_04_baci_corroboration.csv', ('control_tier', 'impact_zone'),
     ['baci_absorbs_mm_yr', 'baci_absorbs_se_mm_yr', 'baci_coef_p']),
    ('outputs/10_clearfell_baci/10d_02_summer_minima_shifts.csv', ('Well', 'Tier', 'Control'),
     ['N_post', 'N_pre']),
    ('outputs/10_clearfell_baci/10d_03_mixed_model_results.csv', ('Control', 'Tier'),
     ['Clearfell_SE_m', 'Clearfell_coef_m', 'Clearfell_p', 'N']),
    ('outputs/50d_two_stores/50_24_clearance_step_by_well.csv', 'well',
     ['dist_clearance_m']),
    ('outputs/26_van_willegen_msl/26_msl_5yr_per_well.csv', ('well', 'window_end_year'),
     ['MSL5_m_bg']),
    ('outputs/10_clearfell_baci/10e_01_coefficient_shifts.csv', 'Well',
     ['b1_after', 'b3_after', 'b3_before']),
    ('outputs/01_locations.csv', 'Name',
     ['dist_clearfell_m']),
    ('outputs/11b_spatial_thresholds/11b_03_pflood_per_well.csv', 'well',
     ['lambda']),
    ('outputs/11b_spatial_thresholds/11b_06_pflood_cluster_summary.csv', 'Cluster_Label',
     ['n']),
    ('outputs/14_climate_projections/14_summer_trend_stats.csv', 'Cluster',
     ['Slope_m_per_yr_robust', 'p_value_robust', 'robust_start']),   # 1.47.0: Paper C §4.1/§5.5 quote the refit year (2011)
    ('outputs/14_climate_projections/14_winter_trend_stats.csv', 'Cluster',
     ['p_value_robust', 'Slope_m_per_yr_robust']),   # 1.50.0: report9 SS4.8.1 quotes C3f's from-2011 winter slope (J-16 D3)
    ('outputs/26_van_willegen_msl/26_curreli_min_cluster_threshold_summary.csv', ('window_years', 'cluster_label'),
     ['n_wells_current', 'n_windows']),
    ('outputs/26_van_willegen_msl/26_msl_5yr_per_cluster.csv', ('cluster_label', 'window_end_year'),
     ['n_wells', 'MSL5_m_bg_std']),          # 1.34.1: the within-cluster spread report9 SS4.8.3 quotes per cluster
    ('outputs/26_van_willegen_msl/26_ebf_prediction_summary.csv', 'metric',
     ['rmse_ci_hi', 'rmse_ci_lo', 'rmse_ebf']),
    ('outputs/26_van_willegen_msl/26_ebf_band_summary.csv', 'band',
     ['n_wells_EWI', 'n_wells_MSL5']),
    ('outputs/26_van_willegen_msl/26_index_precision_by_cluster.csv', ('network_scope', 'cluster_label'),
     ['ewi_se_mm_beta3_median', 'rho_ar1_expected_mean', 'rho_ar1_expected_model_a_mean']),
    ('outputs/01b_water_table/01b_02_loo_per_well.csv', ('state', 'well'),
     ['error_m']),
    ('outputs/01b_water_table/01b_09_coastal_wells.csv', 'well',
     ['range_m']),
    ('outputs/25_coastal_gradient/25_03_cluster_partition.csv', 'cluster_label',
     ['coastal_gradient_loo_max_pct_of_basis', 'coastal_gradient_loo_min_pct_of_basis', 'coastal_gradient_pct_of_basis', 'mean_dist_coast_m', 'n_wells', 'n_wells_within_reach']),
    ('outputs/25_coastal_gradient/25_02_per_well_summer_min_slopes.csv', 'well',    # J-32: Paper C SI S1.5 (NW9 out-of-sample test)
     ['slope_m_yr', 'slope_se', 'slope_p', 'r2', 'n_years', 'dist_coast_m']),
    # 1.47.0 (D-343): Paper C SI S1.8 quotes the eighteen- and ten-year rolling-window extremes of L_cg and delta_0
    ('outputs/25_coastal_gradient/25_13_rolling_window.csv', ('spec', 'window_years', 'window_start'),
     ['delta_0_mm_yr', 'L_m']),
    ('outputs/25_coastal_gradient/25_01_panel_fit_parameters.csv', ('source', 'model'),
     ['c_se']),
    ('outputs/37b_driver_footing/37b_driver_footing.csv', 'component',
     ['equivalent_depth_site_mean_mm', 'pct_of_coast']),
    ('outputs/19_spatial_groundwater/19_scenario_perwell_model_a.csv', ('well', 'scenario', 'season', 'response'),
     ['dh_m']),
    ('outputs/19_spatial_groundwater/19_scenario_summary_model_a.csv', ('scenario', 'season', 'response', 'cluster'),
     ['dh_mean_m']),
    ('outputs/43_ranwell/43_03_registration_diagnostic.csv', 'n_sites',
     ['datum_offset_mad_m']),
    ('outputs/44_ranwell_hindcast/44_05_level_change.csv', ('row', 'site_no'),
     ['dist_eroding_hwm_m', 'sigma_loo_m']),
    # --- numbers pass 2026-11-29 (working/updates/numbers_2026-11-29): columns the wave-1 reading pass bound in the
    #     corpus that no value table held. Columns only; a second key column where the decisions name the label.
    ('outputs/10_clearfell_baci/10e_01_coefficient_shifts.csv', 'Well',
     ['b1_before', 'b1_after', 'b2_before', 'b2_after', 'b3_before', 'b3_after', 'N_before', 'N_after']),
    ('outputs/10_clearfell_baci/10a_01_ancova_comparison_table.csv', ('Control', 'Zone'),
     ['Clearfell_se_hac_m', 'Clearfell_CI_lo_hac_m', 'Clearfell_CI_hi_hac_m', 'Clearfell_p_hac', 'Scraping_step_m',
      'Scraping_p', 'Scraping_p_hac', 'R2', 'N', 'Oct2023_step_m', 'Oct2023_p']),
    ('outputs/09_scraping_intervention/09c_09_summer_minima_baci_table.csv', ('Well', 'Test'),
     ['Paired_shift_mm', 'Paired_p', 'N_pre', 'N_post', 'Climate_shift_mm', 'Climate_p']),
    ('outputs/07_spatial_coefficients/07_coeff_05_cluster_ranges.csv', 'Cluster',
     ['n', 'beta_1_recharge_min', 'beta_1_recharge_max', 'beta_2_atmospheric_draw_min', 'beta_2_atmospheric_draw_max',
      'beta_3_drainage_min', 'beta_3_drainage_max']),
    ('outputs/51_cluster_gap_fill/51_04_gapfill_scores.csv', ('window', 'rule', 'twins'),
     ['n_targets', 'n_scored', 'msl_abs_err_median', 'msl_ci_lo', 'msl_ci_hi', 'msl_bias_median', 'rmse_median']),
    ('outputs/25_coastal_gradient/25_04_baci_corroboration.csv', ('control_tier', 'impact_zone'),
     ['baci_coef', 'baci_coef_se', 'baci_coef_p', 'baci_absorbs_mm_yr', 'baci_absorbs_se_mm_yr']),
    ('outputs/08_model_benchmarking/08_cluster_nse_medians.csv', 'Cluster', ['n']),
    ('outputs/15_depth_dependent_pet/15_03_benchmark_table.csv', 'Cluster', ['SSM_Iterative_NSE', 'DDP_Iterative_NSE']),
    ('outputs/09_scraping_intervention/09_scrape_04b_beta3_era_summary.csv', ('Well', 'Era'), ['beta_3', 'p_value']),
    ('outputs/02_clustering/02_13_cluster_mean_levels.csv', 'Cluster_Label', ['n_wells', 'mean_level_m']),
    ('outputs/16_water_balance/16_water_bal_rec_table.csv', 'Label', ['DDP_drain_frac', 'DDP_ET_frac']),
    ('outputs/30_c4_drainage_identifiability/30_c4_centroid_sensitivity.csv', 'basis', ['n_members']),
    ('outputs/01_locations.csv', 'Name', ['ground_elev_m']),
    ('outputs/25_coastal_gradient/25_03_cluster_partition.csv', 'cluster_label', ['observed_balanced_annual_mean_mm_yr']),
    # T-49 registration pass (2026-12-08; Martin 2026-12-08 "starts ... T49"): Paper 1, its SI, the Methods
    # Supplement and the Supplementary Material. Proposals: scratch/t49/proposals/*.json (four batches by
    # owning script); every key checked unique. Changelog 2026-12-08p.
    # Paper1 §4.5, Methods Supplement S.18b.3.4, Methods Supplement Site-specific choices
    ('outputs/03_state_space_model/03_02_cluster_summary_table.csv', 'Cluster',
     ['n_wells', 'beta_1_recharge', 'beta_1_boot_lo', 'beta_1_boot_hi', 'pvalue_beta_1', 'beta_2_atmospheric_draw', 'pvalue_beta_2', 'beta_3_drainage', 'pvalue_beta_3', 'R2', 'LCSC_percent', 'LCSC_boot_lo', 'LCSC_boot_hi', 'post2018_amp_lo_m', 'post2018_amp_hi_m', 'alpha', 'pvalue_alpha', 'implied_datum_m']),
    # Methods Supplement Limitations and known caveats
    ('outputs/03_state_space_model/03_08_datum_sensitivity.csv', ('ref_depth', 'Cluster'),
     ['beta_1_recharge', 'beta_2_atmospheric_draw', 'beta_3_drainage', 'pvalue_beta_1', 'pvalue_beta_2', 'pvalue_beta_3', 'R2', 'AIC']),
    # Methods Supplement Limitations and known caveats
    ('outputs/02_clustering/02_05_bootstrap_stability_per_well.csv', ('well', 'k'),
     ['stability']),
    # Newborough_Methods_Supplement (PEAR audit: spies ceh10, nw13, wmc4)
    ('outputs/05_pear_membership_audit.csv', 'Well_Normalised',
     ['Assigned_r', 'Best_Match_r', 'Delta_Assigned_vs_NextBest']),
    # Newborough_Methods_Supplement (headline ancova / Oct-Mar winter rise +128 mm, p = 0.048)
    ('outputs/10_clearfell_baci/10_16_seasonal_step_table.csv', ('Window', 'Specification'),
     ['Step_mm', 'CI_lo_mm', 'CI_hi_mm', 'p']),
    # Newborough_Methods_Supplement (robustness variants a, b, c: +78 [-16,+172] 0.104; +94 [-24
    ('outputs/10_clearfell_baci/10_17_robustness_table.csv', 'Method',
     ['Impact_mm', 'Impact_CI_lo_mm', 'Impact_CI_hi_mm', 'Impact_p', 'Edge_mm', 'Edge_p']),
    # Supplementary_Material S7.2 (Table S7.2)
    ('outputs/26_van_willegen_msl/26_table_s7_2_vw_datum_offsets.csv', 'Quadrat',
     ['n', 'Datum offset (mm)', 'Residual MAD (mm)']),
    # Supplementary_Material S7.3 (Table S7.3, windows 2010 = 2007-10 and 2025 = 2022-25)
    ('outputs/26_van_willegen_msl/26_curreli_min_quadrat_bands.csv', ('quadrat', 'window_end_year'),
     ['MINw_quadrat_m', 'MINw_piezometer_m_bg', 'datum_offset_m']),
    # Supplementary_Material S7.1 (Table S7.1 beta_3 and EWI columns)
    ('outputs/26_van_willegen_msl/26_equilibrium_wetness_index_per_well.csv', 'well',
     ['beta_3_drainage', 'EWI_m_bg']),
    # Supplementary_Material S7.1 (Table S7.1 SE (mm) column)
    ('outputs/26_van_willegen_msl/26_metric_diagnostics_per_well.csv', 'well',
     ['ewi_se_mm_beta3', 'ewi_se_mm_full', 'beta_3_B']),
    # Paper1 §4.11
    ('outputs/26d_spring_summer_gap/26d_group_summary.csv', 'group',
     ['n_wells', 'spring_median_mm_yr', 'summer_min_median_mm_yr', 'gap_median_mm_yr', 'gap_theil_sen_median_mm_yr', 'n_gap_widening', 'n_spring_falling', 'n_summer_min_falling']),
    # Paper1 §4.11
    ('outputs/26d_spring_summer_gap/26d_robustness.csv', ('group', 'key'),
     ['n_wells', 'spring_median_mm_yr', 'summer_min_median_mm_yr', 'gap_median_mm_yr', 'n_gap_widening', 'n_spring_falling', 'n_summer_min_falling']),
    # Paper1 §5.5
    ('outputs/40_shoreline_retreat/40_09_storm_winters.csv', 'winter',
     ['gale_days_onshore', 'severe_gale_days_onshore', 'event_days', 'max_surge_m', 'max_hs_m', 'gale_days_above_hw_threshold', 'days_hs_above_threshold', 'gale_days_hs_above_threshold']),
    # Methods Supplement Methodology (Script 41), Methods Supplement Limitations and known cavea
    ('outputs/41_canopy_cover/41_03_registration.csv', 'frame',
     ['gsd_m', 'n_control_points', 'residual_median_m', 'residual_p95_m']),
    # Supplementary Material S2.2.2
    ('outputs/30_c4_constrained_fit/30_c4_constrained_perwell.csv', 'well',
     ['Sy', 'b1_uncon', 'b2_uncon', 'b3_uncon', 'b1_anchor', 'b2_anchor', 'b3_anchor']),
]


def _key_label(row, kcol) -> str:
    """The vocabulary a report line uses to name one cell of a value table.

    `kcol` is a column name, or a tuple of them for a table whose rows are
    identified by a pair. Joined with " / " so the report reads
    "C4 (Main Forest) / comparison_window · R2".
    """
    if isinstance(kcol, (tuple, list)):
        return " / ".join(str(row[c]) for c in kcol)
    return str(row[kcol])


def _key_columns(kcol) -> list:
    return list(kcol) if isinstance(kcol, (tuple, list)) else [kcol]

# Claims register. rule is evaluated against the named CSV.
#   argmin:<col>  / argmax:<col>  -> `expect` must be the value of `key_col`
#   band:<col>:<lo>:<hi>  -> the selected row's value lies in [lo, hi] (typed bounds)
#   outside:<col>:<lo_col>:<hi_col> / inside:<col>:<lo_col>:<hi_col>
#                         -> the selected row's value lies outside / inside the range its own
#                            lo_col and hi_col give (bounds are pipeline values; either order)
#   cmp:<col>:<gt|lt>:<expect2>
#                         -> the selected row's value is greater / less than the value in the
#                            row whose key_col is expect2 (same column, same CSV)
# Extend this rather than restating a claim in prose.
CLAIMS_REGISTER = "tools/claims_register.csv"

# Exact citation index, built by tools/build_citation_index.py. Each row says
# "key K is quoted in document D as the literal string S". When the index has a
# row, the check is EXACT — no proximity guessing, no near-miss heuristic. The
# heuristic scan is then only for values the index does not yet cover.
CITATION_INDEX = "tools/citation_index.csv"

# Adjudicated false positives.
#
# The index locates a citation by its VALUE plus a slice of surrounding
# characters. Inside a wide table that is not enough: "1.83" in the Methods
# Supplement is a Durbin-Watson statistic, not a beta-2, and the neighbouring
# characters in a run of table cells look like any other run of table cells. On
# 2026-08-26 every value this check reported against the Methods Supplement, the
# Supplementary Material and report9 turned out to be one of these — a table
# cell, a confidence-interval bound, or a different quantity that happens to
# round the same way.
#
# The cost of not recording that is that the same eleven have to be
# re-adjudicated, by hand, on every run — and the reader learns to skim a
# gating check, which is worse than the check not existing.
#
# A row here is a claim that EVERY occurrence of that string in that document
# has been looked at and none of them is the citation. Not "the located one
# looked wrong": all of them. `what_it_actually_is` must say what the number
# really is, so the judgement can be re-examined rather than taken on trust.
#
# Remove a row when the document changes: a rewrite can put a real citation of
# that value into a document that previously only had coincidences.
CITATION_FALSE_POSITIVES = "tools/citation_false_positives.csv"


def load_false_positives() -> dict:
    """{(key, document, quoted): what_it_actually_is}"""
    path = REPO / CITATION_FALSE_POSITIVES
    if not path.exists():
        return {}
    import csv as _csv
    out = {}
    with path.open(encoding="utf-8") as fh:
        for row in _csv.DictReader(fh):
            out[(row["key"].strip(), row["document"].strip(),
                 row["quoted"].strip())] = row.get("what_it_actually_is", "").strip()
    return out


_FALSE_POSITIVES = load_false_positives()

# Archived output trees produced by no live script — their values are history,
# not current publications, so they must not drive a staleness verdict.
EXCLUDE_OUTPUT_DIRS = ("30_c4_constrained_fit",)

# A rendering is searchable only if it carries enough significant digits to be
# distinctive. "0.02" matches thousands of unrelated places; "0.0183" does not.
MIN_SIG_DIGITS = 3

# Significant digits alone are not enough. In documents dense with per-well
# tables almost any 3-digit value collides with SOMETHING: the first triage run
# reported 14 hits above a 1% gap and all 14 were coincidences — a BACI spring
# shift "matched" the upper end of a cluster's beta_3 range, a p-value "matched"
# a seasonal amplitude in metres. A near miss is evidence only when it sits near
# a token identifying the quantity. Anchors are derived from the key.
ANCHOR_WINDOW = 400          # characters either side of the candidate number
_STOPWORDS = {
    "mean", "median", "shift", "after", "before", "step", "pct", "percent",
    "delta", "diff", "value", "total", "count", "min", "max", "range", "sum",
    "headline", "resid", "residual", "impact", "control", "ctrl", "model",
    "spring", "summer", "winter", "annual", "monthly", "per", "well", "wells",
    "cluster", "vs", "and", "the", "for", "with", "from", "test", "fit",
    "depth", "minimum", "maximum", "coeff", "intercept", "slope", "weight",
    # cluster-label words: they appear on every row of every per-well table
    "forest", "dune", "lake", "edge", "coastal", "residual", "western", "main",
    "warren", "reference", "extended", "calibration",
}


# Some keys need a PHRASE, not a token. The manifest counts are the case: they
# are small integers, and "49" sits near the word "steps" both when a document
# states the step COUNT and when it names step 49. A single-token anchor cannot
# tell those apart and floods the triage list with step indices. Where a key
# appears here, anchored() requires one of these phrases in the window instead
# of any derived token, and the phrase is matched with the number's own position
# so "50 steps" counts and "step 50" does not.
ANCHOR_PHRASES: dict[str, tuple[str, ...]] = {
    "pipeline_steps_registered": (
        "registered steps", "registered pipeline steps", "steps across",
        "steps in order", "-step", "step reproducible", "all {n} steps",
        "same {n} steps", "scripts ({n} steps", "total registered steps",
    ),
    "pipeline_phases_total": (
        "across {n} phases", "{n} phases", "phases 1-{n}", "phases 1--{n}",
    ),
    # These two need the NUMBER in the phrase. "analytical" and "default pass"
    # both sit beside step indices — "steps 36-41/50, all analytical-default" —
    # and a phrase that does not pin the number matches those too.
    "pipeline_steps_analytical": (
        "{n} analytical", "analytical top-level: {n}", "tier: {n}",
    ),
    "pipeline_steps_default": (
        "{n} in a default", "{n} run in a default", "execution: {n}",
        "default-exec {n}",
    ),
    "pipeline_steps_display": ("{n} display/utility",),
    "pipeline_steps_diagnostic": ("{n} diagnostic",),
    "pipeline_steps_optin": ("{n} opt-in", "{n} only under", "{n} only behind"),
}

PHRASE_WINDOW = 60           # characters either side, for phrase anchors


def phrase_anchored(text: str, needle: str, phrases) -> bool:
    """True if `needle` occurs with one of `phrases` close by.

    Deliberately tighter than anchored(): the window is a phrase's worth of
    characters, not a paragraph's, because the whole point is to separate a
    count from an index that sits near the same vocabulary.
    """
    low = text.lower()
    want = [ph.replace("{n}", needle).lower() for ph in phrases]
    for start, end in number_spans(text, needle):
        window = low[max(0, start - PHRASE_WINDOW): end + PHRASE_WINDOW]
        if any(w in window for w in want):
            return True
    return False


# A key often names BOTH a subject and a quantity — CoeffShift_CEH2_b1_before is
# well CEH2 and coefficient β₁. The subject alone is a weak anchor: report10 says
# "β₂ = 2.628 at NW10 is below CEH2 (β₂ = 2.891)", and a scan anchored on "CEH2"
# alone reads that 2.628 as a stale rendering of CEH2's β₁. Requiring a quantity
# marker too rejects it, because the quantity in that sentence is β₂.
#
# The coefficient shorthands never appear in prose in the form the CSV keys use,
# so the key's own token cannot do the work; this is the translation.
_QUANTITY_FORMS = {
    "b1": ["β₁", "beta_1", "beta 1", "recharge sensitivity"],
    "b2": ["β₂", "beta_2", "beta 2", "atmospheric draw"],
    "b3": ["β₃", "beta_3", "beta 3", "drainage coefficient", "drainage decay"],
    "r2": ["r²", "r2"],
    "sy": ["specific yield", "sy"],
    "nse": ["nse", "nash"],
    "se": ["standard error", "se"],
    "p": ["p ="],
}


def anchor_groups(key: str) -> tuple[list[str], list[str]]:
    """(subject anchors, quantity anchors) from a report-numbers key.

    Subjects are well and cluster ids — what the number is ABOUT. Quantities are
    the topic words and the coefficient shorthands — what the number IS. A key
    carrying both must match both, because a sentence naming the subject while
    reporting a different quantity is the commonest false positive in the sweep.
    """
    subj, quant = [], []
    for t in re.split(r"[_\W]+", key):
        if not t or t.lower() in _STOPWORDS:
            continue
        low = t.lower()
        if re.fullmatch(r"(?i)(ceh|nw|wmc|lis|fe|d|t)\d+[a-z]?", t):
            subj.append(t)                      # well id
        elif re.fullmatch(r"(?i)c[1-5]", t):
            subj.append(t)                      # cluster id
        elif low in _QUANTITY_FORMS:
            quant.extend(_QUANTITY_FORMS[low])
        elif t.isupper() and len(t) >= 3:
            quant.append(t)                     # acronym: BACI, ANCOVA, MSL...
        elif len(t) >= 5 and not t.isdigit():
            quant.append(t)                     # topic word
    return subj, quant


def anchors(key: str) -> list[str]:
    """Flat anchor list — kept for callers that do not need the split."""
    subj, quant = anchor_groups(key)
    return subj + quant


def anchored(text: str, needle: str, keys: list[str],
             key: str | None = None, strict: bool = False) -> bool:
    """True if `needle` occurs anywhere within ANCHOR_WINDOW of an anchor.

    A key listed in ANCHOR_PHRASES bypasses the token test entirely and must
    satisfy the tighter phrase test instead.

    `strict` demands a SUBJECT anchor and a QUANTITY anchor, not just either.
    The burden of proof scales with how speculative the claim is: finding the
    exact committed value near the well id is strong evidence the document is
    citing that number, so the exact-hit scan stays permissive. A NEAR MISS is
    weak evidence — it says "a different number sits near this well id" — and
    applied permissively it reports every other coefficient in the sentence.
    Demanding the quantity there costs nothing real and removes the commonest
    false positive in the triage list.
    """
    if key and key in ANCHOR_PHRASES:
        return phrase_anchored(text, needle, ANCHOR_PHRASES[key])
    if not keys:
        return True
    low = text.lower()
    subj, quant = anchor_groups(key) if key else ([], [])
    # When the key names both a subject and a quantity, demand both. When it
    # names only one, fall back to the flat any-match — tightening a key that
    # has nothing to tighten with only loses sensitivity.
    if strict and subj and quant:
        lowsubj = [k.lower() for k in subj]
        lowquant = [k.lower() for k in quant]
        for start, _end in number_spans(text, needle):
            window = low[max(0, start - ANCHOR_WINDOW): start + ANCHOR_WINDOW]
            if any(k in window for k in lowsubj) and any(k in window for k in lowquant):
                return True
        return False
    lowkeys = [k.lower() for k in keys]
    for start, _end in number_spans(text, needle):
        window = low[max(0, start - ANCHOR_WINDOW): start + ANCHOR_WINDOW]
        if any(k in window for k in lowkeys):
            return True
    return False


def _sig_digits(s: str) -> int:
    return len(re.sub(r"[^1-9]", "", s.lstrip("-0.").replace(".", "")) or "") + \
        len(re.findall(r"(?<=[1-9])0", s.replace(".", "")))


# Keys whose values are short whole numbers and would fail the significant-digit
# test, but which carry strong anchors ("pipeline", "steps", "phases") so a
# two-digit match near one of them is a citation rather than a coincidence. The
# manifest counts are the whole of this exception: they are the most-repeated
# numbers in the corpus and the general rule was hiding every one of them.
SHORT_VALUE_KEY_PREFIXES = ("pipeline_",)


def searchable(s: str, key: str | None = None) -> bool:
    digits = re.sub(r"[^0-9]", "", s).lstrip("0")
    if len(digits) >= MIN_SIG_DIGITS:
        return True
    if key and key.startswith(SHORT_VALUE_KEY_PREFIXES) and len(digits) >= 2:
        return True
    return False


# ---------------------------------------------------------------------------
# What counts as the corpus quoting a number
# ---------------------------------------------------------------------------
# `s in text` is a substring test, not a citation test, and a document is full
# of substrings that merely look like values. Three families account for
# nearly all of them:
#
#   EMBEDDED    the digits sit inside a longer number. 0.135 inside the frame
#               height 10.135cm; 1.29 inside 11.298cm; 1.76 inside the summer
#               minimum -1.766 m; 30 inside "R2 <= 0.30"; 3.30 inside 13.30.
#   GEOMETRY    the number is a page-layout dimension, not a measurement:
#               width="15.45cm", height="10.956cm". strip_markup() removes HTML
#               attributes but not the pandoc `{width=... height=...}` blocks
#               the mirrors are full of.
#   CROSS-REF   the number names a document part, not a quantity: "Figure 30",
#               "Figure 65", "Table 9".
#
# A phantom is not merely noise. It corrupts the verdict in BOTH directions: a
# phantom exact hit reports a value as "cited and current" when no document
# quotes it - masking a real omission - and a phantom near miss puts a healthy
# value on the triage list. Measured on the 2026-08-20 tree: 13 of 55 triage
# rows and 26 exact "cited and current" verdicts were substring artefacts, and
# 10 of the 59 locatable citation-index rows were being checked at a string
# that is not the citation.
#
# On signs: this corpus writes the Unicode minus U+2212 while render() emits an
# ASCII hyphen, and beta_2 is STORED positive but QUOTED negative (the design
# matrix negates PET). Sign agreement is therefore deliberately NOT required -
# a leading +, - or U+2212 is treated as a sign, so it neither breaks the
# numeric boundary nor has to match. What the boundary rule cares about is
# digits, not signs.

# Context immediately before the number that means it is not a citation.
_FRAME_ATTR = re.compile(r"(?i)(?:width|height)\s*[=:]\s*[\"']?$")
_XREF_LABEL = re.compile(
    r"(?i)\b(?:figure|fig|table|section|chapter|appendix|equation|eq|panel|"
    r"plate)s?\.?\s*$")
# Context immediately after: a typesetting unit glued to the digits. Units this
# project actually publishes in (m, mm, %, days) are never glued this way.
_TYPESET_UNIT = re.compile(r"(?i)^(?:cm|px|pt|em|ex)\b")

_CONTEXT_LOOKBEHIND = 40         # characters of preceding text the rules see


def _is_whole_number(text: str, start: int, end: int) -> bool:
    """True if text[start:end] is a complete number, not part of a longer one.

    Rejects a neighbouring digit on either side, a decimal point or thousands
    comma that itself has a digit beyond it (so "30" inside "0.30" and "234"
    inside "1,234" both fail), and a preceding ASCII letter, which is how a
    number glues to an identifier: "30" inside "CEH30", "3" inside "WMC3".
    """
    prev = text[start - 1] if start else ""
    nxt = text[end] if end < len(text) else ""
    if prev.isdigit() or nxt.isdigit():
        return False
    if prev in ".," and start >= 2 and text[start - 2].isdigit():
        return False
    if nxt in ".," and end + 1 < len(text) and text[end + 1].isdigit():
        return False
    if "a" <= prev.lower() <= "z":
        return False
    return True


def _citable_context(text: str, start: int, end: int) -> bool:
    """True unless the surrounding text says this number is not a quantity."""
    before = text[max(0, start - _CONTEXT_LOOKBEHIND):start]
    if _FRAME_ATTR.search(before) or _XREF_LABEL.search(before):
        return False
    if _TYPESET_UNIT.match(text[end:end + 6]):
        return False
    return True


# THE MINUS SIGN. render() writes an ASCII hyphen; the corpus writes U+2212.
# `re.escape("-31.3")` therefore matched NOTHING, in any document, for any
# negative value — and 529 of the committed values are negative. Measured on
# 2026-08-23: 40 matched, and 69 more appeared the moment the glyph was
# normalised, among them trend_summer_balance, the ANCOVA clearfell steps and
# the summer-minimum depths. That is why report8 and report9 could disagree
# about δ₀ = 31.3 versus 29.0 with the gate green.
#
# The substitution is character-for-character, so match offsets stay valid and
# _is_whole_number and _citable_context still see the same positions.
_MINUS_CLASS = "[-\u2212\u2013\u2010\u2011\u2012\u2014]"


def _minus_tolerant(needle: str) -> str:
    # Most needles have no sign at all, and a character class per character is
    # measurably slower than a literal across 1,700 values x 30 documents — the
    # citations pass went from comfortable to over the bridge's timeout. Only
    # pay for the class when there is a minus to be tolerant about.
    if "-" not in needle:
        return re.escape(needle)
    return "".join(_MINUS_CLASS if ch == "-" else re.escape(ch) for ch in needle)


def number_spans(text: str, needle: str):
    """Yield (start, end) for each occurrence of `needle` that is a whole
    number in a context where a number can be a citation."""
    for m in re.finditer(_minus_tolerant(needle), text):
        if _is_whole_number(text, m.start(), m.end()) and \
                _citable_context(text, m.start(), m.end()):
            yield m.start(), m.end()


def quotes(text: str, needle: str) -> bool:
    """True if the document quotes `needle` as a number. Use this, never
    `needle in text`."""
    return next(number_spans(text, needle), None) is not None


# Context relocation. build_citation_index.py stores CTX characters either side
# of each indexed citation, whitespace-normalised, precisely so the row can be
# re-found when a document has several renderings of the same string - and
# until now nothing read them except the DRIFTED printout. Scoring the stored
# slices against each candidate occurrence points the check at the citation the
# row is actually about.
_CONTEXT_SCAN = 120              # characters of document context compared


def _norm_ctx(s: str) -> str:
    """Normalise a context slice. Whitespace collapses (matching
    build_citation_index.norm) and backslashes are dropped: the mirrors gained
    pandoc escaping (`h\\_min`) after parts of the index were built, and the
    escape is not part of the text the citation sits in."""
    return " ".join(s.replace("\\", "").split()).lower()


def _common_tail(a: str, b: str) -> int:
    n = 0
    while n < min(len(a), len(b)) and a[-1 - n] == b[-1 - n]:
        n += 1
    return n


def _common_head(a: str, b: str) -> int:
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


def _context_score(text: str, span: tuple[int, int], before: str,
                   after: str) -> int:
    """Characters of agreement between the stored context slices and the text
    actually surrounding `span`. Zero means the string is present but nowhere
    near where the index row recorded it."""
    s, e = span
    return (_common_tail(_norm_ctx(text[max(0, s - _CONTEXT_SCAN):s]),
                         _norm_ctx(before))
            + _common_head(_norm_ctx(text[e:e + _CONTEXT_SCAN]),
                           _norm_ctx(after)))


def locate(text: str, quoted: str, before: str = "",
           after: str = "") -> tuple[int, int] | None:
    """Span of the occurrence of `quoted` an index row points at, or None.

    With no stored context this is simply the first citable occurrence. With
    context it is the occurrence whose surroundings agree with the stored
    slices best. A poor best score is not grounds for rejection: prose gets
    rewritten around a number that is still cited, and the mirrors' escaping
    has changed since parts of the index were built.
    """
    spans = list(number_spans(text, quoted))
    if not spans:
        return None
    if not (before or after):
        return spans[0]
    return max(spans, key=lambda sp: _context_score(text, sp, before, after))


# An HTML tag: opens with a letter (element) or "!" (comment/doctype) and, in
# particular, contains NO further "<". That exclusion is load-bearing. The
# earlier pattern <[^>]+> matched from any "<" to the next ">" anywhere in the
# file, and the mirrors are full of bare less-than signs — every "p < 0.001" in
# a statistics table. One such "<" swallowed everything up to the next ">",
# which was typically hundreds of lines later, deleting whole tables of cited
# values before the checker ever saw them: report9 stripped from 267 kB to
# 97 kB, and 117 indexed citations were reported MOVED when the numbers were
# sitting in the document all along. Silent blindness, not noise — a drifted
# value inside a swallowed table could never have been caught. See D-018.
_MARKUP = re.compile(r"</?[A-Za-z!][^<>]*>")
_IMGREF = re.compile(r"!?\[[^\]]*\]\([^)]*\)")   # markdown links / images


def strip_markup(text: str) -> str:
    """Remove markup so only prose and table CONTENT is searched.

    The mirrors carry raw HTML for figures and tables. Without this, a CSS
    dimension (style="height:10.118cm") or an image filename is a searchable
    number, and every one of them is a false positive waiting to happen.
    """
    return _IMGREF.sub(" ", _MARKUP.sub(" ", text))


def load_documents() -> dict[str, str]:
    docs: dict[str, str] = {}
    for g in DOC_GLOBS:
        for p in REPO.glob(g):
            if _excluded(str(p.relative_to(REPO))):
                continue
            try:
                docs[str(p.relative_to(REPO))] = strip_markup(
                    p.read_text(encoding="utf8"))
            except OSError:
                pass
    return docs


def render(v: float, dp: int) -> str:
    return f"{v:.{dp}f}"


def near_misses(v: float, dp: int, span: int) -> list[str]:
    """Renderings within `span` units of the last decimal place, excluding v.

    "Excluding v" has to mean excluding v's own RENDERING, not merely skipping
    k = 0. Binary floating point breaks the two apart: 2.0865 renders at three
    decimals as "2.087", and so does 2.0865 + 0.001, because that sum is really
    2.08749999999999991. So the correct rendering was being generated as a near
    miss of itself, and every document quoting the number correctly was reported
    as drifted. That accounted for most of a 200-row triage list, all of it
    under a 1 % gap, and it is why the list had stopped being read.
    """
    step = 10 ** -dp
    self_render = render(v, dp)
    out = []
    for k in range(-span, span + 1):
        if k == 0:
            continue
        r = render(v + k * step, dp)
        if r != self_render and r not in out:
            out.append(r)
    return out


def collect_values() -> list[tuple[str, str, float]]:
    """[(source, label, value)] from report-numbers files and headline tables."""
    vals: list[tuple[str, str, float]] = []
    for p in sorted(REPO.glob("outputs/**/*report_numbers*.csv")):
        if any(d in p.parts for d in EXCLUDE_OUTPUT_DIRS):
            continue
        try:
            df = pd.read_csv(p)
        except Exception:
            continue
        cols = {c.lower(): c for c in df.columns}
        kcol = cols.get("key") or df.columns[0]
        ucol = cols.get("unit")
        vcol = cols.get("value")
        # a Parameter emitted once per well or cluster is one label per ROW, not one
        # label for the file: the Well and Era cells distinguish them (1.28.0)
        repeated = set(df[kcol][df[kcol].duplicated(keep=False)].astype(str))
        qual = [c for c in (cols.get("well"), cols.get("era"), cols.get("control"), cols.get("tier")) if c]
        if vcol is None:
            num = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c])]
            if not num:
                continue
            vcol = num[0]
        for _, r in df.iterrows():
            try:
                rel = str(p.relative_to(REPO))
                lab = str(r[kcol])
                if lab in repeated:
                    parts = [str(r[c]).strip() for c in qual if pd.notna(r[c]) and str(r[c]).strip()]
                    if parts:
                        lab = " · ".join([lab] + parts)
                vals.append((rel, lab, float(r[vcol])))
                if ucol is not None:
                    u = str(r[ucol]).strip()
                    if u and u.lower() != "nan":
                        VALUE_UNITS[(rel, lab)] = u
            except (TypeError, ValueError):
                continue
    # Manifest counts. These are the most-repeated numbers in the corpus and
    # had no key, so nothing checked them: run_analysis.py guards its own
    # _DOCUMENTED_COUNTS internally, but that guard never reached the prose.
    # Sourced from the committed manifest so the documents are checked against
    # what the pipeline actually registered, not against a second declaration.
    man = REPO / "outputs" / "pipeline_manifest.json"
    if man.exists():
        try:
            m = json.loads(man.read_text(encoding="utf8"))
            flat = {k: v for k, v in m.items() if isinstance(v, (int, float))}
            for grp in ("by_tier", "by_exec"):
                for k, v in (m.get(grp) or {}).items():
                    if isinstance(v, (int, float)):
                        flat[f"{grp}.{k}"] = v
            # Key names are chosen so anchors() derives the words the
            # DOCUMENTS use — "pipeline", "steps", "phases" — rather than the
            # manifest's own field names. A near miss is only reported when it
            # sits near an anchor, so "49 steps across 17 phases" is invisible
            # to a key anchored on "registered" and "total".
            rename = {
                "total_registered":            "pipeline_steps_registered",
                "total_phases":                "pipeline_phases_total",
                "analytical_phases":           "pipeline_phases_analytical",
                "scraping_substeps":           "pipeline_scraping_substeps",
                "clearfell_substeps":          "pipeline_clearfell_substeps",
                "by_tier.analytical_toplevel": "pipeline_steps_analytical",
                "by_tier.display_utility":     "pipeline_steps_display",
                "by_tier.optin_diagnostic":    "pipeline_steps_diagnostic",
                "by_exec.default":             "pipeline_steps_default",
                "by_exec.optin":               "pipeline_steps_optin",
            }
            for k, v in flat.items():
                name = rename.get(k, f"pipeline_{k}")
                # Only counts with a phrase anchor are registered. A small
                # integer without one cannot be told from a step index and
                # would report every occurrence of "13" in the corpus. Two are
                # deliberately absent: analytical_phases, which the working
                # rules say is emitted for completeness and cited nowhere, and
                # the sub-step counts, which appear only as ranges.
                if name not in ANCHOR_PHRASES:
                    continue
                vals.append(("outputs/pipeline_manifest.json", name, float(v)))
        except (OSError, ValueError):
            pass

    for rel in CONSTANT_SOURCES:
        f = REPO / rel
        if not f.exists():
            continue
        _txt = f.read_text(encoding="utf8")
        for m in _CONSTANT_RE.finditer(_txt):
            vals.append((rel, m.group(1), float(m.group(2))))
        for m in _CONSTANT_TUPLE_RE.finditer(_txt):
            for i, v in enumerate(m.group(2).split(",")):
                vals.append((rel, f"{m.group(1)}[{i}]", float(v)))
        # 1.49.0: a module-level dict, list or tuple of numbers registers each member, nested: ACT_PERIODS["2005_2025"][0],
        # ENVELOPE_DRY_YEARS[1], UKCP18_SCENARIOS["2050s"]["sP_s"], WET_AREA_GRID["res"] (dict(k=v)). A name the regexes
        # above already registered is not registered twice.
        _seen = {k for r_, k, _ in vals if r_ == rel}
        for _k, _v in _constant_members(_txt):
            if _k not in _seen:
                vals.append((rel, _k, _v)); _seen.add(_k)
        # 1.36.0: a constant defined as the sum or difference of two constants in the same file
        # (CURRELI_SD16_SD15B_GAP_M = SD16 - SD15b) registers its computed value.
        _here = {k: v for r_, k, v in vals if r_ == rel}
        for m in _CONSTANT_DERIVED_RE.finditer(_txt):
            a, op, b = m.group(2), m.group(3), m.group(4)
            if a in _here and b in _here:
                vals.append((rel, m.group(1), _here[a] + _here[b] if op == "+" else _here[a] - _here[b]))

    for rel, kcol, vcols in list(HEADLINE_TABLES) + list(EXTRA_VALUE_TABLES):
        p = REPO / rel
        if not p.exists():
            continue
        df = pd.read_csv(p)
        for _, r in df.iterrows():
            for c in vcols:
                try:
                    _v = float(r[c])
                except (TypeError, ValueError, KeyError):
                    continue
                # A BLANK CELL IS NOT A PUBLISHED VALUE. csv reads it as "" and
                # skips it; pandas reads it as NaN and float(NaN) succeeds, so
                # without this guard an empty cell registers as a value — and
                # where two rows share a key label, the NaN silently overwrites
                # the real number. 10c's correlations file stacks two blocks
                # separated by a blank row, so beta_2 and beta_3 each appear
                # twice with DISJOINT columns populated; every R2 in it read
                # back as nan and four true citations in report9 and Paper 1
                # were reported as drifted against it.
                if not math.isfinite(_v):
                    continue
                vals.append((rel, f"{_key_label(r, kcol)} · {c}", _v))
    for rel, kcol, mcol, vcol in LONG_VALUE_TABLES:
        p = REPO / rel
        if not p.exists():
            continue
        for _, r in pd.read_csv(p).iterrows():
            try:
                _v = float(r[vcol])
            except (TypeError, ValueError, KeyError):
                continue
            if math.isfinite(_v):
                vals.append((rel, f"{_key_label(r, kcol)} · {r[mcol]}", _v))
    return vals


# ---------------------------------------------------------------------------
# SPREAD — one quantity, several renderings
# ---------------------------------------------------------------------------
# Every other check in this file asks "does the corpus quote the committed
# value?". That question has a blind spot: a quantity the documents deliberately
# round — a modelled reach stated to the nearest tens of metres, say — never
# equals the CSV at any searched precision, so it lands in the uncited bin and
# no check ever looks at it again. Meanwhile the documents are free to disagree
# with each other, and they do.
#
# SPREAD asks the other question: does the corpus quote the SAME value
# everywhere? It collects every rendering that sits near the quantity's anchor
# and reports the distinct set. More than one member is the finding.
#
# Each register entry is (anchor phrases, window, relative band, exclusions):
#   anchors     one must appear within `window` characters of the number. For a
#               quantity with a symbol, the symbol is the anchor — it is far
#               tighter than the key's own vocabulary.
#   window      characters either side. Deliberately small; a paragraph-sized
#               window sweeps in every other number in the paragraph.
#   band        renderings are kept only within this relative distance of the
#               committed value, so an unrelated number near the same symbol is
#               not mistaken for a rendering of this quantity.
#   exclusions  a phrase in the window that means this occurrence is a DIFFERENT
#               quantity sharing the symbol. λ names both the drawdown reach and
#               the scraping covariate; the register is where they are separated,
#               and tools/symbol_register.csv carries the same distinction for
#               the symbol audit.
LARGE_VALUE_MIN = 100.0

# Documents whose job is to record what a value USED to be. A spread check on
# them reports the history as though it were disagreement, which inverts their
# purpose: the Decision Log and the ledgers are where a superseded number is
# supposed to survive. They stay inside every other check.
# Documents whose job is to record what a value USED to be. Checking them for
# CURRENCY inverts their purpose: a decision entry that no longer quotes the
# number it overturned has stopped being a record. The spread check has excluded
# them since it was written; the CITATION check did not, and on 2026-09-03 the
# index builder duly proposed 17 rows in the Decision Log and PARTITION_HISTORY
# — rows that would have gone red precisely when they were doing their job.
# PARTITION_HISTORY joins the list for the same reason: it states in its own
# header that the April text is preserved wherever it still holds.
HISTORY_DOCS = ("DECISION_LOG.md",  # NUMBER_LEDGER.md retired 2026-12-08 (T-82)
                "SCRIPT_LEDGER.md", "FIGURE_LEDGER.md",
                "TABLE_LEDGER.md", "DOC_LEDGER.md",
                "PARTITION_HISTORY.md",
                # The value ledgers are generated FROM the citation index and
                # record each document's quoted value beside the committed one:
                # a "quoted 2.56 vs committed 2.5626" line is a record of a
                # citation, not a citation, and indexing it doubled every
                # genuine drift row (112 of 266 advisory rows on 2026-09-22).
                "VALUE_LEDGER.md", "VALUE_LEDGER_report.md")

# Kept as an alias: the spread check reads this name, and the two exclusions are
# the same idea rather than a coincidence.
SPREAD_EXCLUDE_DOCS = HISTORY_DOCS

QUANTITY_ANCHORS = {
    # The forest/scrape reach. λ also names the scraping BACI covariate and the
    # P_flood rainfall multiplier, so the exclusions carry the same sense
    # separation that tools/symbol_register.csv carries for the symbol audit.
    "drawdown_lambda": (["λ"], 40, 0.15,
                        ["scraping", "covariate", "spans roughly", "sensitivity",
                         "500 m", "p_flood", "p\\_flood", "multiplier"]),
    # The coastal fit's parameters, quoted rounded in six passages across three
    # chapters and previously drifted by a whole generation of the fit (D-047,
    # D-039). δ₀ is the shoreline amplitude, not the headline; the headline is
    # quoted at the reference distance and is registered separately.
    "Headline_fit_delta_0": (["δ₀"], 45, 0.12,
                             ["150 m", "reference distance", "95 % ci", "95% ci"]),
    "Headline_coastal_rate_at_ref": (["coast-edge trend", "at the 150 m",
                                      "reference distance"], 90, 0.12, []),
    "Headline_fit_L": (["reach", "strip-aquifer width", "inland over"], 45, 0.10,
                       # 2√(Dt) is the diffusive length-scale of the sea-level-rise
                       # field, and a cluster's mean distance to the coast is a
                       # position, not the reach. Both sit next to the word "reach".
                       ["scraping", "λ", "√(dt)", "mean distance", "roughly 900",
                        "about 900", "≈ 900"]),
}

# A leading minus is only a minus when nothing precedes it. In the pandoc
# mirrors an en dash is written "--", so "16--17" was yielding "-17" as a
# negative number and the phase count appeared to disagree with itself.
_NUMERIC = re.compile(r"(?<![\w.\-–—])(-?\d+(?:\.\d+)?)(?![\w.])")


_NUM_INDEX: list | None = None       # [(abs_value, doc, rendering, start, end)]
_NUM_KEYS: list | None = None        # the magnitudes alone, for bisect


def _number_index(docs) -> list:
    """Every numeric token in the corpus, once, sorted by magnitude.

    --spread-all asks the same question of a thousand values. Rescanning the
    corpus per value is a thousand passes; indexing once and bisecting into the
    band is one. Built lazily so the default run pays nothing extra.
    """
    global _NUM_INDEX, _NUM_KEYS
    if _NUM_INDEX is None:
        idx = []
        for doc, text in sorted(docs.items()):
            if doc.split("/")[-1] in SPREAD_EXCLUDE_DOCS:
                continue
            for m in _NUMERIC.finditer(text):
                try:
                    x = abs(float(m.group(1)))
                except ValueError:
                    continue
                idx.append((x, doc, m.group(1), m.start(), m.end()))
        idx.sort(key=lambda r: r[0])
        _NUM_INDEX = idx
        _NUM_KEYS = [r[0] for r in idx]
    return _NUM_INDEX


def renderings_near(docs, value, anchor_list, window, band, excludes,
                    require_all=False):
    """{rendering: [documents]} for every number near an anchor and in band."""
    idx = _number_index(docs)
    keys = _NUM_KEYS
    lo, hi = abs(value) * (1 - band), abs(value) * (1 + band)
    out: dict[str, list[str]] = defaultdict(list)
    lowanchors = [a.lower() for a in anchor_list]
    lowex = [e.lower() for e in excludes]
    for x, doc, rendering, start, end in idx[bisect_left(keys, lo):
                                             bisect_right(keys, hi)]:
        text = docs[doc]
        win = text[max(0, start - window): end + window].lower()
        ok = (all(a in win for a in lowanchors) if require_all
              else any(a in win for a in lowanchors))
        if not ok:
            continue
        if any(e in win for e in lowex):
            continue
        out[rendering].append(doc)
    return out


def generic_anchors(key: str):
    """Fallback register entry for --spread-all: the key's own vocabulary.

    Far stricter than a registered entry, and it has to be. A registered entry
    anchors on the quantity's own symbol, which is unambiguous; a key's tokens
    are words like "C3" and "NSE" that sit near dozens of unrelated numbers. So
    the fallback demands EVERY token inside a tight window and a 2 % band, and
    even then this mode is a way of finding quantities that DESERVE a register
    entry, not a findings list. Anything it surfaces should be read, checked by
    hand, and then registered properly with its own anchor.
    """
    toks = anchors(key)
    if len(toks) < 2:
        return None
    return (toks, 60, 0.02, [], True)


def check_spread(docs, values, spread_all=False, gate=False) -> int:
    print("=" * 78)
    print("SPREAD — does the corpus quote the same value everywhere?")
    print("=" * 78)
    print("  A quantity the documents round never matches the CSV at any searched"
          "\n  precision, so the other checks cannot see it disagree with itself."
          "\n  More than one rendering near the same anchor is the finding.")
    seen, hits = set(), 0
    for source, label, v in values:
        if not (abs(v) > 0) or (label, v) in seen:
            continue
        seen.add((label, v))
        entry = QUANTITY_ANCHORS.get(label)
        if entry is None:
            if not spread_all:
                continue
            entry = generic_anchors(label)
            if entry is None:
                continue
        found = renderings_near(docs, v, *entry)
        if len(found) <= 1:
            continue
        hits += 1
        print(f"\n  {label}   committed {v:g}   ({source})")
        for r, where in sorted(found.items(), key=lambda kv: -len(kv[1])):
            docs_ = sorted({d.split("/")[-1] for d in where})
            print(f"      {r:>10s}  x{len(where):<3d} {', '.join(docs_)}")
    if not hits:
        print("\n  No registered quantity is rendered inconsistently.")
    else:
        print(f"\n  {hits} quantity(ies) rendered inconsistently across the corpus.")
        if not gate:
            print("  Advisory — pass --spread-gate to make this a gating check.")
    return hits if gate else 0


# ---------------------------------------------------------------------------
# M31 — metre-stored values quoted in millimetres
# ---------------------------------------------------------------------------
# Populated by collect_values() from the report-numbers Unit column. Keyed on
# (source, label) because the same label appears in more than one CSV and the
# unit is a property of the row, not of the name.
VALUE_UNITS: dict[tuple[str, str], str] = {}

METRE_UNITS = {"m"}          # only the bare metre. m/yr, m/month and the like
                             # are rates and are not converted.
_MM_SUFFIX = re.compile(r"\s{0,2}mm\b")
# A DENOMINATED mm is a rate, not a length, and a rate is not 1000x a stored
# metre value — METRE_UNITS admits only the bare metre for exactly that reason.
# But `\bmm\b` matches "mm" in "mm/month" and "mm yr⁻¹" too, because "/" and " "
# are both word boundaries. Measured 2026-08-28: 13 of the 33 false rows on the
# millimetre pass were denominated units, including all three `_se` keys, which
# collided 3-for-3 with cluster trends in mm yr⁻¹.
# `w.e.` (water equivalent) is itself a length, so it is skipped over rather
# than rejected — what matters is whether a denominator follows it.
_MM_DENOM = re.compile(
    r"\s{0,3}(?:w\.e\.)?\s{0,3}(?:/|per\b|yr\b|month\b|day\b|a\b|⁻¹|-1\b)", re.I)


def quotes_as_mm(text: str, needle: str) -> bool:
    """True if the document quotes `needle` as a number followed by an mm unit.

    The unit token is the whole guard against a bare 1000x sweep. Requiring it
    is what takes the candidate pool from 483 occurrences to 105.
    """
    for a, b in number_spans(text, needle):
        m = _MM_SUFFIX.match(text, b)
        if not m:
            continue
        if _MM_DENOM.match(text, m.end()):
            continue                      # mm/month, mm yr⁻¹ — a rate
        return True
    return False


def mm_renderings(v: float) -> list[str]:
    """Millimetre renderings of a metre-stored value, at >= 3 sig digits.

    Unsigned: the corpus writes U+2212 for a minus, and some quantities are
    stored positive and quoted negative. number_spans() decides whether the
    digits are a number; the sign is not part of the match.
    """
    out = []
    mm = abs(v) * 1000.0
    for dp in (0, 1, 2):
        cands = [render(mm, dp)]
        # BANKER'S ROUNDING. Python renders 194.5 as "194" (ties-to-even), so a
        # corpus correctly writing "+195 mm" was never searched for and the gate
        # went hunting an unrelated value instead. Found 2026-08-28: the CEH36
        # paired-BACI shift, 0.1945 m, stated correctly as 195 mm in four
        # documents and as 165 mm in two, and M31 saw none of it. Every value
        # ending .5 at the searched precision had the same hole.
        import decimal as _d
        cands.append(str(_d.Decimal(repr(mm)).quantize(
            _d.Decimal(1).scaleb(-dp), rounding=_d.ROUND_HALF_UP)))
        for c in cands:
            if searchable(c) and c not in out:
                out.append(c)
    return out


def check_numbers(docs, dps, span, min_rel=0.0, csv_out=None) -> int:
    print("=" * 78)
    print("NUMBERS — every published value vs the corpus")
    print("=" * 78)
    stale, uncited, ok = [], [], 0
    mm_hits: list[tuple[str, str, float, str, list[str]]] = []
    seen: set[tuple[str, float]] = set()
    for source, label, v in collect_values():
        if not (abs(v) > 0):
            continue
        # 10_consolidated_report_numbers.csv republishes the per-script 10x
        # values verbatim; counting both inflates the hit list without adding
        # a single new place to check.
        if (label, v) in seen:
            continue
        seen.add((label, v))
        hit_dp = None
        anc = anchors(label)
        # Whole numbers are written without a decimal point, and the default
        # precision set starts at two: rendering the step count as "50.00" finds
        # nothing, and the count was never searched for at all. Any integer-
        # valued published quantity has the same problem.
        # Whole numbers, and any quantity of order hundreds or more, are
        # written without a decimal point in prose. Rendering a 226 m reach as
        # "226.44" finds nothing, and the quantity is then reported as uncited
        # rather than as quoted-and-rounded.
        dps_v = list(dps)
        if float(v).is_integer() or abs(v) >= LARGE_VALUE_MIN:
            dps_v = [0] + dps_v
        for dp in dps_v:
            s = render(v, dp)
            if not searchable(s, label):
                continue
            if any(quotes(t, s) and anchored(t, s, anc, label)
                   for t in docs.values()):
                hit_dp = dp
                break
        # A value found SOMEWHERE was previously treated as settled, and the
        # scan stopped. That is the deepest form of the repeats problem: a
        # number corrected in three documents and left stale in seven reads as
        # "cited and current", because one hit satisfied the check. The scan now
        # continues in both cases; when the current value is present the stale
        # occurrences are reported as MIXED, which is a different and more
        # urgent finding than a value that is wrong everywhere.
        # ---- M31: the same value quoted in millimetres --------------
        # Additive. Runs whether or not the metre rendering was found, so a
        # value that is current in one document and quoted in mm in another is
        # still reported rather than being settled by the first hit.
        if VALUE_UNITS.get((source, label), "").lower() in METRE_UNITS:
            for s in mm_renderings(v):
                where = [d for d, t in docs.items()
                         if quotes_as_mm(t, s)
                         and anchored(t, s, anc, label, strict=True)]
                if where:
                    mm_hits.append((source, label, v, s, where))
                    if hit_dp is None:
                        hit_dp = 0
                    break

        mixed = hit_dp is not None
        if mixed:
            ok += 1
        found = []
        for dp in sorted(dps_v, reverse=True):   # most precise first
            if not searchable(render(v, dp), label):
                continue
            anc = anchors(label)
            for nm in near_misses(v, dp, span):
                if not searchable(nm, label):
                    continue
                where = [d for d, t in docs.items()
                         if quotes(t, nm)
                         and anchored(t, nm, anc, label, strict=True)]
                if where:
                    found.append((nm, dp, where))
            if found:
                break                          # one precision level is enough
        if found:
            gaps = [abs(float(nm) - v) / abs(v) for nm, _, _ in found]
            rel = min(gaps) if gaps else 0.0
            if rel >= min_rel:
                stale.append((source, label, v, found, rel, mixed))
        elif not mixed:
            uncited.append((source, label, v))

    # MIXED first: a value that is right in one document and wrong in another
    # is the more urgent class, whatever the size of the gap.
    stale.sort(key=lambda r: (not r[5], -r[4]))

    if csv_out:
        import csv as _csv
        with open(csv_out, "w", newline="", encoding="utf8") as fh:
            w = _csv.writer(fh)
            w.writerow(["rel_gap_pct", "key", "committed", "corpus_value",
                        "documents", "source_csv", "class"])
            for source, label, v, found, rel, mixed in stale:
                nm, _dp, where = found[0]
                w.writerow([f"{rel*100:.2f}", label, f"{v:g}", nm,
                            "; ".join(sorted(where)), source,
                            "MIXED" if mixed else "STALE"])
        print(f"  triage list written to {csv_out}")
    else:
        for source, label, v, found, rel, mixed in stale:
            tag = "MIXED " if mixed else "STALE?"
            note = ("  — the current value IS quoted elsewhere, so these "
                    "documents were missed by an earlier sweep" if mixed else "")
            print(f"\n  {tag}  {label}   (gap {rel*100:.2f}%){note}")
            print(f"          committed {v:g}   ({source})")
            for nm, dp, where in found[:3]:
                print(f"          corpus has {nm} at {dp}dp in: "
                      f"{', '.join(sorted(where))}")

    if mm_hits:
        print("\n  MILLIMETRE CITATIONS (metre-stored value quoted in mm; M31)")
        for source, label, v, s, where in sorted(mm_hits, key=lambda r: r[1]):
            docs_s = ", ".join(sorted(where))
            print(f"      {label} = {v:.6g} m  quoted as {s} mm  in {docs_s}")
        print(f"    {len(mm_hits)} metre-stored value(s) cited in millimetres.")
        print("    Advisory. Measured precision at this gate is 86% (24 of 28\n    hand-adjudicated), so a few rows are numeric collisions in mm-dense\n    tables — an se quoted beside the estimate it belongs to, a cluster\n    trend equal to 1000x an unrelated metre value. Adjudicate before acting.")

    print(f"\n  {ok} value(s) cited and current; {len(stale)} possible stale "
          f"citation(s){f' above {min_rel*100:g}%' if min_rel else ''}; "
          f"{len(uncited)} not cited anywhere (informational).")
    return len(stale)


def check_index(docs, values) -> int:
    """Exact verification of every indexed citation.

    Three outcomes per row, and the distinction matters:
      OK       the document still quotes the current value.
      DRIFTED  the document still contains the indexed string, but the pipeline
               value has moved — the citation is now stale. This is the failure
               the whole exercise exists to catch, and it is exact: no
               proximity, no rounding guess.
      MOVED    the indexed string is gone from the document. Usually the prose
               was rewritten. Not an error, but the index row needs re-pointing
               or the citation has been dropped.
    """
    idx = REPO / CITATION_INDEX
    print()
    print("=" * 78)
    print("CITATIONS — exact check of the citation index")
    print("=" * 78)
    if not idx.exists():
        print(f"  no index at {CITATION_INDEX} — run "
              "tools/build_citation_index.py")
        return 0

    # Two maps. A label is unique WITHIN a source file but not across the
    # corpus: the three seasonal trend tables (14_spring/summer/winter_trend_stats)
    # and the three transfer-function tables (11_forecast_*_transfer_functions)
    # each carry "C3 · p_value" or "Forest · R2", and under a label-only map the
    # first file in glob order shadowed the others — every summer trend read as
    # drifted the day the spring file appeared (1.28.3). The index row names its
    # source_csv, so the lookup is by (source, label) first and by label alone
    # only for a row that predates the column or whose source no longer
    # publishes the key.
    current: dict[str, float] = {}
    by_source: dict[tuple[str, str], float] = {}
    for _src, label, v in values:
        current.setdefault(label, v)
        by_source.setdefault((_src, label), v)

    ok = drifted = moved = unknown = advisory = 0
    # (key, stale string, current string, document the index row named). Filled
    # as rows are checked and swept across the whole corpus afterwards, because
    # the index carries one row per document and a repeated number is otherwise
    # checked in one place only.
    stale_strings: list[tuple[str, str, str, str]] = []
    adjudicated: list[tuple[str, str, str, str]] = []
    for row in csv.DictReader(open(idx, encoding="utf8")):
        # Rejected rows are recorded coincidences — keeping them stops the
        # builder re-proposing them, but they are not citations to check.
        if row.get("status") == "rejected":
            continue
        key, doc, quoted = row["key"], row["document"], row["quoted"]
        # A history document is not a citation site — see HISTORY_DOCS.
        if doc.split("/")[-1] in HISTORY_DOCS:
            continue
        text = docs.get(doc)
        if text is None:
            continue
        src = (row.get("source_csv") or "").strip()
        if (src, key) in by_source:
            cur_v = by_source[(src, key)]
        elif key in current:
            cur_v = current[key]
        else:
            unknown += 1
            continue
        dp = len(quoted.split(".")[1]) if "." in quoted else 0
        want = render(cur_v, dp)
        # Compare NUMBERS, not glyphs. Two of the drifted rows were never drift:
        # report9 quotes "−0.03" with U+2212 against a rendered "-0.03", and
        # "+0.82" with an explicit plus against a rendered "0.82". Both are the
        # same value written differently, and reporting them as stale citations
        # is how a gating check teaches its reader to ignore it.
        def _same(a: str, b: str) -> bool:
            # A thousands separator is a rendering, not a value: the report
            # writes 1,269 grid cells and 12,006 observations, and the pipeline
            # renders 1269 (1.28.6).
            f = lambda x: x.replace("\u2212", "-").lstrip("+").replace(",", "")
            return f(a) == f(b)
        # The row's own before/after slices pick which occurrence it means.
        span = locate(text, quoted, row.get("before", ""), row.get("after", ""))
        present = span is not None
        if present and _same(want, quoted):
            ok += 1
        elif present and (key, doc, quoted) in _FALSE_POSITIVES:
            adjudicated.append((key, doc, quoted, _FALSE_POSITIVES[(key, doc, quoted)]))
        elif present:
            if row.get("status") == "confirmed":
                drifted += 1
            else:
                advisory += 1
            print(f"\n  DRIFTED  {key}  [{row.get('status','')}]")
            print(f"           {doc} quotes {quoted}, pipeline now says {want}")
            stale_strings.append((key, quoted, want, doc))
            # Context as the DOCUMENT now reads at the located occurrence,
            # not as the index recorded it: the point is to show where the
            # stale string still sits.
            s, e = span
            # A score of 0 means the string is present but not where the index
            # says: the located occurrence may be a coincidence rather than
            # the citation, and the row wants re-pointing before it is trusted.
            agree = _context_score(text, span, row.get("before", ""),
                                   row.get("after", ""))
            print(f"           ...{_norm_ctx(text[max(0, s - 50):s])} "
                  f"[{quoted}] {_norm_ctx(text[e:e + 50])}...")
            if not agree:
                print("           (stored context does not match here — "
                      "location unconfirmed, re-point the index row)")
        else:
            moved += 1
            if quotes(text, want):
                ok += 0   # value updated in prose but index not re-pointed
                print(f"\n  REPOINT  {key}: {doc} now quotes {want} "
                      f"(index still says {quoted}) — update the index row")
                # The indexed document has been updated; other documents may
                # still carry the old string, and nothing else would look.
                stale_strings.append((key, quoted, want, doc))
            else:
                print(f"\n  MOVED    {key}: {quoted} no longer in {doc} "
                      "— prose rewritten, or citation dropped")
    sweep_repeats(docs, stale_strings, adjudicated)
    if adjudicated:
        print()
        print("-" * 78)
        print("ADJUDICATED — checked by hand, not the citation, will not be "
              "reported again")
        print("-" * 78)
        for key, doc, quoted, why in sorted(adjudicated):
            print(f"  {key}: {quoted} in {doc.split('/')[-1]}")
            print(f"      {why}")
        print(f"\n  {len(adjudicated)} occurrence(s) held in "
              f"{CITATION_FALSE_POSITIVES}. Remove a row there if the document "
              "is rewritten — a rewrite can introduce a real citation of a "
              "value that was previously only a coincidence.")
    print(f"\n  {ok} citation(s) exact and current; {drifted} DRIFTED "
          f"(confirmed rows — these gate); {advisory} drifted on unreviewed "
          f"rows (advisory); {moved} moved/re-pointed; "
          f"{unknown} key(s) no longer published.")
    return drifted


def sweep_repeats(docs, stale_strings, adjudicated=None) -> None:
    """Search the whole corpus for every stale string the index check found.

    The index holds one row per (key, document), so a value quoted in five
    documents is verified in one of them and the other four stand unexamined
    behind a passing gate. This takes each stale string the index check
    identified and looks for it everywhere else, in a citable context, so the
    repeats surface with the original.

    Reported separately from DRIFTED because these locations have no index row:
    they are places to check and re-point, not rows that already gate.
    """
    if not stale_strings:
        return
    seen: set[tuple[str, str]] = set()
    hits: list[tuple[str, str, str, str]] = []
    for key, quoted, want, indexed_doc in stale_strings:
        for doc, text in docs.items():
            if doc == indexed_doc or (doc, quoted) in seen:
                continue
            if not quotes(text, quoted):
                continue
            seen.add((doc, quoted))
            if (key, doc, quoted) in _FALSE_POSITIVES:
                if adjudicated is not None:
                    adjudicated.append((key, doc, quoted,
                                        _FALSE_POSITIVES[(key, doc, quoted)]))
                continue
            hits.append((key, quoted, want, doc))
    if not hits:
        return
    print()
    print("-" * 78)
    print("REPEATS — the same stale string in documents the index does not cover")
    print("-" * 78)
    for key, quoted, want, doc in sorted(hits, key=lambda h: (h[0], h[3])):
        print(f"  UNINDEXED  {key}: {doc} also carries {quoted} "
              f"(pipeline says {want}) — no index row covers this occurrence")
    docs_hit = len({h[3] for h in hits})
    print(f"\n  {len(hits)} unindexed occurrence(s) across {docs_hit} document(s). "
          "Each needs the same edit as its indexed twin, and an index row so it "
          "is checked next time.")


def _claim_key_columns(key_col: str) -> list:
    """`key_col` may name one column or several joined with '+'.

    25_01_panel_fit_parameters.csv has no single column that identifies a row:
    `source` alone matches two models and `model` alone matches four sources.
    Without a composite key the headline fit cannot be registered as a claim at
    all — which is why the coast-edge rate was unwatched when Paper 1's
    conclusions quoted a value it never had.
    """
    return [c.strip() for c in key_col.split("+") if c.strip()]


def _claim_label(row, key_col: str) -> str:
    return "+".join(str(row[c]) for c in _claim_key_columns(key_col))


def _claim_mask(df, key_col: str, expect: str):
    cols = _claim_key_columns(key_col)
    want = [w.strip() for w in str(expect).split("+")]
    if len(cols) != len(want):
        return df.index == -1                     # selects nothing; caller faults
    m = None
    for c, w in zip(cols, want):
        this = df[c].astype(str) == w
        m = this if m is None else (m & this)
    return m


def _note_prose_corpus() -> dict:
    """Prose the pipeline writes into note-like CSV columns, keyed by file.

    D-011 forbids asserted findings in code; a superlative written into a
    report_numbers Note column is that same failure one step downstream, and
    check_claims searched only documents, never here (T7). Returns
    {relpath + " (note)": joined note text} over outputs/**/*.csv.
    """
    import glob
    NOTE_COLS = {"note", "notes", "comment", "caveat", "description"}
    out = {}
    for f in sorted(glob.glob(str(REPO / "outputs" / "**" / "*.csv"), recursive=True)):
        try:
            with open(f, encoding="utf-8") as fh:
                rdr = csv.DictReader(fh)
                cols = [c for c in (rdr.fieldnames or [])
                        if c and c.strip().lower() in NOTE_COLS]
                if not cols:
                    continue
                texts = [(row.get(c) or "").strip()
                         for row in rdr for c in cols if (row.get(c) or "").strip()]
        except Exception:
            continue
        if texts:
            out[str(Path(f).relative_to(REPO)) + " (note)"] = "\n".join(texts)
    return out


def _row_value(df, key_col, expect, col):
    """The one numeric cell at (key_col == expect, col), or (None, why) — a FAULT, never a skip."""
    if col not in df.columns:
        return None, f"no column {col!r}"
    hit = df[_claim_mask(df, key_col, expect)]
    if len(hit) != 1:
        return None, f"{key_col} == {expect!r} selects {len(hit)} row(s), needs exactly 1"
    try:
        return float(hit.iloc[0][col]), ""
    except (TypeError, ValueError):
        return None, f"{col!r} at {expect!r} is not numeric"


def _eval_range_cmp(df, row):
    """1.35.0: outside / inside / cmp. Returns (holds, detail, fault); fault is '' when evaluated."""
    kind, _, rest = row["rule"].partition(":")
    parts = rest.split(":")
    if kind in {"outside", "inside"}:
        if len(parts) != 3:
            return None, "", f"{kind} needs {kind}:<col>:<lo_col>:<hi_col>, got {row['rule']!r}"
        vals = []
        for c in parts:
            v, why = _row_value(df, row["key_col"], row["expect"], c)
            if v is None:
                return None, "", why
            vals.append(v)
        val, a, b = vals
        lo, hi = min(a, b), max(a, b)
        inside = lo <= val <= hi
        holds = inside if kind == "inside" else not inside
        where = "inside" if inside else "outside"
        return holds, f"{parts[0]} is {val:.4g}, {where} [{lo:.4g}, {hi:.4g}] ({parts[1]}, {parts[2]})", ""
    if kind == "cmp":
        if len(parts) != 3 or parts[1] not in {"gt", "lt"}:
            return None, "", f"cmp needs cmp:<col>:<gt|lt>:<expect2>, got {row['rule']!r}"
        col, op, other = parts
        v1, why = _row_value(df, row["key_col"], row["expect"], col)
        if v1 is None:
            return None, "", why
        v2, why = _row_value(df, row["key_col"], other, col)
        if v2 is None:
            return None, "", why
        holds = v1 > v2 if op == "gt" else v1 < v2
        sym = ">" if op == "gt" else "<"
        return holds, f"{col}: {row['expect']} {v1:.4g} is not {sym} {other} {v2:.4g}", ""
    return None, "", f"unsupported rule {row['rule']!r}"


def selftest_claims() -> int:
    """1.35.0: each new rule must come out true AND false on a known table, or the gate is decoration."""
    df = pd.DataFrame({"Label": ["A", "B", "C"], "x": [0.3, 0.6, 0.9],
                       "lo": [0.5, 0.5, 0.95], "hi": [0.8, 0.4, 0.7]})
    cases = [("outside:x:lo:hi", "A", True),    # 0.3 below [0.5, 0.8]
             ("outside:x:lo:hi", "C", False),   # 0.9 within [0.7, 0.95]: bounds given high-first
             ("inside:x:lo:hi", "C", True),
             ("inside:x:lo:hi", "B", False),    # 0.6 above [0.4, 0.5]
             ("cmp:x:gt:A", "C", True),
             ("cmp:x:lt:A", "C", False)]
    bad = 0
    for rule, key, want in cases:
        holds, detail, fault = _eval_range_cmp(df, {"rule": rule, "key_col": "Label", "expect": key})
        ok = (fault == "") and holds is want
        bad += not ok
        print(f"  {'ok ' if ok else 'BAD'} {rule} @ {key}: expected {want}, got {holds} {fault or detail}")
    for rule in ["outside:x:lo", "cmp:x:ge:A", "outside:x:lo:nope"]:
        _, _, fault = _eval_range_cmp(df, {"rule": rule, "key_col": "Label", "expect": "A"})
        ok = bool(fault)
        bad += not ok
        print(f"  {'ok ' if ok else 'BAD'} {rule}: faults ({fault})")
    print(f"selftest_claims: {'OK' if not bad else 'FAIL'} — {len(cases) + 3} case(s)")
    return 1 if bad else 0


def check_claims(docs) -> int:
    reg = REPO / CLAIMS_REGISTER
    print()
    print("=" * 78)
    print("CLAIMS — assertions with no number, checked against the CSV")
    print("BREACH = the CSV says the claim is false AND a document asserts it")
    print("=" * 78)
    if not reg.exists():
        print(f"  no register at {CLAIMS_REGISTER} — skipped")
        return 0
    bad = 0
    notes = _note_prose_corpus()   # T7: prose the pipeline writes into CSV Note columns
    for row in csv.DictReader(open(reg, encoding="utf8")):
        p = REPO / row["csv"]
        if not p.exists():
            print(f"  FAULT  {row['claim_id']}: {row['csv']} missing — this "
                  f"claim is NOT being checked")
            bad += 1
            continue
        df = pd.read_csv(p)
        kind, _, rest = row["rule"].partition(":")
        detail = ""
        if kind in {"argmin", "argmax"}:
            col = rest
            if col not in df.columns:
                print(f"  FAULT  {row['claim_id']}: no column {col!r} in "
                      f"{row['csv']} — this claim is NOT being checked")
                bad += 1
                continue
            idx = df[col].idxmin() if kind == "argmin" else df[col].idxmax()
            actual = _claim_label(df.loc[idx], row["key_col"])
            holds = actual == row["expect"]
            detail = f"{row['rule']} is {actual!r}, not {row['expect']!r}"
        elif kind == "band":
            col, _, bounds = rest.partition(":")
            lo_s, _, hi_s = bounds.partition(":")
            try:
                lo, hi = float(lo_s), float(hi_s)
            except ValueError:
                print(f"  FAULT  {row['claim_id']}: band needs "
                      f"band:<col>:<lo>:<hi>, got {row['rule']!r} — this claim "
                      f"is NOT being checked")
                bad += 1
                continue
            if col not in df.columns:
                print(f"  FAULT  {row['claim_id']}: no column {col!r} in "
                      f"{row['csv']} — this claim is NOT being checked")
                bad += 1
                continue
            hit = df[_claim_mask(df, row["key_col"], row["expect"])]
            if len(hit) != 1:
                print(f"  FAULT  {row['claim_id']}: {row['key_col']} == "
                      f"{row['expect']!r} selects {len(hit)} row(s), needs "
                      f"exactly 1 — this claim is NOT being checked")
                bad += 1
                continue
            val = float(hit.iloc[0][col])
            holds = lo <= val <= hi
            detail = f"{col} is {val:.4g}, outside [{lo:g}, {hi:g}]"
        elif kind in {"outside", "inside", "cmp"}:
            holds, detail, fault = _eval_range_cmp(df, row)
            if fault:
                print(f"  FAULT  {row['claim_id']}: {fault} — this claim is NOT being checked")
                bad += 1
                continue
        else:
            # NOT a skip. An unrecognised rule used to print SKIP and pass,
            # which left a row sitting in the register looking like cover while
            # nothing evaluated it — the same silent-gap failure as a renamed
            # value column (check_value_columns) and a swallowed git error in
            # push_working. A register entry that cannot be evaluated is a
            # fault in the register, and the gate says so.
            print(f"  FAULT  {row['claim_id']}: unsupported rule "
                  f"{row['rule']!r} — this claim is NOT being checked")
            bad += 1
            continue

        needle = row.get("phrase", "").strip()
        where = [d for d, t in docs.items() if needle in t] if needle else []
        if needle:                                   # T7: search Note columns too
            where += [loc for loc, t in notes.items() if needle in t]

        # CONTRADICTS — the corpus checked against itself, not against the CSV.
        #
        # The register's original question is "has the DATA moved out from under
        # a standing claim?". That question cannot catch the failure that put
        # this column here: Paper 1's conclusions said "around a third" and
        # "roughly 29 mm/yr" while Paper 1's own results section said "about a
        # quarter" and "roughly 26 mm/yr", and the CSV agreed with the results
        # section throughout. No committed value had moved, so nothing fired.
        #
        # A `contradicts` entry is a pipe-separated list of literal phrasings
        # that are KNOWN WRONG — in practice, wordings that were actually in the
        # corpus and were corrected. Their reappearance is a breach whatever the
        # CSV says. Enumerating wrong values in the abstract would be fragile;
        # enumerating the ones that have actually occurred is not, and it is the
        # same discipline as keeping a falsified claim in the register so it
        # cannot come back unnoticed.
        contra = [c.strip() for c in (row.get("contradicts") or "").split("|")
                  if c.strip()]
        contra_hits = {c: sorted([d for d, t in docs.items() if c in t]
                                 + [loc for loc, t in notes.items() if c in t])  # T7
                       for c in contra}
        contra_hits = {c: v for c, v in contra_hits.items() if v}

        # Gate on ASSERTED-AND-FALSE, not on false alone. Entries kept as
        # tripwires are false by design — that is the point of keeping them.
        asserted_false = (not holds) and bool(where)
        if asserted_false or contra_hits:
            bad += 1

        if contra_hits:
            verdict = "BREACH"
        elif asserted_false:
            verdict = "BREACH"
        else:
            verdict = "HOLDS " if holds else "false "
        did = (row.get("decision_id") or "").strip()
        print(f"  {verdict} {row['claim_id']}"
              f"{f' [{did}]' if did else ''}: {row['assertion']}")
        if not holds:
            print(f"          {detail}")
        if where:
            print(f"          asserted in: {', '.join(sorted(where))}")
        elif not holds:
            print("          not asserted in the corpus — tripwire only")
        for c, v in contra_hits.items():
            print(f"          CONTRADICTED: a corrected wording is back — "
                  f"{c!r} in {', '.join(v)}")
    return bad


class _Tee:
    """stdout that also writes to a file.

    cite_check's full output is ~450 lines and the run takes minutes, so it is
    read in a terminal once and then gone. `--out` keeps it. Written here rather
    than left to shell redirection because a check whose output is habitually
    discarded is a check nobody acts on.
    """

    def __init__(self, stream, path):
        self._s = stream
        # Line-buffered: NUMBERS takes minutes, and a log that only appears at
        # the end is no better than the terminal it was written to escape.
        self._f = open(path, "w", encoding="utf8", buffering=1)

    def write(self, text):
        self._s.write(text)
        self._f.write(text)
        return len(text)

    def flush(self):
        self._s.flush()
        self._f.flush()

    def close(self):
        self._f.close()


def check_value_columns() -> int:
    """Does every column HEADLINE_TABLES and EXTRA_VALUE_TABLES name still exist?

    `collect_values()` reads those columns inside a
    `except (TypeError, ValueError, KeyError): continue`. A column that has been
    renamed or dropped therefore does not fail — it SILENTLY LEAVES THE VALUE
    INDEX, and every number it carried stops being checked against the corpus
    while the gate stays green.

    That is not hypothetical for this exact file. The comment above
    EXTRA_VALUE_TABLES records the last time: "Script 15 was stale in four of
    five lambda values and four of five NSE improvements, and had flipped a
    published ranking, with the gate green throughout."

    Added 2026-08-27, immediately after renaming Best_Lambda to Best_Kappa and
    telling Martin the gate would fail until Script 15 was rerun. It would not
    have. It would have gone quiet, which is worse.

    Header row only, so this is cheap enough to run in --claims-only and reach
    check_all, which is the only mode check_all runs.
    """
    missing = []
    for rel, kcol, vcols in list(HEADLINE_TABLES) + list(EXTRA_VALUE_TABLES):
        f = REPO / rel
        if not f.exists():
            continue                      # absent files are reported elsewhere
        try:
            have = set(pd.read_csv(f, nrows=0).columns)
        except Exception as e:            # noqa: BLE001 — an unreadable table
            missing.append((rel, f"UNREADABLE: {e}"))
            continue
        for c in _key_columns(kcol) + list(vcols):
            if c not in have:
                missing.append((rel, c))
    for rel, kcol, mcol, vcol in LONG_VALUE_TABLES:
        f = REPO / rel
        if not f.exists():
            continue
        have = set(pd.read_csv(f, nrows=0).columns)
        missing += [(rel, c) for c in _key_columns(kcol) + [mcol, vcol] if c not in have]
    rc = check_index_sources()
    if missing:
        print("  cite_check: FAULT — value column(s) named here and absent from "
              "the CSV")
        for rel, c in missing:
            print(f"    {rel}   no column {c!r}")
        print("  These numbers are NOT being checked against the corpus. Rerun the")
        print("  script, or update the column name here — do not leave it.")
        return 1
    return rc


def check_index_sources() -> int:
    """T-19 (2026-12-06): every output the citation index names is in the drift net.

    A citation-index row whose source_csv is an output this check never loads is not "uncited"; it
    is never compared, and check_index counts it among the "key(s) no longer published" with no
    word said (W101: Script 37's retired fit, three days, every gate green). On 2026-12-06 three
    such files existed (03_11, 03_19, 10f_02) and were registered. A source that is ABSENT from
    outputs/ is a retired output whose rows need re-pointing or dropping, and is listed, not failed:
    that is the index's state, not a hole in the net.
    """
    idx = REPO / CITATION_INDEX
    if not idx.exists():
        return 0
    loaded = {rel for rel, _k, _v in list(HEADLINE_TABLES) + list(EXTRA_VALUE_TABLES)}
    loaded |= {t[0] for t in LONG_VALUE_TABLES}
    loaded |= {str(p.relative_to(REPO)) for p in REPO.glob("outputs/**/*report_numbers*.csv")
               if not any(d in p.parts for d in EXCLUDE_OUTPUT_DIRS)}
    outside: dict[str, int] = {}
    retired: dict[str, int] = {}
    for row in csv.DictReader(open(idx, encoding="utf8")):
        src = (row.get("source_csv") or "").strip()
        if row.get("status") == "rejected" or not src.startswith("outputs/") or src in loaded:
            continue
        if any(d in Path(src).parts for d in EXCLUDE_OUTPUT_DIRS):
            continue
        (outside if (REPO / src).exists() else retired).setdefault(src, 0)
        (outside if (REPO / src).exists() else retired)[src] += 1
    for src, n in sorted(retired.items()):
        print(f"  cite_check: note — {n} index row(s) name {src}, which no longer exists (retired output;"
              " re-point or drop the rows)")
    if outside:
        print("  cite_check: FAULT — output(s) the citation index names as a source and this check never"
              " loads (T-19)")
        for src, n in sorted(outside.items()):
            print(f"    {src}   {n} index row(s)")
        print("  Their citations are never compared. Register each in EXTRA_VALUE_TABLES (or")
        print("  LONG_VALUE_TABLES); do not reject the index rows to quieten this.")
        return 1
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dp", nargs="+", type=int, default=[2, 3, 4])
    ap.add_argument("--near", type=int, default=2,
                    help="near-miss span in units of the last decimal place")
    ap.add_argument("--claims-only", action="store_true")
    ap.add_argument("--selftest-claims", action="store_true",
                    help="prove the outside/inside/cmp rules can come out false (1.35.0)")
    ap.add_argument("--index-only", action="store_true",
                    help="exact citation-index check only; skip the heuristic "
                         "near-miss scan")
    ap.add_argument("--min-rel", type=float, default=0.0,
                    help="only report hits whose relative gap exceeds this "
                         "(e.g. 0.005 hides rounding-level differences)")
    ap.add_argument("--csv", default=None,
                    help="write the triage list to a CSV and print a summary only")
    ap.add_argument("--spread-all", action="store_true",
                    help="run the SPREAD check over every published value using "
                         "the key's own vocabulary as the anchor, not just the "
                         "quantities in QUANTITY_ANCHORS. Exploratory: noisier, "
                         "and it is how a quantity earns a register entry.")
    ap.add_argument("--spread-gate", action="store_true",
                    help="make SPREAD a gating check rather than advisory")
    ap.add_argument("--section", action="append", default=None,
                    choices=["columns", "index", "numbers", "spread", "claims"],
                    help="run only these section(s); repeatable. Default: all. "
                         "NUMBERS is the slow one — minutes, where every other "
                         "section is about a second — so this is what makes the "
                         "check runnable in pieces.")
    ap.add_argument("--docs", action="append", default=None,
                    help="restrict the corpus to mirrors whose path contains "
                         "this substring; repeatable, matched as OR. Chunks "
                         "NUMBERS, whose cost is values x documents and which "
                         "takes minutes over the whole corpus.")
    ap.add_argument("--out", default=None,
                    help="also write everything printed to this file")
    args = ap.parse_args()
    if args.selftest_claims:
        return selftest_claims()

    tee = None
    if args.out:
        tee = _Tee(sys.stdout, args.out)
        sys.stdout = tee
    try:
        return _run(args)
    finally:
        if tee is not None:
            sys.stdout = tee._s
            tee.close()
            print(f"  (written to {args.out})")


def _run(args) -> int:
    # --claims-only and --index-only predate --section and still work. They are
    # what check_all and the habit of years call, so they select sections rather
    # than being replaced by them.
    if args.section:
        want = set(args.section)
    elif args.claims_only:
        want = {"columns", "claims"}
    elif args.index_only:
        want = {"columns", "index", "claims"}
    else:
        want = {"columns", "index", "numbers", "spread", "claims"}

    docs = load_documents()
    if args.docs:
        docs = {k: v for k, v in docs.items()
                if any(d in k for d in args.docs)}
        if not docs:
            print(f"No mirror path contains any of {args.docs!r} — "
                  "nothing to check.")
            return 1
    if not docs:
        print("No mirrors found — run tools/refresh_mirrors.py first.")
        return 1
    filt = f", filtered to {' | '.join(args.docs)}" if args.docs else ""
    print(f"corpus: {len(docs)} mirror(s){filt}")
    print(f"sections: {' '.join(sorted(want))}\n")

    rc = 0
    if "columns" in want:
        rc += check_value_columns()
    values = collect_values() if {"index", "spread"} & want else []
    if "index" in want:
        rc += check_index(docs, values)
    if "numbers" in want:
        rc += check_numbers(docs, args.dp, args.near, args.min_rel, args.csv)
    if "spread" in want:
        rc += check_spread(docs, values, args.spread_all, args.spread_gate)
    if "claims" in want:
        rc += check_claims(docs)
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
