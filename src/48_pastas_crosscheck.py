#!/usr/bin/env python3
"""
48_pastas_crosscheck.py — the per-well SSM against an independent transfer-function
model (Pastas): gain, response time, evaporation factor and base level, well by well
====================================================================================
WHAT THIS IS
  The state-space model (Script 03) is a linear-reservoir transfer-function-noise
  model at monthly resolution. Its diagnostic form, Model B (free intercept), is
  term for term the exponential-response recharge model of Pastas (Collenteur et
  al., 2019): the response time is -1/ln(1 - beta_3) months, the steady gain
  beta_1/beta_3, the evaporation factor -beta_2/beta_1, and the fitted constant is
  the level at which the fitted drainage is zero, -(z0 - alpha_B/beta_3). The
  tested alternative, Model A (no intercept, drainage evaluated at DRAINAGE_DATUM; the published form
  until D-332), has
  no Pastas counterpart: its beta_3 carries the datum (D-007, D-109).

  This step fits Pastas at each reference well on the same monthly record — once
  without a noise model (comparable to the OLS fits) and once with Pastas's AR(1)
  noise model (honest standard errors) — and sets the four Pastas quantities beside
  Model B (the counterpart) and Model A (datum-conditional, for reference). Two
  independent codes on the same record: where they agree the SSM coefficients
  inherit Pastas's standing; where they do not, the disagreement is emitted.

  Monthly data in a daily engine: the dipwell reading is the end-of-month level, so
  heads are stamped at month-end; the RAF Valley monthly totals are spread evenly
  over each month's days as daily stresses. Pastas's parameters come out per day
  and are converted to per month with config.DAYS_PER_MONTH.

INPUTS — all committed
  01_wells_all.csv ................. monthly levels, m relative to ground
  01_climate.csv ................... monthly P_m and PET, m/month
  03_master_data.csv ............... the 66 reference wells: cluster, Model A beta (its *_model_a
                                     columns; the unsuffixed ones are Model B since Script 03 1.31.0)
  03_16_model_b_persistence.csv .... the per-well Model B rows (alpha_B, beta_i_B) and
                                     their window; the centroid rows for the synthetic wells
  03_15_per_well_window_sensitivity.csv  Model A per well on the full record (*_model_a columns)

OUTPUTS — outputs/48_pastas_crosscheck/
  48_01_pastas_per_well.csv ........ per well: Pastas (no noise / AR1 noise) gain,
                                     response time, f, base level, R2, standard
                                     errors, and the SSM coefficients they imply
                                     (beta_3 = 1 - exp(-1/a), beta_1 = gain*beta_3,
                                     beta_2 = -f*beta_1); Model B and Model A beside them
  48_02_pastas_agreement.csv ....... per comparison and quantity: Pearson r,
                                     Spearman rho, median Pastas:SSM ratio with
                                     p16/p84, n — overall and per cluster
  48_03_synthetic_recovery.csv ..... the unit conversion checked: a Model B well
                                     synthesised from each cluster centroid's
                                     committed coefficients on the real climate,
                                     refitted by Pastas; true against recovered
  48_01_pastas_vs_ssm.png .......... portrait, 4 x 2: beta_1, beta_2, beta_3, then
                                     gain, response time, f, base level; Pastas (AR1)
                                     against Model B (Model A not drawn since 1.11.0);
                                     wells not identified on the figure's basis crossed
  48_report_numbers.csv ............ the headline agreement (r, median ratio) for
                                     the four quantities, n, the Pastas version
  48_08_site_map.png ............... Paper M's site map: the wells by group, every well labelled (1.40.0)
  48_14_floor_depth_wells.csv ...... 1.40.0: the fixed-floor model refitted at every floor depth, per well and
                                     basis: in-sample NSE, R2, beta_3, drainage; the fitted floor's depth
  48_14_floor_depth.csv ............ its median and quartiles over wells, by basis and depth
  48_14_floor_depth.png ............ Paper M Section 3.2: NSE and drainage against floor depth (comparison window,
                                     with the TLM's and the fitted-floor model's drainage beside it; 1.41.0)
  48_15_split_censored.csv ......... 1.45.0 (D-281): the split test with the training side's dry months censored,
                                     Models A and B, both directions, beside the published (OLS, months read) NSE

USAGE
  python3 run_analysis.py --step 48        # part of --full
  python3 src/48_pastas_crosscheck.py      # standalone
  python3 src/48_pastas_crosscheck.py --no-fig
"""
from __future__ import annotations
__version__ = "1.55.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-31 (changelog 2026-12-31i; SQ-38; Martin, NRG coordinator thread, 19:11 and 19:14 UTC): 48_11_well_records_open43.png gains a last group, config.FELLED_BLOCK_WELLS, which are not in the reference network; the table and the other chart are unchanged. Was "1.54.0"  # 2026-12-31 (changelog 2026-12-31b; Martin, notes on the Paper M short draft: "The graph is wrong. The deepest level recorded was two point eight seven meters"; "what depth would it have to be set for the B2s never to be negative?"): 48_14's Paper M copy also marks the deepest level read at any reference well on the full record (the reading the 3.0 m floor lies below), and its open-dune label says so; 48_14_floor_depth_wells.csv gains beta_2 (appended last) and the report floordepth_deepest_beta2_positive_m_*, the deepest trial floor at which every well's beta_2 is positive. Additive: no existing value moves. Was "1.53.3"  # 2026-12-30 (changelog 2026-12-30b; D-393, D-397): chart labels say "balance-level model" (was "fitted-floor model"). Labels only; no value moves. Was "1.53.2"  # 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.53.1"  # 2026-12-30 (changelog 2026-12-30b): the climate panel of the four-model figure names the warren rain record. Figure only; no value moves. Was "1.53.0"  # 2026-12-30 (changelog 2026-12-30a; Martin 2026-12-30: "highlight where Ranwell's data was, where the 1989 to 96 data is ... the wet period in 2000 as well"): 48_13c, 48_13 under the three-year rainfall less PET with those periods marked, and the longrec_* keys. Additive; no value moves. Was "1.52.1"  # 2026-12-30 (changelog 2026-12-30a; the third outside review of the Paper M redraft, Martin 2026-12-30): 48_08's Paper M copy, RAF Valley's label clear of the coastline. Figure only; no value moves. Was "1.52.0"  # 2026-12-30 (changelog 2026-12-29e; the second outside review of the Paper M redraft, Martin 2026-12-30): 48_08's Paper M copy gains a locator, the sea, the lake and the river, and the forest wells in bold. Was "1.51.0"  # 2026-12-29 (changelog 2026-12-29e; D-393; Martin 2026-12-29: the paper on the 43 open wells, NW11 in the main forest, "balance level model throughout"): the site map, the record chart, the floor-depth figure and the Pastas comparison are drawn a second time on the redraft's wells (_open43). No value and no existing figure changes. Was "1.50.0"  # 2026-12-29 (changelog 2026-12-29b; D-392 (2), (5); Martin 2026-12-29: "I approve"). WHY: Paper M is defined on the open dune, on the open set config.OPEN_SET_NAME (utils/well_sets.open_set_wells(): open dune, first read in 2010 or before; 43 wells). Every median Paper M cites from this step is now emitted on that set as well, as ADDITIONAL keys with the set name in place of the set suffix: the modelab_* split medians (A, B, M, T, W, both directions; shares B better; the 1930 spin-up and its largest shift; the censored split), the e-folds, the beta_3-floor correlation, the depth to MHW range, the wellset_* row (48_06 gains an open43 row; Table 3 filters by set), the Oudin comparison (48_10 gains an open43 row) and the floordepth_*_open43 keys of the floor sweep (48_14 itself unchanged). New keys open43_n_wells, open43_n_edge, open43_edge_wells and open43_wells (D-392 (3): edge wells kept and marked, by D-349 (8)'s rule). No existing key, row or figure changes. Was "1.49.0"  # 2026-12-28 (changelog 2026-12-28i; D-391; Martin's coordinator cards rv22-02 "Fix CEH18" and rv22-03 "Use this set"). WHY: (1) the open-dune figure well (48_07; wbfig_well, mean1930_well, Paper M Figures 4 and 5) was an exact tie: the median of 50 wells is the mean of the middle two, CEH18 and D8, equidistant from it, and argsort broke the tie on the last bits of the sums. split_free_run() now takes a set's well from config.FIGURE_WELL_FIXED when the set is listed there (open dune: CEH18, Martin's decision), WARNS if that well is no longer among those nearest the median (config.FIGURE_WELL_TIE_TOL), and 48_07's rule column says so; the tie is not recomputed to choose. (2) Figure 7 (Script 50b 1.15.0's 50_56) no longer plots single wells, so Figure 1's bold set loses them: split_figure_wells() and FIG7_SETS are removed, and site_map_bold_wells() is the well Figures 4 and 5 plot plus SITE_MAP_TEXT_WELLS (CEH13, CEH14, CEH18, NW9, NW11, NW13, WMC3; CEH17, CEH20, CEH34 and D6 leave). Report key site_map_split_fig_wells is retired (no document cites it) and site_map_text_wells added, so tools/fig_well_lint.py holds the bold set to its rule. No number moves; 48_08 redrawn. Was "1.48.0"  # 2026-12-28 (changelog 2026-12-28g; D-389; Martin's card rv19-02 on the external review of PaperM_JoH v1_19: "bold the wells Figures 4, 5 and 7 plot one by one, plus the wells Sections 4.4, 4.6 and 4.7 discuss by name"). WHY: Figure 1 (48_08) drew in bold a list typed in 1.29.0 (SITE_MAP_NAMED_WELLS: CEH13, CEH14, CEH20, NW6, NW9, NW11, NW13, WMC3) plus 48_12's well, and the caption's rule ("the wells whose model runs the text discusses one by one") did not match it: D6, CEH17 and CEH34, which Figure 7 (Script 50b's 50_56) plots, were not bold, and NW6, whose run the text never discusses, was. The bold set is now built by site_map_bold_wells(): (1) the well Figures 4 and 5 plot (48_12's, as 1.47.0); (2) the six wells Figure 7 plots, chosen by split_figure_wells() by 50_56's own rule and arithmetic - per well set (open dune, coastal forest, main forest) and direction, the well whose fitted-floor split NSE lies nearest the set's median (48_06, which 50_56 prints) - read from 50_48_split_series.csv, the CSV 50_56 is drawn from (Script 50b runs later, so its last run; a first run falls back to 48_04 with a WARNING). Not recomputed from 48_04: the open dune has 50 wells, its median is the mean of the middle two, and the pick is a tie broken by the last bits of the sums (CEH18 against D8 forward, D6 against CEH10 back), which only 50_56's own numbers break as 50_56 does; (3) SITE_MAP_TEXT_WELLS, the wells whose runs Sections 4.4, 4.6 and 4.7 discuss by name, one documented constant (NW9, NW11, NW13, WMC3; CEH14; CEH13, CEH14). NW6 leaves the bold set; D6, CEH17 and CEH34 join it. Text report keys site_map_split_fig_wells and site_map_bold_wells record both lists, so tools/fig_well_lint.py can hold the map to Figure 7 as 50_56 draws it. Figure and two text keys; no number moves. Was "1.47.0"  # 2026-12-28 (changelog 2026-12-28b; Martin's answers to the external review of PaperM_JoH v1_14, coordinator cards 2026-12-28; D-389). WHY: (1) "Name as a field (CEH18 now)": the open-dune well Figures 4 and 5 plot (48_07's pick) is also the well Figure 1 (48_08) draws in bold - SITE_MAP_NAMED_WELLS lost its hard-coded "d8" and site_map() is drawn after water_budget_fig() with the pick appended - and a text key site_map_figure_well records it, so a check can hold the prose, the captions and both figures to one well. (2) "beta_3 against floor depth (~0.79)": Paper M Section 4.7.2 quoted modelab_corr_alpha_beta_3_B_median_all (0.96) as the trade-off between beta_3 and the floor, but that key correlates the CODE's intercept, alpha = beta_3 x (d + DRAINAGE_DATUM), a different quantity whose correlation is largely built in. model_ab_diagnostics() now also carries, per well, the correlation of the beta_3 and floor-level estimates (corr_beta_3_floor_B; delta method from fit_ssm's own covariance: floor d = alpha / beta_3 - DRAINAGE_DATUM, the level, negative below ground), and the report gains modelab_corr_beta_3_floor_B_median_all, _n_positive_all and _n_all. A correction of the quantity the sentence names, from the same fit, not a new analysis; the old key is kept for continuity. No other key moves. Was "1.46.0"  # 2026-12-27 (D-387; Martin, 27 Dec: "I prefer to actually interpolate the values across the 1 month dry gap ... Otherwise, I approve of your recommendations"). WHY: under D-387 a month Script 01 filled - a missed visit or a one-month dry spell, observation state "interpolated" - is fitted as a level by every fit but never scored. Every score here now skips it: _free_run_nse and _spun_run_nse (the split test in every form, 48_07, the floor-depth sweep, the censored split check), 48_12's window NSE and 48_13's bias and window NSE (model_utils.drop_filled / is_filled). The fits still read the filled months; the 25 one-month dry spells Script 01 capped at the pipe bottom under D-378 now carry the uncapped straight line and are read as levels. Was "1.45.0"  # 2026-12-27 (changelog 2026-12-27m; Martin, 27 Dec, option (b): "measure whether the split test's handling of dry months matters"). WHY: under D-281 the fits behind the hindcasts and projections (Script 03) enter a dry month as a censored observation, level below the dipwell's bound, while the published split test fits and scores only the months read, by OLS. split_censored_check() refits the fixed-floor (A) and fitted-floor (B) forms on each side, forward and reverse, with the side's dry months censored (fit_ssm(..., dry_bound=dry_bounds(well)) cut to the side, the bound rule of Script 03 / D-281), runs each freely across the other side and scores it on the months the published test scores. The TLM, the water budget and Pastas stay uncensored (fit_ssm_censored takes no fixed_beta_3; Pastas is fitted its own way). Materiality fixed before the first run, as the Pastas check: a median NSE moving by more than 0.02 (SPLITCENS_MATERIAL_NSE) or a reversed ordering (B over A, B over T). New 48_15_split_censored.csv (paths.OUT_48_SPLIT_CENSORED) and modelab_nsecens_* keys. Additive: the published split columns and keys do not move. Was "1.44.0"  # 2026-12-27 (changelog 2026-12-27i; Martin 2026-12-27 "apply all as drafted", Gemini review of the Paper M JoH version, items C and G1). WHY: (C) Figure B1 is drawn on PASTAS_FIGURE_BASIS = "full_record", but its legend said "not identified on the window"; it now names the figure's basis. (G1) Paper M said the fitted floor lies "near its mean"; it lies below the mean level at nearly every well, so floor_depth_sweep() keeps each well's mean level (wt_mean_m in 48_14_floor_depth_wells.csv) and emits, per basis, floordepth_mean_level_m_median, floordepth_floor_minus_mean_m_median, floordepth_n_floor_below_deepest and floordepth_n_floor_above_mean. Additive: no existing key moves. Was "1.43.0"  # 2026-12-27 (changelog 2026-12-27c; Martin 2026-12-27, weighing Figure 4 as the graphical abstract; coordinator: "a landscape, simplified Figure 4 from the same script and data that draw Figure 4 ... No well name or site name"): graphical_abstract_fig4() draws 50_63b_graphical_abstract_fig4.png (paths.OUT_48_GRAPHICAL_ABSTRACT_FIG4), graphical-abstract candidate B, a separate submission file in no ODT, from water_budget_fig()'s own frame (48_12): the observed level and the four free runs at 48_12's well, the comparison window shaded, under a strip of rainfall and Thornthwaite PET (GA4_FORCING_STRIP); landscape, type for 13 cm, one legend, titled "One well, run freely from its first reading", no well or site name and no NSE. Figure only; no number moves. Was "1.42.0"  # 2026-12-26 (Martin 2026-12-25, coordinator card PM137-fig6: Paper M Figure 6 redrawn at D8, one panel, panel (b) 2010-2026 and the wells-read count dropped; D-385, one continuous run per well, which 48_13 already was): open_dune_mean_1930() is replaced by well_run_1930(), which runs the four forms of 48_12 (water budget, TLM, fixed floor 3.7 m, fitted floor; the same comparison-window coefficients, starts and house styles) once, from December 1930 to the cutoff, at 48_12's well (D8, the open-dune well of 48_07) and draws 48_13_open_dune_mean_1930.png as ONE panel with the comparison window shaded (the file names are kept so the figure register and Paper M's picture slot stay put). 48_13_open_dune_mean_1930.csv is the well's series (well, observed_m, <form>_m, <form>_nse_window, starts, coefficient sources). Report keys: mean1930_well and mean1930_nse_window_<form> are new; mean1930_bias_<form>_m, mean1930_max_<form>_m and mean1930_min_<form>_m now describe D8 (values MOVE; no document cites them); mean1930_n_wells_observed and mean1930_n_wells_<form> are retired (no document cites them). No other key moves. Was "1.41.0"  # 2026-12-23 (Martin approved the redraw of Paper M Section 3.2's floor-depth figure): 48_14_floor_depth.png is drawn on the comparison window (FLOOR_FIG_BASIS = "comparison_window", COMPARISON_WINDOW_START to REFERENCE_CUTOFF_DATE, 98 months; both bases still computed, written and keyed), the 3.7 m fixed floor still marked; the range of levels read is shaded clearly (darker over the median well's range, lighter down to the deepest level read at any well on the figure's basis, whose depth is drawn dotted and labelled, as are the fixed and fitted floors); panel (b) is named as the fixed-floor model's drainage at each trial floor depth and gains the traditional linear model's constant drainage (-alpha; fit_ssm intercept, beta_3 held at 0, as Script 08 defines it) as a horizontal line and the fitted-floor model's drainage (beta_3 x mean height above its fitted floor, as 48_04 drainage_m_month_B) as one point at the median fitted floor depth (base_depth_B_m_median), both medians over wells, both refitted in floor_depth_sweep on the same wells, record and fitter as the sweep; the legend says "fixed-floor model", "traditional linear model (constant drainage)", "fitted-floor model" and sits below the panels. 48_14_floor_depth_wells.csv gains tlm_drainage_mm_month, fitted_floor_drainage_mm_month and fitted_floor_depth_refit_m (appended); new keys floordepth_{tlm_drainage_mm_median,_q25,_q75, tlm_n_wells, fitted_floor_drainage_mm_median,_q25,_q75, fitted_floor_n_wells, fitted_floor_depth_refit_m_median}_{full,cw} and floordepth_fig_basis_comparison_window (1); floordepth_fig_basis_full_record moves 1 -> 0 (the basis flag). No other key moves. Was "1.40.0"  # 2026-12-23 (changelog 2026-12-23a). Two Paper M figures. (1) Martin, on Figure 2, the site map: "I think all the wells need a name label": site_map() (48_08) labels every reference well, in small type, by _well_labels' fixed greedy placement (8 directions at three distances, scored against every marker, ring, Ranwell site, the legend, the labels already placed and the map edge; a thin leader where a label sits away from its well; the same placement every run, W145); the wells the text names (SITE_MAP_NAMED_WELLS, 1.29.0) stay bold and a point larger; unnamed wells whose markers all but coincide share a label (the T41 transect reads "T41A-D"; NW1, NW2; NW4, NW4B; CEH9, CEH39), and WMC4, 1 m from NW13, is written after it ("NW13 / WMC4"). (2) Martin, on Section 3.2's 3.7 m floor: "should we have a figure here.. where is it!": floor_depth_sweep() refits the fixed-floor model at every floor depth of the datum sweep (config DATUM_SWEEP_MIN_M to DATUM_SWEEP_MAX_M by DATUM_SWEEP_STEP_M) at every reference well, on the full record and the comparison window, by model_ab_diagnostics' fitter, and records the in-sample free-run NSE, the R2 of the monthly changes, beta_3 and the drainage the model computes; 48_14_floor_depth_wells.csv, 48_14_floor_depth.csv and 48_14_floor_depth.png (FLOOR_FIG_BASIS, the full record: median NSE and drainage against floor depth with the interquartile band, the 3.7 m floor grey dashed, the fitted floor's median zero-drainage depth green, the levels read shaded); keys floordepth_*_{full,cw}. Identity check: the full-record sweep at DRAINAGE_DATUM is 48_04's beta_3_A. Additive: no existing value moves. Was "1.39.0"  # 2026-12-22 (Martin: "yes, build the Table 2 figure and refit Figures 4 and 5"; his rule, "If we are just using the record from 2018, then that's what we should show"): 48_12 (D8) and 48_13 (the open-dune mean from 1930) are drawn on each well's comparison-window coefficients (COMPARISON_WINDOW_START to REFERENCE_CUTOFF_DATE, the 98 months the hindcasts, the projections and Tables 2 and 3 use), read by window_coefficients() from the stores those read - the fitted floor from 03_16, the fixed floor from 03_master_data *_model_a, the TLM and the water budget from 08_perwell_nse (Script 08's fits; at a well Script 08 does not benchmark, fit_ssm on the window as Script 39's tlm_fit/wb_fit) - no longer refitted on RECORD_FIT_START to the cutoff. Starts unchanged: 48_12 every form from the first reading of 2010; 48_13 the floors at their own equilibrium, the TLM and the water budget at the well's mean observed level, now over the comparison window (their fit window, as Script 39 starts them). Both figures shade the comparison window; the CSVs gain each form's NSE over the window (48_12) and the coefficient source; report keys wbfig_* and mean1930_* (the fit window, the well, each form's NSE, wells run, mean bias over RECORD_FIT_START to the cutoff and the run's extremes). The figures' values MOVE; no existing report key moves. Was "1.38.0"  # 2026-12-22 (Martin: "approve both, add the recession rows"): the well-set summary 48_06 gains each form's recession time -1/ln(1 - beta_3), computed per well from the comparison-window beta_3 that beta_3_B and beta_3_A summarise (03_master_data beta_3_drainage, beta_3_drainage_model_a) and summarised over the set - columns recession_{B,A}_months, _min, _max and n_recession_{B,A} (wells with 0 < beta_3 < 1; the rest excluded) appended after every existing column; keys wellset_recession_{B,A}_months[_min|_max]_<set> and wellset_n_recession_{B,A}_<set>, for Paper M Table 3. Additive: no existing value moves. Was "1.37.0"  # 2026-12-22 (Martin: "Think we should show the fitted against the average observed records"; asked which, "From 1930"): open_dune_mean_1930() draws 48_13_open_dune_mean_1930.png - at every open-dune well (utils/well_sets.py) the water budget, the TLM and the fixed- and fitted-floor models fitted on RECORD_FIT_START to the cutoff as water_budget_fig fits them and run free from the first month of the climate record, started as Script 39 starts each form (the floors at their own equilibrium, equilibrium_depth; the TLM and water budget at the well's mean observed level over the fit window), averaged across the wells month by month against the mean observed level; 48_13_open_dune_mean_1930.csv holds the means, the wells counted and each form's start. Figure and CSV only; no number moves. Was "1.36.1"  # 2026-12-21 (Martin: "should we also run a fitted and fixed floor model too?"; "2b sould be a seperate figure"): 48_12 is its own figure at D8 only, with rainfall and PET by Thornthwaite, Oudin and Penman-Monteith above the observed level and the free runs of the water budget, the TLM and the fixed- and fitted-floor models; the read of Script 50e's OUT_50_PET_ALT is guarded (50e runs later). Figure and CSV only; no number moves. Was "1.36.0"  # 2026-12-21 (Martin, Paper M v1_119: "we need a gant chart of well records"; "just show the water budget and wells from 2010 to 2026"): record_chart() draws 48_11_well_records.png, every reference well's monthly record from RECORD_FIT_START to the cutoff by well group, read, dry and not read, with the split marked (48_11_well_records.csv: first month read, months read, months read before the split); water_budget_fig() draws 48_12_water_budget.png (Martin: "fig 2b should have the tlm as well and only the open dune ... rain and PET ... the 3 ET models"): rainfall and PET by Thornthwaite, Oudin and Penman-Monteith above the observed level and the free runs of the water budget and the TLM at Figure 3's open-dune well, fitted on 2010 to the cutoff and run from the first reading (48_12_water_budget.csv). Figures and their CSVs only; no number moves. Was "1.35.0"  # 2026-12-21 (Martin, Paper M review note b0025: "the pre 2018 records are of uneven length as the wells were installed on different dates"): data_sources() also reports when each reference well was first read - refnet_n_wells_first_by_fit_start, _in_fit_start_year and _after_fit_start_year (first reading by RECORD_FIT_START, later in its year, after its year), refnet_latest_first_month and refnet_n_wells_latest_first_month - and the months read before MODEL_AB_SPLIT_DATE (refnet_presplit_months_total, _min, _median, _max). Additive. Was "1.34.0"  # 2026-12-21 (Martin, Paper M Section 3: "fit the pure water budget model as well"): the split test scores form W, the water budget - the TLM without its constant (fit_ssm intercept=False, fixed_beta_3=0), fitted on the same side by the same fitter and run freely from the test side's first reading; columns nse_{fwd,rev}_W appended after every existing column; the well-set summary appends nse_{fwd,rev}_W, n_neg_{fwd,rev}_W and the water budget's comparison-window beta_1_W, beta_2_W (Script 08 2.8.0); keys modelab_nse_{fwd,rev}_W_median_all, modelab_nse_{fwd,rev}_W_n_negative_all and wellset_*_W_*. Additive: no existing value moves. Was "1.33.0"  # 2026-12-21 (check_all value_ledger collision): the report key for the station's distance to the reference network's mean position is raf_valley_distance_refnet_km, no longer raf_valley_distance_km, which Script 00 emits for a different distance (to the site map's centre; Paper M binds that one). No value moves. Was "1.32.0"  # 2026-12-20 (Martin, Paper M Table 1: "approve the Table 1 cells, bind 16 km"): 48_09 prints "one station" for the RAF Valley rows, "Wales" for UKCP18 and the LiDAR DTM's flight years (config LIDAR_DTM_FLOWN_*); report keys raf_valley_distance_km (station to the reference network's mean position) and raf_valley_distance_n_wells. Additive. Was "1.31.0"  # 2026-12-20 (Martin, Paper M v1_109: "make Oudin a pipe line step and show me how Oudin calcs Et"): oudin_check() runs Paper M's split test and the UKCP18 summer fall under Oudin et al. (2005) PET beside Thornthwaite (48_10_pet_oudin.csv, _monthly.csv, .png; keys pet_oudin_*, pet_thorn_*). No existing key moves. Was "1.30.0"  # 2026-12-20 (Martin, Paper M v1_109: "use identified"): wellset_n_beta3_identified_A_<set>, the fixed floor's count of beta_3 p < 0.05 (Paper M §4.6 "3 of the 9", until now typed). Additive. Was "1.29.0"  # 2026-12-20 (Gemini review of v1_108; Martin: "please address"): the site map (48_08) labels the wells Paper M names (CEH13, CEH14, CEH20, NW6, NW9, NW11, NW13, WMC3, D8), no longer WMC1 and CEH34, and its legend gains the site boundary. Figure only; no number moves. Was "1.28.0"  # 2026-12-20 (Martin: "keep the 66, describe them on the 2010 record"): data_sources() also counts each reference well's months read from config.RECORD_FIT_START to config.REFERENCE_CUTOFF_DATE (the levels as load_inputs gives them, so the months the fits read); report keys refnet_record_first_month, refnet_record_last_month, refnet_record_months_total, refnet_record_months_min, refnet_record_months_median and refnet_record_months_max. Additive: no existing key or file moves. Was "1.27.0"  # 2026-12-20 (Martin: "approve the restructure"): data_sources() writes 48_09_data_sources.csv, Paper M's data-sources table (Table 1): each record's period and well count, from the report keys of the scripts that load it (01, 39, 44, 01b), the MIDAS Open hourly files' years and well_metadata's ground-level source at the reference wells; report keys midas_weather_first_year and midas_weather_last_year. Additive: no existing key or file moves. Was "1.26.0"  # 2026-12-18 (D-378; Martin: "treat the 5 as missed and cap the 24"): load_inputs() blanks only dry_inferred cells; a recorded one-month dry spell is read as Script 01 1.33.0 writes it (bridged and capped at the pipe bottom, or a missed visit), so this split test and Script 50b's read the same levels. Was "1.25.0"  # 2026-12-17 (Martin, Paper M v1_99 review, item 1.2: "use CEH20 for Figure 3"): split_free_run() picks its wells from this script's own split test - in the open dune and the main forest, the well whose forward fitted-floor NSE lies nearest its set's median (main forest: CEH20, the median of 9; open dune: WMC1) - not from Script 08's in-sample free-run pick (which chose CEH34, the main forest's in-sample median but 0.38 forward). 48_07 gains n_in_set, set_median_nse_fwd_B and the rule. The figure takes Figure 4's (50_56) styling: observed black, the fitted-floor model green #1f7a4d solid, the fixed floor grey dashed, the TLM orange dotted; true minus signs; "main forest" lower case. Figure and 48_07 only; no report key moves. Was "1.24.0"  # 2026-12-17 (Martin, Paper M v1_98: "approve, add the fields"): report keys pastas_a_max_days, pastas_beta3_min_implied and pastas_n_at_a_cap_/pastas_wells_at_a_cap_<basis> - Pastas's own cap on the response time and the beta_3 floor it implies. Additive: no existing key moves. Was "1.23.0"  # 2026-12-17 (audit A7(a); Martin 2026-12-17: "update the paper M keys"): the well-set summary 48_06 gains the min and max over each set's wells of every coefficient it gives as a median (Model B, Model A and the TLM, comparison window), with wellset_{coef}_{min,max}_{set} keys, so Paper M's Table 3 gives the main forest as a range (its Section 5.2: "reported as a range, never as a median"). Additive: no existing key moves. Was "1.22.0"  # 2026-12-16 (Martin, Paper M card paperM-v176-wording, "Approve all (B, C, D)"; D: "green is close to grey"): the well-group palette of the site map (48_08) and 48_01 gives the coastal forest blue #2c7fb8 (was light green #7fb07f) and the other forest purple #8e44ad (was grey-green #9aa58f); open dune and main forest unchanged. Figure only; no number moves. Was "1.21.0"  # 2026-12-15 (D-374; Martin: "fix Script 48's interpolated values"): load_inputs() blanks every dry-state cell of 01_wells_all (the interpolated values in dry_recorded cells were read as levels by the split fits and their scores, against D-281). The split stays on read months only. Was "1.20.0"  # 2026-12-10 (Martin, audit A9b: "do both - model-free panel and lower bounds"; Paper 1 Figure 14): the model-free e-folding time comes from utils/model_utils.model_free_efold (moved there, unchanged, so Script 18 draws Figure 14 panel (a) from the same function), and the Pastas recession e-fold is summarised by cluster on the full record - pastas_efold_full_median/min/max_C{1..5} over cluster-level wells, and pastas_efold_full_c4_min_minus_open_max (the Main Forest's fastest well less the open dune's slowest; positive = every Main Forest well is slower). Additive: no existing key moves. Was "1.19.0"  # 2026-12-10 (D-362; Martin: "build the map as v1_73"): site_map() draws 48_08_site_map.png, Paper M's site map - the reference wells by well group, the 2017 clearfell, the forest boundary, the 1989-96 wells ringed (39_01) and Ranwell's three headline sites (44_04 headline, placed by 43_01). Figure only; no number moves. Was "1.18.0"  # 2026-12-10 (D-362; Martin: "please fix figure 1's legend"): 48_01_pastas_vs_ssm.png colours the wells by Paper M's well groups (utils/well_sets.py: open dune, coastal forest, main forest, other forest), not by cluster, and names the form as D-342 does (fitted-floor model, not "SSM - Model B"); the panel titles, which ran into each other, are shortened and the median ratio given its own line. Figure only; no number moves. Was "1.17.0"  # 2026-12-10 (D-373; Martin: "Add the coefficients for the fixed floor and the TLM"): the well-set summary 48_06 gains the per-set medians of Model A's coefficients (03_master_data *_model_a) and the TLM's (Script 08 2.7.0, 08_perwell_nse TLM_*), all on the comparison window, with wellset_{beta_1,beta_2,beta_3}_A_*, wellset_{beta_1,beta_2}_T_* and wellset_alpha_T_mm_* keys, for Paper M Table 4. Additive. Was "1.16.0"  # 2026-12-09 (D-373; Martin 2026-12-09 in chat, "yes, add it to Script 48 and the paper", on his question "when we do the split ... shouldn't we also spin that from 1930 to test it?"): the split test is scored a second way beside the published one, which does not move. Each form fitted on one side (the same fit) is also run from the first month of the climate record at its own equilibrium - utils/hindcast_utils.hindcast_well and equilibrium_depth, exactly as Script 39 spins up the 1989-96 hindcast, the climate's one missing month dropped as Script 39 drops it - and scored on the same test months. Columns nse1930_{fwd,rev}_{A,B,M}; keys modelab_nse1930_{fwd,rev}_{A,B}_median_all, modelab_nse1930_{fwd,rev}_share_B_better_all and modelab_nse1930_max_median_shift_all (the largest change, either direction, either form, of the median against the published start-from-first-reading median). The TLM has no equilibrium and is not spun up. Additive. Was "1.15.0"  # 2026-12-09 (D-373; Martin 10:08Z on card question-2026-12-09-paperM-fig2, option 1: "Redraw Figure 2 as the split-sample forecast (fitted before 2018, run free from 2018), same two wells: it shows the drift the paper argues from"): 48_07_split_free_run.png and 48_07_split_free_run_wells.csv - at the wells 08_lcsc_06_free_run_wells.csv names, the TLM, Model A and Model B fitted before MODEL_AB_SPLIT_DATE exactly as the split test fits them and run free after it. _free_run_series() is the free run _free_run_nse() always made, returned; the NSE is computed from it unchanged. The figures' labels name the forms as D-342 does (fixed-floor, fitted-floor; Martin 2026-12-09: "Its the model A and b labels I thought we had dropped"). Additive: no number moves. Was "1.14.0"  # 2026-12-08 (D-373; Martin: Paper M compares "the Pastor's SSM model B ... the old model A, or the TLM, and how good their forecasting abilities are"): the split-sample test scores the TLM too - form T, Model B with beta_3 held at 0 (fit_ssm fixed_beta_3=0, as Script 08 defines the TLM), free-run with its alpha as drift; columns nse_{fwd,rev}_T; the well-set summary (48_wellset_summary) adds the A and T split medians and the T negative counts, with wellset_* keys. Additive: no A, B or M value moves. Was "1.13.0"  # 2026-12-03 (J-40, D-362; Martin: "Have paper M cluster free"): wellset_summary() - per-well medians (Model B coefficients, drainage share, mean-reversion times, split-sample NSE, beta_3 identified count) over all wells, land cover and the two named forest sets of utils/well_sets.py; 48_06_wellset_summary.csv and wellset_* report numbers, Paper M's Tables 1/4 and its main- and coastal-forest numbers. Additive: no existing key moves. Was "1.12.0"  # 2026-11-27 (D-349 (1), A3; D-348): every fit states its window. The full_record basis is
#   D-347's record: Pastas is solved from tmin = RECORD_FIT_START and Model B refitted with start=RECORD_FIT_START, so
#   the two codes see the same 2010-26 months, and fit_start says so. The A/B/M diagnostics, the lag-1 memory statistic
#   and the split tests run on the record cut at RECORD_FIT_START: forward trains 2010-17, the reverse test scores
#   2010-17 (start=None on the split fits: the caller lays out the side). Per-cluster agreement rows and report
#   medians are over cluster-level wells (In_Cluster_Level); "all" and "identified" keep every well.
# 1.11.0  # Hollingham (2026) - 2026-11-23 (J-26, D-334). Figure 48_01 (Paper M Figure 1) drops the hollow
#   Model A series: the figure's job is the code check against Model B, and Model A "for comparison" is not one of
#   D-334's three jobs. The axis label and the note cell no longer mention Model A. 48_01's CSV and every report number
#   are unchanged (the ssmA_* columns stay as data).
# 1.10.0  # Hollingham (2026) - 2026-11-23 (J-31). Emit-only: 48_report_numbers.csv gains
#   modelab_split_date, the ISO date of config.MODEL_AB_SPLIT_DATE, so the documents' "split at January 2018" is
#   a date field (field_sync 1.3.0). No other output moves.
# 1.9.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). Script 03 1.31.0 writes Model B in the
#   unsuffixed coefficient columns of 03_master_data and 03_15, and Model A beside them as *_model_a. The ssmA_*
#   columns of 48_01 (and the ssmA rows of 48_02) read those *_model_a columns (beta_*_model_a, Model_R2_model_a;
#   03_15 R2_model_a), so Model A stays Model A; ssmB is unchanged (03_16 and the full-record fit here). 48_01's
#   schema is unchanged.
# 1.8.0  # Hollingham (2026) - 2026-10-27 (Martin 02:47 "Add the 3 spearman p values"). modelab_rho_datum_mhw_vs_*:
#   Spearman rho (and p) of each well's depth to MHW against beta_3 at the MHW datum, beta_3 at the network datum and the
#   model-free e-folding time, so Paper M §5.5 can show the anchored datum carries the topography into beta_3. Additive.
# 1.7.0  # Hollingham (2026) - 2026-10-12 (D-259; Martin 23:19 "lets go ahead"). The drainage share
#   of losses by cluster under all three forms: modelab_drainage_share_B_median_C{n}, and the 10th/90th
#   percentiles modelab_drainage_share_{A,B,M}_p{10,90}_C{n} and _B_p{10,90}_all, for Paper M Table 3. Additive.
# 1.6.0  # Hollingham (2026) - 2026-10-10 (T-119, D-255). The model-free reversion time
#   gains four estimates BESIDE the published one, which does not move (Paper M binds five of its keys):
#   (1) detrended - each well's monthly level fitted jointly to twelve calendar-month means and one
#   linear trend, the residual's lag-1 autocorrelation; (2) noise-corrected - rho2/rho1 (D-109's
#   Yule-Walker ratio) on both anomaly series; (3) SGI-style - the detrended anomaly divided by its
#   calendar month's standard deviation; (4) a sign split - a(t+1) = r*a(t) + d*a(t)*[a(t) < 0] through
#   the origin, wet and dry carry-over and the p of d, skipped below ASYM_MIN_PAIRS of either sign.
#   Columns into 48_04, modelab_* keys into the report numbers. Martin 2026-10-10 17:06: 24 pairs,
#   p < 0.05, linear trend only, SGI as a fifth estimate; no yearly split (D-190, D-216, D-221).
# 1.5.1  # Hollingham (2026) - 2026-10-02 (D-231). daily_stresses() calls the shared
#   utils/pastas_utils.spread_daily() (moved there unchanged for Script 50 E8); outputs identical.
# 1.5.0  # Hollingham (2026) - 2026-10-01 (D-217). A third form beside Model A
#   and Model B in 48_04: Model A with each well's datum at its own depth to mean high water
#   (ground_elev_m from 01_well_elevations less tide_mhw_m from 01b's report numbers; columns and
#   report numbers tagged M). Martin: "reviewers cant argue the choice of datum on physical
#   grounds ... using MHW does this sharpen the water balance, does it make the aquifer memory and
#   hindcast worse?" Same fits, same split, same free run; the A and B columns and numbers do not move.
# 1.4.0  # Hollingham (2026) - 2026-10-01 (D-217). Model A against Model B on four
#   counts, into 48_04_model_a_b_diagnostics.csv and the report numbers (Martin: "we need the fourth
#   reason, otherwise other researchers will ask, why not use model b to determine the datum"):
#   (1) SPLIT-SAMPLE: each form fitted (shared fit_ssm) on the months before
#   config.MODEL_AB_SPLIT_DATE and free-run (shared simulate_ssm; Model B as Model A at its fitted
#   base D - alpha/beta_3, which is the same recurrence) over the months after, from the first
#   reading there, and the reverse; NSE on the observed months. (2) MODEL-FREE MEMORY: the e-fold
#   time of the lag-1 autocorrelation of the observed deseasonalised monthly level, beside each
#   form's -1/ln(1 - beta_3). (3) IDENTIFICATION: the correlation of the beta_2/beta_3 estimates in
#   each form and of alpha/beta_3 in Model B (fit_ssm(with_corr=True)). (4) LOSS PARTITION each form
#   implies: drainage beta_3 * mean(h_disp_prev) (minus alpha in B) against atmospheric draw
#   beta_2 * mean(PET). Full record, reference wells. Pastas is not needed for any of it.
# 1.3.0  # Hollingham (2026) - 2026-09-24. Martin: "the C4 well records are longer
#   than 100 months". Two bases per well: comparison_window (the report's per-well
#   basis, Model A from 03_master_data and Model B from 03_16) and full_record (Model
#   A from 03_15, Model B fitted here with fit_ssm_intercept, Pastas on every month).
#   48_01 is long (well x basis), 48_02 and the report numbers carry both (full-record
#   keys suffixed _full), the figure shows config.PASTAS_FIGURE_BASIS. On the full
#   record six of the nine C4 wells identify and the two codes agree there.
# 1.2.0  # Hollingham (2026) - 2026-09-24. Martin: the figure must be portrait,
#   and C4's divergence is not the canopy. Per-well identifiability flag: a Pastas
#   response time longer than PASTAS_IDENT_EFOLD_WINDOW_FRAC of the fitted months,
#   or with a relative SE above PASTAS_IDENT_MAX_REL_SE, is not identified on the
#   window (gain, response time and base level trade off; C4 is where it bites);
#   the agreement table gains an "identified" group, the report numbers carry both
#   groups and the per-cluster counts, the figure is 4 x 2 portrait at text width
#   with the unidentified wells crossed and the panel statistics on the identified
#   set. Same fits, same numbers.
# 1.1.0  # Hollingham (2026) - 2026-09-24. Martin: "no beta_3 comparison" -
#   the figure and the agreement table now carry beta_1, beta_2, beta_3 as well as
#   Pastas's native four, with Pastas's parameters converted exactly to the SSM's
#   coefficients (beta_3 = 1 - exp(-1/a), beta_1 = gain*beta_3, beta_2 = -f*beta_1);
#   three synthetic ratios more in the report numbers. Same fits, same numbers.
# 1.0.0  # Hollingham (2026) - 2026-09-24. First issue (Martin: "lets
#   implement the pastas check"; default tier, Model A and Model B both compared).
#   Pastas 2.0: stress models take the Model as their first argument; the noise
#   model is added with ArNoiseModel(model=ml), which registers itself (add_noisemodel
#   is deprecated and goes in pastas 2.4). No output of any
#   other script changes.

import argparse
import sys
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
from scipy import stats as scipy_stats                        # noqa: E402

from utils.pastas_utils import spread_daily  # noqa: E402
from utils.paths import (                                     # noqa: E402
    DIR_48, INT_LOCATIONS, OUT_48_PER_WELL, OUT_48_AGREEMENT, OUT_48_SYNTHETIC, OUT_48_FIG, OUT_48_REPORT_NUMBERS,
    OUT_48_MODEL_AB, OUT_48_WELLSETS, OUT_48_SPLIT_FREE_RUN_FIG, OUT_48_SPLIT_FREE_RUN, OUT_08_PERWELL_NSE,
    OUT_48_SITE_MAP, OUT_48_SITE_MAP_PM, OUT_48_RECORD_CHART_PM, OUT_48_FLOOR_DEPTH_FIG_PM, OUT_48_FIG_PM, OUT_48_RECORD_CHART, OUT_48_RECORDS, OUT_48_WATER_BUDGET_FIG, OUT_48_WATER_BUDGET, OUT_48_GRAPHICAL_ABSTRACT_FIG4, OUT_48_OPEN_DUNE_MEAN_1930_FIG, OUT_48_OPEN_DUNE_MEAN_1930, DATA_WELL_METADATA, DATA_KML_FEATURES, DATA_CLEARFELL, OUT_39_PER_WELL, OUT_39_SERIES, OUT_44_METRICS, OUT_43_SITES,
    INT_WELLS_ALL, INT_WELLS_CLEAN, INT_CLIMATE, INT_MASTER_DATA, INT_OBSERVATION_STATES, OUT_03_MODEL_B_PERSISTENCE,
    OUT_03_PER_WELL_WINDOW_SENS, INT_WELL_ELEVATIONS, OUT_01B_REPORT_NUMBERS,
    OUT_01_REPORT_NUMBERS, OUT_39_REPORT_NUMBERS, OUT_44_REPORT_NUMBERS, MIDAS_WEATHER_DIR, OUT_48_DATA_SOURCES,
    OUT_48_OUDIN, OUT_48_OUDIN_MONTHLY, OUT_48_OUDIN_FIG,
    OUT_48_FLOOR_DEPTH, OUT_48_FLOOR_DEPTH_WELLS, OUT_48_FLOOR_DEPTH_FIG,
    OUT_48_SPLIT_CENSORED,
)
from utils.config import (                                    # noqa: E402
    DRAINAGE_DATUM, DAYS_PER_MONTH, PASTAS_RESPONSE, PASTAS_WARMUP_YEARS,
    PASTAS_IDENT_EFOLD_WINDOW_FRAC, PASTAS_IDENT_MAX_REL_SE, PASTAS_FIGURE_BASIS,
    HEADLINE_LAG, CLUSTER_LABELS, CLUSTER_COLOURS,
    MODEL_AB_SPLIT_DATE, MODEL_AB_MIN_TEST_MONTHS,
    ASYM_MIN_PAIRS, ASYM_ALPHA, MONTHS_PER_YEAR,
    RECORD_FIT_START, UKCP18_SCENARIOS, REFERENCE_CUTOFF_DATE, COMPARISON_WINDOW_START,
    RECORD_START_DISPLAY, LCSC_DATA_LIMIT, SUMMER_DRY_CLIMATE_MONTHS, RAF_VALLEY_LAT_DEG,
    RAF_VALLEY_OSGB_E, RAF_VALLEY_OSGB_N, LIDAR_DTM_FLOWN_FIRST_YEAR, LIDAR_DTM_FLOWN_LAST_YEAR,
)
from utils.render_utils import MPL_DEFAULTS                   # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.model_utils import fit_ssm_intercept, fit_ssm, simulate_ssm, model_free_efold   # noqa: E402  (1.20.0)
from utils.model_utils import dry_bounds   # noqa: E402  (1.45.0: the censored split check, D-281)
from utils.model_utils import drop_filled, is_filled   # noqa: E402  (1.46.0, D-387: filled months never scored)
from utils.hindcast_utils import hindcast_well, equilibrium_depth   # noqa: E402  (1.16.0)
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.config import OPEN_SET_NAME, OPEN_SET_LAND_COVER, OPEN_SET_FIRST_READ_BY   # noqa: E402  (1.50.0, D-392)
from utils.well_sets import open_set_wells, open_set_edge_flags   # noqa: E402  (1.50.0, D-392)
from utils.console_utils import (                             # noqa: E402
    banner, done, info, phase, result, saved, step, track, warn,
)

# The four quantities compared, with the SSM columns they are read from.
QUANTITIES = ("beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage",
              "gain", "efold_months", "f_evap", "base_level_m")
BETAS = QUANTITIES[:3]
FITS = ("pastas", "pastas_ar1")


# ──────────────────────────────────────────────────────────────────────────────
# Inputs
# ──────────────────────────────────────────────────────────────────────────────
def load_inputs():
    lev = pd.read_csv(INT_WELLS_ALL, index_col=0)
    lev.index = pd.to_datetime(lev.index)
    # 1.21.0 (D-374): a month a well was found dry is not a reading. 01_wells_all carries interpolated values in
    # some dry_recorded cells (29 at the reference wells), which the split fits and their scores read as levels;
    # D-281 retired exactly that. Blank every dry-state cell (recorded or inferred) before anything is fitted or
    # scored. The split test stays on read months only (D-281 tier 2); it is not censored here.
    _st = pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
    _st.columns = [str(c).lower() for c in _st.columns]
    _blanked = 0
    for c in lev.columns:
        k = str(c).lower()
        if k in _st.columns:
            # 1.26.0 (D-378): only inferred dry months are blanked. A recorded one-month dry spell now carries Script
            # 01's bridge capped at the pipe bottom (or, where the dry record is doubtful, is a missed visit), as
            # every other reader of the levels sees it.
            _dry = _st.index[_st[k].isin(("dry_inferred",))].intersection(lev.index)
            _blanked += int(lev.loc[_dry, c].notna().sum())
            lev.loc[_dry, c] = np.nan
    info(f"dry-state cells blanked before fitting (D-374): {_blanked} value(s)")
    cl = pd.read_csv(INT_CLIMATE, index_col=0)
    cl.index = pd.to_datetime(cl.index)
    master = pd.read_csv(INT_MASTER_DATA)
    mb_all = pd.read_csv(OUT_03_MODEL_B_PERSISTENCE)
    mb = mb_all[mb_all["level"] == "well"].copy()
    mb["_n"] = mb["well"].astype(str).apply(normalize_well_name)
    master["_n"] = master["Name_Original"].astype(str).apply(normalize_well_name)
    lev_cols = {normalize_well_name(c): c for c in lev.columns}
    ws = pd.read_csv(OUT_03_PER_WELL_WINDOW_SENS)
    ws = ws[ws["basis"] == "full_record"].copy()
    ws["_n"] = ws["Name_Original"].astype(str).apply(normalize_well_name)
    return lev, lev_cols, cl, master, mb.set_index("_n"), mb_all, ws.set_index("_n")


def daily_stresses(cl: pd.DataFrame, first_head: pd.Timestamp):
    """The monthly P and PET totals spread evenly over each month's days (m/day),
    from PASTAS_WARMUP_YEARS before the first head to the end of the climate record.
    A stress stamped YYYY-MM-01 is the total for that month (Script 01 convention).
    1.5.1: the spreading is utils/pastas_utils.spread_daily(), shared with Script 50 E8."""
    start = pd.Timestamp(year=first_head.year - PASTAS_WARMUP_YEARS, month=1, day=1)
    return spread_daily(cl, start)


# ──────────────────────────────────────────────────────────────────────────────
# The fits
# ──────────────────────────────────────────────────────────────────────────────
def _rfunc(ps):
    try:
        return getattr(ps, PASTAS_RESPONSE)()
    except AttributeError as exc:
        raise ValueError(f"config.PASTAS_RESPONSE = {PASTAS_RESPONSE!r} is not a Pastas "
                         "response function") from exc


def fit_pastas(ps, head: pd.Series, P: pd.Series, E: pd.Series, name: str,
               noise: bool, tmin=None, tmax=None) -> dict:
    """One Pastas fit: linear recharge R = P + f·E through the configured response,
    plus a constant, on [tmin, tmax] — the window Script 03's per-well fits used, so
    the three models see the same months. Parameters converted to per-month units."""
    import warnings
    with warnings.catch_warnings():
        # D-155: named, not blanket. This wrapped the ENTIRE Pastas solve, which is exactly
        # where non-convergence announces itself — and the outputs carry "response time
        # longer than the window allows" (ceh13, Ceh32) and "response time SE too large"
        # (ceh14), caught by explicit checks below rather than by anything Pastas said.
        # Silenced now: only the solver chatter that is expected on short windows.
        # Convergence and parameter-bound warnings are HEARD.
        warnings.filterwarnings("ignore", message=".*Covariance of the parameters.*")
        warnings.filterwarnings("ignore", message=".*divide by zero.*",
                                category=RuntimeWarning)
        ml = ps.Model(head, name=name)
        ps.RechargeModel(ml, P, E, rfunc=_rfunc(ps), name="rch", recharge=ps.rch.Linear())
        if noise:
            ps.ArNoiseModel(model=ml)        # registers itself; add_noisemodel goes in pastas 2.4
        ml.solve(tmin=tmin, tmax=tmax, report=False)
    p = ml.parameters
    opt, se = p["optimal"], p["stderr"]
    gain = float(opt["rch_A"]) / DAYS_PER_MONTH
    efold = float(opt["rch_a"]) / DAYS_PER_MONTH
    f = float(opt["rch_f"])
    # The SSM's coefficients implied by Pastas's parameters: the monthly
    # reservoir with e-fold a months loses the fraction 1 - exp(-1/a) per month
    # (beta_3); the steady gain is beta_1/beta_3; f = -beta_2/beta_1.
    beta_3 = 1.0 - np.exp(-1.0 / efold) if efold > 0 else np.nan
    beta_1 = gain * beta_3
    beta_2 = -f * beta_1
    out = {
        "gain": gain,                                           # m per (m/month)
        "gain_se": float(se["rch_A"]) / DAYS_PER_MONTH,
        "efold_months": float(opt["rch_a"]) / DAYS_PER_MONTH,
        "efold_months_se": float(se["rch_a"]) / DAYS_PER_MONTH,
        "f_evap": float(opt["rch_f"]),
        "f_evap_se": float(se["rch_f"]),
        "base_level_m": float(opt["constant_d"]),
        "base_level_m_se": float(se["constant_d"]),
        "beta_1_recharge": beta_1,
        "beta_2_atmospheric_draw": beta_2,
        "beta_3_drainage": beta_3,
        "R2": float(ml.stats.rsq()),
        "n_obs": int(ml.observations().shape[0]),
    }
    if noise:
        out["ar1_alpha_days"] = float(opt.get("noise_alpha", np.nan))
    return out


def _betas_to_quantities(prefix: str, b1: float, b2: float, b3: float, base: float, r2: float) -> dict:
    """The four Pastas quantities from three SSM coefficients and a base level.
    efold uses the exact discrete-to-continuous conversion -1/ln(1 - beta_3);
    1/beta_3 is emitted beside it for the documents that quote it."""
    return {
        f"{prefix}_beta_1_recharge": b1, f"{prefix}_beta_2_atmospheric_draw": b2, f"{prefix}_beta_3_drainage": b3,
        f"{prefix}_gain": b1 / b3 if b3 > 0 else np.nan,
        f"{prefix}_efold_months": -1.0 / np.log1p(-b3) if 0 < b3 < 1 else np.nan,
        f"{prefix}_inv_beta3_months": 1.0 / b3 if b3 > 0 else np.nan,
        f"{prefix}_f_evap": -b2 / b1 if b1 != 0 else np.nan,
        f"{prefix}_base_level_m": base,
        f"{prefix}_R2": r2,
    }


def ssm_counterparts_window(master_row: pd.Series, mb_row: pd.Series | None) -> dict:
    """Comparison-window basis: Model A from 03_master_data's *_model_a columns (1.9.0: the unsuffixed
    columns carry Model B since Script 03 1.31.0, D-332), Model B from 03_16."""
    out = _betas_to_quantities("ssmA", float(master_row["beta_1_recharge_model_a"]),
                               float(master_row["beta_2_atmospheric_draw_model_a"]),
                               float(master_row["beta_3_drainage_model_a"]), -float(DRAINAGE_DATUM),
                               float(master_row.get("Model_R2_model_a", np.nan)))
    if mb_row is None:
        out.update({k: np.nan for k in _betas_to_quantities("ssmB", 1, 1, 0.5, 0, 0)})
        return out
    a, c1, c2, c3 = (float(mb_row["alpha_B"]), float(mb_row["beta_1_B"]),
                     float(mb_row["beta_2_B"]), float(mb_row["beta_3_B"]))
    z0 = float(mb_row["drainage_datum_m"])
    out.update(_betas_to_quantities("ssmB", c1, c2, c3, -(z0 - a / c3) if c3 > 0 else np.nan,
                                    float(mb_row["R2_B"])))
    return out


def ssm_counterparts_full(ws_row: pd.Series | None, head_full: pd.Series, cl: pd.DataFrame) -> dict:
    """Full-record basis: Model A from 03_15 (basis == full_record; its *_model_a columns since 1.9.0,
    D-332 - the unsuffixed ones are Model B), Model B fitted
    here on the full record with the shared fit_ssm_intercept (Script 03 emits Model B
    per well on the comparison window only)."""
    if ws_row is None:
        out = {k: np.nan for k in _betas_to_quantities("ssmA", 1, 1, 0.5, 0, 0)}
    else:
        out = _betas_to_quantities("ssmA", float(ws_row["beta_1_recharge_model_a"]),
                                   float(ws_row["beta_2_atmospheric_draw_model_a"]),
                                   float(ws_row["beta_3_drainage_model_a"]), -float(DRAINAGE_DATUM),
                                   float(ws_row["R2_model_a"]))
    fb = fit_ssm_intercept(head_full, cl, lag=HEADLINE_LAG, window=None,
                           start=RECORD_FIT_START)   # 1.12.0 (D-349 (1)): D-347's full record, as Pastas is given
    if fb is None:
        out.update({k: np.nan for k in _betas_to_quantities("ssmB", 1, 1, 0.5, 0, 0)})
        return out
    a, c1, c2, c3 = (float(fb["alpha"]), float(fb["beta_1_recharge"]),
                     float(fb["beta_2_atmospheric_draw"]), float(fb["beta_3_drainage"]))
    out.update(_betas_to_quantities("ssmB", c1, c2, c3,
                                    -(float(DRAINAGE_DATUM) - a / c3) if c3 > 0 else np.nan,
                                    float(fb.get("R2", np.nan))))
    return out


def per_well_table(ps, lev, lev_cols, cl, master, mb, ws, P, E) -> pd.DataFrame:
    """One row per well and basis. comparison_window: the months Script 03's per-well
    fits used (tmin/tmax from 03_16), the report's per-well basis. full_record: every
    month of the well, the basis on which a slow response can be identified."""
    from utils.cluster_series import in_cluster_level     # 1.12.0 (D-348)
    wells = master.assign(_lvl=in_cluster_level(master)).sort_values("Name_Original")
    rows = []
    for w in track(wells.to_dict("records"), lambda r: r["Name_Original"]):
        n = w["_n"]
        if n not in lev_cols:
            warn(f"{w['Name_Original']}: no level column — skipped")
            continue
        head_raw = lev[lev_cols[n]].dropna().copy()
        head = head_raw.copy()
        head.index = head.index + pd.offsets.MonthEnd(0)     # the reading is the end-of-month level
        base = {"well": w["Name_Original"], "Cluster": int(w["Cluster"]),
                "Cluster_Label": CLUSTER_LABELS.get(int(w["Cluster"]), f"C{int(w['Cluster'])}"),
                "In_Cluster_Level": bool(w["_lvl"])}                  # 1.12.0 (D-348)
        bases = []
        if n in mb.index:
            tmin = pd.Timestamp(str(mb.loc[n, "fit_start"])) + pd.offsets.MonthEnd(0)
            tmax = pd.Timestamp(str(mb.loc[n, "fit_end"])) + pd.offsets.MonthEnd(0)
            bases.append(("comparison_window", tmin, tmax,
                          {"fit_start": str(mb.loc[n, "fit_start"]), "fit_end": str(mb.loc[n, "fit_end"])},
                          ssm_counterparts_window(pd.Series(w), mb.loc[n])))
        # 1.12.0 (D-349 (1), A3): the full record is D-347's, from RECORD_FIT_START, for Pastas and Model B alike
        head_rec = head_raw[head_raw.index >= pd.Timestamp(RECORD_FIT_START)]
        if len(head_rec):
            bases.append(("full_record", pd.Timestamp(RECORD_FIT_START) + pd.offsets.MonthEnd(0), None,
                          {"fit_start": head_rec.index.min().strftime("%Y-%m"),
                           "fit_end": head_rec.index.max().strftime("%Y-%m")},
                          ssm_counterparts_full(ws.loc[n] if n in ws.index else None, head_rec, cl)))
        for basis, tmin, tmax, span, ssm in bases:
            row = dict(base); row["basis"] = basis; row.update(span)
            for fit, noise in (("pastas", False), ("pastas_ar1", True)):
                try:
                    r = fit_pastas(ps, head, P, E, f"{w['Name_Original']}_{basis}_{fit}", noise, tmin, tmax)
                except Exception as exc:                      # noqa: BLE001 — one well must not stop the table
                    warn(f"{w['Name_Original']} {basis} {fit}: {exc}")
                    r = {}
                row.update({f"{fit}_{k}": v for k, v in r.items()})
            row.update(ssm)
            rows.append(row)
    df = pd.DataFrame(rows)
    # Identifiability on the fitted months: a response time longer than
    # PASTAS_IDENT_EFOLD_WINDOW_FRAC of them never contains a full recession, and
    # gain, response time and base level then trade off; the relative standard
    # error on the response time is the other symptom.
    n_win = df["pastas_ar1_n_obs"]
    rel_se = df["pastas_ar1_efold_months_se"] / df["pastas_ar1_efold_months"]
    df["identified"] = ((df["pastas_ar1_efold_months"] <= PASTAS_IDENT_EFOLD_WINDOW_FRAC * n_win)
                        & (rel_se <= PASTAS_IDENT_MAX_REL_SE))
    df["ident_reason"] = np.where(df["identified"], "",
                                  np.where(df["pastas_ar1_efold_months"] > PASTAS_IDENT_EFOLD_WINDOW_FRAC * n_win,
                                           "response time longer than the window allows", "response time SE too large"))
    return df


# ──────────────────────────────────────────────────────────────────────────────
# The conversion, verified: Pastas on a well the SSM generated
# ──────────────────────────────────────────────────────────────────────────────
def synthetic_recovery(ps, cl: pd.DataFrame, mb_all: pd.DataFrame, P: pd.Series, E: pd.Series,
                       head_index: pd.DatetimeIndex) -> pd.DataFrame:
    """For each cluster centroid's committed Model B coefficients, generate the
    noise-free monthly series h_t = h_{t-1} + b1·P_t − b2·PET_t − b3·(z0 + h_{t-1}) + α
    on the real climate, stamp it like the record, fit Pastas, and set the
    recovered gain, e-fold, f and base level beside the values the generating
    coefficients imply. If the conversion is right the ratios are 1; any offset the
    real wells then show is a difference between the two fitting approaches, not
    the units."""
    cent = mb_all[mb_all["level"] == "centroid"]
    rows = []
    for _, c in cent.iterrows():
        b1, b2, b3, a, z0 = (float(c["beta_1_B"]), float(c["beta_2_B"]), float(c["beta_3_B"]),
                             float(c["alpha_B"]), float(c["drainage_datum_m"]))
        h = [-(z0 - a / b3)]                                  # start at the model's own equilibrium
        for t in range(1, len(cl)):
            h.append(h[-1] + b1 * cl["P_m"].iloc[t] - b2 * cl["PET"].iloc[t] - b3 * (z0 + h[-1]) + a)
        H = pd.Series(h, index=cl.index).reindex(head_index).dropna()
        H.index = H.index + pd.offsets.MonthEnd(0)
        r = fit_pastas(ps, H, P, E, f"synthetic_C{int(c['Cluster'])}", noise=False)
        true = {"beta_1_recharge": b1, "beta_2_atmospheric_draw": b2, "beta_3_drainage": b3,
                "gain": b1 / b3, "efold_months": -1.0 / np.log1p(-b3), "f_evap": -b2 / b1,
                "base_level_m": -(z0 - a / b3)}
        row = {"Cluster": int(c["Cluster"]), "Cluster_Label": c["Cluster_Label"], "n_months": len(H)}
        for q in QUANTITIES:
            row[f"true_{q}"] = true[q]
            row[f"pastas_{q}"] = r[q]
            row[f"ratio_{q}"] = r[q] / true[q] if q != "base_level_m" else np.nan
            row[f"diff_{q}"] = r[q] - true[q]
        row["pastas_R2"] = r["R2"]
        rows.append(row)
    return pd.DataFrame(rows)


# ──────────────────────────────────────────────────────────────────────────────
# Agreement
# ──────────────────────────────────────────────────────────────────────────────
def agreement(df_all: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for basis, df in df_all.groupby("basis"):
        rows.extend(_agreement_one(df, basis))
    return pd.DataFrame(rows)


def _agreement_one(df: pd.DataFrame, basis: str) -> list:
    rows = []
    # 1.12.0 (D-348): a cluster's row is over its cluster-level wells; "all" and "identified" keep every well
    lvl = (df["In_Cluster_Level"].astype(bool) if "In_Cluster_Level" in df.columns
           else pd.Series(True, index=df.index))
    groups = ([("all", df), ("identified", df[df["identified"]])]
              + [(f"C{c}", g) for c, g in df[lvl].groupby("Cluster")])
    for fit in FITS:
        for model in ("ssmB", "ssmA"):
            for q in QUANTITIES:
                x_col, y_col = f"{model}_{q}", f"{fit}_{q}"
                for label, g in groups:
                    d = g[[x_col, y_col]].replace([np.inf, -np.inf], np.nan).dropna()
                    if len(d) < 3:
                        continue
                    x, y = d[x_col].to_numpy(), d[y_col].to_numpy()
                    # Model A's base level is the datum at every well: no correlation is defined
                    # (the std is float noise on a constant, hence a tolerance, not == 0).
                    constant = np.nanstd(x) < 1e-9 * max(1.0, abs(np.nanmean(x))) or np.nanstd(y) < 1e-9 * max(1.0, abs(np.nanmean(y)))
                    ratio = y / x if q != "base_level_m" else np.full(len(x), np.nan)
                    rows.append({
                        "basis": basis, "fit": fit, "ssm_model": model, "quantity": q, "group": label, "n": len(d),
                        "pearson_r": np.nan if constant else float(np.corrcoef(x, y)[0, 1]),
                        "spearman_rho": np.nan if constant else float(scipy_stats.spearmanr(x, y).correlation),
                        "median_ratio_pastas_over_ssm": float(np.nanmedian(ratio)) if np.isfinite(ratio).any() else np.nan,
                        "ratio_p16": float(np.nanpercentile(ratio, 16)) if np.isfinite(ratio).any() else np.nan,
                        "ratio_p84": float(np.nanpercentile(ratio, 84)) if np.isfinite(ratio).any() else np.nan,
                        "median_difference": float(np.median(y - x)),
                        "rmse": float(np.sqrt(np.mean((y - x) ** 2))),
                    })
    return rows


# ──────────────────────────────────────────────────────────────────────────────
# Figure
# ──────────────────────────────────────────────────────────────────────────────
# ──────────────────────────────────────────────────────────────────────────────
# Model A against Model B (1.4.0, D-217)
# ──────────────────────────────────────────────────────────────────────────────
def _free_run_series(h: pd.Series, cl: pd.DataFrame, fit: dict, intercept: bool,
                     datum: float = DRAINAGE_DATUM) -> pd.Series | None:
    """The free run over h's span, started from h's first reading, at the datum the form was fitted with (Model B
    at its fitted base). 1.15.0: split out of _free_run_nse unchanged, so the figure draws the run the NSE scores."""
    h = h.dropna()
    if len(h) < MODEL_AB_MIN_TEST_MONTHS + 1 or fit is None:
        return None
    months = pd.date_range(h.index[0], h.index[-1], freq="MS")
    clim = cl.reindex(months)
    if clim[["P_m", "PET"]].iloc[1:].isna().any().any():
        return None
    b1, b2, b3 = fit["beta_1_recharge"], fit["beta_2_atmospheric_draw"], fit["beta_3_drainage"]
    alpha = 0.0
    if intercept and b3 == 0:      # 1.14.0 (D-373): the TLM - Model B with beta_3 held at 0; alpha is its drift
        alpha = float(fit["alpha"])
    else:
        datum = datum - (fit["alpha"] / b3 if intercept else 0.0)   # Model B = Model A at its fitted base
    return pd.Series(simulate_ssm(float(h.iloc[0]), clim["P_m"].values[1:], clim["PET"].values[1:],
                                  b1, b2, b3, drainage_datum=datum, alpha=alpha), index=months[1:])


def _free_run_nse(h: pd.Series, cl: pd.DataFrame, fit: dict, intercept: bool,
                  datum: float = DRAINAGE_DATUM) -> tuple[float, int]:
    """NSE of a free run over the observed months of h, started from h's first reading, at the
    datum the form was fitted with (Model B at its fitted base)."""
    h = h.dropna()
    sim = _free_run_series(h, cl, fit, intercept, datum)
    if sim is None:
        return np.nan, 0
    obs = drop_filled(h.iloc[1:], h.name)   # 1.46.0 (D-387): a month Script 01 filled is fitted, never scored
    s_ = sim.reindex(obs.index)
    ok = s_.notna()
    if ok.sum() < MODEL_AB_MIN_TEST_MONTHS:
        return np.nan, int(ok.sum())
    o, m = obs[ok], s_[ok]
    den = float(((o - o.mean()) ** 2).sum())
    return (1.0 - float(((o - m) ** 2).sum()) / den if den > 0 else np.nan), int(ok.sum())


def _spun_run_nse(h: pd.Series, cl: pd.DataFrame, fit: dict, intercept: bool,
                  datum: float = DRAINAGE_DATUM) -> float:
    """1.16.0 (D-373): NSE over the same observed months _free_run_nse scores (h less its first reading), of a run
    started at the form's own equilibrium in the first month of the climate record - Script 39's spin-up
    (hindcast_well, equilibrium_depth on the record's mean P and PET), not the test side's first reading. Model B runs
    as Model A at its fitted base, alpha 0. The TLM (beta_3 = 0) has no equilibrium: NaN."""
    h = h.dropna()
    if len(h) < MODEL_AB_MIN_TEST_MONTHS + 1 or fit is None:
        return np.nan
    b1, b2, b3 = fit["beta_1_recharge"], fit["beta_2_atmospheric_draw"], fit["beta_3_drainage"]
    if not np.isfinite(b3) or b3 <= 0:
        return np.nan
    if intercept:
        datum = datum - fit["alpha"] / b3
    c = cl[["P_m", "PET"]].apply(pd.to_numeric, errors="coerce").dropna()   # as Script 39's load_inputs
    h0 = equilibrium_depth((b1, b2, b3), float(c["P_m"].mean()), float(c["PET"].mean()), drainage_datum=datum)
    if not np.isfinite(h0):
        return np.nan
    sim, _ = hindcast_well(c, (b1, b2, b3), h0, h.index[1], h.index[-1], 1.0, drainage_datum=datum)
    obs = drop_filled(h.iloc[1:], h.name)   # 1.46.0 (D-387): the same months _free_run_nse scores
    s_ = sim.reindex(obs.index)
    ok = s_.notna()
    if ok.sum() < MODEL_AB_MIN_TEST_MONTHS:
        return np.nan
    o, m = obs[ok], s_[ok]
    den = float(((o - o.mean()) ** 2).sum())
    return 1.0 - float(((o - m) ** 2).sum()) / den if den > 0 else np.nan


SPLIT_FIG_FORMS = (("T", True, "TLM", "#D55E00", ":"),      # 1.25.0: Figure 4's (50_56) colours - fitted floor green, fixed grey
                   ("A", False, f"fixed-floor model, {DRAINAGE_DATUM:.1f} m", "#8a8a8a", "--"),
                   ("B", True, "fitted-level model", "#1f7a4d", "-"))
SPLIT_FIG_SETS = ("open_dune", "main_forest")                # 1.25.0: Paper M Figure 3's two panels


def _mn(x: float) -> str:
    """1.25.0: a two-decimal number with a true minus sign (U+2212), for figure labels."""
    return f"{x:.2f}".replace("-", "\u2212")


def split_free_run(lev: pd.DataFrame, lev_cols: dict, cl: pd.DataFrame, ab: pd.DataFrame, no_fig: bool = False) -> pd.DataFrame:
    """1.15.0 (D-373): Paper M Figure 3. At the open-dune and main-forest wells whose forward fitted-floor split NSE
    lies nearest their set's median (1.25.0; until then Script 08's in-sample pick), the TLM, Model A and Model B are
    fitted before MODEL_AB_SPLIT_DATE exactly as model_ab_diagnostics fits the forward split, and run free after it."""
    # 1.25.0 (Martin, Paper M v1_99 review 1.2): the wells come from THIS split test (ab, model_ab_diagnostics): in each
    # set, the well whose forward fitted-floor NSE lies nearest the set's median. Was Script 08's in-sample pick.
    # 1.49.0 (D-391; Martin, card rv22-02 "Fix CEH18"): a set listed in config.FIGURE_WELL_FIXED takes that well. The
    # open dune's rule ties exactly (50 wells: the median is the mean of the middle two, CEH18 and D8, equidistant),
    # so the choice is Martin's, recorded in config, not argsort's; it is checked here, not recomputed.
    from utils.well_sets import well_sets
    from utils.config import FIGURE_WELL_FIXED, FIGURE_WELL_TIE_TOL
    sel_rows = []
    for name, rows_ in well_sets(ab, name_col="well"):
        if name not in SPLIT_FIG_SETS:
            continue
        v = rows_[["well", "nse_fwd_B"]].dropna()
        if v.empty:
            continue
        med = float(v["nse_fwd_B"].median())
        dist = (v["nse_fwd_B"] - med).abs()
        rule = "nearest the set median of forward fitted-floor split NSE"
        if name in FIGURE_WELL_FIXED:
            fixed = normalize_well_name(FIGURE_WELL_FIXED[name]).lower()
            hit = v[v["well"].astype(str).str.lower() == fixed]
            if hit.empty:
                warn(f"split free run: config.FIGURE_WELL_FIXED[{name!r}] = {fixed!r} has no split NSE in the set")
                best = v.iloc[dist.argsort().iloc[0]]
            else:
                best = hit.iloc[0]
                if float(dist.loc[hit.index[0]]) - float(dist.min()) > FIGURE_WELL_TIE_TOL:
                    warn(f"split free run: config.FIGURE_WELL_FIXED[{name!r}] = {fixed.upper()} is no longer among the "
                         f"wells nearest the {name} median ({med:.6f}); the fixed figure well needs a new decision")
                rule = ("fixed by config.FIGURE_WELL_FIXED (D-391): the wells nearest the set median of forward "
                        "fitted-floor split NSE tie")
        else:
            best = v.iloc[dist.argsort().iloc[0]]
        sel_rows.append(dict(well_set=name, well=str(best["well"]), n_in_set=int(len(v)), set_median_nse_fwd_B=med,
                             rule=rule))
    sel = pd.DataFrame(sel_rows)
    if sel.empty:
        warn("split free run: no well set to draw")
        return pd.DataFrame()
    sel["_o"] = sel["well_set"].map({k: i for i, k in enumerate(SPLIT_FIG_SETS)})
    sel = sel.sort_values("_o").drop(columns="_o")
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    rows, panels = [], []
    for _, w in sel.iterrows():
        col = lev_cols.get(normalize_well_name(str(w["well"])))
        if col is None:
            warn(f"split free run: {w['well']} not in the level record")
            continue
        h = lev[col].dropna()
        h = h[h.index >= pd.Timestamp(RECORD_FIT_START)]
        tr, te = h[h.index < split], h[h.index >= split]
        runs = {}
        for tag, icpt, label, _c, _ls in SPLIT_FIG_FORMS:
            try:
                ft = fit_ssm(h_series=tr, climate=cl, intercept=icpt, drainage_datum=DRAINAGE_DATUM,
                             fixed_beta_3=(0.0 if tag == "T" else None), start=None)
            except Exception:
                ft = None
            nse, n_ = _free_run_nse(te, cl, ft, icpt, DRAINAGE_DATUM)
            runs[tag] = _free_run_series(te, cl, ft, icpt, DRAINAGE_DATUM)
            rows.append(dict(well_set=w["well_set"], well=w["well"], model=tag, label=label,
                             fitted_before=MODEL_AB_SPLIT_DATE, nse_out_of_sample=nse, n_test_months=n_,
                             n_train_months=int(len(tr)), n_in_set=w["n_in_set"],
                             set_median_nse_fwd_B=w["set_median_nse_fwd_B"], rule=w["rule"]))
        panels.append((w, h, runs))
    out = pd.DataFrame(rows)
    out.to_csv(OUT_48_SPLIT_FREE_RUN, index=False, float_format="%.6g")
    saved(f"{OUT_48_SPLIT_FREE_RUN.name} ({len(out)} rows)")
    if no_fig or not panels:
        return out
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from utils.render_utils import render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    set_label = {"open_dune": "open dune", "main_forest": "main forest"}   # 1.25.0: lower case, as Paper M
    fig, axes = plt.subplots(len(panels), 1, figsize=(7.2, 3.0 * len(panels)), dpi=300, sharex=True)
    axes = np.atleast_1d(axes)
    for ax, (w, h, runs) in zip(axes, panels):
        ax.axvspan(h.index[0], split, color="0.93", lw=0, zorder=0)
        ax.axvline(split, color="0.4", lw=0.8)
        ax.plot(h.index, h.values, color="black", lw=1.4, label="observed")
        for tag, _i, label, c, ls in SPLIT_FIG_FORMS:
            s_ = runs.get(tag)
            if s_ is None:
                continue
            nse = out.loc[(out.well == w["well"]) & (out.model == tag), "nse_out_of_sample"].iloc[0]
            ax.plot(s_.index, s_.values, color=c, lw=1.4, ls=ls, label=f"{label} (NSE {_mn(nse)})")
        ax.set_title(f"{str(w['well']).upper()} ({set_label.get(w['well_set'], w['well_set'])})", fontsize=10, loc="left")
        ax.text(0.01, 0.04, f"fitted before {split:%Y}", transform=ax.transAxes, fontsize=8, color="0.35")
        ax.text(split, 1.01, f" run free from {split:%Y}", transform=ax.get_xaxis_transform(), fontsize=8, color="0.35")
        ax.set_ylabel("water table (m; 0 = ground)", fontsize=9)
        ax.grid(True, ls="--", alpha=0.4, lw=0.5)
        ax.tick_params(labelsize=8)
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8, frameon=False)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    plt.tight_layout()
    render_figure(fig, OUT_48_SPLIT_FREE_RUN_FIG)
    plt.close(fig)
    return out


def mhw_datums() -> tuple[dict, float]:
    """Each well's depth from ground to mean high water (m), the physically anchored datum of
    form M (1.5.0): ground_elev_m (Script 01) less tide_mhw_m (Script 01b)."""
    rn = pd.read_csv(OUT_01B_REPORT_NUMBERS)
    mhw = float(rn.loc[rn["Parameter"] == "tide_mhw_m", "Value"].iloc[0])
    el = pd.read_csv(INT_WELL_ELEVATIONS)
    el = el[np.isfinite(pd.to_numeric(el["ground_elev_m"], errors="coerce"))]
    return {normalize_well_name(str(n)): float(g) - mhw for n, g in zip(el["Name"], el["ground_elev_m"])}, mhw


def _efold(r: float) -> float:
    """e-folding time, months, of a first-order decay with monthly carry-over r."""
    return (-1.0 / np.log(r)) if (np.isfinite(r) and 0 < r < 1) else np.nan


def _sign_split(a: pd.Series) -> dict:
    """Two-regime AR(1) through the origin on consecutive monthly anomalies:
    a(t+1) = r*a(t) + d*a(t)*[a(t) < 0]. r is the wet carry-over, r + d the dry one; the p of d
    tests symmetry. NaN below ASYM_MIN_PAIRS pairs of either sign."""
    nxt = a.shift(-1)
    ok = a.notna() & nxt.notna()
    x, y = a[ok].to_numpy(float), nxt[ok].to_numpy(float)
    neg = (x < 0).astype(float)
    n_pos, n_neg = int((x >= 0).sum()), int((x < 0).sum())
    out = {"n_pos": n_pos, "n_neg": n_neg, "r_pos": np.nan, "r_neg": np.nan, "asym_d": np.nan,
           "asym_p": np.nan, "efold_pos_months": np.nan, "efold_neg_months": np.nan}
    if min(n_pos, n_neg) < ASYM_MIN_PAIRS:
        return out
    X = np.column_stack([x, x * neg])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    dof = len(y) - X.shape[1]
    s2 = float(((y - X @ coef) ** 2).sum()) / dof
    se_d = float(np.sqrt(s2 * np.linalg.inv(X.T @ X)[1, 1]))
    r, d = float(coef[0]), float(coef[1])
    out.update(r_pos=r, r_neg=r + d, asym_d=d,
               asym_p=float(2 * scipy_stats.t.sf(abs(d / se_d), dof)) if se_d > 0 else np.nan,
               efold_pos_months=_efold(r), efold_neg_months=_efold(r + d))
    return out


def reversion_diagnostics(hm: pd.Series, anom: pd.Series) -> dict:
    """The published model-free estimate's companions (1.6.0, T-119): detrended, noise-corrected
    (rho2/rho1), SGI-style, and the wet/dry split. `hm` is the monthly level on its MS calendar,
    `anom` the published anomaly (level less its calendar-month mean)."""
    s = hm.dropna()
    months = s.index.month.to_numpy()
    t = (s.index.year * MONTHS_PER_YEAR + s.index.month).to_numpy(float)
    X = np.column_stack([(months == m).astype(float) for m in range(1, MONTHS_PER_YEAR + 1)]
                        + [t - t.mean()])
    coef, *_ = np.linalg.lstsq(X, s.to_numpy(float), rcond=None)
    e = pd.Series(s.to_numpy(float) - X @ coef, index=s.index).reindex(hm.index)
    sd = e.groupby(e.index.month).transform("std")
    z = e / sd.where(sd > 0)
    row = {"trend_m_per_year": float(coef[-1]) * MONTHS_PER_YEAR}
    for tag, a in (("", anom), ("_detr", e)):
        r1, r2 = a.autocorr(1), a.autocorr(2)
        if tag:
            row[f"obs_anomaly_lag1{tag}"] = r1
            row[f"efold_obs{tag}_months"] = _efold(r1)
        row[f"obs_anomaly_lag2{tag}"] = r2
        row[f"efold_obs_yw{tag}_months"] = _efold(r2 / r1) if (np.isfinite(r1) and r1 != 0) else np.nan
        row.update({f"{k}{tag}": v for k, v in _sign_split(a).items()})
    r1z = z.autocorr(1)
    row["obs_anomaly_lag1_sgi"] = r1z
    row["efold_obs_sgi_months"] = _efold(r1z)
    return row


def _corr_beta3_floor(f: dict) -> float:
    """1.47.0 (D-389; Martin 2026-12-28: "beta_3 against floor depth"): the correlation of the beta_3 and floor
    estimates of one fitted-floor (Model B) fit, by the delta method from fit_ssm's own covariance. The fit is
    dh = alpha + b1.P - b2.PET - beta_3.(h + DRAINAGE_DATUM), so the floor LEVEL (negative below ground) is
    d = alpha / beta_3 - DRAINAGE_DATUM, and with S the covariance of (alpha, beta_3):
        Cov(beta_3, d) = S_ab / beta_3 - alpha / beta_3**2 . S_bb
        Var(d)        = S_aa / beta_3**2 + alpha**2 / beta_3**4 . S_bb - 2 alpha / beta_3**3 . S_ab
    Positive: a larger beta_3 pairs with a shallower (higher) floor. NaN where beta_3 <= 0 or the fit carries no
    standard error (a fit held at MODEL_B_BETA3_MIN)."""
    try:
        a, b = float(f["alpha"]), float(f["beta_3_drainage"])
        sa, sb, r = float(f["se_alpha"]), float(f["se_beta_3"]), float(f["corr_alpha_beta_3"])
    except (KeyError, TypeError, ValueError):
        return float("nan")
    if not all(np.isfinite([a, b, sa, sb, r])) or b <= 0 or sa <= 0 or sb <= 0:
        return float("nan")
    s_aa, s_bb, s_ab = sa * sa, sb * sb, r * sa * sb
    cov = s_ab / b - a / b ** 2 * s_bb
    var_d = s_aa / b ** 2 + a ** 2 / b ** 4 * s_bb - 2 * a / b ** 3 * s_ab
    return float(cov / np.sqrt(var_d * s_bb)) if var_d > 0 else float("nan")


def model_ab_diagnostics(lev: pd.DataFrame, lev_cols: dict, cl: pd.DataFrame,
                         master: pd.DataFrame, mhw_datum: dict) -> pd.DataFrame:
    """Per reference well: split-sample skill, memory, identification and partition, for
    Model A (DRAINAGE_DATUM), Model B (free intercept) and M (Model A at the well's depth to MHW)."""
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    from utils.cluster_series import in_cluster_level     # 1.12.0 (D-348)
    lvl = in_cluster_level(master)
    rows = []
    for i_, r in master.iterrows():
        col = lev_cols.get(r["_n"])
        if col is None:
            continue
        # 1.12.0 (D-349 (1), A3): D-347's record - the fits, the lag-1 memory statistic and both split sides
        h = lev[col].dropna()
        h = h[h.index >= pd.Timestamp(RECORD_FIT_START)]
        row = {"well": r["_n"], "Cluster": int(r["Cluster"]),
               "Cluster_Label": CLUSTER_LABELS.get(int(r["Cluster"]), ""),
               "In_Cluster_Level": bool(lvl.loc[i_])}
        dM = mhw_datum.get(r["_n"], np.nan)
        row["datum_mhw_m"] = dM
        fA = fit_ssm(h_series=h, climate=cl, with_corr=True, start=RECORD_FIT_START)
        fB = fit_ssm(h_series=h, climate=cl, intercept=True, with_corr=True, start=RECORD_FIT_START)
        fM = (fit_ssm(h_series=h, climate=cl, drainage_datum=dM, with_corr=True, start=RECORD_FIT_START)
              if np.isfinite(dM) else None)
        for tag, f, icpt in (("A", fA, False), ("B", fB, True), ("M", fM, False)):
            if f is None:
                continue
            b2, b3 = f["beta_2_atmospheric_draw"], f["beta_3_drainage"]
            drain = b3 * f["mean_h_disp_prev"] - (f["alpha"] if icpt else 0.0)
            et = b2 * f["mean_PET"]
            row.update({f"beta_2_{tag}": b2, f"beta_3_{tag}": b3,
                        f"efold_{tag}_months": (-1.0 / np.log(1.0 - b3)) if 0 < b3 < 1 else np.nan,
                        f"corr_beta_2_beta_3_{tag}": f["corr_beta_2_beta_3"],
                        f"drainage_m_month_{tag}": drain, f"et_m_month_{tag}": et,
                        f"drainage_share_{tag}": drain / (drain + et) if (drain + et) > 0 else np.nan,
                        f"n_{tag}": f["n"]})
            if icpt:
                row["corr_alpha_beta_3_B"] = f["corr_alpha_beta_3"]
                row["base_depth_B_m"] = DRAINAGE_DATUM - f["alpha"] / b3 if b3 > 0 else np.nan
                row["corr_beta_3_floor_B"] = _corr_beta3_floor(f)   # 1.47.0 (D-389)
        # model-free memory: lag-1 autocorrelation of the deseasonalised monthly level
        r1, _ef, hm, anom = model_free_efold(h, start=None)   # 1.20.0: utils (h is already cut at RECORD_FIT_START)
        row["obs_anomaly_lag1"] = r1
        row["efold_obs_months"] = _ef
        row.update(reversion_diagnostics(hm, anom))     # 1.6.0, beside the published estimate
        # split-sample, both directions
        for d_, tr, te in (("fwd", h[h.index < split], h[h.index >= split]),
                           ("rev", h[h.index >= split], h[h.index < split])):
            # 1.14.0 (D-373): T is the TLM - Model B with beta_3 held at 0 (as Script 08 defines it), fitted on the
            # same rows by the same fitter, so Paper M can score all three candidates on the split
            for tag, icpt, datum in (("A", False, DRAINAGE_DATUM), ("B", True, DRAINAGE_DATUM),
                                     ("M", False, dM), ("T", True, DRAINAGE_DATUM)):
                if not np.isfinite(datum):
                    row[f"nse_{d_}_{tag}"] = np.nan
                    continue
                try:
                    ft = fit_ssm(h_series=tr, climate=cl, intercept=icpt, drainage_datum=datum,
                                 fixed_beta_3=(0.0 if tag == "T" else None),
                                 start=None)   # 1.12.0 (D-349 (1)): the side is laid out above, on the cut record
                except Exception:
                    ft = None
                nse, n_ = _free_run_nse(te, cl, ft, icpt, datum)
                row[f"nse_{d_}_{tag}"] = nse
                row[f"n_test_{d_}"] = n_
                if tag != "T":     # 1.16.0 (D-373): the same fit, spun up from 1930 as Script 39's hindcast is
                    row[f"nse1930_{d_}_{tag}"] = _spun_run_nse(te, cl, ft, icpt, datum)
        # 1.34.0: form W, the water budget (the TLM without its constant), on the same sides; appended last
        for d_, tr, te in (("fwd", h[h.index < split], h[h.index >= split]),
                           ("rev", h[h.index >= split], h[h.index < split])):
            try:
                fw = fit_ssm(h_series=tr, climate=cl, intercept=False, drainage_datum=DRAINAGE_DATUM,
                             fixed_beta_3=0.0, start=None)
            except Exception:
                fw = None
            row[f"nse_{d_}_W"] = _free_run_nse(te, cl, fw, False, DRAINAGE_DATUM)[0]
        rows.append(row)
    return pd.DataFrame(rows)



# ──────────────────────────────────────────────────────────────────────────────
# The split test with the training side's dry months censored (1.45.0, D-281; Martin 2026-12-27, option (b))
# ──────────────────────────────────────────────────────────────────────────────
# The rule was fixed BEFORE the check was first run, as the Pastas check's was: the censored variant is material if
# the median NSE over all wells moves by more than SPLITCENS_MATERIAL_NSE in either direction for either form, or if
# an ordering the published test reports reverses (the fitted floor over the fixed floor; the fitted floor over the TLM).
SPLITCENS_MATERIAL_NSE = 0.02
SPLITCENS_FORMS = (("A", False), ("B", True))


def split_censored_check(lev: pd.DataFrame, lev_cols: dict, cl: pd.DataFrame, master: pd.DataFrame,
                         ab: pd.DataFrame, rr: ReportNumbers) -> pd.DataFrame:
    """1.45.0 (D-281; Martin 2026-12-27, option (b): "measure whether the split test's handling of dry months matters").

    The published split test (model_ab_diagnostics) fits each side by OLS on the months read and leaves the dry months
    out; the fits behind the hindcasts and projections (Script 03) enter a dry month as a censored observation, "level
    below the dipwell's bound" (fit_ssm(..., dry_bound=) -> fit_ssm_censored). This refits the fixed-floor (A) and
    fitted-floor (B) forms on each side THAT way - the bounds are dry_bounds(well), the rule Script 03 uses (the dry
    depth less the upstand, or the well's floor), cut to the side - and runs each fit freely across the other side from
    its first reading and scores it on exactly the months and values the published test scores (_free_run_nse on the
    same test series). Only the training estimator changes. The published columns and keys do not move.

    The TLM (T), the water budget (W) and Pastas stay uncensored: fit_ssm_censored does not take fixed_beta_3 (the TLM
    and the water budget are beta_3 = 0 fits), and Pastas is an independent code whose point is to be fitted its own
    way. The ordering test sets censored B against the published T.

    Writes 48_15_split_censored.csv; adds modelab_nsecens_* keys to rr."""
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    t0, t1 = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
    pub = ab.set_index("well")
    rows = []
    for _, r in track(list(master.iterrows()), "censored split fits"):
        col = lev_cols.get(r["_n"])
        if col is None or r["_n"] not in pub.index:
            continue
        h = lev[col].dropna()
        h = h[h.index >= t0]                       # the record model_ab_diagnostics cuts
        db = dry_bounds(col)
        db = db[(db.index >= t0) & (db.index <= t1)] if len(db) else db
        row = {"well": r["_n"], "n_dry_record": int(len(db))}
        for d_, tr, te, lo, hi in (("fwd", h[h.index < split], h[h.index >= split], t0, split - pd.Timedelta(days=1)),
                                   ("rev", h[h.index >= split], h[h.index < split], split, t1)):
            b_side = db[(db.index >= lo) & (db.index <= hi)] if len(db) else db
            row[f"n_dry_train_{d_}"] = int(len(b_side))
            for tag, icpt in SPLITCENS_FORMS:
                try:
                    ft = fit_ssm(h_series=tr, climate=cl, intercept=icpt, drainage_datum=DRAINAGE_DATUM,
                                 dry_bound=(b_side if len(b_side) else None), start=None)
                except Exception as e:                # a fit that fails is reported, never hidden
                    warn(f"censored split fit failed at {r['_n']} ({d_}, {tag}): {e}")
                    ft = None
                nse, n_ = _free_run_nse(te, cl, ft, icpt, DRAINAGE_DATUM)
                p_ = float(pub.loc[r["_n"], f"nse_{d_}_{tag}"])
                row[f"nse_pub_{d_}_{tag}"] = p_
                row[f"nsecens_{d_}_{tag}"] = nse
                row[f"change_{d_}_{tag}"] = nse - p_ if np.isfinite(nse) and np.isfinite(p_) else np.nan
                row[f"n_censored_{d_}_{tag}"] = int(ft.get("n_censored", 0)) if ft else 0
                row[f"method_{d_}_{tag}"] = ft.get("method", "ols") if ft else ""
                row[f"beta_3_cens_{d_}_{tag}"] = float(ft["beta_3_drainage"]) if ft else np.nan
                row[f"n_test_{d_}"] = n_
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(OUT_48_SPLIT_CENSORED, index=False, float_format="%.6g")
    saved(f"{OUT_48_SPLIT_CENSORED.name} ({len(out)} wells)")

    # Identity: a training side with no dry month gives fit_ssm's own OLS fit, so its NSE is the published one.
    ident = []
    for d_ in ("fwd", "rev"):
        nod = out[out[f"n_dry_train_{d_}"] == 0]
        for tag, _ in SPLITCENS_FORMS:
            ident.append(float(nod[f"change_{d_}_{tag}"].abs().max()) if len(nod) else 0.0)
    ident_max = float(np.nanmax(ident)) if ident else 0.0
    if ident_max > 1e-9:
        warn(f"censored split: wells with no dry training month moved by up to {ident_max:.3g} (expected 0)")
    rr.add("modelab_nsecens_identity_max_abs", ident_max, unit="",
           note="largest |censored - published| NSE at wells whose training side has no dry month (expected 0: the "
                "censored fit is then fit_ssm's own OLS fit); 1.45.0")

    def _m(v):
        v = pd.to_numeric(v, errors="coerce").dropna()
        return (float(v.median()), int(len(v))) if len(v) else (np.nan, 0)
    material, shifts, max_change = False, [], (0.0, "", "", "")
    med = {}
    for d_ in ("fwd", "rev"):
        both = out[[f"nsecens_{d_}_A", f"nsecens_{d_}_B", f"nse_pub_{d_}_A", f"nse_pub_{d_}_B"]].dropna()
        dry = both[out.loc[both.index, f"n_dry_train_{d_}"] > 0]
        rr.add(f"modelab_nsecens_n_wells_dry_train_{d_}", int((out[f"n_dry_train_{d_}"] > 0).sum()), unit="wells",
               note=f"reference wells whose training side ({'before' if d_ == 'fwd' else 'from'} {MODEL_AB_SPLIT_DATE}) "
                    f"has at least one dry month (dry_bounds, the censored months; of {len(out)}); 1.45.0")
        rr.add(f"modelab_nsecens_n_months_dry_train_{d_}", int(out[f"n_dry_train_{d_}"].sum()), unit="months",
               note=f"dry months on the {d_} training sides, summed over wells; 1.45.0")
        for tag, _ in SPLITCENS_FORMS:
            vc, n_ = _m(both[f"nsecens_{d_}_{tag}"])
            vp, _n = _m(both[f"nse_pub_{d_}_{tag}"])
            med[(d_, tag)] = (vc, vp)
            side = "fitted before" if d_ == "fwd" else "fitted from"
            rr.add(f"modelab_nsecens_{d_}_{tag}_median_all", vc, unit="",
                   note=f"median out-of-sample NSE, Model {tag}, {side} {MODEL_AB_SPLIT_DATE} with the training side's dry "
                        f"months censored (D-281, as Script 03 fits), free-run over the other side and scored on the months "
                        f"the published test scores; n = {n_} wells (all); 1.45.0")
            rr.add(f"modelab_nsecens_{d_}_{tag}_median_change_all", vc - vp, unit="",
                   note=f"that median less the published median on the same wells (modelab_nse_{d_}_{tag}_median_all); "
                        f"1.45.0")
            dc, dn = _m(dry[f"nsecens_{d_}_{tag}"])
            dp, _n = _m(dry[f"nse_pub_{d_}_{tag}"])
            rr.add(f"modelab_nsecens_{d_}_{tag}_median_drywells", dc, unit="",
                   note=f"censored median NSE, Model {tag} ({d_}), over the wells whose training side has a dry month; "
                        f"n = {dn}; 1.45.0")
            rr.add(f"modelab_nsecens_{d_}_{tag}_median_drywells_pub", dp, unit="",
                   note=f"the published median NSE, Model {tag} ({d_}), over the same wells; n = {dn}; 1.45.0")
            ch = out[f"change_{d_}_{tag}"].abs()
            if ch.notna().any():
                i = ch.idxmax()
                rr.add(f"modelab_nsecens_{d_}_{tag}_max_abs_change", float(ch.loc[i]), unit="",
                       well=str(out.loc[i, "well"]),
                       note=f"largest per-well |censored - published| NSE, Model {tag} ({d_}); signed "
                            f"{float(out.loc[i, f'change_{d_}_{tag}']):+.4f}; 1.45.0")
                if float(ch.loc[i]) > max_change[0]:
                    max_change = (float(ch.loc[i]), str(out.loc[i, "well"]), d_, tag)
            if np.isfinite(vc) and np.isfinite(vp):
                shifts.append(abs(vc - vp))
                if abs(vc - vp) > SPLITCENS_MATERIAL_NSE:
                    material = True
    # 1.50.0 (D-392): the censored medians on the open set, beside the all-wells ones (additive)
    _o43 = set(open_set_wells())
    o43 = out[out["well"].astype(str).map(normalize_well_name).isin(_o43)]
    for d_ in ("fwd", "rev"):
        both43 = o43[[f"nsecens_{d_}_A", f"nsecens_{d_}_B"]].dropna()
        for tag, _ in SPLITCENS_FORMS:
            vc, n_ = _m(both43[f"nsecens_{d_}_{tag}"])
            rr.add(f"modelab_nsecens_{d_}_{tag}_median_{OPEN_SET_NAME}", vc, unit="",
                   note=f"median censored out-of-sample NSE, Model {tag} ({d_}); n = {n_} wells (open set, D-392)")
    rr.add("modelab_nsecens_max_abs_change", max_change[0], unit="", well=max_change[1],
           note=f"largest per-well |censored - published| split NSE over both directions and Models A and B "
                f"({max_change[2]}, Model {max_change[3]}); 1.45.0")
    rr.add("modelab_nsecens_max_median_shift_all", float(max(shifts)) if shifts else np.nan, unit="",
           note="largest |censored - published| median split NSE over both directions and Models A and B (all wells); "
                "1.45.0")
    # Ordering: B over A (both censored against both published) and B over T (censored B against the published T)
    reversed_ = []
    for d_ in ("fwd", "rev"):
        (cA, pA), (cB, pB) = med[(d_, "A")], med[(d_, "B")]
        if np.isfinite(cA) and np.isfinite(pA) and (pB > pA) != (cB > cA):
            reversed_.append(f"B over A ({d_})")
        tT = _m(ab[f"nse_{d_}_T"])[0]
        pBall = _m(ab[f"nse_{d_}_B"])[0]
        cBall = _m(out[f"nsecens_{d_}_B"])[0]
        if np.isfinite(tT) and (pBall > tT) != (cBall > tT):
            reversed_.append(f"B over T ({d_})")
    material = material or bool(reversed_)
    rr.add("modelab_nsecens_n_orderings_reversed", len(reversed_), unit="",
           note="orderings of the published split test (B over A, B over T; each direction) that the censored fits "
                "reverse: " + (", ".join(reversed_) if reversed_ else "none") + "; 1.45.0")
    rr.add("modelab_nsecens_material_threshold", SPLITCENS_MATERIAL_NSE, unit="",
           note="the materiality rule, fixed before the check was run: a median NSE moving by more than this, or a "
                "reversed ordering; 1.45.0")
    rr.add("modelab_nsecens_material", int(material), unit="",
           note="1 if censoring the training side's dry months is material to the split test by that rule, else 0; "
                "1.45.0")
    rr.add("modelab_nsecens_verdict", "material" if material else "not material", unit="",
           note="the verdict in words; 1.45.0 (D-281, Martin 2026-12-27 option (b))")
    for d_ in ("fwd", "rev"):
        step(f"censored split {d_}: A {med[(d_, 'A')][1]:.3f} -> {med[(d_, 'A')][0]:.3f}, "
             f"B {med[(d_, 'B')][1]:.3f} -> {med[(d_, 'B')][0]:.3f}; "
             f"{int((out[f'n_dry_train_{d_}'] > 0).sum())} wells with a dry training month")
    result("censored split (D-281)", f"{'MATERIAL' if material else 'not material'}; largest median shift "
           f"{(max(shifts) if shifts else float('nan')):.4f}; identity {ident_max:.2g}")
    return out


GROUP_STYLE = (("open_dune", "open dune", "#d08c2c"), ("coastal_forest", "coastal forest", "#2c7fb8"),
               ("main_forest", "main forest", "#2f6b3a"), ("other_forest", "other forest", "#8e44ad"))


def _well_groups(wells) -> dict:
    """Each reference well's group key (GROUP_STYLE), from utils/well_sets.py, as the site map groups them."""
    from utils.well_sets import well_sets
    d = pd.DataFrame({"well": list(wells)})
    sets = {n: set(s_["well"]) for n, s_ in well_sets(d, name_col="well")}
    out = {}
    for w in wells:
        out[w] = ("open_dune" if w in sets["open_dune"] else "coastal_forest" if w in sets["coastal_forest"]
                  else "main_forest" if w in sets["main_forest"] else "other_forest")
    return out


def record_chart(lev: pd.DataFrame, lev_cols: dict, master: pd.DataFrame, no_fig: bool = False) -> pd.DataFrame:
    """1.36.0 (Martin 2026-12-21, Paper M v1_119: "we need a gant chart of well records"): every reference well's
    monthly record from RECORD_FIT_START to REFERENCE_CUTOFF_DATE, one row per well, grouped as the site map groups
    them and ordered within a group by first reading. A month is read (the group's colour), dry (dark grey: read as
    below the dipwell's base) or not read (white); flooded, inaccessible and lost months are light grey. The split
    (MODEL_AB_SPLIT_DATE) is marked. 48_11_well_records.csv: each well's first month read, months read and months
    read before the split, as data_sources() counts them."""
    st = pd.read_csv(INT_OBSERVATION_STATES, index_col=0, parse_dates=True)
    st.columns = [normalize_well_name(c) for c in st.columns]
    a, b = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
    months = pd.date_range(a, b, freq="MS")
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    ref = [normalize_well_name(w) for w in master["Name_Original"].astype(str).str.strip().str.lower().drop_duplicates()]
    grp = _well_groups(ref)
    rows = []
    for w in ref:
        h = lev[lev_cols[w]] if w in lev_cols else pd.Series(dtype=float)
        hs = h[(h.index >= a) & (h.index <= b)]
        first = h.dropna().index.min() if h.notna().any() else pd.NaT
        rows.append(dict(well=w, group=grp[w], first_month_read=(first.strftime("%Y-%m") if pd.notna(first) else ""),
                         months_read=int(hs.notna().sum()), months_read_before_split=int(hs[hs.index < split].notna().sum()),
                         months_in_span=len(months)))
    out = pd.DataFrame(rows)
    order = {g: i for i, (g, _l, _c) in enumerate(GROUP_STYLE)}
    out = out.assign(_g=out["group"].map(order)).sort_values(["_g", "first_month_read", "well"]).drop(columns="_g")
    # 1.50.0 (D-392 (2)-(3)): two columns appended - in the open set Paper M is defined on, and an edge well by D-349
    # (8)'s rule (kept and marked, never dropped; Martin's definition of an edge well is open). The open set is read
    # from utils/well_sets.open_set_wells(), whose first-read rule is this table's first_month_read; checked here.
    _o43 = set(open_set_wells())
    out[OPEN_SET_NAME] = out["well"].isin(_o43)
    _chk = set(out.loc[(out["group"] == "open_dune") & (out["first_month_read"] <= OPEN_SET_FIRST_READ_BY), "well"])
    if _chk != _o43:
        warn(f"open set (utils/well_sets) and 48_11 disagree: {sorted(_chk ^ _o43)}")
    from utils.cluster_series import is_edge
    out["edge_d349"] = out["well"].map(lambda w: bool(is_edge(w)))
    out.to_csv(OUT_48_RECORDS, index=False)
    saved(f"{OUT_48_RECORDS.name} ({len(out)} wells)")
    if no_fig:
        return out
    _draw_record_chart(out, st, months, split, GROUP_STYLE, OUT_48_RECORD_CHART)
    from utils.well_sets import paper_m_sets                 # 1.51.0 (D-393): the same chart, grouped as the redraft groups them
    pm = {w: k for k, v in paper_m_sets() for w in v}
    style = (("Open dune", "open dune", "#d08c2c"), ("late", "open dune, first read after 2010", "#e8bf85"),
             ("Main forest", "main forest", "#2f6b3a"), ("Coastal forest", "coastal forest", "#2c7fb8"),
             ("felled", "WMC3, felled December 2017", "#c0392b"), ("felled_block", "in or beside the felled block, not in the reference network", "#7d6ba8"))
    o2 = out.assign(group=[pm.get(w, "late" if g == "open_dune" else "felled") for w, g in zip(out["well"], out["group"])])
    from utils.config import FELLED_BLOCK_WELLS               # 1.55.0: drawn, not tabled; the reference network is unchanged
    fb = [dict(well=w, group="felled_block", first_month_read=st.index[st[w].isin(["measured", "dry_recorded"])][0].strftime("%Y-%m")) for w in FELLED_BLOCK_WELLS]
    o2 = pd.concat([o2, pd.DataFrame(fb)], ignore_index=True)
    k_ = {g: i for i, (g, _l, _c) in enumerate(style)}
    o2 = o2.assign(_g=o2["group"].map(k_)).sort_values(["_g", "first_month_read", "well"]).drop(columns="_g")
    _draw_record_chart_modern(o2, st, split, style, OUT_48_RECORD_CHART_PM)
    return out


def _draw_record_chart(out, st, months, split, GROUP_STYLE, fig_path) -> None:
    """The drawing half of record_chart() (1.51.0: split off, unchanged, so that it can be drawn on two groupings)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, to_rgba
    from matplotlib.patches import Patch
    from utils.render_utils import render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    colour = {g: c for g, _l, c in GROUP_STYLE}
    img = np.ones((len(out), len(months), 4))
    for i, r in enumerate(out.itertuples()):
        s_ = st[r.well].reindex(months) if r.well in st.columns else pd.Series(index=months, dtype=object)
        read = s_.isin(["measured", "interpolated"]).to_numpy()
        dry = s_.isin(["dry_recorded", "dry_inferred"]).to_numpy()
        other = s_.isin(["flooded", "inaccessible", "not_found"]).to_numpy()
        img[i, read] = to_rgba(colour[r.group])
        img[i, dry] = to_rgba("0.25")
        img[i, other] = to_rgba("0.78")
    fig, ax = plt.subplots(figsize=(7.2, 0.135 * len(out) + 1.4), dpi=300)
    x0, x1 = mdates_num(months[0]), mdates_num(months[-1] + pd.offsets.MonthBegin(1))
    ax.imshow(img, aspect="auto", interpolation="nearest", extent=(x0, x1, len(out), 0))
    ax.axvline(mdates_num(split), color="black", lw=0.9, ls="--")
    ax.text(mdates_num(split), -0.6, f" split, {split:%B %Y}", fontsize=7, va="bottom")
    ax.set_yticks(np.arange(len(out)) + 0.5)
    ax.set_yticklabels([w.upper() for w in out["well"]], fontsize=5)
    edges = np.flatnonzero(out["group"].to_numpy()[1:] != out["group"].to_numpy()[:-1]) + 1
    for e in edges:
        ax.axhline(e, color="black", lw=0.6)
    ax.xaxis_date()
    ax.tick_params(axis="x", labelsize=7)
    handles = [Patch(color=c, label=f"read ({l})") for _g, l, c in GROUP_STYLE]
    handles += [Patch(color="0.25", label="dry (below the dipwell's base)"),
                Patch(color="0.78", label="flooded, inaccessible or lost"),
                Patch(facecolor="white", edgecolor="0.6", label="not read")]
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=3, fontsize=6.5, frameon=False)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def _draw_record_chart_modern(out, st, split, GROUP_STYLE, fig_path) -> None:
    """1.52.0 (Martin 2026-12-30: "really we should just concentrate on the modern record and also what we're not showing is the start from
    the January 2010"): Paper M's record chart over the whole modern record, from the network's first reading (March 2005) to
    REFERENCE_CUTOFF_DATE, with RECORD_FIT_START and the split marked and the periods the paper fits or tests on drawn above."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from matplotlib.colors import to_rgba
    from matplotlib.patches import Patch
    from utils.config import COMPARISON_WINDOW_START
    from utils.render_utils import render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    colour = {g: c for g, _l, c in GROUP_STYLE}
    n = len(out)
    s0 = pd.Timestamp(st[[w for w in out["well"] if w in st.columns]].isin(["measured", "dry_recorded"]).any(axis=1).idxmax())
    fit0, end = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE) + pd.offsets.MonthBegin(1)
    months = pd.date_range(s0, pd.Timestamp(REFERENCE_CUTOFF_DATE), freq="MS")
    img = np.ones((n, len(months), 4))
    for i, r in enumerate(out.itertuples()):
        s_ = st[r.well].reindex(months) if r.well in st.columns else pd.Series(index=months, dtype=object)
        img[i, s_.isin(["measured", "interpolated"]).to_numpy()] = to_rgba(colour[r.group])
        img[i, s_.isin(["dry_recorded", "dry_inferred"]).to_numpy()] = to_rgba("0.25")
        img[i, s_.isin(["flooded", "inaccessible", "not_found"]).to_numpy()] = to_rgba("0.78")
    fig, ax = plt.subplots(figsize=(7.2, 0.135 * n + 1.7), dpi=300)
    X = mdates_num
    ax.imshow(img, aspect="auto", interpolation="nearest", extent=(X(s0), X(end), n, 0))
    for t_ in (fit0, split):
        ax.axvline(X(t_), color="black", lw=1.0, ls="--", zorder=4)
    tr = ax.get_xaxis_transform()
    for a_, b_, lev_, lab in ((s0, fit0, 0, "2005–09 check"), (fit0, end, 1, f"full record, from {fit0:%B %Y}"),
                              (fit0, split, 0, "before the split"), (pd.Timestamp(COMPARISON_WINDOW_START), end, 0, f"after the split (comparison window), from {split:%B %Y}")):
        y_ = 1.012 + 0.026 * lev_
        ax.plot([X(a_) + 20, X(b_) - 20], [y_, y_], transform=tr, color="#444444" if lev_ == 0 else "#888888", lw=2.6, solid_capstyle="butt", clip_on=False)
        ax.text((X(a_) + X(b_)) / 2, y_ + 0.004, lab, transform=tr, ha="center", va="bottom", fontsize=6.5)
    ax.set_yticks(np.arange(n) + 0.5)
    ax.set_yticklabels([w.upper() for w in out["well"]], fontsize=5.5)
    g_ = out["group"].to_numpy()
    for e in np.flatnonzero(g_[1:] != g_[:-1]) + 1:
        ax.axhline(e, color="black", lw=0.6, zorder=3)
    ax.xaxis_date(); ax.tick_params(axis="x", labelsize=7)
    ax.xaxis.set_major_locator(mdates.YearLocator(2, month=1, day=1)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    handles = [Patch(color=c, label=f"read ({l})") for _g, l, c in GROUP_STYLE]
    handles += [Patch(color="0.25", label="dry (below the dipwell's base)"), Patch(color="0.78", label="flooded, inaccessible or lost"),
                Patch(facecolor="white", edgecolor="0.6", label="not read")]
    fig.legend(handles=handles, loc="lower center", ncol=3, fontsize=6.5, frameon=False)
    h_ = fig.get_size_inches()[1]
    fig.subplots_adjust(left=0.075, right=0.985, top=1 - 0.5 / h_, bottom=0.8 / h_)
    render_figure(fig, fig_path)
    plt.close(fig)


def mdates_num(t) -> float:
    import matplotlib.dates as mdates
    return float(mdates.date2num(pd.Timestamp(t).to_pydatetime()))


WINDOW_FORM_SOURCE = {
    "water_budget": "08_perwell_nse WB_beta_1_recharge/WB_beta_2_atmospheric_draw (Script 08, the fit Table 2 scores); "
                    "a well Script 08 does not benchmark: fit_ssm intercept=False, fixed_beta_3=0 on the comparison "
                    "window, as Script 39's wb_fit",
    "tlm": "08_perwell_nse TLM_beta_1_recharge/TLM_beta_2_atmospheric_draw/TLM_alpha (Script 08; Table 3's TLM); a well "
           "Script 08 does not benchmark: fit_ssm intercept=True, fixed_beta_3=0 on the comparison window, as Script "
           "39's tlm_fit",
    "fixed_floor": "03_master_data beta_*_model_a (Script 03, comparison window; the hindcasts' and Table 3's fixed floor)",
    "fitted_floor": "03_16 alpha_B, beta_*_B (Script 03, comparison window; the hindcasts' and Table 3's fitted floor)",
}


def window_coefficients(master: pd.DataFrame, mb: pd.DataFrame) -> tuple[dict, dict]:
    """1.39.0 (Martin 2026-12-22: "yes, build the Table 2 figure and refit Figures 4 and 5"; his rule, "If we are just
    using the record from 2018, then that's what we should show"): each reference well's comparison-window coefficients
    (COMPARISON_WINDOW_START to REFERENCE_CUTOFF_DATE, the 98 months of LCSC_DATA_LIMIT), read from the stores the
    hindcasts (Script 39), the projections and Paper M Table 3 read, not refitted here:
      fitted floor  03_16 (mb, level 'well'): alpha_B, beta_1_B, beta_2_B, beta_3_B, at drainage_datum_m;
      fixed floor   03_master_data *_model_a, at DRAINAGE_DATUM;
      TLM           08_perwell_nse TLM_* (Script 08's OLS on the window; Table 3's TLM coefficients);
      water budget  08_perwell_nse WB_* (Script 08's fit through the origin on the same rows).
    Script 08 leaves out a well with fewer than BENCHMARK_MIN_WINDOW_MONTHS window months; there the TLM and the water
    budget are fitted by fit_ssm on the window exactly as Script 39's tlm_fit and wb_fit fit them (which reproduce
    Script 08's coefficients to rounding at the wells both fit). Returns ({well: {form: fit dict}}, {well: {form:
    source}}), the fit dicts in fit_ssm's keys, so _free_run_series and the 1930 runs take them unchanged."""
    from utils.config import RECLEN_MIN_FIT_MONTHS
    pw = pd.read_csv(OUT_08_PERWELL_NSE)
    pw["_n"] = pw["Well_Normalized"].astype(str).apply(normalize_well_name)
    pw = pw.set_index("_n")
    md = master.set_index("_n")
    wc = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc_cols = {normalize_well_name(c): c for c in wc.columns}
    cl39 = pd.read_csv(INT_CLIMATE, index_col=0, parse_dates=True)
    coefs, src = {}, {}
    for w in sorted(set(md.index) | set(mb.index)):
        f, s = {}, {}
        if w in mb.index and np.isfinite(float(mb.at[w, "beta_3_B"])):
            r = mb.loc[w]
            f["fitted_floor"] = {"beta_1_recharge": float(r["beta_1_B"]), "beta_2_atmospheric_draw": float(r["beta_2_B"]),
                                 "beta_3_drainage": float(r["beta_3_B"]), "alpha": float(r["alpha_B"]),
                                 "drainage_datum": float(r["drainage_datum_m"])}
            s["fitted_floor"] = "03_16"
        if w in md.index and np.isfinite(float(md.at[w, "beta_3_drainage_model_a"])):
            r = md.loc[w]
            f["fixed_floor"] = {"beta_1_recharge": float(r["beta_1_recharge_model_a"]),
                                "beta_2_atmospheric_draw": float(r["beta_2_atmospheric_draw_model_a"]),
                                "beta_3_drainage": float(r["beta_3_drainage_model_a"]), "alpha": 0.0,
                                "drainage_datum": DRAINAGE_DATUM}
            s["fixed_floor"] = "03_master_data"
        if w in pw.index and np.isfinite(float(pw.at[w, "TLM_alpha"])):
            r = pw.loc[w]
            f["tlm"] = {"beta_1_recharge": float(r["TLM_beta_1_recharge"]),
                        "beta_2_atmospheric_draw": float(r["TLM_beta_2_atmospheric_draw"]), "beta_3_drainage": 0.0,
                        "alpha": float(r["TLM_alpha"]), "drainage_datum": DRAINAGE_DATUM}
            f["water_budget"] = {"beta_1_recharge": float(r["WB_beta_1_recharge"]),
                                 "beta_2_atmospheric_draw": float(r["WB_beta_2_atmospheric_draw"]),
                                 "beta_3_drainage": 0.0, "alpha": 0.0, "drainage_datum": DRAINAGE_DATUM}
            s["tlm"] = s["water_budget"] = "08_perwell_nse"
        elif w in wc_cols:
            h = pd.to_numeric(wc[wc_cols[w]], errors="coerce").dropna()
            for tag, icpt in (("tlm", True), ("water_budget", False)):
                try:
                    ft = fit_ssm(h, cl39, lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT, intercept=icpt, fixed_beta_3=0.0,
                                 min_obs=RECLEN_MIN_FIT_MONTHS, start=RECORD_FIT_START)
                except Exception as e:                                   # noqa: BLE001
                    warn(f"{w}: {tag} window fit failed ({type(e).__name__}: {e})")
                    ft = None
                if ft is not None:
                    f[tag] = {"beta_1_recharge": float(ft["beta_1_recharge"]),
                              "beta_2_atmospheric_draw": float(ft["beta_2_atmospheric_draw"]), "beta_3_drainage": 0.0,
                              "alpha": float(ft["alpha"]) if icpt else 0.0, "drainage_datum": DRAINAGE_DATUM}
                    s[tag] = "fit_ssm window (as Script 39)"
        coefs[w], src[w] = f, s
    return coefs, src


def water_budget_fig(lev: pd.DataFrame, lev_cols: dict, cl: pd.DataFrame, coefs: dict, src: dict,
                     no_fig: bool = False) -> pd.DataFrame:
    """1.36.0 (Martin 2026-12-21: "fig 2b should have the tlm as well and only the open dune. it should also have rain
    and PET, you could show the 3 ET models"): Paper M Figure 2b, at the open-dune well of Figure 3 (48_07's). Top:
    monthly rainfall and PET by the three methods the paper uses - Thornthwaite (the forcing), Oudin (48_10) and
    Penman-Monteith from the MIDAS hourly weather (Script 50e's 50_31, which ends with those files). Below: the
    observed level, and the free runs of the water budget (fit_ssm intercept=False, fixed_beta_3=0), the TLM
    (intercept=True, fixed_beta_3=0), and (Martin: "should we also run a fitted and fixed floor model too?"; "2b
    sould be a seperate figure") the fixed-floor (intercept=False) and fitted-floor (intercept=True) models, each started
    at the first reading of RECORD_FIT_START onward and run to the cutoff. 1.39.0: on the well's comparison-window
    coefficients (window_coefficients; until 1.38.0 each form was fitted here on RECORD_FIT_START to the cutoff), the
    window shaded. <form>_nse scores the whole run (2010 to the cutoff, so 2010-17 out of sample); <form>_nse_window
    the comparison window's months alone. 48_12_water_budget.csv holds the series."""
    from utils.paths import OUT_50_PET_ALT
    sel = pd.read_csv(OUT_48_SPLIT_FREE_RUN)[["well_set", "well"]].drop_duplicates()
    sel = sel[sel["well_set"] == "open_dune"].iloc[0]
    a, b = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
    h = lev[lev_cols[normalize_well_name(str(sel["well"]))]].dropna()
    h = h[(h.index >= a) & (h.index <= b)]
    cw = pd.Timestamp(COMPARISON_WINDOW_START)
    wkey = normalize_well_name(str(sel["well"]))
    wf, wsrc = coefs.get(wkey, {}), src.get(wkey, {})
    runs, nses, nses_w = {}, {}, {}
    for tag, icpt in (("water_budget", False), ("tlm", True), ("fixed_floor", False), ("fitted_floor", True)):
        ft = wf.get(tag)                     # 1.39.0: the comparison-window coefficients, not a 2010-26 refit
        if ft is None:
            warn(f"48_12: no comparison-window {tag} coefficients at {wkey}")
        d_ = ft["drainage_datum"] if ft is not None else DRAINAGE_DATUM
        runs[tag] = _free_run_series(h, cl, ft, icpt, d_)
        nses[tag] = _free_run_nse(h, cl, ft, icpt, d_)[0]
        s_ = runs[tag]
        if s_ is not None:                   # the window's months alone, the same run
            o = drop_filled(h[h.index >= cw], h.name)   # 1.46.0 (D-387): read months only
            m = s_.reindex(o.index)
            ok = m.notna()
            den = float(((o[ok] - o[ok].mean()) ** 2).sum())
            nses_w[tag] = 1.0 - float(((o[ok] - m[ok]) ** 2).sum()) / den if den > 0 else np.nan
        else:
            nses_w[tag] = np.nan
    months = pd.date_range(a, b, freq="MS")
    oud = pd.read_csv(OUT_48_OUDIN_MONTHLY, parse_dates=["Date"]).set_index("Date")["oudin"]
    if OUT_50_PET_ALT.exists():   # Script 50e writes it later in the run: a first pass draws two PET methods, not three
        pm = pd.read_csv(OUT_50_PET_ALT, parse_dates=["month"]).set_index("month")["midas_pm"]
    else:
        print(f"  [WARNING] {OUT_50_PET_ALT.name} not found - Penman-Monteith left out of 48_12")
        pm = pd.Series(dtype=float)
    out = pd.DataFrame({"month": months.strftime("%Y-%m"),
                        "rain_mm": 1000.0 * cl["P_m"].reindex(months).to_numpy(),
                        "pet_thornthwaite_mm": 1000.0 * cl["PET"].reindex(months).to_numpy(),
                        "pet_oudin_mm": 1000.0 * oud.reindex(months).to_numpy(),
                        "pet_penman_monteith_mm": 1000.0 * pm.reindex(months).to_numpy(),
                        "observed_m": h.reindex(months).to_numpy()})
    for tag in runs:
        out[f"{tag}_m"] = runs[tag].reindex(months).to_numpy() if runs[tag] is not None else np.nan
        out[f"{tag}_nse"] = nses[tag]
        out[f"{tag}_nse_window"] = nses_w[tag]                         # 1.39.0
        out[f"coef_source_{tag}"] = wsrc.get(tag, "")
    out["fit_window"] = f"{cw:%Y-%m} to {b:%Y-%m}"
    out.insert(0, "well", sel["well"])
    out.to_csv(OUT_48_WATER_BUDGET, index=False, float_format="%.6g")
    saved(f"{OUT_48_WATER_BUDGET.name} ({len(out)} months, {sel['well']})")
    if no_fig:
        return out
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from utils.render_utils import render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    t = months
    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(7.2, 6.0), dpi=300, sharex=True,
                                   gridspec_kw=dict(height_ratios=[1.0, 1.25]))
    ax0.bar(t, out["rain_mm"], width=25, color="#9ecae1", lw=0, label="rainfall")
    ax0.plot(t, out["pet_thornthwaite_mm"], color="#d08c2c", lw=1.3, label="PET, Thornthwaite (the forcing)")
    ax0.plot(t, out["pet_oudin_mm"], color="#8c510a", lw=1.0, ls="--", label="PET, Oudin")
    ax0.plot(t, out["pet_penman_monteith_mm"], color="#01665e", lw=1.0, ls=":", label="PET, Penman–Monteith")
    ax0.set_ylabel("mm/month", fontsize=8)
    ax0.set_title("Climate (warren rain record; PET from RAF Valley)", fontsize=9, loc="left")
    ax0.legend(loc="upper left", fontsize=6.5, frameon=False, ncol=2)
    ax1.axvspan(cw, b, color="0.93", lw=0, zorder=0, label=f"comparison window (fitted), {cw:%Y}\u2013{b:%Y}")
    ax1.plot(h.index, h.values, color="black", lw=1.3, label="observed")
    styles = (("water_budget", "water budget", "#7b3294", "-."), ("tlm", "TLM", "#D55E00", ":"),
              ("fixed_floor", f"fixed-floor model, {DRAINAGE_DATUM:.1f} m", "#8a8a8a", "--"),
              ("fitted_floor", "fitted-level model", "#1f7a4d", "-"))   # Figure 4's colours for the three it shares
    for tag, label, c_, ls_ in styles:
        if runs[tag] is not None:
            ax1.plot(runs[tag].index, runs[tag].values, color=c_, lw=1.2, ls=ls_, label=f"{label} (NSE {_mn(nses[tag])})")
    ax1.set_title(f"{str(sel['well']).upper()} (open dune)", fontsize=9, loc="left")
    ax1.set_ylabel("water table (m; 0 = ground)", fontsize=8)
    ax1.legend(loc="upper left", fontsize=7, frameon=False)
    for ax in (ax0, ax1):
        ax.grid(True, ls="--", alpha=0.4, lw=0.5)
        ax.tick_params(labelsize=7)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.tight_layout()
    render_figure(fig, OUT_48_WATER_BUDGET_FIG)
    plt.close(fig)
    graphical_abstract_fig4(out)     # 1.43.0: graphical-abstract candidate B, from the same frame
    return out


GA4_FORMS = (("water_budget", "water budget", "#7b3294", "-."), ("tlm", "TLM", "#D55E00", ":"),
             ("fixed_floor", f"fixed floor, {DRAINAGE_DATUM:.1f} m", "#8a8a8a", "--"),
             ("fitted_floor", "fitted level", "#1f7a4d", "-"))   # 48_12's styles (Paper M Figure 4)
GA4_FORCING_STRIP = True   # 1.43.0: the rainfall/PET strip, kept while it reads at 13 cm (two series only)


def graphical_abstract_fig4(out: pd.DataFrame) -> None:
    """1.43.0 (Martin 2026-12-27, the graphical abstract; coordinator: "a landscape, simplified Figure 4 from the same
    script and data that draw Figure 4"): 50_63b_graphical_abstract_fig4.png (paths.OUT_48_GRAPHICAL_ABSTRACT_FIG4),
    graphical-abstract candidate B, a separate submission file embedded in no ODT. Drawn from 48_12's own frame (the
    series of 48_12_water_budget.csv): the observed level and the four free runs, started at the first reading, the
    comparison window shaded; above them, if GA4_FORCING_STRIP, monthly rainfall and Thornthwaite PET (the forcing;
    Oudin and Penman-Monteith are left out to keep the strip legible). No well or site name: the panel reads "one well,
    run freely from its first reading". Landscape, large type for 13 cm, one shared legend, no NSE."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    from utils.render_utils import render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    FS, FT = 12.5, 14
    t = pd.to_datetime(out["month"])
    cw, b = pd.Timestamp(COMPARISON_WINDOW_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
    if GA4_FORCING_STRIP:
        fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(8.0, 3.9), sharex=True,
                                       gridspec_kw=dict(height_ratios=[0.8, 2.2]))
        ax0.bar(t, out["rain_mm"], width=25, color="#9ecae1", lw=0)
        ax0.plot(t, out["pet_thornthwaite_mm"], color="#d08c2c", lw=1.8)
        ax0.set_ylabel("mm", fontsize=FS)
        ax0.set_yticks([0, 100, 200])
        ax0.tick_params(labelsize=FS)
        ax0.text(0.01, 0.93, "rainfall and evaporation", transform=ax0.transAxes, fontsize=FS - 1.5, color="0.3",
                 va="top")
        ax0.grid(True, ls="--", alpha=0.4, lw=0.6)
    else:
        fig, ax1 = plt.subplots(figsize=(8.0, 3.2))
        ax0 = None
    ax1.axvspan(cw, b, color="0.92", lw=0, zorder=0)
    ax1.text(cw + (b - cw) / 2, 0.96, "fitted", transform=ax1.get_xaxis_transform(), ha="center", va="top",
             fontsize=FS - 1.5, color="0.35")
    ax1.plot(t, out["observed_m"], color="black", lw=2.0, zorder=5)
    for tag, _label, c_, ls_ in GA4_FORMS:
        ax1.plot(t, out[f"{tag}_m"], color=c_, ls=ls_, lw=2.0 if tag == "fitted_floor" else 1.6,
                 zorder=4 if tag == "fitted_floor" else 3)
    ax1.set_ylabel("water table (m)", fontsize=FS)
    ax1.tick_params(labelsize=FS)
    ax1.grid(True, ls="--", alpha=0.4, lw=0.6)
    ax1.xaxis.set_major_locator(mdates.YearLocator(4))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    (ax0 or ax1).set_title("One well, run freely from its first reading", fontsize=FT, loc="left", weight="bold")
    h = [Line2D([0], [0], color="black", lw=2.0)] + [Line2D([0], [0], color=c_, ls=ls_, lw=2.0)
                                                    for _t, _l, c_, ls_ in GA4_FORMS]
    lab = ["observed"] + [l for _t, l, _c, _s in GA4_FORMS]
    if GA4_FORCING_STRIP:
        h += [Patch(color="#9ecae1"), Line2D([0], [0], color="#d08c2c", lw=1.8)]
        lab += ["rainfall", "evaporation demand (PET)"]
    fig.legend(h, lab, loc="center left", bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=FS, handlelength=2.6)
    fig.tight_layout()
    render_figure(fig, OUT_48_GRAPHICAL_ABSTRACT_FIG4)
    plt.close(fig)


MEAN1930_FORMS = (("water_budget", False, 0.0, "water budget", "#7b3294", "-."),
                  ("tlm", True, 0.0, "TLM", "#D55E00", ":"),
                  ("fixed_floor", False, None, f"fixed-floor model, {DRAINAGE_DATUM:.1f} m", "#8a8a8a", "--"),
                  ("fitted_floor", True, None, "fitted-level model", "#1f7a4d", "-"))   # 48_12's styles
MEAN1930_START = {"water_budget": "the well's mean observed level over its fit window (the comparison window; no level to return to; Script 39 1.27.0)",
                  "tlm": "the well's mean observed level over its fit window (the comparison window), alpha carried forward (Script 39 1.26.0)",
                  "fixed_floor": f"its own equilibrium (equilibrium_depth on the climate record's mean P and PET, datum {DRAINAGE_DATUM:.1f} m)",
                  "fitted_floor": "its own equilibrium at its fitted base (datum less alpha/beta_3, alpha 0), as _spun_run_nse"}


def well_run_1930(lev: pd.DataFrame, lev_cols: dict, cl: pd.DataFrame, coefs: dict, src: dict, well: str,
                  no_fig: bool = False) -> pd.DataFrame:
    """1.42.0 (Martin 2026-12-25, coordinator card PM137-fig6: Paper M Figure 6 redrawn at D8, one panel; until 1.41.0
    open_dune_mean_1930, the mean over the open-dune wells with a 2010-2026 panel and the wells-read count, both dropped).
    48_13 at ONE well, `well` - 48_12's well (D8, the open-dune well of 48_07, Paper M Figure 3), so Figures 5 and 6 show
    the same well. The four forms of 48_12 - the water budget (fit_ssm intercept=False, fixed_beta_3=0), the TLM
    (intercept=True, fixed_beta_3=0), the fixed-floor (intercept=False) and the fitted-floor (intercept=True) models - on
    the well's comparison-window coefficients (window_coefficients, 1.39.0), each run ONCE, continuously, from the first
    month of the climate record (the climate's one missing month dropped, as Script 39 and _spun_run_nse drop it) to the
    cutoff with hindcast_well. Starts, as Script 39 starts each form from 1930:
      fixed floor   at its own equilibrium, equilibrium_depth on the record's mean P and PET, datum DRAINAGE_DATUM;
      fitted floor  at its own equilibrium at its fitted base (DRAINAGE_DATUM - alpha/beta_3, alpha 0), as _spun_run_nse;
      TLM           at the well's mean observed level over the comparison window, alpha carried forward (39 1.26.0);
      water budget  at the same mean level, no constant (39 1.27.0).
    A floor whose beta_3 is not positive has no equilibrium and is not run. Levels in m relative to ground, negative
    below. out.attrs carries, per form, the mean bias over the readings from RECORD_FIT_START to the cutoff and the NSE
    over the comparison window's readings (the same run, scored where the well was read)."""
    w = normalize_well_name(str(well).strip().lower())
    a, b = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
    cw = pd.Timestamp(COMPARISON_WINDOW_START)
    c = cl[["P_m", "PET"]].apply(pd.to_numeric, errors="coerce").dropna()   # as Script 39's load_inputs
    p_mean, pet_mean = float(c["P_m"].mean()), float(c["PET"].mean())
    first_month = c.index.min()
    h = lev[lev_cols[w]].dropna()
    h = h[(h.index >= a) & (h.index <= b)]
    h_win = h[h.index >= cw]                         # the comparison window, the forms' fit window
    h0_mean = float(h_win.mean()) if len(h_win) else np.nan
    runs = {}
    for tag, icpt, b3_, *_ in MEAN1930_FORMS:
        ft = coefs.get(w, {}).get(tag)
        if ft is None:
            warn(f"48_13: no comparison-window {tag} coefficients at {w}")
            continue
        b1, b2, b3 = ft["beta_1_recharge"], ft["beta_2_atmospheric_draw"], ft["beta_3_drainage"]
        if b3_ == 0.0:
            if not np.isfinite(h0_mean):
                continue
            alpha = float(ft["alpha"]) if icpt else 0.0
            sim, _ = hindcast_well(c, (b1, b2, 0.0), h0_mean, first_month, b, 1.0,
                                   drainage_datum=DRAINAGE_DATUM, alpha=alpha)
        else:
            if not np.isfinite(b3) or b3 <= 0:
                continue
            datum = ft["drainage_datum"] - (ft["alpha"] / b3 if icpt else 0.0)
            h0 = equilibrium_depth((b1, b2, b3), p_mean, pet_mean, drainage_datum=datum)
            if not np.isfinite(h0):
                continue
            sim, _ = hindcast_well(c, (b1, b2, b3), h0, first_month, b, 1.0, drainage_datum=datum)
        runs[tag] = sim
    months = pd.date_range(first_month, b, freq="MS")
    obs = h.reindex(months)
    out = pd.DataFrame({"month": months.strftime("%Y-%m"), "observed_m": obs.to_numpy()})
    _scored = pd.Series(~is_filled(lev_cols[w], months), index=months)   # 1.46.0 (D-387): filled months drawn, never scored
    bias, nse_w = {}, {}
    for tag, *_ in MEAN1930_FORMS:
        r = runs[tag].reindex(months) if tag in runs else pd.Series(np.nan, index=months)
        out[f"{tag}_m"] = r.to_numpy()
        ok = obs.notna() & r.notna() & _scored
        bias[tag] = float((r[ok] - obs[ok]).mean()) if ok.any() else np.nan
        okw = ok & (months >= cw)
        o_, s_ = obs[okw], r[okw]
        den = float(((o_ - o_.mean()) ** 2).sum())
        nse_w[tag] = 1.0 - float(((o_ - s_) ** 2).sum()) / den if den > 0 else np.nan
        out[f"{tag}_nse_window"] = nse_w[tag]
        out[f"start_{tag}"] = MEAN1930_START[tag]
        out[f"coef_source_{tag}"] = src.get(w, {}).get(tag, "")
    out["fit_window"] = f"{cw:%Y-%m} to {b:%Y-%m}"
    out.insert(0, "well", w.upper())
    out.attrs["bias"], out.attrs["nse_window"], out.attrs["runs"] = bias, nse_w, sorted(runs)
    out.to_csv(OUT_48_OPEN_DUNE_MEAN_1930, index=False, float_format="%.6g")
    saved(f"{OUT_48_OPEN_DUNE_MEAN_1930.name} ({len(out)} months, {w.upper()})")
    for tag in runs:
        sub = out.set_index("month")[f"{tag}_m"]
        result(f"48_13 {tag}", f"{w.upper()}: max {sub.max():+.2f} m, min {sub.min():+.2f} m, mean bias "
               f"{a:%Y}-cutoff {bias[tag]:+.2f} m, NSE {cw:%Y}-cutoff {nse_w[tag]:.2f}")
    if no_fig:
        return out
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from utils.render_utils import render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    from matplotlib.ticker import FuncFormatter
    minus = FuncFormatter(lambda v, _p: f"{v:g}".replace("-", "\u2212"))
    fig, ax = plt.subplots(1, 1, figsize=(7.2, 3.8), dpi=300)
    ax.axvspan(cw, b, color="0.93", lw=0, zorder=0, label=f"comparison window (fitted), {cw:%Y}\u2013{b:%Y}")
    for tag, _i, _b, label, c_, ls_ in MEAN1930_FORMS:
        if tag in runs:
            ax.plot(months, out[f"{tag}_m"], color=c_, lw=1.0, ls=ls_, label=label)
    ax.plot(months, out["observed_m"], color="black", lw=1.1, label="observed")
    ax.set_title(f"{w.upper()} (open dune): free runs from {first_month:%B %Y}", fontsize=9, loc="left")
    ax.legend(loc="lower left", fontsize=7, frameon=False, ncol=2)
    ax.set_ylabel("water table (m; 0 = ground,\nnegative below)", fontsize=8)
    ax.yaxis.set_major_formatter(minus)
    ax.grid(True, ls="--", alpha=0.4, lw=0.5)
    ax.tick_params(labelsize=7)
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    fig.tight_layout()
    render_figure(fig, OUT_48_OPEN_DUNE_MEAN_1930_FIG)
    plt.close(fig)
    _long_record_periods(out, c, months, runs, cw, b, w)
    return out


def _long_record_periods(out, c, months, runs, cw, b, w) -> None:
    """1.53.0 (Martin 2026-12-30: "highlight where Ranwell's data was, where the 1989 to 96 data is ... the wet period in 2000
    ... 2005 to 2009"): 48_13 under the rainfall less PET of the three years before each month, with the periods the paper
    tests or explains marked on all three panels. out.attrs["net36"] carries the three-year means for the longrec_* keys."""
    import matplotlib.pyplot as plt
    import matplotlib.dates as mdates
    from matplotlib.ticker import FuncFormatter
    from utils import config
    from utils.paths import OUT_48_PERIODS_FIG
    from utils.hindcast_utils import load_ccw
    from utils.render_utils import balance_level_names
    minus = FuncFormatter(lambda v, _p: f"{v:g}".replace("-", "\u2212"))
    ccw = load_ccw()[0]["month"]
    r0, r1 = (pd.Period(x, "M").to_timestamp() for x in config.RANWELL_HINDCAST_SPAN)
    end = pd.offsets.MonthEnd(0)
    T = pd.Timestamp
    spans = [("Ranwell\n1951\u201353", r0, r1 + end, "#9ecae1", None), ("CCW\n1989\u201396", ccw.min(), ccw.max() + end, "#fdd0a2", None),
             ("wet\n1998\u2013\n2000", T("1998-01-01"), T("2000-12-31"), "#6baed6", "///"),
             ("network\nstarts\n2005\u201309", T("2005-03-01"), T("2009-12-31"), "#c7e9c0", None),
             ("fitted\n2018\u201326", cw, b + end, "0.87", None)]
    full = c.reindex(pd.date_range(c.index.min(), c.index.max(), freq="MS"))
    net = (full["P_m"] - full["PET"]) * 1000.0
    net3 = net.rolling(36, min_periods=35).mean() * 12.0          # one climate month is missing (June 1941)
    fig, (a0, a1, a2) = plt.subplots(3, 1, figsize=(7.2, 7.6), dpi=200, sharex=True, gridspec_kw={"height_ratios": [1.0, 1.15, 1.15]})
    for ax in (a0, a1, a2):
        for _t, s_, e_, col, hatch in spans:
            ax.axvspan(s_, e_, facecolor=col, alpha=0.55, lw=0, zorder=0)
            if hatch:
                ax.axvspan(s_, e_, facecolor="none", edgecolor="#2171b5", hatch=hatch, lw=0, alpha=0.45, zorder=0)
        ax.grid(True, ls="--", alpha=0.35, lw=0.5); ax.tick_params(labelsize=7.5); ax.yaxis.set_major_formatter(minus)
    for t_, s_, e_, _c, _h in spans:
        a0.annotate(t_, (s_ + (e_ - s_) / 2, 1.0), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=7, linespacing=1.05)
    out.attrs["net36"] = net3
    m_ = float(net.loc[config.RECORD_START_DISPLAY:config.REFERENCE_CUTOFF_DATE].mean() * 12.0)
    a0.axhline(m_, color="0.35", lw=0.8, ls=":", label="mean, April 2005 to February 2026")
    a0.plot(net3.index, net3, color="#08519c", lw=1.2, label="rainfall less PET, mean of the three years before each month")
    a0.set_ylabel("rainfall less PET\n(mm a year)", fontsize=8)
    a0.set_ylim(0, float(net3.max()) * 1.24); a0.legend(loc="upper left", fontsize=6.8, frameon=False, ncol=2)
    a0.set_title("(a)", fontsize=9, loc="left", y=0.02, x=0.008)
    for tag, _i, _b, label, c_, ls_ in MEAN1930_FORMS:
        if tag in runs:
            a1.plot(months, out[f"{tag}_m"], color=c_, lw=1.0, ls=ls_, label=label)
    a1.plot(months, out["observed_m"], color="black", lw=1.1, label=f"observed, {w.upper()}")
    a1.set_ylabel("water table (m; 0 = ground,\nnegative below)", fontsize=8)
    a1.legend(loc="upper left", fontsize=7, frameon=False, ncol=1)
    a1.set_title("(b)", fontsize=9, loc="left", y=0.02, x=0.008)
    for tag, _i, _b, label, c_, ls_ in MEAN1930_FORMS:
        if tag in runs and _b != 0.0:                          # the two floors alone, on a scale that shows them
            a2.plot(months, out[f"{tag}_m"], color=c_, lw=1.0, ls=ls_)
    a2.plot(months, out["observed_m"], color="black", lw=1.0)
    a2.set_ylabel("water table (m; 0 = ground,\nnegative below)", fontsize=8)
    a2.set_title("(c) the two models with a floor, enlarged", fontsize=8, loc="left", y=0.02, x=0.008)
    a2.set_ylim(top=0.45); a2.set_ylim(bottom=a2.get_ylim()[0] - 0.25)
    a1.set_xlim(T("1930-01-01"), T("2027-06-01")); a2.xaxis.set_major_locator(mdates.YearLocator(10)); a2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    balance_level_names(fig)
    fig.tight_layout()
    fig.savefig(OUT_48_PERIODS_FIG, dpi=200, bbox_inches="tight")
    plt.close(fig)
    saved(OUT_48_PERIODS_FIG.name)


# 1.29.0: the wells Paper M's text names; since 1.40.0 every well is labelled and these are the bold ones.
# 1.47.0 (D-389): the open-dune well of Figures 4 and 5 is no longer typed here ("d8" was); site_map() appends
# 48_07's pick, the well water_budget_fig() plots, so the bold well and the figures' well cannot disagree.
# 1.48.0 (D-389; Martin, card rv19-02 on the review of PaperM_JoH v1_19): the bold set is a RULE, built by
# site_map_bold_wells(). 1.49.0 (D-391; Martin, card rv22-03 "Use this set"): Figure 7 (Script 50b's 50_56) now draws
# the spread across every well, so it plots no single well and its wells leave the set (split_figure_wells() and
# FIG7_SETS removed). The rule, as Figure 1's caption states it: "in bold, the well Figures 4 and 5 plot and the wells
# whose runs Sections 4.4, 4.6 and 4.7 discuss by name" - the first from the pipeline's own choice (48_12's well,
# config.FIGURE_WELL_FIXED), the rest, which no output can choose, kept here in one place with where each is discussed:
#   Section 4.4 (the 1989-96 hindcast, Figure 9's single-well panels): NW9, NW11, NW13 and WMC3, each run discussed
#     on its own; NW6 is named there only for its distance to the forest edge, so it is NOT bold;
#   Section 4.6: CEH14, the fixed floor's negative beta_3 and diverging free run;
#   Section 4.7.3: CEH13 and CEH14, the main-forest wells the fitted floor cannot identify.
# CEH17 and CEH19, named in Section 4.7.1 as coastal controls of the clearfell test, have no run discussed there.
# If the paper's text changes which runs it discusses, change this constant.
SITE_MAP_TEXT_WELLS = ("nw9", "nw11", "nw13", "wmc3", "ceh14", "ceh13")


def site_map_bold_wells(fig_well: str | None) -> tuple[str, ...]:
    """1.48.0 (D-389); 1.49.0 (D-391): Figure 1's bold set, by Martin's rule - the well Figures 4 and 5 plot, plus
    SITE_MAP_TEXT_WELLS. Order: as listed, duplicates dropped."""
    seq = ([normalize_well_name(fig_well)] if fig_well else []) + [normalize_well_name(w) for w in SITE_MAP_TEXT_WELLS]
    return tuple(dict.fromkeys(w.lower() for w in seq))


def _well_sort_key(w: str):
    m = re.match(r"([A-Za-z]+)(\d+)(.*)", w)
    return (m.group(1).upper(), int(m.group(2)), m.group(3)) if m else (w.upper(), 0, "")


def _artist_boxes(o, renderer, ax) -> list:
    """1.40.0: display-space boxes (x0, y0, x1, y1) of what a well label must keep off - one per marker of a scatter,
    sized by its marker, or the extent of a text or legend."""
    from matplotlib.collections import PathCollection
    if isinstance(o, PathCollection):
        off = ax.transData.transform(o.get_offsets())
        sz = o.get_sizes()
        out = []
        for i, (x, y) in enumerate(off):
            rad = (float(sz[i % len(sz)]) ** 0.5) / 2 * ax.figure.dpi / 72.0
            out.append((x - rad, y - rad, x + rad, y + rad))
        return out
    b = o.get_window_extent(renderer)
    return [(b.x0, b.y0, b.x1, b.y1)]


def _overlap(a, b) -> float:
    """Area two (x0, y0, x1, y1) boxes share."""
    return max(0.0, min(a[2], b[2]) - max(a[0], b[0])) * max(0.0, min(a[3], b[3]) - max(a[1], b[1]))


def _label_units(pts: pd.DataFrame, named: set, merge_m: float) -> list:
    """1.40.0: the labels to draw - one per well, except that unnamed wells whose markers all but coincide (chained
    within `merge_m` metres) share one label: "T41A–D" for a run of letter suffixes, otherwise the names joined. Each
    unit is (text, bold, [row positions], tail). A well the text names is never merged, so it keeps its own bold label;
    an unnamed well on the same spot as one (NW13 and WMC4 are 1 m apart) is written after it, in plain type ("tail")."""
    import re
    idx = list(pts.index)
    e, n = pts["E"].astype(float).to_numpy(), pts["N"].astype(float).to_numpy()
    parent = list(range(len(idx)))

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    for i in range(len(idx)):
        for j in range(i + 1, len(idx)):
            if idx[i] in named or idx[j] in named:
                continue
            if np.hypot(e[i] - e[j], n[i] - n[j]) < merge_m:
                parent[root(j)] = root(i)
    groups = {}
    for i in range(len(idx)):
        groups.setdefault(root(i), []).append(i)
    def nat(s_):
        return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s_)]
    # a well on the same spot as a named well (within merge_m / 7, 5 m here) is written after the named well's label
    attach = {}
    for i in range(len(idx)):
        if idx[i] in named:
            continue
        for j in range(len(idx)):
            if idx[j] in named and np.hypot(e[i] - e[j], n[i] - n[j]) < merge_m / 7:
                attach.setdefault(j, []).append(i)
                break
    done_ = {i for v in attach.values() for i in v}
    units = []
    for g in sorted(groups.values(), key=lambda g: idx[g[0]]):
        g = [i for i in g if i not in done_]
        if not g:
            continue
        extra = [i for j in g for i in attach.get(j, [])]
        names = sorted((str(idx[i]).upper() for i in g), key=nat)
        m_ = [re.fullmatch(r"(.*\d)([A-Z])", s) for s in names]
        if len(names) > 2 and all(m_) and len({m.group(1) for m in m_}) == 1 and \
                [ord(m.group(2)) for m in m_] == list(range(ord(m_[0].group(2)), ord(m_[0].group(2)) + len(names))):
            text = f"{names[0]}\u2013{m_[-1].group(2)}"
        else:
            text = ", ".join(names)
        tail = ", ".join(sorted((str(idx[i]).upper() for i in extra), key=nat))
        units.append((text, any(idx[i] in named for i in g), g + extra, tail))
    return units


def _well_labels(ax, ref: pd.DataFrame, named=(), objects=(), merge_m: float = 35.0) -> None:
    """1.40.0 (Martin 2026-12-23: "I think all the wells need a name label"): label every well of `ref` (index = well
    name, columns E and N) with its name, in small type; the wells in `named` bold and larger. Unnamed wells whose
    markers all but coincide share a label (_label_units; at this map's scale `merge_m`, 35 m, is under a marker's
    width): the T41 transect reads "T41A–D".

    Placement is a fixed greedy search, not a force solver, so the figure is the same on every run (W145) and nothing
    depends on the clock. Each label tries 8 directions around its well at three distances; a candidate is scored by
    how much of it covers a marker (every well, and every artist in `objects`: the 1989-96 rings, Ranwell's sites and
    their labels, the legend), another label already placed, or the edge of the map, with a small cost for distance,
    for leaving the preferred right-hand side, for a label beside its well that another well sits nearer (it would
    read as that well's), and for a leader that would run across another well. The named wells are placed first, then the most crowded. A label set at the
    second or third distance gets a thin leader line to its well."""
    named = {str(w).lower() for w in named}
    pts = ref.dropna(subset=["E", "N"]).sort_index()
    fig = ax.figure
    fig.tight_layout()                                  # lay out first: the search is in display space
    fig.canvas.draw()
    r_ = fig.canvas.get_renderer()
    k = fig.dpi / 72.0                                  # display units per point
    xy = ax.transData.transform(pts[["E", "N"]].astype(float).to_numpy())
    well_r = (26 ** 0.5) / 2 * k                        # the well marker's radius (scatter s=26)
    obst = [(x - well_r, y - well_r, x + well_r, y + well_r) for x, y in xy]
    obst += [b for o in objects for b in _artist_boxes(o, r_, ax)]
    ab = ax.get_window_extent(r_)
    frame = (ab.x0 + 2 * k, ab.y0 + 2 * k, ab.x1 - 2 * k, ab.y1 - 2 * k)
    units = []
    for text, bold, g, tail in _label_units(pts, named, merge_m):
        c = xy[g].mean(axis=0)
        own = max(float(np.hypot(*(xy[i] - c))) for i in g) + well_r
        for o in obst:                                  # a ring drawn round the well is part of its marker
            if o[0] <= c[0] <= o[2] and o[1] <= c[1] <= o[3]:
                own = max(own, (o[2] - o[0]) / 2)
        t = ax.text(0, 0, text, fontsize=6.5 if bold else 5.5, fontweight="bold" if bold else "normal")
        ext = t.get_window_extent(r_)                   # the label's extent, measured in its own font
        t.remove()
        tw_tail = 0.0
        if tail:
            t = ax.text(0, 0, f" / {tail}", fontsize=5.5)
            tw_tail = t.get_window_extent(r_).width
            t.remove()
        units.append(dict(text=text, bold=bold, g=set(g), c=c, own=own, tw=ext.width + tw_tail, th=ext.height,
                          tail=tail, tw_head=ext.width))
    cent = np.array([u["c"] for u in units])
    d2 = ((cent[:, None, :] - cent[None, :, :]) ** 2).sum(-1)
    crowd = (d2 < (25 * k) ** 2).sum(1)                 # neighbours within 25 pt
    order = sorted(range(len(units)), key=lambda i: (not units[i]["bold"], -crowd[i], units[i]["text"]))
    dirs = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    dir_cost = [0.0, 0.3, 0.6, 1.0, 0.8, 1.0, 0.6, 0.3]            # prefer the right, then above/below
    placed = []
    for ui in order:
        u = units[ui]
        (x, y), own, tw, th = u["c"], u["own"], u["tw"], u["th"]
        others = [xy[j] for j in range(len(xy)) if j not in u["g"]]
        best = None
        for lvl, gap in enumerate((1.0, 7.0, 13.0)):
            for (dx, dy), dc in zip(dirs, dir_cost):
                rad = own + gap * k
                cx = x + dx * (rad + tw / 2) / (1.0 if dy == 0 else 1.25)
                cy = y + dy * (rad + th / 2)
                box = (cx - tw / 2, cy - th / 2, cx + tw / 2, cy + th / 2)
                cost = sum(_overlap(box, o) for o in obst) * 3.0
                pad = (box[0] - k, box[1] - k, box[2] + k, box[3] + k)          # 1 pt clear of other labels
                cost += sum(_overlap(pad, p) for p in placed) * 6.0
                cost += (tw * th - _overlap(box, frame)) * 10.0
                cost += (dc + 2.5 * lvl) * k * k
                if lvl > 0:                             # a leader must not run across another well
                    ex_, ey_ = min(max(x, box[0]), box[2]), min(max(y, box[1]), box[3])
                    for f_ in np.linspace(0.0, 1.0, 9)[1:-1]:
                        px_, py_ = x + (ex_ - x) * f_, y + (ey_ - y) * f_
                        if any(np.hypot(px_ - ox, py_ - oy) < well_r + 0.5 * k for ox, oy in others):
                            cost += 4.0 * k * k
                            break
                if lvl == 0:                            # unled, no other well may sit as close to the label
                    def _gap(px, py):
                        return np.hypot(px - min(max(px, box[0]), box[2]), py - min(max(py, box[1]), box[3]))
                    g0 = _gap(x, y) - own
                    if any(_gap(ox, oy) - well_r < g0 for ox, oy in others):
                        cost += 3.0 * k * k
                if best is None or cost < best[0]:
                    best = (cost, box, lvl, cx, cy)
        _, box, lvl, cx, cy = best
        placed.append(box)
        hx = box[0] + u["tw_head"] / 2                  # the head (the well's own name) and any tail after it
        tx, ty = ax.transData.inverted().transform((hx, cy))
        ax.text(tx, ty, u["text"], fontsize=6.5 if u["bold"] else 5.5, fontweight="bold" if u["bold"] else "normal",
                ha="center", va="center", zorder=8, color="k" if u["bold"] else "0.15")
        if u["tail"]:
            tx2, _ = ax.transData.inverted().transform((box[0] + u["tw_head"], cy))
            ax.text(tx2, ty, f" / {u['tail']}", fontsize=5.5, ha="left", va="center", zorder=8, color="0.15")
        if lvl > 0:                                     # a leader from the well's edge to the label's nearest edge
            ex = min(max(x, box[0]), box[2])
            ey = min(max(y, box[1]), box[3])
            v = np.array([ex - x, ey - y])
            n_ = np.hypot(*v)
            if n_ > own + 2 * k:
                s0 = np.array([x, y]) + v / n_ * own
                (x0_, y0_), (x1_, y1_) = ax.transData.inverted().transform([s0, (ex, ey)])
                ax.plot([x0_, x1_], [y0_, y1_], color="0.3", lw=0.4, zorder=7)


def site_map(no_fig: bool = False, fig_well: str | None = None, bold: tuple[str, ...] | None = None,
             paper: bool = False) -> None:
    """1.19.0 (D-362; Martin 2026-12-10: "build the map as v1_73"): Paper M's site map. Every reference well, coloured by
    the well groups of utils/well_sets.py (as 48_01 colours them); the 2017 clearfell (paths.DATA_CLEARFELL); the forest
    boundary (Features.kml); the wells of the 1989-96 record (Script 39's per-well table) ringed; Ranwell's three
    headline sites (Script 44's headline pairings, placed by Script 43). Every reference well is labelled (1.40.0); the
    wells in `bold` (1.49.0: site_map_bold_wells(), the well Figures 4 and 5 plot and SITE_MAP_TEXT_WELLS) in bold."""
    if no_fig:
        return
    import json
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from shapely.geometry import shape
    from utils.map_utils import load_dem_hillshade, load_site_outline, add_en_axes, _safe_read_kml
    from utils.well_sets import well_sets
    plt.rcParams.update(MPL_DEFAULTS)
    md = pd.read_csv(INT_MASTER_DATA)
    meta = pd.read_csv(DATA_WELL_METADATA)
    meta["_n"] = meta["Name"].astype(str).str.strip().str.lower()
    ref = pd.DataFrame({"well": md["Name_Original"].astype(str).str.strip().str.lower()}).drop_duplicates()
    ref = ref.merge(meta[["_n", "E", "N"]], left_on="well", right_on="_n", how="left").set_index("well")
    if ref["E"].isna().any():
        warn(f"site map: no coordinates for {sorted(ref.index[ref['E'].isna()])}")
    sets = {n: set(s_["well"]) for n, s_ in well_sets(ref.reset_index(), name_col="well")}
    other = sets["forest"] - sets["main_forest"] - sets["coastal_forest"]
    groups = [("open dune", sets["open_dune"], "#d08c2c"), ("coastal forest", sets["coastal_forest"], "#2c7fb8"),
              ("main forest", sets["main_forest"], "#2f6b3a"), ("other forest", other, "#8e44ad")]
    if paper:                                                # 1.51.0 (D-393): the wells as the redraft groups them
        from utils.well_sets import paper_m_sets
        pm = {k: set(v) for k, v in paper_m_sets()}
        left = set(ref.index) - set().union(*pm.values())
        groups = [("open dune", pm["Open dune"], "#d08c2c"), ("open dune, first read after 2010", left & sets["open_dune"], "#f3dcb8"),
                  ("main forest", pm["Main forest"], "#2f6b3a"), ("coastal forest", pm["Coastal forest"], "#2c7fb8"),
                  ("felled December 2017", left - sets["open_dune"], "#c0392b")]
    fig, ax = plt.subplots(figsize=(7.5, 7.7) if paper else (7.5, 6.9), dpi=200)
    _hs = load_dem_hillshade(ax, DIR_48, alpha=0.45)
    if paper and _hs[1]:                                     # 1.52.0 (Martin 2026-12-30): a pale tint of ground height over the hillshade
        from matplotlib.colors import LinearSegmentedColormap
        _z = np.where(_hs[4] > 0, _hs[4], np.nan)
        from utils.paths import DATA_TIDAL_LEVELS
        from scipy import ndimage as _ni                     # water: the sea; the tidal flats, which are below mean high water springs and joined to the Strait
        _mhws = float(pd.read_csv(DATA_TIDAL_LEVELS).set_index("level")["od_m"]["MHWS"])
        _low = _ni.binary_opening(np.nan_to_num(_hs[4], nan=-9.0) <= _mhws, iterations=2)
        _lab, _ = _ni.label(_low)
        _sz = np.bincount(_lab.ravel()); _sz[0] = 0
        _sea_id = _lab[np.isnan(_z) & _low]; _sea_id = np.bincount(_sea_id[_sea_id > 0]).argmax()      # Caernarfon Bay and its beach
        _strait = [k_ for k_ in np.argsort(-_sz)[:2] if k_ != _sea_id][0]
        _ext = (_hs[2][0], _hs[2][-1], _hs[3][-1], _hs[3][0])
        for _m, _c in ((np.isnan(_z) & (_lab != _strait), "#b9d7ea"), (_lab == _strait, "#c3cfd6")):
            ax.imshow(np.where(_m, 1.0, np.nan), extent=_ext, origin="upper", aspect="auto", zorder=1.3, alpha=0.85, cmap=LinearSegmentedColormap.from_list("w", [_c, _c]))
        _z = np.where(_lab == _strait, np.nan, _z)
        _tint = ax.imshow(_z, extent=(_hs[2][0], _hs[2][-1], _hs[3][-1], _hs[3][0]), origin="upper", aspect="auto", zorder=1.2, alpha=0.5, vmin=0, vmax=30,
                          cmap=LinearSegmentedColormap.from_list("height", ["#cfe5dc", "#eef0d2", "#f3e2b3", "#dcbf94", "#b99a7c"]))
        _cax = ax.inset_axes([0.60, 0.965, 0.26, 0.016], zorder=9)
        _cb = fig.colorbar(_tint, cax=_cax, orientation="horizontal", ticks=[0, 10, 20, 30], extend="max")
        _cb.ax.tick_params(labelsize=6, length=2, pad=1); _cb.set_label("ground height (m OD)", fontsize=6, labelpad=1)
    outline = load_site_outline()
    if outline is not None:
        for g in getattr(outline, "geoms", [outline]):
            ax.plot(*g.exterior.xy, color="0.35", lw=0.8, zorder=2)
    feats = _safe_read_kml(DATA_KML_FEATURES)
    if feats is not None:
        feats = feats.set_crs(epsg=4326, allow_override=True).to_crs("EPSG:27700")
        name = feats.get("Name", pd.Series("", index=feats.index)).fillna("").astype(str)
        feats[name.str.contains("forest|plantation|wood|boundary", case=False)].plot(
            ax=ax, facecolor="none", edgecolor="#2f6b3a", linewidth=1.4, zorder=3)
    with open(DATA_CLEARFELL, encoding="utf-8") as f:
        cf = shape(json.load(f)["features"][0]["geometry"])
    ax.fill(*cf.exterior.xy, facecolor="#c0392b", alpha=0.25, edgecolor="#c0392b", lw=1.2, zorder=3)
    _marks = []                  # 1.40.0: every marker drawn, for the labels to avoid
    for lab, idx, col in groups:
        g = ref.loc[sorted(w for w in idx if w in ref.index)]
        _marks.append(ax.scatter(g["E"], g["N"], s=26, color=col, edgecolors="k", linewidths=0.5, zorder=5,
                                 label=f"{lab} ({len(g)})"))
    if paper:                                                # CEH12, the one dipwell on the bedrock ridge (not a reference well)
        _r = meta.set_index("_n").loc["ceh12"]
        _marks.append(ax.scatter([_r["E"]], [_r["N"]], s=30, marker="D", color="white", edgecolors="k", linewidths=0.9, zorder=5,
                                 label="CEH12, on the bedrock ridge"))
        from utils import paths as _paths
        for _p in (_paths.DATA_FELLING_1998_1, _paths.DATA_FELLING_1998_2, _paths.DATA_FELLING_1998_3, _paths.DATA_BROADLEAF_RESTOCK):
            with open(_p, encoding="utf-8") as f:
                for _f in json.load(f)["features"]:
                    ax.plot(*shape(_f["geometry"]).exterior.xy, color="#7b4b2a", lw=1.0, ls="--", zorder=3)
    ccw = pd.read_csv(OUT_39_PER_WELL)["well"].astype(str).str.lower()
    cc = ref.loc[[w for w in ccw if w in ref.index]]
    obs = pd.read_csv(OUT_39_SERIES, usecols=["month", "observed_m_bg"]).dropna()
    y0_, y1_ = str(obs["month"].min())[:4], str(obs["month"].max())[:4]
    CCW_SPAN_LABEL = f"{y0_}–{y1_[2:]}"
    _marks.append(ax.scatter(cc["E"], cc["N"], s=120, facecolors="none", edgecolors="k", linewidths=1.2, zorder=4))
    met = pd.read_csv(OUT_44_METRICS)
    head = sorted(met.loc[met["headline"].astype(bool), "site_no"].astype(int).unique())
    sites = pd.read_csv(OUT_43_SITES).set_index("site_no")
    _rlabels = []
    for k in head:
        e, n = float(sites.loc[k, "easting"]), float(sites.loc[k, "northing"])
        _marks.append(ax.scatter([e], [n], marker="^", s=90, color="white", edgecolors="k", linewidths=1.2, zorder=6))
        off, ha = ((-8, 2), "right") if k == head[-1] else ((7, -10), "left")   # placed clear of the wells beside them
        _rlabels.append(ax.annotate(f"R{k}", (e, n), xytext=off, textcoords="offset points", ha=ha, fontsize=7.5,
                                    fontweight="bold", zorder=7))
    # 1.40.0 (Martin 2026-12-23, Paper M Figure 2: "I think all the wells need a name label"): every reference well
    # is labelled, in small type, by _well_labels' fixed greedy search (the same placement every run - W145), clear of
    # every marker, ring, Ranwell site and the legend, with a leader line where a label sits away from its well. The
    # wells the text names (1.29.0) keep a bold label, a point larger, so they still stand out. Placed after the legend.
    add_en_axes(ax, labelsize=7, label_fontsize=8)
    x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim()
    sb_x, sb_y = x1 - 1150, y0 + 180                     # 1 km scale bar, bottom right
    ax.plot([sb_x, sb_x + 1000], [sb_y, sb_y], color="k", lw=2.5, zorder=7)
    ax.text(sb_x + 500, sb_y + 70, "1 km", ha="center", fontsize=7.5, zorder=7)
    ax.annotate("N", xy=(x1 - 150, y1 - 120), xytext=(x1 - 150, y1 - 480), ha="center", fontsize=9, fontweight="bold",
                arrowprops=dict(arrowstyle="-|>", color="k", lw=1.2), zorder=7)
    h, l = ax.get_legend_handles_labels()
    h += [Line2D([0], [0], marker="o", ls="", mfc="none", mec="k", ms=10, mew=1.2),
          Line2D([0], [0], marker="^", ls="", mfc="white", mec="k", ms=8, mew=1.2),
          Line2D([0], [0], color="#2f6b3a", lw=1.4), Line2D([0], [0], color="0.35", lw=0.8),
          plt.Rectangle((0, 0), 1, 1, facecolor="#c0392b", alpha=0.25, edgecolor="#c0392b")]
    l += [f"read in {CCW_SPAN_LABEL} ({len(cc)})", "Ranwell's headline sites, 1951–53",
          "forest boundary", "site boundary", "clear-felled December 2017"]
    if paper:
        h.append(Line2D([0], [0], color="#7b4b2a", lw=1.0, ls="--")); l.append("felled 1993, since replanted")
        h.append(Line2D([0], [0], color="#2b6ca3", lw=1.3)); l.append("lake outlet channel")
        h.append(plt.Rectangle((0, 0), 1, 1, facecolor="#c3cfd6", edgecolor="0.6", lw=0.5)); l.append("tidal flats")
    if paper:                                                # below the map: more groups, and CEH12 and CEH14 stand under the old corner
        leg = ax.legend(h, l, loc="upper center", bbox_to_anchor=(0.5, -0.09), ncol=3, fontsize=7, title="wells (number)", title_fontsize=7, frameon=False)
        _rlabels.append(ax.annotate("CEH12", (_r["E"], _r["N"]), xytext=(6, 3), textcoords="offset points", fontsize=6, zorder=7))
    else:
        leg = ax.legend(h, l, loc="upper left", fontsize=7, title="wells (number)", title_fontsize=7, framealpha=0.9)
    _named = bold if bold is not None else site_map_bold_wells(fig_well, [])   # 1.48.0 (D-389): the rule
    if paper:                                                # 1.52.0: named features, a locator, and the forest wells in bold
        import geopandas as gpd
        from utils.paths import DATA_LAKE_OUTLET, DATA_LOCATOR_COAST
        _named = tuple(sorted(set(_named) | pm["Main forest"] | pm["Coastal forest"]))
        lake = feats[name.str.contains("rhos", case=False)]
        lake.plot(ax=ax, facecolor="#7fb3dd", edgecolor="#2b6ca3", linewidth=0.8, zorder=3)
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        c_ = lake.geometry.iloc[0].centroid
        _rlabels.append(ax.annotate("Llyn Rhos-Ddu", (c_.x, c_.y), xytext=(0, 20), textcoords="offset points", ha="center", fontsize=6.5, style="italic", color="#1b4f7a", zorder=7))
        _rlabels.append(ax.text(241080, y0 + 130, "Caernarfon Bay", fontsize=7.5, style="italic", color="#1b4f7a", zorder=7))
        out_ = gpd.read_file(DATA_LAKE_OUTLET)
        out_.plot(ax=ax, color="#2b6ca3", linewidth=1.3, zorder=3)
        ax.set_xlim(x0, x1); ax.set_ylim(y0, y1)
        _rlabels.append(ax.text(x1 - 40, 363560, "Afon Braint\n(tidal)", ha="right", va="top", fontsize=6.5, style="italic", color="#1b4f7a", zorder=7))
        _rlabels.append(ax.text(243560, 362560, "tidal flats of the\nMenai Strait", ha="center", va="center", fontsize=7, style="italic", color="#1b4f7a", zorder=7))
        ins = ax.inset_axes([0.0, 0.0, 0.215, 0.235], zorder=8)
        gpd.read_file(DATA_LOCATOR_COAST).to_crs("EPSG:27700").plot(ax=ins, color="0.3", linewidth=0.6)
        ins.plot([242000], [364000], "s", ms=4, color="#c0392b"); ins.annotate("site", (242000, 364000), xytext=(4, -7), textcoords="offset points", fontsize=6, color="#c0392b")
        ins.plot([230800], [375800], "^", ms=4, color="k"); ins.annotate("RAF\nValley", (230800, 375800), xytext=(-5, 0), textcoords="offset points", fontsize=5.5, ha="right", va="center")
        ins.text(290000, 285000, "Wales", fontsize=6.5, ha="center", color="0.3")
        ins.set_xlim(170000, 360000); ins.set_ylim(175000, 405000); ins.set_aspect("equal", adjustable="box", anchor="SW"); ins.set_xticks([]); ins.set_yticks([]); ins.set_facecolor("white")
    _well_labels(ax, ref, named=_named, objects=_marks + _rlabels + [leg])   # 1.40.0
    fig.tight_layout()
    _out = OUT_48_SITE_MAP_PM if paper else OUT_48_SITE_MAP
    fig.savefig(_out, dpi=200)
    plt.close(fig)
    saved(_out.name)


def plot(df_all: pd.DataFrame, agree_all: pd.DataFrame, paper: bool = False) -> None:
    """Portrait, 4 x 2, at the report's 15.8 cm text width: the SSM's coefficients
    (top three panels), Pastas's native four, and the legend cell. Filled =
    Model B; a well not identified on the window is crossed. 1.11.0 (J-26, D-334): Model A is no longer drawn."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update(MPL_DEFAULTS)
    titles = {"beta_1_recharge": "β₁ recharge (m per m of rain)",
              "beta_2_atmospheric_draw": "β₂ atmospheric draw (m per m of PET)",
              "beta_3_drainage": "β₃ drainage (month⁻¹)",
              "gain": "steady gain β₁/β₃ (m per m/month)",
              "efold_months": "response time −1/ln(1−β₃) (months)",
              "f_evap": "evaporation factor f = −β₂/β₁",
              "base_level_m": "base level (m, 0 = ground)"}
    logscale = {"beta_3_drainage", "gain", "efold_months"}
    df = df_all[df_all["basis"] == PASTAS_FIGURE_BASIS]
    agree = agree_all[agree_all["basis"] == PASTAS_FIGURE_BASIS]
    fig, axes = plt.subplots(4, 2, figsize=(7.5, 13.5), dpi=160)
    flat = axes.ravel()
    panels = list(zip(flat[:7], QUANTITIES))
    ident = df["identified"].astype(bool)
    # 1.18.0 (D-362): coloured by Paper M's well groups (utils/well_sets.py), not by cluster
    from utils.well_sets import well_sets
    sets = {n: set(s_.index) for n, s_ in well_sets(df, name_col="well")}
    other = sets["forest"] - sets["main_forest"] - sets["coastal_forest"]
    groups = [("open dune", sets["open_dune"], "#d08c2c"), ("coastal forest", sets["coastal_forest"], "#2c7fb8"),
              ("main forest", sets["main_forest"], "#2f6b3a"), ("other forest", other, "#8e44ad")]
    if paper:                                                # 1.51.0 (D-393)
        from utils.well_sets import paper_m_sets
        _nm = df["well"].map(normalize_well_name).str.lower()
        pm = {k: set(df.index[_nm.isin({str(w).lower() for w in v})]) for k, v in paper_m_sets()}
        left = set(df.index) - set().union(*pm.values())
        groups = [("open dune", pm["Open dune"], "#d08c2c"), ("open dune, first read after 2010", left & sets["open_dune"], "#f3dcb8"),
                  ("main forest", pm["Main forest"], "#2f6b3a"), ("coastal forest", pm["Coastal forest"], "#2c7fb8"),
                  ("WMC3, felled December 2017", left - sets["open_dune"], "#c0392b")]
    for ax, q in panels:
        for lab, idx, col in groups:
            g = df.loc[sorted(idx)]
            if g.empty:
                continue
            ok = ident.loc[g.index]
            ax.scatter(g.loc[ok, f"ssmB_{q}"], g.loc[ok, f"pastas_ar1_{q}"], s=20, color=col, edgecolors="k",
                       linewidths=0.4, label=f"{lab} ({len(g)})", zorder=3)
            ax.scatter(g.loc[~ok, f"ssmB_{q}"], g.loc[~ok, f"pastas_ar1_{q}"], s=34, marker="x", color=col,
                       linewidths=1.0, zorder=4)
        both = pd.concat([df[f"ssmB_{q}"], df[f"pastas_ar1_{q}"]]).replace([np.inf, -np.inf], np.nan).dropna()
        both = both[both > 0] if q in logscale else both
        lo, hi = np.nanpercentile(both, [1, 99])
        pad = 0.05 * (hi - lo)
        ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], "k--", lw=0.8, zorder=1)
        a = agree[(agree.fit == "pastas_ar1") & (agree.ssm_model == "ssmB") & (agree.quantity == q) & (agree.group == "identified")]
        if len(a):
            r = a.iloc[0]
            ax.set_title(f"{titles[q]}\nidentified wells: ρ = {r.spearman_rho:.2f}, n = {int(r.n)}"
                         + ("" if q == "base_level_m" else f"\nmedian ratio {r.median_ratio_pastas_over_ssm:.2f}"),   # 1.18.0: own line
                         fontsize=7.5)
        ax.set_xlabel("fitted-level model", fontsize=7)
        ax.set_ylabel("Pastas (AR1 noise)", fontsize=7)
        ax.tick_params(labelsize=7)
        if q in logscale:
            ax.set_xscale("log"); ax.set_yscale("log")
    ax = flat[7]; ax.axis("off")
    h, l = flat[0].get_legend_handles_labels()
    ax.legend(h, l, loc="upper left", fontsize=7, title="well group (wells)", title_fontsize=7)
    n_id = int(ident.sum())
    _on = "the full record" if PASTAS_FIGURE_BASIS == "full_record" else "the window"   # 1.44.0: the figure's basis
    ax.text(0.02, 0.50, f"× — not identified on {_on}\n({len(df) - n_id} of {len(df)} wells: response time\n"
                        f"longer than {PASTAS_IDENT_EFOLD_WINDOW_FRAC:g} × the fitted months, or its\n"
                        f"relative SE above {PASTAS_IDENT_MAX_REL_SE:g}); excluded from\nthe panel statistics.\n\n"
                        "Top: the model's coefficients, from\nPastas's parameters (β₃ = 1 − e^(−1/a),\nβ₁ = gain·β₃, β₂ = −f·β₁).\n"
                        "Bottom: Pastas's own parameters.\nDashed: 1:1. The fitted-level model is\nthe exact counterpart of Pastas's model.",
            fontsize=7, va="top", transform=ax.transAxes)
    fig.suptitle(f"The per-well fitted-level model against Pastas on the same monthly record ({PASTAS_FIGURE_BASIS.replace('_', ' ')})", fontsize=10)
    fig.tight_layout()
    if paper:
        from utils.render_utils import balance_level_names
        balance_level_names(fig)
    _out = OUT_48_FIG_PM if paper else OUT_48_FIG
    fig.savefig(_out, dpi=160)
    plt.close(fig)
    saved(_out.name)


# ──────────────────────────────────────────────────────────────────────────────

# 1.23.0 (audit A7(a); Martin 2026-12-10 "Fix all four", 2026-12-17 "update the paper M keys"): the per-set
# min and max of each coefficient, so Paper M's Table 3 can give the main forest as a range, as its Section 5.2 says.
COEF_RANGE_COLS = {"beta_1_B": "beta_1_recharge", "beta_2_B": "beta_2_atmospheric_draw", "beta_3_B": "beta_3_drainage",
                   "beta_1_A": "beta_1_recharge_model_a", "beta_2_A": "beta_2_atmospheric_draw_model_a",
                   "beta_3_A": "beta_3_drainage_model_a", "beta_1_T": "TLM_beta_1_recharge",
                   "beta_2_T": "TLM_beta_2_atmospheric_draw", "alpha_T_mm": "TLM_alpha"}


def _rn_value(path, key):
    """One value from a script's report-number CSV (either layout: Parameter/Value or key/value)."""
    rn = pd.read_csv(path)
    kc, vc = ("Parameter", "Value") if "Parameter" in rn.columns else ("key", "value")
    row = rn.loc[rn[kc] == key, vc]
    if row.empty:
        raise KeyError(f"{key} not in {path.name}")
    return row.iloc[0]


def data_sources(master: pd.DataFrame, lev: pd.DataFrame, lev_cols: dict) -> tuple[pd.DataFrame, dict]:
    """1.27.0 (Martin 2026-12-20, "approve the restructure"): Paper M's data-sources table (its Table 1).

    One row per record the paper uses, with its period and well count, read from the scripts that load each record
    (the same report keys the paper's prose cites) or, where no script reports it, from the input itself: the MIDAS
    Open hourly files' years, and each reference well's ground-level source in well_metadata. The row labels and
    roles are the table config's (tools/table_configs.py, paperM/Table1); this file gives the numbers.
    """
    yr = lambda v: int(str(v)[:4])
    ref = set(master["_n"])
    meta = pd.read_csv(DATA_WELL_METADATA)
    meta["_n"] = meta["Name"].astype(str).apply(normalize_well_name)
    src = meta.loc[meta["_n"].isin(ref), "ground_source"].astype(str).str.lower()
    years = sorted(int(f.name.split("_")[-1].split(".")[0]) for f in (MIDAS_WEATHER_DIR / "hourly_weather").glob("*qcv-1_*.csv.gz"))
    hz = list(UKCP18_SCENARIOS)
    rows = [
        ("dipwells", yr(_rn_value(OUT_01_REPORT_NUMBERS, "well_record_start")),
         yr(_rn_value(OUT_01_REPORT_NUMBERS, "comparison_window_end")),
         int(float(_rn_value(OUT_01_REPORT_NUMBERS, "wells_classified_n"))), len(ref)),
        ("raf_valley_monthly", yr(_rn_value(OUT_01_REPORT_NUMBERS, "raf_valley_record_first_month")),
         yr(_rn_value(OUT_01_REPORT_NUMBERS, "comparison_window_end")), None, None),
        ("midas_hourly", years[0], years[-1], None, None),
        ("ccw", yr(_rn_value(OUT_39_REPORT_NUMBERS, "ccw_record_first_month")),
         yr(_rn_value(OUT_39_REPORT_NUMBERS, "ccw_record_last_month")),
         int(float(_rn_value(OUT_39_REPORT_NUMBERS, "n_wells_admitted"))), None),
        ("ranwell", yr(_rn_value(OUT_44_REPORT_NUMBERS, "ranwell_span_first_month")),
         yr(_rn_value(OUT_44_REPORT_NUMBERS, "ranwell_span_last_month")),
         int(pd.read_csv(OUT_44_METRICS).query("headline == True")["site_no"].nunique()), None),
        ("dgps", int(float(_rn_value(OUT_01B_REPORT_NUMBERS, "lidar_dgps_survey_year"))), None,
         int((src == "dgps").sum()), len(ref)),
        ("lidar", LIDAR_DTM_FLOWN_FIRST_YEAR, LIDAR_DTM_FLOWN_LAST_YEAR, int((src == "lidar").sum()), len(ref)),   # 1.32.0
        ("ukcp18", None, None, None, None),
    ]
    df = pd.DataFrame(rows, columns=["source_id", "first_year", "last_year", "n", "n_of"])
    def _period(r):
        if r.source_id == "ukcp18":
            return ", ".join(hz)
        if pd.isna(r.first_year):
            return "—"
        if pd.isna(r.last_year):
            return f"{int(r.first_year)}"
        a, b = int(r.first_year), int(r.last_year)
        return f"{a}–{str(b)[2:]}" if a // 100 == b // 100 else f"{a}–{b}"   # the paper's style: 1989–96
    def _count(r):
        # 1.32.0 (Martin 2026-12-20, "approve the Table 1 cells"): the climate rows are one station, UKCP18 is Wales
        if r.source_id in ("raf_valley_monthly", "midas_hourly"):
            return "one station"
        if r.source_id == "ukcp18":
            return "Wales"
        if pd.isna(r.n):
            return "—"
        if r.source_id == "dipwells":
            return f"{int(r.n)} wells; {int(r.n_of)} in the reference network"
        if r.source_id == "ranwell":
            return f"{int(r.n)} sites"
        if pd.isna(r.n_of):
            return f"{int(r.n)} wells"
        return f"{int(r.n)} of the {int(r.n_of)} reference wells"
    df["period"] = df.apply(_period, axis=1)
    df["count"] = df.apply(_count, axis=1)
    for c in ("first_year", "last_year", "n", "n_of"):
        df[c] = df[c].astype("Int64")
    keys = {"midas_weather_first_year": years[0], "midas_weather_last_year": years[-1]}
    # 1.32.0 (Martin 2026-12-20: "bind 16 km"): RAF Valley's distance from the centre (mean E, N) of the reference
    # network, the station's grid reference SH 30691 75549 as full OSGB (SH = 200000 E, 300000 N)
    _loc = pd.read_csv(INT_LOCATIONS)
    _loc = _loc[_loc["Name"].astype(str).apply(normalize_well_name).isin(ref)]
    _de = float(_loc["E"].mean()) - (200000.0 + RAF_VALLEY_OSGB_E)
    _dn = float(_loc["N"].mean()) - (300000.0 + RAF_VALLEY_OSGB_N)
    keys["raf_valley_distance_km"] = float(np.hypot(_de, _dn)) / 1000.0
    keys["raf_valley_distance_n_wells"] = int(len(_loc))
    # 1.28.0 (Martin 2026-12-20: "keep the 66, describe them on the 2010 record"): months read per reference well over
    # the record every fit uses, RECORD_FIT_START to REFERENCE_CUTOFF_DATE inclusive.
    a, b = pd.Timestamp(RECORD_FIT_START), pd.Timestamp(REFERENCE_CUTOFF_DATE)
    span = lev[(lev.index >= a) & (lev.index < b + pd.offsets.MonthBegin(1))]
    n = pd.Series({w: int(span[lev_cols[w]].notna().sum()) for w in ref if w in lev_cols})
    if len(n) != len(ref):
        raise RuntimeError(f"{len(ref) - len(n)} reference well(s) missing from 01_wells_all")
    keys.update(refnet_record_months_total=len(pd.date_range(a, b, freq="MS")),
                refnet_record_months_min=int(n.min()), refnet_record_months_median=float(n.median()),
                refnet_record_months_max=int(n.max()))
    # 1.35.0 (Martin, note b0025): installation dates and the pre-2018 side of the split
    first = pd.Series({w: lev[lev_cols[w]].dropna().index.min() for w in ref if w in lev_cols})
    _ye = pd.Timestamp(year=a.year, month=12, day=1)
    keys.update(refnet_n_wells_first_by_fit_start=int((first <= a).sum()),
                refnet_n_wells_first_in_fit_start_year=int(((first > a) & (first <= _ye)).sum()),
                refnet_n_wells_first_after_fit_start_year=int((first > _ye).sum()),
                refnet_latest_first_month=str(first.max().date()),
                refnet_n_wells_latest_first_month=int((first == first.max()).sum()))
    s_ = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    pre = span[span.index < s_]
    npre = pd.Series({w: int(pre[lev_cols[w]].notna().sum()) for w in ref if w in lev_cols})
    keys.update(refnet_presplit_months_total=len(pd.date_range(a, s_, freq="MS", inclusive="left")),
                refnet_presplit_months_min=int(npre.min()), refnet_presplit_months_median=float(npre.median()),
                refnet_presplit_months_max=int(npre.max()))
    return df, keys


def wellset_summary(ab: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    """1.13.0 (D-362): Paper M's groupings, no cluster. Per-well medians over each set of utils/well_sets.py.
    Coefficients are Model B's per-well headline columns of 03_master_data.csv (beta_*, pvalue_beta_3); the rest
    are 48_04's per-well columns."""
    from utils.well_sets import well_sets
    m = master.assign(well=master["Name_Original"].astype(str).str.lower())[
        ["well", "beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage", "pvalue_beta_3",
         "pvalue_beta_3_model_a", "beta_1_recharge_model_a", "beta_2_atmospheric_draw_model_a", "beta_3_drainage_model_a"]]
    d = ab.assign(well=ab["well"].astype(str).str.lower()).merge(m, on="well", how="left")
    # 1.17.0 (D-373): the TLM's coefficients on the same comparison window, from Script 08 (08_perwell_nse)
    _t = pd.read_csv(OUT_08_PERWELL_NSE)
    _t = _t.assign(well=_t["Well_Normalized"].astype(str).str.lower())[
        ["well", "TLM_beta_1_recharge", "TLM_beta_2_atmospheric_draw", "TLM_alpha",
         "WB_beta_1_recharge", "WB_beta_2_atmospheric_draw"]]                # 1.34.0: the water budget
    d = d.merge(_t, on="well", how="left")
    rows = []
    for name, g in well_sets(d, "well", with_open_set=True):   # 1.50.0 (D-392): + the open set, last row
        rows.append(dict(
            well_set=name, n=len(g),
            beta_1_B=g["beta_1_recharge"].median(), beta_2_B=g["beta_2_atmospheric_draw"].median(),
            beta_3_B=g["beta_3_drainage"].median(),
            beta_1_A=g["beta_1_recharge_model_a"].median(),               # 1.17.0 (D-373): fixed floor
            beta_2_A=g["beta_2_atmospheric_draw_model_a"].median(),
            beta_3_A=g["beta_3_drainage_model_a"].median(),
            beta_1_T=g["TLM_beta_1_recharge"].median(),                   # 1.17.0 (D-373): TLM
            beta_2_T=g["TLM_beta_2_atmospheric_draw"].median(),
            alpha_T_mm=1000.0 * g["TLM_alpha"].median(),
            n_beta3_identified=int((g["pvalue_beta_3"] < 0.05).sum()),
            # 1.30.0 (Martin 2026-12-20, "use identified"): the fixed floor's count, Paper M §4.6's "3 of the 9"
            n_beta3_identified_A=int((g["pvalue_beta_3_model_a"] < 0.05).sum()),
            drainage_share_B=g["drainage_share_B"].median(),
            efold_B_months=g["efold_B_months"].median(), efold_obs_months=g["efold_obs_months"].median(),
            nse_fwd_B=g["nse_fwd_B"].median(), nse_rev_B=g["nse_rev_B"].median(),
            nse_fwd_A=g["nse_fwd_A"].median(), nse_rev_A=g["nse_rev_A"].median(),     # 1.14.0 (D-373)
            nse_fwd_T=g["nse_fwd_T"].median(), nse_rev_T=g["nse_rev_T"].median(),     # 1.14.0 (D-373)
            n_neg_fwd_T=int((g["nse_fwd_T"] < 0).sum()), n_neg_rev_T=int((g["nse_rev_T"] < 0).sum()),
            # 1.23.0 (audit A7(a)): the coefficients' range over the set's wells, for a set quoted as a range
            **{f"{k}_{st}": (1000.0 if k == "alpha_T_mm" else 1.0) * getattr(g[c], st)()
               for k, c in COEF_RANGE_COLS.items() for st in ("min", "max")},
            nse_fwd_B_min=g["nse_fwd_B"].min(), nse_fwd_B_max=g["nse_fwd_B"].max(),
            nse_rev_B_min=g["nse_rev_B"].min(), nse_rev_B_max=g["nse_rev_B"].max(),
            wells=" ".join(sorted(g["well"])),
            # 1.34.0: the water budget (the TLM without its constant), appended last
            nse_fwd_W=g["nse_fwd_W"].median(), nse_rev_W=g["nse_rev_W"].median(),
            n_neg_fwd_W=int((g["nse_fwd_W"] < 0).sum()), n_neg_rev_W=int((g["nse_rev_W"] < 0).sum()),
            beta_1_W=g["WB_beta_1_recharge"].median(), beta_2_W=g["WB_beta_2_atmospheric_draw"].median(),
            # 1.38.0 (Martin 2026-12-22, "approve both, add the recession rows"): recession time, appended last
            **_recession_cols(g)))
    return pd.DataFrame(rows)


# 1.38.0: the recession time -1/ln(1 - beta_3) of each form, per well from the same comparison-window beta_3 as
# beta_3_B and beta_3_A (03_master_data), then summarised over the set; undefined where beta_3 <= 0, >= 1 or missing.
RECESSION_COLS = {"B": "beta_3_drainage", "A": "beta_3_drainage_model_a"}


def _recession_months(b3: pd.Series) -> pd.Series:
    b = pd.to_numeric(b3, errors="coerce")
    ok = (b > 0) & (b < 1)
    return (-1.0 / np.log1p(-b.where(ok))).where(ok)


def _recession_cols(g: pd.DataFrame) -> dict:
    out = {}
    for form, c in RECESSION_COLS.items():
        r = _recession_months(g[c]).dropna()
        out[f"recession_{form}_months"] = float(r.median()) if len(r) else np.nan
        out[f"recession_{form}_months_min"] = float(r.min()) if len(r) else np.nan
        out[f"recession_{form}_months_max"] = float(r.max()) if len(r) else np.nan
        out[f"n_recession_{form}"] = int(len(r))
    return out

OUDIN_CCW_SPAN = ("1989-05-01", "1996-12-01")   # the CCW record's span, for the epoch ratio (Paper M Section 4.4)
OUDIN_EARLY_SPAN = ("1931-01-01", "1960-12-01")


def oudin_check(lev, lev_cols, cl, master, mhw_datum, no_fig=False):
    """1.31.0 (Martin 2026-12-20: "make Oudin a pipe line step"): Paper M's forcing, Thornthwaite, against the
    temperature-only formula of Oudin et al. (2005) that Kay and Davies (2008) used (utils.pet_alternatives.oudin_pet).
    Three comparisons, each run identically under both: (1) the two series - annual mean, summer share, monthly
    correlation, and the CCW epoch and 1931-60 means against the modern record; (2) the split test of
    model_ab_diagnostics, every well, fitted-floor and fixed-floor medians by well set; (3) the UKCP18 summer sustained
    response of the fitted-floor model on comparison-window fits, at the wells where beta_3 is identified (Script 48's
    p < 0.05 rule, beta_3 > 0) under both. The UKCP18 multipliers scale either PET the same way. Returns (table, keys)."""
    from utils.pet_alternatives import oudin_pet
    from utils.model_utils import sustained_monthly_response, climate_forcing_change_12, scenario_scales_12
    from utils.well_sets import well_sets
    oud = oudin_pet(cl.index, RAF_VALLEY_LAT_DEG)
    co = cl.copy()
    co["PET"] = oud
    mon = pd.DataFrame({"thornthwaite": cl["PET"], "oudin": oud}).dropna()
    mon.to_csv(OUT_48_OUDIN_MONTHLY, float_format="%.6g")
    saved(f"{OUT_48_OUDIN_MONTHLY.name} ({len(mon)} months)")
    keys = {}
    summer = mon.index.month.isin(list(SUMMER_DRY_CLIMATE_MONTHS))
    modern = mon.loc[RECORD_FIT_START:REFERENCE_CUTOFF_DATE].mean()
    for c_, tag in (("thornthwaite", "thorn"), ("oudin", "oudin")):
        keys[f"pet_{tag}_annual_mm"] = float(mon[c_].mean() * MONTHS_PER_YEAR * 1000.0)
        keys[f"pet_{tag}_summer_share"] = float(mon.loc[summer, c_].sum() / mon[c_].sum())
        keys[f"pet_{tag}_ccw_over_modern"] = float(mon.loc[OUDIN_CCW_SPAN[0]:OUDIN_CCW_SPAN[1], c_].mean() / modern[c_])
        keys[f"pet_{tag}_early_over_modern"] = float(mon.loc[OUDIN_EARLY_SPAN[0]:OUDIN_EARLY_SPAN[1], c_].mean() / modern[c_])
    keys["pet_oudin_thorn_monthly_r"] = float(mon.corr().iloc[0, 1])
    keys["pet_oudin_first_year"] = float(mon.index[0].year)
    rows = []
    abs_ = {"thornthwaite": None, "oudin": None}
    for name, c in (("thornthwaite", cl), ("oudin", co)):
        abs_[name] = model_ab_diagnostics(lev, lev_cols, c, master, mhw_datum)
    clim_rng = (RECORD_START_DISPLAY, REFERENCE_CUTOFF_DATE)
    proj = []
    for name, c in (("thornthwaite", cl), ("oudin", co)):
        cc = c.loc[clim_rng[0]:clim_rng[1]]
        P12 = cc.groupby(cc.index.month)["P_m"].mean().reindex(range(1, 13)).values
        E12 = cc.groupby(cc.index.month)["PET"].mean().reindex(range(1, 13)).values
        for _, r in master.iterrows():
            col = lev_cols.get(r["_n"])
            if col is None:
                continue
            try:
                f = fit_ssm(lev[col].dropna(), c, intercept=True, lag=HEADLINE_LAG, window=LCSC_DATA_LIMIT,
                            start=RECORD_FIT_START)
            except Exception:
                f = None
            if f is None or not (f["beta_3_drainage"] > 0 and f["pvalue_beta_3"] < 0.05):
                continue
            for scen in UKCP18_SCENARIOS:
                sP, sE = scenario_scales_12(UKCP18_SCENARIOS[scen])
                ss = sustained_monthly_response(f["beta_3_drainage"], climate_forcing_change_12(
                    f["beta_1_recharge"], f["beta_2_atmospheric_draw"], P12, E12, sP, sE, interception=0.0))
                proj.append(dict(pet=name, well=r["_n"], scenario=scen,
                                 summer_fall_m=float(np.mean(ss[[m - 1 for m in SUMMER_DRY_CLIMATE_MONTHS]]))))
    proj = pd.DataFrame(proj)
    pw = proj.pivot_table(index=["well", "scenario"], columns="pet", values="summer_fall_m").dropna().reset_index()
    both = abs_["thornthwaite"].merge(abs_["oudin"], on="well", suffixes=("_thorn", "_oudin"))
    for set_name, g in [("all", both)] + list(well_sets(both, name_col="well", with_open_set=True)):   # 1.50.0: + open43
        row = dict(well_set=set_name, n=len(g))
        for d_ in ("fwd", "rev"):
            for form in ("B", "A"):
                for pet in ("thorn", "oudin"):
                    row[f"nse_{d_}_{form}_{pet}"] = float(g[f"nse_{d_}_{form}_{pet}"].median())
            row[f"n_oudin_better_{d_}_B"] = int((g[f"nse_{d_}_B_oudin"] > g[f"nse_{d_}_B_thorn"]).sum())
        row["efold_B_thorn"] = float(g["efold_B_months_thorn"].median())
        row["efold_B_oudin"] = float(g["efold_B_months_oudin"].median())
        for scen in UKCP18_SCENARIOS:
            q = pw[(pw["scenario"] == scen) & pw["well"].isin(set(g["well"]))]
            row[f"n_proj_{scen}"] = len(q)
            for pet in ("thornthwaite", "oudin"):
                row[f"summer_fall_{scen}_{pet}"] = float(q[pet].median()) if len(q) else np.nan
        rows.append(row)
    tab = pd.DataFrame(rows)
    tab.to_csv(OUT_48_OUDIN, index=False, float_format="%.6g")
    saved(f"{OUT_48_OUDIN.name} ({len(tab)} sets)")
    for _, r in tab.iterrows():
        for col in tab.columns:
            if col in ("well_set",):
                continue
            keys[f"pet_oudin_{col}_{r['well_set']}"] = float(r[col])
    if not no_fig:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from utils.render_utils import render_figure
        plt.rcParams.update(MPL_DEFAULTS)
        clm = mon.groupby(mon.index.month).mean() * 1000.0
        fig, ax = plt.subplots(figsize=(6.5, 3.2), dpi=300)
        ax.plot(clm.index, clm["thornthwaite"], color="#1f7a4d", lw=1.6, marker="o", ms=3,
                label=f"Thornthwaite ({keys['pet_thorn_annual_mm']:.0f} mm a year)")
        ax.plot(clm.index, clm["oudin"], color="#d9822b", lw=1.6, marker="s", ms=3, ls="--",
                label=f"Oudin et al. (2005) ({keys['pet_oudin_annual_mm']:.0f} mm a year)")
        ax.set_xticks(range(1, 13))
        ax.set_xticklabels(list("JFMAMJJASOND"))
        ax.set_ylabel("PET (mm per month)")
        ax.set_title(f"RAF Valley, monthly mean {mon.index[0].year}-{mon.index[-1].year}", fontsize=10, loc="left")
        ax.grid(True, ls="--", alpha=0.4, lw=0.5)
        ax.legend(frameon=False, fontsize=8)
        plt.tight_layout()
        render_figure(fig, OUT_48_OUDIN_FIG)
        plt.close(fig)
    return tab, keys


FLOOR_FIG_BASIS = "comparison_window"   # 1.41.0 (Martin): the comparison window (was the full record, 1.40.0); both bases are computed, written and keyed
FLOOR_BASES = (("full_record", RECORD_FIT_START, "full"), ("comparison_window", COMPARISON_WINDOW_START, "cw"))


def floor_depth_sweep(lev: pd.DataFrame, lev_cols: dict, cl: pd.DataFrame, master: pd.DataFrame,
                      ab: pd.DataFrame, rr, no_fig: bool = False) -> pd.DataFrame:
    """1.40.0 (Martin 2026-12-23, Paper M Section 3.2, on the 3.7 m floor: "should we have a figure here.. where is
    it!"): the fixed-floor model refitted at every floor depth of Script 03's sweep (config DATUM_SWEEP_MIN_M to
    DATUM_SWEEP_MAX_M by DATUM_SWEEP_STEP_M, m below ground) at every reference well, on the full record and on the
    comparison window, by the fitter and record model_ab_diagnostics uses (fit_ssm, no intercept, the levels as
    load_inputs gives them). At each depth, per well: the in-sample NSE of the free run over the record fitted (the
    measure of Paper M Table 2, run as _free_run_nse runs it), the least-squares R² of the monthly changes (the
    statistic Script 03's 03_09 sweep records), beta_3, and the drainage the model computes, beta_3 times the mean
    height of last month's level above the floor (as 48_04's drainage_m_month_A). Beside them, the fitted-floor
    model's zero-drainage depth per well (48_04 base_depth_B_m on the full record; 03_master_data implied_datum_m on
    the comparison window) and the range the water table moves through (each well's highest and lowest level read).

    Writes 48_14_floor_depth_wells.csv (well x basis x depth) and 48_14_floor_depth.csv (median and quartiles over
    wells by basis and depth, the figure's series), draws 48_14_floor_depth.png on FLOOR_FIG_BASIS, and adds the
    floordepth_* keys to `rr`. 1.41.0: beside the sweep, at each well and basis, the TLM (drainage -alpha, constant)
    and the fitted-floor model (drainage beta_3 x mean height above its fitted floor) are refitted by the same fitter
    on the same record, and panel (b) shows their medians. Additive: no existing value moves. Identity check: on the full record at
    DRAINAGE_DATUM the sweep's beta_3 is 48_04's beta_3_A, well by well."""
    from utils.config import DATUM_SWEEP_MIN_M, DATUM_SWEEP_MAX_M, DATUM_SWEEP_STEP_M
    grid = np.round(np.arange(DATUM_SWEEP_MIN_M, DATUM_SWEEP_MAX_M + DATUM_SWEEP_STEP_M / 2, DATUM_SWEEP_STEP_M), 1)
    d_fix = round(float(DRAINAGE_DATUM), 1)
    if d_fix not in set(grid):
        warn(f"floor-depth sweep: DRAINAGE_DATUM ({DRAINAGE_DATUM} m) is not on the sweep grid")
    base_full = ab.set_index("well")["base_depth_B_m"]
    base_cw = master.set_index("_n")["implied_datum_m"]
    rows, wells_meta = [], []
    jobs = [(r["_n"], lev_cols.get(r["_n"])) for _, r in master.iterrows()]
    jobs = [(w, c) for w, c in jobs if c is not None]
    for w, col in track(jobs, lambda j: j[0], total=len(jobs)):
        h_all = lev[col].dropna()
        for basis, start, _tag in FLOOR_BASES:
            h = h_all[h_all.index >= pd.Timestamp(start)]
            # 1.41.0: the two comparison forms, refitted on the same well, record and fitter as the sweep - the TLM
            # (intercept, beta_3 held at 0, as Script 08 defines it: drainage is -alpha, a constant) and the
            # fitted-floor model (intercept; drainage beta_3 x mean height above its own floor, i.e.
            # beta_3 x mean(h_disp_prev) - alpha, as 48_04's drainage_m_month_B)
            fT = fit_ssm(h_series=h, climate=cl, intercept=True, fixed_beta_3=0.0, start=start)
            fB = fit_ssm(h_series=h, climate=cl, intercept=True, with_corr=True, start=start)
            b3B = fB["beta_3_drainage"] if fB is not None else np.nan
            wells_meta.append({"well": w, "basis": basis, "wt_top_m": float(-h.max()) if len(h) else np.nan,
                               "wt_mean_m": float(-h.mean()) if len(h) else np.nan,     # 1.44.0 (G1)
                               "wt_bottom_m": float(-h.min()) if len(h) else np.nan,
                               "base_depth_B_m": float((base_full if basis == "full_record" else base_cw).get(w, np.nan)),
                               "tlm_drainage_mm_month": (-1000.0 * fT["alpha"]) if fT is not None else np.nan,
                               "fitted_floor_drainage_mm_month": (1000.0 * (b3B * fB["mean_h_disp_prev"] - fB["alpha"])
                                                                  if fB is not None else np.nan),
                               "fitted_floor_depth_refit_m": (DRAINAGE_DATUM - fB["alpha"] / b3B
                                                              if fB is not None and b3B > 0 else np.nan)})
            for d in grid:
                f = fit_ssm(h_series=h, climate=cl, drainage_datum=float(d), with_corr=True, start=start)
                if f is None:
                    rows.append({"well": w, "basis": basis, "depth_m": float(d)})
                    continue
                nse, n_ = _free_run_nse(h, cl, f, False, float(d))
                rows.append({"well": w, "basis": basis, "depth_m": float(d), "nse": nse, "n_scored": n_,
                             "R2": f["R2"], "beta_3": f["beta_3_drainage"],
                             "drainage_mm_month": 1000.0 * f["beta_3_drainage"] * f["mean_h_disp_prev"],
                             "n_fit": f["n"], "beta_2": f["beta_2_atmospheric_draw"]})     # 1.54.0
    per = pd.DataFrame(rows)
    meta = pd.DataFrame(wells_meta)
    per = per.merge(meta, on=["well", "basis"], how="left")
    per = per[[c for c in per.columns if c != "beta_2"] + ["beta_2"]]
    per.to_csv(OUT_48_FLOOR_DEPTH_WELLS, index=False, float_format="%.6g")
    saved(f"{OUT_48_FLOOR_DEPTH_WELLS.name} ({per['well'].nunique()} wells x {len(grid)} depths x {len(FLOOR_BASES)})")
    # identity: the full-record sweep at the fixed floor is 48_04's Model A fit, well by well
    chk = per[(per["basis"] == "full_record") & (per["depth_m"] == d_fix)].set_index("well")["beta_3"]
    ref_b3 = ab.set_index("well")["beta_3_A"].reindex(chk.index)
    ident = float((chk - ref_b3).abs().max())
    (info if ident < 1e-12 else warn)(f"floor-depth sweep at {d_fix:.1f} m against 48_04 beta_3_A: max |diff| {ident:.2e}")
    summ = []
    for (basis, d), g in per.groupby(["basis", "depth_m"], sort=True):
        row = {"basis": basis, "depth_m": d, "n_wells": int(g["nse"].notna().sum())}
        for c in ("nse", "R2", "beta_3", "drainage_mm_month"):
            v = g[c].dropna()
            row.update({f"{c}_median": v.median(), f"{c}_q25": v.quantile(0.25), f"{c}_q75": v.quantile(0.75)})
        summ.append(row)
    summ = pd.DataFrame(summ)
    summ.to_csv(OUT_48_FLOOR_DEPTH, index=False, float_format="%.6g")
    saved(f"{OUT_48_FLOOR_DEPTH.name} ({len(summ)} rows)")
    # 1.50.0 (D-392 (2)): the same medians over the open set's wells, for the _open43 keys only (48_14 is unchanged)
    _o43 = set(open_set_wells())
    per_o, meta_o = per[per["well"].isin(_o43)], meta[meta["well"].isin(_o43)]
    summ_o = []
    for (basis, d), g in per_o.groupby(["basis", "depth_m"], sort=True):
        row = {"basis": basis, "depth_m": d, "n_wells": int(g["nse"].notna().sum())}
        for c in ("nse", "R2", "beta_3", "drainage_mm_month"):
            v = g[c].dropna()
            row.update({f"{c}_median": v.median(), f"{c}_q25": v.quantile(0.25), f"{c}_q75": v.quantile(0.75)})
        summ_o.append(row)
    summ_o = pd.DataFrame(summ_o)
    # the keys a caption or Section 3.2 can bind
    rr.add("floordepth_identity_max_abs_diff_beta_3", ident, unit="",
           note=f"48_14: largest |beta_3| difference, full-record sweep at DRAINAGE_DATUM against 48_04 beta_3_A (0 = the same fit)")
    rr.add("floordepth_fig_basis_full_record", 1.0 if FLOOR_FIG_BASIS == "full_record" else 0.0, unit="flag",
           note="48_14_floor_depth.png is drawn on the full record (1) or the comparison window (0)")
    rr.add("floordepth_fig_basis_comparison_window", 1.0 if FLOOR_FIG_BASIS == "comparison_window" else 0.0,
           unit="flag", note="1.41.0: 48_14_floor_depth.png is drawn on the comparison window (1) or the full record (0)")
    for sfx, summ_, meta_, per_, basis, start, tag in (
            [("", summ, meta, per) + b for b in FLOOR_BASES]
            + [(f"_{OPEN_SET_NAME}", summ_o, meta_o, per_o) + b for b in FLOOR_BASES]):   # 1.50.0 (D-392): + open set
        s = summ_[summ_["basis"] == basis].set_index("depth_m")
        m = meta_[meta_["basis"] == basis]
        p = per_[per_["basis"] == basis]
        win = f"{basis.replace('_', ' ')}, {str(start)[:7]} to {REFERENCE_CUTOFF_DATE[:7]}" + (
            f"; open set (D-392), {OPEN_SET_NAME}" if sfx else "")
        best = float(s["nse_median"].idxmax())
        best_r2 = float(s["R2_median"].idxmax())
        dmax, dmin = float(grid[-1]), float(grid[0])
        drain_ref = float(s.loc[dmax, "drainage_mm_month_median"])
        within = s.index[s["drainage_mm_month_median"] >= 0.95 * drain_ref]
        pw = p.pivot(index="well", columns="depth_m", values="drainage_mm_month")
        ratio = (100.0 * pw[d_fix] / pw[dmax]).median()
        n_w = int(s["n_wells"].max())
        _b2 = p.groupby("depth_m")["beta_2"].min()      # 1.54.0: the deepest trial floor above which no well's beta_2 is negative
        _neg = _b2.index[_b2 < 0]
        rr.add(f"floordepth_deepest_beta2_positive_m_{tag}{sfx}",
               float(_b2.index[_b2.index < _neg.min()].max()) if len(_neg) else dmax, unit="m",
               note=f"48_14: the deepest trial floor at which, and at every shallower one, beta_2 is positive at every well; {win}; n = {n_w} wells")
        for key, val, unit, note in (
                ("n_wells", n_w, "wells", "reference wells refitted at every floor depth"),
                ("nse_median_at_datum", s.loc[d_fix, "nse_median"], "",
                 f"median in-sample NSE of the fixed-floor model's free run with the floor at {d_fix:.1f} m"),
                ("nse_q25_at_datum", s.loc[d_fix, "nse_q25"], "", f"lower quartile of the same, floor at {d_fix:.1f} m"),
                ("nse_q75_at_datum", s.loc[d_fix, "nse_q75"], "", f"upper quartile of the same, floor at {d_fix:.1f} m"),
                ("nse_best_depth_m", best, "m", "floor depth at which the median in-sample NSE is highest, m below ground"),
                ("nse_median_at_best", s.loc[best, "nse_median"], "", "the highest median in-sample NSE over the sweep"),
                ("nse_median_at_min_depth", s.loc[dmin, "nse_median"], "", f"median in-sample NSE, floor at {dmin:g} m"),
                ("nse_median_at_max_depth", s.loc[dmax, "nse_median"], "", f"median in-sample NSE, floor at {dmax:g} m"),
                ("r2_median_at_datum", s.loc[d_fix, "R2_median"], "",
                 f"median least-squares R2 of the monthly changes, floor at {d_fix:.1f} m"),
                ("r2_best_depth_m", best_r2, "m", "floor depth at which the median R2 of the monthly changes is highest"),
                ("r2_median_at_best", s.loc[best_r2, "R2_median"], "", "the highest median R2 over the sweep"),
                ("base_depth_B_m_median", m["base_depth_B_m"].median(), "m",
                 "median over wells of the fitted-floor model's zero-drainage depth, m below ground "
                 + ("(48_04 base_depth_B_m)" if basis == "full_record" else "(03_master_data implied_datum_m)")),
                ("beta_3_median_at_datum", s.loc[d_fix, "beta_3_median"], "per month", f"median beta_3, floor at {d_fix:.1f} m"),
                ("beta_3_median_at_max_depth", s.loc[dmax, "beta_3_median"], "per month", f"median beta_3, floor at {dmax:g} m"),
                ("drainage_mm_median_at_datum", s.loc[d_fix, "drainage_mm_month_median"], "mm/month",
                 f"median drainage the fixed-floor model computes (beta_3 x mean height above the floor), floor at {d_fix:.1f} m"),
                ("drainage_mm_median_at_max_depth", drain_ref, "mm/month", f"the same, floor at {dmax:g} m"),
                ("drainage_pct_of_max_depth_at_datum", ratio, "%",
                 f"median over wells of the drainage with the floor at {d_fix:.1f} m as a share of it at {dmax:g} m"),
                ("drainage_within5pct_from_m", float(within.min()) if len(within) else np.nan, "m",
                 f"shallowest floor depth from which the median drainage is within 5 % of its value at {dmax:g} m"),
                ("wt_top_m_median", m["wt_top_m"].median(), "m",
                 "median over wells of the highest level read, m below ground (negative = above ground)"),
                ("wt_bottom_m_median", m["wt_bottom_m"].median(), "m", "median over wells of the lowest level read, m below ground"),
                ("wt_bottom_m_max", m["wt_bottom_m"].max(), "m", "the deepest level read at any well, m below ground"),
                # 1.44.0 (G1, Gemini JoH review; Martin 2026-12-27 "apply all as drafted"): where the fitted floor lies
                # against the levels read - Paper M said "near its mean", and it lies below the mean at nearly every well
                ("mean_level_m_median", m["wt_mean_m"].median(), "m",
                 "median over wells of the mean level read, m below ground"),
                ("floor_minus_mean_m_median", (m["base_depth_B_m"] - m["wt_mean_m"]).median(), "m",
                 "median over wells of the fitted floor's depth less the mean level's, m (positive = floor below the mean)"),
                ("n_floor_below_deepest", int((m["base_depth_B_m"] > m["wt_bottom_m"]).sum()), "wells",
                 "wells whose fitted floor lies below the lowest level read"),
                ("n_floor_above_mean", int((m["base_depth_B_m"] < m["wt_mean_m"]).sum()), "wells",
                 "wells whose fitted floor lies above the mean level read"),
                # 1.41.0: the comparison forms' drainage, the same units as the sweep's (a fall in level a month)
                ("tlm_drainage_mm_median", m["tlm_drainage_mm_month"].median(), "mm/month",
                 "median over wells of the traditional linear model's constant drainage, -alpha (fit_ssm intercept, "
                 "beta_3 held at 0, refitted on the same record)"),
                ("tlm_drainage_mm_q25", m["tlm_drainage_mm_month"].quantile(0.25), "mm/month", "lower quartile of the same"),
                ("tlm_drainage_mm_q75", m["tlm_drainage_mm_month"].quantile(0.75), "mm/month", "upper quartile of the same"),
                ("tlm_n_wells", m["tlm_drainage_mm_month"].notna().sum(), "wells", "wells with a TLM fit"),
                ("fitted_floor_drainage_mm_median", m["fitted_floor_drainage_mm_month"].median(), "mm/month",
                 "median over wells of the drainage the fitted-floor model computes, beta_3 x mean height above its "
                 "fitted floor (fit_ssm intercept, refitted on the same record; as 48_04 drainage_m_month_B)"),
                ("fitted_floor_drainage_mm_q25", m["fitted_floor_drainage_mm_month"].quantile(0.25), "mm/month",
                 "lower quartile of the same"),
                ("fitted_floor_drainage_mm_q75", m["fitted_floor_drainage_mm_month"].quantile(0.75), "mm/month",
                 "upper quartile of the same"),
                ("fitted_floor_n_wells", m["fitted_floor_drainage_mm_month"].notna().sum(), "wells",
                 "wells with a fitted-floor fit"),
                ("fitted_floor_depth_refit_m_median", m["fitted_floor_depth_refit_m"].median(), "m",
                 "median over wells of the zero-drainage depth of the same refit (beside base_depth_B_m_median, "
                 "which reads " + ("48_04" if basis == "full_record" else "03_master_data") + ")")):
            rr.add(f"floordepth_{key}_{tag}{sfx}", float(val), unit=unit, note=f"48_14: {note}; {win}; n = {n_w} wells")
    _s = summ[(summ["basis"] == FLOOR_FIG_BASIS) & (summ["depth_m"] == d_fix)]
    info(f"floor-depth sweep ({FLOOR_FIG_BASIS}): median NSE {float(_s['nse_median'].iloc[0]):.3f} at {d_fix:.1f} m")
    if no_fig:
        return summ
    _draw_floor_depth(summ, meta, d_fix, grid, OUT_48_FLOOR_DEPTH_FIG)
    _draw_floor_depth(summ_o, meta_o, d_fix, grid, OUT_48_FLOOR_DEPTH_FIG_PM, paper=True,
                      deepest_any=float(meta.loc[meta["basis"] == "full_record", "wt_bottom_m"].max()))   # 1.54.0   # 1.51.0 (D-393)
    return summ


def _draw_floor_depth(summ, meta, d_fix, grid, fig_path, paper: bool = False, deepest_any: float | None = None) -> None:
    """The drawing half of floor_depth_sweep() (1.51.0: split off, unchanged, so that it can be drawn on the open set)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from utils.render_utils import balance_level_names, render_figure
    plt.rcParams.update(MPL_DEFAULTS)
    s = summ[summ["basis"] == FLOOR_FIG_BASIS].sort_values("depth_m")
    m = meta[meta["basis"] == FLOOR_FIG_BASIS]
    fig_start = dict((b, st) for b, st, _t in FLOOR_BASES)[FLOOR_FIG_BASIS]
    wt0, wt1 = max(0.0, float(m["wt_top_m"].median())), float(m["wt_bottom_m"].median())
    wt2 = float(m["wt_bottom_m"].max())                 # the deepest level read at any well, on the figure's basis
    d_b = float(m["base_depth_B_m"].median())           # the fitted floor's median zero-drainage depth (the key's value)
    tlm_d = float(m["tlm_drainage_mm_month"].median())
    ff_d = float(m["fitted_floor_drainage_mm_month"].median())
    best = float(s.loc[s["nse_median"].idxmax(), "depth_m"])
    # 1.41.0 (Martin): the range of levels read is shaded clearly, darker over the median well's range and lighter
    # (still plainly visible) down to the deepest level read at any well, whose depth is drawn and labelled
    WT_COL, WT_EDGE = "#9ecae1", "#3182bd"
    FIX_COL, FF_COL, TLM_COL = "#8a8a8a", "#1f7a4d", "#D55E00"   # SPLIT_FIG_FORMS' colours (Figure 4, 50_56)
    fig, (ax0, ax1) = plt.subplots(2, 1, figsize=(6.5, 6.4), dpi=300, sharex=True)
    for ax in (ax0, ax1):
        ax.axvspan(wt0, wt1, color=WT_COL, alpha=0.85, lw=0, zorder=0)
        ax.axvspan(wt1, wt2, color=WT_COL, alpha=0.45, lw=0, zorder=0)
        ax.axvline(wt2, color=WT_EDGE, ls=":", lw=1.0, zorder=1)
        if deepest_any is not None:                     # 1.54.0: the reading the fixed floor lies just below
            ax.axvline(deepest_any, color=WT_EDGE, ls="-.", lw=1.0, zorder=1)
        ax.axvline(d_fix, color=FIX_COL, ls="--", lw=1.2, zorder=2)
        ax.axvline(d_b, color=FF_COL, ls="-", lw=1.0, alpha=0.8, zorder=2)
        ax.grid(True, ls="--", alpha=0.4, lw=0.5)
        ax.tick_params(labelsize=7.5)
    x = s["depth_m"].to_numpy()
    ax0.fill_between(x, s["nse_q25"], s["nse_q75"], color="0.82", lw=0, zorder=1)
    ax0.plot(x, s["nse_median"], color="k", lw=1.4, zorder=3)
    ax0.plot([best], [float(s.loc[s["depth_m"] == best, "nse_median"].iloc[0])], marker="o", ms=4.5, color="k", zorder=4)
    ax0.set_ylabel("in-sample NSE", fontsize=8.5)
    ax0.set_title("(a) Fit of the fixed-floor model at each trial floor depth", fontsize=9, loc="left")
    # the labels on the marked depths, in panel (a)'s top margin band
    y0, y1 = ax0.get_ylim()
    ax0.set_ylim(y0, y1 + 0.16 * (y1 - y0))
    ytxt = y1 + 0.08 * (y1 - y0)
    tkw = dict(fontsize=6.8, va="center", zorder=5)
    if deepest_any is None:
        ax0.text(wt2 + 0.06, ytxt, f"deepest level\nread, {wt2:.2f} m", ha="left", color=WT_EDGE, **tkw)
    else:
        ax0.text(wt2 - 0.06, y0 + 0.11 * (y1 - y0), f"deepest read\non open dune,\n{wt2:.2f} m", ha="right", color=WT_EDGE, **tkw)
        ax0.text(max(deepest_any, d_fix) + 0.08, ytxt, f"deepest read at any well,\nunder the forest, {deepest_any:.2f} m", ha="left", color=WT_EDGE, **tkw)
    ax0.text(d_fix + 0.08, ytxt if d_fix - wt2 > 1.0 else y0 + 0.06 * (y1 - y0), f"fixed floor, {d_fix:.1f} m", ha="left", color="0.35", **tkw)
    ax0.text(d_b - 0.06, ytxt, f"fitted level,\n{d_b:.1f} m", ha="right", color=FF_COL, **tkw)
    ax1.fill_between(x, s["drainage_mm_month_q25"], s["drainage_mm_month_q75"], color="0.82", lw=0, zorder=1)
    ax1.plot(x, s["drainage_mm_month_median"], color="k", lw=1.4, zorder=3)
    ax1.axhline(tlm_d, color=TLM_COL, ls=(0, (1.2, 1.4)), lw=1.6, zorder=3)
    ax1.plot([d_b], [ff_d], marker="o", ms=6.5, mfc=FF_COL, mec="white", mew=0.8, ls="", zorder=5)
    ax1.set_ylabel("drainage\n(mm fall in level a month)", fontsize=8.5)
    ax1.set_title("(b) Drainage of the fixed-floor model at each trial floor depth", fontsize=9, loc="left")
    ax1.set_xlabel("trial floor depth of the fixed-floor model (m below ground)", fontsize=8.5)
    ax1.set_xlim(0.0, float(grid[-1]))
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch
    hs = [Line2D([0], [0], color="k", lw=1.4), Patch(color="0.82"),
          Line2D([0], [0], marker="o", ls="", color="k", ms=4.5),
          Line2D([0], [0], color=TLM_COL, ls=(0, (1.2, 1.4)), lw=1.6),
          Line2D([0], [0], marker="o", ls="", ms=6.5, mfc=FF_COL, mec="white", mew=0.8),
          Line2D([0], [0], color=FIX_COL, ls="--", lw=1.2), Line2D([0], [0], color=FF_COL, lw=1.0),
          Patch(color=WT_COL, alpha=0.85), Patch(color=WT_COL, alpha=0.45)]
    ls_ = ["fixed-floor model (median over wells)", "fixed-floor model (interquartile range)",
           f"fixed-floor model, best median fit ({best:.1f} m)",
           "traditional linear model (constant drainage)", "fitted-level model",
           f"the fixed-floor model's floor ({d_fix:.1f} m)",
           f"median fitted level ({d_b:.1f} m)",
           f"levels read at the median well (to {wt1:.2f} m)",
           f"levels read at any {'open-dune ' if paper else ''}well (to {wt2:.2f} m)"]
    win = f"{str(fig_start)[:7]} to {REFERENCE_CUTOFF_DATE[:7]}"
    fig.legend(hs, ls_, loc="lower center", ncol=2, fontsize=7, frameon=False, bbox_to_anchor=(0.5, 0.0),
               title=f"Median over {int(s['n_wells'].max())} {'open-dune' if paper else 'reference'} wells, {FLOOR_FIG_BASIS.replace('_', ' ')} "
                     f"({win})", title_fontsize=7.5)
    fig.tight_layout(rect=(0, 0.155, 1, 1))
    if paper:
        balance_level_names(fig)
    render_figure(fig, fig_path)
    plt.close(fig)


def _open_set_keys(rr, ab43: pd.DataFrame) -> None:
    """1.50.0 (D-392 (2)-(3)): the open set (config.OPEN_SET_NAME, utils/well_sets.open_set_wells()) - its size, its
    edge wells (kept and marked, D-349 (8)'s rule, D-392 (3)) - and the keys main() emits for all wells only (the TLM
    and water budget split, the 1930 spin-up, the beta_3-floor correlation, the depth to MHW range), the same
    statistic over the open set's rows of 48_04. Additive: every key ends in _open43."""
    S = OPEN_SET_NAME
    wells = open_set_wells()
    edge = open_set_edge_flags()
    rr.add(f"{S}_n_wells", len(wells), unit="wells",
           note=f"the open set Paper M is defined on (D-392 (2)): reference wells with land cover {OPEN_SET_LAND_COVER} "
                f"first read on or before {OPEN_SET_FIRST_READ_BY} (utils/well_sets.open_set_wells())")
    rr.add(f"{S}_wells", ", ".join(w.upper() for w in sorted(wells, key=_well_sort_key)), unit="well",
           note="the open set's wells (D-392 (2))")
    rr.add(f"{S}_n_edge", int(sum(edge.values())), unit="wells",
           note=f"open-set wells that are EDGE wells by D-349 (8)'s rule (within LANDCOVER_EDGE_M of the 2017 clearfell or "
                f"the 1995 broadleaf restock); kept and marked, not dropped (D-392 (3)); Martin's definition is open")
    rr.add(f"{S}_edge_wells", ", ".join(w.upper() for w in sorted((w for w, e in edge.items() if e), key=_well_sort_key))
           or "none", unit="well", note="the open-set wells counted in open43_n_edge (D-392 (3))")
    rr.add(f"{S}_n_wells_in_48_04", int(len(ab43)), unit="wells",
           note="open-set wells with a row in 48_04 (the split test's wells); every _open43 median below is over these")

    def _m(col, g=ab43):
        v = pd.to_numeric(g[col], errors="coerce").dropna()
        return (float(v.median()), int(len(v))) if len(v) else (np.nan, 0)
    for form, lab in (("T", "the TLM (Model B with beta_3 = 0)"), ("W", "the water budget (TLM without its constant)")):
        for d_ in ("fwd", "rev"):
            v, n_ = _m(f"nse_{d_}_{form}")
            rr.add(f"modelab_nse_{d_}_{form}_median_{S}", v, unit="",
                   note=f"median out-of-sample NSE, {lab}, " + ("fitted before" if d_ == "fwd" else "fitted from")
                        + f" {MODEL_AB_SPLIT_DATE}; n = {n_} wells (open set, D-392)")
            t = pd.to_numeric(ab43[f"nse_{d_}_{form}"], errors="coerce").dropna()
            rr.add(f"modelab_nse_{d_}_{form}_n_negative_{S}", int((t < 0).sum()), unit="wells",
                   note=f"open-set wells whose {lab} out-of-sample NSE is negative ({d_}), of {len(t)}; D-392")
    shifts = []
    for d_ in ("fwd", "rev"):
        both = ab43[[f"nse1930_{d_}_A", f"nse1930_{d_}_B"]].dropna()
        for tag in ("A", "B"):
            v, n_ = _m(f"nse1930_{d_}_{tag}", both)
            rr.add(f"modelab_nse1930_{d_}_{tag}_median_{S}", v, unit="",
                   note=f"median out-of-sample NSE, Model {tag}, spun up from 1930 ({d_}); n = {n_} wells (open set, D-392)")
            pub = _m(f"nse_{d_}_{tag}", ab43[[f"nse_{d_}_A", f"nse_{d_}_B"]].dropna())[0]
            if np.isfinite(v) and np.isfinite(pub):
                shifts.append(abs(v - pub))
        if len(both):
            rr.add(f"modelab_nse1930_{d_}_share_B_better_{S}", float((both.iloc[:, 1] > both.iloc[:, 0]).mean()),
                   unit="fraction", note=f"share of open-set wells where Model B's NSE beats Model A's, both spun up from "
                                         f"1930 ({d_}, n = {len(both)}); D-392")
    rr.add(f"modelab_nse1930_max_median_shift_{S}", float(max(shifts)) if shifts else np.nan, unit="",
           note="largest |1930 spin-up - first-reading start| median split NSE over both directions and Models A and B, "
                "open set; D-392")
    _cbf = pd.to_numeric(ab43["corr_beta_3_floor_B"], errors="coerce").dropna()
    rr.add(f"modelab_corr_beta_3_floor_B_median_{S}", float(_cbf.median()) if len(_cbf) else np.nan, unit="",
           note=f"median correlation of the beta_3 and floor-level estimates, Model B, full record; open set, n = {len(_cbf)}; D-392")
    rr.add(f"modelab_corr_beta_3_floor_B_n_positive_{S}", int((_cbf > 0).sum()), unit="wells",
           note=f"open-set wells where that correlation is positive, of {len(_cbf)}; D-392")
    rr.add(f"modelab_corr_beta_3_floor_B_n_{S}", int(len(_cbf)), unit="wells",
           note="open-set wells with a finite beta_3-floor correlation; D-392")
    _dm = pd.to_numeric(ab43["datum_mhw_m"], errors="coerce").dropna()
    rr.add(f"modelab_datum_mhw_min_{S}", float(_dm.min()) if len(_dm) else np.nan, unit="m",
           note="shallowest depth to MHW, open set; D-392")
    rr.add(f"modelab_datum_mhw_max_{S}", float(_dm.max()) if len(_dm) else np.nan, unit="m",
           note="deepest depth to MHW, open set; D-392")


def main(no_fig: bool = False) -> int:
    banner("48", "Pastas cross-check of the per-well SSM", version=__version__)
    try:
        import pastas as ps
    except ImportError:
        warn("pastas is not importable — install it in the venv (requirements.txt: "
             "pastas, tqdm) and re-record the environment; step skipped")
        return 1
    ps.set_log_level("ERROR")
    DIR_48.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs: the monthly record, the climate, Model A and Model B")
    lev, lev_cols, cl, master, mb, mb_all, ws = load_inputs()
    info(f"{len(master)} reference wells; Model B rows for {master['_n'].isin(mb.index).sum()}; "
         f"Pastas {ps.__version__}, response {PASTAS_RESPONSE}")
    first = min(lev[lev_cols[n]].dropna().index.min() for n in master["_n"] if n in lev_cols)
    P, E = daily_stresses(cl, first)
    info(f"daily stresses {P.index[0].date()} to {P.index[-1].date()} "
         f"({PASTAS_WARMUP_YEARS} y warm-up before the first head)")

    phase(2, "The unit conversion, verified on wells the SSM generated")
    syn = synthetic_recovery(ps, cl.loc[P.index[0]:].dropna(subset=["P_m", "PET"]), mb_all, P, E,
                             lev.index[lev.index >= first])
    syn.to_csv(OUT_48_SYNTHETIC, index=False)
    saved(f"{OUT_48_SYNTHETIC.name} ({len(syn)} centroids)")
    for _, r in syn.iterrows():
        step(f"{r['Cluster_Label']:22s} recovered/true: gain {r['ratio_gain']:.3f}, e-fold {r['ratio_efold_months']:.3f}, "
             f"f {r['ratio_f_evap']:.3f}, base {r['diff_base_level_m']:+.3f} m (R² {r['pastas_R2']:.4f})")

    phase(3, "Pastas at each well, without and with the AR(1) noise model")
    df = per_well_table(ps, lev, lev_cols, cl, master, mb, ws, P, E)
    df.to_csv(OUT_48_PER_WELL, index=False)
    saved(f"{OUT_48_PER_WELL.name} ({len(df)} wells)")

    for basis, g in df.groupby("basis"):
        info(f"{basis}: {int(g['identified'].sum())} of {len(g)} wells identified; not identified: "
             + (", ".join(g.loc[~g["identified"], "well"].astype(str)) or "none"))

    phase(4, "Agreement")
    agree = agreement(df)
    agree.to_csv(OUT_48_AGREEMENT, index=False)
    saved(f"{OUT_48_AGREEMENT.name} ({len(agree)} rows)")
    for basis in df["basis"].unique():
      for q in QUANTITIES:
        a = agree[(agree.basis == basis) & (agree.fit == "pastas_ar1") & (agree.ssm_model == "ssmB") & (agree.quantity == q) & (agree.group == "identified")]
        if len(a):
            r = a.iloc[0]
            step(f"{basis:18s} {q:24s} identified, Pastas(AR1) vs Model B: r = {r.pearson_r:+.3f}, ρ = {r.spearman_rho:+.3f}, "
                 + (f"median ratio {r.median_ratio_pastas_over_ssm:.3f} [{r.ratio_p16:.2f}, {r.ratio_p84:.2f}]"
                    if q != "base_level_m" else f"median difference {r.median_difference:+.3f} m")
                 + f", n = {int(r.n)}")

    phase(5, "Model A, Model B and the MHW datum: split-sample, memory, identification, partition (1.5.0)")
    mhw_datum, mhw = mhw_datums()
    info(f"form M: Model A at each well's depth to MHW ({mhw:.3f} m OD, Script 01b)")
    ab = model_ab_diagnostics(lev, lev_cols, cl, master, mhw_datum)
    ab.to_csv(OUT_48_MODEL_AB, index=False)
    saved(f"{OUT_48_MODEL_AB.name} ({len(ab)} wells)")
    ws_sum = wellset_summary(ab, master)                     # 1.13.0 (D-362)
    ws_sum.to_csv(OUT_48_WELLSETS, index=False, float_format="%.6g")
    saved(f"{OUT_48_WELLSETS.name} ({len(ws_sum)} sets)")
    phase(5, "Oudin et al. (2005) PET against Thornthwaite (1.31.0)")
    _oud_tab, oud_keys = oudin_check(lev, lev_cols, cl, master, mhw_datum, no_fig=no_fig)
    for _, r in _oud_tab.iterrows():
        step(f"{r['well_set']:15s} split B fwd/rev: Thornthwaite {r['nse_fwd_B_thorn']:.3f}/{r['nse_rev_B_thorn']:.3f}, "
             f"Oudin {r['nse_fwd_B_oudin']:.3f}/{r['nse_rev_B_oudin']:.3f}")
    dsrc, dsrc_keys = data_sources(master, lev, lev_cols)                  # 1.27.0: Paper M Table 1
    dsrc.to_csv(OUT_48_DATA_SOURCES, index=False)
    saved(f"{OUT_48_DATA_SOURCES.name} ({len(dsrc)} sources)")

    phase(6, "Report numbers")
    rr = ReportNumbers()
    for k, v in oud_keys.items():                         # 1.31.0: the Oudin pass
        rr.add(k, v, unit="mm/yr" if k.endswith("_mm") else ("m" if "summer_fall" in k else ""),
               note="Oudin et al. (2005) PET against Thornthwaite (oudin_check, 48_10_pet_oudin.csv); "
                    "thorn = Thornthwaite, the forcing of every fit")
    # 1.27.0: the MIDAS Open hourly record's span (Paper M Table 1 and Section 2)
    rr.add("midas_weather_first_year", float(dsrc_keys["midas_weather_first_year"]), unit="year",
           note="first year of the MIDAS Open hourly weather files for RAF Valley (data/midas_weather), the Penman-Monteith inputs")
    rr.add("midas_weather_last_year", float(dsrc_keys["midas_weather_last_year"]), unit="year",
           note="last year of the MIDAS Open hourly weather files for RAF Valley (data/midas_weather)")
    # 1.28.0: the reference wells described on the record every fit uses (Paper M Section 2)
    rr.add("refnet_record_months_total", float(dsrc_keys["refnet_record_months_total"]), unit="months",
           note="calendar months from RECORD_FIT_START to REFERENCE_CUTOFF_DATE inclusive (January 2010 to February 2026)")
    rr.add("refnet_record_first_month", RECORD_FIT_START, unit="date",
           note="first month of the record every full-record fit uses (config.RECORD_FIT_START, D-347)")
    rr.add("refnet_record_last_month", REFERENCE_CUTOFF_DATE, unit="date",
           note="last month of the record (config.REFERENCE_CUTOFF_DATE)")
    for k, d in (("min", "fewest"), ("median", "median"), ("max", "most")):
        rr.add(f"refnet_record_months_{k}", float(dsrc_keys[f"refnet_record_months_{k}"]), unit="months",
               note=f"{d} months read per reference well from RECORD_FIT_START to REFERENCE_CUTOFF_DATE "
                    "(dry_inferred months blanked, as the fits read the levels)")
    # 1.35.0 (Martin, note b0025): when the reference wells were first read, and the split's pre-2018 side
    for k, u, n_ in (("refnet_n_wells_first_by_fit_start", "wells", "reference wells first read by RECORD_FIT_START"),
                     ("refnet_n_wells_first_in_fit_start_year", "wells",
                      "reference wells first read later in RECORD_FIT_START's year"),
                     ("refnet_n_wells_first_after_fit_start_year", "wells",
                      "reference wells first read after RECORD_FIT_START's year"),
                     ("refnet_n_wells_latest_first_month", "wells", "reference wells first read in the latest first month"),
                     ("refnet_presplit_months_total", "months", "months from RECORD_FIT_START to MODEL_AB_SPLIT_DATE"),
                     ("refnet_presplit_months_min", "months", "fewest months read before MODEL_AB_SPLIT_DATE"),
                     ("refnet_presplit_months_median", "months", "median months read before MODEL_AB_SPLIT_DATE"),
                     ("refnet_presplit_months_max", "months", "most months read before MODEL_AB_SPLIT_DATE")):
        rr.add(k, float(dsrc_keys[k]), unit=u, note=n_ + " (from RECORD_FIT_START; 1.35.0)")
    rr.add("refnet_latest_first_month", dsrc_keys["refnet_latest_first_month"], unit="date",
           note="the latest month in which a reference well was first read (1.35.0)")
    rr.add("raf_valley_distance_refnet_km", dsrc_keys["raf_valley_distance_km"], unit="km",   # 1.33.0: own name
           note=f"RAF Valley (SH 30691 75549) to the mean position of the {dsrc_keys['raf_valley_distance_n_wells']} "
                "reference wells (01_locations E, N); 1.32.0")
    # 1.10.0 (J-31): the split's date, for the documents' date fields
    rr.add("modelab_split_date", MODEL_AB_SPLIT_DATE, unit="date",
           note="the split-sample tests fit before / from this month (config.MODEL_AB_SPLIT_DATE)")
    # D-217: the four counts on which the two forms are compared, all reference wells and by cluster
    def _med(col, g=ab):
        v = pd.to_numeric(g[col], errors="coerce").dropna()
        return (float(v.median()), int(len(v))) if len(v) else (np.nan, 0)
    # 1.12.0 (D-348): a cluster's medians over its cluster-level wells; "all" keeps every well
    groups = [("all", ab)] + [(f"C{c}", g) for c, g in ab[ab["In_Cluster_Level"].astype(bool)].groupby("Cluster")]
    # 1.50.0 (D-392 (2)): the open set Paper M is defined on, a group of its own at the end, so every per-group key
    # below gains an _open43 twin and no existing key moves
    _o43 = set(open_set_wells())
    ab43 = ab[ab["well"].astype(str).map(normalize_well_name).isin(_o43)]
    groups = groups + [(OPEN_SET_NAME, ab43)]
    for gname, g in groups:
        for d_ in ("fwd", "rev"):
            both = g[[f"nse_{d_}_A", f"nse_{d_}_B"]].dropna()
            for tag in ("A", "B"):
                v, n_ = _med(f"nse_{d_}_{tag}", both)
                rr.add(f"modelab_nse_{d_}_{tag}_median_{gname}", v, unit="",
                       note=f"median out-of-sample NSE, Model {tag}, "
                            + ("fitted before" if d_ == "fwd" else "fitted from")
                            + f" {MODEL_AB_SPLIT_DATE}, free-run over the other side; n = {n_} wells ({gname})")
            if len(both):
                rr.add(f"modelab_nse_{d_}_share_B_better_{gname}", float((both.iloc[:, 1] > both.iloc[:, 0]).mean()),
                       unit="fraction", note=f"share of wells where Model B's out-of-sample NSE beats Model A's ({d_}, {gname}, n = {len(both)})")
    # 1.14.0 (D-373): form T, the TLM, over every well where it ran (all reference wells; Paper M is cluster-free)
    for d_ in ("fwd", "rev"):
        v, n_ = _med(f"nse_{d_}_T", ab)
        rr.add(f"modelab_nse_{d_}_T_median_all", v, unit="",
               note=f"median out-of-sample NSE, the TLM (Model B with beta_3 = 0), "
                    + ("fitted before" if d_ == "fwd" else "fitted from")
                    + f" {MODEL_AB_SPLIT_DATE}, free-run over the other side; n = {n_} wells (all); D-373")
        t = pd.to_numeric(ab[f"nse_{d_}_T"], errors="coerce").dropna()
        rr.add(f"modelab_nse_{d_}_T_n_negative_all", int((t < 0).sum()), unit="wells",
               note=f"wells whose TLM out-of-sample NSE is negative ({d_}), of {len(t)}; D-373")
    # 1.34.0: form W, the water budget (the TLM without its constant)
    for d_ in ("fwd", "rev"):
        v, n_ = _med(f"nse_{d_}_W", ab)
        rr.add(f"modelab_nse_{d_}_W_median_all", v, unit="",
               note=f"median out-of-sample NSE, the water budget (TLM without its constant), "
                    + ("fitted before" if d_ == "fwd" else "fitted from")
                    + f" {MODEL_AB_SPLIT_DATE}, free-run over the other side; n = {n_} wells (all)")
        w = pd.to_numeric(ab[f"nse_{d_}_W"], errors="coerce").dropna()
        rr.add(f"modelab_nse_{d_}_W_n_negative_all", int((w < 0).sum()), unit="wells",
               note=f"wells whose water budget out-of-sample NSE is negative ({d_}), of {len(w)}")
    # 1.16.0 (D-373): the split scored from a 1930 spin-up, beside the published start-from-first-reading medians
    shifts = []
    for d_ in ("fwd", "rev"):
        both = ab[[f"nse1930_{d_}_A", f"nse1930_{d_}_B"]].dropna()
        for tag in ("A", "B"):
            v, n_ = _med(f"nse1930_{d_}_{tag}", both)
            rr.add(f"modelab_nse1930_{d_}_{tag}_median_all", v, unit="",
                   note=f"median out-of-sample NSE, Model {tag}, "
                        + ("fitted before" if d_ == "fwd" else "fitted from")
                        + f" {MODEL_AB_SPLIT_DATE}, run from the first month of the climate record at its own equilibrium "
                          f"(Script 39's spin-up) and scored on the other side; n = {n_} wells (all); D-373")
            pub = _med(f"nse_{d_}_{tag}", ab[[f"nse_{d_}_A", f"nse_{d_}_B"]].dropna())[0]
            if np.isfinite(v) and np.isfinite(pub):
                shifts.append(abs(v - pub))
        if len(both):
            rr.add(f"modelab_nse1930_{d_}_share_B_better_all", float((both.iloc[:, 1] > both.iloc[:, 0]).mean()),
                   unit="fraction", note=f"share of wells where Model B's NSE beats Model A's, both spun up from 1930 "
                                         f"({d_}, n = {len(both)}); D-373")
    rr.add("modelab_nse1930_max_median_shift_all", float(max(shifts)) if shifts else np.nan, unit="",
           note="largest absolute change, over both directions and Models A and B, of the median split-sample NSE "
                "when each run is spun up from 1930 instead of started from the test side's first reading; D-373")
    # form M (1.5.0): Model A at each well's depth to MHW, paired against Model A at DRAINAGE_DATUM
    for gname, g in groups:
        for d_ in ("fwd", "rev"):
            both = g[[f"nse_{d_}_A", f"nse_{d_}_M"]].dropna()
            v, n_ = _med(f"nse_{d_}_M", both)
            rr.add(f"modelab_nse_{d_}_M_median_{gname}", v, unit="",
                   note=f"median out-of-sample NSE, Model A at each well's depth to MHW, "
                        + ("fitted before" if d_ == "fwd" else "fitted from")
                        + f" {MODEL_AB_SPLIT_DATE}; n = {n_} wells ({gname})")
            if len(both):
                rr.add(f"modelab_nse_{d_}_share_M_better_{gname}", float((both.iloc[:, 1] > both.iloc[:, 0]).mean()),
                       unit="fraction", note=f"share of wells where the MHW datum's out-of-sample NSE beats the "
                                             f"{DRAINAGE_DATUM} m datum's ({d_}, {gname}, n = {len(both)})")
        for col, lab in (("datum_mhw_m", "depth from ground to MHW (form M's datum), m"),
                         ("drainage_share_A", "drainage share of losses, Model A"),
                         ("drainage_share_M", "drainage share of losses, Model A at the MHW datum")):
            v, n_ = _med(col, g)
            rr.add(f"modelab_{col}_median_{gname}", v, unit="", note=f"median: {lab}; full record, n = {n_} wells ({gname})")
    for col in ("datum_mhw_m", "drainage_share_A", "drainage_share_M"):
        v = pd.to_numeric(ab[col], errors="coerce").dropna()
        for q in (10, 90):
            rr.add(f"modelab_{col}_p{q}_all", float(np.percentile(v, q)) if len(v) else np.nan, unit="",
                   note=f"{q}th percentile over reference wells; n = {len(v)}")
    # 1.7.0 (D-259): the drainage share's spread by cluster under all three forms (Paper M Table 3). Additive:
    #   no existing key changes; the network-wide A and M percentiles above are not repeated.
    share_labs = (("drainage_share_A", "Model A"), ("drainage_share_B", "Model B"),
                  ("drainage_share_M", "Model A at the MHW datum"))
    for gname, g in groups:
        if gname != "all":
            v, n_ = _med("drainage_share_B", g)
            rr.add(f"modelab_drainage_share_B_median_{gname}", v, unit="",
                   note=f"median: drainage share of losses, Model B; full record, n = {n_} wells ({gname})")
        for col, lab in share_labs:
            if gname == "all" and col != "drainage_share_B":
                continue
            v = pd.to_numeric(g[col], errors="coerce").dropna()
            for q in (10, 90):
                rr.add(f"modelab_{col}_p{q}_{gname}", float(np.percentile(v, q)) if len(v) else np.nan, unit="",
                       note=f"{q}th percentile over wells: drainage share of losses, {lab}; full record, n = {len(v)} ({gname})")
    rr.add("modelab_datum_mhw_min_all", float(ab["datum_mhw_m"].min()), unit="m", note="shallowest depth to MHW, reference wells")
    rr.add("modelab_datum_mhw_max_all", float(ab["datum_mhw_m"].max()), unit="m", note="deepest depth to MHW, reference wells")
    # 1.8.0 (Paper M §5.5; Martin 2026-10-27 02:47 "Add the 3 spearman p values"): does the anchored datum carry the
    #   topography into beta_3? Spearman rho of each well's depth to MHW against beta_3 at that datum, against beta_3 at
    #   the network datum, and against the model-free e-folding time. Additive: no existing key changes.
    for col, lab in (("beta_3_M", "beta_3 at the MHW datum"), ("beta_3_A", f"beta_3 at the {DRAINAGE_DATUM} m datum"),
                     ("efold_obs_months", "model-free e-folding time (lag-1 autocorrelation)")):
        pair = ab[["datum_mhw_m", col]].apply(pd.to_numeric, errors="coerce").dropna()
        res = scipy_stats.spearmanr(pair["datum_mhw_m"], pair[col]) if len(pair) > 2 else None
        rr.add(f"modelab_rho_datum_mhw_vs_{col}_all", float(res.correlation) if res is not None else np.nan, unit="rho",
               note=f"Spearman rho, depth to MHW against {lab}; full record, n = {len(pair)} reference wells")
        rr.add(f"modelab_rho_datum_mhw_vs_{col}_p_all", float(res.pvalue) if res is not None else np.nan, unit="p",
               note=f"p-value of modelab_rho_datum_mhw_vs_{col}_all")
    for gname, g in groups:
        for col, lab in (("efold_obs_months", "observed deseasonalised level, lag-1 autocorrelation"),
                         ("efold_A_months", "Model A, -1/ln(1 - beta_3)"),
                         ("efold_B_months", "Model B, -1/ln(1 - beta_3)"),
                         ("efold_M_months", "Model A at each well's depth to MHW, -1/ln(1 - beta_3)")):
            v, n_ = _med(col, g)
            rr.add(f"modelab_{col}_median_{gname}", v, unit="months",
                   note=f"median e-folding memory: {lab}; full record, n = {n_} wells ({gname})")
    # 1.6.0 (T-119, D-255): the published estimate's companions, beside it
    for gname, g in groups:
        for col, lab in (("efold_obs_detr_months", "detrended (12 calendar-month means and a linear trend, fitted jointly), lag-1"),
                         ("efold_obs_yw_months", "calendar-month anomaly, noise-corrected rho2/rho1"),
                         ("efold_obs_yw_detr_months", "detrended, noise-corrected rho2/rho1"),
                         ("efold_obs_sgi_months", "detrended and divided by its calendar month's standard deviation (SGI-style), lag-1"),
                         ("efold_pos_months_detr", "detrended, wet anomalies (a > 0), two-regime AR(1)"),
                         ("efold_neg_months_detr", "detrended, dry anomalies (a < 0), two-regime AR(1)")):
            v, n_ = _med(col, g)
            key = {"efold_pos_months_detr": "efold_pos_detr_months",
                   "efold_neg_months_detr": "efold_neg_detr_months"}.get(col, col)
            rr.add(f"modelab_{key}_median_{gname}", v, unit="months",
                   note=f"median mean-reversion time, model-free: {lab}; full record, n = {n_} wells ({gname})")
        v, n_ = _med("trend_m_per_year", g)
        rr.add(f"modelab_trend_m_per_year_median_{gname}", v, unit="m/yr",
               note=f"median linear trend of the monthly level (joint fit with calendar-month means); n = {n_} wells ({gname})")
        pair = g[["efold_pos_months_detr", "efold_neg_months_detr", "asym_p_detr"]].apply(pd.to_numeric, errors="coerce").dropna()
        rr.add(f"modelab_asym_neg_pos_ratio_median_{gname}",
               float((pair["efold_neg_months_detr"] / pair["efold_pos_months_detr"]).median()) if len(pair) else np.nan,
               unit="", note=f"median over wells of dry/wet reversion-time ratio (detrended); n = {len(pair)} wells ({gname})")
        sig = pair[pair["asym_p_detr"] < ASYM_ALPHA]
        rr.add(f"modelab_asym_n_sig_{gname}", int(len(sig)), unit="wells",
               note=f"wells whose wet/dry difference is significant at p < {ASYM_ALPHA} (detrended; of {len(pair)} fitted, {gname})")
        rr.add(f"modelab_asym_n_sig_dry_slower_{gname}", int((sig["efold_neg_months_detr"] > sig["efold_pos_months_detr"]).sum()),
               unit="wells", note=f"of those, dry anomalies revert more slowly ({gname})")
        rr.add(f"modelab_asym_n_sig_wet_slower_{gname}", int((sig["efold_neg_months_detr"] < sig["efold_pos_months_detr"]).sum()),
               unit="wells", note=f"of those, wet anomalies revert more slowly ({gname})")
    pair = ab[["efold_pos_months_detr", "efold_neg_months_detr"]].apply(pd.to_numeric, errors="coerce").dropna()
    k = int((pair["efold_neg_months_detr"] > pair["efold_pos_months_detr"]).sum())
    rr.add("modelab_asym_sign_test_p_all",
           float(scipy_stats.binomtest(k, len(pair), 0.5).pvalue) if len(pair) else np.nan, unit="",
           note=f"two-sided sign test across wells of dry > wet reversion time (detrended): {k} of {len(pair)}")
    for col, lab in (("corr_beta_2_beta_3_A", "beta_2 / beta_3 estimates, Model A"),
                     ("corr_beta_2_beta_3_B", "beta_2 / beta_3 estimates, Model B"),
                     ("corr_alpha_beta_3_B", "intercept / beta_3 estimates, Model B"),
                     ("drainage_m_month_A", "mean drainage flux, Model A (m/month)"),
                     ("drainage_m_month_B", "mean drainage flux about the fitted base, Model B (m/month)"),
                     ("drainage_share_B", "drainage share of losses, Model B"),
                     ("corr_beta_2_beta_3_M", "beta_2 / beta_3 estimates, Model A at the MHW datum"),
                     ("base_depth_B_m", "Model B fitted base (zero-drainage level), m below ground")):
        v, n_ = _med(col)
        rr.add(f"modelab_{col}_median_all", v, unit="", note=f"median over reference wells: {lab}; full record, n = {n_}")
    # 1.47.0 (D-389): the trade-off Paper M Section 4.7.2 describes - beta_3 against the floor, not the coded intercept
    _cbf = pd.to_numeric(ab["corr_beta_3_floor_B"], errors="coerce").dropna()
    rr.add("modelab_corr_beta_3_floor_B_median_all", float(_cbf.median()) if len(_cbf) else np.nan, unit="",
           note=f"median over reference wells of the correlation of the beta_3 and floor-level estimates, Model B "
                f"(delta method from the least-squares covariance; floor = alpha / beta_3 - DRAINAGE_DATUM); full record, "
                f"n = {len(_cbf)}")
    rr.add("modelab_corr_beta_3_floor_B_n_positive_all", int((_cbf > 0).sum()), unit="wells",
           note=f"wells where that correlation is positive (a larger beta_3 with a shallower floor), of {len(_cbf)}")
    rr.add("modelab_corr_beta_3_floor_B_n_all", int(len(_cbf)), unit="wells",
           note="wells with a finite beta_3-floor correlation, Model B, full record")
    _open_set_keys(rr, ab43)                                 # 1.50.0 (D-392): the _all-only keys on the open set
    rr.add("pastas_version", ps.__version__, unit="", note="Pastas release the cross-check ran on")
    rr.add("pastas_n_wells", int(df["well"].nunique()), unit="wells",
           note="reference wells with a converged Pastas AR(1) fit")
    for basis, g in df.groupby("basis"):
        rr.add(f"pastas_n_identified_{basis}", int(g["identified"].sum()), unit="wells",
               note=f"{basis}: wells whose response time is identified on the fitted months (e-fold <= {PASTAS_IDENT_EFOLD_WINDOW_FRAC} x n and relative SE <= {PASTAS_IDENT_MAX_REL_SE})")
        for c, gc in g.groupby("Cluster_Label"):
            rr.add(f"pastas_n_not_identified_C{gc['Cluster'].iloc[0]}_{basis}", int((~gc["identified"]).sum()), unit="wells",
                   note=f"{basis}, {c}: wells not identified (of {len(gc)})")
    # 1.24.0 (Martin 2026-12-17, Paper M v1_98: "the only reason for keeping the B3 bound ... is if that's what
    # happens in pastas"): Pastas's own limit on the response time. Its exponential response needs a > 0 and caps a
    # at the rfunc's pmax (days; this script keeps the Pastas default), which in the monthly form holds beta_3 at or
    # above 1 - exp(-DAYS_PER_MONTH / pmax). Wells whose AR(1) fit sits on that cap are counted per basis.
    a_max = float(_rfunc(ps).get_init_parameters("rch").loc["rch_a", "pmax"])
    rr.add("pastas_a_max_days", a_max, unit="days",
           note=f"upper bound on the Pastas {PASTAS_RESPONSE} response time a (rfunc default pmax, unchanged here)")
    rr.add("pastas_beta3_min_implied", float(1.0 - np.exp(-DAYS_PER_MONTH / a_max)), unit="per month",
           note="the monthly-form beta_3 Pastas's cap on a implies: 1 - exp(-DAYS_PER_MONTH / a_max); Pastas cannot go below it")
    for basis, g in df.groupby("basis"):
        at_cap = g["pastas_ar1_efold_months"] * DAYS_PER_MONTH >= a_max * (1 - 1e-6)
        rr.add(f"pastas_n_at_a_cap_{basis}", int(at_cap.sum()), unit="wells",
               note=f"{basis}: wells whose Pastas AR(1) response time sits on its cap of {a_max:g} days")
        rr.add(f"pastas_wells_at_a_cap_{basis}", ", ".join(g.loc[at_cap, "well"].astype(str).str.upper()) or "none",
               unit="", note=f"{basis}: the wells counted in pastas_n_at_a_cap_{basis}")
    for basis in df["basis"].unique():
      bsuf = "" if basis == "comparison_window" else "_full"
      for grp, suffix in (("all", ""), ("identified", "_identified")):
        for q in QUANTITIES:
            for model in ("ssmB", "ssmA"):
                a = agree[(agree.basis == basis) & (agree.fit == "pastas_ar1") & (agree.ssm_model == model) & (agree.quantity == q) & (agree.group == grp)]
                if not len(a):
                    continue
                r = a.iloc[0]
                rr.add(f"pastas_vs_{model}_{q}_r{suffix}{bsuf}", r.pearson_r, unit="",
                       note=f"Pearson r, Pastas (AR1 noise) {q} against SSM {model} at n = {int(r.n)} wells ({grp}, {basis})")
                rr.add(f"pastas_vs_{model}_{q}_rho{suffix}{bsuf}", r.spearman_rho, unit="",
                       note=f"Spearman rho, Pastas (AR1 noise) {q} against SSM {model} at n = {int(r.n)} wells ({grp}, {basis})")
                if q != "base_level_m":
                    rr.add(f"pastas_vs_{model}_{q}_median_ratio{suffix}{bsuf}", r.median_ratio_pastas_over_ssm, unit="",
                           note=f"median Pastas:{model} ratio of {q} (p16 {r.ratio_p16:.3f}, p84 {r.ratio_p84:.3f}; {grp}, {basis})")
                else:
                    rr.add(f"pastas_vs_{model}_{q}_median_diff{suffix}{bsuf}", r.median_difference, unit="m",
                           note=f"median Pastas minus {model} base level ({grp}, {basis})")
    for q in ("beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage", "gain", "efold_months", "f_evap"):
        rr.add(f"pastas_synthetic_{q}_ratio_median", float(syn[f"ratio_{q}"].median()), unit="",
               note=f"median over the five synthetic centroid wells of Pastas-recovered / generating {q}: the unit conversion check")
    rr.add("pastas_synthetic_base_level_diff_median", float(syn["diff_base_level_m"].median()), unit="m",
           note="median Pastas-recovered minus generating base level on the synthetic wells")
    for r in ws_sum.itertuples():                           # 1.13.0 (D-362): Paper M's groupings, no cluster
        for col, unit, what in (("n", "count", "wells"), ("nse_fwd_B", "", "split-sample NSE, fitted before 2018"),
                                ("nse_rev_B", "", "split-sample NSE, fitted from 2018"),
                                ("nse_fwd_A", "", "Model A split-sample NSE, fitted before 2018"),
                                ("nse_rev_A", "", "Model A split-sample NSE, fitted from 2018"),
                                ("nse_fwd_T", "", "TLM split-sample NSE, fitted before 2018 (D-373)"),
                                ("nse_rev_T", "", "TLM split-sample NSE, fitted from 2018 (D-373)"),
                                ("n_neg_fwd_T", "count", "wells with negative TLM split-sample NSE, fitted before 2018"),
                                ("n_neg_rev_T", "count", "wells with negative TLM split-sample NSE, fitted from 2018"),
                                ("efold_B_months", "months", "Model B mean-reversion time"),
                                ("efold_obs_months", "months", "model-free mean-reversion time"),
                                ("drainage_share_B", "", "Model B drainage share of the loss"),
                                ("beta_1_B", "", "Model B beta_1"), ("beta_2_B", "", "Model B beta_2"),
                                ("beta_3_B", "", "Model B beta_3"),
                                ("beta_1_A", "", "Model A (fixed floor at DRAINAGE_DATUM) beta_1, comparison window"),
                                ("beta_2_A", "", "Model A beta_2, comparison window"),
                                ("beta_3_A", "", "Model A beta_3, comparison window"),
                                ("beta_1_T", "", "TLM beta_1, comparison window (Script 08)"),
                                ("beta_2_T", "", "TLM beta_2, comparison window (Script 08)"),
                                ("alpha_T_mm", "mm/month", "TLM constant, comparison window (Script 08)"),
                                ("nse_fwd_W", "", "water budget split-sample NSE, fitted before 2018"),
                                ("nse_rev_W", "", "water budget split-sample NSE, fitted from 2018"),
                                ("n_neg_fwd_W", "count", "wells with negative water budget split-sample NSE, fitted before 2018"),
                                ("n_neg_rev_W", "count", "wells with negative water budget split-sample NSE, fitted from 2018"),
                                ("beta_1_W", "", "water budget beta_1, comparison window (Script 08)"),
                                ("beta_2_W", "", "water budget beta_2, comparison window (Script 08)"),
                                ("n_beta3_identified", "count", "wells with Model B beta_3 p < 0.05"),
                                ("n_beta3_identified_A", "count", "wells with Model A (fixed floor at DRAINAGE_DATUM) "
                                                                  "beta_3 p < 0.05, comparison window")):
            rr.add(f"wellset_{col}_{r.well_set}", getattr(r, col), unit=unit,
                   note=f"{'median over wells of ' if not col.startswith('n') else ''}{what}; set {r.well_set} "
                        f"(utils/well_sets.py), n = {r.n}; D-362")
        for k in COEF_RANGE_COLS:                           # 1.23.0 (audit A7(a))
            for st in ("min", "max"):
                rr.add(f"wellset_{k}_{st}_{r.well_set}", getattr(r, f"{k}_{st}"),
                       unit="mm/month" if k == "alpha_T_mm" else "",
                       note=f"{st} over the set's wells of {k} (comparison window); set {r.well_set}, n = {r.n}; audit A7(a)")
        for col in ("nse_fwd_B_min", "nse_fwd_B_max", "nse_rev_B_min", "nse_rev_B_max"):
            rr.add(f"wellset_{col}_{r.well_set}", getattr(r, col), unit="",
                   note=f"{col.split('_')[-1]} over the set's wells of the split-sample NSE; set {r.well_set}; D-362")
        for form, lab in (("B", "fitted-floor model (Model B)"),     # 1.38.0 (Martin 2026-12-22)
                          ("A", "fixed-floor model (Model A, floor at DRAINAGE_DATUM)")):
            nr = int(getattr(r, f"n_recession_{form}"))
            for st, pre in (("", "median"), ("_min", "min"), ("_max", "max")):
                rr.add(f"wellset_recession_{form}_months{st}_{r.well_set}",
                       getattr(r, f"recession_{form}_months{st}"), unit="months",
                       note=f"{pre} over the set's wells of the {lab} recession time -1/ln(1 - beta_3), comparison "
                            f"window; set {r.well_set}, n = {nr} of {r.n} (beta_3 <= 0 or missing excluded)")
            rr.add(f"wellset_n_recession_{form}_{r.well_set}", nr, unit="count",
                   note=f"wells with a defined {lab} recession time (0 < beta_3 < 1, comparison window); "
                        f"set {r.well_set}, of {r.n}")
    # 1.20.0 (audit A9b; Paper 1 Figure 14): Pastas's recession e-fold by cluster, full record, cluster-level wells.
    # Pastas fits its own response function and base level, so a slow recession it finds is not the SSM's alpha-beta_3
    # trade-off (D-332): it is the second, independent witness that the Main Forest drains slowest.
    _pw = df[(df["basis"] == "full_record") & df["In_Cluster_Level"].astype(bool)].copy()
    _pw["pastas_efold_months"] = pd.to_numeric(_pw["pastas_efold_months"], errors="coerce")
    for _c, _g in _pw.groupby("Cluster"):
        _v = _g["pastas_efold_months"].dropna()
        _lab = CLUSTER_LABELS.get(int(_c), f"C{_c}")
        for _st, _x in (("median", _v.median()), ("min", _v.min()), ("max", _v.max())):
            rr.add(f"pastas_efold_full_{_st}_C{int(_c)}", float(_x), unit="months",
                   note=f"{_st} over cluster-level wells of the Pastas recession e-folding time (gamma response), "
                        f"full record from RECORD_FIT_START; {_lab}, n = {len(_v)}")
    _c4 = _pw.loc[_pw["Cluster"] == 4, "pastas_efold_months"].dropna()
    _open = _pw.loc[_pw["Cluster"].isin([1, 2, 3]), "pastas_efold_months"].dropna()
    rr.add("pastas_efold_full_c4_min_minus_open_max", float(_c4.min() - _open.max()), unit="months",
           note="the Main Forest's (C4) fastest well less the open dune's (C1, C2, C3o) slowest, Pastas recession e-fold, "
                "full record; positive = every Main Forest well is slower than every open-dune well")
    rr.save(OUT_48_REPORT_NUMBERS)
    saved(OUT_48_REPORT_NUMBERS.name)

    if not no_fig:
        phase(6, "Figure")
        plot(df, agree)
        plot(df, agree, paper=True)          # 1.51.0 (D-393)
    split_free_run(lev, lev_cols, cl, ab, no_fig=no_fig)      # 1.15.0 (D-373): Paper M Figure 3; 1.25.0 wells from ab
    record_chart(lev, lev_cols, master, no_fig=no_fig)       # 1.36.0: Paper M v1_119 Figure 2
    wcoef, wsrc = window_coefficients(master, mb)            # 1.39.0: the comparison-window coefficients
    wbf = water_budget_fig(lev, lev_cols, cl, wcoef, wsrc, no_fig=no_fig)   # 1.36.0; 1.39.0 on the window
    # 1.19.0 (D-362): Paper M Figure 1; 1.47.0 (D-389) drawn after 48_12, with 48_12's well in bold
    # 1.49.0 (D-391): bold = the well Figures 4 and 5 plot (48_12's) + SITE_MAP_TEXT_WELLS; Figure 7 plots no single well
    _bold = site_map_bold_wells(str(wbf["well"].iloc[0]))
    site_map(no_fig=no_fig, fig_well=str(wbf["well"].iloc[0]), bold=_bold)
    site_map(no_fig=no_fig, fig_well=str(wbf["well"].iloc[0]), bold=(*_bold, "ceh2", "ceh30", "ceh31", "ceh32", "ceh33", "ceh16"), paper=True)   # 1.51.0 (D-393)
    odm = well_run_1930(lev, lev_cols, cl, wcoef, wsrc, str(wbf["well"].iloc[0]), no_fig=no_fig)   # 1.42.0: 48_13 at 48_12's well (D8)
    # 1.39.0: the keys Paper M's Figure 4 and 5 captions and text can bind, appended to 48_report_numbers
    _fw = f"comparison window {COMPARISON_WINDOW_START[:7]} to {REFERENCE_CUTOFF_DATE[:7]}"
    for pre in ("wbfig", "mean1930"):
        rr.add(f"{pre}_fit_first_month", COMPARISON_WINDOW_START, unit="date",
               note=f"first month of the window every form in {'48_12' if pre == 'wbfig' else '48_13'} is fitted on")
        rr.add(f"{pre}_fit_last_month", REFERENCE_CUTOFF_DATE, unit="date",
               note=f"last month of the window every form in {'48_12' if pre == 'wbfig' else '48_13'} is fitted on")
    rr.add("wbfig_well", str(wbf["well"].iloc[0]).upper(), unit="well",
           note="48_12's well: the open-dune well of 48_07 (Paper M Figure 3)")
    rr.add("site_map_figure_well", normalize_well_name(str(wbf["well"].iloc[0])).upper(), unit="well",
           note="1.47.0 (D-389): the well 48_08 (Paper M Figure 1) draws in bold for Figures 4 and 5 - 48_12's well")
    # 1.49.0 (D-391): site_map_split_fig_wells retired (Figure 7 plots no single well; no document cited it)
    rr.add("site_map_text_wells", ", ".join(sorted((normalize_well_name(w).upper() for w in SITE_MAP_TEXT_WELLS),
                                                   key=_well_sort_key)), unit="well",
           note="1.49.0 (D-391): SITE_MAP_TEXT_WELLS, the wells whose runs Paper M Sections 4.4, 4.6 and 4.7 discuss by "
                "name, bold in 48_08 beside the well Figures 4 and 5 plot")
    rr.add("site_map_bold_wells", ", ".join(sorted((w.upper() for w in _bold), key=_well_sort_key)), unit="well",
           note="1.49.0 (D-391): the wells 48_08 (Paper M Figure 1) draws in bold - the well Figures 4 and 5 plot and "
                "SITE_MAP_TEXT_WELLS, those whose runs Sections 4.4, 4.6 and 4.7 discuss by name")
    rr.add("wbfig_run_first_month", str(wbf.loc[wbf["observed_m"].notna(), "month"].iloc[0]), unit="date",
           note="48_12: the first reading from RECORD_FIT_START, where every form's free run starts")
    for tag in ("water_budget", "tlm", "fixed_floor", "fitted_floor"):
        rr.add(f"wbfig_nse_{tag}", float(wbf[f"{tag}_nse"].iloc[0]), unit="",
               note=f"48_12: NSE of the {tag} free run over every reading from its start to the cutoff; {_fw}")
        rr.add(f"wbfig_nse_window_{tag}", float(wbf[f"{tag}_nse_window"].iloc[0]), unit="",
               note=f"48_12: NSE of the same {tag} free run over the comparison window's readings alone")
    if "net36" in odm.attrs:                               # 1.53.0: 48_13c's three-year means, rainfall less PET (mm a year)
        n36 = odm.attrs["net36"].dropna()
        late = n36.loc["1990":]
        ff = odm.set_index("month")["fitted_floor_m"].dropna()
        for k_, v_, m_ in (("max", n36.max(), n36.idxmax()), ("max_since_1990", late.max(), late.idxmax()), ("min", n36.min(), n36.idxmin())):
            rr.add(f"longrec_net36_{k_}_mm_yr", float(v_), unit="mm/yr", note=f"48_13c: rainfall less PET over 36 months, {k_.replace('_', ' ')}, as a yearly mean")
            rr.add(f"longrec_net36_{k_}_month", f"{m_:%Y-%m}", unit="date", note=f"48_13c: the last month of that 36 ({k_.replace('_', ' ')})")
        rr.add("longrec_fitted_floor_max_month", str(ff.idxmax()), unit="date", note="48_13: the month of the fitted-level model's highest level at the figure well, run from the record's first month")
    rr.add("mean1930_run_first_month", str(odm["month"].iloc[0]), unit="date",
           note="48_13: the first month of the climate record, where every form's free run starts")
    # 1.42.0 (PM137-fig6): 48_13 is one well (D8), no longer the open-dune mean; the open-dune-mean keys
    # (mean1930_n_wells_*, the means' bias and extremes) are retired - no document cites them - and replaced by the
    # well's own keys below.
    rr.add("mean1930_well", str(odm["well"].iloc[0]), unit="well",
           note="48_13's well: 48_12's well, the open-dune well of 48_07 (Paper M Figure 3)")
    for tag in odm.attrs["runs"]:
        rr.add(f"mean1930_bias_{tag}_m", float(odm.attrs["bias"][tag]), unit="m",
               note=f"48_13: mean over the well's readings from RECORD_FIT_START to the cutoff of the {tag} run less the "
                    f"observed level; + = too high; {_fw}")
        rr.add(f"mean1930_nse_window_{tag}", float(odm.attrs["nse_window"][tag]), unit="",
               note=f"48_13: NSE of the {tag} run from the first month over the comparison window's readings; {_fw}")
        rr.add(f"mean1930_max_{tag}_m", float(odm[f"{tag}_m"].max()), unit="m",
               note=f"48_13: highest level of the {tag} run at the well, from the first month; m relative to ground")
        rr.add(f"mean1930_min_{tag}_m", float(odm[f"{tag}_m"].min()), unit="m",
               note=f"48_13: lowest level of the {tag} run at the well, from the first month; m relative to ground")
    floor_depth_sweep(lev, lev_cols, cl, master, ab, rr, no_fig=no_fig)   # 1.40.0: Paper M Section 3.2's floor figure
    split_censored_check(lev, lev_cols, cl, master, ab, rr)   # 1.45.0 (D-281, Martin's "(b)"): beside the published split
    rr.save(OUT_48_REPORT_NUMBERS)
    saved(f"{OUT_48_REPORT_NUMBERS.name} (with the 48_12/48_13 keys, 1.39.0, and the floordepth_* keys, 1.40.0)")
    result("Pastas cross-check", f"{len(df)} wells; see {OUT_48_AGREEMENT.name}")
    done("48")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Pastas cross-check of the per-well SSM")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    sys.exit(main(no_fig=args.no_fig))
