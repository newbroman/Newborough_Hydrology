# Newborough Warren Groundwater Analysis Pipeline

Reproducible Python workflow supporting the manuscript:

> *Hydrogeological Dynamics, Behavioural Clustering and Management Intervention
> Analysis at Newborough Warren Coastal Sand Dune Aquifer, Wales* (Hollingham, 2026)

---

## Quick Start

```bash
bash tools/nrg_env.sh --system   # once per machine (sudo): git, rclone, LibreOffice, poppler
bash tools/nrg_env.sh            # the pipeline's environment: uv Python 3.12.3, requirements.txt,
                                 #   pandoc 3.1.3, the BLAS/SIMD pin; ends with env_audit's verdict
python3 run_analysis.py          # opens the interactive menu (re-executes itself under venv/)
```

The pipeline's machine is an **environment**, not a host (D-227): any machine that builds it with
`tools/nrg_env.sh` produces byte-identical outputs. A Claude cloud session sets up the whole tree
with `tools/cloud_setup.sh`. `MACHINE_SETUP.md` has the full account, and `MAINTAINER.md` is the
guide for anyone taking the project over.

---

## Documents

All documents are in [`docs/`](docs/) and linked from the
[GitHub Pages site](https://newbroman.github.io/Newborough_Hydrology/).

| Document | Path | Description |
|----------|------|-------------|
| **Full report** | `docs/report/report.pdf` | Main manuscript |
| **Supplementary material** | `docs/report/Supplementary_Material.pdf` | Additional tables and figures |
| **Methods Supplement** | `docs/report/Newborough_Methods_Supplement.pdf` | One chapter per pipeline script: inputs, method, outputs, caveats |
| **Academic summary** | `docs/academic_summaries/academic_summary.pdf` | Concise research summary for researchers |
| **Academic summary (CY)** | `docs/academic_summaries/crynodeb_academaidd.pdf` | Crynodeb academaidd Cymraeg |
| **Public summary (EN)** | `docs/public_summaries/Newborough_Warren_Public_Summary.pdf` | Plain-language overview |
| **Public summary (CY)** | `docs/public_summaries/Niwbwrch_Crynodeb_Cyhoeddus.pdf` | Crynodeb cyhoeddus Cymraeg |
| **Public summary (PL)** | `docs/public_summaries/Newborough_Warren_Podsumowanie.pdf` | Podsumowanie po polsku |
| **Glossary (EN)** | `docs/Glossaries/Dune_Hydrology_Glossary.pdf` | Dune hydrology terminology |
| **Glossary (CY)** | `docs/Glossaries/Geirfa_Hydroleg_Twyni.pdf` | Geirfa Cymraeg |
| **Glossary (PL)** | `docs/Glossaries/Slownik_Hydrologii_Wydm.pdf` | Słownik polski |
| **Web Tools User Manual** | `docs/web_tools/NRG_Web_Tools_User_Manual.pdf` | How to operate the Forecaster, Scenario Viewer and Scatter |
| **Web Tools Technical Note** | `docs/web_tools/NRG_Web_Tools_Technical_Note.pdf` | Model equations, data bundles and rendering |

---

## Running the Pipeline

`run_analysis.py` provides an interactive menu:

| Option | Description |
|--------|-------------|
| **1 — Run full pipeline** | Runs the default pass (<!--PL:default-->57<!--/PL:default--> of <!--PL:total-->105<!--/PL:total--> registered steps) in order from the beginning |
| **2 — Resume from step** | Skips completed steps; useful after a partial run |
| **3 — Run a single step** | Runs one script in isolation for debugging or re-running |
| **4 — Prepare scenario viewer** | Runs script 19 to build the self-contained HTML viewer |
| **5 — Run supplementary diagnostics** | Runs scripts 22–24 (residual lag, ridge recharge, seasonality) |
| **6 — Convert figures to greyscale** | Journal-ready B&W conversion (sub-options 6a quick / 6b full B&W re-run / 6h help) |
| **7 — Show step list** | Lists all <!--PL:total-->105<!--/PL:total--> registered steps with script names and availability status |

For non-interactive use (e.g. in a batch job):

```bash
python run_analysis.py --full          # run the default pass (<!--PL:default-->57<!--/PL:default--> steps)
python run_analysis.py --from 14       # resume from step 14
python run_analysis.py --viewer        # build scenario viewer only
python run_analysis.py --supplementary # run supplementary diagnostics (22–24) only
```

---

## Repository Layout

```text
Newborough_Hydrology/
├── data/                        Input CSV assets (not versioned)
│   └── geo/                     Geographic inputs (DEM + KML), resolved via paths.data_geo()
│       ├── newborough_dem.tif   LiDAR DEM (NRW) — hillshade base (scripts 04, 07, 08, 11b, 12, 13, 19, 20, 32, 33)
│       ├── streams.kml          DEM surface routing (GRASS r.watershed); drawn only beside the groundwater flow field (D-215; scripts 01b, 20)
│       ├── site_boundary.kml    Dissolved stream-cell boundary — study area mask for script 19
│       ├── Features.kml         Site features (dipwell transects, forest boundary, lake)
│       ├── broadleaf_restock.kml  Broadleaf restocking block boundary
│       └── clearfell.kml        Clearfell experiment boundary
├── outputs/                     Generated tables and figures (not versioned)
│   ├── 01_locations.csv                ┐
│   ├── 01_climate.csv                  │
│   ├── 01_wells_clean.csv              │
│   ├── 01_wells_clean_maod.csv         │  Intermediate files read by downstream
│   ├── 01_wells_reference.csv          │  scripts; live in outputs/ root
│   ├── 01_wells_extended.csv           │
│   ├── 01_well_elevations.csv          │
│   ├── 01_wells_provenance.csv         │
│   ├── 02_cluster_stats.csv            │
│   ├── 03_master_data.csv              │
│   ├── 03_regional_averages.csv        │
│   ├── 03_regional_averages_maod.csv   │  Cluster mean heads in maOD (feeds 21)
│   └── 03_cluster_peak_months.csv      ┘  Peak month per cluster (feeds 11, 11b)
│   ├── 11b_spatial_thresholds/
│   │   └── forecaster.html              ← interactive groundwater forecaster (built by 11b)
│   ├── 19_spatial_groundwater/
│   │   └── scenario_viewer.html        ← self-contained interactive viewer (standalone)
│   ├── outputs_bw/                      ← greyscale figure tree (Script 27, on demand; local only, not committed)
│   └── [other output directories]
├── src/                         Analysis scripts (<!--PL:total-->105<!--/PL:total--> steps; script 19 also builds the viewer)
│   ├── utils/
│   │   ├── config.py            Cluster colours, labels, DRAINAGE_DATUM, HEADLINE_LAG, FOREST_INTERCEPTION
│   │   ├── data_utils.py        Cleaning and normalisation helpers
│   │   ├── map_utils.py         DEM, KML, and basemap helpers
│   │   ├── model_utils.py       SSM fitting, simulation, and P_flood helpers (displacement formulation)
│   │   └── paths.py             All path constants — single source of truth
│   ├── forecaster_template.html Static HTML/JS shell for the interactive forecaster (injected by 11b)
│   ├── 19_spatial_groundwater.py
│   └── [other scripts]
├── docs/                        Reports, summaries and reference documents
│   ├── report/
│   │   ├── report.pdf                  Full manuscript
│   │   └── Supplementary_Material.pdf  Tables, figures not in main text
│   ├── academic_summaries/
│   │   └── academic_summary.pdf        Concise research summary
│   ├── public_summaries/
│   │   ├── Newborough_Warren_Public_Summary.pdf    English
│   │   ├── Niwbwrch_Crynodeb_Cyhoeddus.pdf        Cymraeg
│   │   └── Newborough_Warren_Podsumowanie.pdf      Polski
│   ├── Glossaries/
│   │   ├── Dune_Hydrology_Glossary.pdf             English
│   │   ├── Geirfa_Hydroleg_Twyni.pdf               Cymraeg
│   │   └── Slownik_Hydrologii_Wydm.pdf             Polski
│   └── web_tools/
│       ├── NRG_Web_Tools_User_Manual.pdf           How to use the web tools
│       ├── NRG_Web_Tools_Technical_Note.pdf         Model equations & data architecture
│       ├── NRG_Web_Tools_User_Manual.docx           (editable)
│       └── NRG_Web_Tools_Technical_Note.docx        (editable)
├── scenario_viewer.html         Lightweight linked viewer for GitHub Pages
├── seasonal_extremes_scatter.html  Interactive scatter plot
├── index.html                   GitHub Pages landing page
├── readme.md
├── requirements.txt
└── run_analysis.py              Interactive pipeline orchestrator
```

---

## Pipeline Phases

The pipeline comprises **<!--PL:total-->105<!--/PL:total--> registered steps across <!--PL:phases-->22<!--/PL:phases--> phases** (the committed
`outputs/pipeline_manifest.json` is the count; these numbers are stamped from it by
`tools/sync_index_counts.py`). Those steps are classified two independent ways: by
tier — <!--PL:analytical-->46<!--/PL:analytical--> analytical, <!--PL:display-->10<!--/PL:display--> display/utility
(Scripts <!--PL:display_scripts-->09f, 09g, 26c, 27, 43, 45, 46, 47, 47b and 47c<!--/PL:display_scripts-->) and <!--PL:diagnostic-->49<!--/PL:diagnostic--> diagnostic; and by execution — <!--PL:default-->57<!--/PL:default--> run in a
default pass, <!--PL:optin-->45<!--/PL:optin--> (Scripts <!--PL:optin_scripts-->24b, 26e, 31, 31b, 31c, 39b–39d, 48b–48z, 50a–50e, 51, 53, 54, 55, 56, 57 and 58<!--/PL:optin_scripts-->) only under `--with-supplementary`, and <!--PL:ondemand-->3<!--/PL:ondemand-->
(Scripts <!--PL:ondemand_scripts-->14b, 27 and 47<!--/PL:ondemand_scripts-->) only on demand.
The two breakdowns each account for the same <!--PL:total-->105<!--/PL:total--> steps and are not additive with
one another. Current values are written to `outputs/pipeline_manifest.json` on
every run — cite that file if it disagrees with this text. Validation
checkpoints run after Phases 1, 3, 9, and 10.

**Reference network:** <!--PL:wells_reference-->66<!--/PL:wells_reference--> wells (from a raw pool of ~80).
Eight wells are excluded from the reference partition: FE1–4 and LIS1
(clearfell non-stationarity), Llyn Rhos (lake surface), CEH3 and CEH22
(tidal-signal singleton outliers). All except Llyn Rhos remain in the
extended network; Llyn Rhos is excluded from both networks via the
EXTENDED_NETWORK_BLACKLIST (lake stage, not a water-table response).
The reference network is partitioned into k=5 clusters using
Ward's linkage on correlation distance: C1 Lake Edge, C2 Dune, C3 Western
Residual, C4 Main Forest, C5 Coastal Forest. Cluster definitions,
colours and labels are centralised in `src/utils/config.py`.


**Critical ordering constraints:**
- Script 17 (WTF Sy) must run before script 16 (water balance)
- Script 18 (WTF spatial) must run before script 19 (spatial groundwater)
- Script 11b runs after scripts 11 and 06
- Script 11c runs after script 11b (consumes its per-well m_P table)
- Script 14b runs after script 14 (consumes its annual summer-min series)
- Script 21 requires `03_regional_averages_maod.csv` from script 03; its summer-minimum companion output (`21_forestry_06_summer_scenario.csv`) additionally reads the cluster-centroid hydrographs (`03_regional_averages.csv`) and the Script 17 WTF Sy table for the flux→summer-minimum conversion shared with script 09b
- Script 25 (coastal-retreat) requires `14_summer_trend_stats.csv` from script 14 and `10a_02_ancova_full_coefficients.csv` from script 10a
- Script 25's coastal covariate `dist_coast_m` (per-well perpendicular distance to the eroding shoreline, held in `data/well_metadata.csv`) is regenerated from the committed coastline geometry (`data/geo/coastline_eroding_hwm.geojson`, the west-facing frontage only) and validated against the committed values in Script 01 (audit: `01_dist_coast_validation.csv`); the committed `dist_coast_m` stays canonical
- Scripts 28 and 29 require Script 25's coastal-gradient outputs (read `25_01_panel_fit_parameters.csv` and `25_02_per_well_summer_min_slopes.csv`)
- Option 4 (scenario viewer) runs script 19 standalone — it reads pipeline outputs directly. Script 14 should have run for seasonal extremes to be available

| Phase | Scripts | Steps | Purpose |
|-------|---------|-------|---------|
<!--PL:phase_table-->
| 1 | 01–04 | 1–5 | Core LCSC chain |
| 2 | 05–06 | 6–7 | Pearson membership audit and extended network integration |
| 3 | 07, 08, 09 suite, 10 suite, 11, 11b, 11c | 8–14 | Spatial coefficient mapping, model benchmarking, scraping (09a–e) and clearfell BACI (10a–n), forecasting and spatial threshold maps; 11c is the per-well P_flood achievability map for §5.9 / Conclusion 6 |
| 4 | 00, 14, 14b, 12, 13 | 15–19 | Climate summary, trajectory projections, bootstrap year-of-crossing (14b, supporting §7 Conclusion 13), GIS figures |
| 5 | 15 | 20 | Depth-dependent PET analysis |
| 6 | 17 | 21 | WTF cluster Sy estimation |
| 7 | 16 | 22 | Water balance decomposition |
| 8 | 18 | 23 | WTF spatial analysis and per-well Sy mapping |
| 9 | 19, 20 | 24–25 | Spatial groundwater analysis and publication figures |
| 10 | 21 | 26 | Forestry scenarios and management intervention figures |
| 11 | 25 (coastal-gradient) | 27 | Coastal-retreat gradient analysis |
| 12 | 22–24 | 28–30 | Supplementary diagnostics: residual lag structure, ridge recharge hypothesis test, residual seasonality |
| 13 | 26, 26b, 26c, 26d (van Willegen MSL) | 31–34 | Van Willegen et al. (2025) MSL analyses: 5-year observational aggregation with the equilibrium wetness index and Ellenberg-F cross-validation (26), UKCP18 climate projections as the sustained level response on the fitted-floor model, C4 withheld (26b, D-216), report-format MSL5 figures for §4.8.3 / §4.13.1 (26c), and the spring level against the summer minimum that follows it, from 2010 (26d, D-347) |
| 14 | 28, 29, 30 (cluster framework diagnostics) | 35–37 | C3 detrend check (28), within-C3 variance attribution (29), and the C4 drainage identifiability diagnostic (30, `30_c4_drainage_identifiability.py`; the constrained-β₃ triangulation it replaced is retired, D-001) — post-review additions supporting §5.1.1 / §4.2.2 of the main report |
| 15 | 32, 33, 35, 36, 37, 37b (observed differential change, envelope, and driver validation) | 38–43 | Secular differential water-table drift (32, report Fig 76); climate-swing amplification + drought-floor surface (33, report Figs 78 and 59); per-well climate-sensitivity coefficient (35); absolute climate-removed per-well secular trend (36, Figure 77); predicted-vs-observed driver validation (37); comparative driver footing across forest/scrape/coast on common currencies (37b) — all analytical-default |
| 16 | 24b, 31, 31b (opt-in), 34, 38, 39, 40, 41 (analytical-default) | 44–51 | Cluster-stratified residual climatology (24b), independent k=4 partition validation (31, D-348) and its separation-vs-recoverability companion (31b) — opt-in supplementary diagnostics; the MSL5 two-window sensitivity demonstration figure for §5.7.5 (34), the coast-to-inland MAM transect observational δ₀ diagnostic for §4.10.4 (38), the SSM hindcast against the 1989–96 CCW record (39), shoreline retreat from the digitised coastline epochs (40) and canopy-cover change from the dated aerial series (41) — analytical-default |
| 17 | 09f, 09g, 27, 43, 44 | 52–56 | Management-interventions-vs-coastal-retreat spatial-reach synthesis figure for §5.8 (09f, display/utility, two-pass — reads Scripts 20/25/09d/10a); mechanism grid + coastal reach for §5.8 (09g, display/utility — reads 09f/10m/10a); greyscale figure conversion utility (27, journal-ready B&W, on demand); Ranwell's 1959 water-table sites placed and basin-tested (43, display/utility) and his 1951–53 record set against the modern network and the SSM hindcast (44, analytical) |
| 18 | 45, 46, 47b, 47, 47c, 47d | 57–62 | The depth to the water table at its wettest and driest on LiDAR heights (47c, display), and whether it says which slack floors the satellite sees wet (47d, SQ-35, analytical); the Sentinel-2 wet-area model (D-178), all display tier: the two Band-8 slack-floor area curves against the median well level (45), its public feed `living/wet_area_model.json` (46), the century hindcast's numbers and paper figure without the film, inside every full run (47b, D-383), and the century hindcast film rendered on demand (47) — an illustration of the area–level relationship, not a flood map |
| 19 | 48, 50a–50e, 48b, 48c, 39b, 48d, 39c, 39d, 48e, 48f, 48g, 48h, 48i, 48j, 48k, 26e, 48l, 48m, 48n, 48o, 48p, 48q, 48r, 48s, 48t, 48u, 48v, 48w, 48x, 31c, 48y, 48z, 57, 58 (opt-in) | 63–100 | The Pastas cross-check of the per-well SSM (an implementation check: Pastas fits a free base as the fitted-floor model does) and the evidence of D-217 for the fitted-floor model against the fixed-floor model — split-sample skill, model-free memory, identification, loss partition, and the fixed-floor model at each well's depth to mean high water (48, analytical-default); and five opt-in diagnostics of what the record supports — what the record length decides (50a, D-222), which datum and drainage base (50b), transfer between wells (50c), two stores and non-climatic change (50d), and drier epochs and forcing (50e); then the Pastas robustness check (48b, D-387): Paper M's three out-of-sample tests repeated with Pastas's own coefficients; and the estimator synthetic test (48c, D-388): least squares on the monthly changes against Pastas on records simulated from known coefficients |
| 20 | 51 (opt-in) | 101 | Filling gaps in the record from cluster-mates (D-275): the CCW wells' 1989–96 grouping against the modern clusters, a hold-out test of five donor rules over an early and a late window (rule adopted by a rule fixed before the run), and every well's gaps filled by it — tested and partial products, flagged reconstructed and read by no other step |
| 21 | 53, 54, 56 (opt-in) | 102–104 | Testing the departures from the climate model: whether the water table near the forest fell through the CCW 1989–96 epoch (53, E14, D-276) and whether a dry year primes the warren, the 2006–08 excess as hysteresis (54, E15, D-277) — both by rules fixed before the run, both not supported; and forest against warren, the water years in which one group responded and the other did not (56, D-359) |
| 22 | 55 (opt-in) | 105 | The water-balance residual analysis (D-303): rainfall less PET with the storage change taken as the water table through Script 18's fixed per-well Sy, so the remainder is drainage; that residual regressed on head as a line and as a threshold; the winter law used to back AET out of every month and read the drainage share of the annual loss — the Paper M §7.1 basis — across the Sy bracket of a winter joint fit that borrows no Sy at all; with the canopy-interception closure scan (D-304), a split-sample forecast on windowed Sy, the CCW 1989–96 hindcast and the dry-month law. A diagnostic, not a forecaster |
<!--/PL:phase_table-->

Phases 1–11 produce the main analytical results documented in the report. Phase 12
(Scripts 22–24) runs supplementary residual diagnostics. Phase 13 runs the van
Willegen et al. (2025) MSL analyses — an observational 5-year aggregation with the equilibrium wetness index and vegetation cross-validation (Script 26,
step 31), the UKCP18 climate-projection companion (Script 26b, step 32), and the
report-format MSL5 figures cited in §4.8.3 and §4.13.1 (Script 26c, step 33; a
display-only companion that reads canonical outputs from Scripts 26, 26b and 19).
Phase 14 runs the cluster framework diagnostics: the C3 detrend check (Script 28, step 35) validating the
aquifer-architecture framing of §5.1 against the project's own data, and the
within-C3 variance attribution (Script 29, step 36) characterising the
hydrogeological structure within C3 against five spatial predictors, and the C4
drainage identifiability diagnostic (Script 30, step 37) testing whether C4's low
β₃ is a β₂/β₃ degeneracy artefact — it is not; the constrained-β₃ triangulation
this script replaced is retired (D-001) — where the unconstrained monthly
fit is degenerate. Phase 15 runs the observed-change figure suite: secular
differential water-table drift (Script 32, step 38, report Fig 76), climate-swing
amplification and drought-floor surface (Script 33, step 39, report Figs 78 and 59), the
per-well climate-sensitivity coefficient (Script 35, step 40), the absolute
climate-removed secular trend map (Script 36, step 41, Figure 77), the
predicted-vs-observed driver-change validation (Script 37, step 42), and the
comparative driver footing across forest/scrape/coast on common currencies
(Script 37b, step 43). All six run at analytical-default tier.
Phase 16 runs the MSL5 two-window sensitivity demonstration (Script 34, step 47,
§5.7.5), the coast-to-inland MAM transect observational δ₀ diagnostic (Script
38, step 48, §4.10.4), the SSM hindcast against the 1989–96 CCW record (Script
39, step 49, §5.7.8), shoreline retreat from the digitised coastline epochs
(Script 40, step 50) and canopy-cover change from the dated aerial series
(Script 41, step 51, §4.6.8) — all analytical-default —
alongside its remaining opt-in supplementary diagnostics: cluster-stratified
residual climatology (Script 24b, step 44), independent k=5 partition validation
(Script 31, step 45), and its separation-vs-recoverability companion (Script 31b,
step 46), which run only with `--with-supplementary`. Phase 17 runs the
management-interventions-vs-coastal-retreat spatial-reach synthesis figure
(Script 09f, step 52, §5.8; two-pass, reading Scripts 20/25/09d/10a with
documented first-pass fallbacks), the mechanism grid and
coastal-vs-climate reach schematic (Script 09g, step 53, §5.8 conceptual;
reads the 09f reach profile, 10m WMC3 BACI and 10a clearfell steps produced
earlier in the same pass) and then
the greyscale figure-conversion utility (Script 27, step 54, on demand) as a callable
post-processing step, retained in `run_analysis.py` but not treated as an analytical
phase, then Ranwell's 1959 sites placed and basin-tested (Script 43, step 55,
display) and his 1951–53 record set against the modern network and the SSM
hindcast (Script 44, step 56, §5.7.9). Phase 18 (Scripts 45–47, steps 57–62) is
the Sentinel-2 wet-area line and Phase 19 (Script 48, step 63) the Pastas
cross-check of the per-well SSM (§3.4), with the opt-in record-length experiment (Scripts 50a–50e, steps 64–68). Two further post-review diagnostics added in the same cascade slot into
earlier phases as successors to their data source: `11c_pflood_achievability.py`
(Phase 3, step 14, the per-well categorical priority map for §5.9 / Conclusion 4
reading Script 11b's per-well m_P table) and `14b_year_of_crossing.py` (Phase 4,
step 17, the bootstrap year-of-crossing diagnostic for §7 Conclusion 13 reading
Script 14's annual summer-min series). References to "Script 25" mean coastal-gradient;
"Script 26" means van Willegen MSL aggregation and the equilibrium wetness index; "Script 26b" means UKCP18 MSL
projection; "Script 26c" means MSL5 report-format figures; "Script 09f" means
management-vs-coastal spatial-reach synthesis; "Script 09g" means the
mechanism-diagram grid + coastal reach; "Script 27" means
greyscale post-processing; "Script 28" means C3 detrend check; "Script 29" means
within-C3 variance attribution; "Script 30" means the C4 drainage identifiability diagnostic;
"Script 36" means absolute climate-removed secular trend; "Script 37" means driver
validation; "Script 37b" means comparative driver footing; "Script 38" means
coast-to-inland MAM transect; "Script 11c" means P_flood achievability map;
"Script 14b" means bootstrap year-of-crossing.
Within the Script 10 clearfell BACI suite,
`10c_forest_zone_analysis.py` runs in order but its outputs are treated as
supplementary and `10m_wmc3_baci_dual.py` is a display figure (a WMC3-versus-
forest-control dual-panel intervention plot that reads the 10a clearfell
headline live); the other twelve sub-scripts (10a, 10b, 10d–10l and 10n) contribute to
the primary report results.

---

## Scenario Viewer

The interactive scenario viewer is built by running **option 4** from the menu (or `python run_analysis.py --viewer`). This runs script 19 which reads pipeline outputs directly and produces a single self-contained HTML file:

- `outputs/19_spatial_groundwater/scenario_viewer.html` — standalone self-contained file; opens directly in any browser with no server required

Scenario values are computed in JavaScript from each well's fitted coefficients: by default the sustained change in level on Model B, with Model A and the one-month change on a Response toggle — no precomputed difference maps are produced. The viewer has six presets (baseline, UKCP18 2050s, UKCP18 2080s, clearfell, broadleaf, thinning) with per-well visualisation.

Each scenario also reports the modelled **slack-floor wet area** — open water and wet floor in hectares, baseline, scenario and difference, with uncertainty bands — from the Sentinel-2 area model (D-178). The hectares are totals for the 306.97 ha open slack-floor mask (forest excluded); ground outside it is not assessed, and the curves are winter-fitted, so the spring-window figures are indicative, an illustration of the area–level relationship rather than a flood map.

**Colour convention:** red = drier / deeper than baseline; blue = wetter / shallower than baseline.

**Scenario definitions (JavaScript parameters in scenario_viewer.html):**

Scenario parameters are injected at viewer generation time. Since T-209 (D-333) the forestry presets take no β₂ multiplier. The clearfell is anchored on the observed control-differenced BACI step at the felled well (WMC3, Script 10a), and its preset is that step's flux sensitivity: a share f of the canopy interception returned as recharge, the share that reproduces the step (`clearfell_common.clearfell_return_fraction()`, about 20%), at C5 wells only, C4's drainage coefficient not being identified. Thinning returns at most half. No hardcoded values remain.

| Scenario | sP_w | sP_s | sPET_w | sPET_s | sI | sB2 | interception returned |
|----------|------|------|--------|--------|----|-----|-----|
| Baseline | 1.00 | 1.00 | 1.00 | 1.00 | 0.24 | 1.00 | none |
| UKCP18 2050s | 1.10 | 0.85 | 1.05 | 1.20 | 0.24 | 1.00 | none |
| UKCP18 2080s | 1.20 | 0.70 | 1.10 | 1.35 | 0.24 | 1.00 | none |
| Full clearfell | 1.00 | 1.00 | 1.00 | 1.00 | 0.24 | 1.00 | f, at C5 wells (loaded from Script 21) |
| Broadleaf conversion | 1.00 | 1.00 | 1.00 | 1.00 | 0.24 | 0.882 winter / 1.075 summer | none |
| Forest thinning | 1.00 | 1.00 | 1.00 | 1.00 | 0.24 | 1.00 | at most f/2, at C5 wells |

Only the clearfell and thinning presets return intercepted rain, and only at C5 (D-333). Lowering the interception slider gives the upper end of the broadleaf range; the clearfell note gives the open-dune end state as a bound.

The clearfell and thinning `sB2` multipliers are read dynamically from Script 10e's
`10e_01_coefficient_shifts.csv` — they are not fixed constants and update whenever
the BACI analysis is re-run. See `clearfell_common.load_clearfell_impact_b2_multiplier()` (Impact tier, net of the Climate controls).

Sign convention: **positive = water table rises (wetter)**; negative = deeper (drier).

---

## Data Dependencies for Script 19

Script 19 requires the following files in `data/geo/`:

| File | Purpose |
|------|---------|
| `site_boundary.kml` | Study area boundary mask — dissolved SAGA stream-cell polygons in WGS84. Used by `make_site_mask()` to clip interpolated surfaces to the dune system outline. Read via pure XML + pyproj + shapely (no fiona KML driver required). Falls back to a rectangular sea-boundary mask if absent. |
| `streams.kml` | DEM surface routing (GRASS r.watershed) — spills each closed slack over its saddle; it is not a guide to groundwater flow direction. Drawn only where a figure compares it directly with the groundwater flow field (Scripts 01b and 20, D-215). Separate from `site_boundary.kml`. |
| `newborough_dem.tif` | LiDAR DEM — used for greyscale hillshade base layer. |
| `Features.kml` | Site features overlay (transects, forest boundary, lake, clearfell area). |

**Wells excluded from spatial interpolation:**

| Well | Reason |
|------|--------|
| CEH3 | Excluded from reference network (tidal-signal contamination); also excluded from spatial interpolation due to unrepresentative head values. Appears in the forecaster as nearest-cluster-only (flagged, not dropped). |
| CEH22 | Excluded from reference network (tidal-signal contamination); retained in extended network only |

**Nearest-cluster-only wells in the forecaster:** Five wells (CEH3, CEH4,
CEH7, CEH8, CEH37) sit outside the SSM operational domain but appear in
the interactive forecaster (Script 11b output) with their best-matching
cluster's coefficients. The forecaster UI marks these with an asterisk and
an explanatory notice so users know the cluster label is a nearest-type
assignment, not core membership. See `NEAREST_CLUSTER_ONLY_WELLS` in
`11b_spatial_thresholds.py`.

Note: CEH22 may or may not also need excluding from Script 19's spatial
interpolation — that depends on whether Script 19 uses the reference
network or the full well set. Worth checking when Script 19 is next
reviewed. If it uses only reference wells, CEH22 is already absent.

These wells remain in all SSM fitting and clustering analyses — they are excluded only from the spatial interpolation figures in script 19.

---

## Reproducibility Notes

- Python 3.12.x required — a floor and a ceiling (`MACHINE_SETUP.md` §1).
- All file paths are defined in `src/utils/paths.py` — no hardcoded paths in any analysis script.
- KML support in script 19 uses pure XML + pyproj + shapely (no fiona KML driver required).
- Stream network skeletonisation (script 20) requires scikit-image.
- The `outputs/` directory should be excluded from version control.
- Script 18 accepts a `--supplementary` flag to generate diagnostic figures not cited in the main paper body. `run_analysis.py` passes this flag automatically.
- Script 21 accepts a `--preview` flag for 150 dpi quick preview output.
- Script 00 accepts `--profile {full,short,both}`; `run_analysis.py` invokes it with `--profile full` to produce the full 95-year record outputs including the summer warming trend figure (`00_03_summer_warming_trend.png`). The `short` variant restricts everything to the well-record overlap window (Apr 2005 – Feb 2026) and can be run manually if needed.

---

## Licensing and Attribution

Software under the MIT licence (`LICENSE`); data, figures and documents under CC BY 4.0
(`LICENSE-docs`), with third-party material keeping its own terms. Cite as Hollingham (2026),
Zenodo, doi:10.5281/zenodo.19567643, all versions; version 0.9.2.23 is doi:10.5281/zenodo.23096072 (`CITATION.cff`).

- **Groundwater Data:** © M. Hollingham (2026)
- **Topographic Data:** Contains NRW LiDAR information © Natural Resources Wales and Database Rights
- **Climate Data:** Contains public sector information licensed under the Open Government Licence v3.0
- **CCW 1989–96 dipwell readings:** Countryside Council for Wales; contains public sector information licensed under the Open Government Licence v3.0 (`data/CCW_1989_1996_PROVENANCE.md`)
- **UKCP18 projections:** © Crown copyright, Met Office; the per-sample factors in `data/ukcp18/` are derived from them under the Open Government Licence v3.0 (`data/ukcp18/README.md`; scripts in `tools/ukcp18/`)
