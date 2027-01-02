# Newborough Warren Groundwater Analysis Pipeline
## Script Input/Output Reference

This document describes the data flow between the pipeline scripts: which files each script reads, which it produces, and which outputs feed into the paper as figures or tables, or into downstream scripts.

**Generated from automated I/O audit of `src/` against GitHub `main`.**

**Run order:** 01 → 01b (water table) → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 (suite a–e) → 10 (suite i, a, b, c, d, e, f, g, h, j, k, l, m, n) → 11 → 11b → 11c → 00 → 14 → 14b → 12 → 13 → 15 → 17 → 16 → 18 → 19 → 20 → 21 → 25 (coastal) → 22 → 23 → 24 → 26 (van Willegen MSL) → 26b (UKCP18 MSL projection) → 26c (MSL5 report figures) → 28 (C3 detrend check) → 29 (within-C3 variance) → 30 (C4 drainage identifiability) → 32 (differential movement) → 33 (envelope amplification) → 35 (per-well amplification) → 36 (absolute climate trend) → 37 (driver validation) → 37b (driver footing) → 24b (residual climatology) → 31 (cluster validation) → 31b (separation vs recoverability) → 34 (window sensitivity) → 38 (coastal transect) → 39 (CCW hindcast) → 40 (shoreline retreat) → 41 (canopy cover) → 09f (management-effects synthesis) → 09g (mechanism diagrams) → 27 (greyscale, on demand) → 43 (Ranwell sites) → 44 (Ranwell hindcast) → 45 (wet-area model) → 46 (wet-area feed) → 47 (hindcast film, on demand) → 47c (depth to water at its wettest and driest) → 47d (that depth against the satellite) → 48 (Pastas cross-check) → 50 (record length, opt-in) → 48b (Pastas robustness check, opt-in) → 48c (estimator synthetic test, opt-in) → 39b (2005–09 hindcast, opt-in) → 48d (split at the early wells, opt-in) → 39c (the two extremes together, opt-in) → 39d (the wet run of 1998–2002, opt-in) → 48e (the fitted floor as a balance level, opt-in) → 48f (the balance level from the shore inland, opt-in) → 48g (the two models under the forest, opt-in) → 48h (a balance level that moves with earlier weather, opt-in) → 48i (Pastas on 2005–09 and 1951–53, opt-in) → 48j (the rain gauges against RAF Valley, opt-in) → 48k (the main tests on other rain, opt-in) → 26e (where the 2009 fall started, opt-in) → 48l (Paper M's fixed floor at 3.0 m, opt-in) → 48m (the dome's share of the balance level, opt-in) → 48n (can the record tell a moving level from a still one, opt-in) → 48o (is it the dome, and is it flooding, opt-in) → 48p (the weather of the test periods, opt-in) → 48q (Ranwell's seasons on his own rain, opt-in) → 48r (borrowed coefficients against distance, opt-in) → 48s (the wells by the felled block, opt-in) → 48t (the 2026 forecast test, opt-in) → 48u (two learnt models, opt-in) → 48v (a moving level near the forest, opt-in) → 48w (the weather alone, opt-in) → 48x (two other yardsticks, opt-in) → 31c (how firm the cluster tree is, opt-in) → 48y (the mean spring level from a short record, opt-in) → 48z (the fitted level's ceiling in a drier climate, opt-in) → 57 (the fitted level in 1989-96 and 2005-09, opt-in) → 58 (the wells against the lake, opt-in)

**<!--PL:total-->105<!--/PL:total--> registered pipeline steps across <!--PL:phases-->22<!--/PL:phases--> phases** (canonical count: `pipeline_manifest.json`, stamped here by `tools/sync_index_counts.py`). By tier: <!--PL:analytical-->46<!--/PL:analytical--> analytical, <!--PL:display-->10<!--/PL:display--> display/utility, <!--PL:diagnostic-->49<!--/PL:diagnostic--> diagnostic. By execution: <!--PL:default-->57<!--/PL:default--> in a default pass, <!--PL:optin-->45<!--/PL:optin--> opt-in, and 2 on demand (Scripts 27 and 47). The two breakdowns partition the same steps on different axes and are not additive with one another.

Phases 1–11 produce the main analytical results documented in the report. Phase 12 (Scripts 22–24) runs supplementary diagnostics. Phase 13 runs the van Willegen et al. (2025) MSL analyses — observational 5-year MSL aggregation (Script 26, step 31), the UKCP18 RCP8.5 climate-projection companion (Script 26b, step 32), and the report-format MSL5 figures cited in §4.8.3 and §4.13.1 of the main report (Script 26c, step 33). Phase 14 runs the cluster framework diagnostics: the C3 detrend check (Script 28, step 35, validating the aquifer-architecture framing of §5.1 by testing whether C3 ≠ C2 + coastal drift) and the within-C3 variance attribution (Script 29, step 36, characterising the hydrogeological structure within C3 by regressing per-well metrics against five spatial/hydrogeological predictors), and the C4 drainage identifiability diagnostic (Script 30, step 37, testing directly whether C4's low β₃ is a β₂/β₃ degeneracy artefact and finding it is not — the centroid β₃ is cleanly identified, the low value is real) — documented in §5.1.1 and §4.2.2 of the main report and §S.19 of the Methods Supplement. Phase 15 runs six observed-change/envelope/driver-validation scripts, all analytical-default: secular differential water-table drift (Script 32, step 38, report Fig 76), climate-swing amplification and drought-floor surface (Script 33, step 39, report Figs 78 and 59), the per-well climate-sensitivity coefficient (Script 35, step 40), the absolute climate-removed secular trend map (Script 36, step 41, Figure 77), the predicted-vs-observed driver-change validation (Script 37, step 42), and the comparative driver footing across forest/scrape/coast on common currencies (Script 37b, step 43). Phase 16 runs the MSL5 two-window sensitivity demonstration for §5.7.5 (Script 34, step 47), the coast-to-inland MAM transect observational δ₀ diagnostic for §4.10.4 (Script 38, step 48) and the SSM hindcast against the 1989–96 CCW record (Script 39, step 49) — all three analytical-default — alongside its remaining opt-in supplementary diagnostics: cluster-stratified residual climatology (Script 24b, step 44), independent k=5 partition validation (Script 31, step 45) and its separation-vs-recoverability companion (Script 31b, step 46), which run only with `--with-supplementary`. Phase 17 runs two synthesis figures and the greyscale figure-conversion utility. Script 09f (step 52) is a display/utility synthesis figure — the spatial-reach comparison of management interventions and coastal retreat cited in §5.8 of the main report; it reads outputs produced earlier in the same pass (Scripts 20, 25, 09d, 10a) and runs late so those already exist, falling back to documented defaults with warnings only on a partial run (see the two-pass note). Script 09g (step 53) is the mechanism-diagram grid plus the coastal reach schematic for §5.8 (display/utility; schematic, not to scale) — it reads the 09f reach profile emitted moments earlier in the same pass, the 10m WMC3 BACI and the 10a clearfell steps, with the same first-pass fallback pattern. The greyscale figure-conversion utility (Script 27, step 54) then converts all colour figures — including 09f's and 09g's — to journal-ready greyscale as a callable post-processing step, retained in `run_analysis.py` but not treated as an analytical phase. Phase 18 (Scripts 45–47, steps 57–62) is the Sentinel-2 wet-area line, all display tier (D-178): `45_wet_area_model.py` (step 57) fits the two Band-8 area curves — open water and wet floor, each area = a·exp(b·h) against the reference-network median well level — from the committed 43-scene series in `data/sentinel/` and drives phase-27's monthly recurrence level through them; `46_wet_area_feed.py` (step 58) assembles those curves, the per-cell switching levels and the level history into the public feed `living/wet_area_model.json` (schema nw-wet-area-1) that the forecaster and scenario viewer read, fitting nothing; `47_hindcast_film.py` (step 60) renders the century hindcast film, on demand only (`--hindcast-film`), one frame per month of the RAF Valley record. The line is an illustration of the area–level relationship on the Sentinel grid, not a flood map (D-177).

The main analytical script for Phase 11 (step 27) is `25_coastal_gradient.py`. Phase 13 contains three scripts: `26_van_willegen_msl.py` (step 31, observational MSL5 aggregation, the report's §4.8.3 monitoring metric), `26b_van_willegen_msl_projections.py` (step 32, the sustained MSL5 response to UKCP18 RCP8.5 50th-percentile scenarios on each cluster's Model B coefficients, D-216; C4 withheld as not identified), and `26c_msl5_report_figures.py` (step 33, report-format MSL5 figures for §4.8.3 and §4.13.1 of the main report — a display-only companion that reads only canonical outputs from Scripts 26, 26b and 19). Phase 14 contains three scripts: `28_c3_detrend_check.py` (step 35, the H0 test that C3 wells de-trended against the Script 25 forest-free linear-capped gradient remain C3 rather than collapsing to C2), `29_c3_within_variance_check.py` (step 36, the within-C3 panel regression of nine per-well behavioural metrics against five spatial and hydrogeological predictors), and `30_c4_drainage_identifiability.py` (step 37, the C4 drainage identifiability diagnostic — collinearity/VIF, displacement-signal, recession and water-balance-closure tests plus a per-well panel, establishing that C4's low centroid β₃ is real rather than a β₂/β₃ degeneracy artefact). Phase 15 adds six observed-change/envelope/driver-validation scripts, all analytical-default: `32_differential_movement.py` (step 38, report Fig 76), `33_envelope_amplification.py` (step 39, report Figs 78 and 59), `35_per_well_amplification.py` (step 40, the per-well climate-sensitivity coefficient — Paper 1 aquifer characterisation), `36_absolute_climate_trend.py` (step 41, the absolute climate-removed per-well secular trend map, Figure 77), `37_driver_validation.py` (step 42, the per-driver scale-factor regression validating Script 20's modelled fields against Script 36's climate-corrected trends), and `37b_driver_footing.py` (step 43, the Part B comparative footing of forest/scrape/coast on common currencies). Phase 16 contains eight steps that regenerate with the pipeline (Scripts 40 and 41, steps 49 and 50, are described below with the rest of Phase 16): `24b_residual_climatology.py` (step 44, opt-in, cluster-stratified residual climatology), `31_cluster_validation.py` (step 45, opt-in, independent k=5 partition validation), `31b_separation_vs_recoverability.py` (step 46, opt-in, the separation-vs-recoverability companion), `34_window_sensitivity.py` (step 47, analytical-default, the §5.7.5 all-pairs MSL5 two-window sensitivity demonstration figure), `38_coastal_transect.py` (step 48, analytical-default, the §4.10.4 coast-to-inland MAM transect observational δ₀ diagnostic), and `39_ccw_hindcast.py` (step 49, analytical-default, the SSM hindcast against the 1989–96 CCW dipwell record — the pipeline's only out-of-sample validation of the state-space model, and the one step that reads a raw input no earlier step produces). The synthesis figures for Phase 17 are `09f_management_effects.py` (step 52, the management-vs-coastal spatial-reach figure for §5.8; two-pass, reading Scripts 20/25/09d/10a with documented fallbacks) and `09g_mechanism_diagrams.py` (step 53, the mechanism grid + coastal reach schematic for §5.8; reads 09f_01/10m/10a via `utils/mechanism_fig_utils.py` with the same fallback pattern); the greyscale utility for Phase 17 (step 54) is `27_greyscale_figures.py`. Two further diagnostics sit inside earlier phases as successors to their data source: `11c_pflood_achievability.py` (Phase 3, step 14, the per-well categorical priority map for §5.9 / Conclusion 6 reading Script 11b's per-well m_P table) and `14b_year_of_crossing.py` (Phase 4, step 17, the bootstrap year-of-crossing diagnostic for §7 Conclusion 13 reading Script 14's annual summer-min series). References to "Script 25" mean coastal-gradient; "Script 26" means van Willegen MSL and the equilibrium wetness index; "Script 26b" means UKCP18 MSL projection; "Script 26c" means MSL5 report-format figures; "Script 09f" means management-vs-coastal spatial-reach synthesis; "Script 09g" means the mechanism-diagram grid + coastal reach; "Script 27" means greyscale post-processing; "Script 28" means C3 detrend check; "Script 29" means within-C3 variance attribution; "Script 30" means C4 drainage identifiability; "Script 36" means absolute climate-removed secular trend; "Script 37" means driver validation; "Script 37b" means comparative driver footing; "Script 38" means coast-to-inland MAM transect; "Script 39" means the CCW 1989–96 hindcast; "Script 11c" means P_flood achievability map; "Script 14b" means bootstrap year-of-crossing.

Note on Script 11 (forecasting thresholds, Phase 3 / step 12). Section 5 of that script is a per-cluster empirical spring MSL transfer function, the predictive companion to Script 26's monitoring metric. The transfer function reads from `03_regional_averages.csv` and produces cluster MSL_y forecasts from antecedent winter peak and Oct–May P/PET. See the per-script entry for Script 11 below and §S.18b of the Methods Supplement.

Script 09 is a modular suite orchestrated by `run_09_scraping.py` (09a → 09b → 09c → 09d → 09e). Script 10 is a modular suite orchestrated by `run_10_clearfell.py`. The full sub-script set is 10a–10n (`run_10_clearfell.py` `SUBSCRIPTS`; the manifest's `clearfell_substeps`); 10i (CEH34 donor-regression hindcast) runs first as a prerequisite for 10a/10b/10e/10h, 10j (direct Impact-vs-Edge contrast) runs after 10d's summer-minima output is available, 10k/10l (the four-zone pooled-panel BACI at monthly and summer-minimum resolution) run next — 10l reads 10d's summer-minima frame — and 10m (the WMC3-versus-forest-control dual-panel intervention figure) runs last as a display figure, reading the 10a ANCOVA clearfell headline (`10a_report_numbers.csv`) live for its on-figure reconciliation note. Within the suite, 10c (forest zone spatial analysis) is treated as supplementary and 10m is a display figure, while the other twelve sub-scripts (10n, the forest-normalised synthetic control, runs after 10f) contribute to the primary report results. All sub-modules can be run independently provided their upstream Phase 1–2 outputs exist.

> **Step numbering convention.** The canonical step numbers are those reported by `run_analysis.py` (1–<!--PL:total-->105<!--/PL:total-->; the manifest's `index`). Two of those steps — Step 10 (`run_09_scraping.py`) and Step 11 (`run_10_clearfell.py`) — are wrapper scripts that invoke a fixed ordered set of sub-scripts. Section headings and inline annotations under those two steps use a stable sub-step label (e.g. `Step 9.2` for `09b_scraping_propagation`, `Step 10.5` for `10d_summer_minima`). Sub-step labels are stable: adding a new sub-script appends at the end of the suite rather than renumbering downstream steps. Note that the wrapper-script label strings printed by `run_analysis.py` (e.g. `"Clear-fell BACI analysis suite (10a–10j)"`) are console banners only and may lag the live sub-script set; the authoritative sub-script set is the one run by the wrapper itself (`run_10_clearfell.py`) and documented per-script below.

## Two-pass execution (recommended for new datasets)

Three scripts read Specific-Yield (Sy) values that are produced later in the pipeline:

| Script | Step | Reads (via `scraping_common`) | Producer | Producer step |
|---|---|---|---|---|
| `09b_scraping_propagation.py` | 9.2 | `load_cluster_params()` → Script 18 Sy | Script 18 | 23 |
| `09d_scenario_comparison.py`  | 9.4 | `load_cluster_params()` → Script 18 Sy | Script 18 | 23 |
| `21_forestry_scenarios.py`    | 26  | `load_cluster_params()` → Script 18 Sy | Script 18 | 23 |

All three scripts load cluster parameters (β, Sy, h_disp) via
`scraping_common.load_cluster_params()`, which consolidates from Scripts 01,
03, and 17. On a fresh first-pass run, Script 18 hasn't produced its Sy
estimates yet, so `load_cluster_params()` will fail. Scripts 09b's summer
scenario has a local `SY_FALLBACK = 0.20` for this case.

**For accurate scenario figures on a new dataset, run the pipeline twice:**

```
# pass 1 — fits the SSM, computes Sy, but 09b/09d use Sy fallbacks
python run_analysis.py --full

# pass 2 — re-runs Phase 3 with canonical Sy from Script 17
python run_analysis.py --from 9
```

## Other ordering constraints

- Script 17 (WTF Sy) must run before Script 16 (water balance — uses cluster Sy).
- Script 18 (WTF spatial) must run before Script 19 (spatial groundwater — uses well-level Sy).
- Script 11b requires outputs from Scripts 11 (P_flood equations) and 06 (extended Pearson audit).
- Script 21 requires `03_regional_averages_maod.csv` from Script 03, plus Scripts 10a (BACI step) and 10e (β₂ multiplier). The summer-minimum companion (`21_forestry_06`) additionally reads `03_regional_averages.csv` (cluster-centroid hydrographs, for the amplification factors) and the Script 17 WTF Sy table (`17_wtf_01_sy_estimates.csv`).
- Script 14 requires `00_02_well_network_summary.csv` from Script 00 and `02_cluster_stats.csv` from Script 02.
- Sub-script 10i (CEH34 hindcast) is a prerequisite for 10a / 10b / 10e / 10h and must run first within the Script 10 suite; 10d, 10f, 10j, 10k, and 10l do not consume the hindcast.
- Sub-script 10j (direct Impact-vs-Edge contrast) reads `10d_01_summer_minima.csv` from Script 10d and must run after 10d within the Script 10 suite.
- Sub-scripts 10k / 10l (four-zone pooled-panel BACI) run last within the Script 10 suite; 10l reads `10d_01_summer_minima.csv` from Script 10d and must run after 10d.

## Consolidated pipeline parameters (`pipeline_params.py`)

All derived values needed by downstream scenario scripts are consolidated
into a single CSV: `outputs/01_data_prep/pipeline_scenario_params.csv`.

Script 01 writes this file at the end of data preparation, opportunistically
reading from existing upstream outputs. Later scripts update it in place:

```
pipeline_params.write_initial_params()     [Script 01]
  Writes: pipeline_scenario_params.csv
  Reads (if available): Scripts 03, 10e, 17 outputs
  Falls back to defaults with source_*="defaults" flag

pipeline_params.update_beta_coefficients() [Script 03]
  Updates: beta_1, beta_2, beta_3 per cluster

pipeline_params.update_peak_months()       [Script 03]
  Updates: peak_month per cluster

pipeline_params.update_b2_multipliers()    [Script 10e]
  Updates: clearfell_b2_mult, thinning_b2_mult

pipeline_params.update_specific_yield()    [Script 17]
  Updates: Sy per cluster

pipeline_params.load_params()              [09b, 09d, 19, 21]
  Returns: {clusters, peak_months, clearfell_b2_mult,
            thinning_b2_mult, broadleaf_b2_summer,
            broadleaf_b2_winter, summer_P, summer_PET,
            all_pipeline}
```

The CSV schema:

| Column | Source | Updated by |
|--------|--------|------------|
| Cluster | C1–C5 | Script 01 |
| beta_1, beta_2, beta_3 | SSM coefficients | Script 03 |
| Sy | Specific yield (cluster median) | Script 17 |
| h_disp | DRAINAGE_DATUM + mean_depth | Script 01 |
| forest | True for C4, C5 | config.py |
| peak_month | Calendar month of peak water table | Script 03 |
| clearfell_b2_mult | BACI-corrected Edge ratio (not used by the forestry scenarios of 09d, 19 and 21, which since D-239 take `clearfell_common.load_clearfell_impact_b2_multiplier()`) | Script 10e |
| thinning_b2_mult | 50% of clearfell effect | Script 10e |
| broadleaf_b2_summer | Summer deciduous phenology (1.0750) | config.py |
| broadleaf_b2_winter | Winter deciduous phenology (0.8817) | config.py |
| summer_P | Mean Jun–Sep P (m/month) | Script 01 |
| summer_PET | Mean Jun–Sep PET (m/month) | Script 01 |
| source_* | "defaults" or "pipeline" per field | — |

On a fully-run pipeline, all `source_*` columns read "pipeline" and
`load_params()` returns `all_pipeline=True`.

## Legacy parameter functions (`scraping_common.py`)

Three functions in `scraping_common.py` remain functional as fallbacks.
New code should prefer `pipeline_params.load_params()`.

```
load_cluster_params()
  Reads: 03_03_cluster_mechanistic_coefficients.csv (β₁, β₂, β₃)
         18_wtf_01_well_sy_estimates.csv (Sy, cluster median)
         01_wells_clean.csv + DRAINAGE_DATUM (h_disp)
  Returns: {C1: {b1, b2, b3, Sy, h_disp, forest}, ...}

load_summer_climate()
  Reads: 01_climate.csv (Jun–Sep mean P and PET)
  Returns: (summer_P, summer_PET)

compute_scenario_bars(cluster_params, summer_P, summer_PET)
  Reads: config.py (UKCP18 scalers, interception), clearfell_common (B2 mult)
  Returns: {scenario: {cluster: mm_we_per_month}}

compute_scenario_bars_from_params()
  Wrapper: loads everything from pipeline_params, falls back to above
  Returns: (scenario_values, cluster_params, summer_P, summer_PET)
```

**True constants** (do not change with data) live in `config.py`:
`DRAINAGE_DATUM`, `FOREST_INTERCEPTION`, `BROADLEAF_INTERCEPTION`,
`BROADLEAF_B2_WINTER`, `BROADLEAF_B2_SUMMER`, `UKCP18_*` scalers.

## Data directory structure

```
data/                          ← raw input data (never modified)
  *.csv                        ← raw well, climate, metadata tables
  geo/                         ← geographic inputs (DEM + KML), resolved via paths.data_geo()
outputs/                       ← all generated outputs
  00_climate_summary/
  01_data_prep/                ← (intermediates live in outputs/ root)
  02_clustering/
  03_state_space_model/
  04_cluster_visualisations/
  05_pearson_affinity/
  06_pearson_extended/
  07_spatial_coefficients/
  08_model_benchmarking/
  09_scraping_intervention/    ← all 09a–09e outputs land here
  10_clearfell_baci/           ← all 10a–10b, 10d–10m outputs land here
  10c_forest_zone_analysis/    ← 10c-specific subfolder
  11_forecasting_thresholds/
  11b_spatial_thresholds/
  12_figure_site_overview/
  13_figure_experimental_design/
  14_climate_projections/
  15_depth_dependent_pet/
  16_water_balance/
  17_wtf_specific_yield/
  18_wtf_spatial/
  19_spatial_groundwater/
  20_spatial_figures/
  21_forestry_scenarios/
  22_residual_lag_analysis/
  23_ridge_recharge_lag_test/
  24_residual_seasonality/
  25_coastal_gradient/
  26_van_willegen_msl/
  26b_van_willegen_msl_projections/
  26c_msl5_report_figures/
  27_greyscale_figures/         ← step 53 post-processing utility writes here when invoked
  28_c3_detrend/                ← step 34 (Phase 14, cluster framework diagnostics)
  29_within_c3_variance/        ← step 35 (Phase 14, cluster framework diagnostics)
  30_c4_drainage_identifiability/ ← step 36 (Phase 14, cluster framework diagnostics)
src/
  utils/
    config.py               ← cluster colours/labels, DRAINAGE_DATUM, HEADLINE_LAG, FOREST_INTERCEPTION, FOREST_CIDS, ecological thresholds, UKCP18 scenario factors, BROADLEAF_B2_WINTER, BROADLEAF_B2_SUMMER
    data_utils.py           ← cleaning, normalisation, CUSUM helpers
    map_utils.py            ← DEM hillshade, KML, IDW surface
    model_utils.py          ← SSM fitting (build_ssm_frame, fit_ssm, fit_ssm_intercept, simulate_ssm, pflood_lambda, monthly_perturbation)
    paths.py                ← all path constants — single source of truth
    pipeline_params.py      ← consolidated scenario parameter file (write/update/read)
                               + write_initial_params()        — called by Script 01
                               + update_beta_coefficients()    — called by Script 03
                               + update_peak_months()          — called by Script 03
                               + update_b2_multipliers()       — called by Script 10e
                               + update_specific_yield()       — called by Script 17
                               + load_params()                 — called by 09b, 09d, 19, 21
    clearfell_common.py     ← shared 5-tier well lists & BACI helpers for Script 10 suite
    scraping_common.py      ← shared constants, well lists, era definitions for Script 09 suite
                               + load_cluster_params()         — legacy: consolidated β, Sy, h_disp
                               + load_summer_climate()         — legacy: summer mean P/PET
                               + compute_scenario_bars()       — per-cluster scenario values
                               + compute_scenario_bars_from_params() — wrapper using pipeline_params
```

## Raw data inputs (`data/`)

*CSV tables sit in `data/`; the DEM and all KML layers below live in `data/geo/` and are resolved via `paths.data_geo()` (never hardcode geo filenames outside `paths.py`).*

| File | Description | Used by |
|---|---|---|
| `Newborough_Cleaned_For_Model.csv` | Raw dipwell records | 01 |
| `well_metadata.csv` | Well coordinates, ground (DEM and DGPS) and pipe-top elevations, upstands, distance to coast | 01 |
| `RAF_Valley_Climate.csv` | Monthly P, max/min T, sun hours | 01 |
| `data/midas_rain/gauges_monthly_v202607.csv` | Monthly rain at public gauges within 30 km. Llanfaglan's months, scaled to 1.161 × RAF Valley, are the rain of `01_climate.csv` from July 1991 to December 2025; RAF Valley's × 1.161 elsewhere (D-394; `src/utils/warren_rain.py`; `01_rain_record.csv` shows each month's source) | 01, 48j |
| `newborough_dem.tif` | LiDAR DEM | 04, 05, 06, 07, 08, 12, 13, 19, 20 (via `map_utils.load_dem_hillshade`) |
| `Features.kml` | Site features (slack boundaries, broadleaf restock, etc.) | 04, 06, 07, 08, 12, 13 (via `map_utils.add_kml_features`) |
| `streams.kml` | DEM surface routing (GRASS r.watershed); drawn only beside the groundwater flow field (D-215) | 01b, 20 |
| `clearfell.kml` | Clear-fell block boundary | 12, 13 |
| `broadleaf_restock.kml` | Broadleaf restocking block | 12, 13 |

---

## Per-script reference

### Phase 1 — Core LCSC Chain

#### Step 1 — 01_data_prep

**Purpose.** Cleans raw dipwell and climate data, applies QC, splits into reference (<!--PL:wells_reference-->66<!--/PL:wells_reference--> wells) and extended networks, exports upstand/elevation lookup, computes Thornthwaite PET.

**A missing rainfall month is missing, not dry.** The Met Office marks a month with more than two days unmeasured as `---`. Until 2026-08-23 that was read as `"0"`, and June 1941 — the only gap in the whole 95-year file — entered the pipeline as the driest month on record. It is now carried as `NaN`, and the run prints which months were affected. Downstream that is handled rather than propagated: `make_table1_annual_climate` counts complete months, flags 1941, and drops it from the long-term mean row; every other reader of `01_climate.csv` either slices to the well record or drops NaN before use. The one number it moves is `summer_P` in `pipeline_scenario_params.csv`, +0.17 mm/month, because `load_summer_climate()` averages June across all 95 years. See D-070 and `data/CLIMATE_PROVENANCE.md`.

**Reads.**

- `RAF_Valley_Climate.csv` (raw data)
- `well_metadata.csv` (raw data)
- `Newborough_Cleaned_For_Model.csv` (raw data)

**Writes.**

- `01_climate.csv`
- `01_locations.csv`
- `01_wells_clean.csv`
- `01_wells_clean_maod.csv`
- `01_wells_extended.csv`
- `01_wells_reference.csv`
- `01_well_elevations.csv`
- `01_data_prep/pipeline_scenario_params.csv` — consolidated scenario parameters (updated by Scripts 03, 10e, 17)


#### Step 3 — 02_clustering

**Purpose.** Behavioural Ward's-distance clustering on the 66-well reference network. Produces k=5 partition (canonical), dendrogram, validation plots, bootstrap stability diagnostics, cluster amplitude descriptors.

**Reads.**

- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_wells_clean.csv` (Script 01 (step 1))
- `01_wells_reference.csv` (Script 01 (step 1))
- `02_06_coassignment_heatmap_k{k}.png` (Script 02 (step 3))
- `02_07_cluster_membership_k{k}.csv` (Script 02 (step 3))

**Writes.**

- `02_cluster_stats.csv`
- `02_10_cluster_amplitude_boxplot.png`
- `02_08_cluster_amplitude_per_well.csv`
- `02_09_cluster_amplitude_summary.csv`
- `02_03_cluster_hydrographs_wb.png`
- `02_01_dendrogram.png`
- `02_05_bootstrap_stability_per_well.csv`
- `02_04_bootstrap_stability_summary.csv`
- `02_02_validation_plots.png`
- `02_02b_validation_k_sweep.png`

**Other.**

  - `OUT_02_COASSIGN_HEATMAP` passed to `str`
  - `OUT_02_MEMBERSHIP_SWEEP` passed to `str`


#### Step 4 — 03_state_space_model

**Purpose.** Per-well SSM fitting (β₁, β₂, β₃) and cluster-mean LCSC mechanism. Produces master coefficient table, cluster mechanistic table, regional and mAOD averages, peak-month export. Single canonical source for SSM coefficients.

**Reads.**

- `data` (raw data)
- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))
- `01_wells_clean_maod.csv` (Script 01 (step 1))
- `01_well_elevations.csv` (Script 01 (step 1))
- `02_08_cluster_amplitude_per_well.csv` (Script 02 (step 3))
- `03_01_mechanistic_signatures.png` (Script 03 (step 4))

**Writes.**

- `03_regional_averages_maod.csv`
- `03_master_data.csv`
- `03_regional_averages.csv`
- `03_02_cluster_summary_table.csv`
- `03_03_cluster_mechanistic_coefficients.csv`

**Other.**

  - `INT_WELL_ELEVATIONS` passed to `build_upstand_lookup`
  - `OUT_03_SIGNATURES` passed to `make_signatures_figure`


#### Step 5 — 04_cluster_visualisations

**Purpose.** Core cluster architecture map and extended visualisations.

**Reads.**

- `data` (raw data)
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))

**Writes.**

- `04_01_core_architecture_map.png`

**Other.**

  - `DATA_DIR` passed to `add_kml_features, load_dem_layer`


### Phase 2 — Pearson Membership Audit

#### Step 6 — 05_pearson_affinity

**Purpose.** Pearson cluster-membership audit for the reference network — confidence map.

**Reads.**

- `data` (raw data)
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))

**Writes.**

- `05_pear_membership_audit.csv`
- `05_pear_01_spatial_confidence_map.png`

**Other.**

  - `DATA_DIR` passed to `add_kml_features, load_dem_layer`
  - `INT_WELLS_CLEAN` passed to `load_matrix`


#### Step 7 — 06_pearson_extended

**Purpose.** Pearson audit for the extended network (FE wells, LIS, etc.) — affinity chart and integration map.

**Reads.**

- `data` (raw data)

**Writes.**

- `06_pear_membership_audit_sitewide.csv`

**Other.**

  - `DATA_DIR` passed to `add_kml_features`


### Phase 3 — Model Diagnostics & Intervention Analysis

#### Step 8 — 07_spatial_coefficients

**Purpose.** Maps β₁, β₂, β₃, R² across the site (reads pre-fitted coefficients from 03_master_data).

**Reads.**

- `data` (raw data)
- `03_master_data.csv` (Script 03 (step 4))
- `01_well_elevations.csv` (Script 01 (step 1))

**Other.**

  - `DATA_DIR` passed to `add_kml_features, load_dem_hillshade`


#### Step 9 — 08_model_benchmarking

**Purpose.** LCSC vs Traditional Linear Model benchmarking (NSE/R² improvement maps, CEH6 showdown figure, Table 16). The source CSV is named 08_lcsc_04_table3_benchmark_summary.csv for historical reasons; the table it fills is report Table 16.

**Reads.**

- `data` (raw data)
- `08_lcsc_04_table3_benchmark_summary.csv` (Script 08 (step 9))

**Other.**

  - `OUT_08_TABLE3_SUMMARY` passed to `export_table3_summary`
  - `DATA_DIR` passed to `add_kml_features`


#### Step 9.1 — 09a_paired_baci

**Purpose.** Hierarchical paired BACI for the scraping intervention (CEH36, CEH18, CEH21, CEH22). β₃ era testing, full parameters, Table 9.

**Writes.**

- `09_scrape_03_baci_shifts.csv`
- `09_scrape_07_beta3_confidence.png`
- `09_scrape_02_beta3_significance.csv`
- `09_scrape_01_full_parameters.csv`
- `09_scrape_04_net_benefits.csv`
- `09_scrape_report_numbers.csv`
- `09_scrape_04b_beta3_era_summary.csv`
- `09_tier1_final_cusum.csv`
- `09_scrape_05_tier1_background_drift.png`
- `09_scrape_06_tier2_scraping_signal.png`


#### Step 9.2 — 09b_scraping_propagation

**Purpose.** Split-window SSM fitting with BACI correction against distant controls; tests whether scraping propagated uphill into the forest interior. Centroid summaries for C3+CEH31 and C4. Scenario comparison bar charts.

**Reads.** Cluster parameters via `scraping_common.load_cluster_params()` and
`load_summer_climate()` (which consolidate from Scripts 01, 03, 17). Also reads
directly:

- `01_climate.csv` (Script 01)
- `01_locations.csv` (Script 01)
- `03_master_data.csv` (Script 03)
- `03_regional_averages.csv` (Script 03)
- `01_wells_clean.csv` (Script 01)
- `01_wells_extended.csv` (Script 01)

**Note:** The hardcoded fallback parameter dict and `h_aod` formulation have
been removed. All cluster parameters (β, Sy, h_disp) now come from
`scraping_common.load_cluster_params()`, which reads from Scripts 03 and 17
at runtime. If you rerun Script 03 or 17 with new data, the scenario figures
update automatically on the next 09b run.

**Writes.**

- `09b_02_centroid_summaries.csv`
- `09b_01_individual_well_baci.csv`
- `09b_04_scenario_comparison.jpg`
- `09b_04_scenario_comparison.csv`
- `09b_05_summer_scenario_comparison.png`
- `09b_05_summer_scenario_comparison.csv`
- `09b_03_ceh36_equilibration.jpg`


#### Step 9.3 — 09c_summer_minima

**Purpose.** Dual-control BACI on summer minima for scraping wells; ecological threshold framing.

**Writes.**

- `09c_03_summer_minima_climate_ctrl.png`
- `09c_04_summer_minima_paired.png`
- `09c_report_numbers.csv`
- `09c_01_summer_minima.csv`
- `09c_02_summer_minima_shifts.csv`


#### Step 9.4 — 09d_scenario_comparison

**Purpose.** CEH36-anchored equilibrium scenario comparison (observed scraping vs hypothetical clearfell/thinning/broadleaf/UKCP18 climate). All scenarios evaluated at CEH36 using that well's own SSM coefficients and Sy.

**Reads.** CEH36 well-level parameters loaded directly from Scripts 01, 03 and 18 (per-well WTF Sy).
Summer climate via `scraping_common.load_summer_climate()`. Scenario constants
(UKCP18 scalers) from `config.py`; the forestry bars take the felled well's measured β₂ change from Script 10e (`load_clearfell_impact_b2_multiplier`; thinning half; broadleaf its summer multiplier) with no interception recharge term (v3.11.0, D-239).

**Writes.**

- `09d_01_scenario_comparison.jpg`
- `09d_01_scenario_comparison.csv`
- `09d_02_summer_scenario_comparison.png`
- `09d_02_summer_scenario_comparison.csv`


#### Step 9.5 — 09e_robustness

**Purpose.** CEH36 robustness analyses (raw BACI, synthetic control, SSM residual).

**Writes.**

- `09e_report_numbers.csv`
- `09_scrape_08_ceh36_robustness.png`


#### Step 10.1 — 10i_ceh34_hindcast (prerequisite)

**Purpose.** CEH34 donor-regression hindcast. Reconstructs a pre-2014 trajectory for the synthetic FE well at the WMC3 spatial position using CEH9 as the donor under a linear regression calibrated on the overlap period. Consumed by 10a, 10b, 10e, 10h via `clearfell_common.apply_ceh34_hindcast()`. 10d, 10f, and 10j do not consume the hindcast.

**Reads.**

- `01_wells_clean.csv` (Script 01 (step 1))

**Writes.**

- `10i_01_ceh34_hindcast.csv`


#### Step 10.2 — 10a_ancova_baci

**Purpose.** Three-counterfactual ANCOVA-BACI — primary clearfell BACI result. Forest-control, coastal-control, climate-control comparisons. Inference uses autocorrelation-robust (Newey–West) errors (D-240), with the annual, Oct–Mar and Jun–Sep Forest-control Impact fits.


#### Step 10.3 — 10b_spatial_step_maps

**Purpose.** Spatial step-change maps (raw and BACI-corrected) for both scraping and clearfell interventions.

**Reads.**

- `data` (raw data)
- `well_metadata.csv` (raw data)
- `03_master_data.csv` (Script 03 (step 4))
- `01_wells_clean.csv` (Script 01 (step 1))
- `01_wells_extended.csv` (Script 01 (step 1))
- `10b_spatial_fell_corrected.png` (Script 10B (step 10.3))
- `10b_spatial_fell_raw.png` (Script 10B (step 10.3))
- `10b_spatial_scrape_corrected.png` (Script 10B (step 10.3))
- `10b_spatial_scrape_raw.png` (Script 10B (step 10.3))

**Writes.**

- `10b_spatial_step_data.csv`

**Other.**

  - `OUT_10B_SCRAPE_CORRECTED` passed to `plot_spatial_step`
  - `DATA_DIR` passed to `add_kml_features, load_dem_hillshade`
  - `OUT_10B_FELL_RAW` passed to `plot_spatial_step`
  - `OUT_10B_FELL_CORRECTED` passed to `plot_spatial_step`
  - `OUT_10B_SCRAPE_RAW` passed to `plot_spatial_step`


#### Step 10.4 — 10c_forest_zone_analysis

**Purpose.** Per-well β₁ vs β₂ scatter, β₂ vs elevation regression, C4/C5 boundary map (forest zone spatial analysis).

**Reads.**

- `data` (raw data)
- `06_pear_membership_audit_sitewide.csv` (Script 06 (step 7))
- `07_coeff_maps_data.csv` (Script 07 (step 8))
- `07_coeff_05_cluster_ranges.csv` (Script 07 (step 8)) — per-cluster beta ranges; Paper 1 Table 5

**Writes.**

- `10c_forest_zone_cluster_summary.csv`
- `10c_forest_zone_correlations.csv`
- `10c_01_b1_b2_scatter.png`
- `10c_02_b2_elevation_regression.png`
- `10c_03_c4_c5_boundary_map.png`

**Other.**

  - `DATA_DIR` passed to `add_kml_features, load_dem_hillshade`


#### Step 10.5 — 10d_summer_minima

**Purpose.** Dual-control BACI on summer minima for clearfell wells.


#### Step 10.6 — 10e_coefficient_decomposition

**Purpose.** Mechanistic-direction diagnostic: before/after SSM coefficient shifts (Δβ₁, Δβ₂, Δβ₃) at the clearfell tiers (Impact, Edge, Forest Ctrl, Coastal Ctrl, Climate Ctrl). Reports which SSM pathway moved after felling; the clearfell step *magnitude* is the 10a ANCOVA result, not 10e. Source of the forestry β₂ multiplier for Scripts 09d, 19 and 21: the felled well's (Impact, WMC3) β₂ change net of the Climate controls (`B2_multiplier_clearfell_impact`; D-239). Since v1.14.0 it also runs the shielding test, the draw coefficient split into canopy-on (`config.CANOPY_ON_MONTHS`) and canopy-off months with β₃ fixed. Writes `10e_01_coefficient_shifts.csv`, `10e_03_coefficient_shifts.png`, `10e_04_shielding_seasonal_b2.csv`, `10e_report_numbers.csv`.


#### Step 10.7 — 10f_robustness

**Purpose.** SSM-residual and synthetic-control robustness for the clearfell signal.

**Reads.**

- `10f_report_numbers.csv` (Script 10F (step 10.7))

**Writes.**

- `10f_01_ssm_residual_results.csv`
- `10f_02_synthetic_control_results.csv`

**Other.**

  - `OUT_10F_REPORT` passed to `save`


#### Step 10.8 — 10g_diagnostics

**Purpose.** NW10 broadleaf trend, clearfell transect, rolling coefficients.

**Reads.**

- `03_regional_averages.csv` (Script 03 (step 4))
- `10g_report_numbers.csv` (Script 10G (step 10.8))

**Writes.**

- `10g_01_nw10_broadleaf_trend.csv`
- `10g_04_rolling_coefficients.csv`
- `10g_03_clearfell_transect_steps.csv`
- `10g_02_clearfell_transect.png`

**Other.**

  - `OUT_10G_REPORT` passed to `save`


#### Step 10.9 — 10h_synthetic_impact_baci

**Purpose.** Robustness check extending FE1/FE2 records backwards using donor regression on Forest Control wells (CEH34, CEH2, CEH33). Tests three impact centroid variants (WMC3+FE1+FE2, WMC3+FE2, WMC3 alone) against all three control definitions. Includes CUSUM and climate sensitivity diagnostics for Variant B.

**Reads.**

- `01_wells_clean.csv` (Script 01 (step 1))
- `01_wells_extended.csv` (Script 01 (step 1))
- `01_climate.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4))

**Writes.**

- `10h_01_synthetic_calibration.csv`
- `10h_02_ancova_comparison_table.csv`
- `10h_03_ancova_full_coefficients.csv`
- `10h_04_baci_timeseries.csv`
- `10h_05_donor_regression_validation.png`
- `10h_06_baci_timeseries_varA.png`
- `10h_07_baci_timeseries_varB.png`
- `10h_08_baci_timeseries_varC.png`
- `10h_09_cusum_varB.png`
- `10h_10_climate_sensitivity_varB.png`
- `10h_report_numbers.csv`


#### Step 10.10 — 10j_impact_edge_contrast

**Purpose.** Direct Impact-vs-Edge BACI contrast that does not invoke an external counterfactual tier. Uses the four Edge wells (CEH16, CEH20, CEH30, CEH31) as the spatial buffer for the Impact tier (WMC3): both share coastal-retreat gradient, climate forcing, and regional groundwater drift, while only the Impact tier experienced the clear-fell treatment. Fits two pooled BACI models — a monthly-mean OLS with well-FE, CWB covariate, and an Impact:Scraped1 asymmetry term (the Edge wells sit outside the 2015 scraping footprint), and an annual Jun–Sep minima OLS with well-FE, on the measured-only summer-minima frame produced by Script 10d. Reports the differential felling step (Impact − Edge) at both resolutions, written to the site-observations registry for downstream consumption. Offered as a corroborator of the headline 10a result whose identification does not pass through the easting × time covariate.

**Reads.**

- `01_wells_clean.csv` (Script 01 (step 1))
- `01_climate.csv` (Script 01 (step 1))
- `10d_01_summer_minima.csv` (Script 10D (step 10.5))

**Writes.**

- `10j_01_monthly_contrast_results.csv`
- `10j_02_summer_contrast_results.csv`
- `10j_03_contrast_timeseries.jpg`
- `10j_04_summer_minima_contrast.jpg`
- `10j_report_numbers.csv`

**Other.**

  - Updates four entries in `pipeline_site_observations.csv` via `site_observations.update_site_observation()`: `impact_vs_edge_clearfell_monthly_step` (+ `_se`), `impact_vs_edge_clearfell_summer_step` (+ `_se`).


#### Step 10.11 — 10k_four_zone_baci

**Purpose.** Four-zone monthly pooled-panel BACI. Generalises the 10j two-zone method to four zones — Forest control (reference), C3/Warren (a shielded western-dune second control, `phi ≈ 0` expected), Edge, and Impact — stacked into one long-form monthly panel so that every zone-vs-zone contrast comes from a single internally-consistent OLS fit with well fixed effects and cluster-robust standard errors. Reports the three primary zone-vs-Forest felling steps plus the six derived pairwise contrasts (the C3/Warren-bearing derived contrasts are flagged as internal consistency checks; their `p_derived` is not interpretable as significance). The primary clearfell result for §4.6 of the report; 10a's three separate ANCOVAs are retained as a robustness panel. The Impact-vs-Edge derived contrast cross-validates against Script 10j's two-zone monthly contrast.

**Reads.**

- `01_wells_clean.csv` (Script 01 (step 1))
- `01_climate.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4))

**Writes.**

- `10k_01_four_zone_results.csv`
- `10k_02_pairwise_contrasts.csv`
- `10k_03_easting_sensitivity.csv`
- `10k_04_zone_centroids.jpg`
- `10k_05_contrast_forest.jpg`
- `10k_06_forest_plot.jpg`
- `10k_report_numbers.csv`

**Other.**

  - Adds the `C3_WARREN_WELLS` second-control zone (`ceh1, nw1, nw2, nw11`) from `clearfell_common`.
  - Updates the three primary zone-vs-Forest steps in `pipeline_site_observations.csv` via `site_observations.update_site_observation()`.


#### Step 10.12 — 10l_four_zone_summer_baci

**Purpose.** Four-zone summer-minimum pooled-panel BACI. Applies the 10k four-zone model to the annual Jun–Sep summer-minimum frame produced by Script 10d. The summer panel is annual rather than monthly and the scraping term is dropped at this resolution (as in 10j's summer model). Reports the three primary zone-vs-Forest summer-minimum felling steps and the six derived pairwise contrasts under the same primary/derived discipline as 10k. The summer-minimum result is the conservation-relevant companion to 10k's monthly result.

**Reads.**

- `01_wells_clean.csv` (Script 01 (step 1))
- `01_climate.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4))
- `10d_01_summer_minima.csv` (Script 10D (step 10.5))

**Writes.**

- `10l_01_four_zone_summer_results.csv`
- `10l_02_summer_pairwise_contrasts.csv`
- `10l_03_c3warren_summer_minima.csv`
- `10l_04_zone_summer_trajectories.jpg`
- `10l_05_summer_forest_plot.jpg`
- `10l_report_numbers.csv`

**Other.**

  - Updates the three primary zone-vs-Forest summer-minimum steps in `pipeline_site_observations.csv` via `site_observations.update_site_observation()`.


#### Step 12 — 11_forecasting_thresholds

**Purpose.** Closed-form P_flood derivation, winter/summer transfer functions (Tables 19, 23, 24), and a per-cluster empirical spring MSL transfer function (Section 5, "Tool A").

Section 5 is the predictive companion to Script 26's observational MSL5 monitoring metric. For each cluster, an OLS-with-intercept fit on `03_regional_averages.csv` produces an equation of the form

    MSL_y = α_W · h_max_winter + a_P · P_win_to_spr + a_E · PET_win_to_spr + intercept

where the hydrology year *y* runs from 1 June (*y*−1) to 31 May (*y*) (van Willegen 2025 convention), the winter peak is the maximum of Oct *y*−1 to Feb *y*, and the antecedent forcing totals run Oct *y*−1 to May *y*. Each cluster's transfer function lets managers predict the next year's MSL_y from monthly readings collected through end-February, then add to a rolling four-year history of observed MSLs to update the 5-year MSL5 monitoring statistic without waiting until end-May for the actual reading.

R² ranges 0.73–0.96 across the five clusters (C4 Main Forest and C5 Coastal Forest essentially deterministic at R² ≥ 0.95). A second variant on previous-year MSL as the antecedent input was tested at v1.1.0 and dropped at v1.1.1: R² 0.18–0.44 across the network, statistically non-significant `MSL_prev` coefficient at four of five clusters. The winter peak is the immediate antecedent state and carries the predictive signal.

**Reads.**

- `03_cluster_peak_months.csv` (Script 03 (step 4))
- `03_03_cluster_mechanistic_coefficients.csv` (Script 03 (step 4))
- `03_regional_averages.csv` (Script 03 (step 4)) — Section 5 OLS input

**Writes.**

- `11_forecast_pflood_summary.csv`
- `11_forecast_winter_transfer_functions.csv`
- `11_forecast_summer_transfer_functions.csv`
- `11_forecast_pflood_threshold_equations.csv`
- `11_forecast_spring_transfer_functions.csv` — Section 5 per-cluster equations (Tool A; in the report these appear as an inline equation in §3.6, not a numbered table)
- `11_forecast_02_spring_calibration.png` — Section 5 5-panel calibration scatter


#### Step 13 — 11b_spatial_thresholds

**Purpose.** Spatial threshold maps (summer minima depth, winter maxima depth, P_flood, flood frequency); builds the public forecaster HTML.

**Reads.**

- `data` (raw data)
- `03_cluster_peak_months.csv` (Script 03 (step 4))
- `01_locations.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4))
- `06_pear_membership_audit_sitewide.csv` (Script 06 (step 7))
- `01_wells_clean_maod.csv` (Script 01 (step 1))
- `01_wells_extended.csv` (Script 01 (step 1))
- `01_well_elevations.csv` (Script 01 (step 1))
- `11_forecast_winter_transfer_functions.csv` (Script 11 (step 12))
- `11_forecast_summer_transfer_functions.csv` (Script 11 (step 12))
- `11_forecast_pflood_threshold_equations.csv` (Script 11 (step 12))
- `forecaster_template.html` (Script 11B (step 13))

**Writes.**

- `11b_04_flood_frequency.png`
- `11b_03_pflood.png`
- `11b_03_pflood_per_well.csv`
- `11b_01_summer_minima_depth.png`
- `11b_05_table10_pflood_spreadsheet.csv`
- `11b_02_winter_maxima_depth.png`

**Other.**

  - `DATA_DIR` passed to `add_kml_features, load_dem_hillshade`


#### Step 14 — 11c_pflood_achievability

**Purpose.** Per-well categorical priority map for P_flood-based scrape-target identification, operationalising §7 Conclusion 6's m_P < 1.5 criterion. Reads Script 11b's per-well m_P table and re-presents it as a three-band categorical map (Achievable m_P < 1.5, Marginal 1.5 ≤ m_P < 2.5, Unreachable m_P ≥ 2.5) on the canonical DEM hillshade + KML overlay. Lands as a figure in §5.9 of the main report.

**Reads.**

- `11b_03_pflood_per_well.csv` (Script 11b (step 13))
- DEM hillshade (`data/geo/`)
- KML features (`data/geo/`)

**Writes.**

- `11c_pflood_achievability.png` — operational map for §5.9 / Conclusion 6
- `11c_pflood_achievability_per_well.csv` — per-well lookup table with category column
- `11c_pflood_achievability_results.md` — memo with summary tables and report drop-in text

**Other.**

  - All paths via `utils.paths.OUT_11C_*` (sharing `DIR_11B` with Script 11b since the input lives there).
  - Categorical bin edges (1.5 and 2.5) are operational choices, not derived from a data-driven break: the m_P < 1.5 boundary is taken directly from Conclusion 6 text; the marginal-vs-unreachable boundary at 2.5 matches the abstract's wet-winter framing.
  - Standalone diagnostic following the same pattern as `14b_year_of_crossing.py` (post-review additions consuming an earlier-step output and re-presenting it for an operational reader).


### Phase 4 — Climate Projections & Figure Generation

#### Step 15 — 00_climate_summary

**Purpose.** Climate timeseries (full + monitoring period) and well-network summary statistics. Three figures (climate ts, network, summer warming) and three CSVs.

**Long-record rainfall context** (new 2026-08-23, D-070). `long_record_rainfall_context()` emits the 95-year rainfall level, spread and decade structure as committed keys, so the framing used against Betson et al. (2002) is recomputable rather than prose:

| key | what it is |
|---|---|
| `mean_annual_rain_long_record` | mean annual rainfall, complete years only |
| `sd_annual_rain_long_record` | standard deviation of those annual totals |
| `n_years_annual_rain_complete` / `_incomplete` | how many years the mean rests on, and how many were dropped |
| `rain_months_missing_in_source` | the `---` inventory, named month by month in the note |
| `wettest_year_rain` / `driest_year_rain` | with the year in the `era` field |
| `mean_annual_rain_1930s` … `_2020s` | one key per decade, each saying whether it was ranked |
| `driest_decade_mean_rain` / `wettest_decade_mean_rain` | the `era` field IS the answer to "which decade" |
| `trend_annual_rain_1931_2025` / `_1960_2025` / `_1990_2025`, each with `_t` | nested windows sharing an end year, mirroring the PET windows |

Two guards are worth knowing about. **Only covered decades are ranked** — the record opens in December 1930 and the 2020s are six years old, so ranking everything would crown the 2020s "wettest" on six years. A decade counts as covered when all ten of its calendar years appear in the record, which is a statement about the record and not about measurement: the 1940s stay rankable even though June 1941 is unmeasured and 1941 drops out of the mean. Without that distinction, repairing the June 1941 defect would silently have disqualified the 1940s from the decade comparison.

**Reads.**

- `RAF_Valley_Climate.csv` (raw data)
- `01_climate.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))
- `00_01_annual_climate_summary.csv` (Script 00 (step 15))
- `00_01_climate_timeseries.png` (Script 00 (step 15))
- `00_03_summer_warming_trend.png` (Script 00 (step 15))
- `00_03_summer_warming_stats.csv` (Script 00 (step 15))
- `00_02_well_network_summary.png` (Script 00 (step 15))
- `00_02_well_network_summary.csv` (Script 00 (step 15))

**Other.**

  - `OUT_00_SUMMER_WARMING` passed to `str`
  - `OUT_00_CLIMATE_TIMESERIES` passed to `dirname`
  - `OUT_00_WELL_NETWORK_TABLE` passed to `dirname`
  - `OUT_00_WELL_NETWORK_FIG` passed to `dirname`
  - `OUT_00_SUMMER_WARMING_TABLE` passed to `str`
  - `OUT_00_ANNUAL_CLIMATE_TABLE` passed to `dirname`


#### Step 16 — 14_climate_projections

**Purpose.** Climate trajectory projections (summer minima trend, winter exceedance) for all five clusters under UKCP18 RCP8.5.

**Reads.**

- `02_cluster_stats.csv` (Script 02 (step 3))
- `03_regional_averages.csv` (Script 03 (step 4))
- `00_02_well_network_summary.csv` (Script 00 (step 15))
- `14_climate_trajectory_stacked.png` (Script 14 (step 16))
- `14_climate_trajectory_summer.png` (Script 14 (step 16))
- `14_climate_trajectory_winter_flooding.png` (Script 14 (step 16))
- `14_seasonal_extremes_scatter.html` (Script 14 (step 16))

**Writes.**

- `14_annual_extremes.csv`
- `14_summer_trend_stats.csv`
- `14_winter_trend_stats.csv`

**Other.**

  - `OUT_14_SEASONAL_SCATTER` passed to `render_seasonal_scatter`
  - `OUT_14_CLIMATE_STACKED` passed to `render_stacked_figure`
  - `INT_REGIONAL_AVG` passed to `load_annual_extremes`
  - `OUT_14_CLIMATE_SUMMER` passed to `render_summer_figure`
  - `OUT_14_CLIMATE_WINTER` passed to `render_winter_figure`


#### Step 17 — 14b_year_of_crossing (on demand only, withdrawn from the report; D-296)

**Status.** Since run_analysis 2.29.0 this step is on demand (`--step 14b`); `--full` does not run it, and its outputs were removed from the repository on 2026-11-03. A cluster trend's crossing of a community level is not a statement about any slack (D-294, D-296). The description below is the step as it was.

**Purpose.** Bootstrap year-of-crossing diagnostic for per-cluster summer-minimum trends against Curreli (2013) ecological thresholds. Reads Script 14's annual summer-min table and fits OLS trends per cluster, then bootstraps (n = 1000 resamples of years with replacement) to produce 5/50/95-percentile crossing years for SD15b (0.61 m below ground, wet slack viability) and SD16 (0.98 m below ground, dry slack threshold). Supplies §7 Conclusion 13 with a stated CI on the crossing year per cluster × threshold.

**Reads.**

- `14_annual_extremes.csv` (Script 14 (step 16))

**Writes.**

- `14b_year_of_crossing.csv` — per-cluster × threshold table (slope, intercept, year-of-crossing 5/50/95 percentiles)
- `14b_year_of_crossing.png` — five-panel figure with observed points, OLS trend + 95% CI cone, threshold lines, crossing-year CI bands
- `14b_year_of_crossing_results.md` — memo with headline table and report drop-in text

**Other.**

  - All paths via `utils.paths.DIR_14` (sharing `DIR_14` with Script 14 since the input lives there). No new path constants added — outputs use the existing `DIR_14` directory.
  - Linear extrapolation only. The bootstrap captures sampling uncertainty in slope and intercept but does NOT capture model-form uncertainty (the assumption that the linear trend extrapolates cleanly). Year-resampling bootstrap; not block-bootstrap (autocorrelation in summer-min residuals is weak).
  - Standalone diagnostic following the same pattern as `11c_pflood_achievability.py` (post-review additions consuming an earlier-step output and re-presenting it for §7).


#### Step 18 — 12_figure_site_overview

**Purpose.** Figure 1 — DEM site overview map.

**Reads.**

- `data` (raw data)

**Other.**

  - `DATA_DIR` passed to `add_kml_features`


#### Step 19 — 13_figure_experimental_design

**Purpose.** Figure 2 — five-tier BACI network plus scraping interventions.

**Reads.**

- `data` (raw data)
- `well_metadata.csv` (raw data)

**Other.**

  - `DATA_DIR` passed to `add_kml_features`


### Phase 5 — Depth-Dependent PET

#### Step 20 — 15_depth_dependent_pet

**Purpose.** Depth-dependent PET analysis (exp(−κd) modification, κ profile, fit comparison).

**Reads.**

- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))


### Phase 6 — WTF Cluster Sy Estimation

#### Step 21 — 17_wtf_specific_yield

**Purpose.** WTF cluster-mean Sy estimation by three methodologically independent estimators — OLS winter (drainage-corrected), event-median, and rapid-recharge-event (Crosbie et al., 2005) — with interception correction for forested clusters. The rapid-recharge-event estimator (Approach C) is a reported triangulation only and does not propagate downstream; the event-based per-well Sy (Approach B lineage, Script 18) remains the pipeline-consumed canonical.


### Phase 7 — Water Balance

#### Step 22 — 16_water_bal

**Purpose.** Water-balance decomposition by cluster; bar/volumetric plots; WTF-corrected variants.

**Reads.**

- `03_regional_averages.csv` (Script 03 (step 4))
- `03_03_cluster_mechanistic_coefficients.csv` (Script 03 (step 4))
- `16_water_bal_table.csv` (Script 16 (step 22))
- `16_water_bal_vol_table.csv` (Script 16 (step 22))

**Writes.**

- `16_water_bal_bar_lay.png`
- `16_water_bal_bar_ms.png`

**Other.**

  - `OUT_16_TABLE` passed to `save_headspace_table`
  - `OUT_16_VOL_TABLE` passed to `save_volumetric_table`


### Phase 8 — WTF Spatial Analysis

#### Step 23 — 18_wtf_spatial

**Purpose.** Per-well Sy via WTF, IDW spatial interpolation of Sy, contour maps, drainage decay half-life map (t½ = −ln(2)/ln(1 − β₃) — report Figure 57), the recession e-folding time map (t_R = −1/ln(1 − β₃)), and the aquifer diagnostic synthesis scatter (t½ vs ΔNSE vs Sy — a diagnostic output, not used in the report, D-199). The storage–drainage index τ = Sy/β₃ is emitted as a **diagnostic CSV only**: it is a storage-weighted composite, **not** a residence time or drainage timescale, and must never be cited as a duration or used to compute a decay fraction. The Sy-independent decay quantities are t_R = −1/ln(1 − β₃) (e-folding) and t½ = ln(2)/β₃ (half-life), related by t½ = 0.693·t_R. τ and t½ correlate at r = 0.98 across the network — so they produce near-identical spatial patterns — but differ by roughly 2.5× in absolute value, which means a τ-for-t½ substitution survives a plausibility check and must be caught arithmetically. τ is legitimate where it **ranks** wells; it is wrong wherever an absolute duration is asserted. No τ map is produced (removed v1.5.0) and no τ scalars are exported to `18_report_numbers.csv` (dropped v1.8.0).

**Reads.**

- `data` (raw data)
- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `06_pear_membership_audit_sitewide.csv` (Script 06 (step 7))
- `01_wells_clean.csv` (Script 01 (step 1))
- `01_wells_extended.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4)) — β₃ for t½, t_R and storage–drainage index computation
- `08_lcsc_model_stats.csv` (Script 08 (step 9)) — ΔNSE for synthesis scatter

**Writes.**

- `18_wtf_01_well_sy_estimates.csv`
- `18_wtf_01_well_sy_estimates.csv`
- `18_wtf_02_spatial_sy_map.png`
- `18_wtf_03_sy_contour.png` (supplementary)
- `18_wtf_04_sy_contour_extended.png` (supplementary)
- `18_wtf_05_halflife_map.png` (supplementary) — report Figure 57
- `18_wtf_05a_recip_beta3_map.png` (supplementary)
- `18_wtf_05_storage_drainage_index.csv` (supplementary) — per-well t½ and τ = Sy/β₃ with Sy, β₃, cluster, exclusion flags
- `18_wtf_06_aquifer_diagnostic_synthesis.png` (supplementary) — diagnostic only, not used in the report (D-199)
- `18_report_numbers.csv` — per-cluster t½ and t_R min/max/mean (τ scalars deliberately not exported)

**Other.**

  - `DATA_DIR` passed to `add_kml_features, load_dem_hillshade`
  - Exclusions for t½ and the storage–drainage index: CEH12 (bedrock), CEH15 (slack floor), CEH14 (negative β₃), CEH13 (near-zero β₃). CEH13/CEH14 are SSM identification failures, not drainage-memory exclusions.


### Phase 9 — Spatial Groundwater

#### Step 24 — 19_spatial_groundwater

**Purpose.** Spatial groundwater analysis (head, β fields, water balance, drainage, depth-to-water-table). Self-contained scenario viewer HTML with optional forest drawdown propagation (flow-weighted cost-distance, λ = √(D/β₃)). The two UKCP18 climate scenarios are reported as the sustained change in water LEVEL (D-216, v2.28.0): each well's Model B coefficients (reference wells from `03_16_model_b_persistence.csv`, extended wells their cluster's), the difference between a perturbed and a baseline SSM run over the observed climate, started from the sustained state, averaged over the annual, winter, summer and spring (`season="msl5"`) months; a well whose Model B β₃ is not identified (`model_utils.response_identified`) is withheld, which removes C4. The `response` column says which convention a row carries: `level_sustained_model_b` for the climate scenarios, `level_sustained_model_b` for the climate and, since v2.31.0 (T-97, D-239), the forestry scenarios, which take the felled well's measured β₂ change net of the Climate controls (`clearfell_common.load_clearfell_impact_b2_multiplier`; thinning half; broadleaf its seasonal profile) with no interception recharge term; only the baseline rows keep `rate_one_month_model_a`. v2.31.0 also writes the `end_state_open_dune` bound (each forest cluster on its open-dune counterpart's centroid coefficients, `config.END_STATE_OPEN_DUNE_COUNTERPART`) and the `clearfell_interception_bound` / `broadleaf_interception_bound` upper ends. The viewer's ΔMSL5 row and the §4.13.1 figure (Script 26c) both read these per-well means.

**Reads.**

- `newborough_dem.tif` (raw data)
- `clearfell.kml` (raw data)
- `Features.kml` (raw data)
- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4))
- `01_wells_clean_maod.csv` (Script 01 (step 1))
- `01_well_elevations.csv` (Script 01 (step 1))
- `broadleaf_restock.kml` (raw data)
- `18_wtf_01_well_sy_estimates.csv` (Script 18 (step 23))
- `03_16_model_b_persistence.csv` (Script 03 (step 4)) — per-well Model B coefficients for the climate scenarios (v2.28.0, D-216)
- `03_03_cluster_mechanistic_coefficients.csv` (Script 03 (step 4)) — Model A centroids for the extended wells' Model A projection (v2.29.0, D-224)
- `10e_01_coefficient_shifts.csv` (Script 10e, via `clearfell_common.load_clearfell_impact_b2_multiplier`) — the felled well's β₂ multiplier for the forestry scenarios (v2.31.0, D-239)
- `26b_msl5_ukcp18_projection_summary_perwell.csv` (Script 26b (step 32)) — cross-script validation only: loaded if present, warns on tolerance breach rather than erroring

**Writes.**

- `19_scenario_summary.csv` — per (scenario, season, response, cluster) summary: the sustained level change (m) for the climate scenarios, the sustained level change (m) for the forestry scenarios too since v2.31.0, plus the `end_state_open_dune` and `*_interception_bound` rows (`response` column); a `season="msl5"` block gives ΔMSL5 (5 clusters + a well-count-weighted SITE row). Consumed by Script 26c (step 33) for both bars of the §4.13.1 figure.
- `19_scenario_summary_model_a.csv`, `19_scenario_perwell_model_a.csv` (v2.29.0, D-224) — the same UKCP18 sustained level response and ΔMSL5 rows on Model A, and since v2.31.0 the forestry rows (C4 appears here, n = 4, its Model B drainage being unidentified) (reference wells on their comparison-window fit, extended wells on the 03_03 centroid), projected only where Model B is, so the pair is on the same wells and C4 is withheld under both. Separate files and `_model_a` report keys, so no Model B row or key moves; Script 26c draws them hatched.
- `scenario_viewer.html` — self-contained interactive viewer; v2.8.0 carries the new top ΔMSL5 row in the per-cluster table. v2.29.0 adds a Response toggle: the sustained level on Model B (default) or Model A, on the same coefficient sets as the CSVs (`projection_coefficient_sets`), or the earlier one-month change. v2.31.0 (D-239) puts the forestry presets on the sustained level and anchors them to the felled well (interception held at 0.24, β₂ × the Impact-tier multiplier); the clearfell preset note gives the open-dune end state.

**Other.**

  - `DATA_KML_CLEARFELL` passed to `kml_to_bng`
  - `KML_BROADLEAF` passed to `kml_to_bng`
  - `DATA_KML_FEATURES` passed to `kml_to_bng`
  - The ΔMSL5 row is the mean of the per-well sustained responses, the quantity the report's §4.13.1 and Figure 82 quote. Script 26b's cluster-centroid projection differs, at some clusters widely (2080s C5 −0.41 m centroid against −0.14 m per-well mean), because a centroid hydrograph's Model B β₃ is not the mean of its wells'; the per-well mean is the one the report quotes, and the Methods Supplement's account of the difference is T-98. The viewer row matches `26b_msl5_ukcp18_projection_summary_perwell.csv` (the same per-well pathway) within the logged tolerance (`msl5_crosscheck_worst_diff_mm`).
  - Interception does not scale a climate change at forest wells anywhere since v2.30.0 (D-238): β₁ was fitted on gross rainfall, so only a change of canopy adds β₁·sP·P·(I₀ − I_sc). MSL5 is in any case most ecologically relevant for the non-forest clusters C1–C3.
  - Under the pure-climate framing, land-use presets (clearfell, broadleaf, thinning, baseline) produce ΔMSL5 = 0 identically; the climate-driven UKCP18 2050s / 2080s presets carry the non-zero ΔMSL5 values.


#### Step 25 — 20_spatial_figures

**Purpose.** Paper figures: SSM water-balance residual map, slope/gradient, forest drawdown propagation.

**Reads.**

- `newborough_dem.tif` (raw data)
- `data` (raw data)
- `Features.kml` (raw data)
- `streams.kml` (raw data)
- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `03_master_data.csv` (Script 03 (step 4))
- `06_pear_membership_audit_sitewide.csv` (Script 06 (step 7))
- `01_wells_clean_maod.csv` (Script 01 (step 1))
- `01_wells_extended.csv` (Script 01 (step 1))
- `01_well_elevations.csv` (Script 01 (step 1))

**Writes.**

- `20_residual_ssm.png`
- `20_slope_gradient.png`
- `20_drawdown_propagation_nohead.png`

**Other.**

  - `DATA_DIR` passed to `load_dem_hillshade`


### Phase 10 — Forestry Scenarios

#### Step 26 — 21_forestry_scenarios

**Purpose.** Forest-management scenario hydrographs and distributions, BACI zone violins; loads BACI displacement and β₂ multiplier dynamically from 10a/10e. v1.13.0 (D-239): each scenario is the sustained LEVEL response on the cluster's β₃ (as the climate projections are, D-216), anchored to the felled well's measured β₂ change (`load_clearfell_impact_b2_multiplier`) with no interception recharge term, so the hydrograph and `scenario_head_shift_m` now carry a level, not a one-month perturbation. Requires Script 10a v1.3.0+ (which emits the directly-fitted Jun–Sep summer ANCOVA row); running against a stale `10a_report_numbers.csv` raises a clear `RuntimeError` with a remediation message (Script 21 v1.0.3+). Scenario comparison figure uses `scraping_common.compute_scenario_bars()` as the single source of truth for per-cluster scenario values. The synthetic mean-year hydrograph figure has a companion data file `21_forestry_01_hydrograph.csv` (Script 21 v1.2.0+) carrying the plotted monthly depths and a trough/separation summary. The BACI zone-violin summer minima are computed via the shared `clearfell_common` estimator (`annual_summer_minimum()`), per-well-then-aggregate with the Defect-E provenance filter, matching Script 10d by construction (Script 21 v1.1.0+). Script 21 v1.3.0 adds a summer-minimum companion to the scenario figure (`21_forestry_06_summer_scenario.csv`): per-cluster Δ summer-minimum depth for the three forest-management scenarios (clearfell, thinning, broadleaf), produced through the shared `scraping_common` flux→summer-minimum conversion and byte-identical with the forestry rows of `09b_05`.

**Reads.** Cluster parameters via `scraping_common.load_cluster_params()` and
`load_summer_climate()` for the scenario comparison figure. Also reads directly:

- `01_climate.csv` (Script 01)
- `03_regional_averages_maod.csv` (Script 03)
- `03_master_data.csv` (Script 03)
- `01_wells_clean.csv` (Script 01)
- `01_wells_extended.csv` (Script 01)
- `01_wells_provenance.csv` (Script 01)
- `01_well_elevations.csv` (Script 01)
- `10a_report_numbers.csv` (Script 10A)
- `10e_01_coefficient_shifts.csv` (Script 10E)

**Writes.**

- `21_forestry_04_baci_zone_means.csv`
- `21_forestry_04_baci_zone_violin.png`
- `21_forestry_02_distributions.png`
- `21_forestry_02_distributions_means.csv`
- `21_forestry_01_hydrograph.png`
- `21_forestry_01_hydrograph.csv`
- `21_forestry_05_scenario_comparison.jpg`
- `21_forestry_05_scenario_comparison.csv`
- `21_forestry_06_summer_scenario.csv`
- `21_forestry_03_scraping_eras.png`
- `21_forestry_03_scraping_era_means.csv`
- `21_report_numbers.csv`
- `21_forestry_03_scraping_eras.png`
- `21_forestry_03_scraping_era_means.csv`


### Phase 11 — Coastal-Retreat Gradient Analysis

#### Script 25 — 25_coastal_gradient (step 27)
**Purpose.** Network-scale, physics-based non-linear regression of per-well water-table trends against perpendicular distance to the eroding Caernarfon Bay shoreline. Fits two functional forms (linear-with-cutoff and exponential decay) at three forest-confound specifications (full network, forest-free, C3-only) and decomposes each cluster's observed seasonal-metric decline into a coastal-retreat gradient, the climate (CWB) trend contribution, the fitted far-field offset and an unexplained remainder. The decomposition is computed against a declared balanced basis — the slope of the annual cross-well mean of the per-well seasonal metric — named in the file by the `decomposition_basis` column; the Script-14 centroid slope and the per-well mean are retained beside it as context, not as the basis. The far-field asymptote *c_far* is **not a climate background**: it is separately identified (variance inflation factor 1.01 against the CWB covariate) but unstable with respect to the fitting window, so it is a window statistic rather than a rate, and no far-field rate is quoted from it. The offset and the climate contribution are carried as separate columns because they measure different things. Also computes the Script 10 BACI `easting × time` absorbed rate beside the gradient model's predicted differential. The `z_test_baci_vs_model` and `consistent` columns survive in the output; the corroboration reading is withdrawn (D-050) and they should not be quoted. Script 25 also carries the per-cluster decomposition presentation layer — `25_03_cluster_partition.csv` carries per-component percentage shares and `25_07_cluster_decomposition.png` displays the five-cluster stacked-bar attribution figure that lands in §4.8.1 of the main report.

**Reads.**

- `data/well_metadata.csv` (`dist_coast_m`; regenerated and validated in Script 01 from `data/geo/coastline_eroding_hwm.geojson`; see `data/COASTLINE_PROVENANCE.md`)
- `01_wells_clean.csv` (Script 01)
- `01_wells_extended.csv` (Script 01)
- `01_locations.csv` (Script 01)
- `01_climate.csv` (Script 01)
- `03_master_data.csv` (Script 03)
- `14_summer_trend_stats.csv` (Script 14)
- `10a_02_ancova_full_coefficients.csv` (Script 10a)

**Writes.**

- `25_01_panel_fit_parameters.csv` — all 6 fits (3 specs × 2 forms): δ₀, L_cg, c, SEs, 95% CIs, AIC
- `25_02_per_well_summer_min_slopes.csv` — per-well annual summer-min OLS slope vs distance
- `25_03_cluster_partition.csv` — per-cluster decomposition against `observed_balanced_annual_mean_mm_yr` (the declared basis, named in the `decomposition_basis` column), with `observed_centroid_mm_yr` and `observed_per_well_mean_mm_yr` retained as context: `coastal_gradient_mm_yr`, `climate_cwb_mm_yr`, `far_field_offset_mm_yr`, `modelled_total_mm_yr`, `unexplained_mm_yr` and the matching `*_pct_of_basis` shares. Rebuilt at v1.6.0; the former `predicted_climate_mm_yr` / `predicted_total_mm_yr` / `residual_mm_yr` / `*_pct_of_observed` names are retired rather than reused, so a stale reader raises a `KeyError` instead of silently reading a different quantity
- `25_04_baci_corroboration.csv` — BACI absorption vs gradient prediction per zone × control
- `25_05_fit_diagnostic.jpg` — two-panel diagnostic figure
- `25_06_baci_corroboration_chart.jpg` — forest plot
- `25_07_cluster_decomposition.png` — horizontal stacked-bar figure of the per-cluster coastal + climate (CWB) + far-field offset + unexplained attribution (new at v1.1.0, folded in from standalone Script 30; lands in §4.8.1 of the main report)
- `25_08_spring_vs_summer_comparison.csv` + `.png` — summer-minimum vs spring-mean partition side by side
- `25_09_season_interaction_test.csv` — season × δ(d)·t interaction test (is the gradient itself seasonal?)
- `25_10_record_length_composition.csv` — per-cluster record-length composition diagnostic: the long-record and short-record subset means either side of the natural break in each cluster's record lengths, and the gap between the per-well mean and the balanced basis that the composition accounts for
- `25_11_matched_window_sensitivity.csv` — **reported only, not adopted**: the headline specification refitted on the long-record well subset and on its complement. Nothing downstream reads it; δ₀ and L_cg in `25_01` are unchanged
- `25_report_numbers.csv`

**Other.**

  - All paths via `utils.paths.OUT_25_*` and `paths.DATA_DIST_COAST`.
  - `dist_coast_m` covers <!--PL:wells_dist_coast-->98<!--/PL:wells_dist_coast--> wells (the rows of `01_dist_coast_validation.csv`), range 119–2,338 m; perpendicular distance to the west-facing Caernarfon Bay MHW (OpenStreetMap `natural=coastline`, `data/geo/coastline_eroding_hwm.geojson`), Menai Strait excluded. Recomputed and validated against the committed values in Script 01 (audit `01_dist_coast_validation.csv`).


### Phase 12 — Supplementary Diagnostics

#### Step 28 — 22_residual_lag_analysis

**Purpose.** AR(1) diagnostics on SSM residuals; α/φ scatter; example residual series by cluster.

**Reads.**

- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))
- `22_03_alpha_phi_scatter.png` (Script 22 (step 28))
- `22_01_ar1_histogram.png` (Script 22 (step 28))
- `22_02_ar1_spatial_map.png` (Script 22 (step 28))
- `22_04_example_residuals_by_cluster.png` (Script 22 (step 28))

**Writes.**

- `22_model_b_fits.csv`
- `22_residuals_wide.csv`

**Other.**

  - `OUT_22_AR1_HIST` passed to `plot_ar1_hist`
  - `OUT_22_AR1_MAP` passed to `plot_ar1_map`
  - `OUT_22_ALPHA_PHI_SCATTER` passed to `plot_alpha_phi_scatter`
  - `OUT_22_EXAMPLE_SERIES` passed to `plot_example_residuals`


#### Step 29 — 23_ridge_recharge_lag_test

**Purpose.** Ridge-proximal recharge lag hypothesis test (cross-correlation, lag vs distance, B10/B11 by cluster).

> **Limitation.** Script 23 carries a LIMITATION NOTE in its header docstring. The test design is statistically degenerate against this dataset: monthly time resolution cannot resolve sub-monthly travel times, and the ~2.5% water-balance residual is at the noise floor of per-well α uncertainty. Its null result is reported as evidence about the limits of the monitoring design, not as evidence against ridge recharge. See §5.3 of the main report and §S.16 of the Methods Supplement for the framing.

**Reads.**

- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))
- `23_04_b10_b11_by_cluster.png` (Script 23 (step 29))
- `23_01_ccf_headline_ridge_wells.png` (Script 23 (step 29))
- `23_03_peak_lag_spatial_map.png` (Script 23 (step 29))
- `23_02_peak_lag_vs_ridge_distance.png` (Script 23 (step 29))
- `23_05_hypothesis_test_summary.txt` (Script 23 (step 29))

**Writes.**

- `23_ridge_lag_fits.csv`
- `23_residuals_extended_wide.csv`

**Other.**

  - `OUT_23_LAG_VS_DISTANCE` passed to `plot_lag_vs_distance`
  - `OUT_23_LAG_MAP` passed to `plot_lag_map`
  - `OUT_23_CCF_HEADLINE` passed to `plot_ccf_headline`
  - `OUT_23_BETAS_BY_CLUSTER` passed to `plot_betas_by_cluster`
  - `OUT_23_TEST_SUMMARY` passed to `write_test_summary`


#### Step 30 — 24_residual_seasonality

**Purpose.** Residual-seasonality diagnostic (climatology panels, amplitude map, sun-hour correlation, phase by cluster).

**Reads.**

- `RAF_Valley_Climate.csv` (raw data)
- `01_climate.csv` (Script 01 (step 1))
- `02_cluster_stats.csv` (Script 02 (step 3))
- `01_locations.csv` (Script 01 (step 1))
- `01_wells_clean.csv` (Script 01 (step 1))
- `24_02_seasonal_amplitude_map.png` (Script 24 (step 30))
- `24_01_climatology_panels_by_cluster.png` (Script 24 (step 30))
- `24_04_phase_by_cluster.png` (Script 24 (step 30))
- `24_05_diagnostic_summary.txt` (Script 24 (step 30))
- `24_03_sun_residual_correlation.png` (Script 24 (step 30))

**Writes.**

- `24_residual_climatology.csv`

**Other.**

  - `OUT_24_SUMMARY` passed to `write_summary`
  - `OUT_24_AMPLITUDE_MAP` passed to `plot_amplitude_map`
  - `OUT_24_PHASE_BARPLOT` passed to `plot_phase_barplot`
  - `DATA_CLIMATE_RAW` passed to `load_sunshine_hours`
  - `OUT_24_CLIMATOLOGY_PANELS` passed to `plot_climatology_panels`
  - `OUT_24_SUN_CORR_SCATTER` passed to `plot_sun_corr_scatter`


### Phase 13 — Van Willegen MSL analyses

This phase contains three scripts: Script 26 produces the observational MSL5 monitoring metric, Script 26b produces the UKCP18 RCP8.5 climate-projection companion, and Script 26c produces the report-format MSL5 figures cited in §4.8.3 and §4.13.1 of the main report. Scripts 26 and 26b follow the van Willegen et al. (2025) convention (spring = the readings dated March–May, carried as the February–April labels, D-189; 5-year unweighted mean; hydrology year B running 1 June *y*−1 to 31 May *y*); Script 26c is a display-only companion that reads only canonical outputs from Scripts 26, 26b, and 19 and recomputes nothing.

The two scripts are paired but serve different report sections. Script 26 is the headline observational metric, cited in §4.8.3 of the report (cluster trajectories and spatial MSL5 map). Script 26b projects each cluster's MSL5 trajectory under UKCP18 RCP8.5 as the sustained response on the cluster's Model B coefficients (D-216) and is presented in §S.18b of the Methods Supplement; its figure is not a main-report figure. The report's §4.13.1 projection numbers and its projection figure (`fig_msl5_vs_summer_min_projection.png`, drawn by Script 26c) come from Script 19's per-well means.

#### Step 31 — 26_van_willegen_msl
**Purpose.** Compute the unweighted 5-year mean spring water level (MSL5), the dune slack vegetation-monitoring metric identified by van Willegen et al. (2025, *Ecological Indicators* 170, 113016) as the best-performing hydrology predictor of community-mean Ellenberg EbF response. Spring is defined as the three months March–May within a Curreli / van Willegen "hydrology year B" (1 Jun *y*−1 to 31 May *y*). The 5-year average is computed across consecutive hydrology years with strict completeness rules (3 of 3 spring months valid per annual MSL; 5 of 5 annual MSLs valid per 5-year mean).

The MSL5 aggregation is observational — it consumes Script 01's monthly water-level series and aggregates them, without using the SSM β coefficients or any other modelled quantities. Since v1.3.2 the script additionally computes an equilibrium wetness index that *is* derived from the β coefficients (see "Equilibrium wetness index" below). Outputs are presented in the depth-below-ground frame (paper convention, negative = below ground) alongside the pipeline's native depth-below-pipe-top frame. The headline output is the per-cluster trajectory of MSL5 over the 2014–2025 window-end range (restricted from the 2009 start of the per-well CSVs because the reference network expanded materially between 2007 and 2010, and the first 5-year window drawn entirely from the post-2010 network is end-year 2014). A secondary 5-year mean of the annual maximum (MAX5) is carried as a column in the CSVs for cross-reference to van Willegen's secondary metric.

The chapter's role in the report is monitoring-oriented, complementary to the predictive summer-minimum framework that drives the Script 11/11b threshold maps and the iterated P_flood derivation. The Curreli SD15b (−0.61 m) and SD16 (−0.98 m) reference lines are drawn on the trajectory plot for context; these are calibrated against summer minima, not MSL5, and the figure caption flags the ~0.54 m offset between the two metrics at the 5-year window scale (network-mean Pearson r = 0.95 with summer minima at the 5-year scale; see §S.18 of the Methods Supplement).

**Method A and Method B (v1.1.2).** Script 26 produces *two* per-cluster MSL5 trajectories that differ in their aggregation:

- **Method A** (per-well aggregation across the extended cluster network) is the **headline monitoring metric**, written to `26_msl_5yr_per_cluster.csv`. ~25 wells per cluster in C5; closest to van Willegen's per-piezometer calibration framework; used in the §4.8.3 trajectory figure and spatial map.
- **Method B** (cluster centroid from `03_regional_averages.csv`, LCSC reference network only) is the **SSM-consistent companion**, written to `26_msl_5yr_per_cluster_centroid.csv`. ~5 wells per cluster in C5; same baseline as the SSM β coefficients, P_flood, and the Script 11 Section 5 transfer function; used by Script 26b's projection figure.

The two methods can differ by tens of cm (mean |Method B − Method A| ≈ 0.30 m across the network; max 0.78 m at C4 2011) because they describe different network compositions, not different aggregation algebra. Both are valid; they answer different questions. The chapter S.18 of the Methods Supplement explains the distinction in editorial detail.

**Equilibrium wetness index and vegetation cross-validation (v1.3.2).** In addition to the observational MSL5, the script computes an equilibrium wetness index (EWI) — the steady-state level implied by each well's SSM coefficients under long-term mean climate, h_disp,eq = (β₁ × mean P − β₂ × mean PET)/β₃, with EWI = h_disp,eq − DRAINAGE_DATUM in the ground frame; no upstand term is added. Reference wells take β from `03_master_data.csv`; extended wells are fitted in-script via the shared `fit_ssm()` (single pass, flagged `network='extended'`). The index is calibrated onto the MSL5 scale by OLS (MSL5 = a + b·EWI) over the open-dune wells (clusters C1–C3; C4/C5 forest wells are predicted but flagged `open_dune_scope=False`, the coefficients being least constrained there), and a per-well observed-versus-predicted comparison is written so the prediction can be weighed directly. A one-off cross-validation — not part of the recurring pipeline — tests MSL5 and EWI against the van Willegen Ellenberg-F dataset (van Willegen et al. 2024; Hill et al. 1999); the two are statistically indistinguishable (Williams' test, 1959). CEH13/CEH14 (β₃ ≈ 0) and any well below MIN_OBS are excluded. No spatial EWI surface is produced.

**Year-to-year persistence (1.23.0, D-216).** `compute_metric_diagnostics()` sets the observed lag-1 autocorrelation of each well's annual spring level beside the expectation exp(−12·β₃) from the well's Model B β₃ (reference wells from `03_16_model_b_persistence.csv`; extended wells `fit_ssm(intercept=True)`). Model B's β₃ is datum-free, so the expectation follows the datum-free mean-reversion time; Model A's (`rho_ar1_expected_model_a`, kept as a diagnostic column) is the datum's recession constant (D-109). The memory is about half a year, so successive springs are close to independent, as observed.

**Reads.**

- `01_wells_clean.csv` (Script 01 (step 1)) — reference-network monthly depths
- `01_wells_extended.csv` (Script 01 (step 1)) — extended-network monthly depths
- `01_well_elevations.csv` (Script 01 (step 1)) — Upstand_m for pipe→ground conversion
- `01_locations.csv` (Script 01 (step 1)) — easting/northing for the spatial map
- `01_wells_provenance.csv` (Script 01 (step 1)) — interpolated-cell flag (S.1 limit=1 policy)
- `02_07_cluster_membership_k5.csv` (Script 02 (step 3)) — reference cluster IDs
- `06_pear_membership_audit_sitewide.csv` (Script 06 (step 7)) — extended cluster IDs
- `03_regional_averages.csv` (Script 03 (step 4)) — cluster-centroid monthly series for Method B (v1.1.2)
- `03_master_data.csv` (Script 03 (step 4)) — reference-well SSM β coefficients for the EWI (v1.3.2)
- `01_climate.csv` (Script 01 (step 1)) — RAF Valley monthly P/PET for the EWI long-term climatology (v1.3.2)

**Writes.**

- `26_msl_annual_per_well.csv` — per (well, hydro_year) annual MSL and MAX with completeness flags
- `26_msl_5yr_per_well.csv` — per (well, end_year) 5-year MSL5 and MAX5 with cluster IDs
- `26_msl_5yr_per_cluster.csv` — **Method A** cluster-mean trajectory: mean, median, std per (cluster, end_year). Headline monitoring metric.
- `26_msl_5yr_per_cluster_centroid.csv` — **Method B** cluster-centroid trajectory from `03_regional_averages.csv`. SSM-consistent companion (v1.1.2).
- `26_msl_5yr_latest_per_well.csv` — most-recent valid MSL5 per well (input for the spatial map)
- `26_msl_5yr_trajectory.png` — cluster-mean MSL5 trajectory with SD15b/SD16 reference lines and intervention markers (report figure; Method A)
- `26_msl_5yr_map.png` — IDW-interpolated MSL5 surface with DEM hillshade, KML overlays, ridge mask; van Willegen quadrat wells flagged (report figure; Method A per-well basis)
- `26_msl_5yr_quadrat_wells.png` — per-well trajectories at the 17 van Willegen co-located quadrat wells (supplement figure)
- `26_msl_results.txt` — run transcript with cluster summary and per-quadrat-well values
- `26_equilibrium_wetness_index_per_well.csv` — per-well EWI (pipe & bg frames, β, cluster, network tier) (v1.3.2)
- `26_ewi_msl5_comparison.csv` — per-well observed vs EWI-predicted MSL5, residual, `open_dune_scope` & `in_van_willegen` flags (v1.3.2)
- `26_metric_diagnostics_per_well.csv`, `26_index_precision_by_cluster.csv`, `26_metric_diagnostics.png` — spring-level SD, observed and expected (Model B; Model A twin) lag-1 autocorrelation, MSL5 window standard error

**Other.**

  - `INTERVENTION_MARKERS` built from `utils.scraping_common` canonical dates (SCRAPING_DATE, INTERVENTION_DATE, SCRAPING_DATE_2)
  - All methodological constants sourced from `utils.config` (MSL_SPRING_MONTHS, MSL_MIN_MONTHS_PER_SPRING, MSL_MIN_YEARS_IN_WINDOW, MSL_TRAJECTORY_START_YEAR, VW_QUADRAT_WELLS)
  - All output paths sourced from `utils.paths` (OUT_26_*)


#### Step 32 — 26b_van_willegen_msl_projections
**Purpose.** Project each cluster's MSL5 trajectory under UKCP18 RCP8.5 50th-percentile Wales scenarios (2050s and 2080s) as the sustained change in water level (2.0.0, D-216). A climatological response under the observed sequence of years, not a forecast of the level in any future year.

**Method.** A scenario changes each month's forcing by

    Δf(t) = β₁·P(t)·(sP(m) − 1) − β₂·PET(t)·(sPET(m) − 1)

and, the SSM being linear, the difference d between a run under the scenario and a run under the observed climate obeys

    d(t) = (1 − β₃)·d(t − 1) + Δf(t)

(`model_utils.scenario_delta_series`), in which the intercept and the drainage datum cancel. The run starts from the sustained state (`model_utils.sustained_monthly_response`). A shift held year after year therefore reaches about 1/β₃ times one month's change, so the projection is set by the datum-free mean-reversion time, and β₁, β₂, β₃ are the cluster's Model B coefficients (`03_16_model_b_persistence.csv`), whose β₃ is datum-free (D-216, D-217). A cluster whose Model B β₃ is not identified (`model_utils.response_identified`, the `PASTAS_IDENT_*` rule) is withheld: C4. Each MSL5 window is shifted by the mean of d over its springs (`config.MSL_SPRING_MONTHS`, D-189); the long-run value is `msl5_shift_sustained_m`.

Until 2.0.0 the script added one month's Δf over March–May (a rate, m/month) to the trajectory as a level; that convention, and the "MSL5 insulated, summer three to five times more exposed" reading built on it, are retired. The 2050s scenario changes annual P − PET by about as much as the observed 1989–96 dry stretch; the 2080s change lies beyond anything in the record.

UKCP18 multipliers used (matching Script 19 `SCENARIO_PARAMS`):

| Scenario | sP_winter | sP_summer | sPET_winter | sPET_summer |
|---|---|---|---|---|
| 2050s | 1.10 | 0.85 | 1.05 | 1.20 |
| 2080s | 1.20 | 0.70 | 1.10 | 1.35 |

Winter = Nov–Mar; Summer = May–Sep; April and October are shoulder months taking the mean of the winter and summer multipliers. Authors should note the standard UKCP18 caveat: the multipliers are 50th-percentile central estimates, and the 5th–95th percentile ranges span much wider intervals at end-century (Met Office, 2018).

**Centroid and per-well.** This script's summary is the cluster-centroid projection; the per-well pathway (`_perwell`) averages each well's sustained response and is the one Script 19 and the report quote. They can differ widely (see Step 24).

**Reads.**

- `03_16_model_b_persistence.csv` (Script 03 (step 4)) — Model B coefficients: cluster centroids (full record) and reference wells (comparison window)
- `01_climate.csv` (Script 01 (step 1)) — RAF Valley monthly P, PET (the observed sequence the runs are carried over)
- `26_msl_5yr_per_cluster_centroid.csv` (Script 26 (step 31), v1.1.2 Method B) — observational baseline overlaid in figure

**Writes.**

- `26b_msl5_ukcp18_projection.png` — per-cluster MSL5 trajectories, observed and under the 2050s (squares) and 2080s (triangles) scenarios, labelled at the line ends; C4 marked not identified. Supplement figure (§S.18b).
- `26b_msl5_ukcp18_projection_summary.csv` — per (cluster, scenario) centroid summary: Model B β₁, β₂, β₃, e-fold time, identification, observed and perturbed window means, the mean/min/max window shift, the sustained shift `msl5_shift_sustained_m`, and the retired one-month rate for reference (`spring_one_month_rate_model_a_m`). Source of Methods Supplement Table 73.
- `26b_msl5_ukcp18_projection_summary_perwell.csv` — per (cluster, scenario) mean and median of the per-well sustained ΔMSL5 (`msl5_shift_sustained_mean_m`, `_median_m`), the wells used and the wells withheld as not identified. Validation target for Script 19's ΔMSL5 row.
- `26b_monthly_delta_h_per_cluster.csv` — full 12-month Δh per cluster per scenario (120 rows: 5 clusters × 2 scenarios × 12 months)
- `26b_msl5_ukcp18_results.txt` — run transcript

**Other.**

- UKCP18 multipliers hardcoded in `UKCP18_SCENARIOS` at the top of the script; documented in the docstring; cross-referenced to Script 19's `SCENARIO_PARAMS` and `utils.config.UKCP18_*`
- The level response uses `utils.model_utils.climate_forcing_change_12()`, `sustained_monthly_response()`, `scenario_delta_series()` and `response_identified()` (model_utils 1.20.0, which since 1.19.0 also bounds Model B's β₃ below at `MODEL_B_BETA3_MIN`, D-332)
- All output paths via `utils.paths.OUT_26B_*`
- v2.1.0 (D-224): the centroid and per-well pathways also run on Model A — centroids from `03_03_cluster_mechanistic_coefficients.csv`, wells from `03_master_data.csv` — paired with Model B's identification, into `26b_msl5_ukcp18_projection_summary_model_a.csv` and `26b_msl5_ukcp18_projection_summary_perwell_model_a.csv`; the figure draws Model A as filled markers on a lighter line.


#### Step 33 — 26c_msl5_report_figures
**Purpose.** Produce the two report-format MSL5 figures cited in §4.8.3 and §4.13.1 of the main report. The script is a display-only companion to Scripts 26 and 26b — it reads their canonical outputs (and Script 19's `19_scenario_summary.csv`) and recomputes nothing. The methodological pair is Scripts 26 (observational MSL5) and 26b (UKCP18 projection); Script 26c is the report-rendering step that turns those canonical outputs into the two figures used in the report's results chapter.

**Figure 1 — `fig_msl5_trajectory_report.png` (cited in §4.8.3).** Cluster-mean MSL5 trajectory 2014–2025, plotted against the Curreli (2013) SD15b (−0.61 m) and SD16 (−0.98 m) reference values, with the SD16 dry-slack zone shaded for visual emphasis. It is the report-format companion to Script 26's methods-context figure `26_msl_5yr_trajectory.png`: the two figures show the same data (Method A, cluster trajectories under the 2014–2025 window-end restriction); the difference is that the methods-context figure retains the intervention markers (2015 scrape, 2017 clearfell, 2023 re-scrape) for methodological clarity, while the report-format figure omits them and adds the SD16 shading and 2025 value labels for direct ecological readability.

**Figure 2 — `fig_msl5_vs_summer_min_projection.png` (cited in §4.13.1).** Two-panel horizontal-bar contrast of ΔMSL5 against Δsummer-minimum for the five clusters under UKCP18 RCP8.5, 2050s in the top panel and 2080s in the bottom. Both bars come from Script 19's `19_scenario_summary.csv` (v1.3.0): ΔMSL5 from `season = msl5`, the summer level from `season = summer`, each the mean over the same wells of the per-well sustained response on Model B (D-216), drawn filled; from v1.4.0 the same on Model A from `19_scenario_summary_model_a.csv`, drawn hatched beside it (D-224); C4 is marked not identified under both. The figure's point: the spring metric moves far less than the summer level in the open dune (C1, C2), and about half as much at C3 and C5, where the longer mean-reversion time carries a summer deficit into the following spring.

**Reads.**

- `26_msl_5yr_per_cluster.csv` (Script 26 (step 31), Method A) — cluster-mean trajectory series
- `26b_msl5_ukcp18_projection_summary.csv` (Script 26b (step 32)) — per-cluster ΔMSL5 under 2050s and 2080s
- `19_scenario_summary.csv` (Script 19 (step 24)) — per-cluster seasonal Δh; the `season=summer` rows supply the Δsummer-minimum bars
- `19_scenario_summary_model_a.csv` (Script 19 (step 24), v2.29.0) — the same on Model A, the hatched bars (D-224)

**Writes.**

- `fig_msl5_trajectory_report.png` — report-format trajectory figure (§4.8.3)
- `fig_msl5_vs_summer_min_projection.png` — two-panel ΔMSL5 vs Δsummer-minimum contrast (§4.13.1)
- `26c_results.txt` — run transcript with the values plotted in each figure

**Other.**

- No new analytical computation; the script is a display step.
- All output paths via `utils.paths.OUT_26C_*` / `DIR_26C`.


### Phase 14 — Cluster Framework Diagnostics (post-review)

Phase 14 contains three diagnostic scripts that test post-Script-25 implications for the cluster framework documented in §5.1 and §4.2.2 of the report. All consume already-produced pipeline outputs and write into their own output directories; all are documented in Methods Supplement §S.19.

#### Script 28 — 28_c3_detrend_check (step 35)

**Purpose.** Quantitative validation of the §5.1 aquifer-architecture framing. Tests the hypothesis that C3 is mechanistically C2 with a coastal-erosion drift superimposed by de-trending each well's monthly hydrograph against the Script 25 forest-free linear-capped gradient and re-classifying against the un-de-trended cluster centroids. The H1-supporting outcome would be that ≥17 of 19 testable C3 wells (the 21-well C3 cluster minus the two intervention wells CEH36 and WMC3) migrate to a C2 best-match. The headline result is **H0 confirmed**: 0 of 19 C3 wells genuinely migrate; the C3/C2 distinction is constitutive aquifer architecture, not a coastal-drift artefact.

**Reads.**

- `02_cluster_stats.csv` (Script 02)
- `01_wells_clean_maod.csv` (Script 01)
- `03_regional_averages.csv` (Script 03)
- `25_01_panel_fit_parameters.csv` (Script 25)
- `25_02_per_well_summer_min_slopes.csv` (Script 25)

**Writes.**

- `28_c3_detrend.csv` — per-well: original best-match, de-trended best-match, sensitivity outcomes
- `28_c3_detrend_results.md` — memo with headline, decision rule, robustness summary
- `28_c3_detrend_panel.png` — 4-panel figure (original vs de-trended hydrographs, classification scatter, sensitivity bars)

**Other.**

- All paths via `utils.paths.OUT_28_*`.
- Routed from `HANDOVER_c3_detrend_check.md`; documented in §S.19.1 of the Methods Supplement; supports the §5.1.1 paragraph on aquifer-architecture validation in the main report.

#### Script 29 — 29_c3_within_variance_check (step 36)

**Purpose.** Characterises the within-cluster heterogeneity for C3 once cluster identity is validated (Script 28). Regresses nine per-well behavioural metrics — slope_m_yr, β₁, β₂, β₃, recession e-folding time t_R = −1/ln(1 − β₃) (`recession_time_months`), long-term mean head, summer-min depth, winter-max depth, seasonal amplitude — against five spatial and hydrogeological predictors (Script 25 exponential coastal predictor, distance to CEH36, distance to forest edge, ground elevation, depth-to-water). Reports R² per metric (univariate and full model) and drop-one unique contributions to identify which predictors carry distinct signal. Headline finding: ~70–80% of within-C3 variance in the SSM coefficients is explained by spatial position, with distance to CEH36 emerging as the strongest unique predictor across β₁/β₂/β₃/t_R — a hydrogeological axis within C3 anchored near the SW interior, distinct from coastal proximity.

**Reads.**

- `02_cluster_stats.csv` (Script 02)
- `01_wells_clean_maod.csv` (Script 01)
- `01_locations.csv` (Script 01)
- `07_spatial_coefficients/07_coeff_maps_data.csv` (Script 07)
- `07_spatial_coefficients/07_coeff_05_cluster_ranges.csv` (Script 07)
- `25_01_panel_fit_parameters.csv` (Script 25)
- `25_02_per_well_summer_min_slopes.csv` (Script 25)
- `data/geo/Features.kml` (forest polygon for dist_forest predictor)

**Writes.**

- `29_within_c3_variance.csv` — per-well metrics + predictors
- `29_univariate_R2.csv` — single-predictor R² per metric
- `29_drop_one.csv` — drop-one unique contribution per predictor × metric
- `29_within_c3_variance_results.md` — memo with R² matrix, headline interpretation, caveats
- `29_within_c3_variance_panel.png` — 6-panel figure (per-well metric scatter, drop-one heatmap)

**Other.**

- All paths via `utils.paths.OUT_29_*`.
- Documented in §S.19.2 of the Methods Supplement; supports the §5.1.1 paragraph on within-C3 spatial structure in the main report.


#### Script 30 — 30_c4_drainage_identifiability (step 37)

**Purpose.** Direct identifiability test of C4 Main Forest's low drainage coefficient. Because β₂·PET and β₃·h_disp are the two loss terms, the obvious objection to C4's low β₃ is that they are collinear at the deep-water-table forest cluster, making the low value a fitting artefact. This script tests that objection at the cluster-centroid scale (the scale the report cites, reproducing Table 1) with four diagnostics: (A) collinearity — VIF of `h_disp_prev` on {P, PET}, corr(PET, h_disp_prev), condition number; (B) signal — SD/range of `h_disp_prev` (the leverage that sets β₃'s precision) and β₃'s SE; (C) recession — recession-only (Δh<0) drainage response controlling for PET; (D) closure — the water-balance-closure-minimising β₃ (β₁,β₂ refit at each). C4 has the network-minimum collinearity (VIF ≈ 1.1) and the network-maximum displacement variation, β₃ = 0.020 is significant (p = 0.003), and the closure-minimising β₃ (≈ 0.026) sits near it — so the low β₃ is real, not degenerate. A per-well panel shows individual C4 fits are noisy (CEH14 negative, most individually non-significant) but with low VIF throughout, confirming the instability is limited power on a small coefficient rather than collinearity. Supersedes the earlier triangulation sensitivity (`30_c4_constrained_fit.py`); labelled diagnostic — does not revise the canonical coefficients.

**Reads.** `01_wells_clean.csv`, `01_climate.csv`, `01_locations.csv`, `03_master_data.csv`, `26_msl_5yr_per_well.csv` (cluster ids), `18_wtf_01_well_sy_estimates.csv`.

**Writes.** `30_c4_identifiability_by_cluster.csv`, `30_c4_perwell_beta3.csv`, `30_c4_report_numbers.csv`, `30_c4_drainage_identifiability.png`.

**Where it lands.** §4.2.2 (results flag) and §5.6.1 (substrate decomposition) of the main report, the corrected-C4 column of Table 5, and Methods Supplement §S.19.3.

### Phase 15 — Observed Differential Change, Envelope, and Driver Validation (Scripts 32, 33, 35, 36, 37, 37b)

Step 38 — `32_differential_movement.py` — the secular differential drift of the spring water table (report Fig 76). Per-well OLS trend of the anomaly (well minus site-mean spring level) against year, with AR(1)-corrected significance cross-checked by a moving-block bootstrap. Window-robust by construction; the robust signal is the coastal-margin decline. Reads `01_wells_clean.csv`, `01_locations.csv`, `03_master_data.csv`.

Step 39 — `33_envelope_amplification.py` — the climate-swing amplification field and drought-floor surface (report Figs 78 and 59). Compares genuine wet/dry extremes (antecedent-matched) rather than two marginal windows. The amplification panel (Fig 78) uses the CO-TEMPORAL per-well coefficient from `utils.envelope_metric` (each well's swing ÷ the reference-core swing recomputed over that well's own extreme years — common-mode removed, artefact-free; forest ~1.7×, lake ~0.6×, site-mean swing ~0.75 m). The drought-floor (Fig 79) is raw dry-extreme depth with the ecological threshold contoured. CEH13/CEH14 are INCLUDED (the coefficient is observational and independent of the SSM); only the Llyn Rhos-Ddu lake gauge is excluded. Reads the same three canonical inputs.

Step 40 — `35_per_well_amplification.py` — the per-well climate-sensitivity coefficient (Paper 1 aquifer characterisation), the discrete companion to Step 37's surface. Same co-temporal method via `utils.envelope_metric`, over wider antecedent-screened extreme pools for per-well robustness and to reach short-record wells. Produces a coefficient table (with delete-one-year jackknife 90% CIs and an A/B/C confidence tier by record completeness), an SSM-calibration figure (coefficient vs the independently-fitted β₂/β₃ — the regression uses only reliable-β wells; SSM-unreliable wells such as CEH13/CEH14 are shown but not fitted), and a discrete per-well marker map. No interpolated surface (that is Step 37's job). Reads `01_wells_clean.csv`, `01_locations.csv`, `03_master_data.csv` and the Script 06 Pearson membership audit.

Step 41 — `36_absolute_climate_trend.py` — the absolute climate-removed per-well secular trend map (report Figure 77). Unlike Step 36's differential anomaly (well minus site-mean, which inverts sign over a wet-spring-lifted window), this is an **absolute** trend: a per-well joint OLS `h(t) = a + b·CWB(t) + c·t` against the spring climatic water balance (CWB, MAM P − PET, no lag), with the secular trend `c` orthogonal to the climate term by construction. A coverage filter excludes wells whose record can't support a trend over the window (pre-2011 start, ≥80% window span). Primary window 2005–2025; robustness window 2011–2025. Only the lake gauge is excluded; CEH13/CEH14 are retained (observational, independent of the SSM). Interpolated via `add_idw_surface()` (hull_buffer_m=100) to the canonical grid. Reads `01_wells_clean.csv`, `01_locations.csv`, `03_master_data.csv`, `01_climate.csv`. Outputs to `outputs/36_absolute_climate_trend/`: `36_absolute_climate_trend_per_well.csv`, both period maps, `36_results.txt`. Analytical-default tier — cited directly in main-report §5.7.5 (per-cluster trend values).

Step 42 — `37_driver_validation.py` — per-driver scale-factor regression validating Script 20's modelled driver-change field against Step 39's climate-corrected per-well trends. `dh_corr,i = s_coast·coast_i + s_cf·clearfell_i + c + ε_i`, OLS with HC3 robust SEs, three windows (2006–2012, 2018–2025, 2005–2025); C2 Dune is the driver-free negative control, C1 Lake Edge excluded (sluice-controlled). A validation step — sets no amplitude used elsewhere. Reads Script 36's per-well endpoint differences, Script 20's unit driver fields, δ₀/L_cg from Script 25, the clearfell step from `10a_report_numbers.csv`. Outputs to `outputs/37_driver_validation/`: `37_scale_factors_by_window.csv`, per-well CSV, predicted-vs-observed/residual maps, `37_implied_delta0_trajectory.png`, `37_results.txt`. **Headline result is a bounded null**: every scale-factor CI spans zero (s_coast 0.53 [−0.12, 1.18] full-record) — the coastal and clearfell fields are collinear (r≈−0.48 with easting) and per-well residual scatter exceeds the driver amplitudes, so the dominant resolvable component of change is the uniform intercept (common-mode), not the driver-shaped fields. Analytical-default tier — the driver-validation result is written into main-report §5.7.

Step 43 — `37b_driver_footing.py` — Part B: comparative driver footing, placing forest/scrape/coast on a common footing over 2005→2025 in three currencies (peak local head change; area-integrated change in mm·ha and, via representative Sy (0.308 coast/scrape, 0.271 forest), m³; Curreli 2013 threshold crossings), each driver split into gain and loss components. Uses **observed anchors** where available (clearfell +108.2 mm, scrape on-site +128.1 mm) and modelled fields elsewhere (scrape off-site −41.3 mm, from the drain cone) and the **modelled** Script 20 fields at 2025 amplitude — never Step 40's scale factors, which are null. First-order linear superposition, an upper bound in overlap zones. Outputs to `outputs/37b_driver_footing/`: `37b_driver_footing.csv`, comparative figure. Headline volumes: coastal erosion −247,495 m³; scrape net −64,963 m³ (on-site +613 mm·ha vs off-site −21,686 mm·ha); clearfell +16,177 m³ (the only unambiguous net relief). Analytical-default tier — the comparative-footing result is written into main-report §5.8. The unexplained uniform decline is carried at −11.0 mm yr⁻¹ as a central estimate the record does not resolve; coastal retreat is the largest term the record resolves locally, the uniform decline the largest integrated over the site.

Both Steps 36 and 37 stand opposite the §5.7.5 window-sensitivity caution: what the record robustly *can* show, beside what a two-window comparison cannot. Constants in `config.py` (`DIFF_*`, `ENVELOPE_*`, `ACT_*`); paths in `paths.py` (`DIR_32/OUT_32_*`, `DIR_33/OUT_33_*`, `DIR_36/OUT_36_*`, `DIR_37/OUT_37_*`, `DIR_37B/OUT_37B_*`).

### Phase 16 — Window Sensitivity, Coastal Transect, and Supplementary Cluster Diagnostics (Scripts 24b, 31, 31b, 34, 38, 39, 40, 41)

Eight standalone steps wired into the orchestrator so they regenerate whenever upstream data change; none re-fits the SSM. Steps 47 (Script 34), 48 (Script 38), 49 (Script 39), 50 (Script 40) and 51 (Script 41) run analytical-default; Steps 44–46 (Scripts 24b, 31, 31b) remain opt-in (`--with-supplementary`).

Step 44 — `24b_residual_climatology.py` — cluster-stratified residual climatology, discriminating among three candidate mechanisms for the seasonal structure in Script 24's SSM residual field (winter-phased nonlinear recharge, site-wide; ridge-derived lateral input, ridge-proximal/forest-concentrated; canopy-interception over-estimation, forest-confined), via the cluster-stratified winter-minus-summer contrast plus a within-forest ridge-distance gradient. Reads Script 22's per-well residuals, Script 03's cluster/coordinate data, and the site forest polygon. Outputs to `outputs/24b_residual_climatology/`: `24b_01_cluster_climatology.csv`, `24b_02_peak_winter_minus_summer.csv`, `24b_03_per_well_winter_minus_summer.csv`, `24b_04_cluster_climatology.png`, `24b_05_interpretation.txt`. Opt-in tier — mentioned only in the main report's Phase 16 methods-overview enumeration, no figure/number of its own reproduced elsewhere in the report.

Step 45 — `31_cluster_validation.py` — independent validation of the k=5 partition against evidence the clustering never used, organised by independence tier: Tier 1 external (geography, forest polygon, coast distance, elevation); Tier 2 metric-independent (hydrograph magnitude descriptors — the clustering used correlation/shape, not magnitude); Tier 3 convergent (same water levels, different estimation method — SSM/WTF/LCSC); Tier 4 robustness (does k=5 survive alternative linkage/distance metrics — ARI against the canonical Ward+Pearson partition). All canonical numbers read live from pipeline CSVs. Outputs to `outputs/31_cluster_validation/`: `31_validation_summary.csv`, `31_method_robustness_ari.csv`, `31_forest_confusion.csv`, `31_forest_borderline.csv`, `31_cluster_validation_panel.png`. Opt-in tier — same enumeration-only report status as Script 24b.

Step 46 — `31b_separation_vs_recoverability.py` — standalone companion to Step 43. For each independent variable X, places separation (η², variance in X explained by the partition) beside recoverability (ARI, whether Ward k=5 on standardised X alone rebuilds the canonical clusters). The point: separation is consistently high while recoverability is consistently low — the clusters differ on these variables but the variables alone don't reconstruct them, because hydrograph timing carries information no static attribute holds. Reads `01_well_elevations.csv` (dist_coast_m) and the same cluster/partition inputs as Step 43. Outputs to `outputs/31_cluster_validation/`: `31b_separation_vs_recoverability.csv`, `31b_separation_vs_recoverability.png`. Opt-in tier — same enumeration-only report status.

Step 47 — `34_window_sensitivity.py` — the MSL5 two-window sensitivity demonstration (report §5.7.5). Places the single 2017→2023 MSL5 comparison (the §4.12 headline, −104.7 mm on this panel, n = 60) inside the envelope of every admissible window pair, deliberately including pairs touching the anomalously wet 2024 spring, to show the two-window method cannot resolve absolute site-wide change. Reads the committed per-well annual spring MSL (`26_msl_annual_per_well.csv`). Admissible pair = common panel ≥ `config.MSL5_WINDOW_MIN_PANEL` (40) wells. Outputs to `outputs/34_window_sensitivity/`: `34_window_matrix.csv`, `34_results.txt`, `34_window_sensitivity.png`. **Headline result:** site-mean change spans −0.16 to +0.23 m across 55 admissible pairs, changing sign (17 falling, 38 rising); most negative pairing 2017→2019 (−161 mm), most positive 2015→2024 (+229 mm). Analytical-default tier — extensively cited with numbers in main-report §5.7.5.

Step 48 — `38_coastal_transect.py` — the coast-to-inland MAM transect, a model-free observational test of whether the coastal head gradient grows (erosion-consistent) or stays a constant offset (static substrate-geometry-consistent). Coastal anchor CEH22, inland anchor NW4 (~1 km inland, outside the Script 25 drawdown reach L≈900 m); CEH40/CEH41 are annotated profile-only points. Headline metric: coast-minus-inland MAM head difference, AR(1)-corrected OLS trend, 2010–2023 (n=14). Reads `01_wells_clean.csv` and δ₀/L_cg from Script 25's `25_01_panel_fit_parameters.csv`. Outputs to `outputs/38_coastal_transect/`: `38_coast_inland_difference.jpg`, `38_transect_profile.jpg`, `38_transect.csv`, `38_results.txt`. **Headline result:** −27.8 mm/yr (95% CI −36.1 to −19.3), consistent with Script 25's modelled δ₀ (−31.3 mm/yr) from an entirely independent construction. Analytical-default tier — cited with full numbers in main-report §4.10.4.

Step 49 — `39_ccw_hindcast.py` — the SSM hindcast against the 1989–96 CCW dipwell record, and the pipeline's only test of the state-space model outside the window it was fitted on. Coefficients fitted over 2005–2026 are applied to RAF Valley climate from the start of that record, and the simulated water table over June 1989 to April 1996 is compared with the CCW observations. Because the comparison is against **levels** rather than a rate, it is untouched by the record-length limitation that governs the site-wide trend analyses (§5.7.7).

*Raw-input exception.* This is the one registered step that reads an input no earlier step produces: `data/ccw_1989_1996_depths.csv` (the CCW block as tidy monthly rows, with a censoring flag) and `data/ccw_1989_1996_code_map.csv` (CCW code → well, with a status and the evidence for each assignment). It is in the same documented class as Scripts 09/10 for the BACI and Script 24 for sunshine hours. If either file is absent the step warns and returns cleanly, so a checkout without the historic block still completes a full run.

*Method.* Simulation uses `utils.model_utils.simulate_ssm`, never a local copy. The run starts at each well's equilibrium depth under mean forcing and spins up for ~700 months, and the script demonstrates rather than asserts that the initial condition is forgotten by restarting from ±1 m and reporting the largest resulting difference over the comparison window. Readings pinned at the −2.000 m pipe base are left-censored and are dropped from every metric and counted. Only codes with a `confirmed` mapping, a complete committed coefficient triple and fewer than `config.CCW_MAX_CENSORED_FRACTION` censored months are admitted; every exclusion and its reason is written to `39_results.txt`.

*Diagnostics.* NSE alone cannot separate a hindcast that mistimes the swing from one that tracks it against the wrong datum, so the outputs carry three further columns: the observed-to-predicted correlation (dynamics), the NSE with the mean offset removed (what the fit would be at the right level), and each well's epoch shift — its 1989–96 mean less its modern mean — with an automatic flag on any well whose shift sits on the opposite side of zero from the network median. That flag is a data-quality check on the record, not a verdict on the model; it caught a code mis-assignment on first issue.

*Sensitivity.* The coefficients postdate the site-wide β₁ decline, so the 1989 value was plausibly higher. Results are reported as an envelope over `config.CCW_BETA1_SCALINGS` rather than as a point estimate, and the envelope is drawn on the figure.

Outputs to `outputs/39_ccw_hindcast/`: `39_01_hindcast_per_well.csv`, `39_02_hindcast_series.csv`, `39_03_beta1_sensitivity.csv`, `39_04_hindcast.png`, `39_results.txt`. Analytical-default tier — cited in main-report §5.7.8.

Step 50 — `40_shoreline_retreat.py` — shoreline retreat from the digitised coastline epochs, measured as SIGNED shore-normal displacement between the committed coast lines (`data/geo/`), with the diagnostics that decide whether the result is a measurement of a shoreline at all — floor, control and generalisation tests — and the rate WITHHELD (`rate_m_yr` NA with a `withheld_reason`) when they fail (D-085, D-086). Outputs to `outputs/40_shoreline_retreat/`: `40_01_epoch_series.csv`, `40_02_normals.csv`, `40_03_control.csv`, `40_04_generalisation.csv`, `40_05_dtm_profile.csv`, `40_06_coastal_sensitivity.csv`, `40_07_storm_pair.csv`, `40_01_alongshore_profile.png`, `40_report_numbers.csv`. Analytical-default tier; the measured 1899–2026 retreat travels into Script 44 as context.

Step 51 — `41_canopy_cover.py` — canopy and forest-cover change from the dated aerial series: a TEXTURE index (local luminance variance normalised between open-ground and mature-conifer references inside the same frame), stratified by leaf state (`config.LEAF_*_MONTHS`), for the restock and clearfell regions; every KML read has gone through `utils/kml_io.py` since Script 41 2.7.0. Outputs to `outputs/41_canopy_cover/`: `41_01_canopy_index.csv`, `41_02_change_events.csv`, `41_03_registration.csv`, `41_04_canopy_series.png`, `41_05_canopy_trajectory.png` (report §4.6.8), `41_report_numbers.csv`. Analytical-default tier.

### Phase 17 — Synthesis Figures, Greyscale Conversion, and the Ranwell 1951–53 Record

Step 52 — `09f_management_effects.py` — the spatial-reach synthesis figure (management interventions + coastal retreat, §5.8; two-pass, reads Scripts 20/25/09d/10a with documented first-pass fallbacks via `pipeline_params.default_value()`). Step 53 — `09g_mechanism_diagrams.py` — the mechanism-diagram grid (starting states + dune scrape + clearfell + full-width coastal reach panel) and the standalone coastal reach figure, both for §5.8 (schematic, not to scale, illustrative — captions supplied in the document text). Built on `utils/mechanism_fig_utils.py` (chained short-Dupuit-segment solver on a shared exaggerated profile, common 09f-derived amplitude scale); all physical amplitudes read live from `09f_01_reach_profile.csv` (row 0 edge amplitudes + full reach columns), `10m_report_numbers.csv` (measured WMC3 off-cut) and `10a_report_numbers.csv` (clearfell steps), with `pipeline_params` first-pass fallbacks; schematic drawing constants in `config.py` (`MECH_FIG_*`). Outputs `09g_mechanism_grid.svg/.png` and `09g_coastal_vs_climate_reach.svg/.png` to `outputs/09_scraping_intervention/`. Step 54 — `27_greyscale_figures.py` — converts all colour figures in `outputs/` to journal-ready greyscale versions under `outputs_bw/`. Discovery-based: rglobs the colour output tree; no per-figure paths needed. See the script docstring for usage flags (`--enhanced`, `--dpi`, `--skip-maps`, `--exclude-problem`, `--dry-run`).  <!-- former path -->


---

#### Step 59 — 47c_depth_to_water
**Purpose.** How deep the water table lies at its wettest and at its driest: the 2 m LiDAR ground less Script 01b's surfaces, kriged again with every well's level measured from the LiDAR ground at the well. Saved on the Sentinel wet-area grid so that the two can be compared cell for cell. A display step: it draws no finding.

**Reads.** Script 01b's outputs, 01_wells_all.csv and 01_well_elevations.csv (through utils.water_table), the 2 m DEM, Features.kml.

**Writes.** `outputs/47c_depth_to_water/`: 47c_01_wells.csv, 47c_02_sentinel_grid_10m.tif, 47c_03_depth_wettest_2m.tif, 47c_04_depth_driest_2m.tif, 47c_report_numbers.csv (depthwater_*), and two maps.

#### Step 60 — 47d_sentinel_depth (SQ-35)
**Purpose.** Whether the depth to the wettest water table says which slack-floor cells Sentinel-2 has ever seen wet, whether it does better than the ground alone, and whether the shallowest cells are the first to wet. The rule was written before the run. A check added afterwards, with no verdict, sets the map against the wet ground vetted on the 24 March 2021 imagery.

**Reads.** 47c_01_wells.csv, 47c_02_sentinel_grid_10m.tif, data/sentinel/cell_thresholds.npz, data/geo/flood_extent_2021-03-24_vetted.kml, data/geo/warren.kml, 01_wells_clean.csv, the 2 m DEM; imports Script 47c.

**Writes.** `outputs/47d_sentinel_depth/`: 47d_01_scores.csv, 47d_02_wet_share_by_depth.csv, 47d_04_aerial_check.csv, 47d_report_numbers.csv (sentineldepth_*), `47d_03_depth_against_sentinel.png` and `47d_05_aerial_check.png`.

### Phase 19 — Independent Checks of the Per-Well SSM (Scripts 48, 50, 48b, 48c, 39b, 48d, 39c, 39d, 48e, 48f, 48g, 48h, 48i, 48j, 48k, 26e, 48l, 48m, 48n, 48o, 48p, 48q, 48r, 48s, 48t, 48u, 48v, 48w, 48x, 31c, 48y, 48z, 57, 58)

#### Step 61 — 48_pastas_crosscheck
**Purpose.** Fit Pastas (exponential response, with and without AR(1) noise) at every reference well on the comparison window and the full record and set its parameters beside both SSM forms; and (1.4.0–1.5.0, D-217) compare the forms directly. Pastas fits a free base level as Model B does, so its agreement with Model B is a check of the implementation, not independent support for either form (D-217).

**Model A against Model B (`48_04_model_a_b_diagnostics.csv`, `modelab_*` report numbers).** Per reference well, full record: split-sample skill (each form fitted on one side of `config.MODEL_AB_SPLIT_DATE` and free-run over the other, NSE on at least `MODEL_AB_MIN_TEST_MONTHS` observed months, both directions); model-free memory (e-fold of the lag-1 autocorrelation of the observed deseasonalized level) beside each form's −1/ln(1 − β₃); the β₂/β₃ and intercept/β₃ estimate correlations (`fit_ssm(with_corr=True)`); and the loss partition each form implies. Form M (1.5.0) is Model A with each well's datum at its depth to mean high water (`01_well_elevations.csv` ground level less `tide_mhw_m` from Script 01b): a physically anchored datum, which reproduces the 3.7 m partition but carries a longer memory and poorer out-of-sample skill (D-217).

**Reads.** `01_wells_all.csv`, `01_climate.csv`, `03_master_data.csv`, `03_16_model_b_persistence.csv`, `03_15_per_well_window_sensitivity.csv`, `01_well_elevations.csv`, `01b_report_numbers.csv`.

**Writes.** `48_01_pastas_per_well.csv`, `48_02_pastas_agreement.csv`, `48_03_synthetic_recovery.csv`, `48_04_model_a_b_diagnostics.csv`, `48_01_pastas_vs_ssm.png`, `48_report_numbers.csv`.

#### Step 62 — 50_record_length (opt-in diagnostic, D-222)
**Purpose.** What the record length decides. At every reference well Model A (no intercept, at `DRAINAGE_DATUM`) and Model B (free intercept, run at its fitted datum) are refitted on records of each length in `config.RECLEN_LENGTHS_MONTHS` and on the full record (a length counts fitted monthly changes). Four experiments: **forecast** (fitted on the months before `MODEL_AB_SPLIT_DATE`, free-run after it), **within-record hindcast** (fitted from the split, free-run before it), **CCW 1989–96 hindcast** (at the wells Script 39 admits, fitted on the first or last months of the modern record and run through Script 39's hindcast, now shared as `utils/hindcast_utils.py`), and **stability** (every non-overlapping placement of each length; a well's stable length is the shortest from which the median |β₃(L)/β₃(full) − 1| stays below `RECLEN_STABLE_TOL`, also in Model B mean-reversion times). On the full record it also emits both forms' expected spring persistence (1 − β₃)¹² (D-221) and, for T-103, the per-well comparison-window/full-record β₃ ratio from 03_15. Two identities are computed on every run and emitted (`reclen_check_*`): the full-length forecast and hindcast reproduce Script 48's split-sample NSE, and the CCW hindcast on the last `LCSC_DATA_LIMIT` months reproduces Script 39.

**Which datum the drier past supports (1.1.0, D-225).** Model A is refitted at every datum of Script 03's sweep (`DATUM_SWEEP_MIN_M` to `DATUM_SWEEP_MAX_M`) and run through three experiments: the CCW hindcast (comparison window and full record; all admitted wells and the open-ground wells), Script 48's split test, and the UKCP18 sustained projection with the room left above the datum (forest withheld, D-224). The supported datum maximizes the median CCW NSE and its band is every datum within `RECLEN_DATUM_NSE_TOL` of it, a rule fixed before the run. Identity checks: the project datum's CCW row reproduces Script 39, the split rows Script 48, and the projection Script 19's Model A rows. D-226: the coefficients stay at `DRAINAGE_DATUM`; projections are quoted at the supported datum beside Model B.

**Reads.** `01_wells_clean.csv`, `01_climate.csv`, `03_master_data.csv`, `03_15_per_well_window_sensitivity.csv`, the CCW 1989–96 depths and code map; `01_locations.csv` and `03_16_model_b_persistence.csv` (1.1.0); for the identity checks, `48_04_model_a_b_diagnostics.csv`, `39_01_hindcast_per_well.csv` and `19_scenario_perwell_model_a.csv`.

**Writes.** `50_01_record_length_per_well.csv`, `50_02_record_length_by_cluster.csv`, `50_03_ccw_hindcast_by_length.csv`, `50_05_stable_length_per_well.csv`, `50_04_record_length.png`, the report numbers (since J-15, 2026-11-24: one file per suite step, `50a_report_numbers.csv` to `50e_report_numbers.csv`, each step in its own folder); from 1.1.0 `50_06_ccw_hindcast_by_datum.csv`, `50_07_split_by_datum.csv`, `50_08_projection_by_datum.csv` and `50_09_datum_against_the_drier_past.png`.

#### Step 63 — 48b_pastas_robustness (opt-in diagnostic, D-387)
**Purpose.** A robustness check: Paper M's three out-of-sample tests (the January 2018 split both ways, the 1989–96 CCW hindcast from 1930, and the 2050s/2080s summer fall at the pair wells over the UKCP18 samples) repeated with Pastas's own coefficients, fitted afresh on each window, and set beside the fitted-floor model on the same wells. A Pastas median is material if it differs from the fitted floor's by more than `config.PASTAS_ROBUST_TOL` (0.02, in NSE or metres), and every ordering or sign the paper states is tested for reversal; the rule was fixed before the run. The verdict is read on the wells Pastas identifies on the fitting window (Script 48's rule). Scores skip every month Script 01 filled across a one-month gap (D-387). Until 2026-12-27 this was Script 50e's E20; Martin: "If a script needs a new number, we should not just bury it inside an existing script."

**Reads.** `01_wells_all.csv`, `01_observation_states.csv`, `01_climate.csv`, `03_master_data.csv`, `03_16_model_b_persistence.csv`, `03_15_per_well_window_sensitivity.csv`, `48_04_model_a_b_diagnostics.csv`, `39_01_hindcast_per_well.csv`, `39_10_three_forms_per_well.csv`, the CCW 1989–96 depths and code map, `50_08_projection_by_datum.csv`, `50b_report_numbers.csv`, `01_locations.csv`, `data/ukcp18/ukcp18_b8110_sample_factors.csv`. Needs `pastas`; runs after Scripts 39, 48 and 50b.

**Writes.** `outputs/48b_pastas_robustness/`: `50_64_pastas_split_per_well.csv`, `50_65_pastas_hindcast_per_well.csv`, `50_66_pastas_projection.csv`, `50_67_pastas_cw_fits.csv`, `50_68_pastas_verdicts.csv`, `48b_report_numbers.csv` (`pastasrob_*`).

#### Step 64 — 48c_estimator_synthetic (opt-in diagnostic, D-388)
**Purpose.** Which estimator returns the coefficients that made a record: least squares on the monthly changes (the fitted-floor model's fit, `fit_ssm`) or Pastas on the levels with its AR(1) noise model (Script 48's `fit_pastas`). Records are simulated from known fitted-floor coefficients — five β₃ values at `config.ESTSYN_BETA3_PCTLS` of the wells identified on the comparison window, with their median β₁, β₂ and implied floor — forced by the RAF Valley climate, with AR(1) model error whose SD and lag-one correlation are the identified wells' own comparison-window residuals, reading noise `ESTSYN_READ_SD_M` rounded to `ESTSYN_READ_ROUND_M`, at the lengths `ESTSYN_LENGTHS_MONTHS`, the comparison window and the full record, `ESTSYN_N_REPS` records per value (seed `ESTSYN_SEED`), each fitted both ways. The materiality rule was fixed in `config.py` before the run: an estimator is biased where its median recovered/true β₃ departs from 1 by more than `ESTSYN_BIAS_TOL`; the synthetic Pastas/least-squares ratio is set against the observed one (Script 48b) and "explains most" of the offset from `ESTSYN_EXPLAIN_MOST`, "part" from `ESTSYN_EXPLAIN_PART`. Registered first as SQ-08 (`notes/reference/QUESTION_REGISTER.md`); Martin, coordinator card Q7 (2026-12-28).

**Reads.** `03_15_per_well_window_sensitivity.csv`, `01_wells_clean.csv`, `01_climate.csv`, `48b_report_numbers.csv`. Needs `pastas`; runs after Script 48b.

**Writes.** `outputs/48c_estimator_synthetic/`: `48c_01_estimator_runs.csv`, `48c_02_estimator_summary.csv`, `48c_03_estimator_bias.png`, `48c_report_numbers.csv` (`estsyn_*`).

#### Step 65 — 39b_hindcast_2005_09 (opt-in diagnostic, SQ-10)
**Purpose.** A test of the model on the years before any fit: the fitted-floor model and the two fixed floors, on the comparison-window coefficients Script 39 uses for 1989–96, run from 1930 at equilibrium and scored over 2005-01..2009-12 against each modern well's own readings (filled months not scored, D-387; dry months scored as Script 39 scores a reading at the pipe base). Wells with at least `HC0509_MIN_MONTHS` read months and a defined fitted floor; open ground the headline, forest wells separate. The verdict compares the open-ground median bias with the modern 84-month spans' bias range (Script 39) and asks for a median NSE above `HC0509_NSE_MIN`, by a rule fixed in `config.HC0509_*` before the first run. It does not look for the cause of the 2005–09 high stand or the 2009 fall.

**Reads.** `01_climate.csv`, `01_locations.csv`, `01_wells_clean.csv`, `03_master_data.csv`, `03_16_model_b_persistence.csv`, `01b_report_numbers.csv`, `39_report_numbers.csv`, Script 01's dry-month intermediates (via `model_utils.dry_bounds`), the CCW 1989–96 files (through Script 39's loader). Imports Script 39; runs after it.

**Writes.** `outputs/39b_hindcast_2005_09/`: `39b_01_hindcast_per_well.csv`, `39b_02_hindcast_bias.png`, `39b_03_hindcast_bias_open.png`, `39b_04_hindcast_open.csv`, `39b_04_hindcast_open.png`, `39b_05_long_record.csv`, `39b_05_long_record.png`, `39b_report_numbers.csv` (`hc0509_*`).

#### Step 66 — 48d_split_early_wells (opt-in diagnostic, SQ-11)
**Purpose.** Whether the January 2018 split medians depend on the wells that started later: Script 48's per-well split-sample NSE (the TLM, the fixed floor at 3.7 m and at mean high water, the fitted floor; forward and reverse) summarised over the reference wells first read on or before `config.RECORD_FIT_START`, beside every reference well. Nothing is refitted, so only which wells are counted changes. The rule, fixed before the run (question register SQ-11): a drainage model's median moving by more than `config.SPLITEARLY_TOL`, a change in the models' order, or a TLM median that is not negative means the result depends on the later wells. The subset count must equal Script 48's `refnet_n_wells_first_by_fit_start`.

**Reads.** `48_04_model_a_b_diagnostics.csv`, `48_11_well_records.csv`, `48_report_numbers.csv`. Runs after Script 48.

**Writes.** `outputs/48d_split_early_wells/`: `48d_01_split_subset_medians.csv`, `48d_02_subset_wells.csv`, `48d_03_split_open_medians.csv` (1.1.0: the same comparison within open ground, group `open_dune`, early open wells against all open wells, same rule, its own verdict), `48d_report_numbers.csv` (`splitearly_*`, `splitearly_open_*`).

#### Step 67 — 39c_hindcast_extremes (opt-in diagnostic, SQ-12)
**Purpose.** The fitted floor, run freely from 1930, runs too high over the dry 1989–96 (Script 39) and too low over the wet 2005–09 (Script 39b). Taking the two periods together at the open-ground wells scored in either: (A) Script 50d's two-store Pastas form, with its single-store form beside it, fitted at each well on the comparison window (03_16 `fit_start`..`fit_end`) and run freely over both periods, against the fitted floor; a period's error is narrowed when the two-store median bias is smaller in size by `config.EXTREMES_NARROW_M`. (B) The fitted floor's annual error (calendar years, median open-ground well) against Valley rainfall's cumulative departure over 12, 24 and 36 months, the count of heavy-rain months (`EXTREMES_HEAVY_MONTH_QUANTILE`) and Hurrell's winter NAO; a candidate is supported at |r| >= `EXTREMES_R_MIN` with the same sign within each period. A weak test (about twelve years). The rule was fixed before the run (question register SQ-12). The fitted floor re-scored here must reproduce Scripts 39 and 39b, or the step stops. Evaporation, storms, surges and sea level are not repeated.

**Reads.** `01_climate.csv`, `01_locations.csv`, `01_wells_clean.csv`, `03_master_data.csv`, `03_16_model_b_persistence.csv`, `39_01_hindcast_per_well.csv`, `39_10_three_forms_per_well.csv`, `39_report_numbers.csv`, `39b_01_hindcast_per_well.csv`, `39b_report_numbers.csv`, the CCW 1989–96 files, and `data/nao/nao_hurrell_station_seasonal.txt` (private, `data/NAO_PROVENANCE.md`; the NAO candidate is skipped without it). Imports Scripts 39, 39b and 50d; runs after them.

**Writes.** `outputs/39c_hindcast_extremes/`: `39c_01_extremes_per_year.csv`, `39c_02_extremes_per_well.csv`, `39c_03_extremes_driver.png`, `39c_report_numbers.csv` (`extremes_*`).

#### Step 68 — 39d_hindcast_wet2000 (opt-in diagnostic, SQ-13)
**Purpose.** The fitted floor, run freely from 1930, is too low over 2005–09 (Script 39b) and its annual error shrinks every year to 2009 (Script 39c); Valley rainfall was high through 1998–2002 and exceptional in 2000, and no well was read 1997–2004. At each open-ground well an exponential store fed by the fitted floor's own forcing (beta_1 P - beta_2 PET) is added to the 1930 run as (g / beta_3)(S - mean S over the comparison window); its time scale takes each of `config.WET2000_TAU_YEARS`, fixed in advance, and one gain g for every well is set on 1989–96 alone (`WET2000_GAIN_STEP`, `WET2000_GAIN_MAX`). Scored on the 2005–09 median bias and the 2005→2009 change in the annual error, with the 1989–96 RMSE, Script 39's modern spans and the 2010–26 RMSE as guards (`WET2000_TOL_M`). The rule was fixed before the run (question register SQ-13). With no store the step must reproduce Scripts 39, 39b and 39c, or it stops. A weak test: no readings 1997–2004.

**Reads.** `01_climate.csv`, `01_locations.csv`, `01_wells_clean.csv`, `03_master_data.csv`, `03_16_model_b_persistence.csv`, `39_01_hindcast_per_well.csv`, `39_10_three_forms_per_well.csv`, `39_report_numbers.csv`, `39b_01_hindcast_per_well.csv`, `39b_report_numbers.csv`, `39c_report_numbers.csv`, the CCW 1989–96 files. Imports Scripts 39, 39b and 39c; runs after them.

**Writes.** `outputs/39d_hindcast_wet2000/`: `39d_01_wet2000_per_tau.csv`, `39d_02_wet2000_per_well.csv`, `39d_03_wet2000_per_year.csv`, `39d_04_wet2000.png`, `39d_report_numbers.csv` (`wet2000_*`).

#### Step 69 — 48e_balance_level (opt-in diagnostic, SQ-14 to SQ-17)
**Purpose.** At some open wells the water sometimes stands below the fitted floor, and there the drainage term returns water. Four tests at the 43 open wells (D-392): the January 2018 split with a one-way floor; whether the return can be, and is, evapotranspiration charged at full rate when the water is deep (PET fading with depth at Script 15's cluster L_E, and a pooled regression of the unexplained rise); whether the wells concerned lie in hollows or where Script 01b's water table converges; whether Llyn Rhos-Ddu feeds the lake-edge wells or serves as their base (C1 wells within `config.BALANCE_LAKE_MAX_DIST_M` of the gauge, so not CEH11); and whether a groundwater dome stretches from the lake into the warren. The rules (`config.BALANCE_*`) were fixed in the question register before each test was run.

**Reads.** `01_climate.csv`, `01_wells_clean.csv`, `01_wells_clean_maod.csv`, `01_well_elevations.csv`, `03_master_data.csv`, `15_05_ddp_per_well.csv`, `01b_water_table_mean.tif`, `01b_water_table_dry.tif`, the site DEM.

**Writes.** `outputs/48e_balance_level/`: `48e_01_balance_per_well.csv`, `48e_02_lake_wells.csv`, `48e_03_lake_transect.csv`, `48e_04_transect_wells.csv`, `48e_05_balance_level.png`, `48e_report_numbers.csv` (`balance_*`).

#### Step 70 — 48f_balance_shore (opt-in diagnostic, SQ-18)
**Purpose.** Whether the sea sets the balance level only near the shore. At the open wells (D-392): how far mean high water lies below each well's balance level (Script 48e) against the distance from the high-water line, and the forecast lost by a floor set at mean high water (Script 50b) against that depth with the distance held fixed. The p-values are on the effective number of wells (Script 26d's spatial tests). Beside it, one fixed depth at the median balance level against 3.7 m. The rule (`config.BALANCE_SHORE_*`) is SQ-18's.

**Reads.** `48e_01_balance_per_well.csv`, `50_41_elevation_datum_by_test.csv`, `50_07_split_by_datum.csv`, `01_well_elevations.csv`, `01_wells_clean_maod.csv`.

**Writes.** `outputs/48f_balance_shore/`: `48f_01_balance_shore_per_well.csv`, `48f_02_balance_shore.png`, `48f_report_numbers.csv` (`balance_shore_*`).

#### Step 71 — 48g_forest (opt-in diagnostic, SQ-19)
**Purpose.** The numbers of Paper M's forest section, at the ten main-forest wells (`config.WELLSET_MAIN_FOREST_10`, D-393) and the five coastal-forest wells: the January 2018 split by floor, whether each record identifies the drainage, how far the balance level moves between the comparison window and the full record, the reverse run's error by stand and year, and the four forest-linked wells of the 1989–96 hindcast. SQ-19 sets the level against four open wells before and after the 1993 felling and since. No fit is made.

**Reads.** `48_04_model_a_b_diagnostics.csv`, `50_07_split_by_datum.csv`, `50_48_split_series.csv`, `50_01_record_length_per_well.csv`, `03_master_data.csv`, `39_10_three_forms_per_well.csv`, `01_locations.csv`, `01_wells_all.csv`, `01_well_elevations.csv`, the CCW depths and code map, and the felling and restock geojsons in `data/`.

**Writes.** `outputs/48g_forest/`: `48g_01_forest_per_well.csv`, `48g_02_reverse_offsets.csv`, `48g_03_before_after_1993.csv`, `48g_04_forest.png`, `48g_report_numbers.csv` (`forest_*`).

#### Step 72 — 48h_moving_level (opt-in diagnostic, SQ-20)
**Purpose.** Whether the balance level moves with the rainfall less evapotranspiration of the years before. One sensitivity is shared by the 43 open wells, set on the 2018 split of 2010–26 and then tested on the 1989–96 and 2005–09 hindcasts, which it was not set on (`config.MOVING_*`). At a sensitivity of zero it reproduces Scripts 48, 39 and 39b.

**Reads.** `01_wells_clean.csv`, `01_climate.csv`, `48_04_model_a_b_diagnostics.csv`, `39_01_hindcast_per_well.csv`, `39_10_three_forms_per_well.csv`, `39b_01_hindcast_per_well.csv`, `50b_report_numbers.csv`, and the CCW depths and code map. Imports 39 and 39b.

**Writes.** `outputs/48h_moving_level/`: `48h_01_sensitivity_grid.csv`, `48h_02_past_periods_per_well.csv`, `48h_03_moving_level.png`, `48h_report_numbers.csv` (`moving_*`).

#### Step 73 — 48i_pastas_past_climates (opt-in diagnostic, SQ-22)
**Purpose.** Whether Pastas's own coefficients repeat what the balance-level model does on the two past periods Script 48b left out: the high levels of 2005–09 (Script 39b's readings and scoring) and Ranwell's readings of 1951–53 (Script 44's readings, pairings and scoring). Pastas is fitted on the comparison window with its noise model and simulated without it from December 1930. The other models' scores are read, not computed again.

**Reads.** `01_wells_all.csv`, `01_wells_clean.csv`, `01_climate.csv`, `03_16_model_b_persistence.csv`, `39b_01_hindcast_per_well.csv`, `39_report_numbers.csv`, `44_03_hindcast_series.csv`, `44_04_hindcast_metrics.csv`. Imports 39, 39b, 48 and 48b.

**Writes.** `outputs/48i_pastas_past_climates/`: `48i_01_2005_09_per_well.csv`, `48i_02_ranwell_per_pairing.csv`, `48i_report_numbers.csv` (`pastaspast_*`).

#### Step 74 — 48j_rain_gauges (opt-in diagnostic, SQ-24)
**Purpose.** How far the rain at the warren departs from RAF Valley's. Every daily gauge of MIDAS Open within 30 km with three years or more shared with Valley is compared with it, over all years and by period. Newborough Forest is the longest rain record on the warren: each other gauge is tried as a stand-in for it, and the balance-level model is run on its rain and on Valley's to give the difference in water level.

**Reads.** `data/midas_rain/gauges_monthly_v202607.csv` and `gauges_stations_v202607.csv` (made from the daily files by `tools/midas_monthly.py`), `01_climate.csv`, `01_rain_record.csv`, `03_master_data.csv`, `03_16_model_b_persistence.csv`. Imports 39.

**Writes.** `outputs/48j_rain_gauges/`: `48j_01_gauges.csv`, `48j_02_ratio_by_period.csv`, `48j_03_stand_ins.csv`, `48j_04_yearly.csv`, `48j_05_level_difference.csv`, `48j_06_rain_gauges.png`, `48j_report_numbers.csv` (`raingauge_*`).

#### Step 75 — 48k_rain_check (opt-in diagnostic, SQ-25)
**Purpose.** What the choice of rain record does to the main tests. The models run on the warren record (`src/utils/warren_rain.py`: Llanfaglan's months at Newborough's total, RAF Valley corrected elsewhere). This step copies the tables of `outputs/` to a working folder, replaces the rain, and runs the main tests again on RAF Valley's rain as published and on Cefni reservoir's (`paths.OUT_DIR` honours `NRG_OUT_DIR`). `outputs/` itself is not touched. About 15 minutes; `--reuse` rebuilds the comparison from the last run's working copies.

**Reads.** gauges_monthly_v202607.csv, 01_climate.csv, 01_rain_record.csv, 01_wells_clean.csv, and what Scripts 03, 39, 39b, 44 and 48 read.

**Writes.** `outputs/48k_rain_check/`: `48k_01_tests_by_rain.csv`, `48k_02_rain_series.csv`, `48k_03_error_by_year.csv`, `48k_04_2005_09_by_year.csv`, `48k_report_numbers.csv` (`raincheck_*`).

#### Step 76 — 26e_fall_origin (opt-in diagnostic, SQ-26)
**Purpose.** Whether the fall of the water table in 2009 started from one place just outside the forest, and whether the coastal erosion of 2008 explains it. Each well's fall is set against its distance from the shore, the forest edge, the lake, the ridge and a free centre, by the error at wells left out; the dates the wells fell are set against the same distances; and the retreat of 2006 to April 2009 is turned into the fall it could cause.

**Reads.** 26d_fall_2005_09_per_well.csv, 26d_fall_ridge_distances.csv, 26d_fall_2005_09_climate.csv, 26d_fall_2009_step_window.csv, 26d_fall_2009_step_order.csv, 40_10_storm_events.csv, 20_report_numbers.csv, 01_climate.csv, 01_wells_clean.csv, the digitized shorelines and the MIDAS weather data. Imports 40.

**Writes.** `outputs/26e_fall_origin/`: `26e_01_falls_per_well.csv`, `26e_02_place.csv`, `26e_03_order.csv`, `26e_04_shore_retreat.csv`, `26e_05_fall_origin.png`, `26e_report_numbers.csv` (`fall_origin_*`).

#### Step 77 — 48l_paper_floor (opt-in diagnostic, SQ-27)
**Purpose.** Paper M compares a level fitted to each well with a level fixed in advance, and fixes it at 3.0 m, just below the deepest level read. The rest of the project keeps 3.7 m as the fixed-floor model's reference depth. This step repeats every script whose fixed-floor results Paper M uses, in a working copy, with that one depth changed, and keeps the results under their own names.

**Reads.** every table of outputs/ that Scripts 03, 08, 39, 39b, 44, 48, 48b, 48d, 48e, 48f, 48g, 48k, 50a, 50b, 50c and 51 read, and their *_report_numbers.csv.

**Writes.** `outputs/48l_paper_floor/`: `48l_01_depths.csv`, `48l_report_numbers.csv` (`floor3_*`), and Paper M's tables and figures from the working copy, each under its own name with `48l_` in front.

#### Step 78 — 48m_dome_level (opt-in diagnostic, SQ-28 and SQ-29)
**Purpose.** The balance level reflects the shape of the groundwater dome, so it should stand lower in a run of dry years and higher in a run of wet ones. This step models the dome on a line from the lake to the shore, gives every well's level one shared share of the dome's movement, sets that share on 2010-26 and tests it on earlier periods. It also measures the dome's shape and height from the wells alone.

**Reads.** the levels, climate and locations of Script 01, and Scripts 39, 39b, 44, 48 and 48e's tables (39 per well and forms, 39b per well, 44_03, 44_04, 48_04, 48e_04).

**Writes.** `outputs/48m_dome_level/`: 48m_01_share_grid.csv, 48m_02_scores_per_well.csv, 48m_03_measured_dome_wells.csv, 48m_04_measured_dome_height.csv, 48m_06_projection_per_well.csv, 48m_09_shift_series.csv, 48m_report_numbers.csv (dome_*), `48m_05_measured_dome.png`, `48m_07_errors_and_projection.png` and `48m_08_dome_2080s.png`.

#### Step 79 — 48n_level_check (opt-in diagnostic, SQ-30 to SQ-33)
**Purpose.** Script 48m finds that the balance level moves, and that a model which holds it still is fitted about half a metre deeper. This step asks whether the method alone could give that: it makes artificial records with the level still and with it moving and fits them the same way. It also leaves two-year blocks out of the modern record and predicts them with the level still, moving, and moving but not rising above a ceiling (the slacks flood).

**Reads.** the levels and climate of Script 01 (through Script 48e's loader) and Script 48m's shift series, projection and shares (48m_09, 48m_06, 48m_report_numbers), and Scripts 39 and 39b's per-well tables and Script 44's series.

**Writes.** `outputs/48n_level_check/`: 48n_01_artificial_records.csv, 48n_03_years_left_out.csv, 48n_04_past_periods.csv, 48n_05_fresh_tests.csv, 48n_report_numbers.csv (levelcheck_*), and `48n_02_share_recovered.png`.

#### Step 80 — 48o_level_shape (opt-in diagnostic, SQ-34)
**Purpose.** Scripts 48m and 48n let the balance level move with a modelled groundwater dome, and stop rising at a ceiling. This step asks whether a slow store shared by every well does as well without the dome, and whether a spill at each well, as from a flooded slack, explains the ceiling. It also shows where the still level's error bends as the ground gets wetter or drier.

**Reads.** the levels and climate of Script 01 (through Script 48e's loader) and Script 48m's shift series (48m_09).

**Writes.** `outputs/48o_level_shape/`: 48o_01_scores_per_well.csv, 48o_03_error_against_wetness.csv, 48o_04_forms.csv, 48o_report_numbers.csv (levelshape_*), and `48o_02_error_against_wetness.png`.

#### Step 81 — 48p_test_period_weather (opt-in diagnostic)
**Purpose.** How the weather of each period the forecasts are fitted on or tested against compares with the whole record since 1930: rainfall, PET and their difference, for the year, the winter and the summer. Description only; no model is run.

**Reads.** 01_climate.csv.

**Writes.** `outputs/48p_test_period_weather/`: 48p_01_periods.csv, 48p_02_years.csv, 48p_report_numbers.csv (weather_*), and `48p_03_weather.png`.

#### Step 82 — 48q_ranwell_rain (opt-in diagnostic)
**Purpose.** What the choice of rain does to the 1951–53 test (SQ-36): Script 44's pairings, coefficients and scoring, with the rain of 1950–53 taken from Ranwell's own gauge, and with RAF Valley's months corrected calendar month by calendar month. A check added after the result was known; no verdict.

**Reads.** the climate, rain record, wells and locations of Script 01, 03_16, 43_01, 43_07, 44_04, 44_report_numbers.csv, data/ranwell_1951_53_water_levels.csv, data/ranwell_1950_53_parc_mawr_rain.csv.

**Writes.** `outputs/48q_ranwell_rain/`: 48q_01_scores_per_pairing.csv, 48q_02_gauges_by_year.csv, 48q_report_numbers.csv (ranwellrain_*).

#### Step 83 — 48r_transfer_distance (opt-in diagnostic)
**Purpose.** How far away a well's coefficients can be borrowed from (SQ-37): Script 50c's neighbour test with every open-dune well as a donor for every other, by distance, and with the borrowed balance level corrected by one reading taken at both wells in the same month. A description added after the result was known; no verdict.

**Reads.** the climate, wells and locations of Script 01 and the master table of Script 03 as Script 50c loads them, 50_50_neighbour_transfer.csv.

**Writes.** `outputs/48r_transfer_distance/`: 48r_01_pairs.csv, 48r_02_by_distance.csv, 48r_03_transfer_distance.png, 48r_04_nearest_donor.csv, 48r_report_numbers.csv (transferdist_*).

#### Step 84 — 48s_felled_block (opt-in diagnostic)
**Purpose.** The balance-level model at FE1 to FE4 and LIS1, first read between 2015 and 2017 in and beside the block felled in December 2017 and so outside the reference network (SQ-38): fitted on the comparison window, and on each half of it and run over the other, with WMC3, the main forest and the open dune run the same way. A description; no verdict.

**Reads.** the climate, wells and locations of Script 01 and the master table of Script 03 as Script 50c loads them, 03_16.

**Writes.** `outputs/48s_felled_block/`: 48s_01_per_well.csv, 48s_report_numbers.csv (felledblock_*).

#### Step 85 — 48t_forecast_2026 (opt-in diagnostic)
**Purpose.** Each well's coefficients on the comparison window, started from the February 2026 reading and run freely on the weather since, are scored on the readings of March to November 2026, beside each well's calendar-month mean and the same month of 2025. The marks, and the range of error an ordinary year brings, were fixed before the readings were opened (SQ-39).

**Reads.** the climate, rain record, wells and locations of Script 01, 03_16, data/RAF_Valley_Climate.csv, data/forecast_test_2026_weather.csv and data/forecast_test_2026_readings.csv.

**Writes.** `outputs/48t_forecast_2026/`: 48t_01_forecasts.csv, 48t_02_ordinary_years.csv, 48t_03_scores.csv, 48t_report_numbers.csv (forecast26_*).

#### Step 86 — 48u_learnt_models (opt-in diagnostic)
**Purpose.** Two models learnt from the data and driven by weather alone, a ridge regression on lagged rain and PET at each well and the average of the fitted-level run with extremely randomized trees, against the fitted-level model on every test of the paper, on the 2026 readings and, for the regression, on the 2050s and 2080s climates (SQ-40).

**Reads.** 01_climate, 01_wells_clean, 03_16, 39_02, 39b_04, 44_04 with Script 44's inputs, 50_08, 50_48, 48t_01 and the 2026 readings.

**Writes.** `outputs/48u_learnt_models/`: 48u_01_scores_per_well.csv, 48u_02_forecasts_2026.csv, 48u_03_summary.csv, 48u_04_projection_per_well.csv, 48u_report_numbers.csv (learnt_*) and `48u_05_forecast_2026.png`.

#### Step 87 — 48v_forest_level (opt-in diagnostic)
**Purpose.** The nine wells read in 1989-96 run from 1930 with the fitted level held still, moving with the dome (Script 48m) and sinking with it without rising above its recent average (Script 48n), to see whether a moving level removes the error that builds up under the forest (SQ-41).

**Reads.** the climate, wells and locations of Scripts 01 and 03 as Script 48e loads them, 39_01, 39_08, 48m_09, the report numbers of 48m and 48n, and the 1989-96 readings.

**Writes.** `outputs/48v_forest_level/`: 48v_01_per_well.csv, 48v_02_error_by_year.csv, 48v_report_numbers.csv (forestlevel_*) and `48v_03_error_by_year.png`.

#### Step 88 — 48w_weather_level (opt-in diagnostic)
**Purpose.** The fitted-level model at the 43 open-dune wells, run from 1930 on the recorded weather alone: the wettest five years between 1951 and 1996, the driest that follow, and the modelled fall between them (SQ-42).

**Reads.** the climate and wells of Scripts 01 and 03 as Script 48e loads them, and Script 48's per-well fits.

**Writes.** `outputs/48w_weather_level/`: 48w_01_years.csv, 48w_02_spells.csv, 48w_report_numbers.csv (weatherlevel_*) and `48w_03_weather_level.png`.

#### Step 89 — 48x_benchmark_scores (opt-in diagnostic)
**Purpose.** The two drainage models scored against a TLM made level from 1930 to February 2026 and against each well's usual level for the month, over 1989-96, 2005-09 and 2010-17 (SQ-43).

**Reads.** the climate and wells of Scripts 01 and 03 as Script 48e loads them, Scripts 48 and 08's per-well fits, 39_01 and the 1989-96 readings.

**Writes.** `outputs/48x_benchmark_scores/`: 48x_01_per_well.csv, 48x_02_summary.csv, 48x_report_numbers.csv (benchmark_*).

#### Step 90 — 31c_tree_order (opt-in diagnostic)
**Purpose.** How firm the first split of the cluster tree is: the tree redrawn on 12-month blocks of the record, and with each month and each well left out (SQ-44).

**Reads.** Script 01's reference wells through Script 02's clustering_frame(), and the published groups in 02_cluster_stats.

**Writes.** `outputs/31c_tree_order/`: 31c_01_top_split.csv, 31c_report_numbers.csv (treeorder_*).

#### Step 91 — 48y_spring_level (opt-in diagnostic)
**Purpose.** Whether 24 months of readings, through the fitted-level model, give a well's mean spring level (the handbook's MSL9) better than those months' own springs do (SQ-45).

**Reads.** 01_climate.csv, 01_wells_clean.csv, 01_locations.csv, 03_master_data.csv, 39_01 and the 1989-96 readings.

**Writes.** `outputs/48y_spring_level/`: 48y_01_per_well.csv, 48y_02_summary.csv, 48y_report_numbers.csv (spring_*) and `48y_03_spring_level.png`.

#### Step 92 — 48z_ceiling_ahead (opt-in diagnostic)
**Purpose.** How often the fitted level reaches its ceiling now and in the UKCP18 2050s and 2080s, and what raising the ceiling does to the projected summer fall (SQ-46).

**Reads.** the levels and climate of Script 01 (through Script 48e's loader), 48m_09, 48m_06 and the report numbers of Scripts 48m and 48n.

**Writes.** `outputs/48z_ceiling_ahead/`: 48z_01_ceiling_ahead.csv, 48z_report_numbers.csv (ceilahead_*) and `48z_02_ceiling_ahead.png`.

#### Step 93 — 57_level_past_periods (opt-in diagnostic)
**Purpose.** How far the fitted level would have to shift to explain each period's readings, 1989-96 to 2025, against records whose level is still, and what the 1989-96 shift would mean in the UKCP18 2080s (SQ-47).

**Reads.** the levels and climate of Script 01 (through Script 48e's loader), the 1989-96 readings (hindcast_utils.load_ccw), Scripts 39's and 39b's per-well tables and 48m_09.

**Writes.** `outputs/57_level_past_periods/`: 57_01_shift_by_period.csv, 57_02_shift_per_well.csv, 57_report_numbers.csv (levelperiod_*) and `57_03_shift_by_period.png`.

#### Step 94 — 58_lake_gauge (opt-in diagnostic)
**Purpose.** How each month's level at the wells within 750 m of Llyn Rhos-Ddu compares with the lake, and where the divide south of it lies in the wet, mean and dry states (SQ-48).

**Reads.** the heads (m OD) and well positions of Script 01, Script 01b's wet, mean and dry water-table maps and lake levels, and Script 48e's list of lake-edge wells.

**Writes.** `outputs/58_lake_gauge/`: 58_01_wells_against_lake.csv, 58_02_divide.csv, 58_04_months_below_lake.csv, 58_report_numbers.csv (lakegauge_*) and `58_03_wells_against_lake.png`.

### Phase 20 — Filling Gaps from Cluster-Mates (Script 51)

#### Step 95 — 51_cluster_gap_fill (opt-in diagnostic, D-275)
**Purpose.** Clustering says which wells move together; a straight-line regression over the months two wells were both read carries one well's measured record into the other's missing months. **Part 1:** the CCW wells read in 1989–96 that are now in the network are clustered on 1989–96 alone (Script 02's method) and compared with the modern clusters (adjusted Rand index against `GAPFILL_N_PERM` permutations; the share of same-cluster pairs kept together; durable by the rule fixed before the run), with Martin's own chart groups (`data/ccw_similarity_groups_martin.csv`) beside it and, outside the rule, the same wells clustered on their modern record as a control. **Part 2:** two windows of `GAPFILL_HOLDOUT_MONTHS` (from `GAPFILL_EARLY_START`, and ending at `REFERENCE_CUTOFF_DATE`) are hidden in turn and every well read through `GAPFILL_MIN_WINDOW_COVER` of a window is filled under five rules — nearest well with r ≥ `DONOR_MIN_R`, best-correlated, nearest cluster-mate, cluster median, and Model A as reference — with cluster membership recomputed without the hidden months and twins (`DONOR_TWIN_EXCLUDE_M`) excluded from the headline; the rule adopted is chosen by a rule fixed before the run (`GAPFILL_RULE_ORDER`). **Part 3:** every well's gaps filled gap by gap with the adopted rule: the tested product (donor read in `GAPFILL_MIN_WINDOW_COVER` of the gap) and the partial product (adds `GAPFILL_PRODUCT_PARTIAL_COVER` donors for gaps the tested rule leaves empty, never replacing a tested fill). Reconstructed levels feed no other step.

**Reads.** `01_wells_reference.csv`, `01_wells_extended.csv`, `01_climate.csv`, `06_pear_membership_audit_sitewide.csv`, `data/well_metadata.csv`, the CCW 1989–96 depths and code map, `data/ccw_similarity_groups_martin.csv`.

**Writes.** `51_01_ccw_cross_decade.csv`, `51_02_ccw_martin_groups.csv`, `51_03_gapfill_holdout.csv`, `51_04_gapfill_scores.csv`, `51_05_gapfill_reconstructed_monthly.csv`, `51_06_gapfill_pairs.csv`, `51_08_gapfill_reconstructed_monthly_partial.csv`, `51_09_gapfill_pairs_partial.csv`, `51_07_cluster_gap_fill.png`, `51_report_numbers.csv`.

### Phase 21 — Testing the Departures from the Climate Model (Scripts 53, 54)

#### Step 96 — 53_ccw_forest_drift (opt-in diagnostic, D-276)
**Purpose.** E14: did the water table near the forest fall relative to the climate model through the CCW epoch? The Script 39 hindcast is rebuilt on both coefficient bases (reproducing `39_02` on the headline basis), each admitted well's residual slope over `E14_SPAN` is set against its distance to today's forest edge, and a rule fixed before the run judges it: rank correlation by exact permutation at `E8E_P`, near (`E14_NEAR_M`) against far with a bootstrap interval, leave-one-out (`E14_LOO_MIN_PASS`), and the full-record basis. Verdict: not supported.

**Reads.** `03_master_data.csv`, `03_15_per_well_window_sensitivity.csv`, `01_climate.csv`, `39_02_hindcast_series.csv`, the CCW 1989–96 depths and code map, `data/well_metadata.csv`, `data/geo/forest_boundary.geojson`.

**Writes.** `53_01_per_well_slopes.csv`, `53_02_tests.csv`, `53_03_leave_one_out.csv`, `53_04_dating_profile.csv`, `53_05_forest_side_drift.png`, `53_report_numbers.csv`.

#### Step 97 — 54_dry_year_hysteresis (opt-in diagnostic, D-277)
**Purpose.** E15: does a dry year prime the warren, and is that the 2006–08 excess? Dry-to-wet sequences and control wet years are chosen from the climate alone (`E15_DRY_PCTL`, `E15_WET_PCTL`, `E15_LAG_YEARS`); the response is E13's free-running single store (reproducing `e13_excess_thornthwaite_full_C*`), measured over `E15_WINDOW_MONTHS` against every month in no window; a later sequence replicates if it shows `E15_SHARE` of the 2005 response at `E15_MIN_CLUSTERS` of `E15_CLUSTERS_JUDGED`. Verdict: not supported. Moves into Script 52 at the Script 50 split.

**Reads.** `01_climate.csv`, `01_wells_reference.csv`, `01_wells_extended.csv`, `03_master_data.csv`, `50_32_e13_pet_by_cluster.csv` (from 1.1.0; written by Script 50e since J-15).

**Writes.** `54_01_hydrological_years.csv`, `54_02_windows.csv`, `54_03_responses_by_cluster.csv`, `54_04_tests.csv`, `54_05_residual_monthly.csv`, `54_06_dry_year_hysteresis.png`, `54_report_numbers.csv`.

### Phase 22 — The Water-Balance Residual Analysis (Script 55)

#### Step 98 — 55_water_balance_drainage (opt-in diagnostic, D-303)
**Purpose.** A fourth reading of the loss split Paper M §7.1 leaves open. Rainfall less PET, with the storage change taken as the water table through Script 18's **fixed** per-well `Sy_median` (`WB_*` in `config.py`), so the remainder is drainage: `D = P_eff − PET − Sy·Δh`. That residual is regressed on the previous month's head as a line and as a threshold above `h₀`, the threshold adopted only at `ΔBIC < −WB_BIC_MARGIN` with `h₀` counted as a third parameter (D6), and `k = c/Sy` reported. The law refitted on `WB_WINTER_MONTHS` backs AET out of every month, giving AET/PET and the per-well drainage share of the annual loss — the §7.1 basis — across the Sy bracket of a winter joint fit that borrows no Sy at all (D11). Also a closure scan of the canopy interception fraction (`FOREST_INTERCEPTION` unchanged, D4), a split-sample forecast on Script 48's rule with Script 18's **windowed** Sy (D8), the CCW 1989–96 hindcast on Script 39's codes and censoring, and the dry-month law, selected on rainfall alone (D9). Not a forecaster: a diagnostic (D-303). Two-pass — it reads Scripts 18, 48 and 39.

**Reads.** `01_climate.csv`, `01_wells_reference.csv`, `18_wtf_01_well_sy_estimates.csv`, `18_wtf_06_well_sy_by_window.csv`, `17_wtf_01_sy_estimates.csv`, `48_04_model_a_b_diagnostics.csv`, `03_master_data.csv`, the CCW 1989–96 depths and code map.

**Writes.** `55_01_surplus_vs_dh.csv`, `55_02_drainage_law_per_well.csv`, `55_03_drainage_law_by_cluster.csv`, `55_04_water_balance.csv`, `55_05_winter_law_et.csv`, `55_06_et_monthly.csv`, `55_07_sensitivity.csv`, `55_08_interception_scan.csv`, `55_09_split_sample.csv`, `55_10_ccw_hindcast.csv`, `55_11_dry_month_law_per_well.csv`, `55_12_dry_month_law_by_cluster.csv`, `55_13_winter_sy_per_well.csv`, `55_14_winter_sy_by_cluster.csv`, `55_01_surplus_vs_dh.png`, `55_02_drainage_law.png`, `55_05_et_vs_pet.png`, `55_13_winter_sy_bracket.png`, `55_report_numbers.csv`.

## Tables and figures — where each exhibit's source lives

Two generated, gated ledgers answer "which output renders this table or figure?";
read them rather than a hand table here. Until 2026-09-24 this section carried
two hand-typed quick-reference tables; the figure table used a numbering the
report had left behind, covered 46 of 83 figures and pointed three rows at
files that do not exist — a hand table nothing lints.

- `notes/ledgers/FIGURE_LEDGER.md` — figure number → section → caption → source PNG,
  for every figure in the report, the papers and the supplements (generated by
  `tools/build_figure_ledger.py`; `--check` gates in `check_all`).
- `notes/ledgers/PROVENANCE_LEDGER.md` — every pipeline output and the tables and
  figures that render it, keyed by output file (`tools/build_provenance_ledger.py`;
  `table_provenance_lint` enforces that no table lacks a CSV).
- `tools/figure_map.csv` — the live figure map the ledger is built from.
- `docs/papers/paper_M/PIPELINE.md` — Paper M's reviewers' page (D-383): every field, figure and
  table of the paper traced to the step that makes it, and the route `run_analysis.py --paper M`
  runs, derived from provenance (generated by `tools/paper_route.py`; `--check` gates in
  `check_all`, `--verify` reports how many of the paper's fields a run reproduces).

---

## Conventions and constants — quick reference

All scripts import physical and statistical constants from `utils/config.py`. The single sources of truth are:

- `DRAINAGE_DATUM = 3.7 m` — displacement reference for β₃
- `HEADLINE_LAG = 0` — no rainfall lag (corrected bucketing convention)
- `FOREST_INTERCEPTION = 0.24` — Corsican pine canopy fraction (Freeman 2008)
- `BROADLEAF_INTERCEPTION = 0.15` — annual mean (Komatsu et al. 2011)
- `FOREST_CIDS = (4, 5)` — clusters carrying pine canopy under k=5
- `RAF_VALLEY_LAT_DEG = 53.25` — Thornthwaite day-length latitude
- `REFERENCE_CUTOFF_DATE = '2026-02-01'` — reference-network selection cutoff
- `CLUSTER_LABELS / CLUSTER_COLOURS / CLUSTER_MARKERS` — k=5 partition (C1 Lake Edge, C2 Dune, C3 Western Residual, C4 Main Forest, C5 Coastal Forest)
- `SD15b / SD15b_REC / SD16 / SD16_REC` — Curreli (2013) ecological thresholds
- `MSL_SPRING_MONTHS = (2, 3, 4)` / `MSL_HYDRO_YEAR_START_MONTH = 6` / `MSL_DEFAULT_WINDOW_YEARS = 5` — van Willegen (2025) 5-year MSL definition (values as in `config.py`; a value typed here is a copy nothing lints — read `config.py` before quoting)
- `MSL_MIN_MONTHS_PER_SPRING = 3` / `MSL_MIN_YEARS_IN_WINDOW = 5` — strictness rules (3-of-3 spring months, 5-of-5 annual MSLs)
- `MSL_TRAJECTORY_START_YEAR = 2014` — first window-end drawn entirely from the post-2010 network
- `VW_QUADRAT_WELLS` — the 17 piezometers van Willegen (2025) co-located with permanent vegetation quadrats (calibrated EbF reference subset)
- `RESIDUAL_DIAG_MIN_MONTHS = 140` — record-length floor for the residual-field diagnostics (Scripts 23, 24); ~11.7 years, though the binding minimum among eligible wells is 151 months, so it drops only ceh40, ceh41 and ceh42
- `RESIDUAL_DIAG_EXCLUDED_WELLS` — the six wells held out of Scripts 23 and 24: ceh3 (tidal boundary), ceh4 (coastal-erosion drift plus post-2017 clearfell pulse), ceh7 / ceh8 / ceh37 (record discontinuities carried over from Script 07), and `llynrhos`, the Llyn Rhos-Ddu lake gauge — a surface-water level record rather than one of the 88 classified dipwells, so it carries no water-balance residual in the SSM sense. Scripts 23 and 24 therefore run every well in `01_wells_clean.csv` that survives those exclusions and `RESIDUAL_DIAG_MIN_MONTHS` (the count is in their outputs, not here); Script 22 runs the full reference network without exclusions
- `RESIDUAL_DIAG_SW_BOOT_N = 10000` / `RESIDUAL_DIAG_SW_BOOT_SEED = 20260809` — resample count and fixed seed for the per-cluster summer-minus-winter contrast emitted by Script 24 in `24_05_diagnostic_summary.txt`
- `INTERVENTION_COLOUR_SCRAPE = '#7b3294'` / `INTERVENTION_COLOUR_CLEARFELL = '#e66101'` — print-safe colours for trajectory event markers
- `UKCP18_*_P_*` / `UKCP18_*_PET_*` — UKCP18 RCP8.5 Wales scenario multipliers

SSM keys used throughout the pipeline are the **long form**: `beta_1_recharge`, `beta_2_atmospheric_draw`, `beta_3_drainage`. These are the column names in `03_master_data.csv` and the keys returned by `model_utils.fit_ssm()`.
