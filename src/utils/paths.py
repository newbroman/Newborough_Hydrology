"""
utils/paths.py
Central definition of all input and output paths for the pipeline.

All scripts import from here rather than hardcoding paths. If a file moves
or is renamed, change it in one place and it propagates everywhere.

Structure
---------
Intermediate files (read by downstream scripts) live in OUT_DIR root.
Final outputs (figures, tables, reports) live in per-script subfolders.
"""

__version__ = "2.77.0"  # 2027-01-02 (changelog 2027-01-02g): OUT_58_MONTHS_BELOW. Was "2.76.0"  # 2027-01-02 (changelog 2027-01-02d; SQ-48): DIR_58 and OUT_58_*. Was "2.75.0"  # 2027-01-01 (changelog 2027-01-01zf; SQ-47): DIR_57 and OUT_57_*. Was "2.74.0"  # 2027-01-01 (changelog 2027-01-01ze; SQ-46): DIR_48Z and OUT_48Z_*. Was "2.73.0"  # 2027-01-01 (changelog 2027-01-01y; SQ-45): DIR_48Y and OUT_48Y_*. Was "2.72.0"  # 2027-01-01 (changelog 2027-01-01g; SQ-44): DIR_31C and OUT_31C_*. Was "2.71.0"  # 2027-01-01 (changelog 2027-01-01f; SQ-43): DIR_48X and OUT_48X_*. Was "2.70.0"  # 2027-01-01 (changelog 2027-01-01e; SQ-42): DIR_48W and OUT_48W_*. Was "2.69.0"  # 2027-01-01 (changelog 2027-01-01c; SQ-41): DIR_48V and OUT_48V_*. Was "2.68.0"  # 2026-12-31 (changelog 2026-12-31k; SQ-39, SQ-40; Martin, NRG coordinator thread, 19:44 UTC): DIR_48T, DIR_48U and their files, FORECAST_2026_WEATHER and FORECAST_2026_READINGS. Was "2.67.0"  # 2026-12-31 (changelog 2026-12-31j): OUT_48R_TREE_FIG. Was "2.66.0"  # 2026-12-31 (changelog 2026-12-31i; SQ-38; Martin, NRG coordinator thread, 19:11 and 19:14 UTC): DIR_48S and OUT_48S_*. Was "2.65.0"  # 2026-12-31 (changelog 2026-12-31h; SQ-37; Martin, NRG coordinator thread, 16:21 and 18:54 UTC): DIR_48R and OUT_48R_*. Was "2.64.0"  # 2026-12-31 (changelog 2026-12-31g; SQ-36; Martin, NRG coordinator thread, 16:06 and 16:10 UTC): DIR_48Q and OUT_48Q_*. Was "2.63.0"  # 2026-12-31 (changelog 2026-12-31f): OUT_39_FIG_OPEN and OUT_39_FIG_FOREST. Was "2.62.0"  # 2026-12-31 (changelog 2026-12-31e): DIR_48P and OUT_48P_*. Was "2.61.0"  # 2026-12-31 (changelog 2026-12-31a): DATA_KML_FLOOD_2021, DATA_KML_WARREN, OUT_47D_AERIAL and OUT_47D_FIG_AERIAL. Was "2.60.0"  # 2026-12-31 (changelog 2026-12-31a): DIR_47C, DIR_47D and their outputs. Was "2.59.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-34): DIR_48O and OUT_48O_*. Was "2.58.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-30): OUT_48M_SHIFTS, DIR_48N and OUT_48N_*. Was "2.57.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-29): DIR_48M and OUT_48M_*. Was "2.56.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-27; Martin, NRG coordinator thread: "Let's use 3 meters instead of 3.7 meters"): DIR_48L and OUT_48L_*. Was "2.55.0"  # 2026-12-30 (changelog 2026-12-30b; SQ-26; Martin, NRG coordinator thread: "it should be a proper test"): DIR_26E and OUT_26E_*. Was "2.54.0"  # 2026-12-30 (SQ-23 to SQ-25): INT_RAIN_RECORD (Script 01), DIR_48J and OUT_48J_* (the rain gauges), DIR_48K and OUT_48K_* (the main tests on other rain), MIDAS_GAUGES_*, COAST_NW_WALES; OUT_DIR honours NRG_OUT_DIR, set only by Script 48k. Was "2.53.0"  # 2026-12-30 (changelog 2026-12-30a; Martin 2026-12-30): OUT_39B_OPEN_SERIES, OUT_39B_LONG_RECORD and their figures. Was "2.52.0"  # 2026-12-30 (changelog 2026-12-30a): OUT_48_PERIODS_FIG. Was "2.51.0"  # 2026-12-30 (changelog 2026-12-30a; SQ-22): DIR_48I and OUT_48I_*. Was "2.50.0"  # 2026-12-30 (changelog 2026-12-29e; Martin 2026-12-29: "Do we need to include that graphic to show why the balance fits?"): OUT_48E_DOME_FIG. Was "2.49.0"  # 2026-12-29 (changelog 2026-12-29e; D-393, SQ-19, SQ-20): DIR_48G and DIR_48H and the outputs of Scripts 48g and 48h; the open-set figure variants of Scripts 08, 48, 50a and 50b. Additive; no value moves. Was "2.48.0"  # 2026-12-29 (changelog 2026-12-29d; SQ-18; Martin 2026-12-29: "Yes, add the new step"): DIR_48F and the outputs of Script 48f. Additive; no value moves. Was "2.47.0"  # 2026-12-29 (changelog 2026-12-29d; SQ-14 to SQ-17; Martin 2026-12-29: "Yes, build the one pipeline step covering the one-way flow and the vapor transpiration and lake checks"): DIR_48E and the outputs of the new step Script 48e. Additive; no value moves. Was "2.46.0"  # 2026-12-29 (changelog 2026-12-29c; SQ-13; Martin 2026-12-29: "yes, register the 2000 rainfall test and build it"): DIR_39D and the outputs of the new step Script 39d (39d_hindcast_wet2000/39d_01_wet2000_per_tau.csv, 39d_02_wet2000_per_well.csv, 39d_03_wet2000_per_year.csv, 39d_04_wet2000.png, 39d_report_numbers.csv). Additive. Was "2.45.0"  # 2026-12-29 (changelog 2026-12-29a; SQ-12; Martin 2026-12-29: "look at the 1989 to 96 dry spell along with the 2005 to 2009 wet spell"): DIR_39C and the outputs of the new step Script 39c (39c_hindcast_extremes/39c_01_extremes_per_year.csv, 39c_02_extremes_per_well.csv, 39c_03_extremes_driver.png, 39c_report_numbers.csv); DATA_NAO_HURRELL, a private input. Additive. Was "2.44.0"  # 2026-12-29 (changelog 2026-12-28m; SQ-11 addition; Martin 2026-12-29: "to make the comparison proper, you would only use the Open Gene wells and the 30 wells"): OUT_48D_OPEN (48d_split_early_wells/48d_03_split_open_medians.csv), Script 48d 1.1.0's open-ground comparison. Additive. Was "2.43.0"  # 2026-12-28 (changelog 2026-12-28m; SQ-11; Martin 2026-12-28: "Build the register and check the January 2018 split medians at the 30 wells with records from January 2010 against all 66"): DIR_48D and the outputs of the new step Script 48d (48d_split_early_wells/48d_01_split_subset_medians.csv, 48d_02_subset_wells.csv, 48d_report_numbers.csv). Additive. Was "2.42.0"  # 2026-12-28 (changelog 2026-12-28l; SQ-10; Martin 2026-12-28: "register the 2005-09 hindcast and build it"): DIR_39B and the outputs of the new step Script 39b (39b_hindcast_2005_09/39b_01_hindcast_per_well.csv, 39b_02_hindcast_bias.png, 39b_report_numbers.csv). Additive. Was "2.41.0"  # 2026-12-28 (changelog 2026-12-28a; Martin's card Q7 on the Gemini review of PaperM_JoH v1_13: "Add it and build the synthetic test"): DIR_48C and the outputs of the new step Script 48c (48c_estimator_synthetic/48c_01_estimator_runs.csv, 48c_02_estimator_summary.csv, 48c_03_estimator_bias.png, 48c_report_numbers.csv). Additive. Was "2.40.0"  # 2026-12-27 (D-387; Martin 2026-12-27: "If a script needs a new number, we should not just bury it inside an existing script"): DIR_48B and OUT_48B_REPORT_NUMBERS (48b_pastas_robustness/48b_report_numbers.csv) for the new step Script 48b, the Pastas robustness check moved out of Script 50e; OUT_50_PASTAS_SPLIT, _HINDCAST, _PROJECTION, _CW_FITS and _VERDICTS keep their names and file names (50_64..50_68) and move to DIR_48B. Was "2.39.0"  # 2026-12-27 (changelog 2026-12-27m; Martin, 27 Dec, option (b): measure whether the split test's handling of dry months matters): OUT_48_SPLIT_CENSORED (48_pastas_crosscheck/48_15_split_censored.csv), Script 48 1.45.0's censored split test beside the published one (D-281). Additive. Was "2.38.0"  # 2026-12-27 (changelog 2026-12-27k; Martin, NRG coordinator chat: "the Pastas re-run becomes a pipeline step"): OUT_50_PASTAS_SPLIT, _HINDCAST, _PROJECTION, _CW_FITS and _VERDICTS (50e_drier_epochs/50_64..50_68), Script 50e 1.4.0's E20: Paper M's three out-of-sample tests with Pastas's own coefficients. Additive. Was "2.37.0"  # 2026-12-27 (changelog 2026-12-27c; Martin, 2026-12-27: Figure 15 site-free for the JoH version, and two graphical-abstract candidates, "fig 6 panel a and fig 8 panel a" or Figure 4): OUT_50_DECISION_FIG_GENERIC (50c_transfer/50_55b_decision_tree_generic.png, Script 50c 1.14.0), OUT_50_GRAPHICAL_ABSTRACT (50a_record_length/50_63_graphical_abstract.png, Script 50a 1.15.0) and OUT_48_GRAPHICAL_ABSTRACT_FIG4 (48_pastas_crosscheck/50_63b_graphical_abstract_fig4.png, Script 48 1.43.0). Additive. Was "2.36.0"  # 2026-12-26 (Martin, Paper M v1_140 structure review, coordinator cards 5 and 6): OUT_50_FIG_PAPER (50a_record_length/50_06_record_length_paper.png, Script 50a 1.14.0) and OUT_50_PROJ_METHODS_FIG (50b_datum_bases/50_61_projection_by_pet_method.png, Script 50b 1.11.0). Additive. Was "2.35.0"  # 2026-12-23 (Martin, Paper M review page, Section 3.6: "i wonder if an example of a filled record using neighbouring values should be shown in the results"): OUT_51_FIG_EXAMPLE (51_11_gap_fill_example.png) and OUT_51_EXAMPLE (51_11_gap_fill_example.csv), Script 51 1.10.0: one hold-out target per window, its record with the hidden months filled. Additive. Was "2.34.0"  # 2026-12-23 (changelog 2026-12-23c, D-383 (5); Martin: "yes, publish the UKCP 18-factor file and its derivation scripts"): UKCP18_SAMPLE_FACTORS now the public copy, data/ukcp18/ukcp18_b8110_sample_factors.csv (byte-identical, SHA-256 6fb7bb9d...; scripts in tools/ukcp18/); was working/data/ukcp18/derived/ (private). No number moves. Was "2.33.0"  # 2026-12-23 (changelog 2026-12-23a; Martin, Paper M Section 3.2, on the 3.7 m floor: "should we have a figure here.. where is it!"): OUT_48_FLOOR_DEPTH (48_14_floor_depth.csv), OUT_48_FLOOR_DEPTH_WELLS (48_14_floor_depth_wells.csv) and OUT_48_FLOOR_DEPTH_FIG (48_14_floor_depth.png), Script 48 1.40.0: the fixed-floor model refitted at every floor depth of the datum sweep. Additive. Was "2.32.0"  # 2026-12-22 (Martin: "yes, build the Table 2 figure and refit Figures 4 and 5"): OUT_08_WELLSET_MEAN_FIG (08_lcsc_07_wellset_mean_free_run.png) and OUT_08_WELLSET_MEAN (08_lcsc_07_wellset_mean_free_run.csv), Script 08 2.9.0: Paper M Table 2's figure, each well set's mean observed level against the mean of the free runs Table 2 scores. Additive. Was "2.31.0"  # 2026-12-22 (Martin: "Think we should show the fitted against the average observed records"; "From 1930"): OUT_48_OPEN_DUNE_MEAN_1930_FIG (48_13_open_dune_mean_1930.png) and OUT_48_OPEN_DUNE_MEAN_1930 (48_13_open_dune_mean_1930.csv), Script 48 1.37.0: the open-dune mean observed level against the mean free runs of the four forms from 1930. Was "2.30.0"  # 2026-12-21 (Martin, Paper M v1_119: "we need a gant chart of well records"): OUT_48_RECORD_CHART (48_11_well_records.png) and OUT_48_RECORDS (48_11_well_records.csv), Paper M Figure 2; OUT_48_WATER_BUDGET_FIG (48_12_water_budget.png) and OUT_48_WATER_BUDGET (48_12_water_budget.csv), Paper M's water-budget figure: monthly rainfall less PET above observed levels and the water budget's free run, 2010 to the cutoff (Martin: "just show the water budget and wells from 2010 to 2026"). Additive. Was "2.29.0"  # 2026-12-21 (D-382; Martin card r7 "Update, and give it a CSV"): OUT_19_SCENARIO_PRESETS (19_scenario_presets.csv), the scenario viewer's preset table. Additive. Was "2.28.0"  # 2026-12-20 (D-382): OUT_50_PROJ_METHODS (50_60) and UKCP18_SAMPLE_FACTORS (private, per-sample UKCP18 factors) for Script 50b 1.10.0. Was "2.27.0"  # 2026-12-20 (Martin: "approve the restructure"): OUT_48_DATA_SOURCES (48_09), Paper M Table 1. Additive. Was "2.26.0"  # 2026-12-18 (D-378; Martin: "treat the 5 as missed and cap the 24"): INT_DRY_ONE_MONTH (01_dry_one_month.csv). Additive. Was "2.25.0"  # 2026-12-10 (Martin: "panel b to the supplementary"): OUT_18_MEAN_REVERSION_SSM and OUT_18_MEAN_REVERSION_CSV. Additive. Was "2.24.0"  # 2026-12-10 (D-362; Martin: "build the map as v1_73"): OUT_48_SITE_MAP (48_08), Paper M's site map. Additive. Was "2.23.0"  # 2026-12-09 (D-373; Martin 10:08Z, option 1: "Redraw Figure 2 as the split-sample forecast"): OUT_48_SPLIT_FREE_RUN_FIG (48_07) and OUT_48_SPLIT_FREE_RUN. Additive. Was "2.22.0"  # 2026-12-09 (D-373, Paper M v1_71 Figure 2): OUT_08_FREE_RUN_FIG (08_lcsc_06) and OUT_08_FREE_RUN_WELLS. Additive. Was "2.21.0"  # 2026-12-07 (coordinator, Martin "Option 1" and "1. Restyle 44_07; add a paper-style copy of 47_06"): OUT_50_SPLIT_FIG_B (50_56), OUT_50_SPLIT_EVERY_WELL (50_57 stem), OUT_44_HINDCAST_PAPER_FIG (44_07c), OUT_47_FREE_RUN_PAPER_FIG (47_06b). Additive. Was "2.20.0"  # 2026-12-07 (J-58, T-181): DATA_DEM_WIDE_10M_TILES, OUT_01B_LIDAR_VS_DGPS. Additive. Was "2.19.0"  # 2026-12-04 (J-16 Q4a): OUT_11B_SUMMER_BANDS_BY_GROUP. Additive. Was "2.18.0"  # 2026-12-03 (J-42): OUT_25_DISTANCE_BANDS_FIG (25_35). Additive. Was "2.17.0"  # 2026-12-03 (J-40, D-362): OUT_16_REC_PER_WELL (16_water_bal_rec_per_well.csv), OUT_51_FIG_NEAREST (51_10), OUT_48_WELLSETS (48_06), OUT_08_WELLSET_NSE, OUT_50_DECISION_FIG_WELLS (50_55), OUT_55_LAW_FIG_LC (55_19), OUT_55_ET_VS_PET_FIG_LC (55_20). Additive. Was "2.16.0"  # 2026-12-02 (J-36): DIR_56 and the Script 56 outputs. Additive. Was "2.15.0"  # 2026-11-30: OUT_25_RECHARGE_SHIFT (25_33) and OUT_25_RECHARGE_FIG (25_34). Additive. Was "2.14.0"  # 2026-11-30: OUT_55_FALL_PER_WELL (55_17) and OUT_55_FALL_FIG (55_18), Script 55 Stage L. Additive. Was "2.13.0"  # 2026-11-30: OUT_25_REF_CHECK (25_30), OUT_25_SOURCE_MODELS/_GRID/_WELLS (25_31) and OUT_25_SOURCE_FIG (25_32). Additive. Was "2.12.0"  # 2026-11-30: OUT_25_FALL_WINDOWS (25_29). Additive. Was "2.11.0"  # 2026-11-30: OUT_25_DISTANCE_BANDS_SPRING (25_17c). Additive. Was "2.10.0"  # 2026-11-30: OUT_25_FALL_* (Script 25, the 2009 fall decomposed), OUT_38_CEH21_22, OUT_40_SEA_LEVEL, OUT_40_STORM_EXCESS, OUT_09E_BASELINE, OUT_09C_BASELINE. Additive. Was "2.9.0"  # 2026-11-28: OUT_26D_TABLE (Paper 1 Table 7). Was "2.8.0"  # 2026-11-27 (D-347 (4) Note): DIR_26D and the OUT_26D_* outputs of Script 26d (spring level against summer minimum). Additive. Was "2.7.0"  # Hollingham (2026) - 2026-11-26. OUT_07_COEFF_CLUSTER_TEST (Script 07 1.10.0, D-347). Additive.
# 2.6.0  # Hollingham (2026) - 2026-11-26. OUT_10A_CTRL_STEP_2014 (Script 10a 1.28.0). Additive.
# 2.5.0  # Hollingham (2026) - 2026-11-25 (latest). DATA_TIDES_BARMOUTH and DATA_WAVES_ERA5 (Script 40
#   1.11.0). Additive.
# 2.4.0  # Hollingham (2026) - 2026-11-25 (later). DATA_KML_COAST_2009 (data/geo/coast2009.kml, the
#   20 April 2009 dune edge, Martin 2026-10-23), now an epoch of Script 40 1.10.0; OUT_40_STORM_WINTERS (40_09),
#   OUT_40_STORM_EVENTS (40_10), OUT_40_STORM_FIG (40_11) and DATA_TIDES_HOLYHEAD (data/tides/holyhead, BODC). Additive.
# 2.3.0  # Hollingham (2026) - 2026-11-25. Paper C distance bands (Martin 2026-11-25): OUT_25_DISTANCE_BANDS
#   (25_17), OUT_25_DISTANCE_BAND_WELLS (25_17b), OUT_25_DISTANCE_BAND_SERIES (25_18), OUT_25_DISTANCE_BAND_FIG (25_19), OUT_25_SPLIT_2011 (25_20),
#   OUT_25_STEP_VS_TREND (25_21), OUT_25_DRAINAGE_CHANGE (25_22), OUT_40_TRANSECT_MAP (40_08) and DATA_KML_CLAY
#   (data/geo/clay.kml, the mapped clay exposure). Additive.
# 2.2.0  # Hollingham (2026) - 2026-11-24. OUT_10_SEASONAL_TABLE, OUT_10_ROBUSTNESS_TABLE (run_10 1.3.0),
#   OUT_09C_SUMMER_BACI_TABLE (09c 1.10.0), OUT_55_LATERAL_INFLOW (55 1.5.0). Additive.
# 2.1.0  # Hollingham (2026) - 2026-11-24 (T-215). OUT_55_SAMEBASIS. Additive.
# "2.0.0"  # Hollingham (2026) - 2026-11-24 (J-15, T-208). Script 50 split into the suite 50a-50e:
#   DIR_50A..DIR_50E and OUT_50A..E_REPORT_NUMBERS; every OUT_50_* constant keeps its name and file and moves to
#   its step's folder; DIR_50 and OUT_50_REPORT_NUMBERS retire (major: two names removed).
# 1.90.0  # Hollingham (2026) - 2026-11-23 (J-25). OUT_50_DECISION_FIG (50_54_decision_tree.png, Paper M Figure 7).
# 1.89.0  # Hollingham (2026) - 2026-11-23 (J-33). OUT_25_FIT_DIAGNOSTIC_A (25_05a_gradient_fits.jpg).
# 1.88.0  # Hollingham (2026) - 2026-11-13 (D-333, J-9 phase 2b). OUT_09D_REPORT_NUMBERS (Script 09d
#   3.13.0): the count of withdrawn scenario rows. Additive.
# 1.87.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2a). OUT_39_THREE_FORMS (Script 39 1.7.0):
#   the three forms per CCW well against 1989-96, dry months scored. Additive.
# 1.86.0  # Hollingham (2026) - 2026-11-05. OUT_55_SHARE_FIG for Script 55 1.1.0:
#   the §7.1 drainage share per cluster with the Stage I Sy bracket, asked for by Martin after reading 55_02. Additive.
# 1.85.0  # Hollingham (2026) - 2026-11-05. Script 55 1.0.0 (the water-balance residual analysis):
#   DIR_55 and its outputs; and OUT_18_WELL_SY_BY_WINDOW for Script 18 1.19.0's windowed mode (D8). Additive.
# 1.84.0  # Hollingham (2026) - 2026-11-03. D-296 retirement pass: removed OUT_14B_PER_WELL_TRENDS, OUT_14B_CROSSING_COUNTS, OUT_14B_PER_WELL_FIG, OUT_14B_REPORT_NUMBERS
#   (Script 14b 2.0.0); OUT_14_PER_WELL_EXTREMES, OUT_14_PER_WELL_BAND_COUNTS, OUT_14_PER_WELL_BANDS_FIG, OUT_14_WINTER_EXCEED (Script 14 1.14.0);
#   OUT_26_CURRELI_MIN_WELL_BANDS, OUT_26_MSL9_COMMUNITY, OUT_26_MSL9_TRAJECTORY, OUT_26_MSL5_HANDBOOK_COUNTS (Script 26 1.32.0). No live writer or reader.
# 1.83.0  # Hollingham (2026) - 2026-11-03. Script 26 1.31.0 (D-297): OUT_26_TABLE_S7_3_CSV/MD.
# 1.82.0  # Hollingham (2026) - 2026-11-02. Script 26 1.30.0 (D-297): OUT_26_CURRELI_MIN_QUADRAT_BANDS.
# 1.81.0  # Hollingham (2026) - 2026-11-02. Script 34 0.8.0 (D-296): OUT_34_MATRIX_MSL9.
#   Script 11b 1.23.0 (D-296): OUT_11B_FLOOD_FREQ_PER_WELL.
# 1.80.0  # Hollingham (2026) - 2026-11-01. Script 14 1.12.0 (D-294): OUT_14_PER_WELL_EXTREMES,
#   OUT_14_PER_WELL_BAND_COUNTS, OUT_14_PER_WELL_BANDS_FIG; Script 14b 2.0.0: OUT_14B_PER_WELL_TRENDS, OUT_14B_CROSSING_COUNTS,
#   OUT_14B_PER_WELL_FIG, OUT_14B_REPORT_NUMBERS; Script 26 1.29.0: OUT_26_CURRELI_MIN_WELL_BANDS.
# 1.79.0  # Hollingham (2026) - 2026-11-01. Script 50 1.22.0 (E19, T-133, D-292): OUT_50_CCW_FILM_MAP, OUT_50_CCW_FILM_MAP_YEARS.
# 1.78.0  # Hollingham (2026) - 2026-10-30. Script 26 1.27.0 (T-131, D-291): OUT_26_MSL9_PER_WELL, OUT_26_MSL9_PER_CLUSTER,
#   OUT_26_MSL9_COMMUNITY, OUT_26_MSL9_TRAJECTORY.
# 1.77.0  # Hollingham (2026) - 2026-10-29. Script 03 1.29.0 (T-129, D-289): OUT_03_WARREN. Script 47 1.10.0: OUT_47_REPORT_NUMBERS.
#   Script 50 1.21.0 (T-130, D-290): OUT_50_CCW_QMAP.
# 1.76.0  # Hollingham (2026) - 2026-10-28. Script 50 1.20.0 (E17, D-287): OUT_50_CLUSTER_BASE_TESTS, OUT_50_CLUSTER_BASE_SUMMARY, OUT_03_WELL_OPTIMAL_DATUMS.
# 1.75.0  # Hollingham (2026) - 2026-10-28. Script 50 1.19.0 (E16, D-286): OUT_50_ELEV_DATUM_TESTS, OUT_50_ELEV_DATUM_SUMMARY.
# 1.74.0  # Hollingham (2026) - 2026-10-27. Script 50 1.17.0 (E12b, D-282): OUT_50_PLACEMENT. Script 03 1.28.0
#   (D-281): OUT_03_DRY_FILL.
# 1.73.0  # Hollingham (2026) - 2026-10-25. Scripts 53 1.0.0 (E14) and 54 1.0.0 (E15): DIR_53, DIR_54 and their outputs.
#   Additive only.
# 1.72.0  # Hollingham (2026) - 2026-10-24. Script 51 1.0.0 (D-275): DIR_51 and its outputs;
#   DATA_CCW_SIMILARITY_MARTIN. Additive.
# 1.71.0  # Hollingham (2026) - 2026-10-24. Script 50 1.14.0 (E13b, D-274): OUT_50_E13B_CMP,
#   OUT_50_E13B_FIG, OUT_50_E13B_RESID, OUT_50_E13B_INPUTS. Additive.
# 1.70.0  # Hollingham (2026) - 2026-10-23. Script 50 1.13.0 (E13, D-273): MIDAS_WEATHER_DIR,
#   OUT_50_PET_ALT, OUT_50_E13_PET, OUT_50_E13_BREAK, OUT_50_E13_WEATHER, OUT_50_E13_FIG. Additive.
# 1.69.0  # Hollingham (2026) - 2026-10-17. Script 09f 1.11.0 (T-125): OUT_09F_REPORT.
# 1.68.0  # Hollingham (2026) - 2026-10-16. Script 50 1.12.0 (E12, D-268): OUT_50_BASIS.
# 1.67.0  # Hollingham (2026) - 2026-10-15. Script 41 2.16.0 (D-263): OUT_41_WELL_CANOPY,
#   OUT_41_WELL_CANOPY_TEST, OUT_41_WELL_CANOPY_FIG.
# 1.66.0  # Hollingham (2026) - 2026-10-14. E11 (Script 50 1.10.0, D-261): RANWELL_EPOCH_CANDIDATES,
#   OUT_50_RANWELL_NEED, OUT_50_RANWELL_EPOCH.
# 1.65.0  # Hollingham (2026) - 2026-10-14. E10 (Script 50 1.9.0, D-260): OUT_50_FOREST_FORCING.
# 1.64.0  # Hollingham (2026) - 2026-10-13 (Script 47 1.9.0). out_47_lang(): the per-language name of a
#   Script 47 output (47_03_hindcast_presentation_cy.mp4 ...); English keeps the plain names. Additive.
# 1.63.0  # Hollingham (2026) - 2026-10-10 (T-121, D-255). OUT_50_PRECANOPY (E8g). Additive.
# 1.62.1  # Hollingham (2026) - 2026-10-08 (D-244). Comment only: OUT_18_CLUSTER_HALFLIFE_SUMMARY
#   names Paper 1 Table 6 (was 7; the benchmark table moved to Paper M). No path changes.
# 1.62.0  # Hollingham (2026) - 2026-10-06 (spec NRG_spec_handbook_levels_2026-10-06, D-242).
#   OUT_26_MSL5_HANDBOOK_COUNTS (Script 26) and OUT_11B_THRESHOLD_SOURCE_SENS (Script 11b). Additive.
# 1.61.0  # Hollingham (2026) - 2026-10-04 (T-97, D-239). OUT_10E_SHIELDING.
# 1.60.0  # Hollingham (2026) - 2026-10-03 (T-99). OUT_03_DATUM_AOD. Additive.
# 1.59.0  # Hollingham (2026) - 2026-10-03 (D-236). DATA_SHORE_CLEARANCE_2015, OUT_50_CLEARANCE_STEP,
#   OUT_50_CLEARANCE_FIG. Additive.
# 1.58.0  # Hollingham (2026) - 2026-10-02 (D-235). OUT_50_FELLING_DIST, OUT_50_NW9_TIMING, OUT_50_FELLING_FIG.
#   Additive.
# 1.57.0  # Hollingham (2026) - 2026-10-02 (D-234). MIDAS_RAIN_DIR, OUT_50_RAIN_EVENTS, OUT_50_EVENT_STRESS,
#   OUT_50_RAIN_EVENTS_FIG. Additive.
# 1.56.0  # Hollingham (2026) - 2026-10-02 (D-232). OUT_50_CHANGE, OUT_50_SURFACE, OUT_50_CHANGE_SURFACE_FIG.
#   Additive.
# 1.55.0  # Hollingham (2026) - 2026-10-02 (D-231). OUT_50_TWO_STORE*. Additive.
# 1.54.0  # Hollingham (2026) - 2026-10-02 (D-229). OUT_50_RANWELL_DATUM. Additive.
# 1.53.0  # Hollingham (2026) - 2026-10-01 (D-225). OUT_50_*_DATUM. Additive.
# 1.52.0  # Hollingham (2026) - 2026-10-01 (D-224). The Model A projection outputs of Scripts 19 and 26b
#   (OUT_19_SCENARIO_*_MODEL_A, OUT_26B_PROJECTION_TABLE*_MODEL_A). Additive.
# 1.51.0  # Hollingham (2026) - 2026-10-01 (D-222). DIR_50 and the Script 50 outputs. Additive.
# 1.50.0  # Hollingham (2026) - 2026-10-01 (D-217). OUT_48_MODEL_AB. Additive.
# 1.49.0  # Hollingham (2026) - 2026-09-30. 1.49.0: OUT_03_DATUM_ZERO, the cluster-centroid
#   Model A fit at config.DATUM_RAW_DEPTH_M (raw depth, no drainage base), Script 03 1.22.0.
# 1.48.0: DATA_CLEARFELL, the 2017 clearfell
#   polygon reprojected to EPSG:27700 (clearfell.geojson, from clearfell.kml as redefined by Martin on
#   2026-09-30) so Script 01 can measure each well's distance to the felled boundary with the same
#   numpy geometry as the 1998 blocks (report9 §4.12 "FE1, approximately N m outside the felled boundary").
# 1.47.0  # Hollingham (2026) - 2026-09-29. 1.47.0: T-96, the second emit batch
#   (Martin: "continue your work") - five scripts that quote counts and comparisons the report cites but
#   had no report-numbers file gain one: OUT_05_REPORT_NUMBERS, OUT_10C_REPORT (in DIR_10, so run_10's
#   consolidation sweeps it), OUT_11C_REPORT_NUMBERS, OUT_17_REPORT_NUMBERS, OUT_33_REPORT_NUMBERS. Additive.
# 1.46.0  # Hollingham (2026) - 2026-09-29. 1.46.0: the FILM COPIES of the figures
#   the hindcast film draws - OUT_45_MODEL_FIG_FILM, OUT_45_SSM_CURVES_FIG_FILM, OUT_45_SWITCHING_LEVELS_MAP_FILM
#   (Script 45 1.6.0) and OUT_00_CLIMATE_TIMESERIES_SHORT_FILM (Script 00 1.15.0): the same figure saved a second
#   time with the film's slide ground as its margin colour (Script 47 1.6.0, treatment B; the report copies are
#   untouched and stay the cited ones). Additive.
# 1.45.0  # Hollingham (2026) - 2026-09-29. 1.45.0: SENTINEL_S1_* - the outputs of
#   tools/sentinel1_wet_floor.py (T-94, the Sentinel-1 radar read; a diagnostic, no step reads them). Additive.
# 1.44.0  # Hollingham (2026) - 2026-09-29. 1.44.0: SENTINEL_FOREST_SERIES and
#   SENTINEL_FOREST_CELL_THRESHOLDS, the outputs of tools/sentinel_wet_floor.py --forest (T-78, D-210: a
#   diagnostic, not a pipeline input - Martin: "i dont think we can use the sentinel data"). Additive.
# 1.43.0  # Hollingham (2026) - 2026-09-29. 1.43.0: OUT_44_FOREST_FLOOR, OUT_44_FOREST_FIG and
#   DATA_FOREST_GROUND_PREP (Script 44 1.6.0 Q5, T-72, D-209). Additive.
# 1.42.0  # Hollingham (2026) - 2026-09-29. 1.42.0: OUT_44_SLACK_FLOOR_DATUM and
#   OUT_44_SLACK_FLOOR_FIG (Script 44 1.4.0 Q4, T-71, D-208). Additive.
# 1.41.0  # Hollingham (2026) - 2026-09-28. 1.41.0: OUT_xx_REPORT_NUMBERS for the
#   fifteen scripts that gain their first report-numbers file under T-91 (spec NRG_spec_T91_emits):
#   03, 06, 11b, 14, 15, 19, 22, 23, 24, 26b, 28, 34, 36, 37, 37b. Additive.
# 1.40.0: OUT_20_CLEARFELL_REPORT_NUMBERS
#   (Script 20 1.48.0, T-84: the clearfell gain map's well count and range);
#   OUT_19_SCENARIO_PERWELL (Script 19 2.25.0, T-84: each well's scenario response). Additive.
# 1.39.0: DIR_49/OUT_49_* renamed DIR_01B/OUT_01B_*
#   (Script 49 -> 01b_water_table, outputs/01b_water_table/, files 01b_*). 1.38.0: DIR_49 and OUT_49_*: Script 49,
#   the water table by KED and flow arrows (spec NRG_spec_slack_flow_C); DATA_TIDAL_LEVELS.
#   Additive.
# 1.37.0  # Hollingham (2026) - 2026-09-27. DATA_STUDY_AREA_GEOJSON: the
#   DEM-derived study area written by tools/make_study_area.py (D-203; additive, no
#   script reads it yet); DATA_SITE_OUTLINE: site_boundary.kml as one polygon,
#   written by tools/make_site_outline.py and served by map_utils.load_site_outline() (D-204).
# 1.36.0  # Hollingham (2026) - 2026-09-26. OUT_39_REPORT_NUMBERS: Script
#   39 1.4.0 writes the 1989-96 hindcast statistics the documents quote (T-84).
# 1.35.0  # Hollingham (2026) - 2026-09-26. OUT_20_SCRAPE_REPORT_NUMBERS:
#   Script 20 1.45.0 writes the scrape field's inferred cut depth, edge response and
#   reach to their own report-numbers file (T-84, spec NRG_spec_script20_emits_T84).
# 1.34.0  # Hollingham (2026) - 2026-09-25. Script 47 1.2.0 (spec
#   NRG_spec_script47_v1_2_2026-09-25): SENTINEL_THUMBS_DIR / SENTINEL_THUMBS_MANIFEST
#   (true-colour and near-infrared crops from tools/sentinel_thumbs.py),
#   OUT_45_MODEL_AXES / OUT_45_SSM_CURVES_AXES (the axes geometry of Figures 45_01 /
#   45_02, for the film's callouts), OUT_47_FREE_RUN_FIG (the film's slide 1 chart) and
#   OUT_00_CLIMATE_TIMESERIES_SHORT (Script 00's well-window climate figure). Additive.
# 1.33.0  # Hollingham (2026) - 2026-09-25. FIGURE_MAP (tools/figure_map.csv): Script 47
#   reads the report figure numbers of the three wet-area figures it shows from it.
# 1.32.0   # Hollingham (2026) - 2026-09-24. OUT_29_HEADLINE (29_headline_models.csv) and OUT_35_REPORT_NUMBERS (35_report_numbers.csv:
#   the Script 35 SSM calibration, which the report quotes; it had been written to the
#   results text file only).
# 1.31.0  # Hollingham (2026) - 2026-09-24. OUT_03_PER_WELL_RECESSION (03_19,
#   D-192: the per-well recession constants on the full record) and OUT_21_REPORT_NUMBERS
#   (the scenario head shifts and water-equivalents Conclusion 7 quotes). Additive.
# 1.30.0  # Hollingham (2026) - 2026-09-24. DIR_48 and the Script 48 outputs
#   (the Pastas cross-check: OUT_48_PER_WELL, OUT_48_AGREEMENT, OUT_48_SYNTHETIC, OUT_48_FIG,
#   OUT_48_REPORT_NUMBERS). Additive.
# 1.29.0  # Hollingham (2026) - 2026-09-23. OUT_03_DATUM_INVARIANCE (03_18, T-74),
#   OUT_07_CLUSTERS_VS_COVARIATES (07_05, T-73), OUT_45_SWITCHING_LEVELS_MAP and
#   OUT_45_PHASE_HYSTERESIS (45_03 / 45_04, T-77). Additive.
# 1.28.0  # Hollingham (2026) - 2026-09-22. OUT_20_HEAD_VS_DEM, OUT_20_HEAD_DEM_REPORT_NUMBERS,
#   OUT_20_HEAD_VS_DEM_FIG (Script 20 head-versus-DEM comparison, T-66). Additive.
# 1.27.0  # Hollingham (2026) - 2026-09-22. OUT_26_MSL5_MIN5_PER_CLUSTER (Script 26 Pass 3d, T-64). Additive.
# 1.26.0  # Hollingham (2026) - 2026-09-22. OUT_32_CLUSTER_SUMMARY, OUT_33_CLUSTER_SUMMARY:
#   the cluster means report9 §4.12 quotes, emitted (Phase B of D-189). Additive.
# 1.25.0  # Hollingham (2026) - 2026-09-21. OUT_26_CURRELI_MIN_PER_WELL /
#   _PER_CLUSTER / _THRESHOLD_SUMMARY (Script 26, D-190); OUT_26_MSL5_THRESHOLD_SUMMARY
#   retired with the file it named (26_msl_5yr_cluster_threshold_summary.csv).
# 1.24.0 - 2026-09-21. OUT_26_TABLE_S7_2_CSV/MD (Script 26, Table S7.2). Additive.
# 1.23.0 - 2026-09-21. OUT_26_VW_REPRODUCTION (Script 26 Pass 7b). Additive.
# 1.22.0 - 2026-09-21. OUT_16_REPORT_NUMBERS (Script 16): the
#   water-balance closure the front matter and report11/12 quote ("within 1.8%"). Additive.
# 1.21.0 - 2026-09-21. OUT_01_REPORT_NUMBERS (Script 01, E34).
# 1.20.0 - 2026-09-20. DATA_KML_STUDY_AREA (Script 12, E27).
# 1.19.0 - 2026-09-20. OUT_45_REPORT_NUMBERS: Script 45
#   emits the wet-area analysis's report numbers (study area, fit and out-of-sample
#   statistics) that the abstract and §4.8.5 quote (E16). Additive.
#
# v1.18.0  # Hollingham (2026) - 2026-09-20. OUT_00_PET_MONTHLY_TRENDS
#   (00_06): Script 00 emits the per-calendar-month PET trend over two windows,
#   the numbers the abstract and report10 §5.6 quote for May-July. Additive.
#
# v1.17.0  # Hollingham (2026) - 2026-09-09. OUT_25_DELTA0_LOO / _FIG (25_16):
#                        Script 25 leave-one-out leverage of delta_0 (D-046). Additive only.
# v1.16.2  # Hollingham (2026) - 2026-09-08. DIR_43 / DIR_44 no longer mkdir on
#                        import - the side effect v1.11.0 removed had come back with
#                        Scripts 43 and 44; both create their directory in their body.
#                        import_audit --static clean; closes task T-18.
# v1.16.1  # Hollingham (2026) - 2026-09-08. OUT_44_HINDCAST_REPORT_FIG (44_07b).
#
# v1.16.0  # Hollingham (2026) - 2026-09-08. W95/D-140 and D-145:
#   Script 43 v2 inputs (DATA_RANWELL_SITES_MARTIN, DATA_RANWELL_SITES_GEOREF_PX,
#   DATA_KML_RANWELL_FEATURES, DATA_KML_RANWELL_RIDGE) and outputs (OUT_43_FLOORS,
#   OUT_43_FLOOR_STATS, OUT_43_WELL_BASINS); Script 44 raw inputs (RANWELL_LEVELS, RANWELL_RANGES,
#   RANWELL_PARC_MAWR_RAIN) and the DIR_44 block. Additive only.
#
# v1.15.0  # Hollingham (2026) - 2026-09-07. W96/D-141: figure
#   paths OUT_41_TRAJECTORY_FIG (41_05) and OUT_10A_ERA_FIG (10a_14).
#
# v1.14.0  # Hollingham (2026) - 2026-09-06. W96/D-141:
#                        canopy-confound inputs and outputs. Inputs
#                        DATA_FELLING_1998_1/2/3 and DATA_BROADLEAF_RESTOCK
#                        (committed EPSG:27700 GeoJSON, produced by
#                        tools/reproject_kml_to_osgb_geojson.py); outputs
#                        OUT_10A_REPLANT_PROXIMITY / OUT_10A_CONTROL_SUBSET /
#                        OUT_10A_ERA_SPLIT. Additive only.
# v1.13.0  # Hollingham (2026) — 2026-09-03.
#                        OUT_38_REPORT_NUMBERS, so Script 38's transect
#                        trend can be gated instead of living in prose.
#                        Additive only.
# v1.11.0 Hollingham (2026) — 2026-09-03. IMPORTING paths NO
#                        LONGER WRITES TO DISK. DIR_36/37/37B/38/39/40/41 each
#                        called .mkdir() at module level, so merely importing
#                        this module — which every module does — created seven
#                        directories under outputs/. Removed; each script
#                        creates its own output directory in its body, which is
#                        what Scripts 30, 32, 34, 35 and five of these seven
#                        already did. The NAMES stay here, which is the rule;
#                        only the side effect goes. import_audit --static and
#                        task_register T-18.
# v1.10.0  # Hollingham (2026) — 2026-09-02. OUT_25_COVARIATE_SPEC_RANGE
#                        added for Script 25's climate-covariate specification
#                        range (W136). Additive only.
# v1.9.0  # Hollingham (2026) — 2026-08-31. OUT_09_STEP_TREND
#   and OUT_09_DETECTABILITY: Script 09a's monthly step/trend fits and the
#   detectability floor they are read against. See D-103.
#
# v1.8.0  # Hollingham (2026) — 2026-08-30. Script 12 becomes a
#   numeric emitter: OUT_12_BREAK_IN_SLOPE, OUT_12_BREAK_FIG and
#   OUT_12_REPORT_NUMBERS for the northern break in slope. See D-099.
#
# v1.7.0  # Hollingham (2026) — 2026-08-30. Storm-pair inputs and
#   outputs for Script 40: DATA_KML_COAST_2019_09_11 / DATA_KML_COAST_2020_03_31
#   (renamed from brendan*.kml), OUT_40_STORM_PAIR and OUT_40_REPORT_NUMBERS.
#   See D-098.
#
# v1.6.9  # Hollingham (2026) — 2026-08-27. OUT_10C_CORRELATION_TABLE
#     and OUT_10C_CLUSTER_SUMMARY replace the INT_ pair and move into DIR_10C.
#     Path change only; both files keep their names.
# v1.6.8  # Hollingham (2026) — 2026-08-21. Adds CANOPY_HISTORY,
#     the per-well 1989 canopy state and felling year read by Script 39.
#     Additive only.
# v1.6.7 (2026-08-21): Adds CCW_DEPTHS and
#     CCW_CODE_MAP (raw inputs for the standalone 1989-96 hindcast) and the
#     DIR_39 output block. Additive only; no existing path changes.
# v1.6.6 (2026-08-21): Adds
#     OUT_25_CORRECTION_DIAGNOSTIC and its spring companion (25_14), carrying
#     the three quantities that decide whether the fitted coastal gradient can
#     be applied to individual wells as a correction. Additive only; no
#     existing path changes.
# v1.6.5 (2026-08-21): Adds
#     OUT_10A_CONTROL_WELL_SPREAD (10a_09) and OUT_25_BACI_TIER_SPREAD (25_04b),
#     the per-control-well spread emitted beside every BACI control-tier
#     estimate and its carry-through to the coastal-gradient corroboration.
#     Additive only; no existing path changes.
# v1.6.4 (2026-08-20): Adds
#     OUT_25_ROLLING_WINDOW / _FIG for Script 25's fixed-length rolling-window
#     sweep (25_13), which slides a window of constant length along the record
#     beside the moving-start sweep already in 25_12.
# v1.6.3 (2026-08-20): Adds
#     OUT_20_SCRAPE_DRAWDOWN_PERWELL.
# v1.6.2 (2026-08-20): Adds
#     OUT_25_WINDOW_SWEEP / _FIG for Script 25's fit-window sensitivity sweep.
# v1.6.1 (2026-08-20): Adds
#     DATA_FOREST_BOUNDARY (data/geo/forest_boundary.geojson), the plantation
#     outline in EPSG:27700, from which Script 01 derives the in_forest
#     land-cover flag.
# v1.6.0 (2026-08-19): Adds the Script 25
#   cluster-attribution rebuild outputs: OUT_25_RECORD_LENGTH_COMPOSITION
#   (+ _SPRING) for the per-cluster record-length composition diagnostic, and
#   OUT_25_MATCHED_WINDOW_SENS for the reported-only matched-window
#   sensitivity. Additive only; no existing path changes.
#
# v1.5.1  # Hollingham (2026) — 2026-08-19. Reads the per-well
#   WTF Sy table from OUT_18_WELL_SY_TABLE; INT_WTF_WELL_SY is retired
#   (D-038). Pure path/symbol change, values identical.
#
# v1.5.0  # Hollingham (2026) -- 2026-08-18. OUT_00_PET_WARMING
#   added: Script 00 emits the PET response to warming (00_05).
#
# v1.4.0  # Hollingham (2026) — 2026-08-18. Adds
#   OUT_03_CENTROID_WINDOW_SENS and OUT_03_PER_WELL_WINDOW_SENS. Script 03 wrote
#   both by inline path, which was fine while it was the only party; Script 19
#   now reads them for the viewer's basis toggle, and a path spelled in two
#   places is the drift this module exists to prevent (D-034).
#
# v1.3.0  # Hollingham (2026) — 2026-08-16. Adds
#   OUT_02_MONTH_STABILITY and OUT_02_MONTH_STABILITY_FIG for the month-wise
#   partition-stability diagnostic (D-030).
#
# v1.2.0  # Hollingham (2026) — 2026-08-16
# Module versioning introduced 2026-08-13 (pre-1.1.0 history is tracked via
# the CHANGELOG_delta files and consuming-script versions). Bump this on ANY
# edit to this module, as for pipeline scripts.
# v1.2.0 (2026-08-16): OUT_30_C4_CENTROID_SENS added for the Script 30 v2.2.0
#   C4 centroid exclusion sensitivity. Reported-only: the canonical C4
#   coefficients remain OUT_03_MECHANISTIC_TABLE's nine-member fit. Script 03's
#   companion output (03_13_centroid_composition_sensitivity.csv) is written to
#   an inline DIR_03 path, matching that script's convention for its secondary
#   diagnostics — deliberately not given a constant here.
# v1.1.0 (2026-08-13): __version__ introduced; Script 03 datum-regime
#   constants added (OUT_03_PARTITION_VS_DATUM, OUT_03_DATUM_REGIME_FIG);
#   stale Script 30 section comment corrected (the constants belong to the
#   identifiability diagnostic; the constrained-fit script it named was
#   retired in Script 30 v2.1.0 — its archived outputs remain in
#   outputs/30_c4_constrained_fit/ as the reported-only triangulation source).

import os
from pathlib import Path

# ==========================================
# ROOT DIRECTORIES
# ==========================================
_UTILS_DIR = Path(__file__).parent
SRC_DIR = _UTILS_DIR.parent
ROOT_DIR = SRC_DIR.parent

DATA_DIR = ROOT_DIR / "data"
# NRG_OUT_DIR (2.54.0): Script 48k runs the main tests on another rain in a working copy of outputs/, which this names.
# Unset in every ordinary run, so nothing else reads or writes anywhere but outputs/.
OUT_DIR = Path(os.environ["NRG_OUT_DIR"]) if os.environ.get("NRG_OUT_DIR") else ROOT_DIR / "outputs"

# Geographic inputs (DEM, KML/KMZ overlays, scrape footprints) live in a
# dedicated subfolder so the data/ root holds only the model-input and
# metadata tables. Route every geo path through data_geo() — no hardcoded
# geo filenames anywhere outside this module.
DATA_GEO_DIR = DATA_DIR / "geo"


def data_geo(name: str) -> Path:
    """Resolve a geographic input filename to its path under data/geo/."""
    return DATA_GEO_DIR / name

# ==========================================
# PIPELINE MANIFEST — outputs/ root
# ==========================================
# Machine-readable step/phase count and per-step tier/exec tags, emitted by
# run_analysis.py on every full/resumed run (or standalone via its
# --manifest-only flag). Documents and tooling cite this committed artefact
# rather than a typed step/phase total, which drifts every time a script is
# added or reclassified.
OUT_PIPELINE_MANIFEST = OUT_DIR / "pipeline_manifest.json"


def pipeline_manifest() -> Path:
    """Path to the committed step-count manifest emitted by run_analysis.py."""
    return OUT_PIPELINE_MANIFEST

# ==========================================
# PER-SCRIPT OUTPUT SUBDIRECTORIES
# ==========================================
DIR_00 = OUT_DIR / "00_climate_summary"
DIR_01 = OUT_DIR / "01_data_prep"
DIR_02 = OUT_DIR / "02_clustering"
DIR_03 = OUT_DIR / "03_state_space_model"
DIR_04 = OUT_DIR / "04_cluster_visualisations"
DIR_05 = OUT_DIR / "05_pearson_affinity"
DIR_06 = OUT_DIR / "06_pearson_extended"
DIR_07 = OUT_DIR / "07_spatial_coefficients"
DIR_08 = OUT_DIR / "08_model_benchmarking"
DIR_09 = OUT_DIR / "09_scraping_intervention"
DIR_10 = OUT_DIR / "10_clearfell_baci"
DIR_10C = OUT_DIR / "10c_forest_zone_analysis"
DIR_11 = OUT_DIR / "11_forecasting_thresholds"
DIR_11B = OUT_DIR / "11b_spatial_thresholds"
DIR_12 = OUT_DIR / "12_figure_site_overview"
DIR_13 = OUT_DIR / "13_figure_experimental_design"
DIR_14 = OUT_DIR / "14_climate_projections"
DIR_15 = OUT_DIR / "15_depth_dependent_pet"
DIR_16 = OUT_DIR / "16_water_balance"
DIR_17 = OUT_DIR / "17_wtf_specific_yield"
DIR_18 = OUT_DIR / "18_wtf_spatial"
DIR_19 = OUT_DIR / "19_spatial_groundwater"
DIR_20 = OUT_DIR / "20_spatial_figures"
DIR_21 = OUT_DIR / "21_forestry_scenarios"
DIR_22 = OUT_DIR / "22_residual_lag_analysis"
DIR_23 = OUT_DIR / "23_ridge_recharge_lag_test"
DIR_24 = OUT_DIR / "24_residual_seasonality"
DIR_25 = OUT_DIR / "25_coastal_gradient"
DIR_26 = OUT_DIR / "26_van_willegen_msl"
DIR_26B = OUT_DIR / "26b_van_willegen_msl_projections"
DIR_26C = OUT_DIR / "26c_msl5_report_figures"
DIR_30 = OUT_DIR / "30_c4_drainage_identifiability"
DIR_27 = OUT_DIR / "27_greyscale_figures"
DIR_28 = OUT_DIR / "28_c3_detrend"
DIR_29 = OUT_DIR / "29_within_c3_variance"

ALL_DIRS = [
    OUT_DIR,
    DIR_00, DIR_01,
    DIR_02, DIR_03, DIR_04, DIR_05, DIR_06, DIR_07,
    DIR_08, DIR_09, DIR_10, DIR_10C, DIR_11, DIR_11B, DIR_12, DIR_13, DIR_14,
    DIR_15, DIR_16, DIR_17, DIR_18, DIR_19, DIR_20, DIR_21, DIR_22, DIR_23, DIR_24,
    DIR_25, DIR_26, DIR_26B, DIR_26C, DIR_27, DIR_28, DIR_29,
]


def make_all_dirs():
    """Create all output directories if they do not already exist."""
    for d in ALL_DIRS:
        d.mkdir(parents=True, exist_ok=True)


# ==========================================
# DATA INPUTS
# ==========================================
DATA_WELLS_RAW      = DATA_DIR / "Newborough_Cleaned_For_Model.csv"
# Consolidated well metadata (locations, both ground-elev sources, upstand,
# pipe-top, distance-to-coast, aliases) — one table, coords stored once.
DATA_WELL_METADATA  = DATA_DIR / "well_metadata.csv"
DATA_LOCATIONS_RAW  = DATA_WELL_METADATA
DATA_CLIMATE_RAW    = DATA_DIR / "RAF_Valley_Climate.csv"
# Documented external input (Script 26 v1.3.3), gitignored — NOT redistributed.
# Ellenberg-F dune-slack ecohydrology dataset, van Willegen et al. (2024),
# Mendeley Data V1, doi:10.17632/p4xvb6xxp9.1. Obtain and place at this path;
# Script 26's EbF cross-validation Pass runs if present and skips cleanly if not.
DATA_ELLENBERG_EXT  = DATA_DIR / "Ecohydrology_dataset.xlsx"
# D-382 (2026-12-20): per-sample UKCP18 b8110 seasonal factors (P, and PET by method), derived from CEDA land-prob
# Wales RCP8.5 joint samples. Script 50b. Public from 2026-12-23 (D-383 (5), Open Government Licence v3.0; README,
# CEDA URLs and SHA-256 sums beside it; derivation scripts in tools/ukcp18/). Was ROOT_DIR / "working" / "data" /
# "ukcp18" / "derived" / "ukcp18_b8110_sample_factors.csv" (private) until then.
UKCP18_SAMPLE_FACTORS = DATA_DIR / "ukcp18" / "ukcp18_b8110_sample_factors.csv"

# Geographic inputs — all resolved via data_geo() (files live in data/geo/).
DATA_DEM               = data_geo("newborough_dem.tif")
DATA_DEM_WIDE_10M      = data_geo("lidar_wg_2020_22_10m.tif")   # 2026-11-29: Welsh LiDAR 2020-22 at 10 m, wider than DATA_DEM (tools/build_wide_dem.py; private)
DATA_DEM_WIDE_10M_TILES = data_geo("lidar_wg_2020_22_tiles.csv")  # 2026-12-07: each 1 km tile's survey date (tools/build_wide_dem.py; Script 01b 1.8.0 reads it)
DATA_KML_FEATURES      = data_geo("Features.kml")
DATA_LAKE_OUTLET       = data_geo("lake_outlet.geojson")   # 2.50.0: tools/make_lake_outlet.py, cut from streams.kml
DATA_LOCATOR_COAST     = data_geo("locator_coast.geojson")   # 2.50.0: Natural Earth 1:10m coastline (public domain), clipped to Wales; the site map's locator
DATA_KML_STUDY_AREA    = data_geo("hydrological study area.kml")   # Martin, 2026-09-20: the study-area polygon (E27)
DATA_STUDY_AREA_GEOJSON = data_geo("study_area.geojson")          # D-203: the DEM-derived study area (tools/make_study_area.py)
DATA_SITE_OUTLINE      = data_geo("site_outline.geojson")        # D-204: site_boundary.kml as one polygon (tools/make_site_outline.py)
DATA_TIDAL_LEVELS      = data_geo("tidal_levels_caernarfon_bar.csv")  # Admiralty NP201B-26, Caernarfon Bar (CD = ODN - 2.72 m)
DATA_RANWELL_CONTROL   = data_geo("ranwell_1959_control.csv")   # W95 (D-081 derived)
DATA_RANWELL_SITES_PX  = data_geo("ranwell_1959_sites_px.csv")  # W95 (D-081 derived)
DATA_RANWELL_SITES_MARTIN    = data_geo("ranwell_1959_sites_martin.csv")     # Script 43 v2 Route M (hand placement)
DATA_RANWELL_SITES_GEOREF_PX = data_geo("ranwell_1959_sites_georef_px.csv")  # numeral positions on the georeferenced sketch
DATA_KML_RANWELL_FEATURES    = data_geo("ranwell_features.kml")               # Martin's traced slack outlines (overlay only)
DATA_KML_RANWELL_RIDGE       = data_geo("ranwell_ridge.kml")                  # Martin's traced ridge (overlay only)
DATA_KML_STREAMS       = data_geo("streams.kml")
DATA_KML_CLEARFELL     = data_geo("clearfell.kml")
DATA_KML_FLOOD_2021    = data_geo("flood_extent_2021-03-24_vetted.kml")   # wet slack floor on the 24 March 2021 image, vetted by Martin (D-169)
DATA_KML_WARREN        = data_geo("warren.kml")
DATA_KML_CLAY          = data_geo("clay.kml")      # Martin: the mapped clay exposure (one LineString), 2026-11-25
DATA_KML_SITE_BOUNDARY = data_geo("site_boundary.kml")
# OSM-derived Caernarfon Bay + Menai Strait High Water Mark coastline,
# EPSG:27700, used as the fixed-head boundary for scrape drawdown
# method-of-images correction in Script 20.  Generated 2026-06-30 from
# OpenStreetMap via Overpass API (ODbL licence); Malltraeth estuary excluded.
DATA_COASTLINE_HWM     = data_geo("coastline_hwm.geojson")
# West-facing Caernarfon Bay MHW only (the eroding shoreline), clipped from
# coastline_hwm.geojson at the Abermenai southern tip so the non-eroding Menai
# Strait coast is excluded. This is the coastline used for the well-to-coast
# perpendicular distance (dist_coast_m); Script 01 recomputes and validates
# dist_coast_m against this geometry. EPSG:27700.
DATA_COASTLINE_ERODING = data_geo("coastline_eroding_hwm.geojson")
# Corsican pine plantation boundary, reprojected from the Features.kml
# "Forest" placemark to EPSG:27700 once and committed, so the land-cover
# flag costs the pipeline no CRS dependency — the same pattern as the
# eroding-shoreline polyline above. Script 01 derives in_forest from it.
DATA_FOREST_BOUNDARY   = data_geo("forest_boundary.geojson")
# Broadleaf restock block boundary — geometry also embedded in Features.kml
# for automatic rendering via add_kml_features(); this entry retained for
# any script that loads the boundary explicitly.
KML_BROADLEAF        = data_geo("broadleaf_restock.kml")
# Canopy-confound geometry (W96 / D-141). The three 1998 forest felling
# compartments around the 2017 clearfell and the 1993/1995 broadleaf restock
# block, reprojected WGS84 -> EPSG:27700 once and committed as GeoJSON (the
# same dependency-free pattern as forest_boundary.geojson), so Script 01 can
# flag well/replant proximity with pure numpy and no CRS dependency. Produced
# from the committed KMLs by tools/reproject_kml_to_osgb_geojson.py.
DATA_FELLING_1998_1    = data_geo("felling_1998_1.geojson")
DATA_FELLING_1998_2    = data_geo("felling_1998_2.geojson")
DATA_FELLING_1998_3    = data_geo("felling_1998_3.geojson")
DATA_SHORE_CLEARANCE_2015 = data_geo("forest shore clearance April 2015.kml")   # Martin, 2026-10-03; the name is not a date: cleared between May 2012 and March 2017 (aerial imagery; Martin 2026-11-25)
DATA_BROADLEAF_RESTOCK = data_geo("broadleaf_restock.geojson")
DATA_CLEARFELL         = data_geo("clearfell.geojson")   # the 2017 clearfell (clearfell.kml -> 27700), 1.48.0
DATA_WELL_ELEVATIONS = DATA_WELL_METADATA  # consolidated; was Well_locations_height.csv

# Perpendicular distance from each dipwell to the eroding Caernarfon Bay
# shoreline (dist_coast_m), carried in well_metadata.csv. Script 01 recomputes
# this from the committed DATA_COASTLINE_ERODING geometry and validates the
# committed values against it (regenerate-and-validate; the committed
# dist_coast_m remains canonical). See data/COASTLINE_PROVENANCE.md. Read by
# Scripts 25/28/30/31.
DATA_DIST_COAST     = DATA_WELL_METADATA  # consolidated; was well_distance_to_coast.csv

# ==========================================
# INTERMEDIATE FILES — outputs/ root
# (read by downstream scripts)
# ==========================================

# Script 01
INT_LOCATIONS       = OUT_DIR / "01_locations.csv"
INT_CLIMATE         = OUT_DIR / "01_climate.csv"
INT_RAIN_RECORD     = OUT_DIR / "01_rain_record.csv"      # the rain that drives the models, its source each month, and RAF Valley beside it
INT_WELLS_CLEAN     = OUT_DIR / "01_wells_clean.csv"
# EVERY well in the cleaned monthly frame, BEFORE any record-length threshold.
# INT_WELLS_CLEAN is cut at MIN_MONTHS_THRESH (a reference-network admission
# criterion) and the reference/extended split is cut again at
# MIN_EXTENDED_MONTHS, so five DGPS-surveyed south-eastern wells with 17-18
# months of measured head (D31, D33, D34, D39, D45) appear in none of the three.
# Those thresholds are right for clustering and for the SSM (SSM_MIN_OBS = 30),
# which cannot fit a record that short. They are wrong for an analysis that
# interpolates OBSERVED levels and fits nothing: there, 18 months of surveyed
# head is ground truth wherever the long-record network is absent. Same cleaning
# and same bucketing as INT_WELLS_CLEAN; no threshold. Do NOT use this file to
# fit an SSM or to define a network. EXTENDED_NETWORK_BLACKLIST still applies —
# llyn rhos (a lake surface) and pdfs (a tidal signature) are excluded here too,
# because that exclusion is physical and not a record-length criterion.
INT_WELLS_ALL       = OUT_DIR / "01_wells_all.csv"

# ── THE FLOOD-CALIBRATION FILES: READINGS THE PIPELINE DELIBERATELY CANNOT SEE ──
# Dipwell levels and RAF Valley months collected AFTER the pipeline's raw inputs
# were frozen, held for the imagery flood work alone (W94) and read by
# tools/warren_flood_prep.py ONLY. No numbered script reads them and none may:
# they are not in `pipeline_manifest.json`, no provenance hash covers them, and
# nothing downstream is recomputed when they change.
#
# WHY THIS EXISTS, AND IT IS A REAL BOUNDARY (Martin, 2026-09-13). A flood frame
# needs the dipwell month it was taken in; the pipeline's inputs end earlier. On
# 2026-09-13 the March 2026 column was appended to
# `Newborough_Cleaned_For_Model.csv` instead, and one extra month re-fitted
# everything downstream and pushed the synthetic clearfell step from p = 0.000879
# to p = 0.0010117 — breaking a `p < 0.001` claim in report12 AND in the abstract,
# which `inequality_lint` caught. Calibrating a map must not move a published
# significance test.
#
# The barrier already exists in the other direction: `living/` is WRITTEN by the
# pipeline and consumed by an external app, and no downstream script reads it
# back. These files are the read-side of the same barrier — current data reaching
# a tool without passing through the pipeline.
DATA_FLOOD_CAL_LEVELS  = DATA_DIR / "flood_calibration_levels.csv"
DATA_FLOOD_CAL_CLIMATE = DATA_DIR / "flood_calibration_climate.csv"
# Audit of the in-pipeline dist_coast_m regeneration (Script 01): per-well
# committed vs recomputed perpendicular distance to the eroding shoreline.
INT_DIST_COAST_VALIDATION = OUT_DIR / "01_dist_coast_validation.csv"
# Per-cell provenance for INT_WELLS_CLEAN. Same shape and index as the cleaned
# wells file; each cell holds one of {"measured", "interpolated", "missing"}.
# Emitted by Script 01 alongside 01_wells_clean.csv since the Defect E fix
# (2026-05-19) so downstream consumers can filter or weight interpolated rows
# (e.g. annual_summer_minimum requires >=2 measured Jun-Sep months).
INT_WELLS_PROVENANCE = OUT_DIR / "01_wells_provenance.csv"
INT_WELLS_CLEAN_MAOD = OUT_DIR / "01_wells_clean_maod.csv"

# Raw records spreadsheet carrying the field comments (dry/flooded/not-found/
# inaccessible reasons) parsed by utils.comment_states. Added 2026-06-15.
DATA_WELL_RECORDS_ODS = DATA_DIR / "Newborough_well_records_pipeline.ods"  # slimmed 2-sheet pipeline ODS
# Per-cell observation-state grid (month x well) and the censored dry-at-depth
# observations, both emitted by Script 01 alongside the provenance file.
INT_OBSERVATION_STATES = OUT_DIR / "01_observation_states.csv"
INT_DRY_DEPTHS         = OUT_DIR / "01_dry_depths.csv"
INT_COVERAGE_FIGURE_REF = DIR_01 / "01_coverage_states_reference.png"
INT_COVERAGE_FIGURE_EXT = DIR_01 / "01_coverage_states_extended.png"
INT_COVERAGE_FIGURE    = INT_COVERAGE_FIGURE_REF  # back-compat alias (primary plate)
INT_OBS_STATE_CONFLICTS = OUT_DIR / "01_observation_state_conflicts.csv"
INT_DRY_ONE_MONTH = OUT_DIR / "01_dry_one_month.csv"   # 2.26.0 (D-378): every one-month dry spell, its test and verdict (missed / dry, capped)
INT_WELLS_REFERENCE = OUT_DIR / "01_wells_reference.csv"
INT_WELLS_EXTENDED  = OUT_DIR / "01_wells_extended.csv"
INT_WELL_ELEVATIONS = OUT_DIR / "01_well_elevations.csv"
OUT_01_REPORT_NUMBERS = DIR_01 / "01_report_numbers.csv"   # E34: the DEM-vs-DGPS elevation check (report8 §3.1.2)
INT_PIPELINE_PARAMS = DIR_01 / "pipeline_scenario_params.csv"
INT_SITE_OBSERVATIONS = DIR_01 / "pipeline_site_observations.csv"

# Script 02
INT_CLUSTER_STATS   = OUT_DIR / "02_cluster_stats.csv"

# Script 03
INT_MASTER_DATA      = OUT_DIR / "03_master_data.csv"
INT_REGIONAL_AVG     = OUT_DIR / "03_regional_averages.csv"
INT_CLUSTER_AVG_MAOD = OUT_DIR / "03_regional_averages_maod.csv"  # cluster-mean maOD heads; produced by script 03, read by script 21
# Long-term mean peak month per cluster (calendar month 1-12 of highest mean
# water table). Derived from the cluster-centroid hydrograph in 03; consumed
# by script 11's forecasting horizon. Stale-data hazard noted: rerun script 03
# whenever the partition or the input window changes.
INT_CLUSTER_PEAK_MONTHS = OUT_DIR / "03_cluster_peak_months.csv"

# Script 05
INT_PEAR_AUDIT      = OUT_DIR / "05_pear_membership_audit.csv"

# Script 06
INT_PEAR_AUDIT_SITEWIDE = OUT_DIR / "06_pear_membership_audit_sitewide.csv"

# Script 07
INT_COEFF_SUMMARY     = OUT_DIR / "07_coefficient_summary.csv"

# Script 08
INT_LCSC_MODEL_STATS  = OUT_DIR / "08_lcsc_model_stats.csv"

# ==========================================
# FINAL OUTPUTS — per-script subfolders
# ==========================================

# Script 00 — Climate summary
OUT_00_CLIMATE_TIMESERIES   = DIR_00 / "00_01_climate_timeseries.png"
# Script 00 writes the well-window variant by suffixing "_short" (its _build_output_paths);
# named here for Script 47, which shows it (report Figure 4).
OUT_00_CLIMATE_TIMESERIES_SHORT = DIR_00 / "00_01_climate_timeseries_short.png"
OUT_00_CLIMATE_TIMESERIES_SHORT_FILM = DIR_00 / "00_01_climate_timeseries_short_film.png"   # 1.46.0: the film copy (Script 47 1.6.0)
OUT_00_WELL_NETWORK_FIG     = DIR_00 / "00_02_well_network_summary.png"
OUT_00_SUMMER_WARMING       = DIR_00 / "00_03_summer_warming_trend.png"
OUT_00_ANNUAL_CLIMATE_TABLE = DIR_00 / "00_01_annual_climate_summary.csv"
OUT_00_WELL_NETWORK_TABLE   = DIR_00 / "00_02_well_network_summary.csv"
OUT_00_SUMMER_WARMING_TABLE = DIR_00 / "00_03_summer_warming_stats.csv"
OUT_00_PET_WARMING          = DIR_00 / "00_05_pet_warming_response.csv"  # how much
OUT_00_PET_MONTHLY_TRENDS   = DIR_00 / "00_06_pet_monthly_trends.csv"    # per-calendar-month PET trend, two windows (abstract, §5.6)
                                                                        # of the station's
                                                                        # warming reaches PET
OUT_00_CLIMATOLOGY          = DIR_00 / "00_04_climatology.csv"          # §4.1.1 12-month P/PET climatology (full-years well period)
OUT_00_REPORT_NUMBERS       = DIR_00 / "00_report_numbers.csv"          # §4.1.1 cited climate stats

# Script 02 — Clustering
OUT_02_DENDROGRAM       = DIR_02 / "02_01_dendrogram.png"
OUT_02_VALIDATION       = DIR_02 / "02_02_validation_plots.png"
# Stability diagnostics (Phase 1 rebuild validation — bootstrap co-assignment,
# k-sweep, per-well stability). See 02_clustering.py run_stability_diagnostics().
OUT_02_VALIDATION_EXTENDED = DIR_02 / "02_02b_validation_k_sweep.png"
OUT_02_STABILITY_SUMMARY   = DIR_02 / "02_04_bootstrap_stability_summary.csv"
OUT_02_K_SWEEP             = DIR_02 / "02_06_k_sweep_validation.csv"   # §4.2 Fig 6 per-k silhouette/CH/merge
OUT_02_REPORT_NUMBERS      = DIR_02 / "02_report_numbers.csv"          # §4.2 cited cluster-validation stats
OUT_02_STABILITY_PER_WELL  = DIR_02 / "02_05_bootstrap_stability_per_well.csv"
# The following two are templates — .format(k=...) is applied at the call site
# because one file is written per bootstrap k value.
# THE 02_06 PREFIX IS USED TWICE, AND IS LEFT THAT WAY DELIBERATELY.
# OUT_02_K_SWEEP above is 02_06_k_sweep_validation.csv and this is
# 02_06_coassignment_heatmap_k{k}.png. Raised by T-02, 2026-08-26, and
# checked on 2026-08-28: the two never collide, because the extensions
# differ and nothing in src/ or tools/ globs the prefix. The number is a
# naming convention, not an index anything resolves against.
# Renaming either would move a committed output and would have to be
# followed through the Methods Supplement's file-list table and the
# SCRIPT_LEDGER's Emits cell — three records changed to tidy a clash that
# has never cost anything. Noted so the next reader does not re-raise it.
OUT_02_COASSIGN_HEATMAP    = DIR_02 / "02_06_coassignment_heatmap_k{k}.png"
OUT_02_MEMBERSHIP_SWEEP    = DIR_02 / "02_07_cluster_membership_k{k}.csv"
# Cluster amplitude descriptors (pattern/amplitude orthogonality — Section 4.2).
# Raw and climate-normalised seasonal amplitude (p90 - p10), per well and per
# cluster median, plus distribution boxplot. Climate normalisation excludes
# Jun-Sep of DROUGHT_SUMMERS = (2005, 2018, 2022), empirically identified in
# the Lake-cluster follow-up from RAF Valley rainfall.
OUT_02_AMP_PER_WELL     = DIR_02 / "02_08_cluster_amplitude_per_well.csv"
OUT_02_AMP_SUMMARY      = DIR_02 / "02_09_cluster_amplitude_summary.csv"
OUT_02_AMP_BOXPLOT      = DIR_02 / "02_10_cluster_amplitude_boxplot.png"

# Month-wise partition stability (D-030). The existing bootstrap resamples
# WELLS; these two resample MONTHS, in blocks, and answer the different and
# weaker question of whether the partition reproduces on another period of
# record. Diagnostic tier — the figure is not a report figure.
OUT_02_MONTH_STABILITY     = DIR_02 / "02_11_month_stability.csv"
OUT_02_MONTH_STABILITY_FIG = DIR_02 / "02_12_month_stability_diagnostic.png"
# Per-cluster mean level over the plotted window (02_03 panel b), one row per cluster: the
# report9 §4.2.1 table (J-16, Martin 2026-11-19: "make a table output running from a script").
OUT_02_CLUSTER_MEAN_LEVELS = DIR_02 / "02_13_cluster_mean_levels.csv"

# Script 03 — State-space model
OUT_03_SIGNATURES          = DIR_03 / "03_01_mechanistic_signatures.png"
OUT_03_CLUSTER_SUMMARY     = DIR_03 / "03_02_cluster_summary_table.csv"
OUT_03_MECHANISTIC_TABLE   = DIR_03 / "03_03_cluster_mechanistic_coefficients.csv"
OUT_03_DATUM_CONFOUND      = DIR_03 / "03_11_datum_confound_diagnostics.csv"  # optimal-datum vs mean water-table depth
# Datum-regime diagnostic (Script 03 v1.5.0): drainage flux β₃·(D+h̄) and
# drainage share of losses across the swept datums, + 2-panel regime figure.
OUT_03_PARTITION_VS_DATUM  = DIR_03 / "03_12_partition_vs_datum.csv"
OUT_03_CENTROID_WINDOW_SENS = DIR_03 / "03_14_centroid_window_sensitivity.csv"
OUT_03_PER_WELL_WINDOW_SENS = DIR_03 / "03_15_per_well_window_sensitivity.csv"
OUT_03_MODEL_B_PERSISTENCE  = DIR_03 / "03_16_model_b_persistence.csv"   # datum-free persistence (Model B), 2026-09-07
OUT_03_UPSTAND_FRAME_SENS   = DIR_03 / "03_17_upstand_frame_sensitivity.csv"  # datum/upstand frame sensitivity, 2026-09-09
OUT_03_DATUM_REGIME_FIG    = DIR_03 / "03_12_datum_regime.png"
OUT_03_DATUM_INVARIANCE    = DIR_03 / "03_18_datum_invariance.csv"   # T-74: the sweep summarised per cluster (order invariance, flux fraction, cost of DRAINAGE_DATUM)
OUT_03_DATUM_ZERO          = DIR_03 / "03_19_datum_zero_fit.csv"   # centroid Model A at DATUM_RAW_DEPTH_M (raw depth): sign and significance of beta_3 with no drainage base
OUT_03_PER_WELL_RECESSION  = DIR_03 / "03_19_per_well_recession_full_record.csv"  # D-192: β₃, t½, 1/β₃ per well on the FULL record; Script 18 reads it
OUT_03_DATUM_AOD           = DIR_03 / "03_20_datum_aod_sweep.csv"   # T-99 / D-163 route 4: Model A per well with the datum fixed in elevation (z0 m AOD)
OUT_03_DRY_FILL            = DIR_03 / "03_21_dry_member_fill.csv"   # D-281: each dry member-month, its bound and the level the centroids use
OUT_03_WARREN              = DIR_03 / "03_22_warren_open_dune_coefficients.csv"   # T-129 / D-289: Model A on the centroid of every FILM_WARREN_CLUSTERS well (the film's one rule)

# Script 04 — Cluster visualisations
OUT_04_ARCHITECTURE_MAP = DIR_04 / "04_01_core_architecture_map.png"

# Script 05 — Pearson affinity
OUT_05_CONFIDENCE_MAP   = DIR_05 / "05_pear_01_spatial_confidence_map.png"
OUT_05_AFFINITY_CHART   = DIR_05 / "05_pear_02_affinity_chart_reference.png"
OUT_05_REPORT_NUMBERS   = DIR_05 / "05_report_numbers.csv"   # T-96 (1.47.0): the MCA label counts

# Script 06 — Pearson extended
OUT_06_AFFINITY_CHART   = DIR_06 / "06_pear_01_affinity_chart_extended.png"
OUT_06_INTEGRATION_MAP  = DIR_06 / "06_pear_02_integration_map.png"

# Script 07 — Spatial coefficient maps
OUT_07_BETA1_MAP            = DIR_07 / "07_coeff_01_beta1_recharge.png"
OUT_07_BETA2_MAP            = DIR_07 / "07_coeff_02_beta2_atm_draw.png"
OUT_07_BETA3_MAP            = DIR_07 / "07_coeff_03_beta3_drainage.png"
OUT_07_R2_MAP               = DIR_07 / "07_coeff_04_r2_quality.png"
OUT_07_MAPS_DATA            = DIR_07 / "07_coeff_maps_data.csv"
OUT_07_CLUSTER_COEFF_MEANS  = DIR_07 / "07_cluster_coeff_means.csv"   # §4.9 per-cluster mean β₁/β₂/β₃ (3.7 m datum)
OUT_07_REPORT_NUMBERS       = DIR_07 / "07_report_numbers.csv"        # §4.9 cited coefficient stats
OUT_07_CLUSTERS_VS_COVARIATES = DIR_07 / "07_05_clusters_vs_covariates.csv"  # T-73: per-well β on six covariates, with and without cluster labels
OUT_07_COEFF_CLUSTER_TEST  = DIR_07 / "07_06_coeff_cluster_test.csv"   # D-347: do the per-well coefficients alone recover the partition?
OUT_07_COEFF_CLUSTER_SWEEP = DIR_07 / "07_07_coeff_cluster_sweep.csv"  # D-352: the test and the group means at every boundary cutoff

# Script 08 — Model benchmarking
OUT_08_SHOWDOWN             = DIR_08 / "08_lcsc_01_ceh6_showdown.png"
OUT_08_R2_MAP               = DIR_08 / "08_lcsc_02_r2_improvement_map.png"
OUT_08_NSE_GAIN_ATLAS       = DIR_08 / "08_lcsc_05_nse_gain_atlas.png"   # Paper 1 Fig 10: iterative-NSE gain, atlas style (2026-11-22)
OUT_08_NSE_MAP              = DIR_08 / "08_lcsc_03_nse_improvement_map.png"
OUT_08_TABLE3_SUMMARY       = DIR_08 / "08_lcsc_04_table3_benchmark_summary.csv"
OUT_08_PERWELL_NSE          = DIR_08 / "08_perwell_nse.csv"           # per-well TLM/SSM NSE + ΔNSE + β₂/β₃ join
OUT_08_CLUSTER_NSE_MEDIANS  = DIR_08 / "08_cluster_nse_medians.csv"   # per-cluster median ΔNSE and median TLM NSE
OUT_08_WELLSET_NSE          = DIR_08 / "08_wellset_nse_medians.csv"   # D-362: the same by land cover and named forest set (Paper M Table 1)
OUT_08_FREE_RUN_FIG         = DIR_08 / "08_lcsc_06_three_model_free_run.png"   # D-373: Paper M v1_71 Figure 2, TLM, Model A and Model B free-running at a typical open-dune and Main Forest well
OUT_08_FREE_RUN_WELLS       = DIR_08 / "08_lcsc_06_free_run_wells.csv"         # D-373: the two wells, the rule that chose them and their NSEs
OUT_08_WELLSET_MEAN_FIG     = DIR_08 / "08_lcsc_07_wellset_mean_free_run.png"  # Script 08 2.9.0: Paper M Table 2's figure, set means of the runs it scores
OUT_08_WELLSET_MEAN_FIG_PM  = DIR_08 / "08_lcsc_07_wellset_mean_free_run_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_08_WELLSET_MEAN_FIG_PMF = DIR_08 / "08_lcsc_07_wellset_mean_free_run_forest.png"   # D-393: on the wells of the Paper M redraft
OUT_08_WELLSET_MEAN         = DIR_08 / "08_lcsc_07_wellset_mean_free_run.csv"  # its monthly set means, wells read and median NSEs
OUT_08_WELLSET_MEAN_PM      = DIR_08 / "08_lcsc_07_wellset_mean_free_run_open43.csv"   # D-393: on the wells of the Paper M redraft
OUT_08_REPORT_NUMBERS       = DIR_08 / "08_report_numbers.csv"        # §4.9.1 cited ΔNSE stats + correlations

# Script 09 — Scraping intervention
OUT_09_FULL_PARAMS          = DIR_09 / "09_scrape_01_full_parameters.csv"
OUT_09_BETA3_SIG            = DIR_09 / "09_scrape_02_beta3_significance.csv"
OUT_09_BACI_SHIFTS          = DIR_09 / "09_scrape_03_baci_shifts.csv"
OUT_09_NET_BENEFITS         = DIR_09 / "09_scrape_04_net_benefits.csv"
OUT_09_BETA3_ERA_SUMMARY    = DIR_09 / "09_scrape_04b_beta3_era_summary.csv"
OUT_09_TIER1_DRIFT          = DIR_09 / "09_scrape_05_tier1_background_drift.png"
OUT_09_TIER2_SIGNAL         = DIR_09 / "09_scrape_06_tier2_scraping_signal.png"
OUT_09_BETA3_CI             = DIR_09 / "09_scrape_07_beta3_confidence.png"
OUT_09_ROBUSTNESS           = DIR_09 / "09_scrape_08_ceh36_robustness.png"
OUT_09_REPORT_NUMBERS       = DIR_09 / "09_scrape_report_numbers.csv"
# The step reported with its own detection floor (D-103). These sit beside the
# era contrasts in 09_scrape_03, and deliberately come from the SAME script,
# because a caveat emitted from a different script than the number it qualifies
# is how a number gets cited without its caveat.
OUT_09_STEP_TREND           = DIR_09 / "09_scrape_09_monthly_step_trend.csv"
OUT_09_DETECTABILITY        = DIR_09 / "09_scrape_10_detectability.csv"
OUT_09_TIER1_CUSUM          = DIR_09 / "09_tier1_final_cusum.csv"

# Script 09b — Scraping propagation into forest
OUT_09B_INDIVIDUAL          = DIR_09 / "09b_01_individual_well_baci.csv"
OUT_09B_CENTROIDS           = DIR_09 / "09b_02_centroid_summaries.csv"
OUT_09B_TRAJECTORY          = DIR_09 / "09b_03_ceh36_equilibration.jpg"
OUT_09B_SCENARIO            = DIR_09 / "09b_04_scenario_comparison.jpg"
OUT_09B_SCENARIO_CSV        = DIR_09 / "09b_04_scenario_comparison.csv"
OUT_09B_SUMMER_SCENARIO     = DIR_09 / "09b_05_summer_scenario_comparison.png"
OUT_09B_SUMMER_SCENARIO_CSV = DIR_09 / "09b_05_summer_scenario_comparison.csv"
OUT_09B_REPORT_NUMBERS      = DIR_09 / "09b_report_numbers.csv"

# Script 09c — Summer minima (scraping)
OUT_09C_SUMMER_MINIMA       = DIR_09 / "09c_01_summer_minima.csv"
OUT_09C_SUMMER_SHIFTS       = DIR_09 / "09c_02_summer_minima_shifts.csv"
OUT_09C_SUMMER_BACI_TABLE   = DIR_09 / "09c_09_summer_minima_baci_table.csv"   # 2026-11-24: report9 §4.5 Table B
OUT_09C_REPORT_NUMBERS      = DIR_09 / "09c_report_numbers.csv"
OUT_09C_FIG_CLIMATE         = DIR_09 / "09c_03_summer_minima_climate_ctrl.png"
OUT_09C_FIG_PAIRED          = DIR_09 / "09c_04_summer_minima_paired.png"
# Spring-mean (Mar-May) siblings — same analysis, second seasonal metric.
# The report-numbers registry is shared (09c_report_numbers.csv); spring rows
# are distinguished by their Parameter keys.
OUT_09C_SPRING_MEANS        = DIR_09 / "09c_05_spring_means.csv"
OUT_09C_SPRING_SHIFTS       = DIR_09 / "09c_06_spring_means_shifts.csv"
OUT_09C_FIG_SPRING_CLIMATE  = DIR_09 / "09c_07_spring_means_climate_ctrl.png"
OUT_09C_FIG_SPRING_PAIRED   = DIR_09 / "09c_08_spring_means_paired.png"

# Script 09d — CEH36 scenario comparison
OUT_09D_SCENARIO            = DIR_09 / "09d_01_scenario_comparison.jpg"
OUT_09D_SCENARIO_CSV        = DIR_09 / "09d_01_scenario_comparison.csv"
# Script 09f — management effects: spatial reach figure (discussion §5.8 + academic summary)
OUT_09F_EFFECTS             = DIR_09 / "09f_management_effects.png"
OUT_09F_EFFECTS_PUBLIC      = DIR_09 / "09f_management_effects_public.png"
OUT_09F_REACH_CSV           = DIR_09 / "09f_01_reach_profile.csv"
OUT_09F_REPORT              = DIR_09 / "09f_report_numbers.csv"
# Script 09g — mechanism diagrams: driver schematic grid + coastal reach
# reach (§5.8 conceptual figure; display/utility, tier D). SVG is the editable
# master; PNG is the report/summary placement copy.
OUT_09G_GRID_SVG            = DIR_09 / "09g_mechanism_grid.svg"
OUT_09G_GRID_PNG            = DIR_09 / "09g_mechanism_grid.png"
OUT_09G_REACH_SVG           = DIR_09 / "09g_coastal_vs_climate_reach.svg"
OUT_09G_REACH_PNG           = DIR_09 / "09g_coastal_vs_climate_reach.png"
OUT_09G_LAY_MGMT_SVG        = DIR_09 / "09g_mechanism_lay_management.svg"
OUT_09G_LAY_MGMT_PNG        = DIR_09 / "09g_mechanism_lay_management.png"
OUT_09G_LAY_DRIVERS_SVG     = DIR_09 / "09g_mechanism_lay_drivers.svg"
OUT_09G_LAY_DRIVERS_PNG     = DIR_09 / "09g_mechanism_lay_drivers.png"
OUT_09D_SUMMER_SCENARIO     = DIR_09 / "09d_02_summer_scenario_comparison.png"
OUT_09D_SUMMER_SCENARIO_CSV = DIR_09 / "09d_02_summer_scenario_comparison.csv"
OUT_09D_REPORT_NUMBERS      = DIR_09 / "09d_report_numbers.csv"   # D-333: the count of scenario rows withdrawn (09d had no report numbers before)

# Script 09e — CEH36 robustness analysis
OUT_09E_REPORT_NUMBERS      = DIR_09 / "09e_report_numbers.csv"

# Script 10 — Clearfell BACI Analysis Suite (10a–10g)
OUT_10_REPORT_NUMBERS       = DIR_10 / "10_cfell_report_numbers.csv"
OUT_10_CONSOLIDATED_REPORT  = DIR_10 / "10_consolidated_report_numbers.csv"

# Script 10a — Three-counterfactual ANCOVA-BACI (primary result)
OUT_10A_COMPARISON          = DIR_10 / "10a_01_ancova_comparison_table.csv"
OUT_10A_FULL_COEFFS         = DIR_10 / "10a_02_ancova_full_coefficients.csv"
# The D-111 equivalence made citable. 10a already FITS the easting design on
# every run to assert that with s_coast free the coastal form is that design
# re-parameterised; until 2026-09-02 it threw the fit away, so the claim the
# decision rests on had no artefact a reader could check. Script 25 reads this
# for the easting columns of report9 Table 8. Kept SEPARATE from 10a_02 on
# purpose: appending easting_x_time rows there would put two DRIFT_COLUMNS
# members in one table and trip drift_term()'s two-at-once guard, which exists
# to stop exactly that ambiguity.
OUT_10A_DRIFT_EQUIVALENCE   = DIR_10 / "10a_02b_drift_design_equivalence.csv"
OUT_10A_TIMESERIES          = DIR_10 / "10a_03_baci_timeseries.csv"
OUT_10A_FIG_IMPACT          = DIR_10 / "10a_04_baci_timeseries_impact.png"
OUT_10A_FIG_EDGE            = DIR_10 / "10a_05_baci_timeseries_edge.png"
OUT_10A_FIG_SCATTER         = DIR_10 / "10a_06_climate_sensitivity.png"
OUT_10A_REPORT              = DIR_10 / "10a_report_numbers.csv"
# Single-control-well refits of each control tier's ANCOVA — the per-well
# spread that must be reported beside every tier estimate.  Read by Script 25,
# which carries it through to the BACI corroboration spread table.
OUT_10A_CONTROL_WELL_SPREAD = DIR_10 / "10a_09_control_well_spread.csv"
# Canopy-confound sensitivity outputs (W96 / D-141, Script 10a v1.12.0).
# Additive to the headline BACI estimator (10a_01..10a_10 unchanged).
OUT_10A_REPLANT_PROXIMITY   = DIR_10 / "10a_11_replant_proximity.csv"
OUT_10A_CONTROL_SUBSET      = DIR_10 / "10a_12_control_subset_sensitivity.csv"
OUT_10A_CTRL_STEP_2014      = DIR_10 / "10a_16_control_step_2014_sensitivity.csv"   # 10a 1.28.0
OUT_10A_ERA_SPLIT           = DIR_10 / "10a_13_era_split.csv"
# 2026-11-24 (J-16, report9 §4.6 Tables B and C): run_10 1.3.0 assembles them from the consolidation.
OUT_10_SEASONAL_TABLE       = DIR_10 / "10_16_seasonal_step_table.csv"
OUT_10_ROBUSTNESS_TABLE     = DIR_10 / "10_17_robustness_table.csv"
OUT_10A_ERA_FIG             = DIR_10 / "10a_14_era_split_decay.png"
OUT_10A_PAIRED_ATTRIBUTION  = DIR_10 / "10a_15_paired_attribution.csv"   # 10a 1.25.0 (T-209, D-333)

# Script 10b — Spatial step-change maps (scraping + clearfell)
OUT_10B_SCRAPE_RAW          = DIR_10 / "10b_spatial_scrape_raw.png"
OUT_10B_FELL_RAW            = DIR_10 / "10b_spatial_fell_raw.png"
OUT_10B_SCRAPE_CORRECTED    = DIR_10 / "10b_spatial_scrape_corrected.png"
OUT_10B_FELL_CORRECTED      = DIR_10 / "10b_spatial_fell_corrected.png"
OUT_10B_STEP_DATA           = DIR_10 / "10b_spatial_step_data.csv"

# Script 10c — Forest zone spatial analysis
# Both were INT_ at OUT_DIR root until 2026-08-27. The INT_/OUT_ convention this
# module states is "intermediate (read by a downstream script) at the root, final
# output in the per-script folder" — and nothing outside Script 10c has ever read
# either file. They were finals wearing an intermediate's prefix, and the wrong
# prefix put them in the wrong directory. Names unchanged, so every document that
# cites them by filename still resolves.
OUT_10C_CORRELATION_TABLE   = DIR_10C / "10c_forest_zone_correlations.csv"
OUT_10C_CLUSTER_SUMMARY     = DIR_10C / "10c_forest_zone_cluster_summary.csv"
OUT_10C_B1_B2_SCATTER       = DIR_10C / "10c_01_b1_b2_scatter.png"
OUT_10C_B2_ELEV_REGRESSION  = DIR_10C / "10c_02_b2_elevation_regression.png"
OUT_10C_BOUNDARY_MAP        = DIR_10C / "10c_03_c4_c5_boundary_map.png"
OUT_10C_SUMMARY             = DIR_10C / "10c_04_forest_zone_summary.txt"
OUT_10C_REPORT              = DIR_10 / "10c_report_numbers.csv"     # T-96 (1.47.0): forest-zone n, easting R2, NW10 z; consolidated by run_10

# Script 10d — Summer minima (dual control)
OUT_10D_DATA                = DIR_10 / "10d_01_summer_minima.csv"
OUT_10D_SHIFTS              = DIR_10 / "10d_02_summer_minima_shifts.csv"
OUT_10D_MIXED               = DIR_10 / "10d_03_mixed_model_results.csv"
OUT_10D_FIG_FOREST          = DIR_10 / "10d_04_summer_minima_forest_ctrl.png"
OUT_10D_FIG_CLIMATE         = DIR_10 / "10d_05_summer_minima_climate_ctrl.png"
OUT_10D_REPORT              = DIR_10 / "10d_report_numbers.csv"
# Spring-mean (MAM) siblings, v1.7.0 (2026-08-13). Consumed by Script 10l's
# spring panel; 10d itself defines matching local constants.
OUT_10D_SPRING_DATA         = DIR_10 / "10d_06_spring_means.csv"
OUT_10D_SPRING_SHIFTS       = DIR_10 / "10d_07_spring_means_shifts.csv"
OUT_10D_SPRING_MIXED        = DIR_10 / "10d_08_spring_mixed_model_results.csv"
OUT_10D_FIG_SPRING_FOREST   = DIR_10 / "10d_09_spring_means_forest_ctrl.png"
OUT_10D_FIG_SPRING_CLIMATE  = DIR_10 / "10d_10_spring_means_climate_ctrl.png"

# Script 10e — SSM coefficient decomposition
OUT_10E_COEFF_SHIFTS        = DIR_10 / "10e_01_coefficient_shifts.csv"
# NOTE: 10e_02_predicted_vs_observed.csv was removed in Script 10e v1.4.0
# (2026-05-24). 10e no longer produces a predicted-vs-observed comparison.
OUT_10E_FIG_COEFFS          = DIR_10 / "10e_03_coefficient_shifts.png"
OUT_10E_REPORT              = DIR_10 / "10e_report_numbers.csv"
OUT_10E_SHIELDING           = DIR_10 / "10e_04_shielding_seasonal_b2.csv"   # 1.61.0 (T-97, D-239)

# Script 10f — Robustness analyses (SSM residual, synthetic control)
OUT_10F_SSM_RESIDUAL        = DIR_10 / "10f_01_ssm_residual_results.csv"
OUT_10F_SYNTH_CTRL          = DIR_10 / "10f_02_synthetic_control_results.csv"
OUT_10F_REPORT              = DIR_10 / "10f_report_numbers.csv"

# Script 10g — Diagnostics (NW10 trend, transect, rolling coefficients)
OUT_10G_NW10_TREND          = DIR_10 / "10g_01_nw10_broadleaf_trend.csv"
OUT_10G_TRANSECT_FIG        = DIR_10 / "10g_02_clearfell_transect.png"
OUT_10G_TRANSECT_CSV        = DIR_10 / "10g_03_clearfell_transect_steps.csv"
OUT_10G_ROLLING_CSV         = DIR_10 / "10g_04_rolling_coefficients.csv"
OUT_10G_REPORT              = DIR_10 / "10g_report_numbers.csv"

# Script 10h — Synthetic-extension BACI (FE well donor regression)
OUT_10H_CALIBRATION         = DIR_10 / "10h_01_synthetic_calibration.csv"
OUT_10H_COMPARISON          = DIR_10 / "10h_02_ancova_comparison_table.csv"
OUT_10H_FULL_COEFFS         = DIR_10 / "10h_03_ancova_full_coefficients.csv"
OUT_10H_TIMESERIES          = DIR_10 / "10h_04_baci_timeseries.csv"
OUT_10H_FIG_DONORS          = DIR_10 / "10h_05_donor_regression_validation.png"
OUT_10H_FIG_VAR_A           = DIR_10 / "10h_06_baci_timeseries_varA.png"
OUT_10H_FIG_VAR_B           = DIR_10 / "10h_07_baci_timeseries_varB.png"
OUT_10H_FIG_VAR_C           = DIR_10 / "10h_08_baci_timeseries_varC.png"
OUT_10H_FIG_CUSUM           = DIR_10 / "10h_09_cusum_varB.png"
OUT_10H_FIG_SENSITIVITY     = DIR_10 / "10h_10_climate_sensitivity_varB.png"
OUT_10H_REPORT              = DIR_10 / "10h_report_numbers.csv"

# Script 10i — CEH34 donor-regression hindcast (CEH9 donor)
OUT_10I_HINDCAST            = DIR_10 / "10i_01_ceh34_hindcast.csv"

# 10j — direct Impact-vs-Edge contrast (no external control)
OUT_10J_MONTHLY_RESULTS     = DIR_10 / "10j_01_monthly_contrast_results.csv"
OUT_10J_SUMMER_RESULTS      = DIR_10 / "10j_02_summer_contrast_results.csv"
OUT_10J_TIMESERIES_FIG      = DIR_10 / "10j_03_contrast_timeseries.jpg"
OUT_10J_SUMMER_FIG          = DIR_10 / "10j_04_summer_minima_contrast.jpg"
OUT_10J_REPORT              = DIR_10 / "10j_report_numbers.csv"
OUT_10I_REGRESSION          = DIR_10 / "10i_02_donor_regression.csv"
OUT_10I_DIAGNOSTIC          = DIR_10 / "10i_03_hindcast_diagnostic.png"
OUT_10I_REPORT              = DIR_10 / "10i_report_numbers.csv"

# 10k — four-zone pooled-panel BACI (Forest ref / C3-Warren / Edge / Impact)
OUT_10K_ZONE_RESULTS        = DIR_10 / "10k_01_four_zone_results.csv"
OUT_10K_PAIRWISE            = DIR_10 / "10k_02_pairwise_contrasts.csv"
OUT_10K_EASTING_SENS        = DIR_10 / "10k_03_easting_sensitivity.csv"
OUT_10K_CENTROIDS_FIG       = DIR_10 / "10k_04_zone_centroids.jpg"
OUT_10K_CONTRAST_FIG        = DIR_10 / "10k_05_contrast_forest.jpg"
OUT_10K_FOREST_PLOT         = DIR_10 / "10k_06_forest_plot.jpg"
OUT_10K_REPORT              = DIR_10 / "10k_report_numbers.csv"

# 10l — four-zone summer-minima BACI (Phase 2 of the four-zone redesign)
OUT_10L_ZONE_RESULTS        = DIR_10 / "10l_01_four_zone_summer_results.csv"
OUT_10L_PAIRWISE            = DIR_10 / "10l_02_summer_pairwise_contrasts.csv"
OUT_10L_SUMMER_MINIMA       = DIR_10 / "10l_03_c3warren_summer_minima.csv"
OUT_10L_TRAJECTORY_FIG      = DIR_10 / "10l_04_zone_summer_trajectories.jpg"
OUT_10L_FOREST_PLOT         = DIR_10 / "10l_05_summer_forest_plot.jpg"
OUT_10L_REPORT              = DIR_10 / "10l_report_numbers.csv"
# Spring-mean (MAM) four-zone siblings, v1.2.0 (2026-08-13). Same four-zone
# structure on the annual Mar-May mean; report numbers share OUT_10L_REPORT.
OUT_10L_SPRING_ZONE_RESULTS = DIR_10 / "10l_06_four_zone_spring_results.csv"
OUT_10L_SPRING_PAIRWISE     = DIR_10 / "10l_07_spring_pairwise_contrasts.csv"
OUT_10L_SPRING_MEANS        = DIR_10 / "10l_08_c3warren_spring_means.csv"
OUT_10L_SPRING_TRAJECTORY_FIG = DIR_10 / "10l_09_zone_spring_trajectories.jpg"
OUT_10L_SPRING_FOREST_PLOT  = DIR_10 / "10l_10_spring_forest_plot.jpg"

# 10m — WMC3-vs-forest-control dual-panel intervention figure
OUT_10M_ERA_STEPS           = DIR_10 / "10m_01_wmc3_baci_era_steps.csv"
OUT_10M_DUAL_FIG            = DIR_10 / "10m_02_wmc3_baci_dual.png"
OUT_10M_REPORT              = DIR_10 / "10m_report_numbers.csv"

# Script 11 — Forecasting thresholds
OUT_11_RESULTS              = DIR_11 / "11_forecast_01_results.txt"
OUT_11_TABLE6_WINTER        = DIR_11 / "11_forecast_winter_transfer_functions.csv"
OUT_11_TABLE7_SUMMER        = DIR_11 / "11_forecast_summer_transfer_functions.csv"
OUT_11_TABLE8_THRESHOLDS    = DIR_11 / "11_forecast_pflood_threshold_equations.csv"
OUT_11_PFLOOD_SUMMARY       = DIR_11 / "11_forecast_pflood_summary.csv"
# Spring MSL transfer functions — single-year prediction from antecedent
# winter peak and Oct-May P/PET (Section 5 of Script 11, paired with
# Script 26b's UKCP18 projection). Variant on previous-year MSL was tested
# and dropped 2026-05-20: R² 0.18-0.44 across the network vs 0.73-0.96 for
# the winter-peak variant retained here.
OUT_11_TABLE_SPRING         = DIR_11 / "11_forecast_spring_transfer_functions.csv"
OUT_11_SPRING_CALIBRATION   = DIR_11 / "11_forecast_02_spring_calibration.png"

# Script 11b — Spatial threshold maps
OUT_11B_SUMMER_MAP      = DIR_11B / "11b_01_summer_minima_depth.png"
OUT_11B_WINTER_MAP      = DIR_11B / "11b_02_winter_maxima_depth.png"
OUT_11B_PFLOOD_MAP      = DIR_11B / "11b_03_pflood.png"
OUT_11B_PFLOOD_PER_WELL = DIR_11B / "11b_03_pflood_per_well.csv"
OUT_11B_FLOOD_FREQ      = DIR_11B / "11b_04_flood_frequency.png"
OUT_11B_FLOOD_FREQ_PER_WELL = DIR_11B / "11b_04_flood_frequency_per_well.csv"   # D-296
OUT_11B_TABLE10         = DIR_11B / "11b_05_table10_pflood_spreadsheet.csv"
OUT_11B_PFLOOD_CLUSTER_SUMMARY = DIR_11B / "11b_06_pflood_cluster_summary.csv"  # per-cluster P_flood n/min/max/median + m_P (report9 Table 1.14)
OUT_11B_SUMMER_BANDS_BY_GROUP = DIR_11B / "11b_07_summer_bands_by_group.csv"  # 2026-12-04 (J-16 Q4a): mean summer minimum bands by group, every mapped well, with a total row (report9 §4.7.4)
OUT_11B_FORECASTER_HTML = DIR_11B / "forecaster.html"

# The forecast-engine feed for the Well Logger app. Written by
# utils/forecaster_engine.py from 11b's DATA bundle, hash-gated so a no-op run
# writes nothing. It lands in living/ rather than outputs/ deliberately: it is
# consumed live from raw.githubusercontent by a separate app, alongside the
# other living feeds, and is not a pipeline output any downstream script reads.
LIVING_FORECASTER_ENGINE = ROOT_DIR / "living" / "forecaster_engine.json"
# The wet-area model feed (D-178, T-36). Written by tools/sentinel_wet_floor.py,
# read by 11b for the forecaster's wet-area panel; absent is allowed.
LIVING_WET_AREA_MODEL = ROOT_DIR / "living" / "wet_area_model.json"

# Script 11c — P_flood achievability categorical map (Phase 3, step 12b)
OUT_11C_ACHIEVABILITY_MAP    = DIR_11B / "11c_pflood_achievability.png"
OUT_11C_PER_WELL             = DIR_11B / "11c_pflood_achievability_per_well.csv"
OUT_11C_RESULTS_MEMO         = DIR_11B / "11c_pflood_achievability_results.md"
OUT_11C_REPORT_NUMBERS       = DIR_11B / "11c_report_numbers.csv"   # T-96 (1.47.0): the achievability class counts and shares
SRC_FORECASTER_TEMPLATE = SRC_DIR / "forecaster_template.html"

# Script 14 — Climate projections
OUT_14_CLIMATE_SUMMER     = DIR_14 / "14_climate_trajectory_summer.png"
OUT_14_CLIMATE_WINTER     = DIR_14 / "14_climate_trajectory_winter_flooding.png"
OUT_14_CLIMATE_STACKED    = DIR_14 / "14_climate_trajectory_stacked.png"
OUT_14_CLIMATE_SPRING     = DIR_14 / "14_climate_trajectory_spring.png"  # v1.4.1
OUT_14_SUMMER_TREND_CSV   = DIR_14 / "14_summer_trend_stats.csv"
OUT_14_WINTER_TREND_CSV   = DIR_14 / "14_winter_trend_stats.csv"
OUT_14_SPRING_TREND_CSV   = DIR_14 / "14_spring_trend_stats.csv"  # v1.4.0 (MAM centroid trend)
OUT_14_ANNUAL_EXTREMES    = DIR_14 / "14_annual_extremes.csv"
OUT_14_SEASONAL_SCATTER   = DIR_14 / "14_seasonal_extremes_scatter.html"

# Script 14b — Bootstrap year-of-crossing diagnostic (shares DIR_14)
OUT_14B_CROSSING_CSV      = DIR_14 / "14b_year_of_crossing.csv"
OUT_14B_CROSSING_FIG      = DIR_14 / "14b_year_of_crossing.png"
OUT_14B_RESULTS_MEMO      = DIR_14 / "14b_year_of_crossing_results.md"

# Script 15 — Depth-dependent PET
OUT_15_LAMBDA_PROFILE   = DIR_15 / "15_01_lambda_profile.png"
OUT_15_FIT_COMPARISON   = DIR_15 / "15_02_fit_comparison.png"
OUT_15_BENCHMARK_TABLE  = DIR_15 / "15_03_benchmark_table.csv"
OUT_15_BEST_PARAMS      = DIR_15 / "15_04_best_params.csv"
OUT_15_DDP_PER_WELL     = DIR_15 / "15_05_ddp_per_well.csv"   # 1.9.0 (D-280): per-well and centroid depth-dependent sets

# Script 12 — Figure: site overview
OUT_12_DEM_OVERVIEW         = DIR_12 / "12_01_dem_site_overview.png"
# The northern break in slope (D-099). A SEPARATE figure, not an overlay on
# 12_01: that PNG is report Figure 1 and altering a published figure is Martin's
# call, not a side effect of adding a measurement.
OUT_12_BREAK_IN_SLOPE       = DIR_12 / "12_02_break_in_slope.csv"
OUT_12_BREAK_FIG            = DIR_12 / "12_02_break_in_slope.png"
OUT_12_REPORT_NUMBERS       = DIR_12 / "12_report_numbers.csv"

# Script 13 — Figure: experimental design
OUT_13_EXPERIMENTAL_MAP     = DIR_13 / "13_01_experimental_setup_map.png"

# Script 02 — additional outputs
OUT_02_CLUSTER_HYDRO_WB     = DIR_02 / "02_03_cluster_hydrographs_wb.png"
OUT_02_SPAGHETTI            = DIR_02 / "02_03b_cluster_spaghetti.png"

# Script 16 — Water balance
DIR_01_CLIMATE              = DIR_00          # climate summary shares DIR_00
OUT_16_TABLE                = DIR_16 / "16_water_bal_table.csv"
OUT_16_VOL_TABLE            = DIR_16 / "16_water_bal_vol_table.csv"
OUT_16_REC_TABLE            = DIR_16 / "16_water_bal_rec_table.csv"
OUT_16_REC_PER_WELL         = DIR_16 / "16_water_bal_rec_per_well.csv"   # D-362: the recession ratio at each reference well
OUT_16_REPORT_NUMBERS       = DIR_16 / "16_report_numbers.csv"        # closure: |residual| / total loss, per cluster and the max
OUT_16_BAR_LAY              = DIR_16 / "16_water_bal_bar_lay.png"
OUT_16_BAR_MS               = DIR_16 / "16_water_bal_bar_ms.png"
# (removed 2026-05-17: OUT_16_VOL_MS, OUT_16_VOL_LAY, OUT_16_VOL_WTF_TABLE,
#  OUT_16_VOL_WTF_MS, OUT_16_VOL_WTF_LAY — orphan constants from an earlier
#  Script 16 revision; never imported or consumed.  Doc-sweep S.11 Item D.)

# Script 17 — WTF specific yield
OUT_17_SY_TABLE             = DIR_17 / "17_wtf_01_sy_estimates.csv"
OUT_17_REGRESSION           = DIR_17 / "17_wtf_02_regression.png"
OUT_17_BOXPLOT              = DIR_17 / "17_wtf_03_event_boxplot.png"
OUT_17_SUMMARY              = DIR_17 / "17_wtf_04_summary.txt"
OUT_17_RAPID_EVENTS         = DIR_17 / "17_wtf_05_rapid_events.png"
OUT_17_INTERCEPTION_SWEEP   = DIR_17 / "17_wtf_06_interception_sweep.csv"   # F sweep, 2026-09-07
OUT_17_REPORT_NUMBERS       = DIR_17 / "17_report_numbers.csv"   # T-96 (1.47.0): the cluster-level Sy estimator comparisons
# INT_WTF_WELL_SY (outputs/17_wtf_well_sy.csv) RETIRED 2026-08-19, D-038.
# Script 18 wrote the same well_results frame to two paths; the "17_" prefix
# named a script that never produced it. All consumers now read
# OUT_18_WELL_SY_TABLE. Removed rather than aliased so a stale importer fails
# loudly.

# Script 30 — C4 drainage identifiability diagnostic (Phase 14, opt-in).
# Supersedes the retired 30_c4_constrained_fit.py (see Script 30 v2.1.0);
# that script's archived outputs remain committed in
# outputs/30_c4_constrained_fit/ as the reported-only triangulation source
# (report §4.2.2) but are produced by no live script.
OUT_30_C4_IDENTIFIABILITY   = DIR_30 / "30_c4_identifiability_by_cluster.csv"
OUT_30_C4_PERWELL           = DIR_30 / "30_c4_perwell_beta3.csv"
OUT_30_C4_REPORT_NUMBERS    = DIR_30 / "30_c4_report_numbers.csv"
# C4 centroid with and without the ridge-flank wells the displacement model does
# not resolve (Script 30 v2.2.0). REPORTED SENSITIVITY ONLY — the canonical C4
# coefficients remain those in OUT_03_MECHANISTIC_TABLE, fitted on all nine
# members. Nothing downstream reads this file.
OUT_30_C4_CENTROID_SENS     = DIR_30 / "30_c4_centroid_sensitivity.csv"
OUT_30_C4_FIG               = DIR_30 / "30_c4_drainage_identifiability.png"

# Script 32 — differential water-table movement (standalone figure; report Fig 59)
DIR_32 = OUT_DIR / "32_differential_movement"
OUT_32_PER_WELL             = DIR_32 / "32_differential_movement_per_well.csv"
OUT_32_SITE_MEAN_TREND      = DIR_32 / "32_site_mean_trend.csv"
OUT_32_FIG_PRIMARY          = DIR_32 / "32_differential_movement_2011_2025.png"
OUT_32_FIG_ROBUST           = DIR_32 / "32_differential_movement_2005_2025.png"
OUT_32_RESULTS              = DIR_32 / "32_results.txt"
OUT_32_CLUSTER_SUMMARY      = DIR_32 / "32_cluster_summary.csv"      # per (period, cluster): mean/min/max slope, n, significant wells (v1.6.0)

# Script 33 — climate-swing amplification + dry-year spring depth (standalone figures; Fig 60)
DIR_33 = OUT_DIR / "33_envelope_amplification"
OUT_33_PER_WELL             = DIR_33 / "33_envelope_per_well.csv"
OUT_33_FIG_AMP              = DIR_33 / "33_amplification_field.png"
OUT_33_FIG_DRY_SPRING       = DIR_33 / "33_dry_spring_depth.png"
OUT_33_RESULTS              = DIR_33 / "33_results.txt"
OUT_33_CLUSTER_SUMMARY      = DIR_33 / "33_cluster_summary.csv"      # per (panel, cluster): mean dry/wet/swing/amplification, n (v1.5.0)
OUT_33_REPORT_NUMBERS       = DIR_33 / "33_report_numbers.csv"      # T-96 (1.47.0): the C4 mean without the excluded wells, amplification vs beta_2
# Recent (extended-network) window panels — separate files, canonical handles unchanged.
OUT_33_PER_WELL_RECENT      = DIR_33 / "33_envelope_per_well_recent.csv"
OUT_33_FIG_AMP_RECENT       = DIR_33 / "33_amplification_field_recent.png"
OUT_33_FIG_DRY_SPRING_RECENT = DIR_33 / "33_dry_spring_depth_recent.png"

# --- Script 35: per-well climate-sensitivity coefficient -------------------------
DIR_35 = OUT_DIR / "35_amplification_metric"
OUT_35_PER_WELL = DIR_35 / "35_per_well_amplification.csv"
OUT_35_FIG_CALIB = DIR_35 / "35_ssm_calibration.png"
OUT_35_FIG_MARKERS = DIR_35 / "35_coefficient_markers.png"
OUT_35_RESULTS = DIR_35 / "35_results.txt"
OUT_35_REPORT_NUMBERS = DIR_35 / "35_report_numbers.csv"

# Script 36 — absolute climate-removed per-well secular trend map (Phase 15)
DIR_36 = OUT_DIR / "36_absolute_climate_trend"
OUT_36_PER_WELL             = DIR_36 / "36_absolute_climate_trend_per_well.csv"
OUT_36_FIG_PRIMARY          = DIR_36 / "36_absolute_climate_trend_2005_2025.png"
OUT_36_FIG_ROBUST           = DIR_36 / "36_absolute_climate_trend_2011_2025.png"
OUT_36_RESULTS              = DIR_36 / "36_results.txt"

# Script 37 — driver-change map validation: predicted vs observed (Phase 15)
DIR_37 = OUT_DIR / "37_driver_validation"
OUT_37_PER_WELL          = DIR_37 / "37_driver_validation_per_well.csv"
OUT_37_SCATTER           = DIR_37 / "37_predicted_vs_observed.png"
OUT_37_RESIDUAL_MAP      = DIR_37 / "37_residual_map.png"
OUT_37_RESULTS           = DIR_37 / "37_results.txt"
# v3.0.0 (2026-07-06) — per-driver scale-factor regression
OUT_37_SCALE_FACTORS     = DIR_37 / "37_scale_factors_by_window.csv"
OUT_37_DELTA0_TRAJECTORY = DIR_37 / "37_implied_delta0_trajectory.png"

# Script 37b — Part B comparative driver footing (forest · scrape · coast)
DIR_37B = OUT_DIR / "37b_driver_footing"
OUT_37B_COMPARISON = DIR_37B / "37b_driver_footing.csv"
OUT_37B_FIGURE     = DIR_37B / "37b_driver_footing.png"
OUT_37B_RESULTS    = DIR_37B / "37b_results.txt"

# Script 34 — MSL5 two-window sensitivity (standalone demonstration figure; §5.7.5)
# 26d (D-347 (4) Note, Martin 2026-11-27: "include the numbers, add a pipeline step"): spring level against summer minimum
DIR_26D = OUT_DIR / "26d_spring_summer_gap"
OUT_26D_PER_WELL        = DIR_26D / "26d_per_well.csv"
OUT_26D_GROUP_SUMMARY   = DIR_26D / "26d_group_summary.csv"
OUT_26D_BY_YEAR         = DIR_26D / "26d_by_year.csv"
OUT_26D_ROBUSTNESS      = DIR_26D / "26d_robustness.csv"
OUT_26D_TABLE           = DIR_26D / "26d_table.csv"       # 2.9.0: Paper 1 Table 7, one row per group
OUT_26D_LONG_RECORD     = DIR_26D / "26d_long_record.csv"
OUT_26D_REPORT_NUMBERS  = DIR_26D / "26d_report_numbers.csv"
OUT_26D_RESULTS         = DIR_26D / "26d_results.txt"
OUT_26D_FIG             = DIR_26D / "26d_spring_summer_gap.png"
# 26e (SQ-26): where the 2009 fall started, and the 2008 erosion
DIR_26E = OUT_DIR / "26e_fall_origin"
OUT_26E_FALLS           = DIR_26E / "26e_01_falls_per_well.csv"
OUT_26E_PLACE           = DIR_26E / "26e_02_place.csv"         # the left-out error of each source, three versions of the fall
OUT_26E_ORDER           = DIR_26E / "26e_03_order.csv"         # the date each well fell, three datings
OUT_26E_RETREAT         = DIR_26E / "26e_04_shore_retreat.csv" # per point of the 2009 shore: its retreat since 2006
OUT_26E_FIG             = DIR_26E / "26e_05_fall_origin.png"
OUT_26E_REPORT_NUMBERS  = DIR_26E / "26e_report_numbers.csv"
DIR_34 = OUT_DIR / "34_window_sensitivity"
OUT_34_MATRIX               = DIR_34 / "34_window_matrix.csv"
OUT_34_RESULTS              = DIR_34 / "34_results.txt"
OUT_34_MATRIX_MSL9          = DIR_34 / "34_window_matrix_msl9.csv"   # D-296: the same envelope on MSL9
OUT_34_FIG                  = DIR_34 / "34_window_sensitivity.png"

# Script 38 — coast-to-inland MAM transect (observational delta_0 diagnostic).
# Opt-in diagnostic tier (Phase 16, wired into run_analysis.py 2026-07-08;
# runs with --with-supplementary or the menu option 1 prompt — see
# pipeline_manifest.json for its current step index). Reads committed
# pipeline intermediates only (01_wells_clean_maod.csv, 01_locations.csv,
# 25_01_panel_fit_parameters.csv); writes nothing consumed downstream.
DIR_38 = OUT_DIR / "38_coastal_transect"
OUT_38_CSV         = DIR_38 / "38_transect.csv"
OUT_38_FIG_PROFILE = DIR_38 / "38_transect_profile.jpg"
OUT_38_FIG_DIFF    = DIR_38 / "38_coast_inland_difference.jpg"
OUT_38_RESULTS     = DIR_38 / "38_results.txt"
# The transect trend the documents quote lived ONLY in 38_results.txt until
# 2026-09-03. cite_check reads outputs/**/*report_numbers*.csv and value
# tables; it cannot read prose, so the -28.16 mm/yr that is one of the three
# grounds of D-105 was outside every check. A text file is for a reader; a
# report-numbers file is what a gate can hold.
OUT_38_REPORT_NUMBERS = DIR_38 / "38_report_numbers.csv"
OUT_38_CASE_STUDY = OUT_38_REPORT_NUMBERS.with_name("38_ceh21_ceh22_case.csv")      # 2026-11-30: Script 38 1.9.0

# Script 24b — cluster-stratified residual climatology (supplementary diagnostic)
DIR_24B = OUT_DIR / "24b_residual_climatology"
OUT_24B_CLUSTER_CLIMATOLOGY = DIR_24B / "24b_01_cluster_climatology.csv"
OUT_24B_WINTER_MINUS_SUMMER = DIR_24B / "24b_02_peak_winter_minus_summer.csv"
OUT_24B_PER_WELL_CONTRAST   = DIR_24B / "24b_03_per_well_winter_minus_summer.csv"
OUT_24B_CLIMATOLOGY_FIG     = DIR_24B / "24b_04_cluster_climatology.png"
OUT_24B_SUMMARY             = DIR_24B / "24b_05_interpretation.txt"

# Script 31 / 31b — independent k=5 cluster validation (supplementary diagnostic).
# 31 and 31b share this directory; 31b writes the 31b_* products into it.
DIR_31 = OUT_DIR / "31_cluster_validation"
OUT_31_VALIDATION_SUMMARY   = DIR_31 / "31_validation_summary.csv"
OUT_31_METHOD_ROBUSTNESS    = DIR_31 / "31_method_robustness_ari.csv"
OUT_31_FOREST_CONFUSION     = DIR_31 / "31_forest_confusion.csv"
OUT_31_FOREST_BORDERLINE    = DIR_31 / "31_forest_borderline.csv"
OUT_31_PANEL_FIG            = DIR_31 / "31_cluster_validation_panel.png"
OUT_31B_SEPARATION_CSV      = DIR_31 / "31b_separation_vs_recoverability.csv"
OUT_31B_SEPARATION_FIG      = DIR_31 / "31b_separation_vs_recoverability.png"

# Script 18 — WTF spatial
OUT_18_WELL_SY_TABLE        = DIR_18 / "18_wtf_01_well_sy_estimates.csv"
OUT_18_SY_MAP               = DIR_18 / "18_wtf_02_spatial_sy_map.png"
OUT_18_SY_CONTOUR           = DIR_18 / "18_wtf_03_sy_contour.png"
OUT_18_SY_CONTOUR_EXT       = DIR_18 / "18_wtf_04_sy_contour_extended.png"
OUT_18_HALFLIFE_MAP         = DIR_18 / "18_wtf_05_halflife_map.png"
OUT_18_MEAN_REVERSION_ATLAS = DIR_18 / "18_wtf_06_mean_reversion_atlas.png"   # Paper 1 Fig 14: 1/beta_3, atlas style, C4 marked (2026-11-22)
OUT_18_MEAN_REVERSION_SSM = DIR_18 / "18_wtf_06b_mean_reversion_ssm.png"   # 2026-12-10: Supplementary, SSM e-folding with lower bounds (was Fig 14 panel b)
OUT_18_MEAN_REVERSION_CSV = DIR_18 / "18_wtf_06c_mean_reversion_per_well.csv"   # 2026-12-10: per-well values behind Fig 14 and the Supplementary SSM map
OUT_18_STORAGE_DRAINAGE_INDEX_CSV = DIR_18 / "18_wtf_05_storage_drainage_index.csv"
OUT_18_AQUIFER_SYNTHESIS    = DIR_18 / "18_wtf_06_aquifer_diagnostic_synthesis.png"
OUT_18_SY_SPATIAL_TRENDS    = DIR_18 / "18_wtf_07_sy_spatial_trends.csv"  # open-dune Sy plane + within-forest Sy correlations
OUT_18_WELL_SY_BY_WINDOW     = DIR_18 / "18_wtf_06_well_sy_by_window.csv"  # per-well Sy either side of MODEL_AB_SPLIT_DATE (D8), for Script 55 Stage G
OUT_18_CLUSTER_HALFLIFE_SUMMARY = DIR_18 / "18_wtf_08_cluster_half_life_summary.csv"  # per-cluster t half min/median/max + n over non-excluded wells (Paper 1 Table 6)
OUT_18_REPORT_NUMBERS       = DIR_18 / "18_report_numbers.csv"        # §4.9.3 half-life / 1/β₃ stats

# Script 19 — Spatial groundwater analysis
OUT_19_SCENARIO_PERWELL = DIR_19 / "19_scenario_perwell.csv"   # T-84: per-well scenario Δh and water equivalent
OUT_19_SCENARIO_SUMMARY_MODEL_A = DIR_19 / "19_scenario_summary_model_a.csv"  # D-224: the UKCP18 sustained level response on Model A
OUT_19_SCENARIO_PERWELL_MODEL_A = DIR_19 / "19_scenario_perwell_model_a.csv"  # D-224: per well, Model A
OUT_19_SCENARIO_SUMMARY_DDP = DIR_19 / "19_scenario_summary_ddp.csv"  # D-280: the UKCP18 sustained level response, depth-dependent form
OUT_19_SCENARIO_PERWELL_DDP = DIR_19 / "19_scenario_perwell_ddp.csv"  # D-280: per well, depth-dependent form
OUT_19_SCENARIO_PRESETS = DIR_19 / "19_scenario_presets.csv"  # D-382: SCENARIO_PARAMS as written, one row per preset (MS S.19 table)
OUT_19_THICKNESS_MAP  = DIR_19 / "19_aquifer_thickness.jpg"
OUT_19_HEAD_MEAN_MAP  = DIR_19 / "19_head_mean_map.jpg"
OUT_19_HEAD_WINTER    = DIR_19 / "19_head_surface_winter.jpg"
OUT_19_HEAD_SUMMER    = DIR_19 / "19_head_surface_summer.jpg"
OUT_19_BETA1          = DIR_19 / "19_beta1_field.jpg"
OUT_19_BETA2          = DIR_19 / "19_beta2_field.jpg"
OUT_19_BETA3          = DIR_19 / "19_beta3_field.jpg"
OUT_19_WB_RECHARGE    = DIR_19 / "19_wb_recharge.jpg"
OUT_19_WB_ET          = DIR_19 / "19_wb_et.jpg"
OUT_19_WB_DRAINAGE    = DIR_19 / "19_wb_drainage.jpg"
OUT_19_WB_LATERAL     = DIR_19 / "19_wb_lateral.jpg"
OUT_19_FLUX_MAP       = DIR_19 / "19_lateral_flux.jpg"
OUT_19_RESIDUAL_COMP  = DIR_19 / "19_residual_comparison.jpg"
OUT_19_STORAGE_MAP    = DIR_19 / "19_storage_change.jpg"
OUT_19_DEPTH_SUMMER   = DIR_19 / "19_depth_to_watertable.jpg"
OUT_19_FLOOD_FREQ     = DIR_19 / "19_flood_frequency.jpg"
OUT_19_WINTER_FLOOD   = DIR_19 / "19_winter_flooding.jpg"
OUT_19_THICKNESS_CSV  = DIR_19 / "19_thickness_surface.csv"
OUT_19_HEAD_MEAN_CSV  = DIR_19 / "19_head_surface_mean.csv"
OUT_19_WB_SUMMARY_CSV = DIR_19 / "19_water_balance_summary.csv"
# Scenario-viewer per-cluster Δh / ΔMSL5 summary table, written by
# compute_scenario_summary() (the same DIR_19 / "19_scenario_summary.csv"
# the script builds locally). Defined here 2026-05-27 so Script 26c can
# reference it canonically as paths.OUT_19_SCENARIO_SUMMARY.
OUT_19_SCENARIO_SUMMARY = DIR_19 / "19_scenario_summary.csv"
# Legacy aliases for file-store script compatibility
OUT_19_HEAD_SEASONAL  = OUT_19_HEAD_WINTER
OUT_19_BETA_FIELDS    = OUT_19_BETA1
OUT_19_WATER_BALANCE  = OUT_19_WB_RECHARGE
OUT_19_DEPTH_TO_WT    = OUT_19_DEPTH_SUMMER

# Script 20 — Spatial figures (paper)
OUT_20_RESIDUAL_D8          = DIR_20 / "20_residual_d8_comparison.png"
OUT_20_RESIDUAL_SSM         = DIR_20 / "20_residual_ssm.png"
OUT_20_SLOPE                = DIR_20 / "20_slope_gradient.png"
OUT_20_DRAWDOWN             = DIR_20 / "20_drawdown_propagation.png"
OUT_20_DRAWDOWN_NOHEAD      = DIR_20 / "20_drawdown_propagation_nohead.png"
OUT_20_DRAWDOWN_PERWELL     = DIR_20 / "20_drawdown_perwell.csv"      # per-well modelled drawdown dd_mm + dist_forest
OUT_20_REPORT_NUMBERS       = DIR_20 / "20_report_numbers.csv"        # §4.9 cited drawdown stats (λ + key wells)
OUT_20_RESIDUAL_PERWELL     = DIR_20 / "20_residual_perwell.csv"      # Fig 56 per-well SSM water-balance residual α
OUT_20_RESIDUAL_REPORT_NUMBERS = DIR_20 / "20_residual_report_numbers.csv"  # Fig 56 cited residual stats
OUT_20_MSL5_CHANGE_PERWELL  = DIR_20 / "20_msl5_change_perwell.csv"   # Fig 54 per-well MSL5 change (below-ground, raw)
OUT_20_MSL5_REPORT_NUMBERS  = DIR_20 / "20_msl5_report_numbers.csv"   # Fig 54 cited MSL5-change stats
OUT_20_COASTAL_EROSION      = DIR_20 / "20_coastal_erosion.png"
OUT_20_SLR_RESPONSE         = DIR_20 / "20_slr_response.png"
OUT_20_COASTAL_NET          = DIR_20 / "20_coastal_net_effect.png"
OUT_20_SCRAPE_DRAWDOWN      = DIR_20 / "20_scrape_drawdown.png"
OUT_20_SCRAPE_DRAWDOWN_NOHEAD = DIR_20 / "20_scrape_drawdown_nohead.png"
# Per-well scrape drawdown, the superposed-source field of plot_scrape_drawdown().
# Written so §4.9.6's contour claims can be checked against a committed output;
# the field had no CSV of any kind before 2026-08-20.
OUT_20_SCRAPE_DRAWDOWN_PERWELL = DIR_20 / "20_scrape_drawdown_perwell.csv"
# The scrape field's quoted quantities (Script 20 1.45.0, T-84): inferred cut depth,
# measured edge response, and reach to each DRAWDOWN_QUOTE_LEVELS_MM level.
OUT_20_SCRAPE_REPORT_NUMBERS = DIR_20 / "20_scrape_report_numbers.csv"
OUT_20_CLEARFELL_REPORT_NUMBERS = DIR_20 / "20_clearfell_gain_report_numbers.csv"   # T-84: clearfell gain map n / range
OUT_20_CLEARFELL_BASELINE_DRAWDOWN = DIR_20 / "20_clearfell_baseline_drawdown.png"
OUT_20_PUBLIC_PANEL         = DIR_20 / "20_public_drivers_panel.png"
OUT_20_NET_STATE_MAP        = DIR_20 / "20_net_state_map.png"
OUT_20_DRIVER_CHANGE        = DIR_20 / "20_driver_change_2005_2025.png"
OUT_20_DRIVER_CHANGE_20YR   = DIR_20 / "20_driver_change_20yr.png"       # Script 20 v1.32.0 — 20-yr SymLogNorm variant
OUT_20_CLEARFELL_GAIN       = DIR_20 / "20_clearfell_gain.png"
OUT_20_OBSERVED_CHANGE      = DIR_20 / "20_observed_change_2012_2026.png"
OUT_20_MSL5_CHANGE          = DIR_20 / "20_msl5_change_2017_2023.png"

# Script 21 — Forestry scenarios
OUT_21_HYDROGRAPH        = DIR_21 / "21_forestry_01_hydrograph.png"
OUT_21_HYDROGRAPH_CSV    = DIR_21 / "21_forestry_01_hydrograph.csv"
OUT_21_DISTRIBUTIONS     = DIR_21 / "21_forestry_02_distributions.png"
OUT_21_DISTRIBUTIONS_CSV = DIR_21 / "21_forestry_02_distributions_means.csv"
OUT_21_SCRAPING          = DIR_21 / "21_forestry_03_scraping_eras.png"
OUT_21_SCRAPING_CSV      = DIR_21 / "21_forestry_03_scraping_era_means.csv"
OUT_21_BACI_VIOLIN       = DIR_21 / "21_forestry_04_baci_zone_violin.png"
OUT_21_BACI_CSV          = DIR_21 / "21_forestry_04_baci_zone_means.csv"
OUT_21_SCENARIO_COMPARE  = DIR_21 / "21_forestry_05_scenario_comparison.jpg"
OUT_21_SCENARIO_CSV      = DIR_21 / "21_forestry_05_scenario_comparison.csv"
OUT_21_SUMMER_SCENARIO_CSV = DIR_21 / "21_forestry_06_summer_scenario.csv"
OUT_21_REPORT_NUMBERS    = DIR_21 / "21_report_numbers.csv"   # scenario head shifts and water-equivalents per scenario × cluster × season (Conclusion 7)

# Script 22 — SSM residuals and lag analysis (ridge-subsidy mechanistic test)
INT_22_RESIDUALS_WIDE    = OUT_DIR / "22_residuals_wide.csv"
INT_22_FITS_TABLE        = OUT_DIR / "22_model_b_fits.csv"
OUT_22_AR1_HIST          = DIR_22 / "22_01_ar1_histogram.png"
OUT_22_AR1_MAP           = DIR_22 / "22_02_ar1_spatial_map.png"
OUT_22_ALPHA_PHI_SCATTER = DIR_22 / "22_03_alpha_phi_scatter.png"
OUT_22_EXAMPLE_SERIES    = DIR_22 / "22_04_example_residuals_by_cluster.png"
INT_22_SSM_RESID_INFERENCE = DIR_22 / "22_05_ssm_residual_autocorrelation.csv"
INT_22_SSM_CLUSTER_INFERENCE = DIR_22 / "22_06_ssm_cluster_mean_inference.csv"

# Script 23 — Ridge-recharge lag hypothesis test
INT_23_RESIDUALS_WIDE    = OUT_DIR / "23_residuals_extended_wide.csv"
INT_23_FITS_TABLE        = OUT_DIR / "23_ridge_lag_fits.csv"
OUT_23_CCF_HEADLINE      = DIR_23 / "23_01_ccf_headline_ridge_wells.png"
OUT_23_LAG_VS_DISTANCE   = DIR_23 / "23_02_peak_lag_vs_ridge_distance.png"
OUT_23_LAG_MAP           = DIR_23 / "23_03_peak_lag_spatial_map.png"
OUT_23_BETAS_BY_CLUSTER  = DIR_23 / "23_04_b10_b11_by_cluster.png"
OUT_23_TEST_SUMMARY      = DIR_23 / "23_05_hypothesis_test_summary.txt"

# Script 24 — Seasonal residual diagnostic
INT_24_CLIMATOLOGY_TABLE  = OUT_DIR / "24_residual_climatology.csv"
OUT_24_CLIMATOLOGY_PANELS = DIR_24 / "24_01_climatology_panels_by_cluster.png"
OUT_24_AMPLITUDE_MAP      = DIR_24 / "24_02_seasonal_amplitude_map.png"
OUT_24_SUN_CORR_SCATTER   = DIR_24 / "24_03_sun_residual_correlation.png"
OUT_24_PHASE_BARPLOT      = DIR_24 / "24_04_phase_by_cluster.png"
OUT_24_SUMMARY            = DIR_24 / "24_05_diagnostic_summary.txt"

# Script 25 — Coastal-retreat gradient analysis (Phase 12)
OUT_25_FIT_PARAMETERS     = DIR_25 / "25_01_panel_fit_parameters.csv"
OUT_25_PER_WELL_SLOPES    = DIR_25 / "25_02_per_well_summer_min_slopes.csv"
OUT_25_CLUSTER_PARTITION  = DIR_25 / "25_03_cluster_partition.csv"
OUT_25_BACI_CORROBORATION = DIR_25 / "25_04_baci_corroboration.csv"
# Per-control-well breakdown of the rows in 25_04: every control tier's
# members carried through the same comparison individually, so a reader can
# judge how much of a tier verdict rests on the tier mean.
OUT_25_BACI_TIER_SPREAD   = DIR_25 / "25_04b_baci_corroboration_spread.csv"
OUT_25_FIT_DIAGNOSTIC     = DIR_25 / "25_05_fit_diagnostic.jpg"
OUT_25_FIT_DIAGNOSTIC_A   = DIR_25 / "25_05a_gradient_fits.jpg"   # panel (a) alone, Paper C Fig 3 (J-33)
OUT_25_BACI_CHART         = DIR_25 / "25_06_baci_corroboration_chart.jpg"
OUT_25_CLUSTER_DECOMP_FIG = DIR_25 / "25_07_cluster_decomposition.png"
OUT_25_REPORT_NUMBERS     = DIR_25 / "25_report_numbers.csv"
# Spring-mean (MAM) siblings + summer-vs-spring comparison, v1.5.0 (2026-08-13).
# The panel fit / gradient is all-season (metric-independent, the headline); the
# spring branch reuses it and differs only in per-well metric and the Script 14
# observed-centroid CSV. 25_04 is metric-independent and is NOT re-emitted.
OUT_25_PER_WELL_SLOPES_SPRING   = DIR_25 / "25_02_per_well_spring_mean_slopes.csv"
OUT_25_CLUSTER_PARTITION_SPRING = DIR_25 / "25_03_cluster_partition_spring.csv"
OUT_25_FIT_DIAGNOSTIC_SPRING    = DIR_25 / "25_05_fit_diagnostic_spring.jpg"
OUT_25_CLUSTER_DECOMP_FIG_SPRING = DIR_25 / "25_07_cluster_decomposition_spring.png"
OUT_25_SPRING_VS_SUMMER_CSV     = DIR_25 / "25_08_spring_vs_summer_comparison.csv"
OUT_25_SPRING_VS_SUMMER_FIG     = DIR_25 / "25_08_spring_vs_summer_comparison.png"
OUT_25_SEASON_INTERACTION       = DIR_25 / "25_09_season_interaction_test.csv"
# Cluster-attribution rebuild (Script 25 v1.6.0): the composition diagnostic
# that explains the far-field background as a record-length artefact, and the
# matched-window refit, which is REPORTED ONLY and is not adopted anywhere.
OUT_25_RECORD_LENGTH_COMPOSITION        = DIR_25 / "25_10_record_length_composition.csv"
OUT_25_RECORD_LENGTH_COMPOSITION_SPRING = DIR_25 / "25_10_record_length_composition_spring.csv"
OUT_25_MATCHED_WINDOW_SENS              = DIR_25 / "25_11_matched_window_sensitivity.csv"
OUT_25_WINDOW_SWEEP                     = DIR_25 / "25_12_window_sweep.csv"
OUT_25_WINDOW_SWEEP_FIG                 = DIR_25 / "25_12_window_sweep.png"
# Fixed-length rolling-window sweep (Script 25 v1.13.0). 25_12 moves the window
# start with the end pinned, so position and length are confounded; 25_13 holds
# the length fixed and slides the whole window, at each length in
# config.ROLLING_WINDOW_YEARS.
OUT_25_ROLLING_WINDOW                   = DIR_25 / "25_13_rolling_window.csv"
OUT_25_ROLLING_WINDOW_FIG               = DIR_25 / "25_13_rolling_window.png"

# 25_14 — whether the fitted coastal gradient can be applied to individual wells
# as a correction: BACI-tier membership of the fit panel, the dispersion of
# per-well trend about the fitted profile, and the differential the profile
# predicts between the impact zone and each control tier. Emitted per metric,
# because the per-well slopes it reads are a seasonal quantity.
OUT_25_CORRECTION_DIAGNOSTIC            = DIR_25 / "25_14_correction_diagnostic.csv"
OUT_25_CORRECTION_DIAGNOSTIC_SPRING     = DIR_25 / "25_14_correction_diagnostic_spring.csv"

# 25_15 — the climate-covariate specification range (W136). The published fit
# uses the cumulative water balance; this refits the SAME forest-free
# linear-capped specification against a family of decayed-memory alternatives
# and against the SSM's own forward recursion, so the spread of delta_0 and L
# ACROSS covariate choices is a committed number rather than a session
# computation. Under D-006 a sensitivity is citable only once it is a pipeline
# output, and the banded wording in the Methods Supplement was cited from a
# working note that no script could regenerate.
OUT_25_COVARIATE_SPEC_RANGE             = DIR_25 / "25_15_covariate_specification_range.csv"
# Leave-one-out leverage of delta_0 on the headline panel (D-046 requires the
# ceh3 sensitivity to be stated wherever delta_0 is quoted; a number can only be
# quoted from a committed CSV). One row per headline-panel well.
OUT_25_DELTA0_LOO                       = DIR_25 / "25_16_delta0_leave_one_out.csv"
OUT_25_DELTA0_LOO_FIG                   = DIR_25 / "25_16_delta0_leave_one_out.png"
# Paper C (Martin 2026-11-25): the decline split by distance from the shore, the before/after-2011 test of the
# headline specification, and the breach tests (step vs trend per well; drainage change about the step).
OUT_25_DISTANCE_BANDS                   = DIR_25 / "25_17_distance_band_decomposition.csv"
OUT_25_DISTANCE_BANDS_SPRING            = DIR_25 / "25_17c_distance_band_decomposition_spring.csv"  # 2026-11-30: the mean spring level
OUT_25_DISTANCE_BANDS_FIG               = DIR_25 / "25_35_distance_bands.png"      # 2026-12-03 (J-42): the bands as a graph (b0064)
OUT_25_DISTANCE_BAND_WELLS              = DIR_25 / "25_17b_distance_band_wells.csv"
OUT_25_DISTANCE_BAND_SERIES             = DIR_25 / "25_18_distance_band_series.csv"
OUT_25_DISTANCE_BAND_FIG                = DIR_25 / "25_19_distance_bands.png"
OUT_25_SPLIT_2011                       = DIR_25 / "25_20_split_2011.csv"
OUT_25_STEP_VS_TREND                    = DIR_25 / "25_21_step_vs_trend.csv"
OUT_25_DRAINAGE_CHANGE                  = DIR_25 / "25_22_drainage_change.csv"
OUT_25_FALL_PER_WELL                    = DIR_25 / "25_23_fall_decomposition.csv"        # 2026-11-30: per-well 2009 fall, own-model free run
OUT_25_FALL_BANDS                       = DIR_25 / "25_24_fall_by_distance_band.csv"
OUT_25_FALL_RESIDUAL                    = DIR_25 / "25_25_fall_residual_monthly.csv"     # observed minus free run; near_minus_far_m (Script 40 reads it)
OUT_25_FALL_MEMORY_COVARIATE            = DIR_25 / "25_26_memory_covariate_fit.csv"      # the headline panel fit with a per-well memory covariate
OUT_25_SCRAPE_FREE_SPLIT                = DIR_25 / "25_27_post2011_without_scrape_wells.csv"  # D-344's test in the pipeline
OUT_25_FALL_FIG                         = DIR_25 / "25_28_fall_excess_and_timing.png"     # Paper C Figures 3-4
OUT_25_FALL_WINDOWS                     = DIR_25 / "25_29_fall_window_sensitivity.csv"   # 2026-11-30: the fall on other windows, incl. all wells wet
OUT_25_REF_CHECK                        = DIR_25 / "25_30_reference_check.csv"           # 2026-11-30: is an inland reference coast-affected?
OUT_25_SOURCE_MODELS                    = DIR_25 / "25_31_drawdown_source_models.csv"     # 2026-11-30: where the 2009 drawdown came from
OUT_25_SOURCE_GRID                      = DIR_25 / "25_31b_drawdown_source_grid.csv"      # 2026-11-30: the free-point source grid
OUT_25_SOURCE_WELLS                     = DIR_25 / "25_31c_drawdown_source_wells.csv"     # 2026-11-30: per-well excess and arrival
OUT_25_SOURCE_FIG                       = DIR_25 / "25_32_drawdown_source.png"            # 2026-11-30: the source test, mapped
OUT_25_RECHARGE_SHIFT                   = DIR_25 / "25_33_recharge_shift.csv"             # 2026-11-30: beta_1 before and after the fall
OUT_25_RECHARGE_FIG                     = DIR_25 / "25_34_recharge_shift.png"             # 2026-11-30: its figure


# --- Script 39: SSM hindcast against the 1989-96 CCW record (standalone) -------
# The CCW block is a RAW input: no pipeline step produces it. Script 39 is the
# documented exception, in the same class as Scripts 09/10 for the BACI and
# Script 24 for sunshine hours.
CCW_DEPTHS   = DATA_DIR / "ccw_1989_1996_depths.csv"
CCW_CODE_MAP = DATA_DIR / "ccw_1989_1996_code_map.csv"
DATA_CCW_SIMILARITY_MARTIN = DATA_DIR / "ccw_similarity_groups_martin.csv"   # Martin's CCW chart groups (Script 51, D-275)
# Ranwell (1959) water-table data recovered from Figs 2, 4 and 7 - raw inputs of
# Script 44 (D-145; provenance in data/RANWELL_PROVENANCE.md).
RANWELL_LEVELS          = DATA_DIR / "ranwell_1951_53_water_levels.csv"
MIDAS_RAIN_DIR          = DATA_DIR / "midas_rain"   # Met Office MIDAS Open daily rain gauges (E8d, D-234)
WU_IANGLESE3            = DATA_DIR / "wu_ianglese3_daily.csv"   # the author's weather station at Newborough village (D-278)
NEWBOROUGH_STATION_2000_08 = DATA_DIR / "newborough_station_2000_08_daily.csv"   # the same station's own logger files, October 2000 to February 2008
MIDAS_GAUGES_MONTHLY    = MIDAS_RAIN_DIR / "gauges_monthly_v202607.csv"    # tools/midas_monthly.py (SQ-24)
COAST_NW_WALES          = DATA_DIR / "geo" / "coast_nw_wales_ne10m.geojson"          # Natural Earth, public domain; Script 48j's map
MIDAS_GAUGES_STATIONS   = MIDAS_RAIN_DIR / "gauges_stations_v202607.csv"
DATA_TIDES_HOLYHEAD     = DATA_DIR / "tides" / "holyhead"   # BODC processed 15-min Holyhead files (Script 40 1.10.0; may be absent)
DATA_TIDES_BARMOUTH     = DATA_DIR / "tides" / "barmouth"   # BODC processed 15-min Barmouth files (Script 40 1.11.0; may be absent)
DATA_WAVES_ERA5         = DATA_DIR / "waves" / "era5_waves_frontage_hourly.csv.gz"   # ERA5 hourly waves, 53.0 N 4.5 W (Script 40 1.11.0; data/WAVES_PROVENANCE.md)
MIDAS_WEATHER_DIR       = DATA_DIR / "midas_weather" / "valley_01145"   # MIDAS Open hourly weather + radiation, Valley (E13, D-273)
RANWELL_RANGES          = DATA_DIR / "ranwell_1951_53_monthly_ranges.csv"
RANWELL_PARC_MAWR_RAIN  = DATA_DIR / "ranwell_1950_53_parc_mawr_rain.csv"
RANWELL_EPOCH_CANDIDATES = DATA_DIR / "ranwell_epoch_candidates.csv"   # E11: literature sizing of the candidates (D-261)
# Canopy state in 1989 and felling year per well, from site history. Optional:
# Script 39 emits blank columns without it. The modern in_forest flag cannot
# stand in for this — several of these wells were felled between the two epochs.
CANOPY_HISTORY = DATA_DIR / "canopy_history.csv"
DATA_FOREST_GROUND_PREP = DATA_DIR / "forest_ground_prep.csv"   # ground preparation before planting, per well (Martin, verbal, 2026-09-29)

DIR_39 = OUT_DIR / "39_ccw_hindcast"
OUT_39_PER_WELL           = DIR_39 / "39_01_hindcast_per_well.csv"
OUT_39_SERIES             = DIR_39 / "39_02_hindcast_series.csv"
OUT_39_BETA1_SENSITIVITY  = DIR_39 / "39_03_beta1_sensitivity.csv"
OUT_39_FIG                = DIR_39 / "39_04_hindcast.png"
OUT_39_FIG_OPEN           = DIR_39 / "39_04_hindcast_open_ground.png"   # Paper M: the open-ground wells alone
OUT_39_FIG_FOREST         = DIR_39 / "39_04_hindcast_forest_link.png"   # Paper M: the wells with a forest link
OUT_39_FULL_SITE          = DIR_39 / "39_05_full_hindcast_site.csv"
OUT_39_FULL_DECADAL       = DIR_39 / "39_06_full_hindcast_decadal.csv"
OUT_39_FULL_FIG           = DIR_39 / "39_07_full_hindcast.png"
OUT_39_REPORT_NUMBERS     = DIR_39 / "39_report_numbers.csv"   # quoted statistics (1.4.0, T-84)
OUT_39_FIT_WINDOW_FIG    = DIR_39 / "39_09_fit_windows.png"
OUT_39_FIT_WINDOWS        = DIR_39 / "39_08_fit_window_scorecard.csv"  # J-6, 2026-11-08:
# both model forms scored against the 1989-96 record from each of three fitting windows
# (comparison / pre2018 / whole), per well and pooled. Answers "does the fitting window
# change the hindcast?" with a number instead of a caveat.
OUT_39_THREE_FORMS        = DIR_39 / "39_10_three_forms_per_well.csv"  # D-332 (J-9 phase 2a):
# per CCW well, Model A at 3.7 m, Model A at mean high water and Model B against 1989-96,
# with dry months scored (a prediction above the pipe base in a dry month is an error).

# --- Script 40 — shoreline-retreat measurement ---------------------------------
DIR_40 = OUT_DIR / "40_shoreline_retreat"
OUT_40_EPOCH_SERIES    = DIR_40 / "40_01_epoch_series.csv"
OUT_40_NORMALS         = DIR_40 / "40_02_normals.csv"
OUT_40_CONTROL         = DIR_40 / "40_03_control.csv"
OUT_40_GENERALISATION  = DIR_40 / "40_04_generalisation.csv"
OUT_40_DTM_PROFILE     = DIR_40 / "40_05_dtm_profile.csv"
OUT_40_SENSITIVITY     = DIR_40 / "40_06_coastal_sensitivity.csv"
# The storm-pair measurement. NOT an epoch interval and deliberately not in the
# epoch series file: an 0.55-year displacement sitting in a table of rates is an
# invitation to divide it by its interval, which is the one thing this
# measurement must never carry (D-098). Numbered 07 because 05 and 06 are taken;
# the spec called it 40_05 before those existed.
OUT_40_STORM_PAIR      = DIR_40 / "40_07_storm_pair.csv"
OUT_40_REPORT_NUMBERS  = DIR_40 / "40_report_numbers.csv"
OUT_40_STORM_WINTERS   = DIR_40 / "40_09_storm_winters.csv"   # 1.10.0: onshore gales per July-June winter
OUT_40_SEA_LEVEL                        = DIR_40 / "40_12_holyhead_sea_level.csv"        # 2026-11-30: Script 40 1.13.0
OUT_40_STORM_EXCESS                     = DIR_40 / "40_13_storm_vs_near_shore_excess.csv"
OUT_40_SEA_LEVEL_MONTHLY                = DIR_40 / "40_12b_holyhead_monthly.csv"
OUT_40_STORM_EVENTS    = DIR_40 / "40_10_storm_events.csv"    # 1.10.0: days with an onshore mean >= 40 kt

# ── Script 41 — canopy and forest cover from the dated aerial series ──────────
# The IMAGERY IS NOT IN THE REPOSITORY BY DEFAULT. It is screen capture of a
# licensed basemap, and D-081 already settled the shape of that question for the
# historic OS scan: the source stays out, the attribution travels with the
# derived product. AERIAL_DIR is therefore a location, not a promise — Script 41
# skips with a notice when it is empty, exactly as the pipeline skips when any
# optional input is absent, so a clone without the imagery still runs.
AERIAL_DIR      = DATA_GEO_DIR
AERIAL_MANIFEST = AERIAL_DIR / "aerial_manifest.csv"

DIR_41 = OUT_DIR / "41_canopy_cover"
OUT_41_INDEX          = DIR_41 / "41_01_canopy_index.csv"
OUT_41_CHANGE         = DIR_41 / "41_02_change_events.csv"
OUT_41_REGISTRATION   = DIR_41 / "41_03_registration.csv"
OUT_41_SERIES_FIG     = DIR_41 / "41_04_canopy_series.png"
OUT_41_TRAJECTORY_FIG = DIR_41 / "41_05_canopy_trajectory.png"
OUT_41_REPORT_NUMBERS = DIR_41 / "41_report_numbers.csv"
OUT_41_WELL_CANOPY      = DIR_41 / "41_06_canopy_at_wells.csv"
OUT_41_WELL_CANOPY_TEST = DIR_41 / "41_07_canopy_vs_coefficients.csv"
OUT_41_WELL_CANOPY_FIG  = DIR_41 / "41_08_beta2_elevation_canopy.png"

# Script 43 - Ranwell (1959) historical water-table sites, georeferenced (W95)
DIR_43 = OUT_DIR / "43_ranwell"
OUT_43_SITES          = DIR_43 / "43_01_ranwell_sites.csv"
OUT_43_NEAREST        = DIR_43 / "43_02_nearest_well.csv"
OUT_43_DIAGNOSTIC     = DIR_43 / "43_03_registration_diagnostic.csv"
OUT_43_OVERLAY        = DIR_43 / "43_04_overlay.png"
OUT_43_VECTOR         = DIR_43 / "43_05_ranwell_sites.geojson"
OUT_43_FLOORS         = DIR_43 / "43_06_slack_floors.geojson"
OUT_43_FLOOR_STATS    = DIR_43 / "43_03b_slack_floors.csv"
OUT_43_WELL_BASINS    = DIR_43 / "43_07_modern_well_basins.csv"
OUT_43_REPORT_NUMBERS = DIR_43 / "43_report_numbers.csv"

# Script 44 - Ranwell's 1951-53 record against the modern network and the SSM hindcast (D-145)
DIR_44 = OUT_DIR / "44_ranwell_hindcast"
OUT_44_READINGS       = DIR_44 / "44_01_ranwell_readings.csv"
OUT_44_RANGES         = DIR_44 / "44_02_ranwell_monthly_ranges.csv"
OUT_44_SERIES         = DIR_44 / "44_03_hindcast_series.csv"
OUT_44_METRICS        = DIR_44 / "44_04_hindcast_metrics.csv"
OUT_44_LEVEL_CHANGE   = DIR_44 / "44_05_level_change.csv"
OUT_44_CLIMATE_CHECK  = DIR_44 / "44_06_climate_check.csv"
OUT_44_HINDCAST_FIG   = DIR_44 / "44_07_hindcast.png"
OUT_44_HINDCAST_REPORT_FIG = DIR_44 / "44_07b_hindcast_report.png"   # caption-free render for report10
OUT_44_HINDCAST_PAPER_FIG  = DIR_44 / "44_07c_hindcast_paper.png"    # 2026-12-07: Paper M render, the 50_56 style (observed black, fitted-floor model green)
OUT_44_CHANGE_FIG     = DIR_44 / "44_08_level_change.png"
OUT_44_SLACK_FLOOR_DATUM = DIR_44 / "44_09_slack_floor_datum.csv"   # Q4 (T-71): floors against the water table
OUT_44_SLACK_FLOOR_FIG   = DIR_44 / "44_09_slack_floor_datum.png"
OUT_44_FOREST_FLOOR      = DIR_44 / "44_10_forest_floor_excess.csv"   # Q5 (T-72): the forest wells' excess
OUT_44_FOREST_FIG        = DIR_44 / "44_10_forest_floor_excess.png"
OUT_44_REPORT_NUMBERS = DIR_44 / "44_report_numbers.csv"

# ── Scripts 45 & 46 — the Sentinel wet-area model (T-40, D-178) ──────────────
# The externally-derived committed inputs of the wet-area line live under
# data/sentinel/. A re-runner pulls the Copernicus scenes listed in the manifest
# and regenerates two_class_series.csv + cell_thresholds.npz via
# tools/sentinel_wet_floor.py; well_fit.csv and hindcast_monthly.csv are phase-27
# products the feed's mode block and Step 45's SSM drive read. input_provenance
# hashes all five as raw inputs.
DATA_SENTINEL_DIR         = DATA_DIR / "sentinel"
SENTINEL_TWO_CLASS_SERIES = DATA_SENTINEL_DIR / "two_class_series.csv"
SENTINEL_CELL_THRESHOLDS  = DATA_SENTINEL_DIR / "cell_thresholds.npz"
SENTINEL_SCENE_MANIFEST   = DATA_SENTINEL_DIR / "sentinel_scene_manifest.csv"
SENTINEL_WELL_FIT         = DATA_SENTINEL_DIR / "well_fit.csv"
SENTINEL_HINDCAST_MONTHLY = DATA_SENTINEL_DIR / "hindcast_monthly.csv"
SENTINEL_FOREST_SERIES    = DATA_SENTINEL_DIR / "forest_two_class_series.csv"   # T-78 diagnostic (--forest): per scene x forest polygon; no step reads it
SENTINEL_FOREST_CELL_THRESHOLDS = DATA_SENTINEL_DIR / "forest_cell_thresholds.npz"   # T-78 diagnostic (--forest): per cell, by polygon; no step reads it
SENTINEL_S1_MANIFEST      = DATA_SENTINEL_DIR / "s1_scene_manifest.csv"        # T-94 diagnostic: the S1 scenes read (STAC id, orbit, sha256)
SENTINEL_S1_CALIBRATION   = DATA_SENTINEL_DIR / "s1_calibration.csv"           # T-94 diagnostic: the radar signature of the S2 classes and the chosen thresholds
SENTINEL_S1_SERIES        = DATA_SENTINEL_DIR / "s1_two_class_series.csv"      # T-94 diagnostic: per S1 scene, the class areas and h_scene
SENTINEL_S1_CELL_THRESHOLDS = DATA_SENTINEL_DIR / "s1_cell_thresholds.npz"     # T-94 diagnostic: per cell switching levels from the S1 stack
SENTINEL_S1_FOREST_SERIES = DATA_SENTINEL_DIR / "s1_forest_series.csv"         # T-94 diagnostic: per S1 scene x forest polygon (closed pine included)
# True-colour crops of a few of those scenes for the film (tools/sentinel_thumbs.py).
# Display only: nothing is fitted from them.
SENTINEL_THUMBS_DIR       = DATA_SENTINEL_DIR / "thumbs"
SENTINEL_THUMBS_MANIFEST  = SENTINEL_THUMBS_DIR / "thumbs_manifest.csv"

# Step 45 — the fit and the SSM drive. Default tier; DIR_45 is self-created by
# the script (the DIR_43 / DIR_44 / DIR_47 rule) rather than in make_all_dirs.
DIR_45 = OUT_DIR / "45_wet_area"
OUT_45_MODEL          = DIR_45 / "45_01_wet_area_model.csv"
OUT_45_MODEL_FIG      = DIR_45 / "45_01_wet_area_model.png"
OUT_45_MODEL_AXES     = DIR_45 / "45_01_wet_area_model_axes.json"      # axes box + limits (Script 47 callouts)
OUT_45_SSM_CURVES     = DIR_45 / "45_02_ssm_through_nir_curves.csv"
OUT_45_SSM_CURVES_FIG = DIR_45 / "45_02_ssm_through_nir_curves.png"
OUT_45_SSM_CURVES_AXES = DIR_45 / "45_02_ssm_through_nir_curves_axes.json"
OUT_45_REPORT_NUMBERS = DIR_45 / "45_report_numbers.csv"   # study area, fit R², out-of-sample R²/n/ratio (E16)
OUT_45_SWITCHING_LEVELS_MAP = DIR_45 / "45_03_switching_levels_map.png"   # T-77: per-cell switching levels, wet floor and open water
# 1.46.0: the film copies (Script 47 1.6.0) - the same figures with the slide ground as their margin
OUT_45_MODEL_FIG_FILM      = DIR_45 / "45_01_wet_area_model_film.png"
OUT_45_SSM_CURVES_FIG_FILM = DIR_45 / "45_02_ssm_through_nir_curves_film.png"
OUT_45_SWITCHING_LEVELS_MAP_FILM = DIR_45 / "45_03_switching_levels_map_film.png"
FIGURE_MAP = ROOT_DIR / "tools" / "figure_map.csv"   # report figure number <- source image (Script 47 figure slides)
OUT_45_PHASE_HYSTERESIS     = DIR_45 / "45_04_phase_hysteresis.csv"       # T-77: wetting-vs-drying phase term and the scene-month rain term, per class

# ── Script 47 — the century hindcast film (T-39, D-178) ──────────────────────
# Display tier, on demand only. DIR_47 is NOT mkdir'd here: the directory is
# created by the script when it runs, so a clone that never renders the film
# does not carry an empty folder (the DIR_43 / DIR_44 rule, paths 1.16.2).
DIR_47 = OUT_DIR / "47_hindcast_film"
OUT_47_LEVEL_MONTHLY   = DIR_47 / "47_01_hindcast_level_monthly.csv"
OUT_47_CALIBRATION     = DIR_47 / "47_02_calibration.csv"
OUT_47_QUANTILE_MAP    = DIR_47 / "47_02_quantile_map.csv"
OUT_47_PRESENTATION    = DIR_47 / "47_03_hindcast_presentation.mp4"   # tracked
OUT_47_FILM            = DIR_47 / "47_03_hindcast_film.mp4"           # gitignored
OUT_47_CAVEATS         = DIR_47 / "47_05_frame_caveats.txt"
OUT_47_BACKGROUND      = DIR_47 / "47_00_background_2021-04-04.png"
OUT_47_FREE_RUN_FIG    = DIR_47 / "47_06_free_run_vs_wells.png"   # the weather-only run against the wells (slide 1)
OUT_47_FREE_RUN_PAPER_FIG = DIR_47 / "47_06b_free_run_vs_wells_paper.png"   # 2026-12-07: the same, paper style (white ground, 50_56 colours), English only
OUT_47_REPORT_NUMBERS  = DIR_47 / "47_report_numbers.csv"   # T-129: the film's bound numbers (the wet-decade ratio)

# ── Script 47c — depth to the water table at its wettest and driest (2026-12-31) ──
DIR_47C = OUT_DIR / "47c_depth_to_water"
OUT_47C_WELLS          = DIR_47C / "47c_01_wells.csv"                 # one row per well: DEM against survey, levels, depths, leave-one-out misses, used or not
OUT_47C_GRID           = DIR_47C / "47c_02_sentinel_grid_10m.tif"     # ten named bands on config.WET_AREA_GRID, cell for cell with data/sentinel/cell_thresholds.npz
OUT_47C_DEPTH_WET      = DIR_47C / "47c_03_depth_wettest_2m.tif"      # whole centimetres
OUT_47C_DEPTH_DRY      = DIR_47C / "47c_04_depth_driest_2m.tif"
OUT_47C_FIG_DEPTH      = DIR_47C / "47c_05_depth_wettest_and_driest.png"
OUT_47C_FIG_DROP       = DIR_47C / "47c_06_wettest_less_driest.png"
OUT_47C_REPORT_NUMBERS = DIR_47C / "47c_report_numbers.csv"

# ── Script 47d — the depth to water against the Sentinel wet cells (2026-12-31, SQ-35) ──
DIR_47D = OUT_DIR / "47d_sentinel_depth"
OUT_47D_SCORES         = DIR_47D / "47d_01_scores.csv"          # one row per measure: AUC and rank correlation with intervals
OUT_47D_CLASSES        = DIR_47D / "47d_02_wet_share_by_depth.csv"
OUT_47D_FIG            = DIR_47D / "47d_03_depth_against_sentinel.png"
OUT_47D_AERIAL         = DIR_47D / "47d_04_aerial_check.csv"      # after the test: each class of cell against the March 2021 flood outlines
OUT_47D_FIG_AERIAL     = DIR_47D / "47d_05_aerial_check.png"
OUT_47D_REPORT_NUMBERS = DIR_47D / "47d_report_numbers.csv"

# ── Script 48 — the Pastas cross-check of the per-well SSM (2026-09-24) ──────
# Analytical tier, default. Created by the script when it runs (the DIR_43/44/47 rule).
DIR_48 = OUT_DIR / "48_pastas_crosscheck"
OUT_48_PER_WELL       = DIR_48 / "48_01_pastas_per_well.csv"     # Pastas (no noise / AR1) beside Model B and Model A, per well
OUT_48_AGREEMENT      = DIR_48 / "48_02_pastas_agreement.csv"    # r, rho, median ratio per fit x model x quantity x group
OUT_48_SYNTHETIC      = DIR_48 / "48_03_synthetic_recovery.csv"  # the unit conversion checked on SSM-generated wells
OUT_48_FIG            = DIR_48 / "48_01_pastas_vs_ssm.png"
OUT_48_FIG_PM             = DIR_48 / "48_01_pastas_vs_ssm_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_48_REPORT_NUMBERS = DIR_48 / "48_report_numbers.csv"
OUT_48_WELLSETS       = DIR_48 / "48_06_wellset_summary.csv"  # D-362: per-well medians by land cover and named forest set (Paper M)
OUT_48_MODEL_AB       = DIR_48 / "48_04_model_a_b_diagnostics.csv"  # split-sample, model-free memory, identification, loss partition (D-217)
OUT_48_SPLIT_FREE_RUN_FIG = DIR_48 / "48_07_split_free_run.png"        # D-373: Paper M v1_71 Figure 2 - fitted before MODEL_AB_SPLIT_DATE, run free after, TLM / Model A / Model B
OUT_48_SPLIT_FREE_RUN     = DIR_48 / "48_07_split_free_run_wells.csv"  # D-373: the figure's wells, models and out-of-sample NSE
OUT_48_SITE_MAP           = DIR_48 / "48_08_site_map.png"   # D-362: Paper M v1_73 Figure 1 - the wells by group, the 2017 clearfell, the 1989-96 wells, Ranwell's three sites
OUT_48_SITE_MAP_PM        = DIR_48 / "48_08_site_map_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_48_RECORD_CHART       = DIR_48 / "48_11_well_records.png"   # Paper M v1_119 Figure 2: each reference well's monthly record, 2010 to the cutoff, by well group
OUT_48_RECORD_CHART_PM    = DIR_48 / "48_11_well_records_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_48_RECORDS            = DIR_48 / "48_11_well_records.csv"   # its per-well rows: first month read, months read, months read before the split
OUT_48_WATER_BUDGET_FIG   = DIR_48 / "48_12_water_budget.png"   # Paper M v1_119: rainfall less PET over the observed levels and the water budget's free run, 2010 to the cutoff
OUT_48_GRAPHICAL_ABSTRACT_FIG4 = DIR_48 / "50_63b_graphical_abstract_fig4.png"   # Script 48 1.43.0: graphical-abstract candidate B, 48_12 (Paper M Figure 4) simplified, landscape, site-free; a submission file, in no ODT
OUT_48_WATER_BUDGET       = DIR_48 / "48_12_water_budget.csv"   # its series
OUT_48_OPEN_DUNE_MEAN_1930_FIG = DIR_48 / "48_13_open_dune_mean_1930.png"   # Script 48 1.37.0: the open-dune wells' mean observed level against the mean free runs of the four forms from 1930
OUT_48_PERIODS_FIG = DIR_48 / "48_13c_long_record_periods.png"   # Paper M: 48_13 under the climate record, the periods of the record marked
OUT_48_OPEN_DUNE_MEAN_1930     = DIR_48 / "48_13_open_dune_mean_1930.csv"   # its monthly means, wells counted and each form's start
OUT_48_DATA_SOURCES       = DIR_48 / "48_09_data_sources.csv"   # Paper M Table 1: each record's period and well count (Script 48 1.27.0)
OUT_48_OUDIN              = DIR_48 / "48_10_pet_oudin.csv"   # Oudin et al. (2005) PET against Thornthwaite: the split test and the UKCP18 summer fall under each, by well set (Script 48 1.31.0)
OUT_48_OUDIN_MONTHLY      = DIR_48 / "48_10_pet_oudin_monthly.csv"   # the two PET series month by month, 1930 on (Script 48 1.31.0)
OUT_48_OUDIN_FIG          = DIR_48 / "48_10_pet_oudin.png"   # their monthly climatology (Script 48 1.31.0)
OUT_48_FLOOR_DEPTH        = DIR_48 / "48_14_floor_depth.csv"   # Script 48 1.40.0: the fixed-floor model refitted at every floor depth - median and quartiles over wells of NSE, R2, beta_3 and drainage, by basis and depth (Paper M Section 3.2's figure)
OUT_48_FLOOR_DEPTH_WELLS  = DIR_48 / "48_14_floor_depth_wells.csv"   # its per-well rows: well x basis x floor depth, with the fitted floor's zero-drainage depth and the range of levels read
OUT_48_FLOOR_DEPTH_FIG    = DIR_48 / "48_14_floor_depth.png"   # the figure: in-sample NSE and computed drainage against floor depth, 3.7 m and the fitted floor's zero-drainage depth marked
OUT_48_FLOOR_DEPTH_FIG_PM = DIR_48 / "48_14_floor_depth_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_48_SPLIT_CENSORED     = DIR_48 / "48_15_split_censored.csv"   # Script 48 1.45.0 (D-281, Martin's "(b)"): the split test with the dry months of the training side censored (fit_ssm dry_bound=), scored on the read months as published; per well and direction, Models A and B

# Script 50 — what the record length decides (D-222)
# J-15 (T-208, 2026-11-24): Script 50 split into the suite 50a-50e, one output folder per step. Every OUT_50_*
# constant keeps its name and its file name; only its folder moves. DIR_50 and OUT_50_REPORT_NUMBERS retire.
DIR_50A = OUT_DIR / "50a_record_length"
DIR_50B = OUT_DIR / "50b_datum_bases"
DIR_50C = OUT_DIR / "50c_transfer"
DIR_50D = OUT_DIR / "50d_two_stores"
DIR_50E = OUT_DIR / "50e_drier_epochs"
OUT_50A_REPORT_NUMBERS = DIR_50A / "50a_report_numbers.csv"
OUT_50B_REPORT_NUMBERS = DIR_50B / "50b_report_numbers.csv"
OUT_50C_REPORT_NUMBERS = DIR_50C / "50c_report_numbers.csv"
OUT_50D_REPORT_NUMBERS = DIR_50D / "50d_report_numbers.csv"
OUT_50E_REPORT_NUMBERS = DIR_50E / "50e_report_numbers.csv"
OUT_50_PER_WELL       = DIR_50A / "50_01_record_length_per_well.csv"   # well x form x experiment x L x placement
OUT_50_BY_CLUSTER     = DIR_50A / "50_02_record_length_by_cluster.csv" # medians and p10/p90 by cluster
OUT_50_CCW            = DIR_50A / "50_03_ccw_hindcast_by_length.csv"   # the CCW 1989-96 hindcast at each L
OUT_50_STABLE         = DIR_50A / "50_05_stable_length_per_well.csv"   # each well's stable length, in months and mean-reversion times
OUT_50_FIG            = DIR_50A / "50_04_record_length.png"
OUT_50_FIG_PAPER      = DIR_50A / "50_06_record_length_paper.png"   # Script 50a 1.14.0: Paper M Section 4.3's figure, cluster-free
OUT_50_FIG_PAPER_PM   = DIR_50A / "50_06_record_length_paper_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_50_GRAPHICAL_ABSTRACT = DIR_50A / "50_63_graphical_abstract.png"   # Script 50a 1.15.0: graphical-abstract candidate A, Figure 6(a) beside Figure 8(a), site-free; a submission file, in no ODT
OUT_50_CCW_DATUM      = DIR_50B / "50_06_ccw_hindcast_by_datum.csv"   # D-225: CCW hindcast, Model A at every datum
OUT_50_SPLIT_DATUM    = DIR_50B / "50_07_split_by_datum.csv"          # D-225: split-sample NSE at every datum
OUT_50_PROJ_DATUM     = DIR_50B / "50_08_projection_by_datum.csv"     # D-225: UKCP18 response and room left at every datum
OUT_50_PROJ_METHODS_FIG = DIR_50B / "50_61_projection_by_pet_method.png"  # Script 50b 1.11.0: Paper M Section 4.8's figure, from 50_60
OUT_50_PROJ_METHODS_FIG_PM = DIR_50B / "50_61_projection_by_pet_method_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_50_PROJ_METHODS   = DIR_50B / "50_60_projection_by_pet_method.csv"  # D-382: summer fall by PET method, form and percentile over the UKCP18 samples (Script 50b 1.10.0)
OUT_50_PROJ_METHODS_PM = DIR_50B / "50_60_projection_by_pet_method_open43.csv"   # D-393: on the wells of the Paper M redraft
OUT_50_SPLIT_SERIES   = DIR_50B / "50_48_split_series.csv"            # J-6: the Jan-2018 split-sample free run, MONTHLY, Model A and Model B
OUT_50_SPLIT_FIG      = DIR_50B / "50_49_split_both_models.png"      # J-6: scenario 1 drawn, Model A against Model B
OUT_50_SPLIT_FIG_B    = DIR_50B / "50_56_split_model_b.png"          # 2026-12-07: scenario 1 for Paper M, Model B in front, Model A grey
OUT_50_SPLIT_FIG_B_PM  = DIR_50B / "50_56_split_model_b_open43.png"   # D-393: on the wells of the Paper M redraft
OUT_50_SPLIT_FIG_B_PMF = DIR_50B / "50_56_split_model_b_forest.png"   # D-393: on the wells of the Paper M redraft
OUT_50_SPLIT_EVERY_WELL = DIR_50B / "50_57_split_every_well"          # 2026-12-07: STEM; every well either side of Jan 2018, one PNG per group (_<group>[_partN].png)
OUT_50_SPLIT_EVERY_WELL_PM = DIR_50B / "50_57b_split_every_well"   # STEM. D-393: on the wells of the Paper M redraft
OUT_50_NEIGHBOUR      = DIR_50C / "50_50_neighbour_transfer.csv"     # T-173: fit on a neighbour, run here, scored r2 and bias
OUT_50_NEIGHBOUR_FIG  = DIR_50C / "50_51_neighbour_transfer.png"     # T-173: the same, drawn
OUT_50_TRANSFER_RULE = DIR_50C / "50_52_transfer_rule.csv"          # T-173b, 2026-11-08: WHY
# transfer succeeds or fails, and a screening rule another site could apply. Per well-neighbour
# pair: the candidate predictors (mean-depth difference, record correlation, distance, the
# coefficient differences) against the measured change in NSE; plus banded summary rows.
OUT_50_TRANSFER_FIG  = DIR_50C / "50_53_transfer_rule.png"          # T-173b: the same, drawn
OUT_50_DECISION_FIG_WELLS_PM = DIR_50C / "50_55_decision_tree_wells_open43.png"   # 2.50.0: the same tree, its forecast medians over the open set
OUT_50_DECISION_FIG_GENERIC_PM = DIR_50C / "50_55c_decision_tree_generic_open43.png"
OUT_50_DECISION_FIG_WELLS = DIR_50C / "50_55_decision_tree_wells.png"   # D-362: Paper M Figure 5, no cluster
OUT_50_DECISION_FIG_GENERIC = DIR_50C / "50_55b_decision_tree_generic.png"   # Script 50c 1.14.0: the site-free copy of 50_55 (PaperM_JoH Figure 15)
OUT_50_DECISION_FIG  = DIR_50C / "50_54_decision_tree.png"          # J-25: what the model lets you predict (Paper M 4.6, Figure 7)
OUT_50_DATUM_FIG      = DIR_50B / "50_09_datum_against_the_drier_past.png"
OUT_50_RANWELL_DATUM  = DIR_50B / "50_10_ranwell_hindcast_by_datum.csv"   # E9, D-229
OUT_50_TWO_STORE      = DIR_50D / "50_12_two_store_by_cluster.csv"     # E8, D-231
OUT_50_TWO_STORE_WELL = DIR_50D / "50_13_two_store_check_well.csv"     # E8, D-231
OUT_50_TWO_STORE_FIG  = DIR_50D / "50_14_two_store.png"                 # E8, D-231
OUT_50_CHANGE         = DIR_50D / "50_15_two_store_change.csv"         # E8b, D-232
OUT_50_SURFACE        = DIR_50D / "50_16_surface_flow.csv"             # E8c, D-232
OUT_50_CHANGE_SURFACE_FIG = DIR_50D / "50_17_change_and_surface.png"   # E8b/E8c, D-232
OUT_50_RAIN_EVENTS = DIR_50D / "50_18_rain_events_by_winter.csv"       # E8d, D-234
OUT_50_EVENT_STRESS = DIR_50D / "50_19_event_stress_by_cluster.csv"     # E8d, D-234
OUT_50_RAIN_EVENTS_FIG = DIR_50D / "50_20_rain_events.png"              # E8d, D-234
OUT_50_FELLING_DIST = DIR_50D / "50_21_felling_distance_by_well.csv"     # E8e, D-235
OUT_50_NW9_TIMING = DIR_50D / "50_22_nw9_regrowth_timing.csv"           # E8e, D-235
OUT_50_FELLING_FIG = DIR_50D / "50_23_felling_regrowth.png"              # E8e, D-235
OUT_50_CLEARANCE_STEP = DIR_50D / "50_24_clearance_step_by_well.csv"   # E8f, D-236
OUT_50_CLEARANCE_FIG = DIR_50D / "50_25_clearance_step.png"             # E8f, D-236
OUT_50_PRECANOPY     = DIR_50D / "50_26_precanopy_by_case.csv"          # E8g, T-121, D-255
OUT_50_FOREST_FORCING = DIR_50E / "50_27_forest_forcing_by_well.csv"   # E10, D-260
OUT_50_RANWELL_NEED  = DIR_50E / "50_28_ranwell_need_grid.csv"        # E11, D-261
OUT_50_RANWELL_EPOCH = DIR_50E / "50_29_ranwell_epoch_candidates.csv" # E11, D-261
OUT_50_BASIS         = DIR_50C / "50_30_basis_by_test.csv"            # E12, D-268
OUT_50_PET_ALT       = DIR_50E / "50_31_pet_alternatives_monthly.csv"  # E13, D-273
OUT_50_PLACEMENT     = DIR_50C / "50_40_placement_by_test.csv"        # E12b, D-282
OUT_50_ELEV_DATUM_TESTS   = DIR_50B / "50_41_elevation_datum_by_test.csv"    # E16, D-286
OUT_50_ELEV_DATUM_SUMMARY = DIR_50B / "50_42_elevation_datum_summary.csv"    # E16, D-286
OUT_50_CLUSTER_BASE_TESTS   = DIR_50B / "50_43_cluster_base_by_test.csv"    # E17, D-287
OUT_50_CLUSTER_BASE_SUMMARY = DIR_50B / "50_44_cluster_base_summary.csv"    # E17, D-287
OUT_50_CCW_QMAP             = DIR_50C / "50_45_ccw_quantile_map.csv"         # E18, T-130 / D-290: per well x basis, raw and mapped CCW skill
OUT_50_CCW_FILM_MAP         = DIR_50E / "50_46_ccw_film_map_months.csv"      # E19, T-133 / D-292: the film's run raw, mapped and offset against the CCW median
OUT_50_CCW_FILM_MAP_YEARS   = DIR_50E / "50_47_ccw_film_map_years.csv"       # E19, T-133 / D-292: RMSE per arm per hydrology year
# 2.40.0 (D-387; Martin 2026-12-27: "If a script needs a new number, we should not just bury it inside an existing
# script"): the Pastas robustness check is its own step, Script 48b, in its own folder. The file names (50_64..50_68)
# and the pastasrob_* keys are kept; the keys now live in 48b_report_numbers.csv.
DIR_48B = OUT_DIR / "48b_pastas_robustness"
OUT_48B_REPORT_NUMBERS   = DIR_48B / "48b_report_numbers.csv"
OUT_50_PASTAS_SPLIT      = DIR_48B / "50_64_pastas_split_per_well.csv"     # Script 48b: test 1, the 2018 split both ways, Pastas beside the fitted floor, per well
OUT_50_PASTAS_HINDCAST   = DIR_48B / "50_65_pastas_hindcast_per_well.csv"  # Script 48b: test 2, the 1989-96 hindcast from 1930, per admitted CCW well
OUT_50_PASTAS_PROJECTION = DIR_48B / "50_66_pastas_projection.csv"         # Script 48b: test 3, the 2050s / 2080s summer fall, model x well set x epoch, p10/p50/p90
OUT_50_PASTAS_CW_FITS    = DIR_48B / "50_67_pastas_cw_fits.csv"            # Script 48b: Pastas (AR(1)) on the comparison window per reference well, beside 03_16's betas
OUT_50_PASTAS_VERDICTS   = DIR_48B / "50_68_pastas_verdicts.csv"           # Script 48b: every compared median, its delta, the materiality and ordering verdicts
# 2.41.0 (changelog 2026-12-28a; Martin's card Q7, Gemini review of PaperM_JoH v1_13): Script 48c, the estimator
# synthetic test - Model B series simulated from known coefficients on the real forcing, with AR(1) model error and
# reading noise, fitted by OLS on the monthly changes and by Pastas (levels + AR(1)); the bias of each in beta_3 and
# the response time, by record length.
DIR_48C = OUT_DIR / "48c_estimator_synthetic"
OUT_48C_REPORT_NUMBERS = DIR_48C / "48c_report_numbers.csv"
OUT_48C_RUNS           = DIR_48C / "48c_01_estimator_runs.csv"      # one row per replicate x beta_3 x length: true and recovered coefficients, both estimators
OUT_48C_SUMMARY        = DIR_48C / "48c_02_estimator_summary.csv"   # beta_3 x length x estimator: median, quartiles of recovered/true beta_3 and response time
OUT_48C_FIG            = DIR_48C / "48c_03_estimator_bias.png"      # recovered/true beta_3 and response time against record length, both estimators
# 2.42.0 (changelog 2026-12-28l; SQ-10; Martin 2026-12-28: "register the 2005-09 hindcast and build it"): Script 39b,
# the 2005-09 hindcast - the fitted floor and the two fixed floors on Script 39's comparison-window coefficients, run
# from 1930 at equilibrium and scored over 2005-09 at the modern wells read then.
DIR_39B = OUT_DIR / "39b_hindcast_2005_09"
OUT_39B_REPORT_NUMBERS = DIR_39B / "39b_report_numbers.csv"
OUT_39B_PER_WELL       = DIR_39B / "39b_01_hindcast_per_well.csv"   # one row per well x form: n read, n dry, NSE, bias, RMSE, from 1930 and from the first reading
OUT_39B_FIG            = DIR_39B / "39b_02_hindcast_bias.png"       # each scored well's 2005-09 bias, three forms, over the modern spans' range
# 2.43.0 (changelog 2026-12-28m; SQ-11): Script 48d, the January 2018 split at the wells read from RECORD_FIT_START -
# Script 48's per-well split NSEs subset to the early wells, against all reference wells; nothing refitted.
DIR_48D = OUT_DIR / "48d_split_early_wells"
OUT_48D_REPORT_NUMBERS = DIR_48D / "48d_report_numbers.csv"
OUT_48D_MEDIANS        = DIR_48D / "48d_01_split_subset_medians.csv"   # model x direction x start x well set: n, median split NSE, difference from all wells
OUT_48D_WELLS          = DIR_48D / "48d_02_subset_wells.csv"           # each reference well: group, first month read, months before the split, in the subset
OUT_48D_OPEN           = DIR_48D / "48d_03_split_open_medians.csv"     # 2.44.0: the same medians at open ground only (group open_dune): early open wells against all open wells
# 2.45.0 (changelog 2026-12-29a; SQ-12): Script 39c, the two extremes together - a slower store (Script 50d's two-store
# Pastas form, per well) and a common driver (annual hindcast error against rainfall departures, heavy months, winter NAO).
DIR_39C = OUT_DIR / "39c_hindcast_extremes"
OUT_39C_REPORT_NUMBERS = DIR_39C / "39c_report_numbers.csv"
OUT_39C_PER_YEAR       = DIR_39C / "39c_01_extremes_per_year.csv"   # one row per calendar year of either period: wells counted, annual median error, the candidates
OUT_39C_PER_WELL       = DIR_39C / "39c_02_extremes_per_well.csv"   # one row per well x period x model: n read, bias, NSE; the two-store fit's slow share and e-fold
OUT_39C_FIG            = DIR_39C / "39c_03_extremes_driver.png"     # annual error against the best candidate, both periods coloured
DATA_NAO_HURRELL       = DATA_DIR / "nao" / "nao_hurrell_station_seasonal.txt"   # private input (data/NAO_PROVENANCE.md); Script 39c skips the NAO without it
# 2.46.0 (changelog 2026-12-29c; SQ-13): Script 39d, the wet run of 1998-2002 - a slow store with a fixed time scale and
# its gain set on 1989-96, added to the fitted-floor run and scored on 2005-09.
DIR_39D = OUT_DIR / "39d_hindcast_wet2000"
OUT_39D_REPORT_NUMBERS = DIR_39D / "39d_report_numbers.csv"
OUT_39D_PER_TAU        = DIR_39D / "39d_01_wet2000_per_tau.csv"     # one row per tau: g, the level and decay scores, the guards, flags
OUT_39D_PER_WELL       = DIR_39D / "39d_02_wet2000_per_well.csv"    # one row per well x period x tau (and the fitted floor): n read, bias, RMSE, NSE
OUT_39D_PER_YEAR       = DIR_39D / "39d_03_wet2000_per_year.csv"    # one row per calendar year 1989-2009: annual errors, the store through the gap, Valley rainfall
OUT_39D_FIG            = DIR_39D / "39d_04_wet2000.png"             # the 2005-09 annual error with and without the store; the store through the gap

# 2.47.0 (changelog 2026-12-29d; SQ-14 to SQ-17): Script 48e, the fitted floor read as a balance level.
DIR_48E = OUT_DIR / "48e_balance_level"
OUT_48E_REPORT_NUMBERS = DIR_48E / "48e_report_numbers.csv"
OUT_48E_PER_WELL       = DIR_48E / "48e_01_balance_per_well.csv"    # one row per open well: floors, months below, split NSE by form, ground and water-table shape
OUT_48E_LAKE           = DIR_48E / "48e_02_lake_wells.csv"          # one row per open well: distance to the lake gauge, heads against it, the lake as base
OUT_48E_TRANSECT       = DIR_48E / "48e_03_lake_transect.csv"       # the kriged water table along the line from the lake through the lake-edge wells
OUT_48E_TRANSECT_WELLS = DIR_48E / "48e_04_transect_wells.csv"      # measured heads of the wells near that line
OUT_39B_FIG_OPEN       = DIR_39B / "39b_03_hindcast_bias_open.png"   # 2.50.0: 39b_02 at the open-ground wells alone (Paper M Appendix D)
# 2.53.0 (changelog 2026-12-30a; Martin 2026-12-30): 2005-09 laid out as 1989-96 is, and the long record with its periods
OUT_39B_OPEN_SERIES      = DIR_39B / "39b_04_hindcast_open.csv"
OUT_39B_OPEN_SERIES_FIG  = DIR_39B / "39b_04_hindcast_open.png"
OUT_39B_LONG_RECORD      = DIR_39B / "39b_05_long_record.csv"
OUT_39B_LONG_RECORD_FIG  = DIR_39B / "39b_05_long_record.png"
OUT_48E_FIG            = DIR_48E / "48e_05_balance_level.png"
OUT_48E_DOME_FIG       = DIR_48E / "48e_06_dome_balance.png"        # 2.50.0: the water-table dome with each open well's balance level (Paper M)
DIR_48F = OUT_DIR / "48f_balance_shore"
OUT_48F_REPORT_NUMBERS = DIR_48F / "48f_report_numbers.csv"
OUT_48F_PER_WELL       = DIR_48F / "48f_01_balance_shore_per_well.csv"  # one row per open well: balance level, gap to mean high water, distance, split NSE by floor
OUT_48F_FIG            = DIR_48F / "48f_02_balance_shore.png"
DIR_48G = OUT_DIR / "48g_forest"
OUT_48G_REPORT_NUMBERS = DIR_48G / "48g_report_numbers.csv"
OUT_48G_PER_WELL       = DIR_48G / "48g_01_forest_per_well.csv"     # one row per forest well: split NSE and bias by floor, beta3 identified, floor shift, distances
OUT_48G_OFFSETS        = DIR_48G / "48g_02_reverse_offsets.csv"     # the reverse test's yearly error by stand
OUT_48G_FELLING        = DIR_48G / "48g_03_before_after_1993.csv"   # SQ-19: the level against the open reference wells, three periods
OUT_48G_FIG            = DIR_48G / "48g_04_forest.png"
DIR_48H = OUT_DIR / "48h_moving_level"
OUT_48H_REPORT_NUMBERS = DIR_48H / "48h_report_numbers.csv"
OUT_48H_GRID           = DIR_48H / "48h_01_sensitivity_grid.csv"    # one row per window and sensitivity: split medians 2010-26, errors 1989-96 and 2005-09
OUT_48H_PER_WELL       = DIR_48H / "48h_02_past_periods_per_well.csv"  # one row per well, period and sensitivity: mean error and RMSE
OUT_48H_FIG            = DIR_48H / "48h_03_moving_level.png"
DIR_48I = OUT_DIR / "48i_pastas_past_climates"
OUT_48I_REPORT_NUMBERS = DIR_48I / "48i_report_numbers.csv"
OUT_48I_2005_09        = DIR_48I / "48i_01_2005_09_per_well.csv"      # per scored well: Pastas beside the three SSM forms, 2005-09
OUT_48I_RANWELL        = DIR_48I / "48i_02_ranwell_per_pairing.csv"   # per site and well: the same, 1951-53
DIR_48J = OUT_DIR / "48j_rain_gauges"
OUT_48J_REPORT_NUMBERS = DIR_48J / "48j_report_numbers.csv"
OUT_48J_GAUGES         = DIR_48J / "48j_01_gauges.csv"                # per gauge: place, years, ratio to RAF Valley
OUT_48J_PERIODS        = DIR_48J / "48j_02_ratio_by_period.csv"
OUT_48J_STAND_INS      = DIR_48J / "48j_03_stand_ins.csv"             # per gauge: how well it repeats Newborough Forest
OUT_48J_YEARLY         = DIR_48J / "48j_04_yearly.csv"
OUT_48J_LEVEL          = DIR_48J / "48j_05_level_difference.csv"      # the run on the forest's rain less the run on Valley's
OUT_48J_FIG            = DIR_48J / "48j_06_rain_gauges.png"
DIR_48K = OUT_DIR / "48k_rain_check"
OUT_48K_REPORT_NUMBERS = DIR_48K / "48k_report_numbers.csv"
OUT_48K_TESTS          = DIR_48K / "48k_01_tests_by_rain.csv"         # the main tests on each rain, every well group and model
OUT_48K_RAIN           = DIR_48K / "48k_02_rain_series.csv"           # the monthly rain each run used
OUT_48K_YEARS          = DIR_48K / "48k_03_error_by_year.csv"         # the open dune's yearly error on each rain
OUT_48K_2005_09        = DIR_48K / "48k_04_2005_09_by_year.csv"       # the open wells' yearly error in 2005-09 on each rain
# 48l (SQ-27): Paper M's tests with its own fixed floor
DIR_48L = OUT_DIR / "48l_paper_floor"
OUT_48L_DEPTHS          = DIR_48L / "48l_01_depths.csv"        # the main tests at 3.0 m beside the published depth
OUT_48L_REPORT_NUMBERS  = DIR_48L / "48l_report_numbers.csv"
DIR_48M = OUT_DIR / "48m_dome_level"
OUT_48M_GRID            = DIR_48M / "48m_01_share_grid.csv"             # one row per share tried: RMSE on the record and each half
OUT_48M_SCORES          = DIR_48M / "48m_02_scores_per_well.csv"        # one row per test and well: level held still, scaled dome, same shift everywhere
OUT_48M_WELLS           = DIR_48M / "48m_03_measured_dome_wells.csv"    # one row per open well: place, mean level, swing
OUT_48M_HEIGHT          = DIR_48M / "48m_04_measured_dome_height.csv"   # one row per month: the dome's height at the median well
OUT_48M_DOME_FIG        = DIR_48M / "48m_05_measured_dome.png"
OUT_48M_PROJ            = DIR_48M / "48m_06_projection_per_well.csv"    # one row per scenario and well: summer change, still and scaled
OUT_48M_ERR_FIG         = DIR_48M / "48m_07_errors_and_projection.png"
OUT_48M_AHEAD_FIG       = DIR_48M / "48m_08_dome_2080s.png"
OUT_48M_SHIFTS          = DIR_48M / "48m_09_shift_series.csv"            # one row per month: each open well's whole shift, before the share
OUT_48M_REPORT_NUMBERS  = DIR_48M / "48m_report_numbers.csv"
DIR_48N = OUT_DIR / "48n_level_check"
OUT_48N_RECORDS         = DIR_48N / "48n_01_artificial_records.csv"       # one row per artificial record: the share and the fitted level it gives
OUT_48N_FIG             = DIR_48N / "48n_02_share_recovered.png"
OUT_48N_HOLDOUT         = DIR_48N / "48n_03_years_left_out.csv"            # one row per two-year block, form and well: mean error with the block left out
OUT_48N_PAST            = DIR_48N / "48n_04_past_periods.csv"             # one row per past period, form and well: mean error
OUT_48N_FRESH           = DIR_48N / "48n_05_fresh_tests.csv"              # one row per test (Ranwell, split each way), form and well
OUT_48N_REPORT_NUMBERS  = DIR_48N / "48n_report_numbers.csv"

DIR_48O = OUT_DIR / "48o_level_shape"
OUT_48O_SCORES          = DIR_48O / "48o_01_scores_per_well.csv"          # one row per test, form and well
OUT_48O_FIG             = DIR_48O / "48o_02_error_against_wetness.png"
OUT_48O_SHAPE           = DIR_48O / "48o_03_error_against_wetness.csv"    # one row per month: the still model's error and the dome's anomaly
OUT_48O_FORMS           = DIR_48O / "48o_04_forms.csv"                    # one row per form: coefficients and what is left in its errors
OUT_48O_REPORT_NUMBERS  = DIR_48O / "48o_report_numbers.csv"

# ── Script 48p — the weather of the test periods (2026-12-31) ──
DIR_48P = OUT_DIR / "48p_test_period_weather"
OUT_48P_PERIODS         = DIR_48P / "48p_01_periods.csv"     # one row per period: yearly, winter and summer rain, PET and their difference
OUT_48P_YEARS           = DIR_48P / "48p_02_years.csv"       # one row per complete calendar year
OUT_48P_FIG             = DIR_48P / "48p_03_weather.png"
OUT_48P_REPORT_NUMBERS  = DIR_48P / "48p_report_numbers.csv"

# ── Script 48q — Ranwell's seasons on his own gauge's rain (2026-12-31, SQ-36) ──
DIR_48Q = OUT_DIR / "48q_ranwell_rain"
OUT_48Q_PAIRS           = DIR_48Q / "48q_01_scores_per_pairing.csv"   # one row per rain record, pairing and model
OUT_48Q_YEARS           = DIR_48Q / "48q_02_gauges_by_year.csv"       # his gauge and RAF Valley, 1950-53
OUT_48Q_REPORT_NUMBERS  = DIR_48Q / "48q_report_numbers.csv"

# ── Script 48r — borrowed coefficients against the distance to the donor (2026-12-31, SQ-37) ──
DIR_48R = OUT_DIR / "48r_transfer_distance"
OUT_48R_PAIRS           = DIR_48R / "48r_01_pairs.csv"         # one row per well and donor, the well itself included
OUT_48R_BANDS           = DIR_48R / "48r_02_by_distance.csv"   # one row per band of distance
OUT_48R_FIG             = DIR_48R / "48r_03_transfer_distance.png"
OUT_48R_NEAREST         = DIR_48R / "48r_04_nearest_donor.csv"  # each well on its nearest donor, forest wells included
OUT_48R_TREE_FIG        = DIR_48R / "48r_05_decision_tree.png"  # what the model lets you predict, the neighbour with its level corrected
OUT_48R_REPORT_NUMBERS  = DIR_48R / "48r_report_numbers.csv"

# ── Script 48s — the wells in and beside the block felled in December 2017 (2026-12-31, SQ-38) ──
DIR_48S = OUT_DIR / "48s_felled_block"
OUT_48S_PER_WELL        = DIR_48S / "48s_01_per_well.csv"   # FE1-FE4 and LIS1, with WMC3, the main forest and the open dune beside them
OUT_48S_REPORT_NUMBERS  = DIR_48S / "48s_report_numbers.csv"

# ── Script 48t — the models fixed at February 2026 against the readings since (2026-12-31, SQ-39) ──
FORECAST_2026_WEATHER   = DATA_DIR / "forecast_test_2026_weather.csv"    # RAF Valley, March to November 2026, as published (provisional)
FORECAST_2026_READINGS  = DATA_DIR / "forecast_test_2026_readings.csv"   # a TEST SET: no fit reads it (D-166)
DIR_48T = OUT_DIR / "48t_forecast_2026"
OUT_48T_FORECASTS       = DIR_48T / "48t_01_forecasts.csv"        # every model's and ruler's forecast, by well and month
OUT_48T_YEARS           = DIR_48T / "48t_02_ordinary_years.csv"   # the same months of 2018 to 2025, from each February, fitted before 2018
OUT_48T_SCORES          = DIR_48T / "48t_03_scores.csv"
OUT_48T_REPORT_NUMBERS  = DIR_48T / "48t_report_numbers.csv"

# ── Script 48u — two models learnt from the data (2026-12-31, SQ-40) ──
DIR_48U = OUT_DIR / "48u_learnt_models"
OUT_48U_SCORES          = DIR_48U / "48u_01_scores_per_well.csv"
OUT_48U_FORECASTS       = DIR_48U / "48u_02_forecasts_2026.csv"
OUT_48U_SUMMARY         = DIR_48U / "48u_03_summary.csv"
OUT_48U_PROJECTION      = DIR_48U / "48u_04_projection_per_well.csv"   # the regression beside the fitted-level model, 2050s and 2080s
OUT_48U_FIG             = DIR_48U / "48u_05_forecast_2026.png"
OUT_48U_REPORT_NUMBERS  = DIR_48U / "48u_report_numbers.csv"

# Script 48v (SQ-41): the moving fitted level at the wells with a forest link, 1989-96
DIR_48V = OUT_DIR / "48v_forest_level"
OUT_48V_PER_WELL        = DIR_48V / "48v_01_per_well.csv"
OUT_48V_YEARS           = DIR_48V / "48v_02_error_by_year.csv"
OUT_48V_FIG             = DIR_48V / "48v_03_error_by_year.png"
OUT_48V_REPORT_NUMBERS  = DIR_48V / "48v_report_numbers.csv"


# Script 48w (the open dune's level on the weather alone; SQ-42)
DIR_48W = OUT_DIR / "48w_weather_level"
OUT_48W_YEARS           = DIR_48W / "48w_01_years.csv"
OUT_48W_SPELLS          = DIR_48W / "48w_02_spells.csv"
OUT_48W_FIG             = DIR_48W / "48w_03_weather_level.png"
OUT_48W_REPORT_NUMBERS  = DIR_48W / "48w_report_numbers.csv"


# Script 48x (the drainage models against a levelled TLM and the usual level; SQ-43)
DIR_48X = OUT_DIR / "48x_benchmark_scores"
OUT_48X_PER_WELL        = DIR_48X / "48x_01_per_well.csv"
OUT_48X_SUMMARY         = DIR_48X / "48x_02_summary.csv"
OUT_48X_REPORT_NUMBERS  = DIR_48X / "48x_report_numbers.csv"


# Script 31c (how firm the first split of the cluster tree is; SQ-44)
DIR_31C = OUT_DIR / "31c_tree_order"
OUT_31C_SPLITS          = DIR_31C / "31c_01_top_split.csv"
OUT_31C_REPORT_NUMBERS  = DIR_31C / "31c_report_numbers.csv"


# Script 48y (the mean spring level from a short record; SQ-45)
DIR_48Y = OUT_DIR / "48y_spring_level"
OUT_48Y_PER_WELL        = DIR_48Y / "48y_01_per_well.csv"
OUT_48Y_SUMMARY         = DIR_48Y / "48y_02_summary.csv"
OUT_48Y_FIG             = DIR_48Y / "48y_03_spring_level.png"
OUT_48Y_REPORT_NUMBERS  = DIR_48Y / "48y_report_numbers.csv"

# Script 48z (the fitted level's ceiling in a drier climate; SQ-46)
DIR_48Z = OUT_DIR / "48z_ceiling_ahead"
OUT_48Z_TABLE           = DIR_48Z / "48z_01_ceiling_ahead.csv"
OUT_48Z_FIG             = DIR_48Z / "48z_02_ceiling_ahead.png"
OUT_48Z_REPORT_NUMBERS  = DIR_48Z / "48z_report_numbers.csv"

# Script 57 (the fitted level in 1989-96 and 2005-09; SQ-47)
DIR_57 = OUT_DIR / "57_level_past_periods"
OUT_57_PERIODS          = DIR_57 / "57_01_shift_by_period.csv"
OUT_57_PER_WELL         = DIR_57 / "57_02_shift_per_well.csv"
OUT_57_FIG              = DIR_57 / "57_03_shift_by_period.png"
OUT_57_REPORT_NUMBERS   = DIR_57 / "57_report_numbers.csv"

DIR_58 = OUT_DIR / "58_lake_gauge"
OUT_58_PER_WELL         = DIR_58 / "58_01_wells_against_lake.csv"
OUT_58_DIVIDE           = DIR_58 / "58_02_divide.csv"
OUT_58_FIG              = DIR_58 / "58_03_wells_against_lake.png"
OUT_58_MONTHS_BELOW     = DIR_58 / "58_04_months_below_lake.csv"
OUT_58_REPORT_NUMBERS   = DIR_58 / "58_report_numbers.csv"
OUT_03_WELL_OPTIMAL_DATUMS  = DIR_03 / "03_09_well_optimal_datums.csv"     # read by Script 50 E17 (written by Script 03)
OUT_50_E13_PET       = DIR_50E / "50_32_e13_pet_by_cluster.csv"        # E13, D-273
OUT_50_E13_BREAK     = DIR_50E / "50_33_e13_beta1_break_by_well.csv"   # E13, D-273
OUT_50_E13_WEATHER   = DIR_50E / "50_34_e13_weather_summary.csv"       # E13, D-273
OUT_50_E13_FIG       = DIR_50E / "50_35_e13.png"                       # E13, D-273
OUT_50_E13B_CMP      = DIR_50E / "50_36_pet_comparison.csv"            # E13b, D-274
OUT_50_E13B_FIG      = DIR_50E / "50_37_pet_comparison.png"            # E13b, D-274
OUT_50_E13B_RESID    = DIR_50E / "50_38_residual_seasonality_pm.csv"   # E13b, D-274
OUT_50_E13B_INPUTS   = DIR_50E / "50_39_midas_annual_inputs.csv"      # E13b, D-274: the inputs' homogeneity

# Script 51 - filling gaps in the record from cluster-mates (D-275)
DIR_51 = OUT_DIR / "51_cluster_gap_fill"
OUT_51_CCW_CROSS      = DIR_51 / "51_01_ccw_cross_decade.csv"
OUT_51_CCW_MARTIN     = DIR_51 / "51_02_ccw_martin_groups.csv"
OUT_51_HOLDOUT        = DIR_51 / "51_03_gapfill_holdout.csv"
OUT_51_SCORES         = DIR_51 / "51_04_gapfill_scores.csv"
OUT_51_RECON          = DIR_51 / "51_05_gapfill_reconstructed_monthly.csv"
OUT_51_PAIRS          = DIR_51 / "51_06_gapfill_pairs.csv"
OUT_51_RECON_PARTIAL  = DIR_51 / "51_08_gapfill_reconstructed_monthly_partial.csv"
OUT_51_PAIRS_PARTIAL  = DIR_51 / "51_09_gapfill_pairs_partial.csv"
OUT_51_FIG            = DIR_51 / "51_07_cluster_gap_fill.png"
OUT_51_FIG_NEAREST    = DIR_51 / "51_10_gap_fill_nearest.png"   # D-362: Paper M Figure 4, no cluster rule
OUT_51_FIG_EXAMPLE    = DIR_51 / "51_11_gap_fill_example.png"   # 2.35.0: a filled record, one target per hold-out window
OUT_51_EXAMPLE        = DIR_51 / "51_11_gap_fill_example.csv"
OUT_51_REPORT_NUMBERS = DIR_51 / "51_report_numbers.csv"

# Script 01b — the water table by kriging, and flow between the slacks (D-205; was Script 49, renamed
# and moved to step 2 of Phase 1 on 2026-09-27 so its readers take it in the same run)
DIR_01B = OUT_DIR / "01b_water_table"
OUT_01B_DRIFT_SELECTION   = DIR_01B / "01b_01_drift_selection.csv"    # 4 drifts x states: LOO, above-ground share, variogram
OUT_01B_LOO               = DIR_01B / "01b_02_loo_per_well.csv"
OUT_01B_SLACK_DIRECTIONS  = DIR_01B / "01b_03_slack_directions.csv"   # per slack and state: direction, gradient, turn flag
OUT_01B_SENTINEL_CHECK    = DIR_01B / "01b_04_sentinel_check.csv"     # per ever-wet cell: implied head, surface, difference
OUT_01B_SENSITIVITY       = DIR_01B / "01b_05_sensitivity.csv"
OUT_01B_TRANSECTS         = DIR_01B / "01b_06_transects.csv"
OUT_01B_TRANSECT_PROFILES = DIR_01B / "01b_07_transect_profiles.csv"
OUT_01B_COASTAL_HEAD      = DIR_01B / "01b_08_coastal_head_fit.csv"   # the LOO error curve over the coastal head
OUT_01B_REPORT_NUMBERS    = DIR_01B / "01b_report_numbers.csv"
OUT_01B_FIG_FLOW          = DIR_01B / "01b_01_water_table_flow.png"
OUT_01B_FIG_TRANSECTS     = DIR_01B / "01b_02_transects.png"
OUT_01B_FIG_DRIFT         = DIR_01B / "01b_03_drift_selection.png"
OUT_01B_FIG_WETNESS       = DIR_01B / "01b_04_unexplained_wetness.png"
OUT_01B_KML_UNEXPLAINED   = DIR_01B / "01b_unexplained_wetness.kml"
OUT_01B_COASTAL_WELLS     = DIR_01B / "01b_09_coastal_wells.csv"      # per well: distance to HWM, wet-dry range, perched cells near it
OUT_01B_COASTAL_TESTS     = DIR_01B / "01b_10_coastal_tests.csv"      # seasonal damping: Spearman and partial, per sector
OUT_01B_COASTAL_EXCESS    = DIR_01B / "01b_11_coastal_excess.csv"     # Sentinel minus kriged head by distance from HWM and well support
OUT_01B_FIG_COASTAL       = DIR_01B / "01b_05_coastal_check.png"
OUT_01B_BOUNDARY_ANCHORS  = DIR_01B / "01b_12_boundary_anchors.csv"   # ridge and river anchors: position, kind, head per state
OUT_01B_BOUNDARY_TEST     = DIR_01B / "01b_13_boundary_test.csv"      # LOO near the boundary with and without the anchors; the ridge-well check
OUT_01B_HEAD_VS_DEM       = DIR_01B / "01b_14_head_vs_dem.csv"       # T-66 on the kriged mean surface (was 20_head_vs_dem.csv)
OUT_01B_FIG_HEAD_VS_DEM   = DIR_01B / "01b_06_head_vs_dem.png"
OUT_01B_LIDAR_VS_DGPS     = DIR_01B / "01b_15_lidar_vs_dgps.csv"     # T-181 (J-58): per well and DEM, the LiDAR samples against the DGPS ground


def out_01b_surface(state: str):
    """01b_water_table_<state>.tif (m OD) — wet, mean, dry."""
    return DIR_01B / f"01b_water_table_{state}.tif"


def out_01b_se(state: str):
    """01b_kriging_se_<state>.tif (m)."""
    return DIR_01B / f"01b_kriging_se_{state}.tif"


def out_01b_kml(state: str):
    """01b_flow_<state>.kml — the arrows for Google Earth and the viewer."""
    return DIR_01B / f"01b_flow_{state}.kml"


def out_47_still(month: str):
    """47_04_hindcast_still_<YYYY-MM>.png — the name carries the month because
    which month is wettest is a result, not a constant."""
    return DIR_47 / f"47_04_hindcast_still_{month}.png"


def out_47_lang(path, lang: str):
    """The per-language name of a Script 47 output (1.64.0): 47_03_hindcast_presentation_cy.mp4,
    47_05_frame_caveats_pl.txt ... English keeps the plain name, so every existing reference
    (export_lag, the film page, the provenance ledger) is unchanged."""
    return path if lang == "en" else path.with_name(f"{path.stem}_{lang}{path.suffix}")
OUT_40_FIG             = DIR_40 / "40_01_alongshore_profile.png"
OUT_40_STORM_FIG       = DIR_40 / "40_11_storm_winters.png"   # 1.10.0
OUT_40_TRANSECT_MAP    = DIR_40 / "40_08_transect_map.png"   # 2026-11-25: epochs, normals by retreat, Script 38 wells

# Coastline epochs. coast1899.kml carries TWO placemarks and labels neither;
# Script 40 identifies them by which reproduces the D-060 baseline rather than
# trusting index order, so a re-export that reorders them cannot silently swap
# the high-water line for the dune edge.
# The measurement series, re-digitised 2026-08-29 in ONE sitting by one operator
# at four epochs. It replaced the 2026-08-28 series after the new 1/1/2006 line -
# the same imagery date traced twice - showed digitising repeatability of 1.71 m
# median, and sampling every epoch on one set of normals localised the old
# series' inflated recent rate to a single displaced line (D-087).
DATA_KML_COAST_1899    = data_geo("coast1899.kml")
DATA_KML_COAST_2006    = data_geo("coast2006.kml")
DATA_KML_COAST_2009    = data_geo("coast2009.kml")   # 2009-04-20 dune edge; epoch since Script 40 1.10.0
DATA_KML_COAST_2017    = data_geo("coast2017.kml")
DATA_KML_COAST_2021    = data_geo("coast2021.kml")
DATA_KML_COAST_2026    = data_geo("coast2026.kml")
# STORM-PAIR frames, NOT epochs. Two shorelines bracketing the 2019/20 winter
# storm season, digitised from imagery of 11/9/2019 and 31/3/2020. They are
# deliberately absent from Script 40's EPOCHS and INTERVALS: a 0.55-year interval
# in the epoch series would enter the rate series and shift the common-extent
# band that every committed number is measured on. Named for their imagery dates
# rather than for a storm - the interval spans Brendan, Ciara AND Dennis and
# cannot separate them, so naming it for one would be a false attribution
# (D-098). Nothing globs data/geo/coast*.kml, so the coast prefix is safe;
# checked before the rename.
DATA_KML_COAST_2019_09_11 = data_geo("coast2019-09-11.kml")
DATA_KML_COAST_2020_03_31 = data_geo("coast2020-03-31.kml")
# The CONTROL: the 1/1/2006 imagery traced a second time, BLIND - the existing
# line not loaded, so no vertex could be reused (verified: zero shared vertices
# to 1e-9 deg against either earlier tracing). Two independent tracings of one
# image differ only by digitising and registration error, so the pair measures
# exactly what the gate needs. It replaces the fixed-feature control the spec
# originally called for, which Martin ruled against holding out for. See D-089.
DATA_KML_COAST_2006_REPEAT = data_geo("coast2006B_blind.kml")
# Withdrawn 2026-08-29, retained for corroboration and audit only - NOT inputs.
# coast2020 is the one that failed: it sits 0.59 m from the 2026 line when six
# years of retreat should put it ~12 m seaward. coast2006/coast2012 sit near the
# new series and are kept because they agree, not because they are used.
DATA_KML_COAST_SUPERSEDED_DIR = DATA_GEO_DIR / "_superseded"
# The fixed-feature registration control, owed by Martin (three hard-edged
# features, opposite ends plus mid-frontage). Absent is a valid state: Script 40
# reports "control: absent" and its gate treats absent as failing.
DATA_KML_SHORE_CONTROL = data_geo("shore_control.kml")
# DCoast_2015.kml WAS HERE and is DELETED, 2026-08-29 (Martin: "we should remove
# DCoast 2015 as its not verifiable. I cant tell you what it represents"). It had
# been retained as the D-060 regression anchor; that role is gone and is not
# missed, because D-060's published 0.65 m/yr is reproduced WITHOUT it - the 1899
# dune edge against the new 2006 line gives 0.645 m/yr over 107 years, a route
# whose every input has known provenance. Script 40's regression test now uses
# that pairing. See D-087.
OUT_39_RESULTS            = DIR_39 / "39_results.txt"

# Script 26 — Van Willegen et al. (2025) 5-year MSL aggregation (Phase 13)
OUT_26_ANNUAL_PER_WELL    = DIR_26 / "26_msl_annual_per_well.csv"
OUT_26_5YR_PER_WELL       = DIR_26 / "26_msl_5yr_per_well.csv"
OUT_26_5YR_PER_CLUSTER    = DIR_26 / "26_msl_5yr_per_cluster.csv"
OUT_26_5YR_PER_CLUSTER_CENTROID = DIR_26 / "26_msl_5yr_per_cluster_centroid.csv"
OUT_26_5YR_LATEST_PER_WELL = DIR_26 / "26_msl_5yr_latest_per_well.csv"
OUT_26_TRAJECTORY         = DIR_26 / "26_msl_5yr_trajectory.png"
OUT_26_QUADRAT_WELLS      = DIR_26 / "26_msl_5yr_quadrat_wells.png"
OUT_26_MAP                = DIR_26 / "26_msl_5yr_map.png"
OUT_26_RESULTS_TXT        = DIR_26 / "26_msl_results.txt"
# Equilibrium Wetness Index (Script 26 v1.3.x) — structural steady-state spring
# level from the SSM coefficients under long-term mean climate, and the per-well
# observed-vs-predicted MSL5 comparison table.
OUT_26_EWI_PER_WELL       = DIR_26 / "26_equilibrium_wetness_index_per_well.csv"
OUT_26_EWI_MSL5_COMPARISON = DIR_26 / "26_ewi_msl5_comparison.csv"
# EbF vegetation cross-validation (v1.3.3) — generated from the documented
# external Ellenberg dataset (DATA_ELLENBERG_EXT); skipped if that file is absent.
OUT_26_EBF_COMPARISON     = DIR_26 / "26_ebf_comparison.csv"
OUT_26_EBF_SCATTER        = DIR_26 / "26_ebf_prediction_scatter.png"
# Curreli annual-minimum series (D-190): the thresholds' own quantity. One row per
# (well or cluster, window_years, window_end_year); the threshold summary is the
# Table 1.20 source, filtered to window_years == config.CURRELI_MIN_WINDOW_YEARS.
# 26_msl_5yr_cluster_threshold_summary.csv (MSL5 against SD15b/SD16) retired here.
OUT_26_CURRELI_MIN_PER_WELL          = DIR_26 / "26_curreli_min_per_well.csv"
OUT_26_CURRELI_MIN_PER_CLUSTER       = DIR_26 / "26_curreli_min_per_cluster.csv"
OUT_26_CURRELI_MIN_THRESHOLD_SUMMARY = DIR_26 / "26_curreli_min_cluster_threshold_summary.csv"
# MSL5 against the five-year mean annual minimum (T-64): the Methods Supplement's
# S.18 cross-check, emitted rather than "run as part of script verification".
OUT_26_MSL5_MIN5_PER_CLUSTER         = DIR_26 / "26_msl5_vs_min5_per_cluster.csv"
OUT_26_EBF_PREDICTION_SUMMARY = DIR_26 / "26_ebf_prediction_summary.csv"
OUT_26_EBF_BAND_SUMMARY       = DIR_26 / "26_ebf_band_summary.csv"
OUT_26_CURRELI_MIN_QUADRAT_BANDS = DIR_26 / "26_curreli_min_quadrat_bands.csv"   # D-297: quadrat-referenced annual minimum against Curreli
OUT_26_VW_REPRODUCTION        = DIR_26 / "26_vw_reproduction_per_pair.csv"   # pipeline MSL5 vs van Willegen's published, per (piezometer, window-end)
# Metric diagnostics (v1.4.0) — window sensitivity of MSL5 and the precision of
# the two indices, per well and rolled up per cluster. Supplies the cited
# statistics for report §4.8.6 / §6.9 (spring autocorrelation, interannual
# amplitude, index standard errors) so none of them is computed in prose.
OUT_26_METRIC_DIAGNOSTICS = DIR_26 / "26_metric_diagnostics_per_well.csv"
OUT_26_INDEX_PRECISION    = DIR_26 / "26_index_precision_by_cluster.csv"
OUT_26_REPORT_NUMBERS     = DIR_26 / "26_report_numbers.csv"
OUT_26_MSL9_PER_WELL      = DIR_26 / "26_msl9_per_well.csv"        # T-131 / D-291: rolling nine-year MSL per well
OUT_26_MSL9_PER_CLUSTER   = DIR_26 / "26_msl9_per_cluster.csv"     # the same, by cluster (fixed effects, D-202)
OUT_26_METRIC_DIAG_FIG    = DIR_26 / "26_metric_diagnostics.png"
# Supplementary Table S7.1 emitter (v1.5.0). Display-formatted renderings of the
# per-well EWI reconstruction for paste into Supplementary_Material — the CSV via
# Paste Special > Unformatted text, the Markdown for review before pasting.
OUT_26_TABLE_S7_1_CSV     = DIR_26 / "26_table_s7_1_ewi_per_well.csv"
OUT_26_TABLE_S7_1_MD      = DIR_26 / "26_table_s7_1_ewi_per_well.md"
OUT_26_TABLE_S7_2_CSV     = DIR_26 / "26_table_s7_2_vw_datum_offsets.csv"   # per-piezometer datum offset vs van Willegen (Pass 7b)
OUT_26_TABLE_S7_2_MD      = DIR_26 / "26_table_s7_2_vw_datum_offsets.md"
OUT_26_TABLE_S7_3_CSV     = DIR_26 / "26_table_s7_3_quadrat_community_levels.csv"   # D-297: quadrat-ground annual minimum, Curreli band
OUT_26_TABLE_S7_3_MD      = DIR_26 / "26_table_s7_3_quadrat_community_levels.md"

# Script 26b — Van Willegen MSL UKCP18 climate projections (Phase 13, Tool B)
# Pairs with Script 11 Section 5 (Tool A) and Script 26 (observational MSL5).
OUT_26B_PROJECTION_FIG    = DIR_26B / "26b_msl5_ukcp18_projection.png"
OUT_26B_PROJECTION_TABLE  = DIR_26B / "26b_msl5_ukcp18_projection_summary.csv"
OUT_26B_DELTA_H_PER_CLUSTER = DIR_26B / "26b_monthly_delta_h_per_cluster.csv"
OUT_26B_RESULTS_TXT       = DIR_26B / "26b_msl5_ukcp18_results.txt"
# v1.1.0 (2026-05-27) added parallel per-well-aggregation pathway. The
# centroid-fitted summary above remains canonical for Script 26c and for
# the §3.7.5 / §4.8.4 / §4.10.1 report numbers; the per-well summary is a
# secondary artefact that serves as the validation target for the
# Script 19 v2.8.0 viewer ΔMSL5 row. See 26b docstring for the rationale.
OUT_26B_PROJECTION_TABLE_PERWELL = DIR_26B / "26b_msl5_ukcp18_projection_summary_perwell.csv"
OUT_26B_PROJECTION_TABLE_MODEL_A = DIR_26B / "26b_msl5_ukcp18_projection_summary_model_a.csv"            # D-224: centroid pathway, Model A
OUT_26B_PROJECTION_TABLE_PERWELL_MODEL_A = DIR_26B / "26b_msl5_ukcp18_projection_summary_perwell_model_a.csv"  # D-224: per-well pathway, Model A

# Script 26c — MSL5 report-format figures (Phase 13, report companions)
# Re-renders the trajectory and contrast figures cited in §4.8.4 / §4.10.1
# from the canonical Script 26 / 26b / 19 outputs. Added 2026-05-27: these
# constants were referenced by 26c_msl5_report_figures.py but were missing
# from paths.py, so Script 26c could not run; defining them here fixes that.
OUT_26C_TRAJECTORY        = DIR_26C / "fig_msl5_trajectory_report.png"
OUT_26C_CONTRAST          = DIR_26C / "fig_msl5_vs_summer_min_projection.png"
OUT_26C_RESULTS_TXT       = DIR_26C / "26c_results.txt"

# Script 27 — Greyscale figure conversion (Phase 15, post-processing)
# Uses discovery-based rglob over outputs/ — no per-figure path entries needed.
# Output tree mirrors outputs/ structure under outputs_bw/.

# Script 28 — C3 detrend check (Phase 14, cluster framework diagnostics)
OUT_28_DETREND_TABLE = DIR_28 / "28_c3_detrend.csv"
OUT_28_DETREND_MEMO  = DIR_28 / "28_c3_detrend_results.md"
OUT_28_DETREND_PANEL = DIR_28 / "28_c3_detrend_panel.png"

# Script 29 — Within-C3 variance attribution (Phase 14, cluster framework diagnostics)
OUT_29_PANEL_CSV      = DIR_29 / "29_within_c3_variance.csv"
OUT_29_UNIVARIATE_R2  = DIR_29 / "29_univariate_R2.csv"
OUT_29_DROP_ONE       = DIR_29 / "29_drop_one.csv"
OUT_29_MEMO           = DIR_29 / "29_within_c3_variance_results.md"
OUT_29_PANEL_FIG      = DIR_29 / "29_within_c3_variance_panel.png"
OUT_29_HEADLINE       = DIR_29 / "29_headline_models.csv"   # MS S.? headline table: full model per metric
OUT_29_REPORT_NUMBERS = DIR_29 / "29_report_numbers.csv"   # §4.9.2 C3 gradient stats (β₁/β₃/Sy vs inland)

# ── T-91 report-numbers files (1.41.0) ───────────────────────────────────────
OUT_03_REPORT_NUMBERS = DIR_03 / "03_report_numbers.csv"
OUT_06_REPORT_NUMBERS = DIR_06 / "06_report_numbers.csv"
OUT_11B_REPORT_NUMBERS = DIR_11B / "11b_report_numbers.csv"
OUT_11B_THRESHOLD_SOURCE_SENS = DIR_11B / "11b_threshold_source_sensitivity.csv"   # zone counts, Curreli vs handbook v2 (D-242)
OUT_14_REPORT_NUMBERS = DIR_14 / "14_report_numbers.csv"
OUT_15_REPORT_NUMBERS = DIR_15 / "15_report_numbers.csv"
OUT_19_REPORT_NUMBERS = DIR_19 / "19_report_numbers.csv"
OUT_22_REPORT_NUMBERS = DIR_22 / "22_report_numbers.csv"
OUT_23_REPORT_NUMBERS = DIR_23 / "23_report_numbers.csv"
OUT_24_REPORT_NUMBERS = DIR_24 / "24_report_numbers.csv"
OUT_26B_REPORT_NUMBERS = DIR_26B / "26b_report_numbers.csv"
OUT_28_REPORT_NUMBERS = DIR_28 / "28_report_numbers.csv"
OUT_34_REPORT_NUMBERS = DIR_34 / "34_report_numbers.csv"
OUT_37_REPORT_NUMBERS = DIR_37 / "37_report_numbers.csv"
OUT_37B_REPORT_NUMBERS = DIR_37B / "37b_report_numbers.csv"
OUT_36_REPORT_NUMBERS = DIR_36 / "36_report_numbers.csv"

# Script 53 (E14): the forest-side drift in the CCW 1989-96 epoch
DIR_53 = OUT_DIR / "53_ccw_forest_drift"
OUT_53_PER_WELL       = DIR_53 / "53_01_per_well_slopes.csv"
OUT_53_TESTS          = DIR_53 / "53_02_tests.csv"
OUT_53_LOO            = DIR_53 / "53_03_leave_one_out.csv"
OUT_53_DATING         = DIR_53 / "53_04_dating_profile.csv"
OUT_53_FIG            = DIR_53 / "53_05_forest_side_drift.png"
OUT_53_REPORT_NUMBERS = DIR_53 / "53_report_numbers.csv"

# Script 54 (E15): does a dry year prime the warren? The 2006-08 excess as hysteresis
DIR_54 = OUT_DIR / "54_dry_year_hysteresis"
OUT_54_YEARS          = DIR_54 / "54_01_hydrological_years.csv"
OUT_54_WINDOWS        = DIR_54 / "54_02_windows.csv"
OUT_54_RESPONSES      = DIR_54 / "54_03_responses_by_cluster.csv"
OUT_54_TESTS          = DIR_54 / "54_04_tests.csv"
OUT_54_RESIDUALS      = DIR_54 / "54_05_residual_monthly.csv"
OUT_54_FIG            = DIR_54 / "54_06_dry_year_hysteresis.png"
OUT_54_REPORT_NUMBERS = DIR_54 / "54_report_numbers.csv"

# Script 55 - the water-balance residual analysis (spec NRG_spec_water_balance_diagnostic_2026-11-04, D2: tier X,
# opt-in). Fixed Sy from Script 18, the residual read as drainage, and the drainage law regressed on head.
DIR_55 = OUT_DIR / "55_water_balance_drainage"
OUT_55_SURPLUS_VS_DH      = DIR_55 / "55_01_surplus_vs_dh.csv"             # A: cluster-mean month, apparent Sy
OUT_55_SURPLUS_FIG        = DIR_55 / "55_01_surplus_vs_dh.png"
OUT_55_LAW_PER_WELL       = DIR_55 / "55_02_drainage_law_per_well.csv"     # B: line and threshold, per well
OUT_55_LAW_BY_CLUSTER     = DIR_55 / "55_03_drainage_law_by_cluster.csv"
OUT_55_LAW_FIG            = DIR_55 / "55_02_drainage_law.png"
OUT_55_LAW_FIG_LC         = DIR_55 / "55_19_drainage_law_landcover.png"   # D-362: Paper M Figure 6
OUT_55_ET_VS_PET_FIG_LC   = DIR_55 / "55_20_et_vs_pet_landcover.png"      # D-362: Paper M Figure 7
OUT_55_WATER_BALANCE      = DIR_55 / "55_04_water_balance.csv"             # C: annual balance from the fitted law
OUT_55_WINTER_LAW_ET      = DIR_55 / "55_05_winter_law_et.csv"             # D: winter law, ET backed out
OUT_55_ET_MONTHLY         = DIR_55 / "55_06_et_monthly.csv"
OUT_55_ET_VS_PET_FIG      = DIR_55 / "55_05_et_vs_pet.png"
OUT_55_SHARE_FIG          = DIR_55 / "55_06_drainage_share.png"   # D: the §7.1 share, with the Stage I Sy bracket
OUT_55_SENSITIVITY        = DIR_55 / "55_07_sensitivity.csv"               # E: CEH11, below-ground, Script 17 Sy
OUT_55_INTERCEPTION_SCAN  = DIR_55 / "55_08_interception_scan.csv"         # F: forest closure scan
OUT_55_SPLIT_SAMPLE       = DIR_55 / "55_09_split_sample.csv"              # G: Script 48's rule, windowed Sy
OUT_55_CCW_HINDCAST       = DIR_55 / "55_10_ccw_hindcast.csv"              # G: Script 39's series and censoring
OUT_55_DRY_LAW_PER_WELL   = DIR_55 / "55_11_dry_month_law_per_well.csv"    # H: dry-month drainage law
OUT_55_DRY_LAW_BY_CLUSTER = DIR_55 / "55_12_dry_month_law_by_cluster.csv"
OUT_55_WINTER_SY_PER_WELL = DIR_55 / "55_13_winter_sy_per_well.csv"        # I: winter joint fit of Sy and drainage
OUT_55_WINTER_SY_CLUSTER  = DIR_55 / "55_14_winter_sy_by_cluster.csv"
OUT_55_WINTER_SY_FIG      = DIR_55 / "55_13_winter_sy_bracket.png"
OUT_55_SAMEBASIS          = DIR_55 / "55_15_samebasis_per_well.csv"      # J: WB vs Model B drainage share, same basis (T-215)
OUT_55_LATERAL_INFLOW     = DIR_55 / "55_16_lateral_inflow_tests.csv"     # K: the C3 surplus, S_a against lateral inflow (T-215)
OUT_55_FALL_PER_WELL      = DIR_55 / "55_17_fall_water_balance.csv"      # L: the water balance over the 2009 fall (2026-11-30)
OUT_55_FALL_FIG           = DIR_55 / "55_18_fall_water_balance_map.png"  # L: its map
OUT_55_REPORT_NUMBERS     = DIR_55 / "55_report_numbers.csv"               # wb_*

# Script 56 (J-36): forest against warren - when did one respond and the other not?
DIR_56 = OUT_DIR / "56_forest_warren_divergence"
OUT_56_MONTHLY        = DIR_56 / "56_01_group_series_monthly.csv"
OUT_56_WATER_YEARS    = DIR_56 / "56_02_water_years.csv"
OUT_56_WET_WINDOWS    = DIR_56 / "56_03_wet_windows.csv"
OUT_56_WELLS          = DIR_56 / "56_04_wells_by_water_year.csv"
OUT_56_FIG            = DIR_56 / "56_05_forest_warren_divergence.png"
OUT_56_REPORT_NUMBERS = DIR_56 / "56_report_numbers.csv"

