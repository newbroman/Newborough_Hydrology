# Paper 1 — figure source files

*Figure provenance for Hollingham (2026), aquifer-characterisation framework.
Class ∈ {measured, modelled, illustrative}.*

This document is the durable traceability record. The paper's own "Source data" block
cites the underlying **data** files; this document additionally records the **rendered**
artefact that became each figure, which the paper's block does not carry. Manuscript
captions do not name their source file — Paper 1 does not follow the report's
`` (`file.png`) `` convention — so the mapping below is the authoritative record.

*Rendered paths are relative to `outputs/`. All files below verified present in the
committed tree.*

| Fig | Rendered file | Source data file(s) | Script | Topic | Class |
|---|---|---|---|---|---|
| 1 | `12_01_dem_site_overview.png` | `01_locations.csv` (+ DEM/KML in `data/geo/`) | 12 | Site topography, geology & monitoring network | measured |
| 2 | `00_01_climate_timeseries_short.png` | `01_climate.csv` | 00 | Climate forcing — P, PET, cumulative surplus | measured |
| 3 | `00_03_summer_warming_trend.png` | `00_climate_summary/00_03_summer_warming_stats.csv` | 00 | Post-2013 summer warming | measured |
| 4 | `02_01_dendrogram.png` + `02_02_validation_plots.png` | `02_clustering/02_07_cluster_membership_k4.csv`; `02_clustering/02_06_k_sweep_validation.csv` | 02 | Ward's dendrogram (links coloured by Ward's cut, consensus placements starred) + the measures of cluster number | modelled |
| 5 | `02_clustering/02_17_membership_margin_map.png` | `02_cluster_stats.csv` (+ `01_locations.csv`) | 02 | Cluster membership by consensus margin (D-348, D-352 boundary wells) | modelled |
| 6 | `02_03_cluster_hydrographs_wb.png` | `02_clustering/02_09_cluster_amplitude_summary.csv` | 02 | (a) levelled cumulative water balance; (b) cluster-mean hydrographs from the first reading, line at January 2010 | measured |
| 7 | `02_clustering/02_03b_cluster_spaghetti.png` | `01_wells_clean.csv`; `02_cluster_stats.csv` | 02 | Every reference well by group, boundary wells dashed | measured |
| 8 | `02_clustering/02_16_period_split_map.png` | `02_clustering/02_14_period_split.csv`; `02_clustering/02_15_period_split_by_cluster.csv` | 02 | The clusters on each half of the record (consensus placement, Script 02 1.27.0) | modelled |
| 9 | `16_water_bal_bar_ms.png` | `16_water_balance/16_water_bal_table.csv` | 16 | Water-balance decomposition by cluster | modelled |
| 10 | `18_wtf_spatial/18_wtf_03_sy_contour.png` | `18_wtf_spatial/18_wtf_01_well_sy_estimates.csv` | 18 | Interpolated Sₐ surface | modelled |
| 11 | `07_coeff_01_beta1_recharge.png` | `07_spatial_coefficients/07_coeff_maps_data.csv` | 07 | β₁ recharge-sensitivity surface | modelled |
| 12 | `07_coeff_02_beta2_atm_draw.png` | `07_spatial_coefficients/07_coeff_maps_data.csv` | 07 | β₂ atmospheric-draw surface | modelled |
| 13 | `07_coeff_03_beta3_drainage.png` | `07_spatial_coefficients/07_coeff_maps_data.csv` | 07 | β₃ drainage-rate surface | modelled |
| 14 | `18_wtf_spatial/18_wtf_06_mean_reversion_atlas.png` | `18_wtf_spatial/18_wtf_05_storage_drainage_index.csv` (`recip_beta3_months` via Script 18) | 18 | Mean-reversion time 1/β₃ under Model B, atlas style, C4 marked (2026-11-22) | modelled |
| 15 | `01b_01_water_table_flow.png` | `01b_report_numbers.csv`, `01b_water_table_{wet,mean,dry}.tif` (kriged from the dipwells) | 01b | Kriged water table + flow arrows sized by gradient (the Delaunay `20_head_surface_streams.png` retired 2026-09-27, D-205, T-89; swapped into the Paper 1 ODT in v1_61, T-90) | modelled |
| 16 | `20_residual_ssm.png` | `20_spatial_figures/20_residual_perwell.csv` | 20 | SSM water-balance residual at the wells | modelled |
| 17 | `26d_spring_summer_gap/26d_fall_2005_09_map.png` | `26d_spring_summer_gap/26d_fall_2005_09_per_well.csv` | 26d | Change in the mean spring level, 2010–2025 against 2006–2009 | measured |
| 18 | `26d_spring_summer_gap/26d_fall_2005_09_timeline.png` | `26d_spring_summer_gap/26d_fall_2005_09_by_year.csv` | 26d | The fall year by year, each well against its 2006–2009 mean | measured |
| 19 | `26d_spring_summer_gap/26d_fall_winter_shortfall_map.png` | `26d_spring_summer_gap/26d_fall_winter_peaks.csv` | 26d | The fall winter by winter (dry wells by their bound, hatched) | measured |
| 20 | `26d_spring_summer_gap/26d_fall_2009_step_map.png` | `26d_spring_summer_gap/26d_fall_2009_step_window.csv` | 26d | The month of a single fitted break, 2008–2010 | modelled |
| 21 | `55_water_balance_drainage/55_02_drainage_law.png` | `55_water_balance_drainage/55_02_drainage_law_per_well.csv`, `55_03_drainage_law_by_cluster.csv` | 55 | The residual drainage law: k above the threshold against h₀, and the share of wells where the threshold form wins (row corrected 2026-12-17, T-217: the register still named the 26d panels, which moved to Figure 23) | modelled |
| 22 | `55_water_balance_drainage/55_05_et_vs_pet.png` | `55_water_balance_drainage/55_05_winter_law_et.csv` | 55 | Evapotranspiration from the winter drainage law as a fraction of PET, summer against annual (row added 2026-12-17, T-217) | modelled |
| 23 | `26d_spring_summer_gap/26d_fall_2005_09_panels.png` | `26d_spring_summer_gap/26d_fall_2005_09_climate.csv` | 26d | The drop (spring 2012, dry wells by their bound), what remains, the excess over the rain (was row 21 until 2026-12-17, T-217) | measured |

## Reading the sources

**Figure 14 (Figure 15 before v1_124) — read `half_life_months`.** It plots the drainage decay half-life
t½ = ln(2)/β₃, which is specific-yield-independent. The source CSV also carries
`storage_drainage_index_months`, the storage–drainage index τ = Sy/β₃, which is a
diagnostic composite and *not* what the figure shows.

Since 2026-11-18 (J-19) the column is Model B's β₃, so the timescale is a mean-reversion time, not a
recession to a fixed floor: it is a property of the record and no datum conditions it. The image's own
title still reads "half-life" (T-218).

**Figure 8 — one panel of three.** Since D-343 (2026-11-25) Paper 1's Figure 8 is panel (c) of Script 51's
three-panel render; panels (a)–(b) are Paper M's Figure 4. Until Script 51 writes the panels separately, both papers
embed the whole render, and this row names it whole.

## Renders not used by Paper 1

- `20_drawdown_propagation_nohead.png` (forest reach), `25_05_fit_diagnostic.jpg`, `38_coast_inland_difference.jpg`,
  `20_coastal_erosion.png`, `09g_coastal_vs_climate_reach.png` — the coastal figures went to Paper C on 2026-11-23/24
  (J-29), and the forest reach (Paper 1's last figure, Figure 17) to Paper 2 on 2026-11-25 (D-343); the rows for
  them, numbered 17–20 here, had outlived the moves.

- `18_wtf_spatial/18_wtf_06_aquifer_diagnostic_synthesis.png` — the former Figure 15, removed from Paper 1 on
  2026-10-07 (D-199: the clusters no longer separate on ΔNSE).
- `03_10_well_datum_r2max_map.png`, `03_10_well_r2_gain_map.png` — the per-well datum sweep, Paper 1's
  Figure 11 until 2026-11-18 (J-19, T-110): the fixed floor is the tested alternative, not a result
  (D-334), and the sweep is Paper M's Section 7. report9 Figures 53a/b still carry the maps.
- `07_coeff_04_r2_quality.png` — one-step fit-quality surface, present in the tree but
  not a numbered Paper 1 figure.
- `20_slope_gradient.png` — Script 20, unused in Paper 1.
- `18_wtf_03_sy_contour.png`, `18_wtf_04_sy_contour_extended.png`,
  `18_wtf_05a_recip_beta3_map.png` — Script 18, unused in Paper 1.

Check the report and Paper 2 figure lists before treating any of these as orphans.

*Rows for Figures 2, 10 and 19 (then 18) corrected 2026-10-07 to the outputs the paper actually embeds (identified by picture content with tools/reembed_paper_figures.py); the earlier rows named the full-record climate figure, the datum histograms and a three-panel layout the paper does not carry.*

*Figure 15 (aquifer diagnostic synthesis) removed 2026-10-07 under D-199 (Martin: "Remove, renumber"); Figures 16–21 renumbered 15–20 in the manuscript, its Source data block, the SI and this table.*

*Figure 7 (Script 51, filling gaps from cluster-mates) was missing from this table on 2026-11-18 (J-19, T-110):
the manuscript has carried it since Script 51 landed, and every row from 7 on was therefore one number behind the
manuscript. `reembed_paper_figures.py` pairs embedded pictures against these rows IN ORDER, so the gap made it
replace the wrong picture: in the committed Paper1_v1_92 it had written `16_water_bal_bar_ms.png` over Figure 7
(measured here — v1_91 holds the right 2240x768 render). Row inserted and rows 7–20 renumbered 8–21.*

*Figure 11 (the per-well datum sweep) was dropped from the manuscript on 2026-11-18 (J-19, T-110) and
Figures 12–21 renumbered 11–20 here, in the paper, in its SI and in the Source data block. The half-life map
is Figure 14 and reads Model B's β₃; its own title still says 'half-life' (T-218).*

*2026-11-25 (D-343): the period-split map (Script 02, 02_16) inserted as Figure 7 after §4.3's period-split paragraph;
Figures 7–16 renumbered 8–17 (tools/renumber_plan_paper1_figure_2026-11-25.csv); the forest reach (Figure 17) cut
to Paper 2. Rows 17–20 removed.*

*Paper 1 v1_124 (2026-11-29; Martin: "Go ahead as it stands on review page v21"): the v1_118 draft written into the
ODT. Figures 1–21 are the draft's: new Figures 7 (spaghetti) and 17–21 (the 2005–2009 high stand and the 2009 fall,
Script 26d); the Pearson-affinity map, the CCW figure and the NSE-gain atlas left; Figures 12–17 became 11–16. Rows
above rewritten to match; the paragraph on Figure 8 as "one panel of three" no longer applies (the CCW comparison is
a table in Section 4.4).*
