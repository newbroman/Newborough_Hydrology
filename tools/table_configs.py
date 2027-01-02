#!/usr/bin/env python3
"""
table_configs.py — which report table is built from which pipeline CSV, and how.

WHY THIS IS DATA AND NOT CODE

  Martin ruled on 2026-09-04 that report tables are GENERATED from the pipeline
  (spec: working/updates/NRG_spec_pipeline_number_ledger_2026-09-04.md, option
  B). A table renders a ROUNDED SUBSET of its source CSV, with its own column
  order, labels and precision, so "generate" needs a mapping per table. That
  mapping is the only thing that differs between tables; the engine
  (`tools/table_gen.py`) is the same for all of them. Scaling to the other
  tables in `tools/figure_table_sources.csv` therefore means adding an entry
  HERE, not touching the engine.

  `figure_table_sources.csv` declares one source per table. This file is where
  that declaration becomes precise enough to regenerate the table: report9
  Table 1.3, for instance, is declared against 03_03 but its ten data rows
  carry BOTH record bases, which only 03_14 holds (03_03 is the full-record
  subset of 03_14, value for value), and its well counts come from 03_02.

SCHEMA (one dict per table)

  id          "report9/Table21" — chapter and ODF table:name; printed only
  doc         a chapter number (report_edits/odt/reportN.odt, edited in place)
              OR a repo-relative glob for a VERSIONED document
              ("docs/report/Newborough_Methods_Supplement_v*.odt"): the newest
              file is read and a --write goes to the next version's filename
  table_name  the table:name attribute in content.xml (stable across edits; the
              typed "Table 1.3" number is a caption FIELD and is not used)
  caption     what the table is, for a reader of this file
  sources     {alias: repo-relative CSV path}; the first alias drives the rows
  rows        {"source": alias, "filter": {col: value}} — one table row per CSV
              row that survives the filter, in CSV order (the pipeline emits
              its tables in display order; sorting here would be a second
              opinion about that)
  header      the exact header-row cell texts. The engine REFUSES to touch a
              table whose header differs — it is the assertion that the table
              found by name is the table this entry describes.
  transpose   True — the CSV is one row per displayed COLUMN (a table of
              metrics across and statistics down). Each column spec becomes a
              table ROW with its `label` in the stub column, and each CSV row
              that survives the filter a table column, in CSV order; `header`
              is then the stub heading followed by one cell per CSV row.
  columns     one spec per displayed column, in display order:
      col       CSV column of the row source
      lookup    (alias, key_col, value_col) — take value_col from the row of
                `alias` whose key_col equals this row's key_col (a join); or
                {"source": alias, "key": key_col, "col": value_col,
                 "where": {col: value}} to pin the joined row further, with
                an optional "key_re": both keys are reduced to the pattern's
                first group before comparison, so a row can join its own
                variant in the same CSV ("C4 (Main Forest)" to
                "C4 (Main Forest) (corrected)" on ^(C\\d)) — matching, not
                maths
      fmt       "text" | "int" | "fixed" | "pvalue" | "stars" | "map" |
                "template" | "ci" | "val_p"
      dp        decimal places for fixed / pvalue / ci
      sign      True — fixed / ci render a leading "+" on positives
      map       {csv_value: template} for fmt "map"; the template is
                str.format-ed over the row's fields
      template  for fmt "template": str.format-ed over the row's fields, and a
                NUMERIC spec formats the field as a number — "{lo:+.3f}",
                "{d:,.0f} m", "{v:+.1f} ± {se:.1f}" — with the Unicode minus;
                a field that is not a number takes a string spec
                ("{Variant:.1}" is its first character)
      cols      [lo, hi] for fmt "ci" -> "[lo, hi]" at dp places (`scale`
                and `sign` apply as for fixed); [value, p] for fmt "val_p"
      params    {name: {"source": alias, "param": "key_C{Cluster}"}} — read one
                row of a report-numbers CSV (key "Parameter", value "Value" by
                default) whose key is the template filled from this row's raw
                fields, and add it to the row as `name` for a template
                (table_gen 1.12.0)
      label     transpose only — the stub-column text of the row this spec makes
      re        [pattern, replacement] applied to the text after formatting,
                or a list of such pairs applied in order
      rowspan   True — the cell is written once per run of equal values and
                the continuation rows carry covered cells (a vertical merge)
      when      {col: value | [values]} — render the cell only on rows whose
                col is (in) the value; otherwise the cell shows `else`
      unless    the complement of `when`
      else      what a row excluded by when / unless shows (default "—")
      scale     fixed / ci — multiply the value before rendering, for a
                column the table shows with the opposite sign to its CSV, or
                in millimetres where the CSV holds metres
  rows.filter   {col: value | [values]} — keep rows whose col is (in) the value
  rows.require  [cols] — keep rows where the named columns are non-empty (one
                block of a multi-block CSV)
  rows.exclude  [{col: value | [values]}, ...] — drop a row that matches EVERY
                condition of any one clause (a table that shows all but one
                (variant, control) pair of a long CSV)
  rows.order    {"col": c, "values": [...]} — rows sorted by that list, stable

  A cell LibreOffice has typed as a number carries an office:value attribute
  beside its text; the engine reads it with the cell and keeps it equal to the
  text it writes, so a config need not know which cells are typed.

  fixed, pvalue and int pass a NON-NUMERIC cell through unchanged: a source
  may carry "30 / 66", "—" or an already-rendered "<0.001", and the table
  shows exactly that. stars maps a p-value to *** / ** / * / ns at
  0.001 / 0.01 / 0.05.

  Numbers: "fixed" renders a float at `dp` places with the Unicode minus
  (U+2212) for negatives, which is what every table in the corpus uses;
  "pvalue" renders "<0.001" below that threshold and `dp` places otherwise.
  Rounding is a RENDERING decision (project rule): the CSV carries full
  precision and the precision here is what the table displays.

  NOTE ON PRECISION. The project rule says displayed outputs carry three
  decimal places. Table 1.3 has always shown LCSC and R² at two, and this
  entry reproduces the table AS PUBLISHED — the prototype's job is to prove
  that generation reproduces the hand-typed table exactly. Moving those two
  columns to 3 dp is an editorial call for Martin; it is a one-character
  change to `dp` here when he makes it.
"""
from __future__ import annotations

__version__ = "1.60.0"  # 2026-12-31 (changelog 2026-12-31j; D-400): "fitted-level model" in the headers. Was "1.59.0"  # 2026-12-30 (changelog 2026-12-30b; D-397): "balance-level model" in the headers of report9 Tables 1.10, 1.11 and 1.15. Was "1.58.0"  # 2026-12-29 (changelog 2026-12-28l, item G; Martin 2026-12-29 approving the 2005-09 hindcast passages): paperM/TableSources, the Dipwell network's Used-for cell names the 2005-09 hindcast (Section 4.7.1) beside the gap-fill test. Was "1.57.0"  # 2026-12-28 (changelog 2026-12-28j; Martin 2026-12-28: "because actually Runwell had more wells than just the 3 sites, and there's a danger that we'll confuse this. The tables are supposed to be saying what information is available from which source. So by including 11 wells in the Ranwell row, we're confusing things. Unless you want to put that in the used for section, the 11 wells."): paperM/TableSources' Used-for cell for Ranwell reads "The seasons hindcast, at {n} pairings with modern wells (Sections 3.6 and 4.4)", n from Script 44's report key ranwell_hindcast_n_pairings (a second source, rn44, read through params); the Wells cell stays "3 sites". No value moves. Was "1.56.0"  # 2026-12-28 (changelog 2026-12-28i; D-390 amended; Martin, rv22-04: "if the table font cant be shrunk more than 9pt and the table has to be split make sure the table headings are repeated and the caption"): sm/TableS41, sm/TableS71, sm/TableS72 and sm/TableS73 - each taller than the Supplementary Material's text block even at 9 pt - carry a first header row "Table S<n> (continued)" across every column (table_gen 1.17.0 header_rows), repeated by LibreOffice on each page the table continues on (Supplementary Material v1_109). No cell moves. Was "1.55.0"  # 2026-12-28 (changelog 2026-12-28g; D-389; the tidying of the external review of PaperM_JoH v1_19 that Martin asked be done and reported, item 4a, and Martin's Table 3 sub-table): paperM/Table1 (the paper's Table 3) splits "NSE > 0 (TLM / depth / MHW / fitted)" into four count columns under a two-row header (table_gen 1.17.0 header_rows); paperM/Table3 (the paper's Table 2) header template " (n = {n})" takes no-break spaces either side of "=", so the PDF no longer breaks "All wells (n = / 66)"; the ODT's four header cells carry the same (Paper M v1_164). No value moves. Was "1.54.0"  # 2026-12-28 (changelog 2026-12-28b; D-389; Martin's cards on the external review of PaperM_JoH v1_14): paperM/Table3 (the paper's Table 2) carries each set's n in its header (card 19; table_gen 1.16.0); new paperM/TableB1, the 14 orderings and signs of Section 4.7.4 (card 14), and paperM/TableC1, the 11 Ranwell pairings (card 13); paperM/TableSources' section numbers follow the new Section 3.4 (card 6). Was "1.53.0"  # 2026-12-27 (changelog 2026-12-27i; Martin 2026-12-27 "apply all as drafted", Gemini review of the Paper M JoH version, B1 and B4): paperM/TableSources - the CCW row is "The drier-period hindcast" (1989-96 is 84 months, not a decade); the MIDAS row is also used for the Penman-Monteith projections (Section 4.8, Figure 14); the UKCP18 row names the humidity and radiation Section 3.7's Penman-Monteith comparison uses. Labels only; no number moves. Was "1.52.0"  # 2026-12-26 (changelog 2026-12-26g; Martin, Paper M structure review card 10): paperM/TableSources names the LiDAR terrain model as the Acknowledgements do, "LiDAR terrain model (Natural Resources Wales and the Welsh Government)" (was "Welsh Government LiDAR terrain model"). Was "1.51.0"  # 2026-12-26 (changelog 2026-12-26d; Paper M v1_138, Martin Q8: "response time everywhere (including Table 3's recession time)"): paperM/Table3 row labels "Fitted floor: response time (months)" and "Fixed floor: response time (months)", was "recession time". Labels only; no cell moves. Was "1.50.0"  # 2026-12-22 (changelog 2026-12-22h; Paper M v1_126, Martin: "approve the six water-budget changes"): paperM/Table1 (the paper's Table 2) drops the water-budget column and its n+ entry. Was "1.49.0"  # 2026-12-22 (changelog 2026-12-22g; Paper M v1_125, Martin: "add the recession rows"): paperM/Table3 gains the fitted- and fixed-floor recession times (Script 48 1.38.0). Was "1.48.0"  # 2026-12-22 (changelog 2026-12-22f; Paper M v1_124, Martin: "Table 1 needs moving up in the text"): TableSources' LiDAR row says "the site map", not "Figure 1", because Table 1 now comes before the figures and would otherwise cite the site map ahead of Figure 1. Was "1.47.0"  # 2026-12-21 (changelog 2026-12-21k; Paper M v1_119): paperM/Table1 gains the water budget (median_WB_NSE after n, positive_WB_NSE last); paperM/TableSources points the floor at mean high water at Section 3.2 (the fixed floor, after the restructure). Was "1.46.0"  # 2026-12-21 (D-382; Martin card r7 "Update, and give it a CSV"): ms/Table49 (S.19 preset table) and ms/Table72 (S.18b.3.2 multipliers) from Script 19's 19_scenario_presets.csv; the interception column gives C4 and C3f. Was "1.45.0"  # 2026-12-21 (D-382; Martin 2026-12-21 approved the projection draft §7): paperM/TableSources UKCP18 row "UKCP18 probabilistic projections (Met Office Hadley Centre, 2018)", record "Seasonal changes in rainfall and temperature, RCP8.5". Was "1.44.0"  # 2026-12-16 (report N26b; card report-N21-N28-draft): report9/Table10 re-described as easting x time - header "Easting separation (m)" and "ψ (mm yr⁻¹ km⁻¹)", drift_scale at 0 dp, baci_coef and its SE scaled by 1.2e7 at 0 dp; caption string follows. Was "1.43.0"  # 2026-12-15 (D-374): report9/TableDepthPET prints "none" for L_E wherever Script 15's best 1/L_E is 0 (was C1 by name; after D-374 C2 also takes no attenuation). Was "1.42.0"  # 2026-12-11 (changelog 2026-12-11b, D-342 names in the report): report9/Table5 AET, Pᵢ + AET and drainage headers, report9/Table3 drainage-fraction header and report9/TableGapFill row label say "fitted-floor model" for "Model B", as report9 now prints them. Was "1.41.0"  # 2026-12-10 (Paper M v1_71): paperM/Table1 all three models (fixed floor at depth and MHW); paperM/Table3 transposed, the three models' coefficients; paperM/Table2 retired with Section 6. Was "1.40.0"  # 2026-12-06 (J-54, T-234, D-365): paper1/Table3 header "Pᵢ", "Pᵢ + AET" (was "I", "I + AET"), as Paper 1 v1_165 prints them. Was "1.39.0"  # 2026-12-05 (J-16, D-348; Martin 13:58 card review-2026-12-05-report-relabel "1. All as recommended"): report9 Table4/Table5 Cluster cell C3o/C3f for groups 3/5 and the Label regex takes C3o/C3f (was printing "C3 | C3o (Western Dune, open)"); TableClearfellAffinity best/next C3o/C3f; TableBenchmarkCluster/TableDepthPET C3o/C3f row labels. Was "1.38.0"  # 2026-12-04 (J-49, D-348): ms/Table71 Block labels C3o Western Dune, open and C3f Western Dune, forest (group ids 3 and 5), as MS v2_0_187 prints them. Was "1.37.0"  # 2026-12-04 (J-16 window 2): report9 caption numbers after the renumber (38-43 -> 39, 40, 41, 44, 45, 46; Tables C, D, E -> 1.38, 1.42, 1.43). Was "1.36.0"  # 2026-12-04 (J-16, §4.9 Q13): report9/TableHalfLifeByGroup (18_wtf_08). Was "1.35.0"  # 2026-12-04 (J-16, §4.8 Q10/Q11): report9/TableTrendsByGroup (Script 14 summer + winter trends), report9/TableIndexPrecision (26_index_precision_by_cluster, reference scope). Was "1.34.0"  # 2026-12-04 (J-16; Martin Q2 "yes" and "Leave the names as they are (Western Dune); add the C3 row"): report9/Table14 and Table15 Block labels C1 Lake Edge … C3f (Western Dune, forest), plus the combined C3 row Western_Dune_all; report9/Table17 Cluster cell C3o/C3f for groups 3/5. Was "1.33.0"  # Hollingham (2026) — 2026-12-04 (J-46, D-365 Note). report9/Table3 "AET = summer − winter".
# 1.32.0  # Hollingham (2026) — 2026-12-04 (J-46, D-365 Note). paper1/Table2 "Drain % / AET %", paper1/Table3 "AET", "I + AET".
# 1.31.0  # Hollingham (2026) — 2026-12-03 (J-43, D-365 Note: actual ET is AET). report9/Table5 headers AET, Pᵢ + AET.
# 1.30.0  # Hollingham (2026) — 2026-12-03 (J-43, D-365). report9/Table5 headers write interception as Pᵢ,
#   not a bare I, as the ODT now does (symbol register I_interception). paper1/Table3 is its owner's (doc:Paper1).
# 1.29.0    # Hollingham (2026) — 2026-12-03 (J-40, D-362: Paper M is cluster-free). paperM/Table1, Table2 and
#   Table3 no longer read a cluster: Table1 from 08_wellset_nse_medians.csv and Table3 (Paper M's Table 4) from
#   48_06_wellset_summary.csv, rows open dune / coastal forest / main forest / all wells (utils/well_sets.py);
#   Table2 is the network median and 10th-90th percentile of each reading, transposed. The centroid residual column
#   leaves Table3. Was "1.28.0"
# 1.28.0  # Hollingham (2026) — 2026-11-26 (D-347): C3 is "Western Dune" in every filter and
#   display label (the scripts' CLUSTER_LABELS, config 1.134.0). Tables regenerate with the new name.
# 1.27.0  # Hollingham (2026) — 2026-11-25 (D-343). paper1/Table7 added: the trend in the annual summer
#   minimum by cluster (Script 14's 14_summer_trend_stats.csv), Paper 1's new §4.11. paperM/Table1 and Table2 headers
#   say "fitted floor" for "Model B" (D-342 names; Paper M v1_57).
# 1.26.0  # Hollingham (2026) — 2026-11-24 (Paper 1 review). paper1/Table2: C4's residual prints —†
#   (zero by construction, its drainage taken by difference); paper1/Table9 retired with Paper 1's §4.11.
# 1.25.0  # Hollingham (2026) — 2026-11-24 (J-16). report9 §4.6's four tables: TableClearfellFourZone
#   (10k_01 + 10l_01), TableClearfellSeasonal (run_10's 10_16), TableClearfellRobustness (run_10's 10_17),
#   TableClearfellEraSplit (10a_13); and §4.5's three: TableScrapeSummerMinEras (09c report numbers),
#   TableScrapeSummerMinBACI (09c 1.10.0's 09c_09), TableScrapeScenarios (09d_01 + 09d_02). report9/Table9 (Table 19): the scraping p is Scraping_p_hac (Q4).
# 1.24.0  # Hollingham (2026) — 2026-11-24 (J-15, T-208). paperM/Table3's r50 source is 50a's report numbers.
# "1.23.0"  # Hollingham (2026) — 2026-11-23 (J-29, T-226). paper1_si/S12_3 retired: S12 moved to Paper C's SI (2026f),
#   whose Table S1 carries the panel-fit parameters as number fields.
# 1.22.0  # Hollingham (2026) — 2026-11-18 (J-19, T-110, D-334). paper1/Table7 (the per-cluster
#   drainage decay half-life) removed: a recession time at a fixed floor is not a finding, and Script 18's CSV had
#   moved to Model B's beta_3. paper1/Table4's header follows the ODT's S_a spelling (T-01 moved the document
#   and left this config, which is what table_gen was refusing on.)
# 1.21.0  # Hollingham (2026) — 2026-11-13 (D-332, J-9 phase 2b). Script 08 2.0.0 renamed 08_lcsc_04's columns:
#   Traditional_Model_A -> TLM, StateSpace_Model_B -> SSM_Model_B (now Model B; it held Model A), Delta_B_minus_A ->
#   Delta_SSM_minus_TLM. Rebound to the successors so the documents' numbers surface as drift for phase 3.
# 1.20.0  # Hollingham (2026) — 2026-10-28 (D-283, D-284). report9/Table5 ET, I + ET and drainage columns are Model B; report9/Table3 leads with Model B's drainage fraction; paperM/Table2 drainage share is Model B (Drainage_B_pct); paperM/Table3 retired (D-279 moved it out of Paper M).
# 1.19.0  # Hollingham (2026) — 2026-10-14 (D-262). paper1/Table3 gains "I + ET (mid)" and report9/Table5 "I + ET mid (mm/yr)", the
# canopy interception plus the evaporation after it (Script 16 1.10.0 ET_total_mid_mm_yr), so the forest's whole
# evaporative loss is on the table beside the dune's.
# 1.18.0  # Hollingham (2026) — 2026-10-12 (D-259). paperM/Table3: the drainage share under each
#   source of uncertainty (floor depth, wells, MHW datum, Model B).
# 1.17.0  # Hollingham (2026) — 2026-10-10. paperM/Table2 added: the worked example of the
#   procedure at Newborough (Martin 2026-10-10, T-k): Model A centroid coefficients, drainage share and
#   closure residual (16_water_bal_table.csv), Model B and observed mean-reversion times (48 report
#   numbers) and stable-record lengths (50 report numbers), via table_gen 1.12.0 "params". No Sy.
# 1.16.0  # Hollingham (2026) — 2026-10-08. D-244: paper1/Table5 removed (the benchmark moves to
#   Paper M); paperM/Table1 added (TLM / Model A / Model B per cluster, 08_cluster_nse_medians.csv). paper1/Table9 added 2026-10-07.
# 1.15.0  # Hollingham (2026) — 2026-10-04. D-240: report9/Table9, ms/Table31 and paper2/Table1 show the
#   clearfell step's autocorrelation-robust (Newey-West) CI, p and Sig (10a_01 / 10h_02 *_hac columns); headers say so.
# 1.14.0  # Hollingham (2026) — 2026-09-26. sm/TableS72: the Supplementary
#   Material's new Table S7.2 (van Willegen quadrat datum offsets, Script 26 Pass 7b) is generated
#   from 26_table_s7_2_vw_datum_offsets.csv (T-57, D-189).
# 1.13.0  # Hollingham (2026) — 2026-09-24. ms/Script29Headline: the Methods
#   Supplement Script 29 headline table becomes generated (29_headline_models.csv).
# 1.12.0  # Hollingham (2026) — 2026-09-24. sm/TableS71: the Supplementary
#   Material Table S7.1 (Script 26 per-well EWI/MSL5) becomes generated — 497 of its cells
#   were a pre-D-189 run (numbers proof, changelog 2026-09-24k).
# 1.11.0  # Hollingham (2026) — 2026-09-24. report10/Table1 becomes
#   report9/Table25 (TableFooting, four columns) — the driver-footing table moved into §4.12.1
#   under T-85, the results/discussion register pass.
# 1.10.0  2026-09-22. ms/Table66: the S.18 MSL5-vs-MIN5
#   cluster table regenerates from 26_msl5_vs_min5_per_cluster.csv (T-64).
# 1.9.0  # Hollingham (2026) — 2026-09-22. sm/TableS82: the Supplementary
#   Material's Table S8.2 becomes a generated table (25_08_spring_vs_summer_comparison.csv).
# 1.8.0  # Hollingham (2026) — 2026-09-21. Table 1.20 regenerates from
#   26_curreli_min_cluster_threshold_summary.csv (D-190): thresholds counted on the
#   rolling annual minimum, MSL5 a reference column, headline window filtered.
# 1.7.0  # Hollingham (2026) — 2026-09-04. Methods Supplement
#   batch 2: ms/Table5 and ms/Table45 (Script 17 Sy by cluster, Approaches A
#   and B, the forest rows joined to their interception-corrected variants
#   via lookup key_re), ms/Table46 (Approach C rapid-event Sy) and ms/Table31
#   (Script 10h synthetic-extension ANCOVA variants, via rows.exclude and a
#   scaled ci). Needs table_gen 1.7.0.
# v1.6.0  # Hollingham (2026) — 2026-09-04. report9 Table 1.19
#   (ODF Table20) from 10c_forest_zone_correlations.csv via fmt "val_p" +
#   rows.require. Table 1.20
#   (ODF Table18) from 25_03_cluster_partition.csv; the climate + far-field
#   column reads Script 25's committed climate_plus_far_field_mm_yr (D-126).
# v1.4.0  # Hollingham (2026) — 2026-09-04. Batch 6: report9
#   Tables 1.16, 1.17 and 1.18, now that Script 26 1.9.0 emits their sources
#   (CHANGELOG 2026-09-04o). Table 1.17 is the first `transpose` entry (its
#   CSV is one row per metric; the table shows metrics across) and its
#   "value [lo, hi]" cells are `template`s; Table 1.18 is the first table
#   whose cells LibreOffice typed as numbers. Tables 1.14 and 1.20 remain
#   unconfigured (no pipeline source for their cells).
#
# v1.3.0  # Hollingham (2026) — 2026-09-04. Batch 5: five more
#   report9 tables (1.1, 1.2, 1.4c, 1.10, 1.15) — the span-wrapped and
#   fragmented cells batch 2 set aside, now that table_gen 1.3.0 reads them.
#   Uses the new `when` / `unless` / `else` and `scale` column options. Tables
#   1.14, 1.16, 1.17, 1.18 and 1.20 remain unconfigured: their cells are
#   AGGREGATES (window-end counts, r / CI / RMSE, band counts, a column sum)
#   that no pipeline CSV carries, and a config never computes.
#
# v1.2.1  # 2026-09-04. ms/Table12 to 3 dp throughout (Martin's
#   ruling, matching report9 Table 1.3); ms/Table71 regenerated under D-127.
#
# v1.2.0  # Hollingham (2026) — 2026-09-04. Batch 3: the Methods
#   Supplement, reached through the versioned-document resolver (`doc` is a
#   glob; table_gen reads the newest file and writes the next). Four tables.
#
# v1.1.0  # Hollingham (2026) — 2026-09-04. Batch 2: ten more
#   report9 tables (1.4a, 1.4b, 1.5, 1.6, 1.7, 1.8, 1.9, 1.11, 1.12, 1.13),
#   each configured to reproduce the table AS PUBLISHED. A column marked
#   "PRECISION" sits below three decimal places on a fixed float and is a
#   question for Martin, not a change made here.
#
# v1.0.1  # 2026-09-04. Table 1.3 LCSC and R² to 3 dp (Martin's ruling).
# v1.0.0  # Hollingham (2026) — 2026-09-04. First table: report9
#   Table 1.3 (cluster mechanistic coefficients, two record bases), the
#   phase-4 prototype of the pipeline-first number ledger.

TABLES = [
    {
        "id": "report9/Table21",
        "doc": 9,
        "table_name": "Table21",
        "caption": "Table 1.5 — cluster-centroid SSM coefficients on the full "
                   "record and the 100-month comparison window",
        "sources": {
            "fit":   "outputs/03_state_space_model/03_14_centroid_window_sensitivity.csv",
            "wells": "outputs/03_state_space_model/03_02_cluster_summary_table.csv",
        },
        "rows": {"source": "fit"},
        "header": ["Cluster", "Basis", "n", "β₁", "β₂", "−β₃", "p(β₃)",
                   "LCSC (%)", "R²"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "text", "rowspan": True,
             "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},        # "C1 (Lake Edge)" -> "C1 Lake Edge"
            {"col": "basis", "fmt": "map",
             "map": {"full_record":       "full record ({n} mo)",
                     "comparison_window": "{window_months}-month window ({n} mo)"}},
            {"lookup": ("wells", "Cluster", "n_wells"), "fmt": "int"},
            {"col": "beta_1_recharge",         "fmt": "fixed",  "dp": 3},
            {"col": "beta_2_atmospheric_draw", "fmt": "fixed",  "dp": 3},
            {"col": "beta_3_drainage",         "fmt": "fixed",  "dp": 3},
            {"col": "pvalue_beta_3",           "fmt": "pvalue", "dp": 3},
            {"col": "LCSC_percent",            "fmt": "fixed",  "dp": 3},
            {"col": "R2",                      "fmt": "fixed",  "dp": 3},
        ],
    },
    # ── 2026-09-04 batch 2: report9 Tables 1.4a/b, 1.5–1.9, 1.11–1.13 ──────────
    {
        "id": "report9/Table23",
        "doc": 9,
        "table_name": "Table23",
        "caption": "Table 1.8 \u2014 within-cluster range of the per-well SSM coefficients (Script 07)",
        # Companion to Table 1.3: 1.3 gives the cluster CENTROID fit, this gives
        # the spread of the member wells the centroid summarises. Inserted
        # 2026-09-20 with odt_edit.insert_table, styled from Table19.
        "sources": {"rng": "outputs/07_spatial_coefficients/07_coeff_05_cluster_ranges.csv"},
        "rows": {"source": "rng"},
        "header": ["Cluster", "n wells", "\u03b2\u2081 range", "\u03b2\u2082 range",
                   "\u03b2\u2083 range"],
        "columns": [
            {"col": "Cluster", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            {"col": "n", "fmt": "int"},
            # template renders negatives with the Unicode minus, as the corpus does
            {"fmt": "template",
             "template": "{beta_1_recharge_min:.3f}\u2013{beta_1_recharge_max:.3f}"},
            {"fmt": "template",
             "template": "{beta_2_atmospheric_draw_min:.3f}\u2013{beta_2_atmospheric_draw_max:.3f}"},
            {"fmt": "template",
             "template": "{beta_3_drainage_min:.3f}\u2013{beta_3_drainage_max:.3f}"},
        ],
    },
    {
        "id": "report9/Table4",
        "doc": 9,
        "table_name": "Table4",
        "caption": "Table 1.9 — SSM water-balance partition per cluster, m/month",
        "sources": {"wb": "outputs/16_water_balance/16_water_bal_table.csv"},
        "rows": {"source": "wb"},
        "header": ["Cluster", "Label", "LCSC (%)", "Recharge (m/month)",
                   "Atm. Draw (m/month)", "Drainage (m/month)",
                   "Total Loss (m/month)", "Residual (m/month)"],
        "columns": [
            {"col": "Cluster", "fmt": "map", "map": {"1": "C1", "2": "C2", "3": "C3o", "4": "C4", "5": "C3f", "1.0": "C1", "2.0": "C2", "3.0": "C3o", "4.0": "C4", "5.0": "C3f"}},  # J-16 2026-12-05: C3o/C3f for groups 3/5 (D-348)
            {"col": "Label", "fmt": "text", "re": [r"^C\d[of]? \((.+)\)$", r"\1"]},
            # 2026-11-17 (D-334, T-213): Model B's decomposition at each centroid's implied base (Script 16 1.14.0);
            # Model A's columns stay in the CSV as the robustness record
            {"col": "LCSC_B_pct",         "fmt": "fixed", "dp": 1},   # PRECISION: 1 dp as published
            {"col": "Recharge_B_m_month", "fmt": "fixed", "dp": 3},
            {"col": "ET_draw_B_m_month",  "fmt": "fixed", "dp": 3},
            {"col": "Drainage_B_m_month", "fmt": "fixed", "dp": 3},
            {"col": "Total_loss_B_m_month", "fmt": "fixed", "dp": 3},
            {"col": "Residual_B_m_month", "fmt": "fixed", "dp": 3, "sign": True},
        ],
    },
    {
        "id": "report9/Table5",
        "doc": 9,
        "table_name": "Table5",
        "caption": "Table 1.11 — annual water-balance volumes per cluster, mm/yr",
        "sources": {"vol": "outputs/16_water_balance/16_water_bal_vol_table.csv"},
        "rows": {"source": "vol"},
        "header": ["Cluster", "Label", "P (mm/yr)", "Pᵢ (mm/yr)", "P_net (mm/yr)",
                   "AET, fitted-level model (mm/yr)", "Pᵢ + AET, fitted-level model (mm/yr)", "Drainage, fitted-level model (mm/yr)"],   # D-283; Pᵢ D-365; AET D-365 Note
        "columns": [
            {"col": "Cluster", "fmt": "map", "map": {"1": "C1", "2": "C2", "3": "C3o", "4": "C4", "5": "C3f", "1.0": "C1", "2.0": "C2", "3.0": "C3o", "4.0": "C4", "5.0": "C3f"}},  # J-16 2026-12-05: C3o/C3f for groups 3/5 (D-348)
            {"col": "Label", "fmt": "text", "re": [r"^C\d[of]? \((.+)\)$", r"\1"]},
            {"col": "P_mm_yr",       "fmt": "fixed", "dp": 0},   # PRECISION: 0 dp as published
            {"col": "I_mm_yr",       "fmt": "fixed", "dp": 0},
            {"col": "P_net_mm_yr",   "fmt": "fixed", "dp": 0},
            {"col": "ET_mid_mm_yr",  "fmt": "fixed", "dp": 0},
            {"col": "ET_total_mid_mm_yr", "fmt": "fixed", "dp": 0},   # D-262: I + ET
            {"col": "Drain_mid_mm_yr", "fmt": "fixed", "dp": 0},
        ],
    },
    {
        "id": "report9/Table7",
        "doc": 9,
        "table_name": "Table7",
        "caption": "Table 1.16 — TLM vs SSM benchmark summary (Script 08)",
        # 08_lcsc_04_table3_benchmark_summary.csv IS this table row for row;
        # the declared 08_lcsc_model_stats.csv is the per-well file it summarises.
        "sources": {"bm": "outputs/08_model_benchmarking/08_lcsc_04_table3_benchmark_summary.csv"},
        "rows": {"source": "bm"},
        "header": ["Metric", "TLM", "SSM", "Improvement Δ"],
        "columns": [
            {"col": "Metric",              "fmt": "text", "re": [r"R2$", "R²"]},
            {"col": "TLM", "fmt": "fixed", "dp": 3},
            {"col": "SSM_Model_B",  "fmt": "fixed", "dp": 3},
            {"col": "Delta_SSM_minus_TLM",     "fmt": "fixed", "dp": 4},
        ],
    },
    {
        "id": "report9/Table8",
        "doc": 9,
        "table_name": "Table8",
        "caption": "Table 1.19 — per-era β₃ at the scraping treatment and control wells",
        "sources": {"era": "outputs/09_scraping_intervention/09_scrape_04b_beta3_era_summary.csv"},
        "rows": {"source": "era",
                 "order": {"col": "Well",
                           "values": ["CEH36", "CEH18", "CEH21", "CEH4", "CEH22"]}},
        "header": ["Well", "Role", "Era", "β₃", "95% CI", "p-value", "Sig"],
        "columns": [
            {"col": "Well", "fmt": "text"},
            {"col": "Role", "fmt": "map",
             "map": {"Impact (scraped)": "Treatment", "Impact (boundary)": "Treatment",
                     "Impact (coastal)": "Treatment", "Control (paired)": "Control",
                     "Control (coastal)": "Control"}},
            {"col": "Era",     "fmt": "text"},
            {"col": "beta_3",  "fmt": "fixed", "dp": 3},
            {"col": "CI_95",   "fmt": "text", "re": ["-", "−"]},   # CSV carries the bracket string
            {"col": "p_value", "fmt": "pvalue", "dp": 3},
            {"col": "Sig",     "fmt": "text"},
        ],
    },
    {
        "id": "report9/Table9",
        "doc": 9,
        "table_name": "Table9",
        "caption": "Table 1.23 — ANCOVA-BACI clearfell and scraping steps by control and zone",
        "sources": {"anc": "outputs/10_clearfell_baci/10a_01_ancova_comparison_table.csv"},
        "rows": {"source": "anc",
                 "filter": {"Control": ["Forest", "Climate", "Combined"]}},  # FarField rows not shown
        # D-240: the clearfell CI, p and Sig are the autocorrelation-robust (Newey-West)
        # values. 2026-11-24 (J-16 §4.6 Q4, Martin): the scraping p is the robust one too, as the
        # text quotes it (Scraping_p_hac); until then it was on ordinary errors, labelled "(OLS)".
        "header": ["Control", "Zone", "Clearfell step (m)", "95% CI (m), robust", "p, robust", "Sig",
                   "Scraping step (m)", "Scraping p, robust", "R²", "n"],
        "columns": [
            {"col": "Control", "fmt": "text"},
            {"col": "Zone",    "fmt": "text"},
            {"col": "Clearfell_step_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"fmt": "ci", "cols": ["Clearfell_CI_lo_hac_m", "Clearfell_CI_hi_hac_m"], "dp": 3, "sign": True},
            {"col": "Clearfell_p_hac",   "fmt": "pvalue", "dp": 3},
            {"col": "Clearfell_sig_hac", "fmt": "text"},
            {"col": "Scraping_step_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "Scraping_p_hac",    "fmt": "pvalue", "dp": 3},
            {"col": "R2",            "fmt": "fixed", "dp": 3},
            {"col": "N",             "fmt": "int"},
        ],
    },
    {
        "id": "report9/Table10",
        "doc": 9,
        "table_name": "Table10",
        "caption": "Table 1.24 — Drift absorbed in each ANCOVA contrast (Script 25)",
        "sources": {"cor": "outputs/25_coastal_gradient/25_04_baci_corroboration.csv"},
        "rows": {"source": "cor"},
        # 2026-12-16 (report N26b; Martin, card report-N21-N28-draft "Approve all as drafted"; D-354): the drift
        # term is easting x time, so the third column is the easting separation (m) and psi is the drift rate per
        # km of separation: baci_coef (m of head per m of easting per month) x 1.2e7 = mm yr^-1 km^-1.
        "header": ["Control tier", "Impact zone", "Easting separation (m)",
                   "ψ (mm yr⁻¹ km⁻¹)", "SE", "p", "Absorbed drift (mm yr⁻¹)"],
        "columns": [
            {"col": "control_tier", "fmt": "map",
             "map": {"Forest": "Forest", "Climate": "Climate", "FarField": "Far-field"}},
            {"col": "impact_zone",  "fmt": "text"},
            {"col": "drift_scale",  "fmt": "fixed", "dp": 0, "sign": True},   # N26b: metres of easting
            {"col": "baci_coef",    "fmt": "fixed", "dp": 0, "sign": True, "scale": 1.2e7},
            {"col": "baci_coef_se", "fmt": "fixed", "dp": 0, "scale": 1.2e7},
            {"col": "baci_coef_p",  "fmt": "pvalue", "dp": 3},
            {"fmt": "template",
             "template": "{baci_absorbs_mm_yr:+.1f} ± {baci_absorbs_se_mm_yr:.1f}"},
        ],
    },
    {
        "id": "report9/Table11",
        "doc": 9,
        "table_name": "Table11",
        "caption": "Table 1.26 — summer-minimum shifts at the Impact and Edge wells vs the Forest control",
        "sources": {"sm": "outputs/10_clearfell_baci/10d_02_summer_minima_shifts.csv"},
        "rows": {"source": "sm",
                 "filter": {"Control": "Forest", "Tier": ["Impact", "Edge"]}},
        "header": ["Well", "Tier", "Control", "n pre", "n post", "Pre gap (m)",
                   "Post gap (m)", "Shift (mm)", "p", "Sig"],
        "columns": [
            {"col": "Well",    "fmt": "text"},
            {"col": "Tier",    "fmt": "text"},
            {"col": "Control", "fmt": "text"},
            {"col": "N_pre",   "fmt": "int"},
            {"col": "N_post",  "fmt": "int"},
            {"col": "Pre_mean_gap_m",  "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "Post_mean_gap_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "Shift_mm", "fmt": "fixed", "dp": 0, "sign": True},
            {"col": "p_value",  "fmt": "pvalue", "dp": 3},
            {"col": "Sig",      "fmt": "text"},
        ],
    },
    {
        "id": "report9/Table13",
        "doc": 9,
        "table_name": "Table13",
        "caption": "Table 1.29 — before/after-clearfell SSM coefficients for the BACI network",
        "sources": {"cs": "outputs/10_clearfell_baci/10e_01_coefficient_shifts.csv"},
        "rows": {"source": "cs",
                 "filter": {"Tier": ["Impact", "Edge", "Forest Ctrl",
                                     "Coastal Ctrl", "Climate Ctrl"]}},   # Far-field Ctrl not shown
        "header": ["Well", "Tier", "β₁ before", "β₁ after", "Δβ₁", "β₂ before",
                   "β₂ after", "Δβ₂", "β₃ before", "β₃ after", "Δβ₃"],
        "columns": [
            {"col": "Well", "fmt": "text"},
            {"col": "Tier", "fmt": "text"},
            {"col": "b1_before", "fmt": "fixed", "dp": 3},
            {"col": "b1_after",  "fmt": "fixed", "dp": 3},
            {"col": "db1",       "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "b2_before", "fmt": "fixed", "dp": 3},
            {"col": "b2_after",  "fmt": "fixed", "dp": 3},
            {"col": "db2",       "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "b3_before", "fmt": "fixed", "dp": 4},
            {"col": "b3_after",  "fmt": "fixed", "dp": 4},
            {"col": "db3",       "fmt": "fixed", "dp": 4, "sign": True},
        ],
    },
    {
        "id": "report9/Table14",
        "doc": 9,
        "table_name": "Table14",
        "caption": "Table 1.32 — winter transfer functions per block (Script 11)",
        "sources": {"tf": "outputs/11_forecasting_thresholds/11_forecast_winter_transfer_functions.csv"},
        "rows": {"source": "tf"},
        "header": ["Block", "Equation", "R²", "n", "p(P_winter)", "p(h_min)"],
        "columns": [
            {"col": "Block", "fmt": "map",
             "map": {"Lake_Edge": "C1 Lake Edge", "Eastern_Block": "C2 Dune",
                     "Western_Block": "C3o (Western Dune, open)", "Forest": "C4 Main Forest",
                     "Coastal_Forest": "C3f (Western Dune, forest)",
                     "Western_Dune_all": "C3 Western Dune (all)"}},
            {"fmt": "template",
             "template": "h_peak = {a_P_winter:.5f}·P_winter {a_h_min:+.3f}·h_min {intercept:+.3f}",
             "re": [r" ([+−])(\d)", r" \1 \2"]},          # "x −0.134·h" -> "x − 0.134·h"
            {"col": "R2", "fmt": "fixed", "dp": 2},        # PRECISION: 2 dp as published
            {"col": "n_hydrological_years", "fmt": "int"},
            {"col": "p_value_P_winter", "fmt": "pvalue", "dp": 3},
            {"col": "p_value_h_min",    "fmt": "pvalue", "dp": 3},
        ],
    },
    {
        "id": "report9/Table15",
        "doc": 9,
        "table_name": "Table15",
        "caption": "Table 1.33 — summer transfer functions per block (Script 11)",
        "sources": {"tf": "outputs/11_forecasting_thresholds/11_forecast_summer_transfer_functions.csv"},
        "rows": {"source": "tf"},
        "header": ["Block", "Equation", "R²", "p(P_summer)", "p(h_max)"],
        "columns": [
            {"col": "Block", "fmt": "map",
             "map": {"Lake_Edge": "C1 Lake Edge", "Eastern_Block": "C2 Dune",
                     "Western_Block": "C3o (Western Dune, open)", "Forest": "C4 Main Forest",
                     "Coastal_Forest": "C3f (Western Dune, forest)",
                     "Western_Dune_all": "C3 Western Dune (all)"}},
            {"fmt": "template",
             "template": "h_min = {a_P_summer:.5f}·P_summer {a_h_max_winter:+.3f}·h_max_winter {intercept:+.3f}",
             "re": [r" ([+−])(\d)", r" \1 \2"]},
            {"col": "R2", "fmt": "fixed", "dp": 3},
            {"col": "p_value_P_summer",     "fmt": "pvalue", "dp": 3},
            {"col": "p_value_h_max_winter", "fmt": "pvalue", "dp": 3},
        ],
    },
    # ── 2026-09-04 batch 3: Methods Supplement (versioned; resolved by glob) ──
    {
        "id": "ms/Table12",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table12",
        "caption": "Methods Supplement — cluster-centroid SSM coefficients (Script 03)",
        "sources": {"co": "outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv"},
        "rows": {"source": "co"},
        "header": ["Cluster", "n", "β₁", "β₂", "β₃", "R²", "LCSC"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "text"},
            {"col": "n", "fmt": "int"},
            {"col": "beta_1_recharge",         "fmt": "fixed", "dp": 3},   # 3 dp — Martin, 2026-09-04 (as report9 Table 1.3)
            {"col": "beta_2_atmospheric_draw", "fmt": "fixed", "dp": 3},
            {"col": "beta_3_drainage",         "fmt": "fixed", "dp": 3},
            {"col": "R2",                      "fmt": "fixed", "dp": 3},
            {"col": "LCSC_percent",            "fmt": "fixed", "dp": 3},
        ],
    },
    {
        "id": "ms/Table42",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table42",
        "caption": "Methods Supplement — depth-coupled PET benchmark per cluster (Script 15)",
        "sources": {"bm": "outputs/15_depth_dependent_pet/15_03_benchmark_table.csv",
                    "bp": "outputs/15_depth_dependent_pet/15_04_best_params.csv"},
        "rows": {"source": "bm"},
        "header": ["Cluster", "SSM NSE", "Depth-coupled NSE", "Δ NSE", "Best 1/L_E (m⁻¹)",
                   "Mean upstand (m)"],
        "columns": [
            {"col": "Label", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},
            {"col": "SSM_Iterative_NSE", "fmt": "fixed", "dp": 2},   # PRECISION: 2 dp as published
            {"col": "DDP_Iterative_NSE", "fmt": "fixed", "dp": 2},   # PRECISION
            {"col": "Delta_NSE",         "fmt": "fixed", "dp": 2, "sign": True},   # PRECISION
            {"col": "Best_inv_L_E_m-1", "fmt": "fixed", "dp": 2},   # PRECISION
            {"lookup": ("bp", "Cluster", "Mean_Upstand_m"), "fmt": "fixed", "dp": 2},   # PRECISION
        ],
    },
    {
        "id": "ms/Table71",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table71",
        "caption": "Methods Supplement — spring transfer functions per cluster (Script 11)",
        "sources": {"tf": "outputs/11_forecasting_thresholds/11_forecast_spring_transfer_functions.csv"},
        "rows": {"source": "tf"},
        "header": ["Cluster", "β(h_max, winter)", "β(P_win→spr)", "β(PET_win→spr)",
                   "Intercept (m)", "R²", "n"],
        "columns": [
            {"col": "Block", "fmt": "map",
             "map": {"Lake_Edge": "C1 Lake Edge", "Eastern_Block": "C2 Dune",
                     "Western_Block": "C3o Western Dune, open", "Forest": "C4 Main Forest",
                     "Coastal_Forest": "C3f Western Dune, forest"}},   # 1.38.0 (D-348, J-49)
            {"col": "alpha_W_h_max_winter", "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "a_P_win_to_spr",       "fmt": "fixed", "dp": 5, "sign": True},
            {"col": "a_PET_win_to_spr",     "fmt": "fixed", "dp": 5, "sign": True},
            {"col": "intercept",            "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "R2",                   "fmt": "fixed", "dp": 3},
            {"col": "n_hydrological_years", "fmt": "int"},
        ],
    },
    {
        "id": "ms/Table73",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table73",
        "caption": "Methods Supplement — UKCP18 MSL5 projections per cluster (Script 26b)",
        "sources": {"pj": "outputs/26b_van_willegen_msl_projections/26b_msl5_ukcp18_projection_summary.csv"},
        "rows": {"source": "pj", "filter": {"scenario": "2050s"}},   # one row per cluster; 2080s by lookup
        "header": ["Cluster", "β₁", "β₂", "ΔMSL5 2050s (m)", "ΔMSL5 2080s (m)"],
        "columns": [
            {"col": "cluster_label", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},
            {"col": "beta_1_recharge",         "fmt": "fixed", "dp": 2},   # PRECISION: 2 dp as published
            {"col": "beta_2_atmospheric_draw", "fmt": "fixed", "dp": 2},   # PRECISION
            {"col": "msl5_shift_mean_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"lookup": {"source": "pj", "key": "cluster_id", "col": "msl5_shift_mean_m",
                        "where": {"scenario": "2080s"}},
             "fmt": "fixed", "dp": 3, "sign": True},
        ],
    },
    # 1.46.0 (D-382; Martin card r7 "Update, and give it a CSV"): the two multiplier tables of the Methods
    # Supplement, from Script 19's SCENARIO_PARAMS as written (19_scenario_presets.csv, Script 19 2.43.0).
    {
        "id": "ms/Table49",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table49",
        "caption": "Methods Supplement S.19 — the scenario viewer's six presets (Script 19 SCENARIO_PARAMS)",
        "sources": {"ps": "outputs/19_spatial_groundwater/19_scenario_presets.csv"},
        "rows": {"source": "ps"},
        "header": ["Scenario", "P (winter, summer)", "PET (winter, summer)", "Interception (C4, C3f)",
                   "\u03b2\u2082 (winter, summer)"],
        "columns": [
            {"col": "label", "fmt": "text"},
            {"fmt": "template", "template": "{p_winter:.2f}, {p_summer:.2f}"},       # PRECISION: 2 dp as published
            {"fmt": "template", "template": "{pet_winter:.2f}, {pet_summer:.2f}"},
            {"fmt": "template", "template": "{interception_c4:.2f}, {interception_c3f:.2f}"},
            # broadleaf's phenology multipliers at 4 dp, as published; the others at 2 dp
            {"col": "scenario", "fmt": "map", "map": {"baseline": "{b2_winter:.2f}, {b2_summer:.2f}", "ukcp18_2050s": "{b2_winter:.2f}, {b2_summer:.2f}", "ukcp18_2080s": "{b2_winter:.2f}, {b2_summer:.2f}",
                "clearfell": "{b2_winter:.2f}, {b2_summer:.2f}", "thinning": "{b2_winter:.2f}, {b2_summer:.2f}", "broadleaf": "{b2_winter:.4f}, {b2_summer:.4f}"}},
        ],
    },
    {
        "id": "ms/Table72",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table72",
        "caption": "Methods Supplement S.18b.3.2 — the UKCP18 multipliers Tool B uses (D-382)",
        "sources": {"ps": "outputs/19_spatial_groundwater/19_scenario_presets.csv"},
        "rows": {"source": "ps", "filter": {"scenario": ["ukcp18_2050s", "ukcp18_2080s"]}},
        "header": ["Period", "Winter P \u00d7", "Summer P \u00d7", "Winter PET \u00d7", "Summer PET \u00d7"],
        "columns": [
            {"col": "scenario", "fmt": "map", "map": {"ukcp18_2050s": "2050s (2040\u20132069)",
                                                     "ukcp18_2080s": "2080s (2070\u20132099)"}},
            {"col": "p_winter",   "fmt": "fixed", "dp": 2},   # PRECISION: 2 dp as published
            {"col": "p_summer",   "fmt": "fixed", "dp": 2},
            {"col": "pet_winter", "fmt": "fixed", "dp": 2},
            {"col": "pet_summer", "fmt": "fixed", "dp": 2},
        ],
    },
    # ── 2026-09-04 batch 5: report9 Tables 1.1, 1.2, 1.4c, 1.10, 1.15 ─────────
    {
        "id": "report9/Table1",
        "doc": 9,
        "table_name": "Table1",
        "caption": "Table 1.1 — annual climate summary, RAF Valley (Script 00)",
        "sources": {"cl": "outputs/00_climate_summary/00_01_annual_climate_summary_short.csv"},
        "rows": {"source": "cl"},
        "header": ["Year", "Annual P mm", "Annual PET mm", "Months complete", "P PET ratio"],
        "columns": [
            {"col": "Year", "fmt": "text"},
            {"col": "Annual_P_mm",   "fmt": "fixed", "dp": 1},   # PRECISION: 1 dp as published (mm totals)
            {"col": "Annual_PET_mm", "fmt": "fixed", "dp": 1},   # PRECISION
            # the mean row's "12" means "complete years only"; the table leaves it blank
            {"col": "Months_complete", "fmt": "int",
             "unless": {"Year": "Long-term mean"}, "else": ""},
            # no ratio is shown for a partial year (the caption says so)
            {"col": "P_PET_ratio", "fmt": "fixed", "dp": 2,     # PRECISION: 2 dp as published
             "when": {"Months_complete": "12.0"}, "else": "—"},
        ],
    },
    {
        "id": "report9/Table2",
        "doc": 9,
        "table_name": "Table2",
        "caption": "Table 1.4 — per-well seasonal amplitude by cluster, pre- vs post-2018 (Script 02)",
        "sources": {"am": "outputs/02_clustering/02_09_cluster_amplitude_summary.csv"},
        "rows": {"source": "am"},
        "header": ["Cluster", "n", "Pre-2018 (m)", "Post-2018 (m)", "Δ pre→post (%)",
                   "Climate-normalized Δ (%)"],
        "columns": [
            {"col": "cluster_name", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},
            {"col": "n_wells", "fmt": "int"},
            {"col": "median_p90_p10_pre2018",  "fmt": "fixed", "dp": 2},   # PRECISION: 2 dp as published
            {"col": "median_p90_p10_post2018", "fmt": "fixed", "dp": 2},   # PRECISION
            # the CSV stores DAMPING (positive = amplitude reduced); the table
            # shows the change pre→post, so the sign flips (caption: negative =
            # damping, positive = amplification)
            {"col": "amplitude_damping_pct", "fmt": "fixed", "dp": 0, "sign": True,
             "scale": -1, "re": [r"$", "%"]},
            {"col": "amplitude_damping_pct_climnorm", "fmt": "fixed", "dp": 0, "sign": True,
             "scale": -1, "re": [r"$", "%"]},
        ],
    },
    {
        "id": "report9/Table3",
        "doc": 9,
        "table_name": "Table3",
        "caption": "Table 1.10 \u2014 seasonal-recession partition per cluster (Script 16)",
        "sources": {"rec": "outputs/16_water_balance/16_water_bal_rec_table.csv"},
        "rows": {"source": "rec"},
        # Cluster and Label are merged into one cell (as Table 1.4d does) to free
        # a column for ET without a structural change to the ODT. The table now
        # reads left to right as the estimator works: winter loss is drainage,
        # summer less winter is ET, and their ratio is the fraction.
        "header": ["Cluster", "Winter decline (mm/month)", "Summer decline (mm/month)",
                   "AET = summer \u2212 winter (mm/month)", "n months (winter/summer)",   # J-46 AET (D-365 Note)
                   "Drainage fraction (recession)", "Drainage fraction: the fitted-level model; depth-dependent model"],   # D-334
        "columns": [
            {"col": "Label", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            # declines are negative in the CSV; tabulated as positive magnitudes
            # because the column header already says "decline"
            {"col": "Winter_dh_mm_month", "fmt": "fixed", "dp": 1, "scale": -1},
            {"col": "Summer_dh_mm_month", "fmt": "fixed", "dp": 1, "scale": -1},
            {"col": "ET_mm_month", "fmt": "fixed", "dp": 1},
            {"fmt": "template", "template": "{N_winter:.0f} / {N_summer:.0f}"},
            {"col": "Rec_drain_frac", "fmt": "fixed", "dp": 2},
            # 2026-10-03 (T-101, Martin: the table carries the admissible datum range): the SSM fraction at
            # DRAINAGE_DATUM, with its value at the shallowest and deepest admissible datum (Script 16 1.8.0,
            # from Script 03's partition rows) in brackets
            # 2026-10-28 (D-283, D-284): Model B's fraction first, the one the split is quoted from, then Model A's with its datum range
            # 2026-11-17 (D-334, T-213): the three estimators of the partition range; Model A's fraction and its
            # datum range leave the table (they stay in the CSV as the robustness record)
            {"fmt": "template", "template": "{B_drain_frac:.2f}; {DDP_drain_frac:.2f}"},
        ],
    },
    {
        "id": "report9/Table6",
        "doc": 9,
        "table_name": "Table6",
        "caption": "Table 1.12 \u2014 WTF specific-yield estimates by cluster, three estimators (Script 17)",
        "sources": {"sy": "outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv"},
        "rows": {"source": "sy"},
        # Symmetric layout: each estimator carries its estimate and the number
        # of observations it rests on. Uncertainty is NOT tabulated here (the
        # event IQR and the rapid-event bootstrap CI were removed 2026-09-19):
        # if per-method errors are wanted they get a table per method. The
        # interception correction is carried by the row LABEL via the Cluster
        # regex below, not by a column.
        "header": ["Cluster", "Sy assumed", "WTF event-median", "n events",
                   "OLS-winter", "n months", "Rapid-event median", "n episodes"],
        "columns": [
            {"col": "Cluster", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)", r"\1 \2"]},   # "C4 (Main Forest) (corrected)" -> "C4 Main Forest (corrected)"
            {"col": "Sy_assumed",  "fmt": "fixed", "dp": 2},   # PRECISION: Fetter (2001) literature values, as published
            {"col": "Sy_event_median", "fmt": "fixed", "dp": 3},
            {"col": "Sy_event_n",  "fmt": "int"},
            # Approaches A and C are not fitted to the separately tabulated
            # interception-corrected rows, so both estimate and n show "\u2014"
            # there. (The rapid-event estimate is itself interception-corrected
            # on the C4/C5 uncorrected rows - see the caption.)
            {"col": "Sy_OLS_winter",   "fmt": "fixed", "dp": 3,
             "when": {"Corrected": "False"}, "else": "\u2014"},
            {"col": "Sy_OLS_n",        "fmt": "int",
             "when": {"Corrected": "False"}, "else": "\u2014"},
            {"col": "Sy_rapid_median", "fmt": "fixed", "dp": 3,
             "when": {"Corrected": "False"}, "else": "\u2014"},
            {"col": "Sy_rapid_n",      "fmt": "int",
             "when": {"Corrected": "False"}, "else": "\u2014"},
        ],
    },
    {
        "id": "report9/Table12",
        "doc": 9,
        "table_name": "Table12",
        "caption": "Table 1.27 — pooled mixed-effects clearfell step by tier vs the Forest control (Script 10d)",
        "sources": {"mm": "outputs/10_clearfell_baci/10d_03_mixed_model_results.csv"},
        "rows": {"source": "mm",
                 "filter": {"Control": "Forest",
                            "Tier": ["Impact", "Edge", "Forest Ctrl",
                                     "Coastal Ctrl", "Climate Ctrl"]}},   # Far-field Ctrl and the Climate-control block not shown
        "header": ["Control", "Tier", "Model", "Clearfell coef (m)", "SE", "p", "n obs"],
        "columns": [
            {"col": "Control", "fmt": "text"},
            {"col": "Tier",    "fmt": "text"},
            {"col": "Model", "fmt": "map",
             "map": {"OLS (single well)": "OLS (single well)",
                     "Mixed-effects (random intercept)": "Mixed-effects"}},
            {"col": "Clearfell_coef_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "Clearfell_SE_m",   "fmt": "fixed", "dp": 3},
            {"col": "Clearfell_p",      "fmt": "pvalue", "dp": 3},
            {"col": "N",                "fmt": "int"},
        ],
    },
    {
        "id": "report9/Table17",
        "doc": 9,
        "table_name": "Table17",
        "caption": "Table 1.37 — cluster-specific P_flood linear forms and recharge-horizon Σ P_clim (Script 11)",
        "sources": {"pf": "outputs/11_forecasting_thresholds/11_forecast_pflood_summary.csv"},
        "rows": {"source": "pf"},
        "header": ["Cluster", "Label", "Horizon", "P_flood equation (mm)", "Σ P_clim (mm)"],
        "columns": [
            # 2026-12-04 (J-16, Q2): the Cluster cell shows the group's short name (C3o, C3f), not the group id
            {"col": "Cluster", "fmt": "map", "map": {"C1": "C1", "C2": "C2", "C3": "C3o", "C4": "C4", "C5": "C3f"}},
            {"col": "Label", "fmt": "text", "re": [r"^C\d \((.+)\)$", r"\1"]},
            # the horizon label is built from peak_month and horizon_n_months,
            # not the CSV's `horizon` string, which renders January as "M1"
            {"col": "peak_month", "fmt": "map",
             "map": {"1": "Oct–Jan ({horizon_n_months} mo)",
                     "2": "Oct–Feb ({horizon_n_months} mo)"}},
            {"fmt": "template", "template": "{slope_A:.2f}·d_w + {intercept_B:.2f}"},   # PRECISION: 2 dp; d_w per symbol register (2026-09-19)
            {"col": "P_clim_mm", "fmt": "fixed", "dp": 0},   # PRECISION: 0 dp as published (mm)
        ],
    },
    # ── 2026-09-22: Methods Supplement S.18 MSL5 vs five-year mean annual minimum (T-64) ──
    {
        "id": "ms/Table66",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table66",
        "caption": "Methods Supplement — MSL5 against the five-year mean annual minimum per cluster at the latest common window-end (Script 26 Pass 3d)",
        "sources": {"m": "outputs/26_van_willegen_msl/26_msl5_vs_min5_per_cluster.csv"},
        "rows": {"source": "m"},
        "header": ["Cluster", "n", "MSL5 (m)", "5-yr mean annual minimum (m)", "MIN5 − MSL5 (m)"],
        "columns": [
            {"col": "cluster_label", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},
            {"col": "n_wells", "fmt": "int"},
            {"col": "MSL5_m_bg_mean", "fmt": "fixed", "dp": 2},
            {"col": "MIN5_m_bg_mean", "fmt": "fixed", "dp": 2},
            {"col": "MIN5_minus_MSL5_m", "fmt": "fixed", "dp": 2},
        ],
    },
    # ── 2026-09-24: Methods Supplement S.? Script 29 headline table ───────────
    # Typed from the 2026-05-29 memo and never refreshed; Script 29 1.10.0 writes
    # the table as 29_headline_models.csv (numbers proof 24l).
    {
        "id": "ms/Script29Headline",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table78",
        "caption": "Script 29 headline — full five-predictor model per behavioural metric (29_headline_models.csv)",
        "sources": {"h": "outputs/29_within_c3_variance/29_headline_models.csv"},
        "rows": {"source": "h",
                 "filter": {"metric": ["beta_1_recharge", "beta_3_drainage", "recession_time_months",
                                       "beta_2_atmospheric_draw", "slope_m_yr", "seasonal_amplitude_m"]},
                 "order": {"col": "metric",
                           "values": ["beta_1_recharge", "beta_3_drainage", "recession_time_months",
                                      "beta_2_atmospheric_draw", "slope_m_yr", "seasonal_amplitude_m"]}},
        "header": ["Behavioural metric", "R² (all predictors)", "Adjusted R²", "Strongest unique predictor (ΔR²)"],
        "columns": [
            {"col": "metric", "fmt": "map", "map": {
                "beta_1_recharge": "β₁ recharge", "beta_3_drainage": "β₃ drainage",
                "recession_time_months": "t_R recession time",
                "beta_2_atmospheric_draw": "β₂ atmospheric draw",
                "slope_m_yr": "slope_m_yr", "seasonal_amplitude_m": "seasonal_amplitude"}},
            {"col": "full_R2", "fmt": "fixed", "dp": 3},
            {"col": "full_adj_R2", "fmt": "fixed", "dp": 3},
            {"col": "strongest_unique_predictor", "fmt": "map", "map": {
                "dist_ceh36_m": "dist_CEH36 (Δ = {strongest_unique_delta_R2:+.3f})",
                "delta_coast_exp_m_yr": "delta_coast_exp (Δ = {strongest_unique_delta_R2:+.3f})",
                "dist_forest_m": "dist_forest (Δ = {strongest_unique_delta_R2:+.3f})",
                "ground_elev_m": "ground_elev (Δ = {strongest_unique_delta_R2:+.3f})",
                "depth_to_water_m": "depth_to_water (Δ = {strongest_unique_delta_R2:+.3f})"}},
        ],
    },
    # ── 2026-09-24: Supplementary Material Table S7.1 (Script 26) ─────────────
    # Hand-placed from a pre-D-189 run of Script 26 and never refreshed: 495 of
    # its 504 numeric cells disagreed with the committed CSV (numbers proof 24k).
    # The CSV is already formatted for print, so every column passes as text;
    # the Status filter drops the caption line Script 26 appends to the file.
    {
        "id": "sm/TableS71",
        "doc": "docs/report/Supplementary_Material_v*.odt",
        "table_name": "Table4",
        "caption": "Table S7.1 — equilibrium wetness index and MSL5 reconstruction, per well (Script 26)",
        "sources": {"t": "outputs/26_van_willegen_msl/26_table_s7_1_ewi_per_well.csv"},
        "rows": {"source": "t", "filter": {"Status": ["Calibration", "Reconstructed", "Out of scope"]}},
        "header_rows": [["Table S7.1 (continued)", None, None, None, None, None, None, None, None, None]],  # 1.56.0 (D-390 amended, rv22-04): the continued caption, repeated on each later page
        "header": ["Well", "Network", "Cluster", "β₃ (mth⁻¹)", "EWI (m bg)", "SE (mm)",
                   "MSL5 obs", "MSL5 recon", "Resid. (mm)", "Status"],
        "columns": [{"col": c, "fmt": "text"} for c in
                    ["Well", "Network", "Cluster", "β₃ (mth⁻¹)", "EWI (m bg)", "SE (mm)",
                     "MSL5 obs", "MSL5 recon", "Resid. (mm)", "Status"]],
    },
    # ── 2026-09-26: Supplementary Material Table S4.1 (Script 18 per-well Sy; number sweep) ─
    {
        "id": "sm/TableS41",
        "doc": "docs/report/Supplementary_Material_v*.odt",
        "table_name": "Table3",
        "caption": "Table S4.1 — per-well WTF specific yield (Script 18)",
        "sources": {"t": "outputs/18_wtf_spatial/18_wtf_01_well_sy_estimates.csv"},
        "rows": {"source": "t"},
        "header_rows": [["Table S4.1 (continued)", None, None, None, None, None, None]],  # 1.56.0 (D-390 amended, rv22-04): the continued caption, repeated on each later page
        "header": ["Well", "Cl.", "n", "Sₐ med", "Sₐ Q25", "Sₐ Q75", "Int. corr."],
        "columns": [
            {"col": "Well", "fmt": "text", "case": "upper"},
            {"fmt": "template", "template": "C{Cluster}"},
            {"col": "n_events", "fmt": "int"},
            {"col": "Sy_median", "fmt": "fixed", "dp": 3},
            {"col": "Sy_Q25", "fmt": "fixed", "dp": 3},
            {"col": "Sy_Q75", "fmt": "fixed", "dp": 3},
            {"col": "Corrected", "fmt": "map", "map": {"True": "Yes", "False": ""}},
        ],
    },
    # ── 2026-09-26: Supplementary Material Table S2.1 (Script 03 cluster coefficients; number sweep) ─
    {
        "id": "sm/TableS21",
        "doc": "docs/report/Supplementary_Material_v*.odt",
        "table_name": "Table2",
        "caption": "Table S2.1 — cluster SSM coefficients with geological context (Script 03)",
        "sources": {"t": "outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv"},
        "rows": {"source": "t"},
        "header": ["Cluster", "Label", "β₁", "β₂", "β₃", "Geological context"],
        "columns": [
            {"fmt": "template", "template": "C{Cluster}"},
            {"col": "Cluster_Label", "fmt": "text", "re": [r"^C\d \((.*)\)$", r"\1"]},
            {"col": "beta_1_recharge", "fmt": "fixed", "dp": 3},
            {"col": "beta_2_atmospheric_draw", "fmt": "fixed", "dp": 3},
            {"col": "beta_3_drainage", "fmt": "fixed", "dp": 3},
            # the geological context is prose, keyed on the cluster, not a pipeline value
            {"col": "Cluster", "fmt": "map", "map": {"1": "Shallow till/estuarine substrate (NH1, NH2 boreholes: 6.5 m); rapid lake exchange", "2": "Shallow till substrate consistent with C1; mature open dune", "3": "Deep aeolian sand; Water borehole ≥12.8 m; DEM ridge geometry", "4": "Same deep sand substrate as C3; low β₁ reflects 24% canopy interception", "5": "Pine canopy on coastal sand; geomorphological thinning toward Menai Strait"}},
        ],
    },
    # ── 2026-09-26: Supplementary Material Table S7.2 (Script 26 Pass 7b; T-57, D-189) ─
    {
        "id": "sm/TableS72",
        "doc": "docs/report/Supplementary_Material_v*.odt",
        "table_name": "TableS72",
        "caption": "Table S7.2 — datum offsets of the van Willegen quadrats against their dipwells (Script 26)",
        "sources": {"t": "outputs/26_van_willegen_msl/26_table_s7_2_vw_datum_offsets.csv"},
        # the file ends with its caption as a comment row, which csv reads as a record
        "rows": {"source": "t", "filter": {"Cluster": ["C1 (Lake Edge)", "C2 (Dune)",
                 "C3o (Western Dune, open)", "C3f (Western Dune, forest)", "C4 (Main Forest)", "Extended"]}},
        "header_rows": [["Table S7.2 (continued)", None, None, None, None, None]],  # 1.56.0 (D-390 amended, rv22-04): the continued caption, repeated on each later page
        "header": ["Quadrat", "Piezometer", "Cluster", "n", "Datum offset (mm)", "Residual MAD (mm)"],
        "columns": [{"col": c, "fmt": "text"} for c in
                    ["Quadrat", "Piezometer", "Cluster", "n", "Datum offset (mm)", "Residual MAD (mm)"]],
    },
    # ── 2026-11-03: Supplementary Material Table S7.3 (Script 26 Pass 7c; D-297) ─
    {
        "id": "sm/TableS73",
        "doc": "docs/report/Supplementary_Material_v*.odt",
        "table_name": "TableS73",
        "caption": "Table S7.3 — community levels at the van Willegen quadrats, on quadrat ground (Script 26)",
        "sources": {"t": "outputs/26_van_willegen_msl/26_table_s7_3_quadrat_community_levels.csv"},
        # the file ends with its caption as a comment row; keep only quadrat rows
        "rows": {"source": "t", "filter": {"Cluster": ["C1", "C2", "C3o", "C3f", "C4", "Extended"]}},
        "header_rows": [["Table S7.3 (continued)", None, None, None, None, None]],  # 1.56.0 (D-390 amended, rv22-04): the continued caption, repeated on each later page
        "header": ["Quadrat", "Piezometer", "Cluster", "2007–10 (m)", "2022–25 (m)", "Band (2007–10 → 2022–25)"],
        "columns": [{"col": c, "fmt": "text"} for c in
                    ["Quadrat", "Piezometer", "Cluster", "2007–10 (m)", "2022–25 (m)", "Band (2007–10 → 2022–25)"]],
    },
    # ── 2026-09-22: Supplementary Material Table S8.2 (Script 25_08) ──────────
    # The SM had no generated tables; this one had been hand-typed from an
    # earlier run and disagreed with its own text (Phase B of D-189).
    {
        "id": "sm/TableS82",
        "doc": "docs/report/Supplementary_Material_v*.odt",
        "table_name": "TableS82",
        "caption": "Table S8.2 — observed cluster slope on the balanced basis, summer minimum "
                   "versus spring mean, with the spring decomposition under the all-season "
                   "forest-free linear-capped gradient (Script 25_08)",
        "sources": {"s": "outputs/25_coastal_gradient/25_08_spring_vs_summer_comparison.csv"},
        "rows": {"source": "s"},
        "header": ["Cluster", "Summer obs (basis)", "Spring obs (basis)", "Spring coastal gradient", "Spring unexplained"],
        "columns": [
            {"col": "cluster_label", "fmt": "text"},
            {"col": "observed_balanced_annual_mean_mm_yr_summer", "fmt": "fixed", "dp": 1, "sign": True, "zero_text": "0.0"},
            {"col": "observed_balanced_annual_mean_mm_yr_spring", "fmt": "fixed", "dp": 1, "sign": True, "zero_text": "0.0"},
            {"col": "coastal_gradient_mm_yr_spring",              "fmt": "fixed", "dp": 1, "sign": True, "zero_text": "0.0"},
            {"col": "unexplained_mm_yr_spring",                   "fmt": "fixed", "dp": 1, "sign": True, "zero_text": "0.0"},
        ],
    },
    # ── 2026-09-04 batch 6: report9 Tables 1.16, 1.17, 1.18 (Script 26 1.9.0) ──
    {
        "id": "report9/Table19",
        "doc": 9,
        "table_name": "Table19",
        "caption": "Table 1.39 — cluster MSL5 and four-year mean annual minimum at the latest "
                   "window-end (Script 26; D-296: no community-level counts)",
        "sources": {"th": "outputs/26_van_willegen_msl/26_curreli_min_cluster_threshold_summary.csv"},
        # the headline window only; the five-year sensitivity rows stay in the CSV
        "rows": {"source": "th", "filter": {"window_years": ["4"]}},
        # the header hard-types the window-end year the CSV carries as
        # window_end_current: a later window-end fails this assertion rather
        # than refreshing the cells under a stale "(2025)". MSL5 carries no
        # threshold count: neither paper applies one to it.
        "header": ["Cluster", "n wells (2025)", "MSL5 (m)", "4-yr mean annual minimum (m)"],
        "columns": [
            {"col": "cluster_label", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},   # "C4 (Main Forest)" -> "C4 Main Forest"
            {"col": "n_wells_current",       "fmt": "int"},
            {"col": "MSL5_current_m_bg",     "fmt": "fixed", "dp": 3},
            {"col": "MINw_current_m_bg",     "fmt": "fixed", "dp": 3},
            # D-296 (2026-11-02): the two community-level count columns were removed from the table
        ],
    },
    # 2026-11-18 (J-16, comment 9-6): §4.2.2's identifiability comparison and the C4 exclusion sensitivity, which the
    # prose carried as nineteen inline comparisons, are tables (Martin: "add and use tables"). Script 30 2.9.0.
    {
        "id": "report9/TableC4VIF",
        "doc": 9,
        "table_name": "TableC4VIF",
        "caption": "Table 1.6 — collinearity of the drainage predictor at each cluster centroid (Script 30)",
        "sources": {"id": "outputs/30_c4_drainage_identifiability/30_c4_identifiability_by_cluster.csv"},
        "rows": {"source": "id"},
        "header": ["Cluster", "VIF", "r (PET, displacement)", "Displacement SD (m)"],
        "columns": [
            {"col": "cluster", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},
            {"col": "VIF", "fmt": "fixed", "dp": 2},
            {"col": "corr_PET_hd", "fmt": "fixed", "dp": 2},
            {"col": "hd_sd", "fmt": "fixed", "dp": 2},
        ],
    },
    {
        "id": "report9/TableC4Excl",
        "doc": 9,
        "table_name": "TableC4Excl",
        "caption": "Table 1.7 — C4 centroid refitted without the ridge-flank wells (Script 30; a sensitivity, not adopted)",
        "sources": {"cs": "outputs/30_c4_drainage_identifiability/30_c4_centroid_sensitivity.csv"},
        "rows": {"source": "cs"},
        "header": ["C4 centroid fitted on", "Wells", "β₃", "p(β₃)", "t_R (months)"],
        "columns": [
            {"col": "basis", "fmt": "map", "map": {"all_members": "All C4 wells", "drop_ceh14": "Without CEH14",
                                                   "drop_msl5_excluded": "Without CEH13 and CEH14"}},
            {"col": "n_members", "fmt": "int"},
            {"col": "beta_3_drainage", "fmt": "fixed", "dp": 3},
            {"col": "pvalue_beta_3", "fmt": "fixed", "dp": 3},
            {"col": "recession_1_over_b3_months", "fmt": "fixed", "dp": 0},
        ],
    },
    # 2026-11-19 (J-16): report9 §4.2.1's cluster depths as a table (Martin: "make a table output running from a
    # script"); Script 02 1.14.0 writes the CSV, the m AOD column is Script 03's C{n}_mean_elevation_aod.
    {
        "id": "report9/TableMeanLevel",
        "doc": 9,
        "table_name": "TableMeanLevel",
        "caption": "Table 1.3 — cluster-mean water level (Script 02) and water-table elevation (Script 03)",
        "sources": {"ml": "outputs/02_clustering/02_13_cluster_mean_levels.csv",
                    "r03": "outputs/03_state_space_model/03_report_numbers.csv"},
        "rows": {"source": "ml"},
        "header": ["Cluster", "Wells", "Mean level (m)", "Mean water-table elevation (m AOD)"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "text", "re": [r"^(C\d) \((.+)\)$", r"\1 \2"]},
            {"col": "n_wells", "fmt": "int"},
            {"col": "mean_level_m", "fmt": "fixed", "dp": 2},
            {"fmt": "template", "template": "{e:.2f}",
             "params": {"e": {"source": "r03", "param": "C{Cluster}_mean_elevation_aod"}}},
        ],
    },
    # 2026-11-19 (J-16): report9 §4.3's three tables (Martin: "Add the 3 tables, and use model b for the gap fill").
    {
        "id": "report9/TableClearfellAffinity",
        "doc": 9,
        "table_name": "TableClearfellAffinity",
        "caption": "Table 1.13 — Pearson affinity of the clearfell wells (Script 06)",
        "sources": {"pa": "outputs/06_pear_membership_audit_sitewide.csv"},
        "rows": {"source": "pa", "filter": {"Well_Normalised": ["fe1", "lis1", "fe2", "fe4", "fe3", "wmc3"]},
                 "order": {"col": "Well_Normalised", "values": ["fe1", "lis1", "fe2", "fe4", "fe3", "wmc3"]}},
        "header": ["Well", "Best match", "r", "Next", "Δr"],
        "columns": [
            {"col": "Well_Normalised", "fmt": "map", "map": {"fe1": "FE1", "lis1": "LIS1", "fe2": "FE2", "fe4": "FE4",
                                                             "fe3": "FE3", "wmc3": "WMC3"}},
            {"col": "Best_Match_Cluster", "fmt": "map", "map": {"1": "C1", "2": "C2", "3": "C3o", "4": "C4", "5": "C3f", "1.0": "C1", "2.0": "C2", "3.0": "C3o", "4.0": "C4", "5.0": "C3f"}},
            {"col": "Best_r", "fmt": "fixed", "dp": 3},
            {"col": "Secondary_Cluster", "fmt": "map", "map": {"1": "C1", "2": "C2", "3": "C3o", "4": "C4", "5": "C3f", "1.0": "C1", "2.0": "C2", "3.0": "C3o", "4.0": "C4", "5.0": "C3f"}},
            {"col": "Delta", "fmt": "fixed", "dp": 3},
        ],
    },
    {
        "id": "report9/TableSeparation",
        "doc": 9,
        "table_name": "TableSeparation",
        "caption": "Table 1.14 — separation (eta2) against recoverability (ARI) by single descriptor (Script 31b)",
        "sources": {"sr": "outputs/31_cluster_validation/31b_separation_vs_recoverability.csv"},
        "rows": {"source": "sr"},
        "header": ["Descriptor", "η²", "ARI", "Kind"],
        "columns": [
            {"col": "descriptor", "fmt": "text"},
            {"col": "eta2_separation", "fmt": "fixed", "dp": 2},
            {"col": "ari_recoverability", "fmt": "fixed", "dp": 2},
            {"col": "binary", "fmt": "map", "map": {"True": "flag", "False": "continuous"}},
        ],
    },
    {
        "id": "report9/TableGapFill",
        "doc": 9,
        "table_name": "TableGapFill",
        "caption": "Table 1.15 — gap-fill error by donor rule, Model B as the climate model (Script 51; D-334)",
        "sources": {"gs": "outputs/51_cluster_gap_fill/51_04_gapfill_scores.csv"},
        "rows": {"source": "gs",
                 "filter": {"window": ["pooled"], "twins": ["excluded"],
                            "rule": ["nearest_cluster", "nearest", "best_r", "cluster_median", "ssm_model_b"]},
                 "order": {"col": "rule",
                           "values": ["nearest_cluster", "nearest", "best_r", "cluster_median", "ssm_model_b"]}},
        "header": ["Donor rule", "Early", "Late", "Pooled"],
        "columns": [
            {"col": "rule", "fmt": "map", "map": {"nearest_cluster": "Nearest cluster-mate (adopted)",
                                                  "nearest": "Nearest well", "best_r": "Best-correlated well",
                                                  "cluster_median": "Cluster median",
                                                  "ssm_model_b": "Climate model (fitted-level model)"}},
            {"lookup": {"source": "gs", "key": "rule", "col": "msl_abs_err_median",
                        "where": {"window": "early", "twins": "excluded"}}, "fmt": "fixed", "dp": 3},
            {"lookup": {"source": "gs", "key": "rule", "col": "msl_abs_err_median",
                        "where": {"window": "late", "twins": "excluded"}}, "fmt": "fixed", "dp": 3},
            {"col": "msl_abs_err_median", "fmt": "fixed", "dp": 3},
        ],
    },
    {
        "id": "report9/TableBenchmarkCluster",
        "doc": 9,
        "table_name": "TableBenchmarkCluster",
        "caption": "Table 1.17 — iterative NSE by cluster, TLM against the SSM (Model B; Script 08)",
        "sources": {"cm": "outputs/08_model_benchmarking/08_cluster_nse_medians.csv"},
        "rows": {"source": "cm"},
        "header": ["Cluster", "n", "TLM NSE", "SSM NSE", "ΔNSE", "NSE > 0, TLM"],
        "columns": [
            {"col": "Cluster", "fmt": "map", "map": {"C1": "C1 Lake Edge", "C2": "C2 Dune",
                                                     "C3": "C3o Western Dune, open", "C4": "C4 Main Forest",
                                                     "C5": "C3f Western Dune, forest"}},
            {"col": "n", "fmt": "int"},
            {"col": "median_TLM_NSE", "fmt": "fixed", "dp": 2},
            {"col": "median_SSM_NSE", "fmt": "fixed", "dp": 2},
            {"col": "median_dNSE", "fmt": "fixed", "dp": 2, "sign": True, "zero_text": "0.00"},
            {"fmt": "template", "template": "{positive_TLM_NSE} / {n}"},
        ],
    },
    {
        "id": "report9/TableDepthPET",
        "doc": 9,
        "table_name": "TableDepthPET",
        "caption": "Table 1.18 — depth-dependent PET grid search by cluster (Model B; Script 15)",
        "sources": {"bt": "outputs/15_depth_dependent_pet/15_03_benchmark_table.csv",
                    "rn": "outputs/15_depth_dependent_pet/15_report_numbers.csv"},
        "rows": {"source": "bt"},
        "header": ["Cluster", "SSM NSE", "Depth-dependent PET", "ΔNSE", "L_E (m)"],
        "columns": [
            {"col": "Cluster", "fmt": "map", "map": {"C1": "C1 Lake Edge", "C2": "C2 Dune",
                                                     "C3": "C3o Western Dune, open", "C4": "C4 Main Forest",
                                                     "C5": "C3f Western Dune, forest"}},
            {"col": "SSM_Iterative_NSE", "fmt": "fixed", "dp": 3},
            {"col": "DDP_Iterative_NSE", "fmt": "fixed", "dp": 3},
            {"col": "Delta_NSE", "fmt": "fixed", "dp": 3, "sign": True, "zero_text": "0.000"},
            # L_E = 1 / Best_inv_L_E, as Script 15 reports it; a cluster whose best fit has no attenuation has no L_E
            # row (1.43.0, D-374: C2 joined C1 there, so the test reads the fit, not a cluster list)
            {"unless": {"Best_inv_L_E_m-1": ["0.0", "0", "0.00"]}, "else": "none",
             "lookup": {"source": "rn", "key": "Cluster", "skey": "Well", "col": "Value",
                        "where": {"Parameter": "depth_dependent_pet_L_E_m"}}, "fmt": "fixed", "dp": 2},
        ],
    },
    # 2026-11-24 (J-16): report9 §4.5's three tables (Martin: "approve 4.5 and 4.6"; Q2: CEH18 and CEH21 are tested
    # against the nearby April 2015 scrape AND their own October 2023 scrape, 09c 1.10.0).
    # ── 2026-12-04 (J-16; Martin: "Yes to Table A; Q4 a"; §4.1 "yes to Table B (Q5)") ──
    {
        "id": "report9/TableFloodFreqByGroup",
        "doc": 9,
        "table_name": "TableFloodFreqByGroup",
        "caption": "Table 1.36 — winter flooding frequency by group (Script 11b)",
        "sources": {"r": "outputs/11b_spatial_thresholds/11b_report_numbers.csv"},
        "rows": {"source": "r", "filter": {"Parameter": "flood_freq_n_wells", "Well": ["C1", "C2", "C3", "C4", "C5"]},
                 "order": {"col": "Well", "values": ["C1", "C2", "C3", "C4", "C5"]}},
        "header": ["Group", "Wells", "Flooded in any winter", "In ≥ 25% of winters", "In ≥ 50% of winters"],
        "columns": [
            {"col": "Well", "fmt": "map", "map": {"C1": "C1 Lake Edge", "C2": "C2 Dune", "C3": "C3o (Western Dune, open)", "C4": "C4 Main Forest", "C5": "C3f (Western Dune, forest)"}},
            {"col": "Value", "fmt": "int"},
            {"fmt": "template", "template": "{a:.0f}",
             "params": {"a": {"source": "r", "param": "flood_freq_n_ever", "where": {"Well": "{Well}"}}}},
            {"fmt": "template", "template": "{b:.0f}",
             "params": {"b": {"source": "r", "param": "flood_freq_n_ge25pct", "where": {"Well": "{Well}"}}}},
            {"fmt": "template", "template": "{c:.0f}",
             "params": {"c": {"source": "r", "param": "flood_freq_n_ge50pct", "where": {"Well": "{Well}"}}}},
        ],
    },
    {
        "id": "report9/TableSummerBandsByGroup",
        "doc": 9,
        "table_name": "TableSummerBandsByGroup",
        "caption": "Table 1.34 — mean summer minimum by band and group, every mapped well (Script 11b)",
        "sources": {"t": "outputs/11b_spatial_thresholds/11b_07_summer_bands_by_group.csv"},
        "rows": {"source": "t"},
        "header": ["Group", "Wells", "SD15b wet slack", "SD15b-recoverable", "SD16 dry slack", "SD16-recoverable",
                   "Beyond recoverable"],
        "columns": [
            {"col": "label", "fmt": "text", "re": [r"^(C\d) \(([^,)]+)\)$", r"\1 \2"]},
            {"col": "n", "fmt": "int"},
            {"col": "wet slack (< SD15b)", "fmt": "int"},
            {"col": "SD15b recoverable (SD15b to SD15b_REC)", "fmt": "int"},
            {"col": "SD16 dry slack (SD15b_REC to SD16)", "fmt": "int"},
            {"col": "SD16 recoverable (SD16 to SD16_REC)", "fmt": "int"},
            {"col": "beyond recovery (>= SD16_REC)", "fmt": "int"},
        ],
    },
    {
        "id": "report9/TableCommunityLevelsBySource",
        "doc": 9,
        "table_name": "TableCommunityLevelsBySource",
        "caption": "Table 1.2 — reference wells by community level, Curreli et al. (2013) against the handbook (Script 00)",
        "sources": {"r": "outputs/00_climate_summary/00_report_numbers.csv"},
        "rows": {"source": "r",
                 "filter": {"Parameter": ["reference_summer_min_zone_count_by_source", "reference_winter_max_reaching_n"],
                            "Era": "curreli"},
                 "order": {"col": "Well", "values": ["shallower than SD15b", "SD15b to SD16 (dry slack zone)",
                                                     "at or deeper than SD16", "SD15b winter level",
                                                     "SD16 winter level"]}},
        "header": ["Season", "Reference wells (n = 66)", "Curreli et al. (2013)", "Handbook v2 (Denning et al., 2024)"],
        "columns": [
            {"col": "Parameter", "fmt": "map",
             "map": {"reference_summer_min_zone_count_by_source": "Summer minimum",
                     "reference_winter_max_reaching_n": "Winter maximum"}},
            {"col": "Well", "fmt": "map",
             "map": {"shallower than SD15b": "shallower than SD15b",
                     "SD15b to SD16 (dry slack zone)": "between SD15b and SD16",
                     "at or deeper than SD16": "at or deeper than SD16",
                     "SD15b winter level": "reaching SD15b",
                     "SD16 winter level": "reaching SD16"}},
            {"col": "Value", "fmt": "int"},
            {"fmt": "template", "template": "{h:.0f}",
             "params": {"h": {"source": "r", "param": "{Parameter}", "where": {"Well": "{Well}", "Era": "handbook"}}}},
        ],
    },
    # ── 2026-12-04 (J-16; Martin, card review-2026-12-04-j16-s48: "Yes to Q10, Q11 and Q12") ──
    {
        "id": "report9/TableTrendsByGroup",
        "doc": 9,
        "table_name": "TableTrendsByGroup",
        "caption": "Table 1.38 — summer-minimum and winter-maximum trends by group, full record and from 2011 (Script 14)",
        "sources": {"s": "outputs/14_climate_projections/14_summer_trend_stats.csv",
                    "w": "outputs/14_climate_projections/14_winter_trend_stats.csv"},
        "rows": {"source": "s"},
        "header": ["Group", "Summer (m yr⁻¹)", "p", "Summer from 2011", "p", "Winter (m yr⁻¹)", "p",
                   "Winter from 2011", "p"],
        "columns": [
            {"col": "Cluster", "fmt": "map", "map": {"C1": "C1 Lake Edge", "C2": "C2 Dune", "C3": "C3o (Western Dune, open)", "C4": "C4 Main Forest", "C5": "C3f (Western Dune, forest)"}},
            {"col": "Slope_m_per_yr", "fmt": "fixed", "dp": 4, "sign": True},
            {"col": "p_value", "fmt": "pvalue", "dp": 3},
            {"col": "Slope_m_per_yr_robust", "fmt": "fixed", "dp": 4, "sign": True},
            {"col": "p_value_robust", "fmt": "pvalue", "dp": 2},
            {"lookup": {"source": "w", "key": "Cluster", "col": "Slope_m_per_yr"}, "fmt": "fixed", "dp": 4, "sign": True},
            {"lookup": {"source": "w", "key": "Cluster", "col": "p_value"}, "fmt": "pvalue", "dp": 3},
            {"lookup": {"source": "w", "key": "Cluster", "col": "Slope_m_per_yr_robust"}, "fmt": "fixed", "dp": 4,
             "sign": True},
            {"lookup": {"source": "w", "key": "Cluster", "col": "p_value_robust"}, "fmt": "pvalue", "dp": 3},
        ],
    },
    {
        "id": "report9/TableIndexPrecision",
        "doc": 9,
        "table_name": "TableIndexPrecision",
        "caption": "Table 1.42 — precision of MSL5 and the equilibrium wetness index by group, reference network (Script 26)",
        "sources": {"t": "outputs/26_van_willegen_msl/26_index_precision_by_cluster.csv"},
        "rows": {"source": "t", "filter": {"network_scope": "reference"}},
        "header": ["Group", "Wells", "Interannual SD of spring level (mm)", "SE of a 5-year MSL5 (mm)",
                   "SE of EWI from β₃ (mm)", "EWI SE / MSL5 SE"],
        "columns": [
            {"col": "cluster_label", "fmt": "text", "re": [r"^(C\d) \(([^,)]+)\)$", r"\1 \2"]},
            {"col": "n_wells_with_springs", "fmt": "int"},
            {"col": "spring_sd_mm_median", "fmt": "fixed", "dp": 0},
            {"col": "msl5_window_se_mm_median", "fmt": "fixed", "dp": 0},
            {"fmt": "template", "template": "{ewi_se_mm_beta3_median:,.0f}"},
            {"col": "ewi_over_msl5_ratio_beta3", "fmt": "fixed", "dp": 1},
        ],
    },
    # 2026-12-04 (J-16; Martin, card review-2026-12-04-j16-s49: "Yes to all ... add Table E")
    {
        "id": "report9/TableHalfLifeByGroup",
        "doc": 9,
        "table_name": "TableHalfLifeByGroup",
        "caption": "Table 1.43 — drainage half-life by group, full record (Script 18)",
        "sources": {"t": "outputs/18_wtf_spatial/18_wtf_08_cluster_half_life_summary.csv"},
        "rows": {"source": "t"},
        "header": ["Group", "Wells", "Shortest (months)", "Median (months)", "Longest (months)"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "text", "re": [r"^(C\d) \(([^,)]+)\)$", r"\1 \2"]},
            {"col": "n_wells", "fmt": "int"},
            {"col": "t_half_min", "fmt": "fixed", "dp": 1},
            {"col": "t_half_median", "fmt": "fixed", "dp": 1},
            {"col": "t_half_max", "fmt": "fixed", "dp": 1},
        ],
    },
    {
        "id": "report9/TableScrapeSummerMinEras",
        "doc": 9,
        "table_name": "TableScrapeSummerMinEras",
        "caption": "Table 1.20 — era mean of the annual summer minimum at the scraping wells (Script 09c)",
        "sources": {"r": "outputs/09_scraping_intervention/09c_report_numbers.csv"},
        "rows": {"source": "r", "filter": {"Parameter": "Summer_min_era_mean",
                                           "Well": ["CEH36", "CEH4", "CEH18", "CEH21"]},
                 "order": {"col": "Well", "values": ["CEH36", "CEH4", "CEH18", "CEH21"]}},
        "header": ["Well", "Era", "Years", "Mean summer minimum (m)", "Summers"],
        "columns": [
            {"col": "Well", "fmt": "text"},
            {"col": "Era", "fmt": "text", "re": [[r"^\d_", ""], [r"_", " "]]},
            {"col": "Note", "fmt": "text", "re": [r"^.*, (\d{4})-(\d{4})$", r"\1–\2"]},
            {"col": "Value", "fmt": "fixed", "dp": 3},
            {"fmt": "template", "template": "{n:.0f}",
             "params": {"n": {"source": "r", "param": "Summer_min_era_n",
                              "where": {"Well": "{Well}", "Era": "{Era}"}}}},
        ],
    },
    {
        "id": "report9/TableScrapeSummerMinBACI",
        "doc": 9,
        "table_name": "TableScrapeSummerMinBACI",
        "caption": "Table 1.21 — BACI shift in the annual summer minimum at the scraping wells (Script 09c)",
        "sources": {"t": "outputs/09_scraping_intervention/09c_09_summer_minima_baci_table.csv"},
        "rows": {"source": "t"},
        "header": ["Well", "Scrape tested", "Paired control (mm)", "p", "Climate control (mm)", "p",
                   "Summers before / after"],
        "columns": [
            {"col": "Well", "fmt": "text"},
            {"col": "Test", "fmt": "text"},
            {"col": "Paired_shift_mm", "fmt": "fixed", "dp": 0, "sign": True, "unless": {"Paired_shift_mm": [""]},
             "else": "— (the control)"},
            {"col": "Paired_p", "fmt": "pvalue", "dp": 3, "unless": {"Paired_p": [""]}},
            {"col": "Climate_shift_mm", "fmt": "fixed", "dp": 0, "sign": True},
            {"col": "Climate_p", "fmt": "pvalue", "dp": 3},
            {"fmt": "template", "template": "{N_pre:.0f} / {N_post:.0f}"},
        ],
    },
    {
        "id": "report9/TableScrapeScenarios",
        "doc": 9,
        "table_name": "TableScrapeScenarios",
        "caption": "Table 1.22 — equilibrium volumetric water-table change at CEH36 by scenario (Script 09d)",
        "sources": {"a": "outputs/09_scraping_intervention/09d_01_scenario_comparison.csv",
                    "s": "outputs/09_scraping_intervention/09d_02_summer_scenario_comparison.csv"},
        "rows": {"source": "a",
                 "order": {"col": "Scenario",
                           "values": ["Scraping (observed)", "Clearfell (hypothetical)", "Thinning 50% (hypothetical)",
                                      "Broadleaf (hypothetical)", "Climate wet", "Climate dry",
                                      "Scraping (off-site 100 m)", "Scraping (off-site 250 m)"]}},
        # 2026-12-01b: Script 09d no longer writes Delta_vol_mm_per_month (a monthly forcing); it writes the
        # sustained storage change, Delta_storage_sustained_mm, and its summer twin. The header follows the quantity.
        "header": ["Scenario", "Kind", "Sustained storage change (mm)", "Summer (mm)"],
        "columns": [
            {"col": "Scenario", "fmt": "map", "map": {
                "Scraping (observed)": "Scraping", "Clearfell (hypothetical)": "Clearfell",
                "Thinning 50% (hypothetical)": "Thinning 50%", "Broadleaf (hypothetical)": "Broadleaf",
                "Climate wet": "Climate wet", "Climate dry": "Climate dry",
                "Scraping (off-site 100 m)": "Scraping, 100 m away", "Scraping (off-site 250 m)": "Scraping, 250 m away"}},
            {"col": "Scenario", "fmt": "map", "map": {
                "Scraping (observed)": "observed", "Clearfell (hypothetical)": "hypothetical",
                "Thinning 50% (hypothetical)": "hypothetical", "Broadleaf (hypothetical)": "hypothetical",
                "Climate wet": "climate projection", "Climate dry": "climate projection",
                "Scraping (off-site 100 m)": "off-site drawdown", "Scraping (off-site 250 m)": "off-site drawdown"}},
            {"col": "Delta_storage_sustained_mm", "fmt": "fixed", "dp": 1, "sign": True},
            {"lookup": {"source": "s", "key": "Scenario", "col": "Delta_storage_sustained_summer_mm"}, "fmt": "fixed",
             "dp": 1, "sign": True},
        ],
    },
    # 2026-11-24 (J-16): report9 §4.6's four tables (Martin: "approve 4.5 and 4.6"). Caption numbers are the
    # ones they take once §4.5's three tables are in too; the one renumber pass sets them.
    {
        "id": "report9/TableClearfellFourZone",
        "doc": 9,
        "table_name": "TableClearfellFourZone",
        "caption": "Table 1.25 — four-zone pooled-panel clearfell contrasts against the Forest control (Scripts 10k, 10l)",
        "sources": {"m": "outputs/10_clearfell_baci/10k_01_four_zone_results.csv",
                    "s": "outputs/10_clearfell_baci/10l_01_four_zone_summer_results.csv"},
        "rows": {"source": "m", "filter": {"vs_reference": "Forest", "zone": ["Impact", "Edge", "C3/Warren"]},
                 "order": {"col": "zone", "values": ["Impact", "Edge", "C3/Warren"]}},
        "header": ["Zone − Forest", "Monthly step (m)", "95% CI (m)", "p", "Summer-minimum step (mm)",
                   "95% CI (mm)", "p"],
        "columns": [
            {"col": "zone", "fmt": "text"},
            {"col": "clearfell_step_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"fmt": "ci", "cols": ["clearfell_ci_lo_m", "clearfell_ci_hi_m"], "dp": 3, "sign": True},
            {"col": "clearfell_p", "fmt": "pvalue", "dp": 3},
            {"lookup": {"source": "s", "key": "zone", "col": "clearfell_step_m"}, "fmt": "fixed", "dp": 0,
             "scale": 1000, "sign": True},
            {"fmt": "template", "template": "[{slo:+.0f}, {shi:+.0f}]",
             "params": {"slo": {"source": "s", "param": "{zone}", "key": "zone", "col": "clearfell_ci_lo_m",
                                "scale": 1000},
                        "shi": {"source": "s", "param": "{zone}", "key": "zone", "col": "clearfell_ci_hi_m",
                                "scale": 1000}}},
            {"lookup": {"source": "s", "key": "zone", "col": "clearfell_p"}, "fmt": "pvalue", "dp": 3},
        ],
    },
    {
        "id": "report9/TableClearfellSeasonal",
        "doc": 9,
        "table_name": "TableClearfellSeasonal",
        "caption": "Table 1.28 — the clearfell step by season, Impact tier against the Forest control (Script 10a)",
        "sources": {"t": "outputs/10_clearfell_baci/10_16_seasonal_step_table.csv"},
        "rows": {"source": "t"},
        "header": ["Window", "Specification", "Step (mm)", "95% CI (mm)", "p", "Errors", "R²", "Months"],
        "columns": [
            {"col": "Window", "fmt": "text"},
            {"col": "Specification", "fmt": "text"},
            {"col": "Step_mm", "fmt": "fixed", "dp": 0, "sign": True},
            {"fmt": "template", "template": "[{CI_lo_mm:+.0f}, {CI_hi_mm:+.0f}]", "unless": {"CI_lo_mm": [""]}},
            {"col": "p", "fmt": "pvalue", "dp": 3},
            {"col": "p_errors", "fmt": "text"},
            {"col": "R2", "fmt": "fixed", "dp": 2, "unless": {"R2": [""]}},
            {"col": "Months", "fmt": "int", "unless": {"Months": [""]}},
        ],
    },
    {
        "id": "report9/TableClearfellRobustness",
        "doc": 9,
        "table_name": "TableClearfellRobustness",
        "caption": "Table 1.30 — the clearfell step under each robustness method, against the Forest control (run_10)",
        "sources": {"t": "outputs/10_clearfell_baci/10_17_robustness_table.csv"},
        "rows": {"source": "t"},
        "header": ["Method", "Impact (WMC3), mm", "95% CI (mm)", "p", "Edge, mm", "p"],
        "columns": [
            {"col": "Method", "fmt": "text"},
            {"col": "Impact_mm", "fmt": "fixed", "dp": 0, "sign": True},
            {"fmt": "template", "template": "[{Impact_CI_lo_mm:+.0f}, {Impact_CI_hi_mm:+.0f}]",
             "unless": {"Impact_CI_lo_mm": [""]}},
            {"col": "Impact_p", "fmt": "pvalue", "dp": 3, "unless": {"Impact_p": [""]}},
            {"col": "Edge_mm", "fmt": "fixed", "dp": 0, "sign": True, "unless": {"Edge_mm": [""]}},
            {"col": "Edge_p", "fmt": "pvalue", "dp": 3, "unless": {"Edge_p": [""]}},
        ],
    },
    {
        "id": "report9/TableClearfellEraSplit",
        "doc": 9,
        "table_name": "TableClearfellEraSplit",
        "caption": "Table 1.31 — the clearfell step before and after January 2021 (Script 10a)",
        "sources": {"e": "outputs/10_clearfell_baci/10a_13_era_split.csv"},
        "rows": {"source": "e",
                 "filter": {"era": "2017-12..2020-12",
                            "contrast": ["WMC3-Forest5", "Edge-Forest5", "WMC3-Edge", "(CEH32+CEH33)-(CEH34+CEH2)"]},
                 "exclude": [{"contrast": ["Edge-Forest5", "WMC3-Edge", "(CEH32+CEH33)-(CEH34+CEH2)"],
                              "drift_mode": ["none", "free_global", "free_per_era"]}],
                 "order": {"col": "contrast",
                           "values": ["WMC3-Forest5", "Edge-Forest5", "WMC3-Edge", "(CEH32+CEH33)-(CEH34+CEH2)"]}},
        "header": ["Contrast", "Drift treatment", "Early, Dec 2017 – Dec 2020 (mm)", "Late, Jan 2021 onward (mm)"],
        "columns": [
            {"col": "contrast", "fmt": "map", "map": {"WMC3-Forest5": "WMC3 − Forest control",
                                                      "Edge-Forest5": "Edge − Forest control",
                                                      "WMC3-Edge": "WMC3 − Edge",
                                                      "(CEH32+CEH33)-(CEH34+CEH2)":
                                                          "In-block pair (CEH32, CEH33) − outside pair (CEH34, CEH2)"}},
            {"col": "drift_mode", "fmt": "map", "map": {"fixed_s25": "Script 25 field (published)",
                                                        "none": "No drift", "free_global": "Free global slope",
                                                        "free_per_era": "Free per-era slope"}},
            {"col": "step_mm", "fmt": "fixed", "dp": 0, "sign": True},
            {"fmt": "template", "template": "{late:+.0f}",
             "params": {"late": {"source": "e", "param": "{contrast}", "key": "contrast", "col": "step_mm",
                                 "where": {"drift_mode": "{drift_mode}", "era": "2021-01..2026-02"}}}},
        ],
    },
    {
        "id": "report9/T140087",
        "doc": 9,
        "table_name": "T140087",
        "caption": "Table 1.40 — between-well prediction of mean Ellenberg-F by observed MSL5 "
                   "and by the equilibrium wetness index (Script 26)",
        "sources": {"ebf": "outputs/26_van_willegen_msl/26_ebf_prediction_summary.csv"},
        # the CSV is one row per METRIC and the table shows metrics ACROSS with
        # the statistics down, so it is transposed: each column spec below is a
        # table row (its `label` the stub cell) and each surviving CSV row a
        # table column. EWI_spring is not shown — the table carries the annual
        # basis adopted in Section 3.7.6.
        "rows": {"source": "ebf", "filter": {"metric": ["MSL5", "EWI_annual"]}},
        "transpose": True,
        "header": ["", "MSL5", "Equilibrium wetness index "],   # the trailing space is as typed
        "columns": [
            {"label": "r [95% CI]", "fmt": "template",
             "template": "{pearson_r:+.2f} [{r_ci_lo:.2f}, {r_ci_hi:.2f}]"},           # PRECISION: 2 dp as published
            {"label": "RMSE (Ellenberg-F units)", "fmt": "template",
             "template": "{rmse_ebf:.3f} [{rmse_ci_lo:.2f}, {rmse_ci_hi:.2f}]"},       # PRECISION: CI bounds at 2 dp as published
        ],
    },
    {
        "id": "report9/T140087_1",
        "doc": 9,
        "table_name": "T140087_1",
        "caption": "Table 1.41 — Ellenberg-F prediction accuracy by match band, MSL5 versus "
                   "the equilibrium wetness index (Script 26)",
        "sources": {"bd": "outputs/26_van_willegen_msl/26_ebf_band_summary.csv"},
        "rows": {"source": "bd"},
        "header": ["Match band", "Absolute error (Ellenberg-F units)", "MSL5 (wells)", "EWI (wells)"],
        "columns": [
            {"col": "band_label", "fmt": "text", "re": [r"^(\w) \((.+)\)$", r"\1 — \2"]},   # "A (excellent)" -> "A — excellent"
            {"col": "abs_error_ebf_range", "fmt": "text",
             "re": [[r"^<= ", "≤ "], [r"^(\d\.\d+)-(\d\.\d+)$", r"\1–\2"]]},     # "<= 0.15" -> "≤ 0.15"; "0.15-0.30" -> en dash
            # the count cells are typed as numbers in the ODT (office:value);
            # table_gen keeps the attribute equal to the text
            {"col": "n_wells_MSL5", "fmt": "int"},
            {"col": "n_wells_EWI",  "fmt": "int"},
        ],
    },
    {
        "id": "report9/Table18",
        "doc": 9,
        "table_name": "Table18",
        "caption": "Table 1.45 - per-cluster decomposition of the summer-minimum decline "
                   "under the forest-free linear-capped panel regression (Script 25)",
        "sources": {"dec": "outputs/25_coastal_gradient/25_03_cluster_partition.csv"},
        # 2026-12-01b: C3f (one well, nw9) is not estimable in 25_03 and carries no values
        "rows": {"source": "dec", "exclude": [{"estimable": "False"}]},
        "header": ["Cluster", "n in fit", "Mean dist. to coast",
                   "Observed, balanced (mm/yr)", "Climate + far-field (mm/yr)",
                   "Coastal (mm/yr)", "Unexplained (mm/yr)"],
        "columns": [
            {"col": "cluster_label", "fmt": "text"},
            {"col": "n_wells", "fmt": "int"},
            {"fmt": "template", "template": "{mean_dist_coast_m:.0f} m"},
            {"col": "observed_balanced_annual_mean_mm_yr", "fmt": "fixed", "dp": 2},
            # identified climate + far-field component, emitted by Script 25
            # (D-126: the script emits derived quantities; the config never computes)
            {"col": "climate_plus_far_field_mm_yr", "fmt": "fixed", "dp": 2, "sign": True},
            {"col": "coastal_gradient_mm_yr", "fmt": "fixed", "dp": 2},
            {"col": "unexplained_mm_yr", "fmt": "fixed", "dp": 2},
        ],
    },
    {
        "id": "report9/Table20",
        "doc": 9,
        "table_name": "Table20",
        "caption": "Table 1.44 - per-well spatial predictors of SSM coefficient "
                   "variation in the forest zone (Script 10c)",
        "sources": {"fz": "outputs/10c_forest_zone_analysis/10c_forest_zone_correlations.csv"},
        # the CSV packs the correlation block and an R2 block (blank separator);
        # require r_vs_Elevation non-empty to take the three correlation rows only.
        "rows": {"source": "fz", "require": ["r_vs_Elevation"]},
        "header": ["Coefficient", "vs Elevation r (p)", "vs Dist. ridge r (p)",
                   "vs Easting r (p)"],
        "columns": [
            {"col": "Coefficient", "fmt": "map", "map": {
                "β₁_recharge": "β₁ (recharge)",
                "β₂_atm_draw": "β₂ (atm. draw)",
                "β₃_drainage": "β₃ (drainage)"}},
            {"fmt": "val_p", "cols": ["r_vs_Elevation", "p_vs_Elevation"], "dp": 3},
            {"fmt": "val_p", "cols": ["r_vs_Dist_from_ridge", "p_vs_Dist_from_ridge"], "dp": 3},
            {"fmt": "val_p", "cols": ["r_vs_Easting", "p_vs_Easting"], "dp": 3},
        ],
    },
    # ── 2026-09-04 Methods Supplement batch 2: Tables 5, 45, 46, 31 ──────────
    {
        "id": "ms/Table5",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table5",
        "caption": "Methods Supplement — specific yield, two values per cluster: the "
                   "assumed Sy and the WTF Approaches A and B (Script 17)",
        "sources": {"sy": "outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv"},
        # one row per cluster: the forest clusters are shown on their
        # interception-corrected (Approach B) rows, whose Approach A cells are
        # empty in the CSV and are taken from the uncorrected row by a lookup
        # keyed on the cluster id (key_re) — no value is computed here
        "rows": {"source": "sy",
                 "filter": {"Cluster": ["C1 (Lake Edge)", "C2 (Dune)", "C3o (Western Dune, open)",
                                        "C4 (Main Forest) (corrected)",
                                        "C3f (Western Dune, forest) (corrected)"]}},
        "header": ["Cluster", "Sy assumed", "Approach A (OLS)", "Approach B (event median)"],
        "columns": [
            {"col": "Cluster", "fmt": "text",
             "re": [[r" \(corrected\)$", ""], [r"^(C\d[of]?) \((.+)\)$", r"\1 \2"]]},   # "C4 (Main Forest) (corrected)" -> "C4 Main Forest"
            {"col": "Sy_assumed", "fmt": "fixed", "dp": 2},   # the assumed constants, as published
            {"lookup": {"source": "sy", "key": "Cluster", "key_re": r"^(C\d[of]?)",
                        "col": "Sy_OLS_winter", "where": {"Corrected": "False"}},
             "fmt": "fixed", "dp": 3},
            {"col": "Corrected", "fmt": "map",
             "map": {"False": "{Sy_event_median:.3f}",
                     "True":  "{Sy_event_median:.3f} (corr)"}},
        ],
    },
    {
        "id": "ms/Table45",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table45",
        "caption": "Methods Supplement — WTF specific yield by cluster, Approach A (OLS-winter) "
                   "and Approach B (event median) (Script 17)",
        "sources": {"sy": "outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv"},
        # as ms/Table5: forest clusters on their corrected rows; the four
        # Approach A cells come from the uncorrected row via key_re
        "rows": {"source": "sy",
                 "filter": {"Cluster": ["C1 (Lake Edge)", "C2 (Dune)", "C3o (Western Dune, open)",
                                        "C4 (Main Forest) (corrected)",
                                        "C3f (Western Dune, forest) (corrected)"]}},
        "header": ["Cluster", "Sy (A, OLS)", "SE", "R²", "n", "Sy (B, event)", "IQR", "n events"],
        "columns": [
            {"col": "Cluster", "fmt": "text", "re": [r" \(corrected\)$", ""]},   # "C4 (Main Forest) (corrected)" -> "C4 (Main Forest)"
            {"lookup": {"source": "sy", "key": "Cluster", "key_re": r"^(C\d[of]?)",
                        "col": "Sy_OLS_winter", "where": {"Corrected": "False"}},
             "fmt": "fixed", "dp": 3},
            {"lookup": {"source": "sy", "key": "Cluster", "key_re": r"^(C\d[of]?)",
                        "col": "Sy_OLS_SE", "where": {"Corrected": "False"}},
             "fmt": "fixed", "dp": 3},
            {"lookup": {"source": "sy", "key": "Cluster", "key_re": r"^(C\d[of]?)",
                        "col": "Sy_OLS_R2", "where": {"Corrected": "False"}},
             "fmt": "fixed", "dp": 3},
            {"lookup": {"source": "sy", "key": "Cluster", "key_re": r"^(C\d[of]?)",
                        "col": "Sy_OLS_n", "where": {"Corrected": "False"}},
             "fmt": "int"},
            {"col": "Corrected", "fmt": "map",
             "map": {"False": "{Sy_event_median:.3f}",
                     "True":  "{Sy_event_median:.3f} (corr)"}},
            {"fmt": "ci", "cols": ["Sy_event_Q25", "Sy_event_Q75"], "dp": 3},
            {"col": "Sy_event_n", "fmt": "int"},
        ],
    },
    {
        "id": "ms/Table46",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table46",
        "caption": "Methods Supplement — WTF specific yield by cluster, Approach C "
                   "(rapid recharge events, Crosbie et al. 2005) (Script 17)",
        "sources": {"sy": "outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv"},
        # Approach C attaches to the uncorrected (base) cluster row only; the
        # "(corr)" suffix marks the forest clusters, whose Approach C recharge
        # is interception-corrected in Script 17 (FOREST_CIDS). The CSV carries
        # no flag for that — its Corrected column is the A/B row identity — so
        # the map names the two clusters; a Sy_rapid_corrected column from
        # Script 17 would let this read from the file instead.
        # 2026-12-01b: Script 17 now writes Approach C for the forest clusters (C4, C3f) on their corrected rows
        # and leaves their uncorrected rows empty, so the table reads those rows, as Tables 5 and 45 do, and the
        # "(corr)" mark comes from the file's own Corrected column instead of a map naming the clusters.
        "rows": {"source": "sy",
                 "filter": {"Cluster": ["C1 (Lake Edge)", "C2 (Dune)", "C3o (Western Dune, open)",
                                        "C4 (Main Forest) (corrected)",
                                        "C3f (Western Dune, forest) (corrected)"]}},
        "header": ["Cluster", "Sy (per-well median)", "95% CI", "n"],
        "columns": [
            {"col": "Cluster", "fmt": "text",
             "re": [[r" \(corrected\)$", ""], [r"^(C\d[of]?) \((.+)\)$", r"\1 \2"]]},   # "C1 (Lake Edge)" -> "C1 Lake Edge"
            {"col": "Corrected", "fmt": "map",
             "map": {"False": "{Sy_rapid_median:.3f}",
                     "True":  "{Sy_rapid_median:.3f} (corr)"}},
            {"fmt": "ci", "cols": ["Sy_rapid_CI_lo", "Sy_rapid_CI_hi"], "dp": 3},
            {"col": "Sy_rapid_n", "fmt": "int"},
        ],
    },
    {
        "id": "ms/Table31",
        "doc": "docs/report/Newborough_Methods_Supplement_v*.odt",
        "table_name": "Table31",
        "caption": "Methods Supplement — synthetic-extension ANCOVA-BACI variants A, B, C "
                   "against the Forest and Climate controls (Script 10h)",
        "sources": {"an": "outputs/10_clearfell_baci/10h_02_ancova_comparison_table.csv"},
        # Forest and Climate controls only (Combined is not shown), and the
        # table omits Variant C's Climate row — C is WMC3 alone and its Climate
        # contrast is 10a's, quoted in the prose; the five rows are as published
        "rows": {"source": "an",
                 "filter": {"Control": ["Forest", "Climate"]},
                 "exclude": [{"Variant": "C (WMC3 only)", "Control": "Climate"}]},
        # D-240: CI and p are the autocorrelation-robust (Newey-West) values
        "header": ["Variant", "Zone", "Step (mm)", "95% CI, robust", "p, robust"],
        "columns": [
            # the variant label is written in full on its Forest row and
            # reduced to the letter on the Climate row beneath it, as
            # published: "A (WMC3+FE1+FE2)" -> "A (WMC3 + FE1 + FE2)" / "A"
            {"col": "Control", "fmt": "map",
             "map": {"Forest": "{Variant}", "Climate": "{Variant:.1}"},
             "re": [[r"\+", " + "], [r" only\)", ")"]]},
            {"col": "Control", "fmt": "text"},
            {"col": "Clearfell_step_m", "fmt": "fixed", "dp": 0, "sign": True, "scale": 1000},
            {"fmt": "ci", "cols": ["Clearfell_CI_lo_hac_m", "Clearfell_CI_hi_hac_m"],
             "dp": 0, "sign": True, "scale": 1000},
            {"col": "Clearfell_p_hac", "fmt": "pvalue", "dp": 3, "re": [r"^<", "< "]},   # "< 0.001" with the space, as published
        ],
    },
    {
        "id": "paper1/Table1",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table1",
        "caption": "Paper 1 - cluster mechanistic characterization (Script 03)",
        # n wells is the cluster membership count (7/24/21/9/5), NOT the CSV's
        # `n` (observation count); it is joined from 07_coeff_05 on the integer
        # cluster id (co `Cluster` <-> nw `Cluster_ID`) via lookup skey.
        "sources": {"co": "outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv",
                    "nw": "outputs/07_spatial_coefficients/07_coeff_05_cluster_ranges.csv"},
        "rows": {"source": "co"},
        "header": ["Cluster", "n wells", "β₁", "β₂", "−β₃", "LCSC (%)", "R²"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            {"lookup": {"source": "nw", "key": "Cluster", "skey": "Cluster_ID", "col": "n"}, "fmt": "int"},
            {"col": "beta_1_recharge",         "fmt": "fixed", "dp": 3},   # 3 dp house policy (D-131)
            {"col": "beta_2_atmospheric_draw", "fmt": "fixed", "dp": 3},
            # header reads -β₃; beta_3_drainage is stored positive, shown as-is
            {"col": "beta_3_drainage",         "fmt": "fixed", "dp": 3},
            {"col": "LCSC_percent",            "fmt": "fixed", "dp": 3},
            {"col": "R2",                      "fmt": "fixed", "dp": 3},
        ],
    },
    {
        "id": "paper1/Table2",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table2",
        "caption": "Paper 1 - mean monthly head-space water balance (Script 16)",
        "sources": {"wb": "outputs/16_water_balance/16_water_bal_table.csv"},
        "rows": {"source": "wb"},
        "header": ["Cluster", "Recharge", "Atm. draw", "Drainage", "Total loss",
                   "Residual", "Drain % / AET %"],   # J-46: actual ET is AET (D-365 Note)
        "columns": [
            {"col": "Label", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            # 2026-11-17 (T-213, D-334): Model B's columns (Script 16 1.14.0); Martin (review Q2): the C4 drainage
            # and split cells print a dash, because Model B does not identify C4's beta_3 (p = 0.45)
            {"col": "Recharge_B_m_month",   "fmt": "fixed", "dp": 3},
            {"col": "ET_draw_B_m_month",    "fmt": "fixed", "dp": 3},
            # 2026-11-22 (Martin): C4 prints drainage BY DIFFERENCE (recharge - atmospheric draw), marked †
            {"col": "Drainage_B_m_month",   "fmt": "fixed", "dp": 3, "unless": {"Cluster": ["4"]},
             "else": {"fmt": "template", "template": "{Drainage_bydiff_B_m_month:.3f}†"}},
            {"col": "Total_loss_B_m_month", "fmt": "fixed", "dp": 3},
            # 2026-11-24 (Martin, Paper 1 review): C4's drainage is taken by difference, so its residual is zero BY
            # CONSTRUCTION, not a closure result - it prints a dash, marked †
            {"col": "Residual_B_m_month",   "fmt": "fixed", "dp": 3, "sign": True, "zero_text": "<0.001",
             "unless": {"Cluster": ["4"]}, "else": "—†"},
            {"fmt": "template", "template": "{Drainage_B_pct:.0f} / {ET_B_pct:.0f}", "unless": {"Cluster": ["4"]},
             "else": {"fmt": "template", "template": "{Drainage_bydiff_B_pct:.0f} / {ET_bydiff_B_pct:.0f}†"}},
        ],
    },
    {
        "id": "paper1/Table3",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table3",
        "caption": "Paper 1 - annual volumetric water balance (Script 16)",
        "sources": {"vb": "outputs/16_water_balance/16_water_bal_vol_table.csv"},
        "rows": {"source": "vb"},
        "header": ["Cluster", "P", "Pᵢ", "P_net", "AET", "Pᵢ + AET", "Drainage"],   # T-213 P1-T3: "(mid)" dropped; J-46 AET (D-365 Note); J-54 Pᵢ (D-365, T-234)
        "columns": [
            {"col": "Label", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            # annual mm/yr are whole-mm quantities: integer, as report9 renders them
            {"col": "P_mm_yr",         "fmt": "fixed", "dp": 0},
            {"col": "I_mm_yr",         "fmt": "fixed", "dp": 0},
            {"col": "P_net_mm_yr",     "fmt": "fixed", "dp": 0},
            # Martin (review Q2): the C4 split cells print a dash (beta_3 not identified under Model B)
            # 2026-11-22 (Martin): C4 from the split by difference (Script 16 1.16.0), marked †
            {"col": "ET_mid_mm_yr",    "fmt": "fixed", "dp": 0, "unless": {"Cluster": ["4"]},
             "else": {"fmt": "template", "template": "{ET_bydiff_mm_yr:.0f}†"}},
            {"col": "ET_total_mid_mm_yr", "fmt": "fixed", "dp": 0, "unless": {"Cluster": ["4"]},
             "else": {"fmt": "template", "template": "{ET_total_bydiff_mm_yr:.0f}†"}},   # D-262: I + ET
            {"col": "Drain_mid_mm_yr", "fmt": "fixed", "dp": 0, "unless": {"Cluster": ["4"]},
             "else": {"fmt": "template", "template": "{Drain_bydiff_mm_yr:.0f}†"}},
        ],
    },
    # paper1_si/S12_3 retired 2026-11-23 (J-29, T-226, changelog 2026-11-23i): PAPER1_SI_methods v1_43 moved S12 to
    # Paper C's SI (Hollingham 2026f, S1), whose Table S1 carries these parameters as number fields (D-219).
    {
        "id": "paper1/Table4",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table4",
        "caption": "Paper 1 - specific yield by cluster, WTF method (Script 17)",
        # one row per cluster (the uncorrected base rows); the corrected WTF
        # median for C4/C5 is joined from the same CSV's `(corrected)` rows.
        "sources": {"sy": "outputs/17_wtf_specific_yield/17_wtf_01_sy_estimates.csv"},
        "rows": {"source": "sy", "filter": {"Corrected": "False"}},
        # 2026-11-18 (J-19): the ODT header reads Sₐ since T-01 (D-335 pass); the config followed it here.
        "header": ["Cluster", "Sy assumed", "Sₐ WTF median (uncorr.)",
                   "Sₐ WTF median (corrected)"],
        "columns": [
            # 2026-11-29 (Paper 1 v1_124): the four-group partition (D-348) labels the Western Dune C3o and C3f;
            # the patterns take the letter, and the corrected rows are C4 and C3f
            {"col": "Cluster", "fmt": "text", "re": [r"^(C\d[of]?) \(([^)]+)\)$", r"\1 \2"]},
            {"col": "Sy_assumed",      "fmt": "fixed", "dp": 2},   # the assumed constants, as published
            {"col": "Sy_event_median", "fmt": "fixed", "dp": 3},
            {"lookup": {"source": "sy", "key": "Cluster", "col": "Sy_event_median",
                        "where": {"Corrected": "True"},
                        "key_re": r"^(C\d[of]? \([^)]+\))"},
             "fmt": "fixed", "dp": 3,
             "when": {"Cluster": ["C4 (Main Forest)", "C3f (Western Dune, forest)"]}, "else": "—"},
        ],
    },
    # 2026-10-08 (D-244): paper1/Table5 (the TLM/SSM benchmark summary) moved to Paper M as paperM/Table1.
    {
        "id": "paperM/Table1",
        "doc": "docs/papers/paper_M/PaperM_v*.odt",
        "table_name": "Table1",
        "caption": "Paper M - free-running skill of the TLM, the fixed floor (depth, MHW) and the fitted floor, by well set (Script 08)",
        # 2026-12-03 (J-40, D-362): rows are well sets, not clusters (utils/well_sets.py). The coastal forest is the
        # named set of five; the two boundary forest wells (NW11, WMC3) are in All wells only, so the rows do not sum.
        # 2026-12-10 (Paper M v1_71; Martin: "a table which describes how accurate their NSE ratings are for the
        # different models"): all three models, the fixed floor at both of its depths. The depth itself is a field in
        # the caption, not a number in the header.
        "sources": {"nse": "outputs/08_model_benchmarking/08_wellset_nse_medians.csv"},
        "rows": {"source": "nse", "filter": {"well_set": ["open_dune", "coastal_forest", "main_forest", "all"]},
                 "order": {"col": "well_set", "values": ["open_dune", "coastal_forest", "main_forest", "all"]}},
        # 2026-12-21 (Paper M v1_119; Martin: "fit the pure water budget model as well", "approve all three, push
        # both and build v1_119"): the water budget (the TLM without its constant) after n, its n+ last.
        # 2026-12-22 (Paper M v1_126; Martin: "approve the six water-budget changes"): the water budget is set aside
        # in the Results opening and leaves the table.
        # 2026-12-28g (D-389; Martin: the counts "set underneath the TLM depth and MHW and fitted ... as if there was a
        # subtable"): two header rows (table_gen 1.17.0) - "Median NSE" and "Wells with NSE > 0" each span four model
        # columns, Well set and n span both rows - and one count per cell.
        "header_rows": [["Well set", "n", "Median NSE", None, None, None, "Wells with NSE > 0", None, None, None]],
        "header": [None, None, "TLM", "Fixed floor, depth", "Fixed floor, MHW", "Fitted floor",
                   "TLM", "Depth", "MHW", "Fitted"],
        "columns": [
            {"col": "well_set", "fmt": "map", "map": {
                "open_dune": "Open dune", "coastal_forest": "Coastal forest",
                "main_forest": "Main forest", "all": "All wells"}},
            {"col": "n",                   "fmt": "int"},
            {"col": "median_TLM_NSE",      "fmt": "fixed", "dp": 3},
            {"col": "median_ModelA_NSE",   "fmt": "fixed", "dp": 3},
            {"col": "median_MHW_NSE",      "fmt": "fixed", "dp": 3},
            {"col": "median_ModelB_NSE",   "fmt": "fixed", "dp": 3},
            {"col": "positive_TLM_NSE",    "fmt": "int"},
            {"col": "positive_ModelA_NSE", "fmt": "int"},
            {"col": "positive_MHW_NSE",    "fmt": "int"},
            {"col": "positive_ModelB_NSE", "fmt": "int"},
        ],
    },
    # 2026-12-20 (Paper M v1_107; Martin: "approve the restructure"): Paper M's data-sources table, Table 1 of the
    # paper. The periods and counts are Script 48 1.27.0's 48_09 (read from the scripts that load each record); the
    # labels and roles are fixed here, by source_id.
    {
        "id": "paperM/TableSources",
        "doc": "docs/papers/paper_M/PaperM_v*.odt",
        "table_name": "TableSources",
        "caption": "Paper M - the records used: period and wells, by source (Script 48 48_09)",
        "sources": {"ds": "outputs/48_pastas_crosscheck/48_09_data_sources.csv",
                    "rn44": "outputs/44_ranwell_hindcast/44_report_numbers.csv"},   # 1.57.0: the Ranwell pairings
        "rows": {"source": "ds",
                 "order": {"col": "source_id", "values": ["dipwells", "raf_valley_monthly", "midas_hourly", "ccw",
                                                          "ranwell", "dgps", "lidar", "ukcp18"]}},
        "header": ["Source", "Record", "Period", "Wells", "Used for"],
        "columns": [
            {"col": "source_id", "fmt": "map", "map": {
                "dipwells": "Dipwell network",
                "raf_valley_monthly": "RAF Valley (Met Office)",
                "midas_hourly": "RAF Valley, MIDAS Open hourly weather (Met Office)",
                "ccw": "Countryside Council for Wales",
                "ranwell": "Ranwell (1959)",
                "dgps": "Differential-GPS survey",
                "lidar": "LiDAR terrain model (Natural Resources Wales and the Welsh Government)",  # Martin, card 10 (2026-12-26g): as the Acknowledgements
                "ukcp18": "UKCP18 probabilistic projections (Met Office Hadley Centre, 2018)"}},  # D-382, Martin 2026-12-21
            {"col": "source_id", "fmt": "map", "map": {
                "dipwells": "Water levels, read at the end of each month",
                "raf_valley_monthly": "Monthly rainfall and temperature; Thornthwaite PET",
                "midas_hourly": "Wind, humidity and radiation; Penman–Monteith PET",
                "ccw": "Monthly water levels at wells the network still reads",
                "ranwell": "Monthly water levels at slack sites, positions approximate",
                "dgps": "Ground elevation at the wells",
                "lidar": "Ground elevation at the other wells; the site hillshade",
                "ukcp18": "Seasonal changes in rainfall and temperature, RCP8.5; humidity and radiation for the Penman–Monteith comparison"}},  # D-382: PET computed from projected temperature; 2026-12-27i (B4): the humidity and radiation of Section 3.7's comparison
            {"col": "period", "fmt": "text"},
            {"col": "count", "fmt": "text"},
            {"col": "source_id", "fmt": "map",
             # 1.57.0 (changelog 2026-12-28j; Martin 2026-12-28: "... Unless you want to put that in the used for section,
             # the 11 wells."): the Ranwell row names the same-basin pairings Script 44 scores (Table C1), read from its
             # report key, never typed; the Wells cell stays "3 sites" (what the source holds)
             "params": {"npair": {"source": "rn44", "param": "ranwell_hindcast_n_pairings", "key": "key", "col": "value"}},
             "map": {
                "dipwells": "Every fit, from January 2010, and every test; the 2005–09 readings serve the gap-fill test (Section 3.7) and the 2005–09 hindcast (Section 4.7.1)",  # 1.58.0 (changelog 2026-12-28l item G; Martin 2026-12-29, the 2005-09 hindcast approved): "and the 2005–09 hindcast (Section 4.7.1)"; the years stay typed, as before (Script 39b writes the window as months, not a year key); Martin, Paper M v1_109 edit (2026-12-20); 2026-12-28b (D-389): Section 3.6 -> 3.7, the shared fitting subsection 3.4 inserted
                "raf_valley_monthly": "The forcing of every model and both hindcasts",
                "midas_hourly": "The check on the PET method (Section 4.7); the PET panel of Figure 4; the Penman–Monteith projections (Section 4.8, Figure 14)",  # 2026-12-27i (B4); 2026-12-28a (Gemini e2: Figure 4's top panel plots Penman–Monteith PET)
                "ccw": "The drier-period hindcast (Sections 3.6 and 4.4)",  # 2026-12-28b (D-389): 3.5 -> 3.6  # 2026-12-27i (B1): 84 months, not a decade
                "ranwell": "The seasons hindcast, at {npair:.0f} pairings with modern wells (Sections 3.6 and 4.4)",
                "dgps": "The floor at mean high water (Section 3.2)",  # v1_119: the fixed floor is Section 3.2
                "lidar": "The floor at mean high water, the site map and the LiDAR check (Sections 3.2 and 4.7)",  # v1_124: Table 1 now precedes the figures
                "ukcp18": "The projections (Sections 3.8 and 4.8)"}},  # 2026-12-28b (D-389): 3.7 -> 3.8
        ],
    },
    {
        "id": "paperM/Table3",
        "doc": "docs/papers/paper_M/PaperM_v*.odt",
        "table_name": "Table3",
        "caption": "Paper M - the three models' coefficients, by well set (Script 48 48_06; Script 50a for N_β3, the record for a stable β₃; D-388)",
        # 2026-12-10 (Paper M v1_71; Martin: "Add the coefficients for the fixed floor and the TLM"): transposed,
        # one table column per well set and one row per model coefficient; per-well medians (Script 48 1.17.0).
        # The drainage share and the mean-reversion times leave with Paper M's Section 6 (v1_71).
        "sources": {"ws": "outputs/48_pastas_crosscheck/48_06_wellset_summary.csv",
                    "r50": "outputs/50a_record_length/50a_report_numbers.csv",
                    "r48": "outputs/48_pastas_crosscheck/48_report_numbers.csv"},
        "rows": {"source": "ws", "filter": {"well_set": ["open_dune", "coastal_forest", "main_forest", "all"]},
                 "order": {"col": "well_set", "values": ["open_dune", "coastal_forest", "main_forest", "all"]}},
        "transpose": True,
        # 2026-12-28b (D-389; Martin's card 19 on the external review of PaperM_JoH v1_14): each set's n in the header,
        # read from Script 48's wellset_n_* (table_gen 1.16.0 header specs); in the ODT the n is a field.
        "header": ["Model and coefficient"] + [
            # 2026-12-28g (D-389; review of PaperM_JoH v1_19, item 4a): no-break spaces, so "(n = 66)" never splits
            {"fmt": "template", "template": lab + " (n\u00a0=\u00a0{n:.0f})",
             "params": {"n": {"source": "r48", "param": "wellset_n_" + ws}}}
            for lab, ws in (("Open dune", "open_dune"), ("Coastal forest", "coastal_forest"),
                            ("Main forest", "main_forest"), ("All wells", "all"))],
        "columns": [
            # 2026-12-17 (audit A7(a); Script 48 1.23.0): the main forest is a range over its wells, never a median
            # (Paper M Section 5.2); the fitted floor's beta_3 and N_β3 are not quoted there.
            {"label": "Fitted floor: β₁", "col": "beta_1_B", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_1_B_min:.3f} to {beta_1_B_max:.3f}"}},
            {"label": "Fitted floor: β₂", "col": "beta_2_B", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_2_B_min:.3f} to {beta_2_B_max:.3f}"}},
            {"label": "Fitted floor: β₃", "col": "beta_3_B", "fmt": "fixed", "dp": 3, "unless": {"well_set": ["main_forest"]}, "else": "—"},
            # 2026-12-22 (Paper M v1_125; Martin: "approve both, add the recession rows"; Script 48 1.38.0): the
            # recession time -1/ln(1 - beta_3), per well, median over the set; not quoted under the main forest.
            {"label": "Fitted floor: response time (months)", "col": "recession_B_months", "fmt": "fixed", "dp": 1,
             "unless": {"well_set": ["main_forest"]}, "else": "—"},
            {"label": "Fitted floor: Nβ3 (months)",  # 2026-12-28a (D-388): N with ONE true subscript span "β3" in the ODT (odt_edit.subscript; Martin: the 3 is not double-subscripted); the label is its joined text
              "fmt": "template", "template": "{b:.0f}",
             "params": {"b": {"source": "r50", "param": "reclen_stable_length_months_B_median_{well_set}"}},
             "unless": {"well_set": ["main_forest"]}, "else": "—"},
            {"label": "Fixed floor: β₁", "col": "beta_1_A", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_1_A_min:.3f} to {beta_1_A_max:.3f}"}},
            {"label": "Fixed floor: β₂", "col": "beta_2_A", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_2_A_min:.3f} to {beta_2_A_max:.3f}"}},
            {"label": "Fixed floor: β₃", "col": "beta_3_A", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_3_A_min:.3f} to {beta_3_A_max:.3f}"}},
            {"label": "Fixed floor: response time (months)", "col": "recession_A_months", "fmt": "fixed", "dp": 1,
             "unless": {"well_set": ["main_forest"]}, "else": "—"},
            {"label": "TLM: β₁", "col": "beta_1_T", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_1_T_min:.3f} to {beta_1_T_max:.3f}"}},
            {"label": "TLM: β₂", "col": "beta_2_T", "fmt": "fixed", "dp": 3,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{beta_2_T_min:.3f} to {beta_2_T_max:.3f}"}},
            {"label": "TLM: α₀ (mm)", "col": "alpha_T_mm", "fmt": "fixed", "dp": 0,
             "unless": {"well_set": ["main_forest"]},
             "else": {"fmt": "template", "template": "{alpha_T_mm_min:.0f} to {alpha_T_mm_max:.0f}"}},
        ],
    },
    {
        # 2026-12-28b (D-389; Martin's card 14 on the external review of PaperM_JoH v1_14: "Appendix table of the 14
        # orderings and signs of Section 4.7.4"): Script 48b's verdict rows that carry ordering_holds, in CSV order.
        "id": "paperM/TableB1",
        "doc": "docs/papers/paper_M/PaperM_v*.odt",
        "table_name": "TableB1",
        "caption": "Paper M - the orderings and signs re-tested with Pastas's own coefficients (Script 48b 50_68)",
        "sources": {"v": "outputs/48b_pastas_robustness/50_68_pastas_verdicts.csv"},
        "rows": {"source": "v", "require": ["ordering_holds"]},
        "header": ["Ordering or sign", "Compared with", "Its value", "Pastas", "Holds"],
        "columns": [
            {"col": "quantity", "fmt": "map", "map": {
                "split NSE fwd: Pastas above the fixed floor at 3.7 m": "Split, forward: Pastas’s NSE above the fixed floor’s",
                "split NSE rev: Pastas above the fixed floor at 3.7 m": "Split, reverse: Pastas’s NSE above the fixed floor’s",
                "1989-96 open ground: Pastas bias positive (too high)": "Hindcast, open ground: Pastas’s bias positive (too high)",
                "1989-96 open ground: Pastas NSE positive": "Hindcast, open ground: Pastas’s NSE positive",
                "1989-96 open ground: Pastas NSE above the fixed floor at 3.7 m": "Hindcast, open ground: Pastas’s NSE above the fixed floor’s",
                "1989-96 nw11: fixed floor at mean high water above Pastas": "Hindcast, NW11: the fixed floor at MHW scores above Pastas",
                "1989-96 nw11: bias sign unchanged": "Hindcast, NW11: sign of the bias unchanged",
                "1989-96 nw13: bias sign unchanged": "Hindcast, NW13: sign of the bias unchanged",
                "1989-96 nw9: bias sign unchanged": "Hindcast, NW9: sign of the bias unchanged",
                "1989-96 wmc3: fixed floor at mean high water above Pastas": "Hindcast, WMC3: the fixed floor at MHW scores above Pastas",
                "1989-96 wmc3: bias sign unchanged": "Hindcast, WMC3: sign of the bias unchanged",
                "summer fall 2050s: Pastas below the fixed floor": "Projection, 2050s: Pastas’s summer fall below the fixed floor’s",
                "summer fall 2080s: Pastas below the fixed floor": "Projection, 2080s: Pastas’s summer fall below the fixed floor’s",
                "summer fall: positive, and growing epoch on epoch": "Projection: summer fall positive, and larger in the 2080s than the 2050s"}},
            {"col": "quantity", "fmt": "map", "map": {
                "split NSE fwd: Pastas above the fixed floor at 3.7 m": "Fixed floor",
                "split NSE rev: Pastas above the fixed floor at 3.7 m": "Fixed floor",
                "1989-96 open ground: Pastas bias positive (too high)": "—",
                "1989-96 open ground: Pastas NSE positive": "—",
                "1989-96 open ground: Pastas NSE above the fixed floor at 3.7 m": "Fixed floor",
                "1989-96 nw11: fixed floor at mean high water above Pastas": "Fixed floor, MHW",
                "1989-96 nw11: bias sign unchanged": "Fitted floor",
                "1989-96 nw13: bias sign unchanged": "Fitted floor",
                "1989-96 nw9: bias sign unchanged": "Fitted floor",
                "1989-96 wmc3: fixed floor at mean high water above Pastas": "Fixed floor, MHW",
                "1989-96 wmc3: bias sign unchanged": "Fitted floor",
                "summer fall 2050s: Pastas below the fixed floor": "Fixed floor",
                "summer fall 2080s: Pastas below the fixed floor": "Fixed floor",
                "summer fall: positive, and growing epoch on epoch": "—"}},
            {"col": "fitted_floor", "fmt": "fixed", "dp": 2, "re": ["^$", "—"]},
            {"col": "pastas", "fmt": "fixed", "dp": 2, "re": ["^$", "—"]},
            {"col": "ordering_holds", "fmt": "map", "map": {"True": "yes", "False": "no"}},
        ],
    },
    {
        # 2026-12-28b (D-389; Martin's card 13: "Appendix table of the 11 Ranwell same-basin pairings, from the existing
        # CSV"): Script 44's per-pairing metrics, in CSV order (site, then distance).
        "id": "paperM/TableC1",
        "doc": "docs/papers/paper_M/PaperM_v*.odt",
        "table_name": "TableC1",
        "caption": "Paper M - Ranwell's 1951-53 seasons at every same-basin pairing (Script 44 44_04)",
        "sources": {"h": "outputs/44_ranwell_hindcast/44_04_hindcast_metrics.csv"},
        "rows": {"source": "h"},
        "header": ["Site", "Well", "Distance (m)", "Headline", "Fitted floor", "Fixed floor", "Fixed floor, MHW"],
        "columns": [
            {"fmt": "template", "template": "{site_no}, {sketch_slack}",
             "re": [["PL$", "Penlon slack"], ["CG$", "Clwt Gwlyb"], ["AS$", "the coastal slack"]]},
            {"col": "well", "fmt": "text", "case": "upper"},
            {"col": "dist_m", "fmt": "fixed", "dp": 0},
            {"col": "headline", "fmt": "map", "map": {"True": "yes", "False": ""}},
            {"col": "nse_after_offset_modelB", "fmt": "fixed", "dp": 2},
            {"col": "nse_after_offset", "fmt": "fixed", "dp": 2},
            {"col": "nse_after_offset_mhw", "fmt": "fixed", "dp": 2},
        ],
    },
    # paperM/Table2 retired 2026-12-10: Paper M v1_71 drops Section 6 (the drainage share); Martin's v1_71 mapping.
    # paperM/Table3 retired 2026-10-28: D-279 (Paper M v1_27) moved the table to the Methods Supplement; no Table3 exists in Paper M since.
    {
        "id": "paper1/Table6",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table6",
        "caption": "Paper 1 - per-well SSM coefficient ranges by cluster (Script 07)",
        "sources": {"cr": "outputs/07_spatial_coefficients/07_coeff_05_cluster_ranges.csv"},
        "rows": {"source": "cr"},
        "header": ["Cluster", "β₁ range", "β₂ range", "β₃ range"],
        "columns": [
            {"col": "Cluster", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            {"fmt": "template", "template": "{beta_1_recharge_min:.3f}–{beta_1_recharge_max:.3f}"},
            {"fmt": "template", "template": "{beta_2_atmospheric_draw_min:.3f}–{beta_2_atmospheric_draw_max:.3f}"},
            {"fmt": "template", "template": "{beta_3_drainage_min:.3f}–{beta_3_drainage_max:.3f}"},
        ],
    },
    {
        # 2026-11-28 (Martin: "use June -sept as the minima", "shouldnt it be the post 2010 record?"): Paper 1 §4.11 v1_116.
        # Script 26d (was Script 14's April-September minimum over 2005-2026): per-well OLS medians over 2010-2025 and
        # without the lowest and highest spring years (2012, 2024), groups on cluster-level wells, network last.
        "id": "paper1/Table7",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table7",
        "caption": "Paper 1 - spring level, summer minimum and gap since 2010, by group (Script 26d)",
        "sources": {"t": "outputs/26d_spring_summer_gap/26d_table.csv"},
        "rows": {"source": "t"},
        "header": ["Group", "Wells", "Spring", "Summer min.", "Gap", "Spring", "Summer min.", "Gap"],
        "columns": [
            {"col": "label", "fmt": "text", "re": [r"^(C\d[of]?) \(([^)]+)\)$", r"\1 \2"]},
            {"col": "n_wells", "fmt": "int"},
            {"col": "spring_mm_yr", "fmt": "fixed", "dp": 1, "sign": True},
            {"col": "summer_min_mm_yr", "fmt": "fixed", "dp": 1, "sign": True},
            {"col": "gap_mm_yr", "fmt": "fixed", "dp": 1, "sign": True},
            {"col": "spring_mm_yr_without", "fmt": "fixed", "dp": 1, "sign": True},
            {"col": "summer_min_mm_yr_without", "fmt": "fixed", "dp": 1, "sign": True},
            {"col": "gap_mm_yr_without", "fmt": "fixed", "dp": 1, "sign": True},
        ],
    },
    {
        "id": "paper1/Table8",
        "doc": "docs/papers/paper_1/Paper1_v*.odt",
        "table_name": "Table8",
        "caption": "Paper 1 - within-forest spatial predictors of SSM coefficients (Script 10c)",
        "sources": {"fz": "outputs/10c_forest_zone_analysis/10c_forest_zone_correlations.csv"},
        "rows": {"source": "fz", "require": ["r_vs_Elevation"]},
        "header": ["Coefficient", "vs Elevation", "vs Dist. from ridge", "vs Easting"],
        "columns": [
            {"col": "Coefficient", "fmt": "map", "map": {
                "β₁_recharge": "β₁ recharge",
                "β₂_atm_draw": "β₂ atm. draw",
                "β₃_drainage": "β₃ drainage"}},
            {"fmt": "val_p", "cols": ["r_vs_Elevation", "p_vs_Elevation"], "dp": 3},
            {"fmt": "val_p", "cols": ["r_vs_Dist_from_ridge", "p_vs_Dist_from_ridge"], "dp": 3},
            {"fmt": "val_p", "cols": ["r_vs_Easting", "p_vs_Easting"], "dp": 3},
        ],
    },
    {
        "id": "summary/Table1",
        "doc": "docs/academic_summaries/academic_Summary_v*.odt",
        "table_name": "Table1",
        "caption": "Academic Summary - cluster SSM coefficients (Script 03)",
        "sources": {"co": "outputs/03_state_space_model/03_03_cluster_mechanistic_coefficients.csv",
                    "nw": "outputs/07_spatial_coefficients/07_coeff_05_cluster_ranges.csv"},
        "rows": {"source": "co"},
        "header": ["Zone", "n", "β₁ recharge", "β₂ atm. draw", "β₃ drainage", "LCSC"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "map", "map": {
                "C1 (Lake Edge)": "C1 Lake Edge", "C2 (Dune)": "C2 Dune",
                "C3o (Western Dune, open)": "C3o W. Dune, open",
                "C4 (Main Forest)": "C4 Main Forest",
                "C3f (Western Dune, forest)": "C3f W. Dune, forest"}},
            {"lookup": {"source": "nw", "key": "Cluster", "skey": "Cluster_ID", "col": "n"}, "fmt": "int"},
            {"col": "beta_1_recharge",         "fmt": "fixed", "dp": 3},
            {"col": "beta_2_atmospheric_draw", "fmt": "fixed", "dp": 3},
            {"col": "beta_3_drainage",         "fmt": "fixed", "dp": 3},
            # the Summary shows LCSC as a fraction, not a percent
            {"col": "LCSC_percent",            "fmt": "fixed", "dp": 3, "scale": 0.01},
        ],
    },
    {
        # Moved from report10 (Table 1, §5.8.2) to report9 §4.12.1 on 2026-09-24 (T-85: a
        # results table lived only in the Discussion). Inserted with odt_edit.insert_table,
        # styled from Table7; the fourth column carries the source's mechanism_type.
        "id": "report9/Table25",
        "doc": 9,
        "table_name": "TableFooting",
        "caption": "Table 25 - driver footing: site-mean equivalent depth, share of coastal retreat and character (Script 37b)",
        "sources": {"df": "outputs/37b_driver_footing/37b_driver_footing.csv"},
        # the five drivers the table shows, in published order; slr and the two
        # scrape sub-rows are dropped (the net scrape is shown).
        "rows": {"source": "df",
                 "filter": {"component": ["climate", "coast_erosion", "scrape_net",
                                          "clearfell", "broadleaf"]},
                 "order": {"col": "component",
                           "values": ["climate", "coast_erosion", "scrape_net",
                                      "clearfell", "broadleaf"]}},
        "header": ["Driver", "Equivalent depth (site-mean, 20 yr)",
                   "Relative to coastal retreat", "Character"],
        "columns": [
            {"col": "component", "fmt": "map", "map": {
                "climate": "Unexplained (uniform)", "coast_erosion": "Coastal retreat",
                "scrape_net": "Dune scrape (net)", "clearfell": "Clearfell (relief)",
                "broadleaf": "Broadleaf restock"}},
            {"col": "equivalent_depth_site_mean_mm", "fmt": "fixed", "dp": 0,
             "sign": True, "re": [r"$", " mm"]},
            # share of coastal retreat; the relief (a gain) shown "+N%" as published,
            # same-direction losses unsigned (plus_if on gain_or_loss; D-132)
            {"col": "pct_of_coast", "fmt": "fixed", "dp": 0,
             "plus_if": {"gain_or_loss": "gain"}, "re": [r"$", "%"]},
            {"col": "mechanism_type", "fmt": "text"},
        ],
    },
    {
        "id": "paper2/Table1",
        "doc": "docs/papers/paper_2/Hollingham_2026_Paper2_amended_v*.odt",
        "table_name": "Table1",
        "caption": "Paper 2 - ANCOVA-BACI clearfell and scraping steps by control and zone (Script 10a)",
        # same joined grid as report9 Table 1.7 (10a_01), minus the Sig column
        "sources": {"anc": "outputs/10_clearfell_baci/10a_01_ancova_comparison_table.csv"},
        "rows": {"source": "anc",
                 "filter": {"Control": ["Forest", "Climate", "Combined"]}},   # FarField not shown
        # D-240: clearfell CI and p are the autocorrelation-robust (Newey-West) values
        "header": ["Control", "Zone", "Clearfell step (m)", "95% CI, robust", "p, robust",
                   "Scraping step (m)", "Scraping p (OLS)", "R²", "n"],
        "columns": [
            {"col": "Control", "fmt": "text"},
            {"col": "Zone",    "fmt": "text"},
            {"col": "Clearfell_step_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"fmt": "ci", "cols": ["Clearfell_CI_lo_hac_m", "Clearfell_CI_hi_hac_m"], "dp": 3, "sign": True},
            {"col": "Clearfell_p_hac",   "fmt": "pvalue", "dp": 3},
            {"col": "Scraping_step_m", "fmt": "fixed", "dp": 3, "sign": True},
            {"col": "Scraping_p",    "fmt": "pvalue", "dp": 3},
            {"col": "R2",            "fmt": "fixed", "dp": 3},
            {"col": "N",             "fmt": "int"},
        ],
    },
    # 2026-12-03 (J-39, D-357(2); Martin 08:30Z / 08:53Z / 09:15Z): Paper 2 Table 2, the designed-trial table (§5.2.4).
    # Upper part (Table2): one row per design, blocks x after-period x baseline, on the whole pre-felling noise, blocks
    # keeping 80% of the gain; lower part (Table3): the share of the full effect by block size. Source: Script 10a 1.31.0.
    {
        "id": "paper2/Table2",
        "doc": "docs/papers/paper_2/Hollingham_2026_Paper2_amended_v*.odt",
        "table_name": "Table2",
        "caption": "Paper 2 - smallest step a felling trial could detect, by blocks, after-period and baseline (Script 10a)",
        "sources": {"td": "outputs/10_clearfell_baci/10a_18_trial_design_table.csv"},
        "rows": {"source": "td",
                 "filter": {"noise_basis": "pre_felling", "block": "keep80",
                            "blocks_k": ["1", "2", "3", "6"], "baseline_years": ["2", "5", "10"],
                            "after_years": ["3", "10"]},
                 "order": {"col": "blocks_k", "values": ["1", "2", "3", "6"]}},
        "header": ["Felled blocks", "After (years)", "Baseline (years)", "Step detectable at the wells (m)",
                   "Full effect, 70 ha blocks (m)"],
        "columns": [
            {"col": "blocks_k", "fmt": "int"},
            {"col": "after_years", "fmt": "int"},
            {"col": "baseline_years", "fmt": "int"},
            {"col": "mds_at_wells_m", "fmt": "fixed", "dp": 2},
            {"col": "full_effect_detectable_m", "fmt": "fixed", "dp": 2},
        ],
    },
    {
        "id": "paper2/Table3",
        "doc": "docs/papers/paper_2/Hollingham_2026_Paper2_amended_v*.odt",
        "table_name": "Table3",
        "caption": "Paper 2 - Table 2, lower part: the share of the full felling effect reaching the wells, by block size (Scripts 10a, 20)",
        "sources": {"td": "outputs/10_clearfell_baci/10a_18_trial_design_table.csv"},
        "rows": {"source": "td",
                 "filter": {"noise_basis": "pre_felling", "blocks_k": "1", "baseline_years": "5", "after_years": "3"},
                 "order": {"col": "block", "values": ["2017", "keep50", "keep80", "keep90"]}},
        "header": ["Block", "Area (ha)", "Share of the full effect at the centre",
                   "Full effect detectable, one block, 5 + 3 years (m)"],
        "columns": [
            {"col": "block", "fmt": "map", "map": {"2017": "2017 felling", "keep50": "keeps half",
                                                    "keep80": "keeps 80%", "keep90": "keeps 90%"}},
            {"col": "block_area_ha", "fmt": "fixed", "dp": 1},
            {"col": "share_at_centre", "fmt": "fixed", "dp": 2},
            {"col": "full_effect_detectable_m", "fmt": "fixed", "dp": 2},
        ],
    },
    # 2026-11-18 (J-19, T-110, D-334): paper1/Table7 (the per-cluster drainage decay half-life) removed.
    # A recession time at a fixed floor is not a finding under D-334, and Script 18's CSV had moved to
    # Model B's beta_3, so the published Model A values read as drift. Paper 1 now cites Hollingham (2026c)
    # Table 3 for the per-cluster mean-reversion times; the per-well map stays as Paper 1 Figure 14.
    # paper1/Table9 retired 2026-11-24 (Martin, Paper 1 review: "Coastal material, move it"): Paper 1 v1_110 drops
    # §4.11 and its Table 7; the cluster decomposition is Paper C's (Hollingham 2026f), from the same Script 25 CSV.
    {
        "id": "report9/Table16",
        "doc": 9,
        "table_name": "Table16",
        "caption": "Table 1.35 \u2014 per-cluster P_flood summary across the 88-well classified network (Script 11b)",
        "sources": {"pf": "outputs/11b_spatial_thresholds/11b_06_pflood_cluster_summary.csv"},
        "rows": {"source": "pf"},
        "header": ["Cluster", "n", "P_flood range (mm)", "Median (mm)", "m_P"],
        "columns": [
            {"col": "Cluster_Label", "fmt": "text", "re": [r"^(C\d) \(([^)]+)\)$", r"\1 \2"]},
            {"col": "n", "fmt": "int"},
            # min-max with an en dash and thousands separators ("692\u20131,200")
            {"fmt": "template", "template": "{pflood_min:,.0f}\u2013{pflood_max:,.0f}"},
            {"fmt": "template", "template": "{pflood_median:,.0f}"},
            {"col": "m_P", "fmt": "fixed", "dp": 2},
        ],
    },
]


def by_id(table_id: str) -> dict:
    for t in TABLES:
        if t["id"] == table_id:
            return t
    raise KeyError(table_id)
