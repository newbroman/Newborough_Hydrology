"""
19_spatial_groundwater.py — Spatial groundwater analysis: writes the self-contained interactive scenario viewer (scenario_viewer.html).
=========================
Spatial Groundwater Analysis — Newborough Warren 2005-2026
Hollingham (2026)

Reads pipeline intermediates and writes a single self-contained interactive
HTML file: scenario_viewer.html

Physical constants (values are not restated here — read them at source):
    K                     config.DRAWDOWN_K_MDAY (Betson et al. 2002)
    Forest interception   config.FOREST_INTERCEPTION (Freeman 2008, Corsican pine)
    Broadleaf interception config.BROADLEAF_INTERCEPTION (Komatsu et al. 2011,
                          deciduous annual mean)
    Sy floor / defaults   module constants SY_FLOOR / SY_DEFAULTS below
    Wells excluded from the viewer's well table  module constant EXCLUDE_WELLS below
                          (ceh12 bedrock; ceh15 forest slack edge). The water table itself
                          is Script 01b's, whose well set and anchors it keeps (ceh15 held at
                          its seasonal mean, ceh12 as 01b's ridge-well anchor).
    Water table (head, depth) config.VIEWER_KRIG_* : Script 01b's kriging weights on a grid
    Ridge mask threshold  module constant RIDGE_MASK_THRESHOLD below
                          (matches the map_utils.add_idw_surface default)

Usage:
    python 19_spatial_groundwater.py
    python 19_spatial_groundwater.py --out /path/to/custom.html
"""

__version__ = "2.45.3"  # 2026-12-26 (changelog 2026-12-26c; Martin 2026-12-26, approved draft Script21_thinning_refresh_draft_2026-12-26 C-4, C-8, C-9 and Q5): the viewer's thinning button reads "Forest thinning (50% of canopy)", was "(50%, at most half)"; the scenario note "Thinning returns a share in proportion to the canopy removed (half assumed)", was "at most half"; the thinning preset note "a share of the clearfell\u2019s return in proportion to the canopy removed ..., C3f wells only; the gain shrinks as the remaining trees recover", was "at most half ... an upper bound". The thinning share is f * config.THINNING_FRACTION in the preset, the page's thinning_si_c5 and thinning_f_pct, not a literal / 2.0 or 50 * f (0.5, no value moves). Page text only; no CSV changes. Was "2.45.2"  # 2026-12-25 (D-357; Martin, coordinator page 2026-12-25, "Estimated" over "Measured" for the clearfell preset): the Clearfell preset note's last "measured" goes too: "the estimated step is in October\u2013March only" (was "the measured step"). Page text only; no CSV changes. Was "2.45.1"  # 2026-12-25 (D-357; Martin, coordinator page 2026-12-25: "Change both to \"Estimated\" / \"the estimated result\", as in Script 21"): the Clearfell preset note reads "Clearfell. Estimated: the control-differenced step…" (was "Measured:") and the scenario note "the estimated result is the step at the felled well" (was "the measured result is"). Page text only; no CSV changes. Was "2.45.0"  # 2026-12-25 (D-357 item 9; Martin, coordinator page 2026-12-25: "D-357 wording: Approve all, without the optional clauses"): the Clearfell preset note adds the manual's sentence, "The clearfell itself is an inconclusive trial (Paper 2): its step lies between about {lo} and {hi} m depending on how drift and climate are modelled, so the preset illustrates the mechanism and is not a forecast", the two ends read from 10a_report_numbers.csv (Canopy_clim_Impact_ewma_3_12_post_step, ANCOVA_Forest_Impact_clearfell_step) at 2 dp, as the User Manual's fields render them. Page text only; no CSV changes. Was "2.44.0"  # 2026-12-24 (D-384 web-tools note, card 11; Martin: "web tools should cite the papers, and should say unpublished until the refs are published"): the viewer cites Papers M (model, UKCP18), U (clusters), 1 (kriged head, Sy, interception) and 2 (forestry presets, drawdown), each "Unpublished", and the technical report only for P_flood and the wet-area panel, from tools/self_citations.csv through utils.self_refs; a References list closes the footer; the footer's "Hollingham (2026) — Journal of Hydrology: Regional Studies", which read as published, is gone; the wet-area note points to Paper M Sections 3.7 and 4.8, not report sections. No number moves; the CSVs are unchanged. Was "2.43.0"  # 2026-12-21 (D-382; Martin card r7 "Update, and give it a CSV"): writes SCENARIO_PARAMS to OUT_19_SCENARIO_PRESETS, one row per preset, so the Methods Supplement's preset table is generated (table_gen ms/TableScenarioPresets). Additive. Was "2.42.0"  # 2026-12-04 (D-357, J-41; Martin 2026-12-04 "A: two members (drift_free +0.108; no_drift +0.016, f not estimated)"): the viewer's clearfell text gives the D-357 range, +0.108 m with the pre-felling drift fitted and +0.016 m with no drift term, as a trial the record cannot decide (was "+0.08 m with it fixed" and a DiD); the _anchor_ rows follow clearfell_common 1.19.0 (members drift_free, no_drift; no_drift annual only, no NaN rows). Was "2.41.0"  # 2026-11-28 (Martin: the canopy return divides by (1 - F): a beta_1 fitted under canopy on gross rain is the open-ground beta_1 times (1 - F), so a change of interception from I0 to Is moves recharge by beta_1 P sP (I0 - Is)/(1 - I0); the forecaster's forcing12 follows model_utils 1.17.0). Was "2.40.0"  # 2026-11-27 (D-349 A15, B3, B11): the return fraction calibrated on WMC3's own fit and named in its row; the clearfell anchor range (drift free / drift fixed / drift-free DiD) emitted with the C3f clearfell and thinning means under each member (_anchor_<member> keys); the open-dune end state of a cluster whose Model B beta_3 is not identified (C4) kept but labelled a bound on an unidentified beta_3 in its response, notes, viewer text and a _beta3_identified flag row. Was "2.39.0"  # 2026-11-27 (D-348): cluster means and medians of per-well responses (scenario rows, MSL5 rows, interception bounds, cluster heads, the C3f clearfell spread) from cluster-level wells, SITE rows over every well; loops over CLUSTER_LABELS; viewer and notes name C3o and C3f. Was "2.38.0"  # Hollingham (2026) - 2026-11-20 (T-209; changelog 2026-11-20b). scenario_clearfell_full_return_<well>:
#   all the interception returned at the felled well, Model B, draw unchanged (the f = 1 end of the flux sensitivity),
#   replacing the interception-form diagnostic 2.37.0 removed, which carried the withdrawn Edge-tier multiplier.
# 2.37.0  # Hollingham (2026) - 2026-11-20 (T-209, D-333; changelog 2026-11-20b). The clearfell and thinning
#   are rebuilt on the observed BACI step: the measured result is the 10a step at the felled well (scenario_clearfell_
#   anchor_step_m, not mapped); the clearfell rows and viewer preset are its flux sensitivity, a share f of the
#   interception returned (clearfell_common.clearfell_return_fraction), at C5 wells only (c5_only: no level where
#   beta_3 is not identified), Model B only; thinning returns f/2. The clearfell interception bound is f = 1 on the
#   same terms. The retired interception-form diagnostic at WMC3, the D-333 flags, status columns and count key
#   are gone. Broadleaf, UKCP18 and the end state unchanged.
# 2.36.1  # Hollingham (2026) - 2026-11-19 (J-16, changelog 2026-11-19f). The D-333 withdrawn-key count is
#   emitted as scenario_n_keys_withdrawn_d333_19: Scripts 09b, 19 and 21 each wrote the same name for their own
#   count (1, 11, 32), which number_ledger reads as one quantity with three values. Nothing reads the key.
# 2.36.0  # Hollingham (2026) - 2026-11-12 (D-333, J-9 phase 2b). The clearfell and thinning scenarios
#   (and the clearfell interception bound, which carries the same beta_2 multiplier) are built from a beta_2 multiplier
#   of single-well era refits (the Impact-tier beta_2 multiplier loader of clearfell_common, retired by T-209; the interception-form diagnostic
#   from load_clearfell_b2_multiplier) and are WITHDRAWN under D-333 pending T-209. No value changes: every report key
#   built from them gets config.D333_WITHDRAWN_NOTE appended to its note (Model B and _model_a alike), a count key
#   scenario_n_keys_withdrawn_d333 is written, one warn() names the withdrawn outputs, 19_scenario_summary[_model_a]
#   and 19_scenario_perwell[_model_a] gain a `status` column ("withdrawn (D-333)" on those rows), and the viewer marks
#   the Clearfell and Thinning buttons and their notes as withdrawn. Broadleaf (config profile, not the multiplier),
#   the broadleaf interception bound, the open-dune end state and the UKCP18 rows are not touched.
# 2.35.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). Script 03 1.31.0 puts Model B in
#   03_master_data / 03_03 / 03_15's unsuffixed coefficient columns and Model A in *_model_a. Every read here that
#   meant Model A now reads *_model_a: the per-well b1-b3 (well_A), p3w / b1f-b3f / p3f (03_15), cent_A (03_03) and
#   open_dune_end_state's Model A (03_03). Model B is still built from 03_16 *_B; no Model B result changes.
# 2.34.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). Script 15 1.11.0 fits the depth-dependent
#   sets of 15_05 as Model B (free α). _well_level_ddp now runs each set at its own implied base, 15_05 implied_datum_m
#   (β₃·(h + z) = β₃·(h + DRAINAGE_DATUM) − α; the PET attenuation reads depth below ground, not the datum), never B's
#   β's at DRAINAGE_DATUM. A set whose implied base is not below ground is not used (a reference well falls out, a
#   centroid set is withheld) and counted: scenario_ddp_n_sets_excluded_datum.
# 2.33.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2a). Model B is the forecaster: the
#   baseline rows of 19_scenario_summary.csv / _perwell.csv were the last summary rows on Model A (a one-month rate
#   on the 03_master_data cluster means, rate_one_month_model_a); they are now the sustained level response on Model
#   B like every other row (level_sustained_model_b; zero by construction, on Model B's population, so C4 is
#   withheld), and _well_dh() and the one-month rate are retired. The _model_a and _ddp files and keys stay as the
#   sensitivities (D-332: A's projection sensitivity is stated as B's limitation); the baseline gets no twin row.
#   New count keys scenario_model_b_n_wells_beta3_bound / _not_identified (model_utils 1.14.0 bounds beta_3; a bound
#   fit carries NaN p and is not identified). The scenario viewer loses its form toggle (D-332 retires it): Model B
#   only. The Model A / depth-dependent / one-month buttons, FORM, FORM_NOTE and setForm() go, with the one-month
#   rate (it ran on Model A's per-well and cluster-mean coefficients) and the whole-record / recent-record basis
#   buttons that only it used; the page no longer carries Model A or depth-dependent per-well values (pA, oA, pD,
#   oD, b1-b3, b1f-b3f; a reference-well flag rf replaces b1 as the wet-area panel's well filter) or Model A
#   cluster means. The table's "PET draw" row reads Model B's beta_2; the clearfell note's end state is Model B's.
# 2.32.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 2.32.0  # Hollingham (2026) - 2026-10-27 (D-280; Martin 01:21 "Add the depth-dependent model as a
#   third projection beside Model A and Model B, in Script 50 and the viewer"). projection_coefficient_sets() and
#   paired_sets() carry the depth-dependent sets from Script 15's 15_05_ddp_per_well.csv (reference wells their own,
#   extended wells their cluster's full-record centroid; paired with Model B as Model A is). compute_scenario_summary()
#   writes 19_scenario_summary_ddp.csv / 19_scenario_perwell_ddp.csv for the UKCP18 rows (sustained_monthly_response_ddp)
#   and scenario_dh_mean_ukcp18_2080s_summer_C2_ddp. The viewer's Response toggle gains "Sustained level - depth-
#   dependent", a JS port of the periodic steady state; climate scenarios only. No existing row, file or key moves.
# 2.31.1  # Hollingham (2026) - 2026-10-04 (audit 2026-10-04c). The viewer's Clearfell button no longer
#   reads "interception->0, beta_2 up" (D-239: interception unchanged, the felled well's draw falls), and the one-month
#   mode note no longer says the forest scenarios await their sustained form. Labels only; no value moves.
# 2.31.0  # Hollingham (2026) - 2026-10-04 (T-97, D-239; Martin: "approved", spec
#   NRG_spec_T97_forestry_measured_2026-10-04). The forestry scenarios are anchored to what the December 2017
#   felling measured at WMC3: the canopy's draw scaled by the felled well's beta_2 change net of the Climate
#   controls (the Impact-tier beta_2 multiplier loader of clearfell_common, retired by T-209; thinning: f × THINNING_FRACTION; broadleaf its seasonal
#   profile) and NO interception recharge term - the felled well's beta_1 did not rise. The forestry rows are the
#   sustained LEVEL response under both forms (the held T-97 commit, ported onto D-238): Model B in the summary,
#   Model A beside it, not paired, so C4 appears under Model A. open_dune_end_state() adds the cluster-basis bound
#   (felled C4 on the C2 and C5 on the C3 centroid coefficients, config.END_STATE_OPEN_DUNE_COUNTERPART), as `end_state_open_dune` rows, report keys and
#   the viewer's clearfell note. Only the baseline rows stay a one-month rate. Martin's review (2026-10-04):
#   clearfell and broadleaf are reported as ranges, their upper ends the `clearfell_interception_bound` and
#   `broadleaf_interception_bound` rows (the canopy's interception difference returned as recharge, as it would be
#   for a felling wider than the drawdown reach); C4 stays paired for climate ("Pair C4 for climate").
# 2.30.0  # Hollingham (2026) - 2026-10-03 (D-238; Martin: "Let's do the fix"). Interception is
#   counted once: a rainfall CHANGE at a forest well is no longer multiplied by (1 - I), because beta_1
#   was fitted on gross rainfall (INTERCEPTION_TREATMENT §3). Fixed in the three places that did it -
#   the sustained UKCP18 rows (model_utils 1.9.0), _dh_one() (the one-month rate), and the viewer's
#   forcing12()/dhOne(). A change OF canopy still adds beta_1·sP·P·(I - I_scen), so every forestry row
#   at baseline climate is unchanged; climate rows at forest wells move (C5 and the two C3 forest wells).
# 2.29.0  # Hollingham (2026) - 2026-10-01 (D-224; Martin: "report both", "3- add the toggle").
#   compute_scenario_summary(): the UKCP18 sustained level response and the ΔMSL5 rows are also
#   computed on MODEL A (reference wells on the comparison window from 03_master_data, extended wells
#   on their cluster's 03_03 centroid; three-parameter identifiability rule), and Model A is projected
#   only where Model B is too, so the pair is on the same wells and C4 is withheld under both. The
#   Model A rows go to 19_scenario_summary_model_a.csv / 19_scenario_perwell_model_a.csv and carry
#   `_model_a` report keys, so no Model B row, file or key moves. The 26b cross-check runs for both
#   forms. The coefficient sets moved into projection_coefficient_sets(), shared with the viewer.
#   Scenario viewer: a Response toggle - sustained level on Model B (default), sustained level on
#   Model A, or the one-month change (the viewer's earlier measure, kept for the forest-management
#   scenarios until T-97). The sustained modes port climate_forcing_change_12 and
#   sustained_monthly_response to JS, read each well's paired coefficient set from the page, withhold
#   clusters with no projected well, and draw ΔMSL5 over config.MSL_SPRING_MONTHS; the one-month
#   mode's ΔMSL5 also reads MSL_SPRING_MONTHS now (it was hard-wired to March-May).
# 2.28.0  # Hollingham (2026) - 2026-10-01 (D-216; Martin: "Sustained, Model B").
#   compute_scenario_summary(): the UKCP18 rows are the sustained LEVEL response (m) of each well to
#   the scenario climatology on MODEL B (03_16 per-well coefficients; extended wells take their
#   cluster's Model B centroid), via model_utils.climate_forcing_change_12 and
#   sustained_monthly_response; a well (or centroid) whose Model B beta_3 fails Script 48's
#   identifiability rule is not projected. Season values are the mean level over the season's
#   months. They were one month's forcing change (m/month) on Model A, which report9 set against
#   ΔMSL5 as if both were levels. The ΔMSL5 rows follow Script 26b 2.0.0 (per-well Model B, spring =
#   config.MSL_SPRING_MONTHS, not March-May) and _cluster_msl5_shift() is retired. A new column,
#   `response`, says which convention a row carries: the forestry rows (clearfell, broadleaf,
#   thinning) stay one-month rates until the Script 21 batch, and the scenario viewer's JS is
#   moved in that batch too, so until then the viewer still shows rates.
# 2.27.0  # Hollingham (2026) - 2026-09-29. T-96: 19_report_numbers.csv also carries
#   scenario_n_wells_forest_clusters, the SSM-fitted reference wells in config.FOREST_CIDS
#   (report9 §4.13.2). Emit-only.
# 2.26.0  # Hollingham (2026) - 2026-09-28. T-91: emits selected UKCP18/
#   forestry-scenario cluster dh_mean values (unrounded) and the ΔMSL5 cross-check worst-diff
#   to OUT_19_REPORT_NUMBERS (new file for this script), so report9/Supplement citations bind.
# 2.25.0  # Hollingham (2026) - 2026-09-27. T-84 (Martin: "update script 19 to output per
#   well values"): compute_scenario_summary also writes 19_scenario_perwell.csv — each well's
#   Δh, Sy and water equivalent for every forestry/climate scenario and season, with its cluster and
#   in_forest flag — the per-well responses the cluster means in 19_scenario_summary.csv average,
#   and what report9 §4.13.2 quotes for the C3 wells beneath the canopy. Values stored unrounded
#   (D-035). 19_scenario_summary.csv is unchanged.
# 2.24.0  # Hollingham (2026) - 2026-09-27. D-205 extended (spec NRG_spec_water_table_kriged_everywhere
#   rev 2; Martin: "include all of them"). Head and depth-to-water modes no longer interpolate the
#   per-well heads by browser IDW: they use Script 01b's kriged water table, embedded as its weights on a
#   VIEWER_KRIG_GRID_M grid (build_kriging_operator, from 01b's committed decisions through
#   utils.water_table.recorded_system), applied in the browser to each well's scenario head, with the
#   anchors folded in per season (lake and ridge well by season; sea and river fixed). The operator is
#   checked against 01b's mean surface and the wells (VIEWER_KRIG_CHECK_TOL_M) and the page against
#   VIEWER_MAX_KB before it is written; either failing stops the script. The change (dh) map keeps IDW.
# 2.23.0  # Hollingham (2026) - 2026-09-27. The viewer's site outline is
#   map_utils.load_site_outline() simplified 100 m (D-204, spec NRG_spec_site_outline_B), not a re-parse and
#   union of the 12 MB site_boundary.kml.
# 2.22.0  # Hollingham (2026) - 2026-09-26. D-201: the viewer's depth colour
#   ramp named 0.10 m as the "SD15b winter wet flooding limit" and carried an unused DEP_FLOOD =
#   0.10; the SD15b winter level is now 0.21 m ABOVE ground (Curreli 2013 Table 4) and cannot
#   anchor a below-ground ramp, so DEP_FLOOD is removed and the 0.10 m stop is described as the
#   colour ramp's near-surface stop. DEP_T_WET / DEP_T_DRY and their ramp stops now come from
#   config.SD15b / SD16 instead of typed 0.61 / 0.98. Rendering unchanged.
# 2.21.0  # Hollingham (2026) - 2026-09-21. The thinning scenario's 0.5
#   (the fraction of canopy a heavy thin removes) is config.THINNING_FRACTION in the
#   Python scenarios and a THINNING_FRACTION constant in the viewer JS, both from
#   config (value unchanged; the documents' "50% thinning" now traces).
# 2.20.0  # Hollingham (2026) - 2026-09-20 (E16). The wet-area panel's
#   "warren study area, 306.97 ha" was a LITERAL in the JS string; it now comes from
#   the feed's cells.floor_ha (living/wet_area_model.json), embedded beside the curves
#   as study_area_ha and rendered to two decimals — no hardcoded values (CLAUDE.md).
#   Nothing else in the viewer changes.
# v2.19.0  Hollingham (2026) - 2026-09-18 (T-38, D-178): the wet-area panel
#   gains a WINTER (Nov-Mar) readout beside the spring one, on the curves' native frame, so the
#   flood-season extent is shown, not only the climate-insulated spring baseline; _msl5One is
#   parametrised by month-window (WINTER_DH added), and a note points to the summer-minimum /
#   P_flood story for the large climate signal (Martin, 2026-09-18).
__version_prev__ = "2.18.0"  # Hollingham (2026) - 2026-09-17 (T-38, D-178): the scenario
#   viewer gains a wet-area panel. Reads living/wet_area_model.json at build and embeds the two
#   curves; per scenario reports open-water and wet-floor ha (baseline, scenario, difference) with
#   sigma bands, on the spring baseline (median of reference wells' ph-dg) plus per-cluster spring
#   dh. Study-area totals + winter-fit + scrape-floor caveats; hides if the feed is absent.
__version_prev__ = "2.17.1"  # Hollingham (2026) - 2026-09-04 (T-14 item 15, cosmetic): the "Forest wells (C4+C5)" console label now reads config.FOREST_CIDS instead of the cl==4|cl==5 literal. No behaviour or output change - a console label only.
# v2.17.0  # Hollingham (2026) - 2026-08-31. SUMMER_MONTHS from config.SUMMER_DRY_CLIMATE_MONTHS and SPRING_MONTHS from config.MSL_SPRING_MONTHS - the last local copy of the van Willegen spring window, which nine other scripts already imported.
#   Batch two of the seasonal-windows migration (D-100): the window's
#   MONTHS ARE UNCHANGED and the constant is asserted equal to the literal it
#   replaced, in value and in type, read mechanically out of git HEAD. No
#   committed value moves.
#
# v2.16.1  # Hollingham (2026) — 2026-08-30. WINTER_MONTHS now imported
#   from config.WINTER_WET_CLIMATE_MONTHS — same months, one definition
#   (D-100). No behavioural change; asserted equal to the literal it replaced.
#
# v2.16.0  # Hollingham (2026) — 2026-08-28 (T-14 item 15):
#   interception keys on the in_forest LAND-COVER flag, not on cluster
#   membership. D-046 settled that cluster is behaviour and canopy is land
#   cover; this script had kept the cluster proxy in BOTH surfaces — the
#   Python _well_dh and the scenario viewer JavaScript it generates. Nine
#   wells change: nw11 and wmc3 (C3, under pine) plus seven unclustered
#   wells defaulted to cluster 3, all of which now receive interception.
#   None loses it. The viewer stays in sync because this script writes it.
#
# _superseded  __version__ = "2.15.1"   # 2026-08-26. Comments only (T-14 items 16, 17):
                         # the broadleaf SCENARIO_PARAMS entry now says why
                         # sI_c4 == sI_c5 (phenology lives in the sB2 split),
                         # and both engines record that the b3 term cancels in
                         # the perturbation. No computed value changes; the
                         # viewer HTML gains three JS comment lines.  Old header:
# 2.15.0   # 2026-08-26. 19_scenario_summary.csv gains
                         # we_mean_mm / we_median_mm / sy_mean: the
                         # Sy x dh water equivalent, previously computed
                         # only in the viewer's JavaScript off a slider
                         # and therefore never traceable.  Old header:
# 2.14.0   # Hollingham (2026) -- 2026-08-20. Sy endpoint toggle:
#   the map tooltip ignored it. It printed best.sy, the raw per-well WTF median,
#   whatever the slider said -- so on the Fetter endpoint the table and the
#   metric cards showed one Sy and hovering a well showed another, with nothing
#   on screen to say which was which. The tooltip now routes through syEff(),
#   the same accessor renderTable() and renderMetrics() use, and names the
#   endpoint it is quoting ("Fetter" / "WTF" / "WTF, cluster fallback" where a
#   well has no per-well median and syEff falls back to the cluster floor).
#   The sidebar note also undersold the control: it said the toggle "drives the
#   Storage shift row" and ended "Does not affect Ah itself", which read as
#   doing nothing (Martin, 2026-08-20). It drives the Mean Sy row, the Storage
#   shift row, the Sy and Storage cards for every cluster and for the site, and
#   now the tooltip. Reworded to lead with what it changes; the Ah caveat stays
#   but no longer has the last word. Earlier: CL_COLS now built from
#   config.CLUSTER_COLOURS as well, so one palette is defined in one place and a
#   cluster is the same colour in the viewer as in the report. Only the
#   absolute-head bar chart uses it, so nothing else changes. Earlier:
#   CL_LABS built from
#   config.CLUSTER_LABELS - the viewer carried its own cluster names ('C1
#   Eastern lake-buffer', 'C4 Forest') which had drifted from the canonical set
#   every document uses. The broadleaf sidebar note also read 0.87x/1.09x, the
#   pre-v2.7.0 window values, against live constants of 0.88x/1.08x; it now
#   interpolates them. Earlier: UKCP18 multipliers
#   now imported from utils.config (Script 26b held the same four numbers).
#   Earlier in v2.13.0, two additions.
#   The Basemap slider now runs to 2.0: opacity alone tops out at 1, where the
#   relief is already fully opaque, so beyond that the slider adds a multiply
#   pass, darkening shaded faces without flattening lit ones. Roughly twice the
#   reach, and continuous through the join.
#   Features.kml's 18 linear features (Path1-4 and the unnamed Line N series)
#   are carried through kml_to_bng, which already read LineStrings but had
#   nowhere to put them, and drawn as a "Paths and lines" layer, off by default.
#
# v2.12.0  # Hollingham (2026) -- 2026-08-18. Basemap opacity is
#   now a control rather than a constant. The hillshade PNG was emitted with
#   alpha baked in at 90/255 to match the static figures, which on screen read
#   as washed out under the colour surface and could not be strengthened from
#   the page. The PNG is now opaque, the viewer blends it at draw time, and a
#   Basemap slider in the map header moves it from 0 to 100 per cent, starting
#   at VIEWER_HILLSHADE_ALPHA. Quantisation raised from 32 to 64 grey levels,
#   since banding invisible at 35 per cent can show at full strength.
#
# v2.11.3  # Hollingham (2026) -- 2026-08-18. The basis toggle
#   is dated from the fits themselves: "Recent 8 years" named neither the real
#   window (100 months of valid record, 8.3 years, and further back wherever a
#   well has gaps) nor any date. Both labels and their tooltips are now built
#   by basis_labels() from fit_start/fit_end in 03_15, so they cannot drift
#   from the fits, and an output directory predating those columns still
#   renders - undated, with a warning.
#
# v2.11.2  # Hollingham (2026) -- 2026-08-18. Hotfix: serialise_wells
#   builds each well's record from an explicit key list, so the full-record
#   coefficients merged in v2.11.0 never reached the embedded WELLS array and
#   the per-well layer silently stayed on the recent basis whichever button was
#   pressed. The cluster layer did switch, so the viewer showed exactly the
#   mixed state the toggle exists to prevent.
#
# v2.11.1  # Hollingham (2026) -- 2026-08-18. Hotfix: the 03_15
#   join called normalize_well_name, which this script does not import - it has
#   its own _norm() and every other id column already goes through it.
#
# v2.11.0  # Hollingham (2026) -- 2026-08-18. Coefficient-basis
#   toggle (D-034). The viewer has always computed on 03_master_data.csv, i.e.
#   the most recent 8 years; it now embeds each well's full-record fit as well
#   (03_15) and lets the user switch. Whole record is the default, matching the
#   report. Choosing the recent basis raises an on-screen note, because on that
#   basis several clusters - C4 above all - have a drainage term the data cannot
#   distinguish from zero, and a scenario response computed from it looks more
#   certain than it is. Cluster means switch with the wells, so the two layers
#   are never mixed.
#
# v2.10.0  # Hollingham (2026) -- 2026-08-06
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).
                         #         -- using per-month climatology and no
                         #         forest interception, so it matches
                         #         26b_msl5_ukcp18_projection_summary.csv
                         #         (column msl5_shift_mean_m) to within
                         #         rounding (≤0.5 mm).  The other rows of
                         #         the same table (Δ head, storage shift,
                         #         Pₑₑ, PET draw) DO apply forest
                         #         interception and a per-scenario sB2 for
                         #         C4/C5, so the two formulations sit
                         #         side-by-side and may disagree slightly
                         #         for the forest clusters under climate-
                         #         change presets.  A footnote beneath the
                         #         cluster summary table flags this
                         #         asymmetry explicitly and notes that
                         #         MSL5 is primarily a vegetation
                         #         predictor for C1-C3.  Decision recorded
                         #         per Martin (2026-05-27 chat):
                         #         "Match the canonical (drop interception
                         #         from MSL5 row only) but make it plain
                         #         in the scenario viewer that interception
                         #         is not accounted for. MSL is only
                         #         really relevant for c1-3."
                         #         New constants: SHOULDER_MONTHS=[4,10],
                         #         SPRING_MONTHS=[3,4,5].  Helpers added:
                         #         _expand_seasonal_to_monthly(),
                         #         _cluster_msl5_shift().  CLIMATE.
                         #         monthly_arrays_m.P / .PET added to the
                         #         JS payload (12-element arrays in m).
                         #         19_scenario_summary.csv gains a
                         #         season="msl5" block: 6 rows per scenario
                         #         (5 clusters + SITE), well-count-weighted
                         #         SITE aggregate.  Canonical match
                         #         validated against
                         #         26b_msl5_ukcp18_projection_summary.csv
                         #         for both UKCP18 presets (max abs
                         #         difference 0.000 m).
                         # v2.7.1: Doc-sweep S.13.  SY_DEFAULTS[5] changed
                         #         from 0.10 to 0.12 (matches v2.7.0 framing
                         #         of C5 as Coastal Forest, a true forest
                         #         cluster); removed dead key 6 entries
                         #         from both SY_DEFAULTS and SY_FLOOR
                         #         (under k=5 there is no C6); legend text
                         #         "C2-C4 12%, C5/C6 10%" → "C2-C5 12%".
                         #         Quantitative impact: C5 wells in Fetter
                         #         lower-bound mode now use Sy = 0.12
                         #         (was 0.10), a 20% increase in storage-
                         #         shift values for C5 wells in that mode.
                         #         Added clarifying comment that
                         #         WINTER_MONTHS / SUMMER_MONTHS here are
                         #         the climate aggregation windows, distinct
                         #         from the broadleaf β₂ phenological
                         #         windows in config.py.
                         # v2.7.0: Broadleaf β₂ seasonal-window canonical fix.
                         #         BROADLEAF_INTERCEPTION, BROADLEAF_B2_WINTER,
                         #         BROADLEAF_B2_SUMMER now imported from
                         #         utils.config (was: local definitions at
                         #         0.15, 0.87, 0.09 with Nov–Mar / May–Sep
                         #         5-month windows; now: 0.15, 0.8817, 1.0750
                         #         under canonical Nov–Apr / May–Oct 6-month
                         #         windows). Resolves the two-source-of-truth
                         #         divergence between Script 19 and config.py
                         #         that S.13/S.14 of the Methods Supplement
                         #         flagged as defect 11. Single source of truth
                         #         now in utils.config; Script 21's 12-month
                         #         monthly β₂ profile remains the upstream
                         #         derivation. Seasonal-window choice aligns
                         #         with canopy state (β₂ ≥ 1 → summer; β₂ < 1
                         #         → winter), grouping May and October with
                         #         summer, April and November with winter.
                         #         Empirical impact: broadleaf scenario row
                         #         in 19_scenario_summary.csv shifts by ~1%
                         #         (vs previous v2.6.0 Nov–Mar / May–Sep
                         #         literals) or ~3% (vs the same row computed
                         #         through config under the previous
                         #         Oct–Mar / Jun–Sep windows).
                         # v2.6.0: Broadleaf β₂ seasonal split.  Per-cluster
                         #         sB2_c4/sB2_c5 sliders replaced with merged
                         #         seasonal sB2_w/sB2_s (winter/summer) applied
                         #         identically to C4 and C5.  Broadleaf preset
                         #         now uses sB2_w=0.87, sB2_s=1.09 (means of
                         #         Script 21's monthly deciduous profile over
                         #         Nov-Mar / May-Sep).  Clearfell/thinning
                         #         presets apply their BACI multiplier uniformly
                         #         across seasons.  Python _well_dh() and JS
                         #         dhOne() updated to pass seasonal sB2.
                         #         Summary table PET-draw row is now season-
                         #         aware for β₂ scaling.
                         # v2.5.0: sB2 clearfell/thinning multipliers now
                         #         computed dynamically from Script 10e BACI
                         #         output via shared load_clearfell_b2_multiplier()
                         #         in clearfell_common.py.  Old hardcoded 1.20
                         #         replaced with BACI-corrected Edge-tier ratio
                         #         (~1.10).  JS presets injected at generation
                         #         time from the same loader.
                         # v2.4.2: Scraping scenario removed from viewer.
                         #         Scraping operates as a one-off level shift
                         #         incompatible with the equilibrium framework.
                         #         Retained: expanded metrics, sidebar splitter,
                         #         floating tooltip, map resize.
                         # v2.2.0: Expanded viewer extent to full study area
                         #         (E 240200-243700, N 362400-364800); fixed
                         #         map size at 640x440 px; Help dropdown in
                         #         nav bar; hillshade/DEM grid re-aspected.
                         # v2.1.0: UKCP18 seasonal scenarios; DEM hillshade
                         #         basemap; DEM-based ridge masking; power-1
                         #         k=8 IDW interpolation.

import sys
import json
import warnings
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))

from utils.model_utils import (                       # D-216 (2.28.0)
    sustained_monthly_response, climate_forcing_change_12, response_identified,
    sustained_monthly_response_ddp,                   # 2.32.0 (D-280)
)
from utils.paths import (
    OUT_03_MODEL_B_PERSISTENCE,
    make_all_dirs,
    DATA_DIR,
    DATA_DEM,
    DATA_KML_FEATURES,
    DATA_KML_CLEARFELL,
    KML_BROADLEAF,
    DIR_19,
    OUT_19_SCENARIO_PERWELL,
    OUT_19_SCENARIO_SUMMARY_MODEL_A,     # D-224
    OUT_19_SCENARIO_PERWELL_MODEL_A,     # D-224
    OUT_19_SCENARIO_SUMMARY_DDP,         # D-280
    OUT_19_SCENARIO_PERWELL_DDP,         # D-280
    OUT_19_SCENARIO_PRESETS,             # D-382
    OUT_15_DDP_PER_WELL,                 # D-280
    OUT_03_MECHANISTIC_TABLE,            # D-224: Model A centroids for extended wells
    OUT_26B_PROJECTION_TABLE_PERWELL_MODEL_A,   # D-224 cross-check target
    INT_LOCATIONS,
    INT_CLIMATE,
    INT_CLUSTER_STATS,
    INT_MASTER_DATA,
    OUT_03_PER_WELL_WINDOW_SENS,
    INT_WELL_ELEVATIONS,
    INT_WELLS_CLEAN_MAOD,
    OUT_18_WELL_SY_TABLE,
    OUT_01B_REPORT_NUMBERS,
    OUT_26B_PROJECTION_TABLE_PERWELL,    # v2.8.0 cross-check target
    OUT_19_REPORT_NUMBERS,               # T-91
)
from utils.report_numbers_utils import ReportNumbers  # T-91
from utils.config import (
    MSL_SPRING_MONTHS,
    DRAINAGE_DATUM,                      # the depth-dependent sensitivity's datum (D-280)
    LCSC_DATA_LIMIT,
    SUMMER_DRY_CLIMATE_MONTHS,
    WINTER_WET_CLIMATE_MONTHS,
    CLUSTER_LABELS,
    CLUSTER_SHORT,                       # D-348: C1, C2, C3o, C4, C3f
    CLUSTER_COLOURS,
    FOREST_CIDS,
    UKCP18_SCENARIOS,
    FOREST_INTERCEPTION, THINNING_FRACTION,
    BROADLEAF_INTERCEPTION,
    BROADLEAF_B2_WINTER,
    BROADLEAF_B2_SUMMER,
    SD15b, SD16,
    VIEWER_KRIG_GRID_M, VIEWER_KRIG_WEIGHT_MIN, VIEWER_KRIG_WEIGHT_DP,
    VIEWER_KRIG_CHECK_TOL_M, VIEWER_KRIG_CHECK_POINTS, VIEWER_MAX_KB,
    END_STATE_OPEN_DUNE_COUNTERPART,
    MODEL_B_BETA3_MIN,                   # 2.33.0 (D-332): the beta_3 bound, for the count key
)
from utils.clearfell_common import clearfell_return_fraction, load_clearfell_observed_step   # 2.37.0 (T-209)
from utils.clearfell_common import (load_clearfell_anchor_range, clearfell_return_fraction_range,   # 2.40.0 (D-349 B3)
                                    CLEARFELL_ANCHORS, CLEARFELL_ANCHOR_LABELS)
from utils.map_utils import load_site_outline

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils import self_refs   # 2.44.0 (D-384): the viewer's citations and References list

# Physical constants — broadleaf and forest interception/β₂ multipliers are
# now imported from utils.config (above). Local definitions removed in v2.7.0
# to consolidate to a single source of truth. The narrative block below
# documents the derivation and seasonal-window choice; the numerical values
# live in config.py.
MONITOR_START = "2005-04-01"
MONITOR_END   = "2026-02-28"
# Climate and head aggregation windows for the scenario viewer.  These are
# DISTINCT from the broadleaf β₂ phenological windows in config.py
# (BROADLEAF_B2_WINTER / BROADLEAF_B2_SUMMER, which use Nov–Apr / May–Oct
# 6-month windows aligned to leaf-on / leaf-off canopy state).  The
# windows here are the climate/level seasonal aggregations: 5-month
# Nov–Mar for wet-season climate (highest recharge), 5-month May–Sep for
# dry-season climate (highest ET).  Used by serialise_climate and the
# winter/summer mean-head aggregations on lines 545–546.
WINTER_MONTHS = list(WINTER_WET_CLIMATE_MONTHS)   # Nov-Mar wet-season climate (D-100)
SUMMER_MONTHS = list(SUMMER_DRY_CLIMATE_MONTHS)   # May-Sep dry-season climate (D-100)
SHOULDER_MONTHS = [4, 10]            # April + October -- transitional months
                                     # straddling winter/summer; assigned the
                                     # mean of the two seasonal multipliers when
                                     # the seasonal-window sP/sPET are projected
                                     # onto a 12-month calendar array.  Used by
                                     # the v2.8.0 ΔMSL5 row (see below) and
                                     # matches the identical convention in
                                     # Script 26b.
SPRING_MONTHS = list(MSL_SPRING_MONTHS)   # van Willegen et al. (2025) spring window,
                                     # from config (D-100) — nine other scripts
                                     # already import it; this was the last local
                                     # for the 5-year mean spring water level
                                     # (MSL5).  Used by the v2.8.0 viewer
                                     # ΔMSL5 row to mirror Script 26b's
                                     # canonical definition
                                     # ΔMSL5 = mean(Δh_Mar, Δh_Apr, Δh_May).
# Sy floor and Sy defaults per cluster.  Under the k=5 partition all five
# clusters are forest- or dune-like and share the same Fetter (2001) lower-
# bound value of 12% — except C1 (lake-edge), which is the lower-storage
# lake-buffered cluster.  SY_FLOOR is the project-specific minimum used as
# a hard floor in WTF mode; SY_DEFAULTS is the Fetter literature value used
# in Fetter mode.  Previous values had C5 = 0.10 (a k=6-era artefact
# treating C5 as a coastal/tidal cluster); under v2.7.0 C5 is "Coastal
# Forest", a true forest cluster, so the 12% lower bound applies.
SY_DEFAULTS   = {1: 0.08, 2: 0.12, 3: 0.12, 4: 0.12, 5: 0.12}
SY_FLOOR      = {1: 0.06, 2: 0.12, 3: 0.12, 4: 0.12, 5: 0.12}
EXCLUDE_WELLS = {"ceh12", "ceh15"}

# Viewer map extent (OSGB36 / EPSG:27700). Single source of truth -- used by:
#   * build_hillshade (raster window into the LiDAR DEM)
#   * build_dem_grid (120x120 grid for the ridge mask in depth mode)
#   * forest polygon clip rectangle
#   * JS EMIN/EMAX/NMIN/NMAX constants in the HTML template
# If these ever drift apart the hillshade and DEM mis-register relative to the
# wells. E-span covers all wells (240339--243600) with ~100m margin; N-span
# covers wells (362615--364725) plus margin south to the Menai Strait shore.
VIEWER_EMIN, VIEWER_EMAX = 240200, 243700
VIEWER_NMIN, VIEWER_NMAX = 362400, 364800

# Basemap strength. The hillshade PNG is emitted at full opacity and blended at
# draw time, so the viewer's slider spans the whole range rather than being
# capped by an alpha baked into the image. The default is the slider's starting
# position, not a limit. 0.35 reproduced the static figures but read as washed
# out on screen against the colour overlay.
VIEWER_HILLSHADE_ALPHA = 0.60
# Grey levels the hillshade is quantised to before PNG encoding. Quantising
# gives run-length compression long runs of identical neighbours; 32 was chosen
# when the image was blended at 0.35 and could not band visibly. At full slider
# strength it can, so this is finer.
VIEWER_HILLSHADE_GREY_LEVELS = 64

# Scenario parameter sets -- mirror the JS SCEN dict in the viewer HTML.
# Keeping a single source of truth here ensures the interactive viewer and
# the Python-side scenario summary CSV never drift apart.
#
# Each scenario defines per-season multipliers on P and PET:
#   sP_w  = multiplier applied to winter (Nov-Mar) P baseline
#   sP_s  = multiplier applied to summer (May-Sep) P baseline
#   sPET_w, sPET_s = same for PET
# For the 'annual' season, Delta-h is the month-weighted average of the
# winter and summer Delta-h responses.
#
# UKCP18 presets are central-estimate (50th percentile) values under RCP8.5
# for Wales, informed by UKCP18 Regional 12 km ensemble (Met Office, 2018)
# and CHESS-SCAPE bias-corrected projections (Robinson et al., 2023). Spring
# and autumn contributions are aggregated into the winter and summer bins in
# proportion to their month memberships in the paper's seasonal definitions.
#
# The clearfell and thinning sB2 multipliers are computed dynamically from
# Script 10e BACI output (BACI-corrected Edge-tier ratio) via
# load_clearfell_b2_multiplier() in clearfell_common.py.
# C5 receives the same multiplier as C4 by extrapolation — no felled C5
# wells are available in the BACI design.
#
# Broadleaf β₂ is seasonally varying to capture deciduous phenology:
# leaves off in winter → reduced ET (sB2_w < 1), full canopy in summer →
# elevated ET (sB2_s > 1). Values are means of Script 21's monthly
# multiplier profile over the canopy-state phenological windows:
#   Winter (Nov–Apr): mean of [0.92, 0.87, 0.85, 0.85, 0.88, 0.92] ≈ 0.8817
#   Summer (May–Oct): mean of [0.98, 1.08, 1.12, 1.15, 1.10, 1.02] = 1.0750
# These windows align with the canopy state: by May the canopy is essentially
# functional (β₂ ≥ ~1.0); through October the canopy is still operative.
# April and November have β₂ < 1.0 and are grouped with winter accordingly.
# The values themselves are imported from utils.config (single source of
# truth); only the rationale is documented here.
# Clearfell/thinning multipliers are applied uniformly across seasons
# (canopy removal is non-seasonal).

# Broadleaf seasonal β₂ multipliers — imported from utils.config (above).
# Previous v2.6.0 carried local definitions (0.87, 1.09) under Nov–Mar /
# May–Sep five-month windows; v2.7.0 consolidated to config.py with the
# phenologically-aligned Nov–Apr / May–Oct six-month windows (0.8817, 1.0750).

# Deferred initialisation — populated by _init_scenario_params() in main()
SCENARIO_PARAMS = None
CLEARFELL_FRAC = None   # 2.37.0 (T-209): clearfell_common.clearfell_return_fraction()
CLEARFELL_STEP = None   # 2.37.0 (T-209): clearfell_common.load_clearfell_observed_step()
CLEARFELL_RANGE = None       # 2.40.0 (D-349 B3): clearfell_common.load_clearfell_anchor_range()
CLEARFELL_FRAC_RANGE = None  # 2.40.0 (D-349 B3): clearfell_common.clearfell_return_fraction_range()


def _init_scenario_params():
    """Build SCENARIO_PARAMS; 2.37.0 (T-209, D-333): the clearfell and thinning on the observed BACI step."""
    global SCENARIO_PARAMS, CLEARFELL_FRAC, CLEARFELL_STEP, CLEARFELL_RANGE, CLEARFELL_FRAC_RANGE

    # 2.37.0 (T-209, D-333): the clearfell's headline is the observed step at the felled well (Script 10a), not
    # mapped; its flux sensitivity returns a share f of the interception (calibrated on that step) and is carried
    # to a level at C5 wells only - C4's drainage coefficient is not identified, so no level there (c5_only).
    CLEARFELL_STEP = load_clearfell_observed_step()
    CLEARFELL_FRAC = clearfell_return_fraction()
    CLEARFELL_RANGE = load_clearfell_anchor_range()           # 2.40.0 (D-349 B3)
    CLEARFELL_FRAC_RANGE = clearfell_return_fraction_range()  # 2.40.0 (D-349 B3)
    _f = CLEARFELL_FRAC["f"]

    # Forest β₂ scaling: merged across C4/C5 (same management assumptions),
    # split by season (winter/summer). Clearfell and thinning are non-seasonal;
    # broadleaf has deciduous phenology (lower winter, higher summer).
    SCENARIO_PARAMS = {
        "baseline":       {"sP_w": 1.00, "sP_s": 1.00, "sPET_w": 1.00, "sPET_s": 1.00,
                           "sI_c4": FOREST_INTERCEPTION, "sI_c5": FOREST_INTERCEPTION,
                           "sB2_w": 1.00, "sB2_s": 1.00},
        "ukcp18_2050s":   {**UKCP18_SCENARIOS["2050s"],
                           "sI_c4": FOREST_INTERCEPTION, "sI_c5": FOREST_INTERCEPTION,
                           "sB2_w": 1.00, "sB2_s": 1.00},
        "ukcp18_2080s":   {**UKCP18_SCENARIOS["2080s"],
                           "sI_c4": FOREST_INTERCEPTION, "sI_c5": FOREST_INTERCEPTION,
                           "sB2_w": 1.00, "sB2_s": 1.00},
        "clearfell":   {"sP_w": 1.00, "sP_s": 1.00, "sPET_w": 1.00, "sPET_s": 1.00,
                        # 2.37.0 (T-209): flux sensitivity - a share f of the interception returned, at C5 only
                        "sI_c4": FOREST_INTERCEPTION, "sI_c5": FOREST_INTERCEPTION * (1 - _f),
                        "sB2_w": 1.00, "sB2_s": 1.00, "c5_only": True},
        "broadleaf":   {"sP_w": 1.00, "sP_s": 1.00, "sPET_w": 1.00, "sPET_s": 1.00,
                        # sI: annual-mean interception (Komatsu et al. 2011),
                        # deliberately season-symmetric. Deciduous interception
                        # is ~0% leafless winter / ~25% leafed summer; that
                        # seasonal split is carried by the sB2_w / sB2_s pair
                        # below, not here, so do not read sI_c4 == sI_c5 as a
                        # claim that winter and summer interception are equal.
                        # 2.31.0 (D-239): no interception recharge term, as for the clearfell; the
                        # comment above describes the retired 15 % setting.
                        "sI_c4": FOREST_INTERCEPTION, "sI_c5": FOREST_INTERCEPTION,
                        # sB2: deciduous phenology — Script 21 monthly profile
                        "sB2_w": BROADLEAF_B2_WINTER, "sB2_s": BROADLEAF_B2_SUMMER},
        "thinning":    {"sP_w": 1.00, "sP_s": 1.00, "sPET_w": 1.00, "sPET_s": 1.00,
                        # 2.37.0 (T-209); 2.45.3: thinning: f × THINNING_FRACTION of the clearfell's return, C5 only
                        "sI_c4": FOREST_INTERCEPTION, "sI_c5": FOREST_INTERCEPTION * (1 - _f * THINNING_FRACTION),
                        "sB2_w": 1.00, "sB2_s": 1.00, "c5_only": True},
    }
SEASONS = ["annual", "winter", "summer"]


PRESET_LABELS = {  # 2.43.0 (D-382): the preset table's row labels, in the viewer's button order
    "baseline": "Baseline (observed record)", "ukcp18_2050s": "UKCP18 2050s RCP8.5", "ukcp18_2080s": "UKCP18 2080s RCP8.5",
    "clearfell": "Clearfell", "broadleaf": "Broadleaf conversion", "thinning": "Forest thinning (50 %)",
}


def write_scenario_presets(path=None):
    """2.43.0 (D-382): SCENARIO_PARAMS as the viewer's presets use it, one row per preset."""
    rows = []
    for name, sl in SCENARIO_PARAMS.items():
        rows.append({"scenario": name, "label": PRESET_LABELS.get(name, name),
                     "p_winter": sl["sP_w"], "p_summer": sl["sP_s"],
                     "pet_winter": sl["sPET_w"], "pet_summer": sl["sPET_s"],
                     "interception_c4": sl["sI_c4"], "interception_c3f": sl["sI_c5"],
                     "b2_winter": sl["sB2_w"], "b2_summer": sl["sB2_s"],
                     "c3f_only": bool(sl.get("c5_only", False))})
    out = pd.DataFrame(rows)
    path = Path(path) if path else OUT_19_SCENARIO_PRESETS
    out.to_csv(path, index=False)
    print(f"  Scenario presets: {path.name} ({len(out)} rows)")
    return out


# Hillshade base layer -- rendering resolution for the embedded PNG.
# At the viewer's 3500x2400 m extent this gives ~3.2 m/px, adequate for the
# visual basemap without bloating the HTML (typical output 200-300 KB base64).
# Aspect ratio (1100/750 = 1.467) matches E-span/N-span (3500/2400 = 1.458);
# the PNG is drawn stretched onto the 640x440 canvas, so PNG aspect must track
# geographic extent or features will appear distorted.
HILLSHADE_COLS = 1100
HILLSHADE_ROWS = 750

# DEM elevation grid for dune-ridge masking -- serialised as a JSON array of
# numbers, read by the viewer's JS to replicate the ridge mask applied in the
# static figures (map_utils.add_idw_surface, ridge_mask_threshold = 1.0 m).
# At the 3500x2400 m extent this gives ~22 m/cell, which safely exceeds the
# viewer's pixel-block rendering step (~15 px) while keeping the embedded
# grid under ~80 KB of JSON. Aspect tracks E-span/N-span.
DEM_GRID_COLS = 160
DEM_GRID_ROWS = 110
RIDGE_MASK_THRESHOLD = 1.0   # metres -- matches map_utils.add_idw_surface default


# ============================================================================
# HILLSHADE BASE LAYER
# ============================================================================

def build_hillshade_base64(site_polygon_xy=None):
    """
    Build a site-masked greyscale hillshade PNG of the viewer extent, returned
    as a base64-encoded data URI string ready to embed in HTML.

    The hillshade is computed from newborough_dem.tif using the same LightSource
    parameters as utils.map_utils.load_dem_hillshade (azimuth 315 deg NW,
    altitude 35 deg, vertical exaggeration 3) so the viewer basemap matches
    the static figures in the rest of the pipeline.

    Returns an empty string if the DEM, rasterio, matplotlib, or PIL are not
    available -- the JS drawBg() function falls back to the flat green fill
    in that case, so the viewer remains functional.
    """
    # Viewer extent (single source of truth -- module-level VIEWER_* constants).
    EMIN, EMAX = VIEWER_EMIN, VIEWER_EMAX
    NMIN, NMAX = VIEWER_NMIN, VIEWER_NMAX

    try:
        import rasterio
        from rasterio.windows import from_bounds
        from matplotlib.colors import LightSource
        from PIL import Image
        import base64
        import io
    except ImportError as exc:
        info(f"Hillshade skipped (missing dependency: {exc}).")
        return ""

    if not DATA_DEM.exists():
        info(f"Hillshade skipped (DEM not found at {DATA_DEM}).")
        return ""

    try:
        with rasterio.open(str(DATA_DEM)) as src:
            # Crop to viewer extent to avoid reading the whole DEM.
            window = from_bounds(EMIN, NMIN, EMAX, NMAX, transform=src.transform)
            dem = src.read(1, window=window, boundless=True,
                           fill_value=np.nan).astype(float)
            win_transform = src.window_transform(window)
            res_x = abs(win_transform.a)
            res_y = abs(win_transform.e)
            if src.nodata is not None:
                dem[dem == src.nodata] = np.nan

        # Resample to target render resolution. scipy.ndimage.zoom with
        # order=1 (bilinear) hits the target shape exactly regardless of
        # whether the source DEM is coarser or finer than HILLSHADE_COLS/
        # ROWS -- the previous integer-factor block-mean implementation
        # silently skipped downsampling whenever src_dim < 2 x target_dim.
        # Pre-resample NaNs are set to 0 so they don't propagate through
        # the bilinear interpolation; the alpha mask below hides those
        # cells from the final PNG.
        from scipy.ndimage import zoom as _zoom
        rows, cols = dem.shape
        nan_mask = np.isnan(dem)
        dem_filled = np.where(nan_mask, 0.0, dem)
        zoom_y = HILLSHADE_ROWS / rows
        zoom_x = HILLSHADE_COLS / cols
        dem_ds = _zoom(dem_filled, (zoom_y, zoom_x), order=1)
        # Propagate a nodata mask to the target grid (nearest-neighbour is
        # right here because we want sharp edges on the nodata boundary).
        nan_ds = _zoom(nan_mask.astype(np.float32),
                       (zoom_y, zoom_x), order=0) > 0.5
        dem_ds = np.where(nan_ds, np.nan, dem_ds)
        # Effective resolution after resampling -- used only for hillshade
        # illumination intensity.
        ds_res_x = res_x * (cols / dem_ds.shape[1])
        ds_res_y = res_y * (rows / dem_ds.shape[0])

        # Hillshade needs finite values; the sea/nodata regions get a flat
        # fill for the illumination calculation but will be masked out below.
        filled = np.nan_to_num(dem_ds, nan=0.0)
        ls = LightSource(azdeg=315.0, altdeg=35.0)
        hs = ls.hillshade(filled, vert_exag=3.0, dx=ds_res_x, dy=ds_res_y)

        # Map hillshade [0..1] onto the same greyscale range that
        # matplotlib's pcolormesh uses (vmin=0.2, vmax=1.0 -- see
        # load_dem_hillshade). The image is emitted OPAQUE; the viewer blends
        # it at VIEWER_HILLSHADE_ALPHA and the user moves that with a slider.
        # Baking the alpha in, as this did until v2.12.0, made the basemap
        # permanently faint and gave the page no way to strengthen it.
        GREY_LEVELS = VIEWER_HILLSHADE_GREY_LEVELS
        grey_f = np.clip((hs - 0.2) / 0.8, 0.0, 1.0)
        grey_q = np.round(grey_f * (GREY_LEVELS - 1)) / (GREY_LEVELS - 1)
        grey = (grey_q * 255.0).astype(np.uint8)

        # Alpha channel: transparent outside DEM coverage, outside the viewer
        # extent, and outside the site boundary polygon.
        alpha = np.full(grey.shape, 255, dtype=np.uint8)  # blended client-side
        alpha[np.isnan(dem_ds)] = 0

        # Site-polygon mask. The viewer canvas has N increasing upward
        # (Y inverted), so build the pixel grid in matching orientation.
        if site_polygon_xy is not None and len(site_polygon_xy) >= 3:
            try:
                from shapely.geometry import Polygon as _SP
                from shapely import contains_xy as _contains_xy
                site_poly = _SP([(float(p[0]), float(p[1]))
                                 for p in site_polygon_xy])
                out_rows, out_cols = grey.shape
                col_edges = np.linspace(EMIN, EMAX, out_cols + 1)
                row_edges = np.linspace(NMAX, NMIN, out_rows + 1)
                col_centres = 0.5 * (col_edges[:-1] + col_edges[1:])
                row_centres = 0.5 * (row_edges[:-1] + row_edges[1:])
                EE, NN = np.meshgrid(col_centres, row_centres)
                inside = _contains_xy(site_poly, EE, NN)
                alpha[~inside] = 0
            except Exception as exc:
                warn(f"Site-mask step skipped: {exc}")

        # RGBA image: R=G=B=grey, A=alpha.
        rgba = np.dstack([grey, grey, grey, alpha])
        img = Image.fromarray(rgba, mode="RGBA")
        buf = io.BytesIO()
        img.save(buf, format="PNG", optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        size_kb = len(b64) / 1024
        print(f"  Hillshade: {img.size[0]}x{img.size[1]} px, "
              f"{size_kb:.1f} KB base64")
        return f"data:image/png;base64,{b64}"

    except Exception as exc:
        warn(f"Hillshade build failed: {exc}")
        return ""


def build_dem_grid(site_polygon_xy=None):
    """
    Build a downsampled DEM elevation grid covering the viewer extent, for
    use in the viewer's JS ridge-masking step.

    Returns a dict with 'rows' (int), 'cols' (int), 'data' (flat list of
    elevation values in m AOD, row-major, top-to-bottom), and 'nodata'
    (a sentinel number used where DEM is absent or outside the site polygon).
    If DEM/rasterio is unavailable, returns an empty dict -- the viewer then
    falls back to un-masked interpolation, matching the pre-masking behaviour.

    Grid geometry matches the viewer canvas: row 0 is the top (northernmost),
    columns increase eastward. Cell centres are used; edges implied by
    DEM_GRID_COLS x DEM_GRID_ROWS spanning EMIN..EMAX x NMIN..NMAX.
    """
    EMIN, EMAX = VIEWER_EMIN, VIEWER_EMAX
    NMIN, NMAX = VIEWER_NMIN, VIEWER_NMAX
    NODATA = -9999.0

    try:
        import rasterio
        from rasterio.windows import from_bounds
    except ImportError as exc:
        info(f"DEM grid skipped (missing dependency: {exc}).")
        return {}

    if not DATA_DEM.exists():
        info(f"DEM grid skipped (DEM not found at {DATA_DEM}).")
        return {}

    try:
        with rasterio.open(str(DATA_DEM)) as src:
            window = from_bounds(EMIN, NMIN, EMAX, NMAX, transform=src.transform)
            dem = src.read(1, window=window, boundless=True,
                           fill_value=np.nan).astype(float)
            if src.nodata is not None:
                dem[dem == src.nodata] = np.nan

        # Resample to target grid. scipy.ndimage.zoom with order=1 (bilinear)
        # guarantees the output shape is exactly DEM_GRID_ROWS x DEM_GRID_COLS,
        # irrespective of source resolution. NaN handling matches the hillshade
        # builder: zeros are substituted pre-resample, then a nearest-neighbour
        # nodata mask is reapplied.
        from scipy.ndimage import zoom as _zoom
        rows, cols = dem.shape
        nan_mask = np.isnan(dem)
        dem_filled = np.where(nan_mask, 0.0, dem)
        zoom_y = DEM_GRID_ROWS / rows
        zoom_x = DEM_GRID_COLS / cols
        dem_ds = _zoom(dem_filled, (zoom_y, zoom_x), order=1)
        nan_ds = _zoom(nan_mask.astype(np.float32),
                       (zoom_y, zoom_x), order=0) > 0.5
        dem_ds = np.where(nan_ds, np.nan, dem_ds)

        out_rows, out_cols = dem_ds.shape

        # Site-polygon mask -- we only care about masking *inside* the site,
        # but values outside are harmless (they'd be masked by the viewer's
        # site check anyway).
        if site_polygon_xy is not None and len(site_polygon_xy) >= 3:
            try:
                from shapely.geometry import Polygon as _SP
                from shapely import contains_xy as _contains_xy
                site_poly = _SP([(float(p[0]), float(p[1]))
                                 for p in site_polygon_xy])
                col_edges = np.linspace(EMIN, EMAX, out_cols + 1)
                row_edges = np.linspace(NMAX, NMIN, out_rows + 1)
                col_centres = 0.5 * (col_edges[:-1] + col_edges[1:])
                row_centres = 0.5 * (row_edges[:-1] + row_edges[1:])
                EE, NN = np.meshgrid(col_centres, row_centres)
                inside = _contains_xy(site_poly, EE, NN)
                dem_ds = np.where(inside, dem_ds, np.nan)
            except Exception as exc:
                warn(f"DEM grid site-mask skipped: {exc}")

        # Serialise: replace NaN with sentinel, round to 2 dp, flatten.
        flat = np.where(np.isnan(dem_ds), NODATA, dem_ds).round(2).flatten()
        # Ensure native Python floats for JSON (not numpy.float64).
        data = [float(v) for v in flat]
        size_kb = len(str(data)) / 1024
        print(f"  DEM grid: {out_cols}x{out_rows} cells, "
              f"~{size_kb:.1f} KB JSON")
        return {
            "cols": int(out_cols),
            "rows": int(out_rows),
            "emin": float(EMIN), "emax": float(EMAX),
            "nmin": float(NMIN), "nmax": float(NMAX),
            "nodata": float(NODATA),
            "data": data,
        }

    except Exception as exc:
        warn(f"DEM grid build failed: {exc}")
        return {}


# ============================================================================
# DATA LOADING
# ============================================================================

def _decode_rows(Wv, fixed_W, fixed_z):
    """What the browser computes from the embedded operator: the sparsified, rounded
    well weights and the folded anchor term, renormalised over the row. Used only to
    check the embedding reproduces the dense operator."""
    sc = 10 ** VIEWER_KRIG_WEIGHT_DP
    Wr = np.where(np.abs(Wv) >= VIEWER_KRIG_WEIGHT_MIN, np.round(Wv * sc) / sc, 0.0)
    return Wr, fixed_W @ fixed_z, fixed_W.sum(axis=1)


def build_kriging_operator(wt, maod, site_xy):
    """The viewer's water table: Script 01b's mean-state kriging system (its drift,
    variogram, coastal head, well set and kept boundary parts, read from its committed
    outputs through utils.water_table.recorded_system) evaluated as weights on a
    VIEWER_KRIG_GRID_M grid over the site. The browser forms head = W.h + c, so a
    scenario's per-well change enters exactly. Wells in 01b's set that the viewer does
    not carry (EXCLUDE_WELLS, or no location/cluster row) and the anchors are folded
    into c per season; lake and ridge-well heads follow the season, sea and river are
    fixed. Returns (operator dict for the page, check dict) or (None, reason)."""
    from shapely.geometry import Polygon                        # noqa: PLC0415
    import shapely                                              # noqa: PLC0415
    from utils.water_table import recorded_system, kriging_weights, network_states  # noqa: PLC0415
    from utils.paths import out_01b_surface                    # noqa: PLC0415
    import rasterio                                             # noqa: PLC0415
    if not OUT_01B_REPORT_NUMBERS.exists():
        return None, f"{OUT_01B_REPORT_NUMBERS.name} not found (run Script 01b)"
    idx = maod.index
    seasons = {"annual": idx, "winter": idx[idx.month.isin(WINTER_MONTHS)],
               "summer": idx[idx.month.isin(SUMMER_MONTHS)]}
    _, states = network_states()
    seasons_chk = dict(seasons, check=states["mean"])          # 01b's own mean state, for the check only
    sysd = recorded_system(seasons_chk)
    w01 = sysd["wells"]
    pos = {k: i for i, k in enumerate(wt["id"].tolist())}      # the page's WELLS order
    in_v = w01["well"].map(pos)
    vmask = in_v.notna().values
    info(f"kriging operator: 01b {sysd['drift']!r} drift, {len(w01)} wells ({vmask.sum()} carried by the viewer, "
         f"{(~vmask).sum()} held at their seasonal mean: {', '.join(w01.loc[~vmask, 'well'])}), "
         f"{len(sysd['anchor_xy'])} anchors")

    res = VIEWER_KRIG_GRID_M
    cols = int(np.ceil((VIEWER_EMAX - VIEWER_EMIN) / res)); rows = int(np.ceil((VIEWER_NMAX - VIEWER_NMIN) / res))
    gx = VIEWER_EMIN + (np.arange(cols) + 0.5) * res; gy = VIEWER_NMAX - (np.arange(rows) + 0.5) * res
    GX, GY = np.meshgrid(gx, gy)
    site = Polygon(site_xy).buffer(1.5 * res)                 # one node beyond the outline, for the bilinear edge
    node = shapely.contains_xy(site, GX, GY).ravel()
    T = np.column_stack([GX.ravel()[node], GY.ravel()[node]])
    xy = np.vstack([w01[["E", "N"]].values, sysd["anchor_xy"]])
    D = tD = None
    if sysd["drift_at"] is not None:
        D, tD = sysd["drift_at"](xy), sysd["drift_at"](T)
    W = kriging_weights(xy, T, sysd["vgm"], D, tD)
    nw = len(w01)
    Wv = W[:, :nw][:, vmask]
    fixed_W = np.hstack([W[:, :nw][:, ~vmask], W[:, nw:]])
    fz = {sn: np.concatenate([w01.loc[~vmask, f"head_{sn}"].values, sysd["anchor_head"][sn]]) for sn in seasons_chk}
    Wr, c_chk, a = _decode_rows(Wv, fixed_W, fz["check"])

    # Check: the embedding reproduces 01b's mean surface at check nodes, and the dense
    # operator is exact at the wells.
    z_chk_v = w01.loc[vmask, "head_check"].values
    h_emb = (c_chk + Wr @ z_chk_v) / (a + Wr.sum(axis=1))
    with rasterio.open(out_01b_surface("mean")) as s01:
        A = s01.read(1).astype(float)
        if s01.nodata is not None:
            A[A == s01.nodata] = np.nan
        r_, c_ = rasterio.transform.rowcol(s01.transform, T[:, 0], T[:, 1])
        r_, c_ = np.asarray(r_), np.asarray(c_)
        ok = (r_ >= 0) & (r_ < A.shape[0]) & (c_ >= 0) & (c_ < A.shape[1])
        ref = np.full(len(T), np.nan); ref[ok] = A[r_[ok], c_[ok]]
    both = np.where(np.isfinite(ref))[0]
    pick = both[np.linspace(0, len(both) - 1, VIEWER_KRIG_CHECK_POINTS).round().astype(int)]
    # 01b's raster holds node centres of its own grid; compare the operator AT those centres.
    ctr = np.column_stack(rasterio.transform.xy(s01.transform, r_[pick], c_[pick]))
    Dc = None if sysd["drift_at"] is None else sysd["drift_at"](ctr)
    Wc = kriging_weights(xy, ctr, sysd["vgm"], D, Dc)
    zc = np.concatenate([w01["head_check"].values, sysd["anchor_head"]["check"]])
    Wcv, fWc = Wc[:, :nw][:, vmask], np.hstack([Wc[:, :nw][:, ~vmask], Wc[:, nw:]])
    Wcr, cc, ac = _decode_rows(Wcv, fWc, np.concatenate([w01.loc[~vmask, "head_check"].values,
                                                           sysd["anchor_head"]["check"]]))
    h_ctr = (cc + Wcr @ z_chk_v) / (ac + Wcr.sum(axis=1))
    d_pts = np.abs(h_ctr - ref[pick])
    Ww = kriging_weights(xy, w01[["E", "N"]].values, sysd["vgm"], D,
                         None if D is None else D[:nw])
    d_wells = np.abs(Ww @ zc - w01["head_check"].values)
    d_sparse = np.abs(h_emb - (W @ zc))
    chk = {"check_points_max_m": float(d_pts.max()), "wells_max_m": float(d_wells.max()),
           "sparsified_max_m": float(d_sparse.max()), "nodes": int(len(T))}
    result("operator check", f"{VIEWER_KRIG_CHECK_POINTS} check points vs 01b mean surface max {d_pts.max():.4f} m; "
           f"exact at the wells to {d_wells.max():.2e} m; sparsified vs dense max {d_sparse.max():.4f} m "
           f"over {len(T)} nodes")
    if max(d_pts.max(), d_wells.max(), d_sparse.max()) > VIEWER_KRIG_CHECK_TOL_M:
        return None, (f"embedded operator misses the {VIEWER_KRIG_CHECK_TOL_M} m check "
                      f"(points {d_pts.max():.4f}, wells {d_wells.max():.4f}, sparsified {d_sparse.max():.4f} m)")

    # Embedding: node flat indices, and the weights dense by node (row-major over the
    # page wells in "wi"): on this variogram (range at its bound) most weights are
    # non-negligible, so a sparse index list would cost more than it saves.
    sc = 10 ** VIEWER_KRIG_WEIGHT_DP
    wi = in_v[vmask].astype(int).tolist()
    mm = lambda v: np.round(v * 1000).astype(int).tolist()     # noqa: E731  metres to mm
    op = {"res": res, "x0": float(gx[0]), "y0": float(gy[0]), "cols": cols, "rows": rows,
          "node": np.nonzero(node)[0].tolist(), "wi": wi, "w": np.round(Wr * sc).astype(int).ravel().tolist(),
          "ws": sc, "a": np.round(a * sc).astype(int).tolist(),
          "c": {sn: mm(_decode_rows(Wv, fixed_W, fz[sn])[1]) for sn in seasons}}
    kept_n = int((Wr != 0).sum())
    info(f"kriging operator: {len(T)} nodes x {len(wi)} wells; {kept_n / max(Wv.size, 1):.1%} of the weights "
         f"non-zero at |w| >= {VIEWER_KRIG_WEIGHT_MIN:g}, {VIEWER_KRIG_WEIGHT_DP} dp")
    return op, chk


def _norm(s):
    return str(s).lower().replace(" ", "").replace("-", "").strip()


def load_data():
    """Load and merge all required pipeline intermediates."""
    loc  = pd.read_csv(INT_LOCATIONS)
    loc["id"] = loc["Match_ID"].apply(_norm)
    cl   = pd.read_csv(INT_CLUSTER_STATS)
    cl["id"] = cl["Match_ID"].apply(_norm)
    md   = pd.read_csv(INT_MASTER_DATA)
    md["id"] = md["Name_Original"].apply(_norm)
    elev = pd.read_csv(INT_WELL_ELEVATIONS)
    elev["id"] = elev["Name_norm"].apply(_norm)
    maod = pd.read_csv(INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    maod.columns = [_norm(c) for c in maod.columns]
    maod = maod.loc[MONITOR_START:MONITOR_END]
    clim = pd.read_csv(INT_CLIMATE, parse_dates=["Date"], index_col="Date")
    clim = clim.loc[MONITOR_START:MONITOR_END]
    sy_df = None
    if OUT_18_WELL_SY_TABLE.exists():
        sy_df = pd.read_csv(OUT_18_WELL_SY_TABLE)
        wcol = ("Well_Normalised" if "Well_Normalised" in sy_df.columns else "Well")
        sy_df["id"] = sy_df[wcol].apply(_norm)
    else:
        warnings.warn(f"{OUT_18_WELL_SY_TABLE.name} not found -- cluster defaults used.")
    return loc, cl, md, elev, maod, clim, sy_df


def build_well_table(loc, cl, md, elev, maod, clim, sy_df):
    """Build per-well table with heads, betas, Sy, and coordinates."""
    P_bar   = clim["P_m"].mean()
    PET_bar = clim["PET"].mean()
    wm = clim[clim.index.month.isin(WINTER_MONTHS)]
    sm = clim[clim.index.month.isin(SUMMER_MONTHS)]
    # Monthly climatology for display in the viewer (in mm/month)
    monthly = clim.groupby(clim.index.month).agg(
        P_m=("P_m", "mean"), PET=("PET", "mean"))
    monthly_P_mm   = (monthly["P_m"] * 1000.0).round(1).to_dict()   # m -> mm
    monthly_PET_mm = (monthly["PET"] * 1000.0).round(1).to_dict()   # m -> mm
    # 12-element calendar-ordered arrays in metres, used by the v2.8.0 ΔMSL5
    # row (computed in Python for the summary CSV and serialised to JS for
    # the live viewer table).  Index 0 = January, 11 = December.  Mirrors
    # Script 26b's monthly_P_m / monthly_PET_m construction.
    monthly_P_m_arr   = [float(monthly["P_m"].get(m, 0.0))  for m in range(1, 13)]
    monthly_PET_m_arr = [float(monthly["PET"].get(m, 0.0))  for m in range(1, 13)]
    climate_stats = {
        "annual": (P_bar, PET_bar),
        "winter": (wm["P_m"].mean(), wm["PET"].mean()),
        "summer": (sm["P_m"].mean(), sm["PET"].mean()),
        "monthly_P_mm": monthly_P_mm,
        "monthly_PET_mm": monthly_PET_mm,
        "monthly_P_m_arr":   monthly_P_m_arr,
        "monthly_PET_m_arr": monthly_PET_m_arr,
    }
    # in_forest is LAND COVER, from the committed plantation outline (Script 01).
    # D-046: cluster is behaviour, canopy is land cover, and they disagree at
    # nine wells here. Interception is a canopy effect, so it must key on this
    # flag and not on cluster membership. Loud if absent — a silent fallback to
    # cluster is the defect this replaces.
    if "in_forest" not in loc.columns:
        raise KeyError("01_locations.csv has no in_forest column — Script 01 "
                       "derives it; interception cannot key on land cover "
                       "without it (D-046)")
    wt = loc[["id", "E", "N", "in_forest"]].copy()
    wt = wt.merge(cl[["id", "Cluster"]], on="id", how="left")
    # D-348: the wells a cluster-level quantity (a cluster mean or median of per-well responses) uses -
    # In_Cluster_Level in 02_cluster_stats (boundary and set-aside wells out). Per-well rows keep every well.
    from utils.cluster_series import in_cluster_level
    wt["_lvl"] = wt["id"].isin(set(cl.loc[in_cluster_level(cl), "id"]))
    # 2.35.0 (D-332, phase 2b): b1-b3 are MODEL A (they feed only well_A, the _model_a sets, and the
    # fitted-well flags); Script 03 1.31.0 moved Model A to the *_model_a columns.
    wt = wt.merge(
        md[["id", "beta_1_recharge_model_a", "beta_2_atmospheric_draw_model_a",
            "beta_3_drainage_model_a"]].rename(columns={
            "beta_1_recharge_model_a": "b1",
            "beta_2_atmospheric_draw_model_a": "b2",
            "beta_3_drainage_model_a": "b3",
        }), on="id", how="left")
    # 2.33.0 (D-332): the viewer's basis toggle is gone with the one-month rate; p3w (Model A's
    # comparison-window beta_3 p-value) still feeds the _model_a sensitivity sets, and b1f-b3f are no
    # longer embedded in the page.
    # Second coefficient basis for the viewer's toggle (D-034). 03_master_data
    # is the comparison-window fit, so the viewer has always run on the recent
    # record; 03_15 carries the same wells on their full records. Both are
    # embedded and the user chooses, because a tool that silently picks one
    # basis is the thing that made this question hard to see in the first place.
    if OUT_03_PER_WELL_WINDOW_SENS.exists():
        _pw = pd.read_csv(OUT_03_PER_WELL_WINDOW_SENS)
        _pw["id"] = _pw["Name_Original"].apply(_norm)
        _full = _pw[_pw["basis"] == "full_record"]
        wt = wt.merge(_full[["id", "beta_1_recharge_model_a", "beta_2_atmospheric_draw_model_a",
                             "beta_3_drainage_model_a", "pvalue_beta_3_model_a"]].rename(columns={
            "beta_1_recharge_model_a": "b1f", "beta_2_atmospheric_draw_model_a": "b2f",
            "beta_3_drainage_model_a": "b3f", "pvalue_beta_3_model_a": "p3f"}), on="id", how="left")
        _win = _pw[_pw["basis"] == "comparison_window"]
        wt = wt.merge(_win[["id", "pvalue_beta_3_model_a"]].rename(
            columns={"pvalue_beta_3_model_a": "p3w"}), on="id", how="left")
    else:
        warn(f"{OUT_03_PER_WELL_WINDOW_SENS.name} not found - the viewer will "
             "offer only the recent-record basis (run Script 03)")
        for c in ("b1f", "b2f", "b3f", "p3f", "p3w"):
            wt[c] = np.nan

    # Join DEM ground elevation for viewer ridge masking (mirrors the
    # static-figure approach in map_utils.add_idw_surface).
    if "ground_elev_m" in elev.columns:
        wt = wt.merge(elev[["id", "ground_elev_m"]].rename(
            columns={"ground_elev_m": "dem_g"}), on="id", how="left")
    else:
        wt["dem_g"] = np.nan
    heads_all = maod.mean()
    heads_win = maod[maod.index.month.isin(WINTER_MONTHS)].mean()
    heads_sum = maod[maod.index.month.isin(SUMMER_MONTHS)].mean()
    heads_spr = maod[maod.index.month.isin(SPRING_MONTHS)].mean()   # T-38: spring baseline for the wet-area panel
    wt["mh"] = wt["id"].map(heads_all)
    wt["wh"] = wt["id"].map(heads_win)
    wt["sh"] = wt["id"].map(heads_sum)
    wt["ph"] = wt["id"].map(heads_spr)
    if sy_df is not None:
        sy_map = dict(zip(sy_df["id"], sy_df["Sy_median"]))
        wt["sy"] = wt["id"].map(sy_map)
    else:
        wt["sy"] = np.nan
    def fill_sy(row):
        if pd.notna(row["sy"]):
            return row["sy"]
        return SY_DEFAULTS.get(int(row["Cluster"]) if pd.notna(row["Cluster"]) else 3, 0.12)
    wt["sy"] = wt.apply(fill_sy, axis=1)
    wt = wt[~wt["id"].isin(EXCLUDE_WELLS)]
    wt = wt.dropna(subset=["E", "N", "mh"])
    wt = wt.reset_index(drop=True)
    print(f"  Well table: {len(wt)} wells")
    print(f"  beta available: {wt['b1'].notna().sum()} wells")
    print(f"  Forest wells (C4+C3f): {wt['Cluster'].isin(FOREST_CIDS).sum()}")
    print(f"  Cluster-level wells (D-348): {int(wt['_lvl'].sum())} of {len(wt)}")
    print(f"  P_bar  = {P_bar*1000:.2f} mm/mo   PET_bar = {PET_bar*1000:.2f} mm/mo")
    return wt, climate_stats


# ============================================================================
# KML GEOREFERENCING
# ============================================================================

def load_kml_polygons():
    """
    Load KML polygons and reproject EPSG:4326 to EPSG:27700 via pyproj.
    Uses path constants from utils/paths.py (all pointing to DATA_DIR).
    Falls back to hardcoded coordinates for any polygon whose KML is absent.
    """
    HARDCODED = {
        "clearfell": [[241062,363621],[241170,363796],[241354,363679],
                       [241235,363505],[241062,363621]],
        "broadleaf": [[241298,364491],[241316,364469],[241348,364365],
                       [241428,364295],[241424,364259],[241411,364210],
                       [241406,364158],[241607,364051],[241717,364207],
                       [241692,364218],[241654,364245],[241629,364259],
                       [241539,364315],[241465,364360],[241327,364543],
                       [241298,364491]],
        "lake":      [[242613,364937],[242576,364938],[242543,364924],
                       [242512,364902],[242479,364860],[242457,364849],
                       [242429,364818],[242397,364788],[242360,364764],
                       [242352,364750],[242356,364729],[242384,364730],
                       [242405,364749],[242435,364773],[242476,364786],
                       [242507,364807],[242531,364822],[242554,364832],
                       [242574,364853],[242597,364869],[242619,364882],
                       [242631,364899],[242628,364919],[242613,364937]],
        # Fallback forest polygon (used only when kml load fails). The vertices
        # touching N=365100 were clipped against the old viewer NMAX=365100 and
        # now extend beyond the new NMAX=364800; minor visual issue only since
        # the live KML path is the primary source.
        "forest":    [[241554,364966],[241380,364725],[241715,364622],
                       [241805,364349],[241024,363184],[240920,363331],
                       [240650,363417],[240650,365100],[241409,365100],
                       [241554,364966]],
        "site":      [[241088,362784],[240016,363370],[240000,364300],
                       [240954,365000],[241436,365096],[242932,365034],
                       [243680,364434],[243762,364180],[243604,363794],
                       [243962,363656],[243816,363012],[243036,362266],
                       [242066,362294],[241780,362156],[241088,362784]],
    }
    polys = {}
    try:
        import fiona
        fiona.drvsupport.supported_drivers["KML"] = "rw"
        import geopandas as gpd

        def kml_to_bng(path):
            if path is None or not Path(path).exists():
                return []
            gdf = gpd.read_file(str(path), driver="KML")
            gdf = gdf.set_crs(epsg=4326, allow_override=True).to_crs("EPSG:27700")
            results = []
            for _, row in gdf.iterrows():
                geom = row.geometry
                nm = str(row.get("Name", "")) if "Name" in row.index else ""
                if geom is None:
                    continue
                def pts_from(g):
                    if g.geom_type == "Polygon":
                        return [[round(x), round(y)]
                                for x, y in zip(g.exterior.xy[0], g.exterior.xy[1])]
                    if g.geom_type == "LineString":
                        return [[round(x), round(y)] for x, y in zip(g.xy[0], g.xy[1])]
                    if g.geom_type == "Point":
                        return [[round(geom.x), round(geom.y)]]
                    if "Multi" in g.geom_type:
                        return pts_from(list(g.geoms)[0])
                    return []
                pts = pts_from(geom)
                if pts:
                    results.append({"name": nm, "pts": pts,
                                    "kind": geom.geom_type})
            return results

        cf = kml_to_bng(DATA_KML_CLEARFELL)
        if cf:
            polys["clearfell"] = cf[0]["pts"]
            print(f"  clearfell.kml: {len(polys['clearfell'])} pts")

        ft = kml_to_bng(DATA_KML_FEATURES)
        tracks = []
        for f in ft:
            nm_lower = f["name"].lower()
            if "Line" in f.get("kind", ""):
                # Every linear feature in Features.kml: the four named paths and
                # the unnamed Line N series. Carried as one layer with names, so
                # the viewer can label them and the reader can see what each is.
                tracks.append({"name": f["name"], "pts": f["pts"]})
            elif "llyn" in nm_lower or "rhos" in nm_lower or "lake" in nm_lower:
                polys["lake"] = f["pts"]
            elif "forest" in nm_lower or "plantation" in nm_lower:
                polys["forest_raw"] = f["pts"]
        if tracks:
            polys["tracks"] = tracks
        if ft:
            print(f"  Features.kml: found "
                  f"{[k for k in ('lake','forest_raw') if k in polys]}"
                  f" + {len(tracks)} line feature(s)")

        bl = kml_to_bng(KML_BROADLEAF)
        if bl:
            polys["broadleaf"] = bl[0]["pts"]
            print(f"  broadleaf_restock.kml: {len(polys['broadleaf'])} pts")

        merged = load_site_outline()
        if merged is not None:
            try:
                simp = merged.simplify(100, preserve_topology=True)
                if simp.geom_type == "Polygon":
                    polys["site"] = [[round(x), round(y)]
                                     for x, y in zip(simp.exterior.xy[0], simp.exterior.xy[1])]
                else:
                    biggest = max(list(simp.geoms), key=lambda p: p.area)
                    polys["site"] = [[round(x), round(y)]
                                     for x, y in zip(biggest.exterior.xy[0], biggest.exterior.xy[1])]
                print(f"  site outline: {len(polys['site'])} pts (simplified)")
            except Exception as e:
                print(f"  [WARNING] site outline not simplified ({e}) — viewer drawn without it")

        if "forest_raw" in polys:
            try:
                from shapely.geometry import Polygon as _FP
                fp = _FP([(p[0], p[1]) for p in polys["forest_raw"]])
                clip = _FP([(VIEWER_EMIN, VIEWER_NMIN), (VIEWER_EMAX, VIEWER_NMIN),
                            (VIEWER_EMAX, VIEWER_NMAX), (VIEWER_EMIN, VIEWER_NMAX)])
                clipped = fp.intersection(clip).simplify(50)
                if not clipped.is_empty:
                    if clipped.geom_type == "Polygon":
                        polys["forest"] = [[round(x), round(y)]
                                            for x, y in zip(clipped.exterior.xy[0], clipped.exterior.xy[1])]
                    else:
                        lg = max(list(clipped.geoms), key=lambda g: g.area)
                        polys["forest"] = [[round(x), round(y)]
                                            for x, y in zip(lg.exterior.xy[0], lg.exterior.xy[1])]
                    print(f"  Forest (clipped): {len(polys['forest'])} pts")
            except Exception as e:
                warnings.warn(f"Forest polygon clip failed: {e}")
            del polys["forest_raw"]

    except ImportError:
        warnings.warn("geopandas/fiona not available -- using hardcoded KML coordinates.")

    for key, coords in HARDCODED.items():
        if key not in polys:
            polys[key] = coords
            print(f"  {key}: using hardcoded coordinates (KML not loaded)")

    return polys


# ============================================================================
# SERIALISATION HELPERS
# ============================================================================

def _r(v, d=4):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    return round(float(v), d)


def _wa_js(embed: str) -> str:
    """The scenario wet-area panel JS (D-178, T-38). Returned as a .format ARGUMENT,
    so its braces stay literal. Two windows: winter (Nov-Mar, the curves' native frame,
    when the slacks flood) and spring (Mar-May, the ecological MSL5 baseline). Each level
    is the median over reference wells of (head mAOD - ground elevation) plus that cluster's
    per-window scenario dh (WINTER_DH / MSL5). A note points to the summer / P_flood story."""
    NOTE = ("Hectares are totals for the warren study area; ground outside it is not assessed, not dry "
            "— an illustration of the area–level relationship, not a flood map. These are first-order "
            "level shifts: the large climate signal is in the <strong>summer minimum</strong> (habitat drought "
            "stress) and in the winter rainfall a slack needs to flood at all (<strong>P<sub>flood</sub></strong>), "
            "not in these extents — for the climate projections see " + self_refs.cite_html("Paper M") + ", Sections 3.7 "
            "and 4.8, and for P<sub>flood</sub> the technical report on this site. Projected winters are "
            "wetter and projected summer minima deeper, pulling the winter figure in opposite directions, and the "
            "multi-month antecedent memory that decides real flooding is not carried here.")
    SCRAPE = (" <b>Scrape scenario:</b> this is the scenario level through an UNCHANGED slack floor; a scrape "
              "reshapes the ground the curves do not represent.")
    return (
        "var WET_AREA=" + embed + ";\n"
        "function waAreas(curves,range,h){var lo=range[0],hi=range[1],hc=Math.max(lo,Math.min(hi,h)),"
        "o={clipped:(h<lo||h>hi)};['open_water','wet_floor'].forEach(function(k){var c=curves[k],"
        "A=c.a*Math.exp(c.b*hc),s=c.sigma_factor||1;o[k]={A:A,lo:A/s,hi:A*s};});return o;}\n"
        "function _waMed(a){a=a.slice().sort(function(x,y){return x-y;});var n=a.length;"
        "return n?(n%2?a[(n-1)/2]:0.5*(a[n/2-1]+a[n/2])):null;}\n"
        "function _waLevels(hkey,dhmap){var b=[],s=[];for(var i=0;i<WELLS.length;i++){var w=WELLS[i];"
        "if(!w.rf||w[hkey]==null||w.dg==null)continue;var base=w[hkey]-w.dg;"
        "var d=(dhmap&&dhmap[w.cl]!=null)?dhmap[w.cl]:0;b.push(base);s.push(base+d);}"
        "return b.length<5?null:[_waMed(b),_waMed(s)];}\n"
        "function _waTable(title,lev,sub){if(!lev)return '';var cv=WET_AREA.curves,rng=WET_AREA.fitted_range_m,"
        "A0=waAreas(cv,rng,lev[0]),A1=waAreas(cv,rng,lev[1]);"
        "function r(nm,k){var b=A0[k],s=A1[k],dd=s.A-b.A;return '<tr><td>'+nm+'</td>"
        "<td>'+b.A.toFixed(1)+' <span style=\"color:#888\">('+b.lo.toFixed(1)+'–'+b.hi.toFixed(1)+')</span></td>"
        "<td>'+s.A.toFixed(1)+' <span style=\"color:#888\">('+s.lo.toFixed(1)+'–'+s.hi.toFixed(1)+')</span></td>"
        "<td>'+(dd>=0?'+':'')+dd.toFixed(1)+'</td></tr>';}"
        "var beyond=(A0.open_water.clipped||A1.open_water.clipped||A0.wet_floor.clipped||A1.wet_floor.clipped);"
        "return '<div style=\"font-weight:600;margin:8px 0 2px\">'+title+'</div>'"
        "+'<table style=\"width:100%;border-collapse:collapse;font-size:12px\"><tr><th style=\"text-align:left\"></th>"
        "<th>baseline</th><th>scenario</th><th>Δ ha</th></tr>'+r('Open water','open_water')+r('Wet floor','wet_floor')+'</table>'"
        "+'<div style=\"font-size:10.5px;color:#777;margin:2px 0 0\">'+sub+(beyond?' Held at the fitted level range.':'')+'</div>';}\n"
        "function renderWetArea(){var el=document.getElementById('wetArea');if(!el)return;"
        "if(!WET_AREA||!WET_AREA.curves){el.style.display='none';if(!window._waW){console.warn("
        "'[wet area] living/wet_area_model.json was absent at build; wet-area panel hidden. "
        "Regenerate: python3 tools/sentinel_wet_floor.py --emit-feed && python3 src/19_spatial_groundwater.py');"
        "window._waW=1;}return;}el.style.display='block';"
        "var winter=_waLevels('wh',typeof WINTER_DH!=='undefined'?WINTER_DH:null);"
        "var spring=_waLevels('ph',typeof MSL5!=='undefined'?MSL5:null);"
        "var scrape=(typeof CUR_SC!=='undefined'&&/scrape/i.test(CUR_SC));"
        "var html='<div style=\"font-weight:600;margin:6px 0 2px\">Slack-floor wet area — warren study area'"
        "+(WET_AREA.study_area_ha!=null?', '+WET_AREA.study_area_ha.toFixed(2)+' ha':'')+'</div>'"
        "+_waTable('Winter (Nov–Mar) — when the slacks flood',winter,'On the curves’ native winter frame.')"
        "+_waTable('Spring (Mar–May) — the ecological baseline (MSL5)',spring,'Curves are winter-fitted, so spring areas are indicative.')"
        "+'<div style=\"font-size:11px;color:#666;margin-top:6px\">" + NOTE + "'"
        "+(scrape?'" + SCRAPE + "':'')"
        "+'</div>';el.innerHTML=html;}\n"
    )

def serialise_wells(wt, sets=None):
    def _set(t):
        return None if t is None else [_r(v, 10) for v in t]
    rows = []
    for _, r in wt.iterrows():
        pB, oB = paired_sets(r, sets) if sets is not None else (None, None)
        cl_int = int(r["Cluster"]) if pd.notna(r["Cluster"]) else 3
        rows.append({"n": r["id"], "cl": cl_int,
                     "E": round(float(r["E"])), "N": round(float(r["N"])),
                     "mh": _r(r["mh"],3), "wh": _r(r["wh"],3), "sh": _r(r["sh"],3),
                     "ph": _r(r.get("ph"),3),
                     "sy": _r(r["sy"],4),
                     # 2.33.0 (D-332): a reference-well flag (an SSM-fitted well, as b1 was) for the
                     # wet-area panel's well set, in place of the Model A coefficients b1-b3 / b1f-b3f,
                     # which only the retired one-month rate read.
                     "rf": 1 if pd.notna(r["b1"]) else 0,
                     "dg": _r(r.get("dem_g"), 2) if pd.notna(r.get("dem_g")) else None,
                     # "fo": under canopy (land cover), NOT cl in (4,5). The
                     # viewer's go() keys interception on this; cl still selects
                     # WHICH slider value applies. D-046.
                     "fo": 1 if bool(r.get("in_forest")) else 0,
                     # 2.29.0 (D-224): the sustained-response sets, as compute_scenario_summary
                     # uses them (projection_coefficient_sets / paired_sets). 2.33.0 (D-332): Model B
                     # only; the Model A (pA, oA) and depth-dependent (pD, oD) sets are no longer embedded.
                     "pB": _set(pB), "oB": _set(oB)})
    return rows


def serialise_climate(wt, climate_stats):
    out = {}
    h_col_map = {"annual": "mh", "winter": "wh", "summer": "sh"}
    for sea_key in ("annual", "winter", "summer"):
        P, PET = climate_stats[sea_key]
        h_col = h_col_map[sea_key]
        cluster_heads = {}
        for cl_int in sorted(CLUSTER_LABELS):   # D-348: the five groups
            sub = wt[(wt["Cluster"] == cl_int) & wt["_lvl"]][h_col].dropna()   # D-348
            cluster_heads[cl_int] = _r(sub.mean(), 4) if len(sub) else 0.0
        out[sea_key] = {"P": _r(P,7), "PET": _r(PET,7), "cluster_heads": cluster_heads}
    # Monthly climatology (mm/month) for baseline display table
    out["monthly"] = {
        "P_mm":   {str(m): float(v) for m, v in climate_stats["monthly_P_mm"].items()},
        "PET_mm": {str(m): float(v) for m, v in climate_stats["monthly_PET_mm"].items()},
    }
    # 12-element calendar-ordered arrays in metres for the v2.8.0 ΔMSL5
    # row.  JS expects index 0 = January.  Kept separate from monthly.*_mm
    # to avoid unit confusion -- the JS msl5 logic operates in SI metres,
    # matching Script 26b's _compute_monthly_delta_h.
    out["monthly_arrays_m"] = {
        "P":   [_r(v, 10) for v in climate_stats["monthly_P_m_arr"]],
        "PET": [_r(v, 10) for v in climate_stats["monthly_PET_m_arr"]],
    }
    # 2.29.0: the season and spring months the sustained modes average over, from config.
    out["months"] = {"winter": list(WINTER_MONTHS), "summer": list(SUMMER_MONTHS),
                     "shoulder": list(SHOULDER_MONTHS), "spring": list(SPRING_MONTHS)}
    # 2.33.0 (D-332): the Model A cluster means (cluster_betas, cluster_betas_full) and the basis
    # toggle's significance counts are no longer embedded - only the retired one-month rate read them.
    return out


# ============================================================================
HTML_TEMPLATE = r"""<!DOCTYPE html>
<!-- Newborough Warren Hydrological Scenario Viewer v{viewer_version} -->
<!-- Generated by 19_spatial_groundwater.py -->
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="generator" content="19_spatial_groundwater.py v{viewer_version}">
<meta name="viewer-version" content="{viewer_version}">
<title>Newborough Warren — Hydrological Scenario Viewer v{viewer_version}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Libre+Baskerville:ital,wght@0,400;0,700;1,400&family=Source+Sans+3:wght@300;400;600&display=swap" rel="stylesheet">
<style>
:root{{
  --sand:#f4f0e6; --sand-dark:#e8e0cc; --dune:#c8b878;
  --slate:#3a4a52; --slate-light:#5a6e78;
  --water:#4a7a8a; --water-light:#6a9aaa; --water-pale:#e8f2f5;
  --pine:#3d5c3a; --pine-light:#5a7d56;
  --text:#2a3338; --text-light:#5a6a72; --border:#d4c8a8;
}}
*{{box-sizing:border-box;margin:0;padding:0;}}
body{{font-family:'Source Sans 3',sans-serif;font-weight:400;
     font-size:14px;background:var(--sand);color:var(--text);line-height:1.6;}}

/* Header */
header{{background:var(--slate);color:#fff;padding:1.3rem 1.5rem 1.1rem;
       position:relative;overflow:hidden;}}
header::after{{content:'';position:absolute;bottom:0;left:0;right:0;height:3px;
              background:linear-gradient(90deg,var(--dune),var(--water),var(--pine));}}
.site-label{{font-size:0.68rem;font-weight:600;letter-spacing:0.18em;
            text-transform:uppercase;color:var(--dune);margin-bottom:0.45rem;}}
header h1{{font-family:'Libre Baskerville',Georgia,serif;font-weight:700;
          font-size:clamp(1.05rem,2.8vw,1.4rem);line-height:1.25;
          color:#fff;margin-bottom:0.35rem;}}
header p{{font-size:0.78rem;color:rgba(255,255,255,0.58);font-weight:300;}}

/* Layout grid */
.main{{display:flex;gap:0;padding:12px;align-items:stretch;}}
@media(max-width:640px){{.main{{flex-direction:column;}}.ctrl{{width:100%!important;}}}}

/* Controls sidebar */
.ctrl{{background:#fff;border:1px solid var(--border);border-radius:4px;padding:12px;
      width:215px;flex-shrink:0;}}
@media(min-width:641px){{.ctrl{{position:sticky;top:0;max-height:98vh;overflow-y:auto;}}}}
.splitter{{width:8px;cursor:col-resize;background:var(--border);border-radius:3px;
           flex-shrink:0;align-self:stretch;transition:background 0.15s;
           margin:0 2px;}}
.splitter:hover,.splitter.active{{background:var(--water);}}
.ch{{font-size:0.65rem;font-weight:600;letter-spacing:0.15em;text-transform:uppercase;
     color:var(--water);border-bottom:1px solid var(--border);
     padding-bottom:4px;margin-bottom:7px;}}
.sc{{display:block;width:100%;text-align:left;padding:5px 8px;margin-bottom:3px;
     background:transparent;border:1px solid var(--border);border-radius:3px;
     cursor:pointer;font-size:11px;color:var(--text);line-height:1.3;
     font-family:'Source Sans 3',sans-serif;}}
.sc:hover{{background:var(--water-pale);border-color:var(--water-light);}}
.sc.on{{border:1.5px solid var(--water);background:var(--water-pale);
        color:var(--water);font-weight:600;}}
.sc-note{{font-size:10px;color:var(--text-light);line-height:1.45;margin-top:6px;
          padding:5px 8px;background:var(--sand);
          border-left:2px solid var(--dune);border-radius:0 3px 3px 0;}}
.sc-wd{{font-size:9px;font-weight:600;color:#a32020;white-space:nowrap;}}
.sc-wd-note{{border-left-color:#a32020;margin:4px 0 6px;}}
.srow{{display:flex;align-items:center;gap:5px;margin-bottom:5px;}}
.srow label{{font-size:11px;color:var(--text-light);flex:1;}}
.sv{{font-size:10px;font-weight:600;min-width:34px;text-align:right;color:var(--slate);}}
.srow input[type=range]{{flex:1;min-width:0;accent-color:var(--water);}}
.ckrow{{display:flex;align-items:center;gap:6px;margin-bottom:4px;
        font-size:11px;color:var(--text-light);cursor:pointer;}}
.hr{{height:1px;background:var(--border);margin:8px 0;}}

/* Right column */
.rp{{min-width:0;flex:1;display:flex;flex-direction:column;gap:10px;margin-left:12px;}}

/* Season tabs */
.tabs{{display:flex;gap:5px;flex-wrap:wrap;}}
.tab{{padding:4px 11px;border-radius:20px;font-size:11px;border:1px solid var(--border);
      background:transparent;cursor:pointer;color:var(--text-light);
      font-family:'Source Sans 3',sans-serif;}}
.tab.on{{background:var(--slate);color:#fff;border-color:var(--slate);}}

/* Warning banner */
.warn{{background:#fdf5e3;border:1px solid var(--dune);border-left:3px solid var(--dune);
       border-radius:0 3px 3px 0;padding:6px 10px;
       font-size:11px;color:var(--text);line-height:1.45;}}
.warn-extreme{{background:#ffebee;border-color:#ef9a9a;border-left-color:#b71c1c;color:#b71c1c;}}
.disclaimer{{background:var(--sand);border:1px solid var(--border);border-radius:3px;
  padding:8px 10px;font-size:10.5px;color:var(--text-light);line-height:1.45;margin-top:6px;}}
.baseline-label{{font-size:11px;color:var(--text-light);margin-bottom:4px;font-style:italic;}}

/* Metric cards */
.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:6px;}}
@media(max-width:420px){{.metrics{{grid-template-columns:repeat(2,1fr);}}}}
.mg{{background:#fff;border:1px solid var(--border);border-radius:3px;padding:8px 10px;}}
.mg .mg-title{{font-size:10px;font-weight:700;color:var(--text-light);text-transform:uppercase;letter-spacing:.04em;margin-bottom:4px;border-bottom:1px solid var(--border);padding-bottom:3px;}}
.mc{{padding:2px 0;}}
.mc .ml{{font-size:10px;color:var(--text-light);margin-bottom:1px;}}
.mc .mv{{font-size:14px;font-weight:700;}}
.mc .mu{{font-size:10px;color:var(--text-light);}}

/* Panels */
.panel{{background:#fff;border:1px solid var(--border);border-radius:4px;padding:12px;}}
.panel h4{{font-size:11px;font-weight:600;color:var(--slate-light);margin-bottom:6px;
          letter-spacing:0.04em;text-transform:uppercase;}}
.phead{{display:flex;align-items:center;justify-content:space-between;
        margin-bottom:7px;flex-wrap:wrap;gap:5px;}}
.phead h4{{margin:0;}}
.rtabs{{display:flex;gap:4px;flex-wrap:wrap;}}
.rt{{padding:3px 8px;border-radius:3px;font-size:10px;border:1px solid var(--border);
     background:transparent;cursor:pointer;color:var(--text-light);
     font-family:'Source Sans 3',sans-serif;}}
.rt.on{{background:var(--water-pale);border-color:var(--water);
        color:var(--water);font-weight:600;}}

/* Map canvas. Fixed pixel size so the map does not dominate the page on
   wide monitors and does not rescale on desktop when the window is resized.
   On narrow viewports (below 640 px) the wrap shrinks via max-width:100%
   and the canvas follows via width:100%. The aspect ratio (640x440)
   matches the viewer extent E-span / N-span = 3500/2400. */
.mapwrap{{position:relative;width:640px;max-width:100%;height:440px;border-radius:3px;
         resize:both;min-width:320px;min-height:220px;overflow:hidden;}}
.mapwrap canvas{{display:block;width:100%;height:100%;}}
#mapBg{{position:relative;}}
#mapC{{position:absolute;top:0;left:0;cursor:crosshair;}}
.leg{{display:flex;flex-wrap:wrap;align-items:center;gap:7px;
      margin-top:5px;font-size:10px;color:var(--text-light);}}
.ls{{width:10px;height:10px;border-radius:2px;display:inline-block;
     vertical-align:middle;margin-right:2px;}}
.tip{{position:fixed;pointer-events:none;background:rgba(255,255,255,0.95);
     border:1px solid var(--border);border-radius:4px;padding:6px 10px;
     font-size:12px;color:var(--text);line-height:1.5;
     box-shadow:0 2px 8px rgba(0,0,0,0.15);display:none;z-index:1000;
     max-width:320px;white-space:normal;}}

/* Chart + table */
.chwrap{{position:relative;width:100%;height:155px;}}
.tblwrap{{overflow-x:auto;}}
.tbl{{display:grid;grid-template-columns:110px repeat(5,minmax(0,1fr));
      gap:2px;min-width:480px;}}
.th{{font-size:10px;color:var(--text-light);text-align:center;padding:3px 2px;font-weight:600;}}
.tl{{font-size:10px;color:var(--text-light);display:flex;align-items:center;
     padding-right:3px;white-space:nowrap;}}
.tc{{border-radius:2px;padding:4px 3px;text-align:center;font-size:10px;
     font-weight:500;background:var(--sand);color:var(--text);}}

/* Footer */
.nav-links{{background:var(--slate-light);border-bottom:1px solid rgba(255,255,255,0.08);
           padding:0.4rem 1rem;display:flex;gap:0;flex-wrap:wrap;
           position:relative;z-index:500;}}
.nav-links a{{display:block;padding:0.45rem 1rem;font-size:0.75rem;font-weight:600;
             letter-spacing:0.05em;text-transform:uppercase;color:rgba(255,255,255,0.65);
             text-decoration:none;white-space:nowrap;}}
.nav-links a:hover{{color:#fff;}}
.nav-links a.active{{color:#fff;border-bottom:2px solid var(--dune);}}
/* Help dropdown */
.nav-dd{{position:relative;display:inline-block;}}
.nav-dd-btn{{display:block;padding:0.45rem 1rem;font-size:0.75rem;font-weight:600;
             letter-spacing:0.05em;text-transform:uppercase;color:rgba(255,255,255,0.65);
             background:transparent;border:none;cursor:pointer;
             white-space:nowrap;font-family:'Source Sans 3',sans-serif;}}
.nav-dd-btn:hover{{color:#fff;}}
.nav-dd-menu{{position:absolute;top:100%;right:0;min-width:180px;
              background:var(--slate);border:1px solid rgba(255,255,255,0.08);
              border-radius:0 0 3px 3px;padding:0.3rem 0;display:none;
              z-index:600;box-shadow:0 4px 12px rgba(0,0,0,0.25);}}
.nav-dd-menu a{{display:block;padding:0.5rem 1rem;font-size:0.72rem;font-weight:500;
                letter-spacing:0.03em;text-transform:none;color:rgba(255,255,255,0.8);
                text-decoration:none;white-space:nowrap;}}
.nav-dd-menu a:hover{{background:var(--slate-light);color:#fff;}}
.nav-dd.open .nav-dd-menu,.nav-dd:hover .nav-dd-menu{{display:block;}}
footer{{background:var(--slate);color:rgba(255,255,255,0.5);
        font-size:10px;padding:12px 18px;line-height:1.6;margin-top:4px;}}
footer a{{color:var(--dune);text-decoration:none;}}
footer a:hover{{text-decoration:underline;}}
footer .refs{{margin-top:6px;}}
footer .refs ul{{margin:2px 0 0 16px;padding:0;}}
footer .refs li{{margin:1px 0;}}
</style>
</head>
<body>
<header>
  <div class="site-label">Newborough Warren NNR &middot; Anglesey SAC</div>
  <h1>Hydrological Scenario Viewer</h1>
  <p>{n_wells} dipwells &middot; 2005&#8211;2026 monitoring record &middot;
     fitted-floor state-space model &middot; {cite_m}</p>
</header>

<nav class="nav-links">
  <a href="index.html">&#8592; Home</a>
  <a href="seasonal_extremes_scatter.html">Seasonal extremes</a>
  <a href="scenario_viewer.html" class="active">Scenario viewer &#8594;</a>
  <div class="nav-dd" id="helpDd" style="margin-left:auto;">
    <button type="button" class="nav-dd-btn" onclick="toggleHelp(event)">Help <span style="font-size:0.7em;opacity:0.7;">&#x25BE;</span></button>
    <div class="nav-dd-menu">
      <a href="docs/scenario_viewer/reference_manual.pdf" target="_blank" rel="noopener">Reference Manual</a>
      <a href="docs/scenario_viewer/technical_note.pdf" target="_blank" rel="noopener">Technical Note</a>
    </div>
  </div>
</nav>

<div class="main" id="mainGrid">

<div class="ctrl" id="ctrlPanel">
  <div class="ch">Scenarios</div>
  <button class="sc on" id="btn_baseline"    onclick="loadSc('baseline')">Baseline (2005&#8211;2026)</button>
  <button class="sc"    id="btn_ukcp18_2050s" onclick="loadSc('ukcp18_2050s')">UKCP18 2050s (RCP8.5)</button>
  <button class="sc"    id="btn_ukcp18_2080s" onclick="loadSc('ukcp18_2080s')">UKCP18 2080s (RCP8.5)</button>
  <button class="sc"    id="btn_clearfell"   onclick="loadSc('clearfell')">Clearfell (flux sensitivity, C3f)</button>
  <button class="sc"    id="btn_broadleaf"   onclick="loadSc('broadleaf')">Broadleaf conversion</button>
  <button class="sc"    id="btn_thinning"    onclick="loadSc('thinning')">Forest thinning (50% of canopy)</button>
  <div class="sc-note">Clearfell: the estimated result is the step at the felled well, {clearfell_step_text}. The preset is its flux sensitivity: {clearfell_f_pct}% of the canopy&#8217;s interception returned as recharge (the share that reproduces that step), at C3f wells only; C4 and the other forest wells are left unchanged, C4&#8217;s drainage coefficient not being identified. Thinning returns a share in proportion to the canopy removed (half assumed).</div>
  <div class="sc-note">UKCP18 presets are central estimates (50th percentile) under RCP8.5 for Wales, with seasonally-structured perturbations applied to the paper's Winter (Nov&#8211;Mar) and Summer (May&#8211;Sep) climatologies. The equilibrium framework resolves seasonal Delta-h equilibria but not within-year dynamical trajectories.</div>
  <div class="hr"></div>

  <div class="ch">Climate (seasonal)</div>
  <div class="srow"><label>Winter P</label>
    <input type="range" min="0.5" max="1.5" step="0.01" value="1" id="sP_w" oninput="onSl()">
    <span class="sv" id="vP_w">1.00&#215;</span></div>
  <div class="srow"><label>Summer P</label>
    <input type="range" min="0.5" max="1.5" step="0.01" value="1" id="sP_s" oninput="onSl()">
    <span class="sv" id="vP_s">1.00&#215;</span></div>
  <div class="srow"><label>Winter PET</label>
    <input type="range" min="0.5" max="1.5" step="0.01" value="1" id="sPET_w" oninput="onSl()">
    <span class="sv" id="vPET_w">1.00&#215;</span></div>
  <div class="srow"><label>Summer PET</label>
    <input type="range" min="0.5" max="1.5" step="0.01" value="1" id="sPET_s" oninput="onSl()">
    <span class="sv" id="vPET_s">1.00&#215;</span></div>
  <div style="font-size:10px;color:var(--text-light);line-height:1.4;margin-top:3px;">
    Winter&nbsp;=&nbsp;Nov&#8211;Mar. Summer&nbsp;=&nbsp;May&#8211;Sep. Slider range 0.5&#8211;1.5&#215; brackets UKCP18 end-century probabilistic ranges for Wales under RCP8.5, while staying within the linear steady-state domain of the fitted state-space model.</div>
  <div class="hr"></div>

  <div class="ch">C4 Main Forest</div>
  <div class="srow"><label>Interception</label>
    <input type="range" min="0" max="0.4" step="0.01" value="0.24" id="sI_c4" oninput="onSl()">
    <span class="sv" id="vI_c4">24%</span></div>
  <div class="hr"></div>

  <div class="ch">C3f Western Dune forest</div>
  <div class="srow"><label>Interception</label>
    <input type="range" min="0" max="0.4" step="0.01" value="0.24" id="sI_c5" oninput="onSl()">
    <span class="sv" id="vI_c5">24%</span></div>
  <div class="hr"></div>

  <div class="ch">Forest &#946;&#8322; scaling (C4 + C3f)</div>
  <div class="srow"><label>Winter &#946;&#8322;</label>
    <input type="range" min="0.5" max="2" step="0.01" value="1" id="sB2_w" oninput="onSl()">
    <span class="sv" id="vB2_w">1.00&#215;</span></div>
  <div class="srow"><label>Summer &#946;&#8322;</label>
    <input type="range" min="0.5" max="2" step="0.01" value="1" id="sB2_s" oninput="onSl()">
    <span class="sv" id="vB2_s">1.00&#215;</span></div>
  <div style="font-size:10px;color:var(--text-light);line-height:1.4;margin-top:3px;">
    Atmospheric draw scaling for the forest groups. Applied identically to C4 and C3f. Seasonal split captures deciduous phenology under broadleaf conversion (winter&nbsp;{broadleaf_b2_winter:.3f}&#215;, summer&nbsp;{broadleaf_b2_summer:.3f}&#215;).</div>
  <div class="hr"></div>

  <div class="ch">Specific yield (storage)</div>
  <div class="srow"><label>Sy endpoint</label>
    <input type="range" min="0" max="1" step="1" value="0" id="sSyMode" oninput="onSl()">
    <span class="sv" id="vSyMode">Fetter</span></div>
  <div style="font-size:10px;color:var(--text-light);line-height:1.4;margin-top:3px;">
    <strong>Fetter</strong> (lower bound): C1&nbsp;8%, C2, C3o, C4, C3f&nbsp;12% &#8212;
    conservative literature values from Fetter (2001).<br>
    <strong>WTF</strong> (upper bound): per-well WTF medians (scripts 17/18),
    clamped to the cluster floor. Monthly WTF overestimates Sy through
    capillary-fringe conflation (Healy &amp; Cook 2002), so these values
    represent an empirical ceiling.<br>
    <strong>What this changes:</strong> the <em>Mean Sy</em> and
    <em>Storage shift</em> rows in the table, the <em>Sy</em> and
    <em>Storage</em> cards for every cluster and for the site, and the
    per-well Sy in the map tooltip. Storage shift is
    &#916;h&#8201;&#215;&#8201;Sy, in mm of equivalent water column, so
    switching endpoint rescales every storage figure on the page.
    It does not change &#916;h, which the state-space model fits on heads
    and never consumes an absolute Sy.</div>
  <div class="hr"></div>

  <div class="ch">Map</div>
  <label class="ckrow"><input type="checkbox" id="chkKml" checked onchange="drawMap()">
    KML overlays</label>
  <label class="ckrow"><input type="checkbox" id="chkLbl" onchange="drawMap()">
    Well labels</label>
  <label class="ckrow"><input type="checkbox" id="chkRidge" checked onchange="drawMap()">
    Mask dune ridges <span style="color:var(--text-light);font-size:10px;">(depth view)</span></label>
  <label class="ckrow"><input type="checkbox" id="chkTrk" onchange="drawMap()">
    Paths and lines <span style="color:var(--text-light);font-size:10px;">(Features.kml)</span></label>
</div>

<div class="splitter" id="splitter"></div>

<div class="rp">
  <div class="tabs">
    <button class="tab on" id="tab_annual" onclick="setSeas('annual')">Annual</button>
    <button class="tab" id="tab_winter" onclick="setSeas('winter')">Winter (Nov&#8211;Mar)</button>
    <button class="tab" id="tab_summer" onclick="setSeas('summer')">Summer (May&#8211;Sep)</button>
  </div>
  <div id="warnBox" class="warn" style="display:none"></div>
  <div id="extremeBox" class="warn warn-extreme" style="display:none"></div>
  <div class="baseline-label">All &#916;h values relative to 2005&#8211;2026 climatological mean (baseline era)</div>
  <div id="formNote" style="margin:4px 0 8px;padding:8px 10px;border-left:3px solid #1565c0;background:#E3F2FD;font-size:12px;line-height:1.45"><b>Sustained level response.</b> The change in level once the scenario climate has been in force for years (D-216), on the free-intercept form of the state-space model (Model B, D-332), each well on its own comparison-window fit and an extended well on its cluster&#8217;s. Wells whose drainage term cannot be identified are withheld, not shown as zero ({withheld_text}); the wet-area panel holds a withheld cluster at its baseline.</div>
  <div class="metrics" id="mrow"></div>
  <div id="wetArea" style="margin-top:6px"></div>

  <div class="panel">
    <div class="phead">
      <h4>Groundwater surface &#8212; masked to site boundary</h4>
    </div>
    <div class="phead">
      <div class="rtabs">
        <button class="rt on" id="rt_dh"  onclick="setMM('dh')">&#916;h vs baseline</button>
        <button class="rt"    id="rt_abs" onclick="setMM('abs')">Absolute head</button>
        <button class="rt"    id="rt_dep" onclick="setMM('dep')">Depth below surface</button>
      </div>
      <div style="display:flex;align-items:center;gap:8px;margin-left:auto;font-size:12px;color:#555;">
        <label for="sBg" title="Strength of the shaded-relief basemap under the water-table surface">Basemap</label>
        <input type="range" min="0" max="2" step="0.05" value="{hillshade_alpha}" id="sBg"
               oninput="setBg(this.value)" style="width:110px;">
        <span class="sv" id="vBg" style="min-width:3.2em;text-align:right;"></span>
      </div>
    </div>
    <div class="mapwrap" id="mwrap">
      <canvas id="mapBg"></canvas>
      <canvas id="mapC" role="img" aria-label="Groundwater surface, Newborough Warren"></canvas>
    </div>
    <div class="tip" id="tipDiv"></div>
    <div class="leg" id="legDiv"></div>
    <div class="disclaimer">
      <strong>Interpretation note:</strong> The surface shown is an interpolated statistical estimate,
      not a calibrated groundwater flow simulation: head and depth to water are the pipeline's kriged
      water table (Script 01b) re-evaluated in the browser from each well's scenario head; the change
      (&#916;h) map interpolates the per-well changes by inverse distance (k=8). It reflects
      the per-well steady-state response of the fitted state-space model to the selected scenario
      perturbations. Spatial patterns between wells are smoothed; localised features such as
      perched water tables or bedrock contacts are not resolved. See the Technical Note below and
      the manuscript (Section 3.6) for full methodological detail.
    </div>
  </div>

  <div class="panel">
    <div class="phead">
      <h4>Head by cluster</h4>
      <div class="rtabs">
        <button class="rt on" id="ct_dh"  onclick="setCM('dh')">&#916;h (m)</button>
        <button class="rt"    id="ct_abs" onclick="setCM('abs')">Absolute (m AOD)</button>
      </div>
    </div>
    <div class="chwrap"><canvas id="hC" aria-label="Cluster head bar chart"></canvas></div>
  </div>

  <div class="panel">
    <h4>Cluster summary</h4>
    <div class="tblwrap"><div class="tbl" id="tbl"></div></div>
    <div style="font-size:10px;color:var(--text-light);line-height:1.4;margin-top:5px;">
      &#916;MSL5 is the mean change in monthly water level over the spring
      window (March&#8211;May), the 5-year mean spring water level metric of
      van Willegen et al. (2025) and the best-performing published predictor
      of dune-slack vegetation response. It is computed as a pure-climate
      perturbation (&#946;&#8321;&#183;&#916;P &#8722; &#946;&#8322;&#183;&#916;PET)
      and is independent of the season tab.
      <strong>Canopy interception is not applied to this row</strong>; the
      other rows above (&#916;&#160;head, storage shift, P&#8337;&#8337;,
      PET draw) do apply it for the forest groups (C4, C3f) under their
      seasonal P/PET multipliers, so the two formulations sit side-by-side
      and may disagree slightly for C4 and C3f under climate-change presets.
      MSL5 is in any case a vegetation predictor primarily relevant to the
      open dune-slack clusters C1&#8211;C3.
    </div>
  </div>

  <div class="panel">
    <h4>Baseline monthly climatology (2005&#8211;2026, RAF Valley)</h4>
    <div class="tblwrap"><div class="tbl" id="mtbl"></div></div>
    <div style="font-size:10px;color:var(--text-light);line-height:1.4;margin-top:5px;">
      Monthly mean P and PET over the 2005&#8211;2026 monitoring period. Winter
      (Nov&#8211;Mar, shaded) and Summer (May&#8211;Sep) bins correspond to the
      seasonal multipliers above. UKCP18 2050s/2080s presets apply RCP8.5
      central-estimate seasonal perturbations to these baselines.
    </div>
  </div>
</div>
</div>

<footer>
  <span style="float:right;opacity:0.6;">viewer v{viewer_version}</span>
  &#916;h from the fitted-floor state-space model using per-well &#946;&#8321;, &#946;&#8322;, &#946;&#8323; (scripts 01&#8211;03; {cite_m}); UKCP18 presets as in {cite_m}.
  Clusters C1&#8211;C4, C3o and C3f: {cite_u}.
  Head and depth: Script 01b's kriged water table (its weights embedded, applied to each well's scenario head; {cite_1}); &#916;h map: power-1 eight-nearest-neighbour IDW of the per-well changes (see Technical Note for details).
  Interception: Corsican pine 24% (Freeman 2008; {cite_1}); broadleaf 15% annual mean (Komatsu et al. 2011).
  Broadleaf &#946;&#8322;: seasonally varying (winter 0.87&#215;, summer 1.09&#215;) from Script&nbsp;21 deciduous phenology profile.
  Clearfell, thinning and broadleaf presets, the felled well's &#946;&#8322; change and the drawdown reach: {cite_2}.
  K&nbsp;=&nbsp;6&nbsp;m/day (Betson et al. 2002). Sy: WTF medians (scripts 17/18; {cite_1});
  floors C1&nbsp;=&nbsp;6%, C2, C3o, C4, C3f&nbsp;=&nbsp;12%.
  Wet-area panel and P<sub>flood</sub>: the technical report on this site, {cite_report}; no paper carries them yet.
  <a href="https://newbroman.github.io/Newborough_Hydrology/">Newborough Hydrology project site</a>.
  <div class="refs" id="references"><strong>References</strong>
  <ul>
{references_html}
  </ul></div>
</footer>

<script>
var WELLS={wells_json};
{wet_area_block}
var POLYS={polys_json};
var CLIMATE={climate_json};
var SY_FLOOR={sy_floor_json};
var SY_LOWER={sy_lower_json};
var FOREST_INTERCEPTION={forest_interception};
var BROADLEAF_INTERCEPTION={broadleaf_interception};
var THINNING_FRACTION={thinning_fraction};
var DEM_GRID={dem_grid_json};
var RIDGE_THRESH={ridge_threshold};
var KRIG={krig_json};
</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js"></script>
<script>
// Labels come from config.CLUSTER_LABELS, never restated here: the viewer
// carried its own set until 2026-08-18 and had drifted from the canonical
// names every document uses.
var CL_LABS={cluster_labels_json};
// Colours from config.CLUSTER_COLOURS, keyed to the same clusters as CL_LABS.
// The viewer carried its own five-colour palette until 2026-08-18, so a cluster
// was one colour in the report and another here.
var CL_COLS={cluster_colours_json};
var EMIN={viewer_emin},EMAX={viewer_emax},NMIN={viewer_nmin},NMAX={viewer_nmax};
var BG_ALPHA={hillshade_alpha};
function setBg(v){{BG_ALPHA=parseFloat(v);
  document.getElementById('vBg').textContent=Math.round(BG_ALPHA*100)+'%';
  drawBg();drawMap();}}
var HILLSHADE_B64="{hillshade_b64}";
var HILLSHADE_IMG=null;var HILLSHADE_READY=false;
if(HILLSHADE_B64){{HILLSHADE_IMG=new Image();HILLSHADE_IMG.onload=function(){{HILLSHADE_READY=true;if(typeof drawBg==='function'){{drawBg();}}if(typeof drawMap==='function'){{drawMap();}}}};HILLSHADE_IMG.src=HILLSHADE_B64;}}
var SCEN={{
  baseline:     {{sP_w:1,    sP_s:1,    sPET_w:1,    sPET_s:1,    sI_c4:FOREST_INTERCEPTION,     sI_c5:FOREST_INTERCEPTION,     sB2_w:1,    sB2_s:1}},
  ukcp18_2050s: {{sP_w:1.10, sP_s:0.85, sPET_w:1.05, sPET_s:1.20, sI_c4:FOREST_INTERCEPTION,     sI_c5:FOREST_INTERCEPTION,     sB2_w:1,    sB2_s:1}},
  ukcp18_2080s: {{sP_w:1.20, sP_s:0.70, sPET_w:1.10, sPET_s:1.35, sI_c4:FOREST_INTERCEPTION,     sI_c5:FOREST_INTERCEPTION,     sB2_w:1,    sB2_s:1}},
  clearfell:    {{sP_w:1,    sP_s:1,    sPET_w:1,    sPET_s:1,    sI_c4:FOREST_INTERCEPTION,     sI_c5:{clearfell_si_c5}, sB2_w:1, sB2_s:1}},
  broadleaf:    {{sP_w:1,    sP_s:1,    sPET_w:1,    sPET_s:1,    sI_c4:FOREST_INTERCEPTION,     sI_c5:FOREST_INTERCEPTION,     sB2_w:{broadleaf_b2_winter}, sB2_s:{broadleaf_b2_summer}}},
  thinning:     {{sP_w:1,    sP_s:1,    sPET_w:1,    sPET_s:1,    sI_c4:FOREST_INTERCEPTION,     sI_c5:{thinning_si_c5}, sB2_w:1, sB2_s:1}},
}};
var WARN={{
  clearfell:    'Clearfell. Estimated: the control-differenced step at the felled well (WMC3 against the Forest controls), {clearfell_step_text}; at the scale of the 4.2 ha compartment. This preset is its flux sensitivity: {clearfell_f_pct}% (range {clearfell_f_range}) of the canopy\u2019s interception returned as recharge, at C3f wells only \u2014 C4 and the other forest wells are left unchanged, C4\u2019s drainage coefficient not being identified. The form spreads the gain over the year; the estimated step is in October\u2013March only. The clearfell itself is an inconclusive trial (Paper 2): its step lies between about {clearfell_trial_range} m depending on how drift and climate are modelled, so the preset illustrates the mechanism and is not a forecast. Open-dune end state, a bound (each forest cluster on its open-dune counterpart\u2019s coefficients, cluster basis): {end_state_text}.',
  thinning:     'Thinning (50% of the canopy removed): a share of the clearfell\u2019s return in proportion to the canopy removed ({thinning_f_pct}% of the interception), C3f wells only; the gain shrinks as the remaining trees recover.',
  broadleaf:    'Broadleaf conversion (seasonally-varying \u03b2\u2082: winter {broadleaf_b2_winter}\u00d7, summer {broadleaf_b2_summer}\u00d7; no interception recharge gain, as for the clearfell, D-239). The seasonal \u03b2\u2082 profile captures the first-order deciduous phenology effect (reduced winter ET, elevated summer ET). Second-order dynamical propagation of winter recharge surplus into summer minima is not resolved in this steady-state framework (see Section 5.4.4).',
  ukcp18_2050s: 'UKCP18 2050s central estimate, RCP8.5, Wales. Winter +10% P / +5% PET, summer \u221215% P / +20% PET. Steady-state equilibrium response to seasonally-perturbed forcing only; within-year dynamical propagation is not resolved.',
  ukcp18_2080s: 'UKCP18 2080s central estimate, RCP8.5, Wales. Winter +20% P / +10% PET, summer \u221230% P / +35% PET. Steady-state equilibrium response only. See Section 5.6 for interpretive caveats.',
}};
var sea='annual',mm='dh',cm='dh',hChart=null;
var DH={{}},SH={{}},MSL5={{}},WINTER_DH={{}},CUR_SL={{}},CUR_SC='baseline';
var MW=0,MH=0;

function gs(){{return{{sP_w:+document.getElementById('sP_w').value,sP_s:+document.getElementById('sP_s').value,sPET_w:+document.getElementById('sPET_w').value,sPET_s:+document.getElementById('sPET_s').value,sI_c4:+document.getElementById('sI_c4').value,sI_c5:+document.getElementById('sI_c5').value,sB2_w:+document.getElementById('sB2_w').value,sB2_s:+document.getElementById('sB2_s').value,sSyMode:+document.getElementById('sSyMode').value}};}}
function rl(){{var s=gs();document.getElementById('vP_w').textContent=s.sP_w.toFixed(2)+'\xd7';document.getElementById('vP_s').textContent=s.sP_s.toFixed(2)+'\xd7';document.getElementById('vPET_w').textContent=s.sPET_w.toFixed(2)+'\xd7';document.getElementById('vPET_s').textContent=s.sPET_s.toFixed(2)+'\xd7';document.getElementById('vI_c4').textContent=(s.sI_c4*100).toFixed(0)+'%';document.getElementById('vI_c5').textContent=(s.sI_c5*100).toFixed(0)+'%';document.getElementById('vB2_w').textContent=s.sB2_w.toFixed(2)+'\xd7';document.getElementById('vB2_s').textContent=s.sB2_s.toFixed(2)+'\xd7';document.getElementById('vSyMode').textContent=s.sSyMode>=0.5?'WTF':'Fetter';}}
function onSl(){{CUR_SC='baseline';rl();go();}}
function loadSc(n){{CUR_SC=n;document.querySelectorAll('.sc').forEach(function(b){{b.classList.remove('on');}});document.getElementById('btn_'+n).classList.add('on');var sc=SCEN[n];['sP_w','sP_s','sPET_w','sPET_s','sI_c4','sI_c5','sB2_w','sB2_s'].forEach(function(k){{document.getElementById(k).value=sc[k];}});rl();var wb=document.getElementById('warnBox');if(WARN[n]){{wb.textContent=WARN[n];wb.style.display='block';}}else wb.style.display='none';go();}}
function setSeas(s){{sea=s;document.querySelectorAll('.tab').forEach(function(b){{b.classList.remove('on');}});document.getElementById('tab_'+s).classList.add('on');go();}}
// ── 2.29.0 (D-224) / 2.33.0 (D-332): the response ─────────────────────────
// The sustained LEVEL response (D-216) on Model B, a port of
// model_utils.climate_forcing_change_12 and sustained_monthly_response, on each
// well's set (pB / oB, from projection_coefficient_sets / paired_sets in the
// Python). The form toggle (Model A, depth-dependent, one-month change) and the
// basis toggle that only the one-month change used were retired in 2.33.0.
function _mi(list){{return list.map(function(m){{return m-1;}});}}
function expand12(sl){{
  // Script 19 _expand_seasonal_to_monthly: winter and summer months take their
  // multiplier, the shoulder months the mean of the two.
  var M=CLIMATE.months,sP=[],sPET=[],sB2=[];
  for(var i=0;i<12;i++){{sP[i]=1;sPET[i]=1;sB2[i]=1;}}
  M.winter.forEach(function(m){{sP[m-1]=sl.sP_w;sPET[m-1]=sl.sPET_w;sB2[m-1]=sl.sB2_w;}});
  M.summer.forEach(function(m){{sP[m-1]=sl.sP_s;sPET[m-1]=sl.sPET_s;sB2[m-1]=sl.sB2_s;}});
  M.shoulder.forEach(function(m){{sP[m-1]=0.5*(sl.sP_w+sl.sP_s);sPET[m-1]=0.5*(sl.sPET_w+sl.sPET_s);sB2[m-1]=0.5*(sl.sB2_w+sl.sB2_s);}});
  return {{sP:sP,sPET:sPET,sB2:sB2}};
}}
function sustained12(b3,f){{
  // model_utils.sustained_monthly_response: the periodic steady state, index 0 = January.
  var r=1-b3,out=[],den=1-Math.pow(r,12);
  for(var m=0;m<12;m++){{var s=0;for(var k=0;k<12;k++){{s+=Math.pow(r,k)*f[((m-k)%12+12)%12];}}out[m]=s/den;}}
  return out;
}}
function forcing12(set,ex,I0,Isc,forest){{
  // model_utils.climate_forcing_change_12, written so the forest sliders can move:
  // with Isc = I0 and no beta_2 multiplier (every UKCP18 preset) it is that function.
  var P=CLIMATE.monthly_arrays_m.P,PET=CLIMATE.monthly_arrays_m.PET,f=[];
  for(var i=0;i<12;i++){{
    var bm=forest?ex.sB2[i]:1;
    // D-238: the rainfall change passes through beta_1 unreduced; a change of canopy adds sP*(I0-Isc)
    // 2.41.0 (Martin 2026-11-28): beta_1 fitted under canopy is the open value times (1 - I0), so the canopy term is /(1 - I0)
    f[i]=set[0]*P[i]*((ex.sP[i]-1)+ex.sP[i]*(I0-Isc)/(1-I0))-set[1]*PET[i]*(bm*ex.sPET[i]-1);
  }}
  return f;
}}
function seasonMean(ss,sea){{
  var idx=sea==='winter'?_mi(CLIMATE.months.winter):sea==='summer'?_mi(CLIMATE.months.summer):[0,1,2,3,4,5,6,7,8,9,10,11];
  var s=0;idx.forEach(function(i){{s+=ss[i];}});return s/idx.length;
}}
function wellSustained(w,sl,ex){{
  var set=w.pB;if(!set)return null;
  var isF=(w.fo===1),Isc=isF?(w.cl===5?sl.sI_c5:sl.sI_c4):0,I0=isF?FOREST_INTERCEPTION:0;
  return seasonMean(sustained12(set[2],forcing12(set,ex,I0,Isc,isF)),sea);
}}
function setMM(m){{mm=m;document.querySelectorAll('[id^="rt_"]').forEach(function(b){{b.classList.remove('on');}});document.getElementById('rt_'+m).classList.add('on');drawMap();}}
function setCM(m){{cm=m;document.querySelectorAll('[id^="ct_"]').forEach(function(b){{b.classList.remove('on');}});document.getElementById('ct_'+m).classList.add('on');renderBar();}}
function syEff(w,mode){{if(mode>=0.5){{return Math.max((w.sy!=null?w.sy:(SY_LOWER[w.cl]||0.12)),SY_FLOOR[w.cl]||0.12);}}else{{return SY_LOWER[w.cl]||0.12;}}}}

function checkExtremes(sl){{
  var eb=document.getElementById('extremeBox'),msgs=[];
  // Physically implausible: very high PET with very high P (energy-limited system)
  if(sl.sPET_s>=1.3&&sl.sP_s>=1.3) msgs.push('High summer P combined with high summer PET is climatologically unlikely for maritime Wales.');
  // Extreme drying beyond UKCP18 range
  if(sl.sP_s<=0.55) msgs.push('Summer P below 0.55\u00d7 exceeds UKCP18 RCP8.5 end-century projections for Wales.');
  if(sl.sPET_s>=1.45) msgs.push('Summer PET above 1.45\u00d7 exceeds UKCP18 RCP8.5 end-century projections for Wales.');
  // Clearfell + high interception is contradictory
  if((sl.sI_c4<=0.02&&sl.sB2_w<=0.6&&sl.sB2_s<=0.6)||(sl.sI_c5<=0.02&&sl.sB2_w<=0.6&&sl.sB2_s<=0.6)) msgs.push('Zero interception with reduced \u03b2\u2082 is contradictory: removing canopy typically increases atmospheric draw, not decreases it.');
  // Combined extreme winter wetting + summer drying
  if(sl.sP_w>=1.3&&sl.sP_s<=0.6) msgs.push('This combination of winter wetting and summer drying exceeds the linear domain of the fitted model. Results should be treated as indicative only.');
  if(msgs.length){{eb.innerHTML='\u26a0 '+msgs.join(' ');eb.style.display='block';}}else{{eb.style.display='none';}}
}}

function go(){{
  var sl=gs();CUR_SL=sl;
  checkExtremes(sl);
  var well_dh={{}},ex=expand12(sl);
  for(var i=0;i<WELLS.length;i++){{
    var w0=WELLS[i],h0=sea==='annual'?w0.mh:sea==='winter'?w0.wh:w0.sh;   // 2.29.0: sustained level
    if(h0==null)continue;
    var v0=wellSustained(w0,sl,ex);if(v0!=null)well_dh[w0.n]=v0;
  }}
  var dh={{}},sh={{}},cld=CLIMATE[sea];
  for(var cl=1;cl<=5;cl++){{
    var wc=WELLS.filter(function(w){{return w.cl===cl;}}),sum=0,cnt=0;
    for(var i=0;i<wc.length;i++){{if(well_dh[wc[i].n]!=null){{sum+=well_dh[wc[i].n];cnt++;}}}}
    dh[cl]=cnt>0?sum/cnt:null;                         // 2.29.0: withheld, not zero
    sh[cl]=dh[cl]==null?null:(cld.cluster_heads[cl]||0)+dh[cl];
  }}
  DH=dh;SH=sh;
  // ── v2.8.0 ΔMSL5 ───────────────────────────────────────────────────────
  // Independent of the season tab: spring is its own fixed window.
  var msl5={{}}, windh={{}};
  // 2.29.0: spring = config.MSL_SPRING_MONTHS (the readings dated March to May),
  // winter = config.WINTER_WET_CLIMATE_MONTHS. Per-well, own Model B fits only (oB),
  // pure climate - Script 19's and 26b's ΔMSL5 rows.
  var SPR=_mi(CLIMATE.months.spring),WIN=_mi(CLIMATE.months.winter);
  function _mean(a){{return a.length?a.reduce(function(x,y){{return x+y;}},0)/a.length:null;}}
  for(var cl=1;cl<=5;cl++){{
    var sp=[],wi=[];
    for(var i=0;i<WELLS.length;i++){{var w=WELLS[i];if(w.cl!==cl)continue;
      var set=w.oB;if(!set)continue;
      var ss=sustained12(set[2],forcing12(set,ex,0,0,false));
      var a=0;SPR.forEach(function(k){{a+=ss[k];}});sp.push(a/SPR.length);
      var b=0;WIN.forEach(function(k){{b+=ss[k];}});wi.push(b/WIN.length);}}
    msl5[cl]=_mean(sp);windh[cl]=_mean(wi);
  }}
  MSL5=msl5; WINTER_DH=windh;
  for(var i=0;i<WELLS.length;i++){{
    WELLS[i]._dh=well_dh[WELLS[i].n]!=null?well_dh[WELLS[i].n]:null;
    var hb=sea==='annual'?WELLS[i].mh:sea==='winter'?WELLS[i].wh:WELLS[i].sh;
    WELLS[i]._sh=(hb!=null&&WELLS[i]._dh!=null)?hb+WELLS[i]._dh:null;
  }}
  drawMap();renderBar();renderTable();renderMetrics();renderWetArea();
}}

function dhCol(t){{t=Math.max(-1,Math.min(1,t));if(t>0){{var f=t;return[Math.round(255*(1-f*0.75)),Math.round(255*(1-f*0.75)),255];}}if(t<0){{var f=-t;return[255,Math.round(255*(1-f*0.75)),Math.round(255*(1-f*0.75))];}}return[255,255,255];}}
var GS=[[0,'#08306b'],[0.25,'#2171b5'],[0.5,'#74c476'],[0.75,'#fed976'],[1,'#e31a1c']];
function abCol(t){{t=Math.max(0,Math.min(1,t));for(var i=0;i<GS.length-1;i++){{if(t<=GS[i+1][0]){{var f=(t-GS[i][0])/(GS[i+1][0]-GS[i][0]),a=GS[i][1],b=GS[i+1][1];return[Math.round(parseInt(a.slice(1,3),16)+(parseInt(b.slice(1,3),16)-parseInt(a.slice(1,3),16))*f),Math.round(parseInt(a.slice(3,5),16)+(parseInt(b.slice(3,5),16)-parseInt(a.slice(3,5),16))*f),Math.round(parseInt(a.slice(5,7),16)+(parseInt(b.slice(5,7),16)-parseInt(a.slice(5,7),16))*f)];}}}}return[8,48,107];}}
// Depth-below-surface colour ramp, anchored to Curreli et al. (2013) SD15b/SD16
// ecological thresholds. Input d in metres (positive = water table below ground).
// 0.00 m (waterlogged) -> deep blue;  0.10 m -> light blue (near-surface colour stop only;
// the SD15b WINTER level is above ground, D-201);  SD15b summer viability (config.SD15b) ->
// yellow-green transition;  SD16 (config.SD16) -> orange;  1.50 m+ -> deep red.
var DEP_MAX=1.5,DEP_T_WET={sd15b},DEP_T_DRY={sd16};
var DEP_STOPS=[[0.00,'#08306b'],[0.10/DEP_MAX,'#4a90d0'],[DEP_T_WET/DEP_MAX,'#9ecf74'],[DEP_T_DRY/DEP_MAX,'#f6b94a'],[1.00,'#8b1a1a']];
function depCol(d){{
  if(d==null||!isFinite(d))return null;
  var t=Math.max(0,Math.min(1,d/DEP_MAX));
  for(var i=0;i<DEP_STOPS.length-1;i++){{
    if(t<=DEP_STOPS[i+1][0]){{
      var f=(t-DEP_STOPS[i][0])/(DEP_STOPS[i+1][0]-DEP_STOPS[i][0]),
          a=DEP_STOPS[i][1],b=DEP_STOPS[i+1][1];
      return[Math.round(parseInt(a.slice(1,3),16)+(parseInt(b.slice(1,3),16)-parseInt(a.slice(1,3),16))*f),
             Math.round(parseInt(a.slice(3,5),16)+(parseInt(b.slice(3,5),16)-parseInt(a.slice(3,5),16))*f),
             Math.round(parseInt(a.slice(5,7),16)+(parseInt(b.slice(5,7),16)-parseInt(a.slice(5,7),16))*f)];
    }}
  }}
  return[139,26,26];
}}
function pip(px,py,poly){{var ins=false,n=poly.length;for(var i=0,j=n-1;i<n;j=i++){{var xi=poly[i][0],yi=poly[i][1],xj=poly[j][0],yj=poly[j][1];if(((yi>py)!==(yj>py))&&(px<(xj-xi)*(py-yi)/(yj-yi)+xi))ins=!ins;}}return ins;}}
// Inverse-distance-weighted interpolation, power 1, k=8 nearest neighbours: used for
// the change (dh) field and the ridge mask only; head and depth use the kriged field.
// Minimum distance floor of 10 m smooths the immediate well neighbourhood,
// avoiding the power-2 bullseye halo without the divergence risk of a
// zero-distance singularity. If a query point lands within 5 m of a well
// (i.e. inside the well's own pixel block on the viewer canvas), the
// well's own value is returned unchanged -- this keeps the rendered
// colour at well locations visually consistent with the well marker.
// Power 1 gives a gentler falloff than power 2, which substantially
// reduces the halo artefacts previously visible on the delta-h surface.
function idw(px,py,pts){{
  if(!pts.length)return 0;
  var K=Math.min(8,pts.length),DMIN=10,DEXACT=5;
  var ds=new Array(pts.length);
  for(var i=0;i<pts.length;i++){{
    var dx=px-pts[i].E,dy=py-pts[i].N,d=Math.sqrt(dx*dx+dy*dy);
    if(d<DEXACT)return pts[i].v;
    ds[i]={{d:d<DMIN?DMIN:d,v:pts[i].v}};
  }}
  ds.sort(function(a,b){{return a.d-b.d;}});
  var num=0,den=0;
  for(var j=0;j<K;j++){{var w=1/ds[j].d;num+=w*ds[j].v;den+=w;}}
  return den>0?num/den:0;
}}
// The water table for head and depth modes: Script 01b's kriging weights on a fixed
// grid (KRIG, built in Python from 01b's recorded drift, variogram, coastal head, well
// set and boundary parts). Node head = (c + sum w_k h_k) / (a + sum w_k) over the wells
// that have a value, where h_k is the well's scenario head (its seasonal baseline when it
// has no coefficients) and c, a fold in the anchors and the 01b wells the viewer does not
// carry. Kriging is linear in the data, so the scenario's per-well change enters exactly.
function krigField(){{
  if(!KRIG||!KRIG.node||!KRIG.node.length)return null;
  var nw=KRIG.wi.length,nn=KRIG.node.length,ws=KRIG.ws,c=KRIG.c[sea];
  var out=new Float64Array(KRIG.cols*KRIG.rows);out.fill(NaN);
  var v=new Array(nw);
  for(var k=0;k<nw;k++){{
    var w=WELLS[KRIG.wi[k]],hb=sea==='annual'?w.mh:sea==='winter'?w.wh:w.sh;
    v[k]=(w._sh!=null)?w._sh:(hb!=null?hb:null);
  }}
  var lo=Infinity,hi=-Infinity;
  for(var i=0;i<nn;i++){{
    var num=c[i]/1000,den=KRIG.a[i]/ws,base=i*nw;
    for(var j=0;j<nw;j++){{if(v[j]==null)continue;var wt=KRIG.w[base+j]/ws;num+=wt*v[j];den+=wt;}}
    var h=den!==0?num/den:NaN;out[KRIG.node[i]]=h;
    if(isFinite(h)){{if(h<lo)lo=h;if(h>hi)hi=h;}}
  }}
  return {{h:out,lo:lo,hi:hi}};
}}
// Bilinear lookup in the kriged node grid; at the edge of the grid, the nearest node
// that has a value. Returns m OD, or null off the grid.
function headAt(KF,E,N){{
  if(!KF)return null;
  var fx=(E-KRIG.x0)/KRIG.res,fy=(KRIG.y0-N)/KRIG.res,cols=KRIG.cols,rows=KRIG.rows;
  if(fx<0||fy<0||fx>cols-1||fy>rows-1)return null;
  var x0=Math.floor(fx),y0=Math.floor(fy),x1=Math.min(x0+1,cols-1),y1=Math.min(y0+1,rows-1),tx=fx-x0,ty=fy-y0;
  var q=[[KF.h[y0*cols+x0],(1-tx)*(1-ty)],[KF.h[y0*cols+x1],tx*(1-ty)],[KF.h[y1*cols+x0],(1-tx)*ty],[KF.h[y1*cols+x1],tx*ty]];
  var s=0,sw=0,best=null,bw=-1;
  for(var k=0;k<4;k++){{if(isFinite(q[k][0])){{s+=q[k][0]*q[k][1];sw+=q[k][1];if(q[k][1]>bw){{bw=q[k][1];best=q[k][0];}}}}}}
  if(sw===0)return best;
  return sw>0.999?s/sw:best;
}}
// Bilinear lookup into the embedded DEM elevation grid. Returns m AOD,
// or null if DEM_GRID is empty (pipeline run without rasterio/DEM) or the
// query point falls on a nodata cell. Called ~once per rendered pixel
// block during ridge-masked interpolation, so kept branch-light.
function demAt(E,N){{
  if(!DEM_GRID||!DEM_GRID.data||!DEM_GRID.cols)return null;
  var cols=DEM_GRID.cols,rows=DEM_GRID.rows,nd=DEM_GRID.nodata;
  // Fractional column (0 at EMIN, cols-1 at EMAX) and row (0 at NMAX top).
  var fx=(E-DEM_GRID.emin)/(DEM_GRID.emax-DEM_GRID.emin)*(cols-1);
  var fy=(DEM_GRID.nmax-N)/(DEM_GRID.nmax-DEM_GRID.nmin)*(rows-1);
  if(fx<0||fx>cols-1||fy<0||fy>rows-1)return null;
  var x0=Math.floor(fx),y0=Math.floor(fy);
  var x1=Math.min(x0+1,cols-1),y1=Math.min(y0+1,rows-1);
  var tx=fx-x0,ty=fy-y0;
  var v00=DEM_GRID.data[y0*cols+x0],v10=DEM_GRID.data[y0*cols+x1];
  var v01=DEM_GRID.data[y1*cols+x0],v11=DEM_GRID.data[y1*cols+x1];
  if(v00===nd||v10===nd||v01===nd||v11===nd)return null;
  return v00*(1-tx)*(1-ty)+v10*tx*(1-ty)+v01*(1-tx)*ty+v11*tx*ty;
}}
function tc(E,N){{return{{x:(E-EMIN)/(EMAX-EMIN)*MW,y:MH-(N-NMIN)/(NMAX-NMIN)*MH}};}}

function sizeMap(){{var wrap=document.getElementById('mwrap');MW=wrap.clientWidth;MH=wrap.clientHeight;['mapBg','mapC'].forEach(function(id){{var c=document.getElementById(id);c.width=MW;c.height=MH;}});}}
function drawBg(){{
  var c=document.getElementById('mapBg'),ctx=c.getContext('2d');
  // Base fill -- shown everywhere, covered by hillshade where DEM is present.
  ctx.fillStyle='#c0ccba';ctx.fillRect(0,0,MW,MH);
  var sp=POLYS.site;
  // Site polygon fill (shows through where hillshade is absent / transparent).
  if(sp&&sp.length){{
    ctx.beginPath();
    var p0=tc(sp[0][0],sp[0][1]);ctx.moveTo(p0.x,p0.y);
    for(var i=1;i<sp.length;i++){{var p=tc(sp[i][0],sp[i][1]);ctx.lineTo(p.x,p.y);}}
    ctx.closePath();ctx.fillStyle='#daebd2';ctx.fill();
  }}
  // Hillshade overlay (transparent PNG, already site-masked server-side).
  // Blended here rather than baked into the PNG, so the Basemap slider spans
  // the full range. Opacity alone stops at 1, where the relief is fully opaque
  // and no darker is available; past that the slider adds a MULTIPLY pass,
  // which darkens the shaded faces without flattening the lit ones. That gives
  // the control roughly twice the reach of straight opacity.
  // globalAlpha and the composite mode are both restored: the site outline
  // below and every later draw on this context must not inherit either.
  if(HILLSHADE_READY&&HILLSHADE_IMG){{
    var _a=ctx.globalAlpha,_op=ctx.globalCompositeOperation;
    ctx.globalAlpha=Math.min(BG_ALPHA,1);
    ctx.drawImage(HILLSHADE_IMG,0,0,MW,MH);
    if(BG_ALPHA>1){{
      ctx.globalCompositeOperation='multiply';
      ctx.globalAlpha=Math.min(BG_ALPHA-1,1);
      ctx.drawImage(HILLSHADE_IMG,0,0,MW,MH);
    }}
    ctx.globalAlpha=_a;ctx.globalCompositeOperation=_op;
  }}
  // Site polygon outline drawn last so it stays crisp over the hillshade.
  if(sp&&sp.length){{
    ctx.beginPath();
    var q0=tc(sp[0][0],sp[0][1]);ctx.moveTo(q0.x,q0.y);
    for(var j=1;j<sp.length;j++){{var q=tc(sp[j][0],sp[j][1]);ctx.lineTo(q.x,q.y);}}
    ctx.closePath();ctx.strokeStyle='#7aaa70';ctx.lineWidth=1.3;ctx.stroke();
  }}
}}
function dpoly(ctx,poly,fill,stroke,lw){{if(!poly||poly.length<2)return;var p0=tc(poly[0][0],poly[0][1]);ctx.beginPath();ctx.moveTo(p0.x,p0.y);for(var i=1;i<poly.length;i++){{var p=tc(poly[i][0],poly[i][1]);ctx.lineTo(p.x,p.y);}}ctx.closePath();if(fill){{ctx.fillStyle=fill;ctx.fill();}}if(stroke){{ctx.strokeStyle=stroke;ctx.lineWidth=lw||1.6;ctx.setLineDash([]);ctx.stroke();}};}}

function drawMap(){{
  if(!MW)return;
  var canvas=document.getElementById('mapC'),ctx=canvas.getContext('2d');
  ctx.clearRect(0,0,MW,MH);
  // Per-well *head* values (always needed; depth mode derives from these).
  // For dh mode the rendered value is Delta-h; for abs and dep modes it
  // is the scenario-adjusted head in m AOD.
  var headPts=[],dhPts=[];
  for(var i=0;i<WELLS.length;i++){{
    var w=WELLS[i];if(!w.E||!w.N)continue;
    if(w._sh!=null)headPts.push({{E:w.E,N:w.N,v:w._sh}});
    if(w._dh!=null)dhPts.push({{E:w.E,N:w.N,v:w._dh}});
  }}
  if(!headPts.length)return;
  // Ridge-mask logic now applies only in depth mode -- for elevation maps
  // (dh, abs) the interpolated surface is physically defined across ridges
  // because the water table is a continuous surface independent of DEM.
  // In depth mode (DEM minus kriged head), ridge cells would report an
  // apparent depth of several metres that reflects the ridge height, not
  // any hydrological feature, and masking them is therefore necessary.
  var chkR=document.getElementById('chkRidge');
  var doRidge=(mm==='dep')&&(chkR&&chkR.checked)&&DEM_GRID&&DEM_GRID.cols;
  var demPts=[];
  if(doRidge){{
    for(var i2=0;i2<WELLS.length;i2++){{var ww=WELLS[i2];if(!ww.E||!ww.N||ww.dg==null)continue;demPts.push({{E:ww.E,N:ww.N,v:ww.dg}});}}
    if(demPts.length<3)doRidge=false;
  }}
  // Head and depth modes read the kriged field. The absolute-head colour scale spans the
  // wells' heads, as before, not the field's: beyond the network (the north-west dunes) the
  // surface is set by the variogram, not data, and would compress the scale; it clamps there.
  var KF=(mm==='dh')?null:krigField();
  if(mm!=='dh'&&!KF)return;
  var hv=headPts.map(function(p){{return p.v;}}),hMn=Math.min.apply(null,hv),hMx=Math.max.apply(null,hv);
  // Colour-scale bound for dh mode (symmetric diverging).
  var dv=dhPts.map(function(p){{return p.v;}}),dMn=Math.min.apply(null,dv),dMx=Math.max.apply(null,dv);
  var dhMx=Math.max(Math.abs(dMn),Math.abs(dMx),0.005);
  var site=POLYS.site||[],ST=Math.max(10,Math.round(MW/55));
  var img=ctx.createImageData(MW,MH);
  for(var k=0;k<img.data.length;k+=4)img.data[k+3]=0;
  for(var py=0;py<MH;py+=ST){{for(var px=0;px<MW;px+=ST){{
    var E=EMIN+(px/MW)*(EMAX-EMIN),N=NMIN+((MH-py)/MH)*(NMAX-NMIN);
    if(site.length&&!pip(E,N,site))continue;
    if(doRidge){{
      var demHere=demAt(E,N);
      if(demHere!=null){{
        var wellDem=idw(E,N,demPts);
        if(demHere-wellDem>RIDGE_THRESH)continue;
      }}
    }}
    var rgb=null;
    if(mm==='dh'){{
      var dv0=idw(E,N,dhPts);
      rgb=dhCol(dv0/dhMx);
    }}else if(mm==='abs'){{
      var hv0=headAt(KF,E,N);
      if(hv0==null)continue;
      rgb=abCol((hv0-hMn)/(hMx-hMn||1));
    }}else{{  // 'dep' -- per-cell DEM minus the kriged head.
      var dm=demAt(E,N);
      if(dm==null)continue;
      var hh=headAt(KF,E,N);
      if(hh==null)continue;
      var dep=dm-hh;
      rgb=depCol(dep);
      if(rgb==null)continue;
    }}
    if(rgb==null)continue;
    for(var dy=0;dy<ST&&py+dy<MH;dy++){{for(var dx=0;dx<ST&&px+dx<MW;dx++){{
      if(site.length){{var E2=EMIN+((px+dx)/MW)*(EMAX-EMIN),N2=NMIN+((MH-py-dy)/MH)*(NMAX-NMIN);if(!pip(E2,N2,site))continue;}}
      var idx=4*((py+dy)*MW+(px+dx));img.data[idx]=rgb[0];img.data[idx+1]=rgb[1];img.data[idx+2]=rgb[2];img.data[idx+3]=215;
    }}}}
  }}}}
  ctx.putImageData(img,0,0);
  var kml=document.getElementById('chkKml').checked;
  if(kml){{
    if(POLYS.forest)    dpoly(ctx,POLYS.forest,   'rgba(80,40,130,0.12)','#6a0dad',1.7);
    if(POLYS.broadleaf) dpoly(ctx,POLYS.broadleaf,'rgba(30,120,80,0.35)','#1a7a50',1.8);
    if(POLYS.clearfell) dpoly(ctx,POLYS.clearfell,'rgba(230,100,20,0.45)','#e65014',2.0);
    if(POLYS.lake)      dpoly(ctx,POLYS.lake,     'rgba(20,80,200,0.50)','#1a50b0',1.5);
  }}
  // Linear features are a separate toggle from the KML polygons: they are
  // reference lines on the ground rather than analysis units, and a manager
  // reading a scenario usually wants them off. Open polylines, so drawn here
  // rather than through dpoly(), which closes its path.
  var _tk=document.getElementById('chkTrk');
  if(_tk&&_tk.checked&&POLYS.tracks&&POLYS.tracks.length){{
    ctx.save();ctx.setLineDash([6,3]);ctx.lineWidth=1.5;
    ctx.strokeStyle='#5a4632';ctx.lineJoin='round';ctx.lineCap='round';
    for(var ti=0;ti<POLYS.tracks.length;ti++){{
      var tr=POLYS.tracks[ti],tp=tr.pts||tr;
      if(!tp||tp.length<2)continue;
      var t0=tc(tp[0][0],tp[0][1]);ctx.beginPath();ctx.moveTo(t0.x,t0.y);
      for(var tj=1;tj<tp.length;tj++){{var tq=tc(tp[tj][0],tp[tj][1]);ctx.lineTo(tq.x,tq.y);}}
      ctx.stroke();
    }}
    ctx.restore();
  }}
  var syV=WELLS.filter(function(w){{return w.sy!=null;}}).map(function(w){{return w.sy;}}),syMn=Math.min.apply(null,syV),syMx=Math.max.apply(null,syV);
  var showLbl=document.getElementById('chkLbl').checked;
  for(var i=0;i<WELLS.length;i++){{
    var w=WELLS[i];if(!w.E||!w.N)continue;
    var p=tc(w.E,w.N),r=w.sy!=null?2.5+((w.sy-syMn)/(syMx-syMn))*3.5:2.5;
    ctx.beginPath();ctx.arc(p.x,p.y,r,0,2*Math.PI);
    ctx.fillStyle='rgba(255,255,255,0.9)';ctx.fill();
    ctx.strokeStyle='rgba(0,0,0,0.48)';ctx.lineWidth=0.7;ctx.stroke();
    if(showLbl&&MW>360){{ctx.fillStyle='rgba(0,0,0,0.6)';ctx.font='7px sans-serif';ctx.textAlign='left';ctx.fillText(w.n,p.x+r+1,p.y+2.5);}}
  }}
  var ld=document.getElementById('legDiv');
  var kl=kml?'<span><span class="ls" style="background:rgba(230,100,20,0.55);border:1px solid #e65014;"></span>Clearfell</span><span><span class="ls" style="background:rgba(30,120,80,0.45);border:1px solid #1a7a50;"></span>Broadleaf</span><span><span class="ls" style="background:rgba(80,40,130,0.25);border:1px solid #6a0dad;"></span>Forest</span><span><span class="ls" style="background:rgba(20,80,200,0.5);border:1px solid #1a50b0;"></span>Llyn Rhos-ddu</span>':'';
  if(mm==='dh'){{
    ld.innerHTML='<span style="color:#b71c1c">'+dMn.toFixed(3)+'&#8202;m</span><canvas id="lc" width="70" height="9" style="width:70px;height:9px;border-radius:2px;vertical-align:middle;"></canvas><span style="color:#0d47a1">+'+(dMx).toFixed(3)+'&#8202;m</span><span>red&#8202;=&#8202;drier &middot; blue&#8202;=&#8202;wetter</span>'+kl;
    setTimeout(function(){{var c=document.getElementById('lc');if(!c)return;var x=c.getContext('2d'),g=x.createLinearGradient(0,0,70,0);g.addColorStop(0,'rgb(255,100,100)');g.addColorStop(0.5,'rgb(255,255,255)');g.addColorStop(1,'rgb(100,100,255)');x.fillStyle=g;x.fillRect(0,0,70,9);}},30);
  }}else if(mm==='abs'){{
    ld.innerHTML='<span>Low</span><canvas id="lc" width="70" height="9" style="width:70px;height:9px;border-radius:2px;vertical-align:middle;"></canvas><span>High (m AOD)</span>'+kl;
    setTimeout(function(){{var c=document.getElementById('lc');if(!c)return;var x=c.getContext('2d'),g=x.createLinearGradient(0,0,70,0);GS.forEach(function(s){{g.addColorStop(s[0],s[1]);}});x.fillStyle=g;x.fillRect(0,0,70,9);}},30);
  }}else{{  // depth mode
    // Depth legend with ecological threshold tick marks at SD15b (0.61 m)
    // and SD16 (0.98 m) from Curreli et al. (2013).
    ld.innerHTML='<span>0&#8202;m</span><canvas id="lc" width="100" height="9" style="width:100px;height:9px;border-radius:2px;vertical-align:middle;"></canvas><span>'+DEP_MAX.toFixed(1)+'&#8202;m</span><span style="font-size:10px;color:var(--text-light);">depth below surface<br><span style="color:#1565c0;">&#9660;</span>&nbsp;'+DEP_T_WET.toFixed(2)+'&#8202;m wet slack&nbsp;&nbsp;<span style="color:#b71c1c;">&#9660;</span>&nbsp;'+DEP_T_DRY.toFixed(2)+'&#8202;m dry slack</span>'+kl;
    setTimeout(function(){{
      var c=document.getElementById('lc');if(!c)return;
      var x=c.getContext('2d'),g=x.createLinearGradient(0,0,100,0);
      DEP_STOPS.forEach(function(s){{g.addColorStop(s[0],s[1]);}});
      x.fillStyle=g;x.fillRect(0,0,100,9);
      // Threshold tick marks on the gradient.
      var tWet=DEP_T_WET/DEP_MAX*100,tDry=DEP_T_DRY/DEP_MAX*100;
      x.strokeStyle='rgba(0,0,0,0.75)';x.lineWidth=1;
      x.beginPath();x.moveTo(tWet,0);x.lineTo(tWet,9);x.stroke();
      x.beginPath();x.moveTo(tDry,0);x.lineTo(tDry,9);x.stroke();
    }},30);
  }}
}}

document.addEventListener('DOMContentLoaded',function(){{
  document.getElementById('mapC').addEventListener('mousemove',function(e){{
    if(!MW)return;
    var r=this.getBoundingClientRect(),sx=MW/r.width,sy2=MH/r.height;
    var mx=(e.clientX-r.left)*sx,my=(e.clientY-r.top)*sy2;
    var best=null,bd=Infinity;
    for(var i=0;i<WELLS.length;i++){{var w=WELLS[i];if(!w.E||!w.N)continue;var p=tc(w.E,w.N),d=Math.hypot(mx-p.x,my-p.y);if(d<bd){{bd=d;best=w;}}}}
    var tip=document.getElementById('tipDiv');
    if(best&&bd<18){{
      var hb=sea==='annual'?best.mh:sea==='winter'?best.wh:best.sh,dh=best._dh||0;
      var depTxt='';
      if(best.dg!=null&&hb!=null){{
        var depBase=best.dg-hb,depSce=best.dg-(hb+dh);
        depTxt='<br>Depth: '+depBase.toFixed(2)+' \u2192 '+depSce.toFixed(2)+'\u00a0m';
      }}
      tip.innerHTML='<strong>'+best.n+'</strong> \u00b7 C'+best.cl
        +'<br>Baseline: '+hb.toFixed(2)+'\u00a0m\u00a0AOD'
        +'<br>Scenario: '+(hb+dh).toFixed(2)+'\u00a0m\u00a0AOD'
        +'<br>\u0394h: '+(dh>=0?'+':'')+dh.toFixed(3)+'\u00a0m'
        +depTxt
        // Sy must follow the endpoint toggle. It used to print best.sy — the
        // raw per-well WTF median — whatever the slider said, so on Fetter the
        // cards and table showed one Sy and the tooltip showed another. Route
        // it through syEff, the same accessor the table and cards use, and name
        // the endpoint so the two can never be read as disagreeing again.
        +(function(){{
          var md=(CUR_SL||{{}}).sSyMode||0,syv=syEff(best,md);
          if(!syv)return'';
          var lab=md>=0.5?(best.sy!=null?'WTF':'WTF, cluster fallback'):'Fetter';
          return'<br>Sy: '+(syv*100).toFixed(1)+'% ('+lab+')';
        }})();
      tip.style.display='block';
      // Position fixed: offset from cursor
      var tx2=e.clientX+14,ty2=e.clientY-10;
      if(tx2+tip.offsetWidth>window.innerWidth-10)tx2=e.clientX-tip.offsetWidth-14;
      if(ty2<5)ty2=5;
      if(ty2+tip.offsetHeight>window.innerHeight-5)ty2=window.innerHeight-tip.offsetHeight-5;
      tip.style.left=tx2+'px';tip.style.top=ty2+'px';
    }}else{{tip.style.display='none';}}
  }});
  document.getElementById('mapC').addEventListener('mouseleave',function(){{
    document.getElementById('tipDiv').style.display='none';
  }});
}});

function renderBar(){{
  var cls=[1,2,3,4,5];if(hChart)hChart.destroy();var ds,yL;
  if(cm==='dh'){{yL='\u0394h (m)';ds=[{{label:'\u0394h vs baseline',data:cls.map(function(c){{return DH[c]==null?null:+DH[c].toFixed(4);}}),backgroundColor:cls.map(function(c){{var v=DH[c]||0;return v>0.001?'rgba(21,101,192,0.65)':v<-0.001?'rgba(183,28,28,0.65)':'rgba(120,120,120,0.3)'}}),borderColor:cls.map(function(c){{var v=DH[c]||0;return v>0.001?'#1565c0':v<-0.001?'#b71c1c':'#aaa'}}),borderWidth:1.5}}];}}
  else{{yL='m AOD';ds=[{{label:'Baseline',data:cls.map(function(c){{return+(CLIMATE[sea].cluster_heads[c]||0).toFixed(3);}}),backgroundColor:'rgba(120,120,120,0.2)',borderColor:'rgba(120,120,120,0.55)',borderWidth:1}},{{label:'Scenario',data:cls.map(function(c){{return SH[c]==null?null:+SH[c].toFixed(3);}}),backgroundColor:cls.map(function(c){{return CL_COLS[c]+'99';}}),borderColor:cls.map(function(c){{return CL_COLS[c];}}),borderWidth:1.5}}];}}
  hChart=new Chart(document.getElementById('hC').getContext('2d'),{{type:'bar',data:{{labels:cls.map(function(c){{return CL_LABS[c];}}),datasets:ds}},options:{{responsive:true,maintainAspectRatio:false,plugins:{{legend:{{labels:{{font:{{size:10}},boxWidth:9,padding:7}}}}}},scales:{{y:{{title:{{display:true,text:yL,font:{{size:10}}}},ticks:{{font:{{size:10}}}},grid:{{color:'rgba(0,0,0,0.06)'}}}},x:{{ticks:{{font:{{size:10}},maxRotation:15}}}}}}}}}});
}}

function renderTable(){{
  var cls=[1,2,3,4,5],sl=CUR_SL||{{sP_w:1,sP_s:1,sPET_w:1,sPET_s:1,sSyMode:0,sI_c4:FOREST_INTERCEPTION,sI_c5:FOREST_INTERCEPTION,sB2_w:1,sB2_s:1}},cld=CLIMATE[sea],P=cld.P,PET=cld.PET;
  // Choose multipliers matching the current seasonal view; annual = winter+summer average
  var sP=(sea==='winter')?sl.sP_w:(sea==='summer')?sl.sP_s:0.5*(sl.sP_w+sl.sP_s);
  var sPET=(sea==='winter')?sl.sPET_w:(sea==='summer')?sl.sPET_s:0.5*(sl.sPET_w+sl.sPET_s);
  var sB2_view=(sea==='winter')?sl.sB2_w:(sea==='summer')?sl.sB2_s:0.5*(sl.sB2_w+sl.sB2_s);
  var rows=[
    // v2.8.0 -- vegetation-relevant ΔMSL5 row.  Independent of the season
    // tab (spring is its own fixed window).  Pure-climate perturbation,
    // no canopy interception -- mirrors Script 26b exactly; see footnote
    // beneath the table.  Title-case label gives full disambiguation
    // (avoids confusion with "mean sea level") on first appearance.
    {{l:'\u0394MSL5 (m) — Mar\u2013May, van Willegen 2025',
      v:cls.map(function(c){{
        var v=MSL5[c];
        if(v==null)return'\u2014';
        return(v>=0?'+':'')+v.toFixed(3);
      }}),d:true}},
    {{l:'Baseline (m AOD)',v:cls.map(function(c){{return(cld.cluster_heads[c]||0).toFixed(2);}}),d:false}},
    {{l:'Scenario (m AOD)',v:cls.map(function(c){{return SH[c]==null?'\u2014':SH[c].toFixed(2);}}),d:false}},
    {{l:'\u0394 head (m)',v:cls.map(function(c){{return DH[c]==null?'\u2014':(DH[c]>=0?'+':'')+DH[c].toFixed(3);}}),d:true}},
    {{l:'Mean Sy (%)',v:cls.map(function(c){{var cw=WELLS.filter(function(w){{return w.cl===c;}});if(!cw.length)return'\u2014';var s=cw.reduce(function(acc,w){{return acc+syEff(w,sl.sSyMode);}},0)/cw.length;return(s*100).toFixed(1)+'%';}}),d:false}},
    {{l:'Storage shift (mm)',v:cls.map(function(c){{var cw=WELLS.filter(function(w){{return w.cl===c;}});if(!cw.length||DH[c]==null)return'\u2014';var s=cw.reduce(function(acc,w){{return acc+syEff(w,sl.sSyMode);}},0)/cw.length;var shift=s*DH[c]*1000;return(shift>=0?'+':'')+shift.toFixed(1);}}),d:true}},
    {{l:'P\u2091\u2091 mm/mo',v:cls.map(function(c){{var sI_cur=c===4?sl.sI_c4:c===5?sl.sI_c5:0;return(((c===4||c===5)?P*sP*(1-sI_cur):P*sP)*1000).toFixed(1);}}),d:false}},
    // 2.33.0 (D-332): Model B's beta_2, the mean of the cluster's projected sets (pB); withheld clusters show a dash
    {{l:'PET draw mm/mo',v:cls.map(function(c){{var bb=WELLS.filter(function(w){{return w.cl===c&&w.pB;}}).map(function(w){{return w.pB[1];}});if(!bb.length)return'\u2014';var b2=bb.reduce(function(a,x){{return a+x;}},0)/bb.length,b2s=(c===4||c===5)?b2*sB2_view:b2;return(b2s*PET*sPET*1000).toFixed(1);}}),d:false}},
  ];
  function bg(v,d){{if(!d)return'#f5f5f5';var n=parseFloat(v);return n>0.005?'#c8e6c9':n<-0.005?'#ffcdd2':'#f5f5f5';}}
  function tx(v,d){{if(!d)return'#333';var n=parseFloat(v);return n>0.005?'#1b5e20':n<-0.005?'#b71c1c':'#555';}}
  document.getElementById('tbl').innerHTML='<div class="th"></div>'+cls.map(function(c){{return'<div class="th">C'+c+'</div>';}}).join('')+rows.map(function(r){{return'<div class="tl">'+r.l+'</div>'+r.v.map(function(v){{return'<div class="tc" style="background:'+bg(v,r.d)+';color:'+tx(v,r.d)+'">'+v+'</div>';}}).join('');}}).join('');
}}

function renderMonthlyTable(){{
  // Baseline monthly P/PET climatology -- static, called once at init
  var M=CLIMATE.monthly||{{P_mm:{{}},PET_mm:{{}}}};
  var names=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
  var WIN={{11:1,12:1,1:1,2:1,3:1}};
  var SUM={{5:1,6:1,7:1,8:1,9:1}};
  var head='<div class="th">Month</div>';
  for(var i=0;i<12;i++){{head+='<div class="th">'+names[i]+'</div>';}}
  function rowOf(label,series,dec){{
    var s='<div class="tl">'+label+'</div>';
    for(var i=0;i<12;i++){{
      var m=i+1,v=series[String(m)];
      var bg=WIN[m]?'#dde9f2':SUM[m]?'#fdeee1':'#f5f5f5';
      s+='<div class="tc" style="background:'+bg+';color:#333">'+((v!=null)?v.toFixed(dec):'\u2014')+'</div>';
    }}
    return s;
  }}
  var el=document.getElementById('mtbl');
  if(!el)return;
  el.style.gridTemplateColumns='1.3fr repeat(12, minmax(0,1fr))';
  el.innerHTML=head+rowOf('P (mm/mo)',M.P_mm,1)+rowOf('PET (mm/mo)',M.PET_mm,1);
}}

function renderMetrics(){{
  var cls=[1,2,3,4,5],sl=CUR_SL||{{sSyMode:0}};
  function dc(v){{return v>0.002?'#0d47a1':v<-0.002?'#b71c1c':'#333';}}
  function mc(l,v,u,col){{return'<div class="mc"><div class="ml">'+l+'</div><div class="mv" style="color:'+col+'">'+v+' <span class="mu">'+u+'</span></div></div>';}}
  function mg(title,items){{return'<div class="mg"><div class="mg-title">'+title+'</div>'+items+'</div>';}}
  function fmtS(v){{return(v>=0?'+':'')+v.toFixed(1);}}
  function fmtD(v){{return(v>=0?'+':'')+v.toFixed(3);}}
  function clSy(cid){{var cw=WELLS.filter(function(w){{return w.cl===cid;}});return cw.length?cw.reduce(function(s,w){{return s+syEff(w,sl.sSyMode);}},0)/cw.length:0.12;}}
  // All clusters
  var _cv=cls.filter(function(c){{return DH[c]!=null;}});
  var mDH=_cv.length?_cv.reduce(function(s,c){{return s+DH[c];}},0)/_cv.length:0;
  var allW=WELLS.filter(function(w){{return cls.indexOf(w.cl)>=0;}});
  var mSy=allW.length?allW.reduce(function(s,w){{return s+syEff(w,sl.sSyMode);}},0)/allW.length:0.12;
  var mShift=mSy*mDH*1000;
  // Forest (C4+C3f)
  var fW=WELLS.filter(function(w){{return w.cl===4||w.cl===5;}});
  var fDH=fW.length>0?(fW.reduce(function(s,w){{var d=w._dh;return d!=null?s+d:s;}},0)/fW.filter(function(w){{return w._dh!=null;}}).length||0):0;
  var fSy=fW.length?fW.reduce(function(s,w){{return s+syEff(w,sl.sSyMode);}},0)/fW.length:0.12;
  var fShift=fSy*fDH*1000;
  var html=mg('All clusters',mc('\u0394h',fmtD(mDH),'m',dc(mDH))+mc('Sy',(mSy*100).toFixed(1),'%','#333')+mc('Storage',fmtS(mShift),'mm',dc(mDH)));
  for(var ci=0;ci<cls.length;ci++){{
    var c=cls[ci],dh=DH[c]||0,sy=clSy(c),sh=sy*dh*1000;
    if(DH[c]==null){{html+=mg(CL_LABS[c],mc('\u0394h','withheld','','#777'));continue;}}
    html+=mg(CL_LABS[c],mc('\u0394h',fmtD(dh),'m',dc(dh))+mc('Sy',(sy*100).toFixed(1),'%','#333')+mc('Storage',fmtS(sh),'mm',dc(dh)));
  }}
  html+=mg(DH[4]==null?'Forest (C3f; C4 withheld)':'Forest (C4+C3f)',mc('\u0394h',fmtD(fDH),'m',dc(fDH))+mc('Sy',(fSy*100).toFixed(1),'%','#333')+mc('Storage',fmtS(fShift),'mm',dc(fDH)));
  document.getElementById('mrow').innerHTML=html;
}}

function applyLayout(){{
  var ctrl=document.getElementById('ctrlPanel');
  var sp=document.getElementById('splitter');
  if(window.innerWidth<640){{ctrl.style.width='100%';sp.style.display='none';}}
  else{{sp.style.display='';}}
}}
function initSplitter(){{
  var sp=document.getElementById('splitter'),ctrl=document.getElementById('ctrlPanel');
  if(!sp||!ctrl)return;
  var dragging=false,startX=0,startW=0;
  sp.addEventListener('mousedown',function(e){{
    dragging=true;startX=e.clientX;startW=ctrl.offsetWidth;
    sp.classList.add('active');document.body.style.cursor='col-resize';
    document.body.style.userSelect='none';e.preventDefault();
  }});
  document.addEventListener('mousemove',function(e){{
    if(!dragging)return;
    var newW=Math.max(160,Math.min(600,startW+(e.clientX-startX)));
    ctrl.style.width=newW+'px';
  }});
  document.addEventListener('mouseup',function(){{
    if(dragging){{dragging=false;sp.classList.remove('active');
      document.body.style.cursor='';document.body.style.userSelect='';}}
  }});
  sp.addEventListener('touchstart',function(e){{
    dragging=true;startX=e.touches[0].clientX;startW=ctrl.offsetWidth;
    sp.classList.add('active');
  }},{{passive:true}});
  document.addEventListener('touchmove',function(e){{
    if(!dragging)return;
    var newW=Math.max(160,Math.min(600,startW+(e.touches[0].clientX-startX)));
    ctrl.style.width=newW+'px';
  }});
  document.addEventListener('touchend',function(){{
    if(dragging){{dragging=false;sp.classList.remove('active');}}
  }});
}}
function toggleHelp(e){{e.stopPropagation();var dd=document.getElementById('helpDd');if(dd)dd.classList.toggle('open');}}
document.addEventListener('click',function(e){{var dd=document.getElementById('helpDd');if(dd&&!dd.contains(e.target))dd.classList.remove('open');}});
function init(){{applyLayout();initSplitter();sizeMap();
  document.getElementById('vBg').textContent=Math.round(BG_ALPHA*100)+'%';
  drawBg();document.getElementById('sI_c4').value=FOREST_INTERCEPTION;document.getElementById('sI_c5').value=FOREST_INTERCEPTION;rl();renderMonthlyTable();go();
  if(typeof ResizeObserver!=='undefined'){{var mw=document.getElementById('mwrap');if(mw){{new ResizeObserver(function(){{sizeMap();drawBg();drawMap();}}).observe(mw);}}}}
}}
setTimeout(init,60);
window.addEventListener('resize',function(){{applyLayout();sizeMap();drawBg();drawMap();}});
</script>
</body>
</html>
"""


# ============================================================================
# SCENARIO SUMMARY (Python mirror of the viewer's JS calculation)
# ============================================================================

def _expand_seasonal_to_monthly(sP_w, sP_s, sPET_w, sPET_s):
    """
    Convert seasonal P / PET multipliers into 12-element monthly arrays.
    Winter (Nov-Mar) and summer (May-Sep) months take their respective
    seasonal multiplier; April and October are shoulder months taking the
    mean of the two.  Matches Script 26b._monthly_multipliers exactly so
    the viewer's ΔMSL5 row reproduces the canonical
    26b_msl5_ukcp18_projection_summary.csv values.

    Returns (sP_arr, sPET_arr), each a numpy array of length 12 indexed
    0 = January ... 11 = December.
    """
    sP   = np.ones(12)
    sPET = np.ones(12)
    for m in WINTER_MONTHS:
        sP[m - 1]   = sP_w
        sPET[m - 1] = sPET_w
    for m in SUMMER_MONTHS:
        sP[m - 1]   = sP_s
        sPET[m - 1] = sPET_s
    for m in SHOULDER_MONTHS:
        sP[m - 1]   = 0.5 * (sP_w + sP_s)
        sPET[m - 1] = 0.5 * (sPET_w + sPET_s)
    return sP, sPET


def _water_equivalent(sub) -> dict:
    """Sy x Delta-h x 1000, per well, then averaged. See compute_scenario_summary.

    An empty selection, or one with no usable Sy, returns NaN rather than 0.0:
    a zero storage change is a claim, and "we could not compute it" is not.
    """
    if len(sub) == 0:
        return {"we_mean_mm": np.nan, "we_median_mm": np.nan, "sy_mean": np.nan}
    ok = sub[sub["sy"].notna()]
    if len(ok) == 0:
        return {"we_mean_mm": np.nan, "we_median_mm": np.nan, "sy_mean": np.nan}
    we = ok["sy"] * ok["_dh"] * 1000.0
    # Stored unrounded, per D-035: store what the pipeline computed and round
    # where the number is shown. The dh_* columns beside these round at store
    # time and predate the rule; do not copy that here.
    return {
        "we_mean_mm":   float(we.mean()),
        "we_median_mm": float(we.median()),
        "sy_mean":      float(ok["sy"].mean()),
    }


# 2.34.0 (D-332): depth-dependent sets (15_05) left out because their Model B implied base is not below
# ground, {name: implied_datum_m}; filled by projection_coefficient_sets(), counted in the report numbers.
_DDP_EXCLUDED_DATUM = {}


def projection_coefficient_sets(wt):
    """The coefficient sets the sustained projections run on (D-216, D-224), shared by
    compute_scenario_summary() and the scenario viewer so the page and the CSVs cannot
    disagree. Returns (_mb, _mbw, well_B, cent_B, well_A, cent_A): the 03_16 table and its
    well rows, then {well id: (b1, b2, b3) or None} and {cluster: (b1, b2, b3) or None} for
    each form, None where Script 48's identifiability rule fails."""
    # ── D-216 (2.28.0): UKCP18 rows are the sustained LEVEL response on Model B ──
    _mb = pd.read_csv(OUT_03_MODEL_B_PERSISTENCE)
    _mbw = _mb[_mb["level"] == "well"].copy()
    _mbw["id"] = _mbw["well"].apply(_norm)
    _MB_N_PARAMS = 4                                   # beta_1, beta_2, beta_3, intercept

    def _b_set(r):
        ok = response_identified(r["beta_3_B"], r["pvalue_beta_3_B"], r["n"], _MB_N_PARAMS)[0]
        return (float(r["beta_1_B"]), float(r["beta_2_B"]), float(r["beta_3_B"])) if ok else None
    well_B = {r["id"]: _b_set(r) for _, r in _mbw.iterrows()}
    cent_B = {int(r["Cluster"]): _b_set(r)
              for _, r in _mb[_mb["level"] == "centroid"].iterrows()}

    # ── D-224 (2.29.0): the same sustained response on MODEL A, reported beside Model B ──
    # Same months as Model B: reference wells on the comparison window (03_master_data, whose
    # beta_3 p-value is p3w from 03_15), extended wells on their cluster's full-record centroid
    # (03_03, the basis of the 03_16 centroid rows), under the same identifiability rule.
    _MA_N_PARAMS = 3                                   # beta_1, beta_2, beta_3

    def _a_set(b1, b2, b3, p3, n):
        if any(pd.isna(v) for v in (b1, b2, b3, p3, n)):
            return None
        ok = response_identified(b3, p3, n, _MA_N_PARAMS)[0]
        return (float(b1), float(b2), float(b3)) if ok else None
    well_A = {r["id"]: _a_set(r["b1"], r["b2"], r["b3"], r.get("p3w"), LCSC_DATA_LIMIT)
              for _, r in wt.iterrows() if pd.notna(r.get("b1"))}
    _ca = pd.read_csv(OUT_03_MECHANISTIC_TABLE)
    cent_A = {int(r["Cluster"]): _a_set(r["beta_1_recharge_model_a"], r["beta_2_atmospheric_draw_model_a"],
                                        r["beta_3_drainage_model_a"], r["pvalue_beta_3_model_a"], r["n"])
              for _, r in _ca.iterrows()}
    # ── D-280 (2.32.0): the depth-dependent form, the third projection ──
    # Reference wells: their own comparison-window set from Script 15 (inv_L_E fixed at the cluster's,
    # beta refitted), None where it is not identified; extended wells: their cluster's full-record
    # centroid set, as under Model A. Each set is (b1, b2, b3, inv_L_E).
    # 2.34.0 (D-332): each set carries its implied base z = 15_05 implied_datum_m as a fifth element
    # (Script 15 1.11.0 fits Model B); a set whose base is not below ground is not used, and is counted in
    # the module dict _DDP_EXCLUDED_DATUM. A 15_05 without the column (Script 15 < 1.11.0)
    # is Model A and runs at DRAINAGE_DATUM, as before.
    well_D, cent_D = {}, {}
    _DDP_EXCLUDED_DATUM.clear()
    if OUT_15_DDP_PER_WELL.exists():
        _dd = pd.read_csv(OUT_15_DDP_PER_WELL)
        _hasz = "implied_datum_m" in _dd.columns

        def _z(r):
            return float(r["implied_datum_m"]) if _hasz else float(DRAINAGE_DATUM)

        for _, r in _dd[_dd["level"] == "well"].iterrows():
            ok = bool(r["identified"])
            if _hasz and not (_z(r) > 0):
                _DDP_EXCLUDED_DATUM[f"{_norm(r['well'])}"] = _z(r)
                ok = False
            well_D[_norm(r["well"])] = ((float(r["b1"]), float(r["b2"]), float(r["b3"]), float(r["inv_L_E"]), _z(r))
                                        if ok else None)
        for _, r in _dd[(_dd["level"] == "centroid") & (_dd["basis"] == "full_record")].iterrows():
            if _hasz and not (_z(r) > 0):
                _DDP_EXCLUDED_DATUM[f"C{int(r['Cluster'])} centroid"] = _z(r)
                continue
            cent_D[int(r["Cluster"])] = (float(r["b1"]), float(r["b2"]), float(r["b3"]), float(r["inv_L_E"]),
                                         _z(r))
    return _mb, _mbw, well_B, cent_B, well_A, cent_A, well_D, cent_D


def paired_sets(row, sets):
    """One well's Model B sets as _well_level() uses them, without the head check, for the viewer
    (2.33.0, D-332: the viewer is Model B only). pB is the set its level response runs on (its own
    fit, or its cluster's centroid for an extended well); oB is its own fit, for the ΔMSL5 row
    (reference wells only). None where Script 48's identifiability rule fails."""
    _mb, _mbw, well_B, cent_B = sets[:4]
    wid = row["id"]
    cl_ = int(row["Cluster"]) if pd.notna(row["Cluster"]) else None
    pB = well_B[wid] if wid in well_B else cent_B.get(cl_)
    oB = well_B.get(wid)
    return pB, oB


def _end_state_text(climate_stats):
    """The viewer's clearfell note: the open-dune end state per felled cluster, on Model B
    (2.33.0, D-332; Model A's stays in 19_scenario_summary_model_a.csv)."""
    P12 = np.asarray(climate_stats["monthly_P_m_arr"], dtype=float)
    PET12 = np.asarray(climate_stats["monthly_PET_m_arr"], dtype=float)
    es = open_dune_end_state(P12, PET12)
    ident = end_state_beta3_identified()   # 2.40.0 (D-349 B11)
    return "; ".join(f"{CLUSTER_SHORT.get(c, f'C{c}')} as {CLUSTER_SHORT.get(ref, f'C{ref}')}: {es[(c, 'B')]:+.2f} m"
                     + ("" if ident[c][0] else " (a bound only: its drainage coefficient is not identified)")
                     for c, ref in END_STATE_OPEN_DUNE_COUNTERPART.items())   # D-348: C3f as C3o


def end_state_beta3_identified():
    """2.40.0 (D-349 B11): {felled cluster: (identified, p)} for the Model B centroid beta_3 that the cluster's own
    equilibrium in open_dune_end_state() divides by (03_16 centroid rows; Script 48's rule, four parameters). Where it
    fails (C4: p 0.37 on the committed run) the end state is kept as a BOUND resting on an unidentified drainage
    coefficient, labelled so in every row and note, and never quoted as an estimate (D-239, D-333)."""
    mb = pd.read_csv(OUT_03_MODEL_B_PERSISTENCE)
    cb = mb[mb["level"] == "centroid"].set_index("Cluster")
    out = {}
    for c in END_STATE_OPEN_DUNE_COUNTERPART:
        r = cb.loc[c]
        out[c] = (bool(response_identified(r["beta_3_B"], r["pvalue_beta_3_B"], r["n"], 4)[0]),
                  float(r["pvalue_beta_3_B"]))
    return out


def open_dune_end_state(P12, PET12):
    """2.31.0 (T-97, D-239; Martin 2026-10-04): the clearfell's open-dune end state on a cluster
    basis. Each felled forest cluster takes its open-dune counterpart's centroid coefficients
    (config.END_STATE_OPEN_DUNE_COUNTERPART: C4 -> C2, C3f (key 5) -> C3o (key 3), D-348), and the change in the
    equilibrium level under the mean climatology is returned per (cluster, form):

        Model A:  h_eq = (b1·P - b2·PET) / b3            (03_03 *_model_a, full-record centroids)
        Model B:  h_eq = (b1·P - b2·PET + alpha) / b3    (03_16 centroid rows)

    A bound, not a scenario: a cluster's equilibrium sits near its own mean depth, so the swap
    carries position and topography as well as canopy."""
    P, PET = float(np.mean(P12)), float(np.mean(PET12))
    ca = pd.read_csv(OUT_03_MECHANISTIC_TABLE).set_index("Cluster")
    mb = pd.read_csv(OUT_03_MODEL_B_PERSISTENCE)
    cb = mb[mb["level"] == "centroid"].set_index("Cluster")

    def _eq(form, c):
        if form == "A":
            r = ca.loc[c]
            return ((r["beta_1_recharge_model_a"] * P - r["beta_2_atmospheric_draw_model_a"] * PET)
                    / r["beta_3_drainage_model_a"])
        r = cb.loc[c]
        return (r["beta_1_B"] * P - r["beta_2_B"] * PET + r["alpha_B"]) / r["beta_3_B"]
    return {(c, f): float(_eq(f, ref) - _eq(f, c))
            for c, ref in END_STATE_OPEN_DUNE_COUNTERPART.items() for f in ("B", "A")}


# 2.36.0 (D-333): the scenario rows built from the era-refit beta_2 multiplier (CLEARFELL_B2_MULT / THINNING_B2_MULT).
# Broadleaf takes config.BROADLEAF_B2_* (a phenology profile), so it is not among them.
def compute_scenario_summary(wt, climate_stats, out_dir):
    """
    For each scenario x season x cluster, compute the mean Delta-h across all
    wells assigned to that cluster (excluding wells with missing beta or head).
    Writes a tidy summary CSV to out_dir and returns the DataFrame.

    Water equivalent (v2.15.0)
    --------------------------
    `we_mean_mm` / `we_median_mm` are the storage change implied by the head
    change: Sy x Delta-h x 1000, in mm of water.

    This existed before only inside scenario_viewer.html's JavaScript
    (`mSy*mDH*1000`), and every water-equivalent figure quoted in the report and
    the Supplementary Material was read off that screen. Two problems with that.
    The viewer's Sy comes from `syEff(w, sSyMode)`, which follows a slider, so
    the number shown depended on where the slider was standing; and nothing was
    written to disk, so no published figure could be traced or re-derived. On
    2026-08-26 the report, the supplement and the pipeline were found to hold
    three different vintages of these numbers with no way to tell which was
    current.

    Two deliberate choices here:

      per-well, then averaged.  we_mean_mm is mean(Sy_i x dh_i), NOT
      mean(Sy_i) x mean(dh_i). The viewer computes the latter. The mean of the
      products is each well's own storage change averaged across the cluster,
      which is the quantity meant; the product of the means only coincides with
      it when Sy and dh are uncorrelated across wells, and at C4/C3f they are not.

      one Sy, named.  `sy` is the per-well WTF median from
      18_wtf_01_well_sy_estimates.csv (written by Script 18, not 17 — the
      17_-prefixed copy was retired 2026-08-19 under D-038)
      with the cluster floor applied (see fill_sy), NOT either of the viewer's
      two slider endpoints. `sy_mean` is exported alongside so the conversion
      can be checked by hand from the CSV without opening the viewer.

    The MSL5 rows are centroid-level and have no per-well set behind them, so
    they carry no water equivalent rather than a fabricated one.
    """
    _mb, _mbw, well_B, cent_B, well_A, cent_A, well_D, cent_D = projection_coefficient_sets(wt)
    P12 = np.asarray(climate_stats["monthly_P_m_arr"], dtype=float)
    PET12 = np.asarray(climate_stats["monthly_PET_m_arr"], dtype=float)
    season_months = {"winter": WINTER_MONTHS, "summer": SUMMER_MONTHS,
                     "annual": list(range(1, 13))}

    def _well_level(row, sl, h_col, season, form="B", forestry=False):
        """Sustained level response (m) of one well, mean over the season's months,
        on Model B (form "B", D-216) or Model A (form "A", D-224)."""
        if pd.isna(row.get(h_col)):
            return None                                 # a well with no head for the season
        wset, cset = (well_B, cent_B) if form == "B" else (well_A, cent_A)
        cl_ = int(row["Cluster"]) if pd.notna(row["Cluster"]) else None
        # D-224 pairs Model A with Model B. 2.31.0 (T-97, Martin: "Model A at every forest well, C4
        # included"): the forestry rows are NOT paired - they act chiefly on C4, which Model B cannot project.
        paired = not forestry
        if row["id"] in wset:
            B = wset[row["id"]]                         # its own fit (or None)
            if paired and form == "A" and well_B.get(row["id"]) is None:
                B = None                                # D-224: a pair only where Model B projects too
        else:
            B = cset.get(cl_)                           # extended well: the cluster centroid
            if paired and form == "A" and cent_B.get(cl_) is None:
                B = None
        if B is None:
            return None
        cl_ = int(row["Cluster"]) if pd.notna(row["Cluster"]) else None
        if forestry and sl.get("c5_only") and cl_ != 5:
            return None                                 # 2.37.0 (T-209, D-333): not quantified off C5 (C3f)
        sP12, sPET12 = _expand_seasonal_to_monthly(sl["sP_w"], sl["sP_s"], sl["sPET_w"], sl["sPET_s"])
        if forestry:
            # 2.31.0 (T-97, D-239): a management change scales the canopy's draw (sB2) on forest wells, and
            # moves its interception from the baseline to the scenario's (equal under D-239, so no recharge term).
            is_forest = bool(row.get("in_forest", False))
            I_ = (sl["sI_c5" if cl_ == 5 else "sI_c4"]) if is_forest else 0.0
            m2, _ = _expand_seasonal_to_monthly(sl["sB2_w"], sl["sB2_s"], 1.0, 1.0)
            f12 = climate_forcing_change_12(
                B[0], B[1], P12, PET12, sP12, sPET12,
                interception=FOREST_INTERCEPTION if is_forest else 0.0,
                interception_scen=I_, b2_mult12=m2 if is_forest else np.ones(12))
        else:
            # 2.30.0 (D-238): no interception here - the UKCP18 rows keep the canopy, and beta_1 already
            # carries it, so the rainfall change passes through beta_1 unreduced.
            f12 = climate_forcing_change_12(B[0], B[1], P12, PET12, sP12, sPET12)
        ss = sustained_monthly_response(B[2], f12)
        return float(np.mean(ss[[m - 1 for m in season_months[season]]]))

    h_col_map = {"annual": "mh", "winter": "wh", "summer": "sh"}
    rows = []
    perwell = []
    # T-91: a handful of cluster dh_mean cells that report9 §4.13.1/§4.13.2 quote,
    # captured here UNROUNDED (before the round(...,4) below) so the citation binds
    # to the value the scenario was actually computed at.
    rpt = ReportNumbers()
    # 2.27.0 (T-96): how many of the SSM-fitted reference wells the forest scenarios act
    # on directly — report9 §4.13.2 ("only 14 of 66 reference wells are in the two forest
    # clusters"). Counted by cluster (config.FOREST_CIDS), not by the in_forest land-cover
    # flag, which also takes in C3 wells under the canopy.
    _fitted = wt[wt["b1"].notna()]
    rpt.add("scenario_n_wells_forest_clusters", int(_fitted["Cluster"].isin(FOREST_CIDS).sum()),
            unit="wells", well="+".join(f"C{c}" for c in FOREST_CIDS),
            note=f"SSM-fitted reference wells in the forest clusters, of {len(_fitted)} "
                 f"fitted reference wells")
    # 2.33.0 (D-332): model_utils 1.14.0 bounds Model B's beta_3 below at MODEL_B_BETA3_MIN. A bound fit
    # carries a NaN p-value, so response_identified() withholds it as it withheld a negative beta_3 before:
    # count both, so the documents can say how many wells the bound reaches and how many are not projected.
    _bnd = (_mbw["beta_3_bound_binds"].fillna(False).astype(bool) if "beta_3_bound_binds" in _mbw.columns
            else _mbw["beta_3_B"] <= MODEL_B_BETA3_MIN)
    rpt.add("scenario_model_b_n_wells_beta3_bound", int(_bnd.sum()), unit="wells",
            note=f"03_16 reference wells whose Model B beta_3 sits at the lower bound {MODEL_B_BETA3_MIN:g} "
                 f"(model_utils 1.14.0, D-332); of {len(_mbw)} wells")
    _n_ni = int(sum(1 for v in well_B.values() if v is None))
    rpt.add("scenario_model_b_n_wells_not_identified", _n_ni, unit="wells",
            note=f"03_16 reference wells whose Model B beta_3 fails Script 48's identifiability rule "
                 f"(response_identified, 0 < beta_3 < 1 and a finite p-value) and are not projected on their "
                 f"own fit; of {len(well_B)} wells. Not identified at centroid level: "
                 + (", ".join(f"C{c}" for c, v in sorted(cent_B.items()) if v is None) or "none"))
    # 2.34.0 (D-332): depth-dependent sets not used because their Model B implied base is not below ground
    rpt.add("scenario_ddp_n_sets_excluded_datum", len(_DDP_EXCLUDED_DATUM), unit="sets",
            note="15_05 depth-dependent sets (reference wells and full-record centroids) left out: Model B implied "
                 "base DRAINAGE_DATUM - alpha/beta_3 not below ground (D-332)"
                 + (" (" + ", ".join(f"{k} {v:+.1f} m" for k, v in sorted(_DDP_EXCLUDED_DATUM.items())) + ")"
                    if _DDP_EXCLUDED_DATUM else ""))
    rows_A, perwell_A = [], []                         # D-224: Model A, separate files (D-332: the sensitivity)

    def _aggregate_level_a(frame, sc_name, sea):
        """Model A rows for one UKCP18 scenario and season, laid out exactly as the
        Model B rows of 19_scenario_summary.csv / 19_scenario_perwell.csv."""
        frame = frame[frame["_dh"].notna()]
        for _, r in frame.iterrows():
            sy = r["sy"]
            perwell_A.append({
                "well": r["id"], "cluster": f"C{int(r['Cluster'])}" if pd.notna(r["Cluster"]) else "",
                "in_forest": bool(r["in_forest"]), "scenario": sc_name, "season": sea,
                "response": "level_sustained_model_a",
                "dh_m": float(r["_dh"]), "sy": float(sy) if pd.notna(sy) else np.nan,
                "we_mm": float(sy * r["_dh"] * 1000.0) if pd.notna(sy) else np.nan,
            })
        for cl_int in sorted(CLUSTER_LABELS):   # D-348: the five groups
            sub = frame[(frame["Cluster"] == cl_int) & frame["_lvl"]]   # D-348: cluster-level wells
            dh_mean = sub["_dh"].mean() if len(sub) else np.nan
            dh_med = sub["_dh"].median() if len(sub) else np.nan
            if (sc_name, sea, cl_int) == ("ukcp18_2080s", "summer", 2) and pd.notna(dh_mean):
                rpt.add(f"scenario_dh_mean_{sc_name}_{sea}_C{cl_int}_model_a", float(dh_mean),
                        unit="m", well=f"C{cl_int}", era=f"{sc_name} {sea}",
                        note=f"cluster-mean sustained level response, Model A (D-224), unrounded, "
                             f"n={len(sub)} wells")
            rows_A.append({"scenario": sc_name, "season": sea, "response": "level_sustained_model_a",
                           "cluster": f"C{cl_int}", "n_wells": int(len(sub)),
                           "dh_mean_m": dh_mean, "dh_median_m": dh_med,
                           **_water_equivalent(sub)})
        rows_A.append({"scenario": sc_name, "season": sea, "response": "level_sustained_model_a",
                       "cluster": "SITE", "n_wells": int(len(frame)),
                       "dh_mean_m": frame["_dh"].mean() if len(frame) else np.nan,
                       "dh_median_m": frame["_dh"].median() if len(frame) else np.nan,
                       **_water_equivalent(frame)})

    rows_D, perwell_D = [], []                         # D-280: the depth-dependent form, separate files

    def _well_level_ddp(row, sl, h_col, season):
        """2.32.0 (D-280): sustained level response (m) of one well under the depth-dependent form,
        mean over the season's months; paired with Model B as Model A is (D-224). No closed form:
        model_utils.sustained_monthly_response_ddp, the difference of two periodic steady states."""
        if pd.isna(row.get(h_col)):
            return None
        cl_ = int(row["Cluster"]) if pd.notna(row["Cluster"]) else None
        if row["id"] in well_D:
            D_ = well_D[row["id"]] if well_B.get(row["id"]) is not None else None
        else:
            D_ = cent_D.get(cl_) if cent_B.get(cl_) is not None else None
        if D_ is None:
            return None
        sP12, sPET12 = _expand_seasonal_to_monthly(sl["sP_w"], sl["sP_s"], sl["sPET_w"], sl["sPET_s"])
        ss = sustained_monthly_response_ddp(D_[0], D_[1], D_[2], D_[3], P12, PET12, sP12, sPET12,
                                            D_[4])[0]          # 2.34.0 (D-332): the set's implied base
        return float(np.mean(ss[[m - 1 for m in season_months[season]]]))

    def _aggregate_level_d(frame, sc_name, sea):
        """The depth-dependent rows, laid out as the Model A rows (D-280)."""
        frame = frame[frame["_dh"].notna()]
        for _, r in frame.iterrows():
            sy = r["sy"]
            perwell_D.append({
                "well": r["id"], "cluster": f"C{int(r['Cluster'])}" if pd.notna(r["Cluster"]) else "",
                "in_forest": bool(r["in_forest"]), "scenario": sc_name, "season": sea,
                "response": "level_sustained_ddp",
                "dh_m": float(r["_dh"]), "sy": float(sy) if pd.notna(sy) else np.nan,
                "we_mm": float(sy * r["_dh"] * 1000.0) if pd.notna(sy) else np.nan,
            })
        for cl_int in sorted(CLUSTER_LABELS):   # D-348: the five groups
            sub = frame[(frame["Cluster"] == cl_int) & frame["_lvl"]]   # D-348: cluster-level wells
            dh_mean = sub["_dh"].mean() if len(sub) else np.nan
            if (sc_name, sea, cl_int) == ("ukcp18_2080s", "summer", 2) and pd.notna(dh_mean):
                rpt.add(f"scenario_dh_mean_{sc_name}_{sea}_C{cl_int}_ddp", float(dh_mean),
                        unit="m", well=f"C{cl_int}", era=f"{sc_name} {sea}",
                        note=f"cluster-mean sustained level response, depth-dependent form (D-280), unrounded, "
                             f"n={len(sub)} wells")
            rows_D.append({"scenario": sc_name, "season": sea, "response": "level_sustained_ddp",
                           "cluster": f"C{cl_int}", "n_wells": int(len(sub)),
                           "dh_mean_m": dh_mean, "dh_median_m": sub["_dh"].median() if len(sub) else np.nan,
                           **_water_equivalent(sub)})
        rows_D.append({"scenario": sc_name, "season": sea, "response": "level_sustained_ddp",
                       "cluster": "SITE", "n_wells": int(len(frame)),
                       "dh_mean_m": frame["_dh"].mean() if len(frame) else np.nan,
                       "dh_median_m": frame["_dh"].median() if len(frame) else np.nan,
                       **_water_equivalent(frame)})

    for sc_name, sl in SCENARIO_PARAMS.items():
        for sea in SEASONS:
            h_col = h_col_map[sea]
            # D-216 (2.28.0) for the UKCP18 rows; 2.31.0 (T-97, D-239) for the forestry rows too;
            # 2.33.0 (D-332) for the baseline, the last row on Model A (a one-month rate on the
            # 03_master_data cluster means). At baseline climate the sustained response is zero by
            # construction, so the row now says which wells Model B projects (C4 withheld).
            forestry = not sc_name.startswith("ukcp18") and sc_name != "baseline"
            response = "level_sustained_model_b"
            dh = wt.apply(lambda r: _well_level(r, sl, h_col, sea, forestry=forestry), axis=1)
            wt_tmp = wt.assign(_dh=dh)
            for _, r in wt_tmp[wt_tmp["_dh"].notna()].iterrows():
                sy = r["sy"]
                perwell.append({
                    "well": r["id"], "cluster": f"C{int(r['Cluster'])}" if pd.notna(r["Cluster"]) else "",
                    "in_forest": bool(r["in_forest"]), "scenario": sc_name, "season": sea,
                    "response": response,
                    "dh_m": float(r["_dh"]), "sy": float(sy) if pd.notna(sy) else np.nan,
                    "we_mm": float(sy * r["_dh"] * 1000.0) if pd.notna(sy) else np.nan,
                })
            for cl_int in sorted(CLUSTER_LABELS):   # D-348: the five groups
                sub = wt_tmp[(wt_tmp["Cluster"] == cl_int) & wt_tmp["_lvl"]   # D-348: cluster-level wells
                             & wt_tmp["_dh"].notna()]
                dh_mean = sub["_dh"].mean() if len(sub) else np.nan
                dh_med  = sub["_dh"].median() if len(sub) else np.nan
                if (sc_name, sea, cl_int) in (
                        ("ukcp18_2080s", "summer", 2),
                        ("broadleaf", "annual", 5),
                        ("broadleaf", "winter", 5),
                ) and pd.notna(dh_mean):
                    rpt.add(f"scenario_dh_mean_{sc_name}_{sea}_C{cl_int}",
                            float(dh_mean), unit="m",
                            well=f"C{cl_int}", era=f"{sc_name} {sea}",
                            note=f"cluster-mean sustained level response, Model B (D-216, D-332), "
                                 f"unrounded, n={len(sub)} wells")
                rows.append({
                    "scenario":    sc_name,
                    "season":      sea,
                    "response":    response,
                    "cluster":     f"C{cl_int}",
                    "n_wells":     int(len(sub)),
                    "dh_mean_m":   round(dh_mean, 4) if pd.notna(dh_mean) else np.nan,
                    "dh_median_m": round(dh_med,  4) if pd.notna(dh_med)  else np.nan,
                    **_water_equivalent(sub),
                })
            sub_all = wt_tmp[wt_tmp["_dh"].notna()]
            rows.append({
                "scenario":    sc_name,
                "season":      sea,
                "response":    response,
                "cluster":     "SITE",
                "n_wells":     int(len(sub_all)),
                "dh_mean_m":   round(sub_all["_dh"].mean(),   4) if len(sub_all) else np.nan,
                "dh_median_m": round(sub_all["_dh"].median(), 4) if len(sub_all) else np.nan,
                **_water_equivalent(sub_all),
            })
            if sc_name != "baseline" and not sl.get("c5_only"):   # D-224 / D-332: Model A, the sensitivity
                # 2.37.0 (T-209, D-333): no Model A rows for the clearfell and thinning - the A form adds no
                # detecting power and its level scales with the datum
                dhA = wt.apply(lambda r: _well_level(r, sl, h_col, sea, form="A", forestry=forestry), axis=1)
                _aggregate_level_a(wt.assign(_dh=dhA), sc_name, sea)
            if sc_name.startswith("ukcp18"):           # D-280: the depth-dependent form, UKCP18 rows only
                dhD = wt.apply(lambda r: _well_level_ddp(r, sl, h_col, sea), axis=1)
                _aggregate_level_d(wt.assign(_dh=dhD), sc_name, sea)

        # ── ΔMSL5 rows (2.28.0, D-216): per-well Model B sustained spring response ──
        # The same quantity, population and functions as Script 26b 2.0.0's per-well
        # pathway (03_16 well rows, identified wells, spring = MSL_SPRING_MONTHS, pure
        # climate with no canopy interception — the van Willegen convention).
        if not sc_name.startswith("ukcp18"):
            continue
        sP_arr, sPET_arr = _expand_seasonal_to_monthly(
            sl["sP_w"], sl["sP_s"], sl["sPET_w"], sl["sPET_s"])
        spring_idx = [m - 1 for m in MSL_SPRING_MONTHS]
        _lvl_ids = set(wt.loc[wt["_lvl"], "id"])          # D-348
        shifts, _site = {}, []
        for _, r in _mbw.iterrows():
            B = well_B.get(r["id"])
            if B is None:
                continue
            ss = sustained_monthly_response(B[2], climate_forcing_change_12(
                B[0], B[1], P12, PET12, sP_arr, sPET_arr))
            _v = float(np.mean(ss[spring_idx]))
            _site.append(_v)
            if r["id"] in _lvl_ids:                         # D-348: cluster rows from cluster-level wells
                shifts.setdefault(int(r["Cluster"]), []).append(_v)
        tot, acc = 0, 0.0
        for cl_int in sorted(CLUSTER_LABELS):   # D-348: the five groups
            v = shifts.get(cl_int, [])
            m_ = float(np.mean(v)) if v else np.nan
            rows.append({"scenario": sc_name, "season": "msl5",
                         "response": "level_sustained_model_b", "cluster": f"C{cl_int}",
                         "n_wells": len(v),
                         "dh_mean_m": round(m_, 4) if v else np.nan,
                         "dh_median_m": round(float(np.median(v)), 4) if v else np.nan})
        tot, acc = len(_site), float(np.sum(_site))       # D-348: SITE over every well, as before
        if tot:
            rows.append({"scenario": sc_name, "season": "msl5",
                         "response": "level_sustained_model_b", "cluster": "SITE",
                         "n_wells": tot, "dh_mean_m": round(acc / tot, 4),
                         "dh_median_m": np.nan})
        # D-224: the same ΔMSL5 rows on Model A (reference wells, comparison window)
        shifts_A, _site_A = {}, []
        for _, r in wt[wt["b1"].notna()].iterrows():
            A_ = well_A.get(r["id"])
            if A_ is None or well_B.get(r["id"]) is None:     # D-224: like-for-like with Model B
                continue
            ss = sustained_monthly_response(A_[2], climate_forcing_change_12(
                A_[0], A_[1], P12, PET12, sP_arr, sPET_arr))
            _v = float(np.mean(ss[spring_idx]))
            _site_A.append(_v)
            if r["_lvl"]:                                   # D-348: cluster rows from cluster-level wells
                shifts_A.setdefault(int(r["Cluster"]), []).append(_v)
        tot, acc = 0, 0.0
        for cl_int in sorted(CLUSTER_LABELS):   # D-348: the five groups
            v = shifts_A.get(cl_int, [])
            m_ = float(np.mean(v)) if v else np.nan
            rows_A.append({"scenario": sc_name, "season": "msl5",
                           "response": "level_sustained_model_a", "cluster": f"C{cl_int}",
                           "n_wells": len(v),
                           "dh_mean_m": m_ if v else np.nan,
                           "dh_median_m": float(np.median(v)) if v else np.nan})
        tot, acc = len(_site_A), float(np.sum(_site_A))   # D-348: SITE over every well, as before
        if tot:
            rows_A.append({"scenario": sc_name, "season": "msl5",
                           "response": "level_sustained_model_a", "cluster": "SITE",
                           "n_wells": tot, "dh_mean_m": acc / tot,
                           "dh_median_m": np.nan})

    # ── 2.31.0 (T-97, D-239): the open-dune end state, cluster basis - a bound, not a scenario ──
    # 2.40.0 (D-349 B11): where the felled cluster's own Model B beta_3 is not identified (C4), the end state is kept
    # as a bound on an unidentified drainage coefficient - the response label and the note say so; never an estimate.
    _es_id = end_state_beta3_identified()
    for (cl_int, form), d in open_dune_end_state(P12, PET12).items():
        sink = rows if form == "B" else rows_A
        _ok, _p3 = _es_id[cl_int]
        sink.append({"scenario": "end_state_open_dune", "season": "annual",
                     "response": (f"end_state_open_dune_model_{form.lower()}"
                                  + ("" if _ok else "_bound_beta3_not_identified")), "cluster": f"C{cl_int}",
                     "n_wells": 0, "dh_mean_m": d,
                     "dh_median_m": np.nan})
        _why = ("" if _ok else
                f"; A BOUND RESTING ON AN UNIDENTIFIED DRAINAGE COEFFICIENT: C{cl_int}'s Model B beta_3 fails "
                f"Script 48's rule (p = {_p3:.2f}), so this is not an estimate and is never quoted as one (D-333, D-349)")
        rpt.add(f"scenario_end_state_open_dune_C{cl_int}" + ("_model_a" if form == "A" else ""), d, unit="m",
                well=f"C{cl_int}", era="end_state_open_dune annual",
                note=f"change in the equilibrium level when C{cl_int} takes the C{END_STATE_OPEN_DUNE_COUNTERPART[cl_int]} "
                     f"centroid coefficients, Model {form} (a bound: carries position and topography as well "
                     f"as canopy; D-239){_why}")
    for cl_int, (_ok, _p3) in _es_id.items():
        rpt.add(f"scenario_end_state_open_dune_C{cl_int}_beta3_identified", int(_ok), unit="flag", well=f"C{cl_int}",
                era="end_state_open_dune annual",
                note=f"1 if C{cl_int}'s Model B centroid beta_3 passes Script 48's rule (p = {_p3:.3g}); 0: its end state "
                     "is a bound on an unidentified drainage coefficient, not an estimate (D-349 B11)")

    # ── 2.31.0 (Martin 2026-10-04): clearfell and broadleaf conversion as ranges - the bound that returns the
    # canopy's interception difference as recharge (FOREST_INTERCEPTION -> 0 for clearfell, -> BROADLEAF_INTERCEPTION
    # for broadleaf), beside the D-239 form (draw only): what a felling wider than the drawdown reach would keep.
    # Both forms; forest clusters only; report keys for the documents.
    for _scn, _Ib in (("clearfell", 0.0), ("broadleaf", BROADLEAF_INTERCEPTION)):
        _sl_bl = {**SCENARIO_PARAMS[_scn], "sI_c4": _Ib, "sI_c5": _Ib}
        for _sea in SEASONS:
            for form, sink in (("B", rows), ("A", rows_A)):
                if form == "A" and _sl_bl.get("c5_only"):
                    continue                            # 2.37.0 (T-209): the clearfell bound on Model B, C5 (C3f) only
                _dh = wt.apply(lambda r: _well_level(r, _sl_bl, h_col_map[_sea], _sea, form=form, forestry=True), axis=1)
                _fr = wt.assign(_dh=_dh)
                for cl_int in FOREST_CIDS:
                    _sub = _fr[(_fr["Cluster"] == cl_int) & _fr["_lvl"] & _fr["_dh"].notna()]   # D-348
                    if not len(_sub):
                        continue
                    _m = float(_sub["_dh"].mean())
                    sink.append({"scenario": f"{_scn}_interception_bound", "season": _sea,
                                 "response": f"level_sustained_model_{form.lower()}", "cluster": f"C{cl_int}",
                                 "n_wells": int(len(_sub)), "dh_mean_m": _m,
                                 "dh_median_m": float(_sub["_dh"].median()), **_water_equivalent(_sub)})
                    rpt.add(f"scenario_dh_mean_{_scn}_interception_bound_{_sea}_C{cl_int}"
                            + ("_model_a" if form == "A" else ""), _m, unit="m", well=f"C{cl_int}",
                            era=f"{_scn}_interception_bound {_sea}",
                            note=f"cluster-mean sustained level response, Model {form}, {_scn} with its interception "
                                 f"difference returned as recharge ({FOREST_INTERCEPTION:g} -> {_Ib:g}): the "
                                 f"upper end of the {_scn} range (f = 1); n={len(_sub)} wells")

    # 2.38.0 (T-209): all the interception returned at the felled well, Model B, draw unchanged - the f = 1 end
    # of the flux sensitivity at WMC3, so report9 can say how far a full local return overshoots the observed step
    # (replaces the retired interception-form diagnostic, which carried the withdrawn Edge-tier beta_2 multiplier).
    from utils.clearfell_common import IMPACT_WELLS
    _sl_full = {**SCENARIO_PARAMS["clearfell"], "sI_c4": 0.0, "sI_c5": 0.0, "c5_only": False}
    for _w in IMPACT_WELLS:
        _row = wt[wt["id"] == _norm(_w)]
        if _row.empty:
            continue
        v = _well_level(_row.iloc[0], _sl_full, h_col_map["annual"], "annual", form="B", forestry=True)
        if v is not None:
            rpt.add(f"scenario_clearfell_full_return_{_norm(_w)}", float(v), unit="m", well=_w.upper(),
                    era="clearfell, all interception returned, annual",
                    note="sustained annual level response, Model B, to returning all the canopy interception "
                         "as recharge with the draw unchanged (f = 1 of the flux sensitivity); not a scenario")

    pw = pd.DataFrame(perwell)
    # 2.38.0 (T-209): the spread of the C5 wells' own clearfell responses, which report9 quotes beside the mean
    # D-348: the spread beside the cluster mean, so over the same cluster-level C3f wells (key C5)
    _c5 = pw[(pw["scenario"] == "clearfell") & (pw["season"] == "annual") & (pw["cluster"] == "C5")
             & (pw["response"] == "level_sustained_model_b")
             & pw["well"].isin(set(wt.loc[wt["_lvl"], "id"]))]["dh_m"].dropna()
    if len(_c5):
        for _stat, _v in (("min", _c5.min()), ("max", _c5.max())):
            rpt.add(f"scenario_clearfell_C5_dh_{_stat}_m", float(_v), unit="m", well="C5",
                    era="clearfell annual", note=f"{_stat} over the {len(_c5)} cluster-level C3f wells (key C5) of the sustained annual "
                    "level response, Model B (the spread beside the cluster mean)")
    pw.to_csv(OUT_19_SCENARIO_PERWELL, index=False)
    print(f"  Per-well scenario CSV: {OUT_19_SCENARIO_PERWELL.name} ({len(pw)} rows)")

    out = pd.DataFrame(rows)
    out_csv = out_dir / "19_scenario_summary.csv"
    out.to_csv(out_csv, index=False)
    out_A = pd.DataFrame(rows_A)
    out_A.to_csv(OUT_19_SCENARIO_SUMMARY_MODEL_A, index=False)
    pd.DataFrame(perwell_A).to_csv(OUT_19_SCENARIO_PERWELL_MODEL_A, index=False)
    pd.DataFrame(rows_D).to_csv(OUT_19_SCENARIO_SUMMARY_DDP, index=False)          # D-280
    pd.DataFrame(perwell_D).to_csv(OUT_19_SCENARIO_PERWELL_DDP, index=False)
    print(f"  Depth-dependent scenario CSVs (D-280): {OUT_19_SCENARIO_SUMMARY_DDP.name} ({len(rows_D)} rows), "
          f"{OUT_19_SCENARIO_PERWELL_DDP.name} ({len(perwell_D)} rows)")
    print(f"  Model A scenario CSVs (D-224): {OUT_19_SCENARIO_SUMMARY_MODEL_A.name} ({len(out_A)} rows), "
          f"{OUT_19_SCENARIO_PERWELL_MODEL_A.name} ({len(perwell_A)} rows)")
    n_seasons_eff = len(SEASONS) + 1  # +1 for the v2.8.0 msl5 row block
    print(f"  Scenario summary CSV: {out_csv.name} "
          f"({len(out)} rows = {len(SCENARIO_PARAMS)} scenarios x "
          f"{n_seasons_eff} seasons (incl. msl5) x 6 spatial units)")

    # ── v2.8.0 ΔMSL5 cross-script validation ──────────────────────────────────
    # The viewer's ΔMSL5 row aggregates per-well betas to a cluster mean and
    # applies Script 26b's canonical pure-climate perturbation; the same
    # aggregation+formulation is computed independently by 26b v1.1.0
    # (compute_perwell_msl5_summary).  This block loads 26b's per-well CSV
    # and confirms ≤0.5 mm match per (cluster, UKCP18 scenario).  Warns on
    # miss but never crashes the pipeline -- 26b may be absent (first run
    # of a fresh checkout) or out of date.
    try:
        canon_path = OUT_26B_PROJECTION_TABLE_PERWELL
    except NameError:
        canon_path = None
    if canon_path is not None and Path(canon_path).exists():
        try:
            canon = pd.read_csv(canon_path)
            canon_msl5 = canon[canon["cluster_label"].str.startswith("C", na=False)]
            scen_pairs = [("ukcp18_2050s", "2050s"), ("ukcp18_2080s", "2080s")]
            worst_mm = 0.0
            worst_label = ""
            for view_scen, canon_scen in scen_pairs:
                for cid in sorted(CLUSTER_LABELS):   # D-348: the five groups
                    view_val = out[(out["scenario"] == view_scen)
                                   & (out["season"] == "msl5")
                                   & (out["cluster"] == f"C{cid}")]["dh_mean_m"]
                    canon_val = canon_msl5[(canon_msl5["scenario"] == canon_scen)
                                           & (canon_msl5["cluster_id"] == cid)]["msl5_shift_sustained_mean_m"]
                    if view_val.empty or canon_val.empty or not (
                            np.isfinite(float(view_val.iloc[0])) and np.isfinite(float(canon_val.iloc[0]))):
                        continue
                    diff_mm = abs(float(view_val.iloc[0]) - float(canon_val.iloc[0])) * 1000.0
                    if diff_mm > worst_mm:
                        worst_mm  = diff_mm
                        worst_label = f"{view_scen} C{cid}"
            tol_mm = 0.5
            # T-91: this diagnostic was console-only until now (the Methods
            # Supplement, Sub-script 19 section, quotes its worst-case mm figure)
            # — record it whether or not it passed, so that quoted number traces
            # to a committed CSV.
            rpt.add("msl5_crosscheck_worst_diff_mm", float(worst_mm), unit="mm",
                    era=worst_label,
                    note=f"max abs diff vs 26b per-well ΔMSL5 CSV across "
                         f"(cluster x UKCP18 scenario); tolerance {tol_mm} mm")
            if worst_mm <= tol_mm:
                print(f"  ΔMSL5 cross-check vs 26b per-well CSV: "
                      f"max abs diff = {worst_mm:.3f} mm (≤ {tol_mm} mm tolerance) — OK")
            else:
                warnings.warn(
                    f"ΔMSL5 cross-check vs 26b per-well CSV exceeds tolerance: "
                    f"worst = {worst_mm:.3f} mm at {worst_label} "
                    f"(tolerance {tol_mm} mm).  Likely cause: 03_master_data.csv "
                    f"changed since 26b was last rerun; rerun script 26b."
                )
        except Exception as exc:
            warnings.warn(f"ΔMSL5 cross-check skipped: {exc}")
    else:
        print(f"  ΔMSL5 cross-check skipped: 26b per-well CSV not yet generated "
              f"(rerun script 26b to enable validation).")

    # D-224: the same ΔMSL5 cross-check for Model A, against 26b's Model A per-well table
    if Path(OUT_26B_PROJECTION_TABLE_PERWELL_MODEL_A).exists():
        canon_a = pd.read_csv(OUT_26B_PROJECTION_TABLE_PERWELL_MODEL_A)
        canon_a = canon_a[canon_a["cluster_label"].str.startswith("C", na=False)]
        worst_a, worst_a_lab = 0.0, ""
        for view_scen, canon_scen in (("ukcp18_2050s", "2050s"), ("ukcp18_2080s", "2080s")):
            for cid in sorted(CLUSTER_LABELS):   # D-348: the five groups
                v_ = out_A[(out_A["scenario"] == view_scen) & (out_A["season"] == "msl5")
                           & (out_A["cluster"] == f"C{cid}")]["dh_mean_m"]
                c_ = canon_a[(canon_a["scenario"] == canon_scen)
                             & (canon_a["cluster_id"] == cid)]["msl5_shift_sustained_mean_m"]
                if v_.empty or c_.empty or not (np.isfinite(float(v_.iloc[0])) and np.isfinite(float(c_.iloc[0]))):
                    continue
                d_ = abs(float(v_.iloc[0]) - float(c_.iloc[0])) * 1000.0
                if d_ > worst_a:
                    worst_a, worst_a_lab = d_, f"{view_scen} C{cid}"
        rpt.add("msl5_crosscheck_worst_diff_mm_model_a", float(worst_a), unit="mm", era=worst_a_lab,
                note="max abs diff vs 26b per-well Model A ΔMSL5 CSV across (cluster x UKCP18 scenario); "
                     "tolerance 0.5 mm (D-224)")
        print(f"  ΔMSL5 cross-check, Model A: worst {worst_a:.3f} mm ({worst_a_lab or 'none'})")
    else:
        print("  ΔMSL5 cross-check, Model A, skipped: 26b Model A per-well CSV not yet generated")

    # 2.37.0 (T-209, D-333): the clearfell's anchor and its flux-sensitivity fraction, for the viewer's documents
    for _sea, (_st, _lo, _hi) in CLEARFELL_STEP.items():
        rpt.add("scenario_clearfell_anchor_step_m", _st, unit="m", well="WMC3", era=_sea,
                note=f"the clearfell scenario's headline: observed BACI step at the felled well vs the Forest controls "
                     f"(HAC 95% CI {_lo:+.3f} to {_hi:+.3f} m); not mapped (10a)")
    # 2.40.0 (D-349 A15): f is calibrated on WMC3's own fit and the row says so (was Well = C3, the C3o centroid)
    rpt.add("scenario_clearfell_return_fraction", CLEARFELL_FRAC["f"], unit="-", well=CLEARFELL_FRAC["basis"],
            note=f"flux sensitivity f (range {CLEARFELL_FRAC['f_lo']:.3f}-{CLEARFELL_FRAC['f_hi']:.3f}), calibrated through "
                 f"{CLEARFELL_FRAC['basis_note']}: the share of the interception returned as recharge in the clearfell "
                 "rows (applied at C3f wells only, key C5); thinning returns f/2; anchor drift free")
    # 2.40.0 (D-349 B3): the anchor range through the clearfell and thinning rows. Every clearfell/thinning level is
    # linear in f (Model B; the forcing change is beta_1 P I f), so each member's C3f mean is the central value
    # scaled by f_member / f.
    # 2.42.0 (D-357, J-41; Martin 2026-12-04 "A"): the members are drift_free and no_drift. no_drift has an annual
    # step only; its Oct-Mar step, f and scenario levels are not estimated, so a row is written only for a value
    # that exists, and the annual row's note says what is not estimated (no NaN rows).
    _out = pd.DataFrame(rows)
    for m in CLEARFELL_ANCHORS:
        if m == "drift_free":
            continue
        _fm = CLEARFELL_FRAC_RANGE[m]
        _lab = CLEARFELL_ANCHOR_LABELS[m]
        _ne = "" if np.isfinite(_fm) else ("; its Oct-Mar step, return fraction and scenario levels are not "
                                           "estimated (D-357), so the scenarios keep f from the drift-free member")
        for _sea in ("annual", "winter"):
            if not np.isfinite(CLEARFELL_RANGE[m][_sea]):
                continue
            rpt.add(f"scenario_clearfell_anchor_step_m_anchor_{m}", CLEARFELL_RANGE[m][_sea], unit="m", well="WMC3",
                    era=_sea, note=f"the clearfell anchor's {m} member: {_lab}; the headline "
                                   "scenario_clearfell_anchor_step_m is drift free; the record cannot choose between "
                                   f"them (D-357, an inconclusive trial){_ne}")
        if not np.isfinite(_fm):
            continue
        rpt.add(f"scenario_clearfell_return_fraction_anchor_{m}", _fm, unit="-", well=CLEARFELL_FRAC["basis"],
                note=f"as scenario_clearfell_return_fraction, calibrated on the anchor's {m} member: {_lab}")
        for _scn, _share in (("clearfell", 1.0), ("thinning", 0.5)):
            for _sea in ("annual", "winter"):
                _r = _out[(_out["scenario"] == _scn) & (_out["season"] == _sea) & (_out["cluster"] == "C5")
                          & (_out["response"] == "level_sustained_model_b")]["dh_mean_m"]
                _v = (float(_r.iloc[0]) * _fm / CLEARFELL_FRAC["f"]
                      if len(_r) and pd.notna(_r.iloc[0]) and CLEARFELL_FRAC["f"] else float("nan"))
                rpt.add(f"scenario_dh_mean_{_scn}_{_sea}_C5_anchor_{m}", _v, unit="m", well="C5",
                        era=f"{_scn} {_sea}",
                        note=f"C3f (key C5) cluster-mean sustained level, Model B, with f from the anchor's {m} member "
                             f"({_lab}); the 19_scenario_summary.csv row scaled by f_member / f (linear in f)")
    n_rpt = rpt.save(OUT_19_REPORT_NUMBERS)  # T-91
    print(f"  Saved → {OUT_19_REPORT_NUMBERS.name} ({n_rpt} report numbers)")
    return out


# ============================================================================
# MAIN
# ============================================================================

def main(out_path=None):
    banner("19", "Spatial Groundwater Scenarios", version=__version__)
    make_all_dirs()
    out_path = Path(out_path) if out_path else DIR_19 / "scenario_viewer.html"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("Script 19 -- Scenario Viewer Generator")
    print(f"Output: {out_path}")
    print("=" * 60)

    # Load BACI-corrected β₂ multipliers before building scenarios
    _init_scenario_params()
    write_scenario_presets()   # 2.43.0 (D-382)

    print("\n[1/4] Loading data...")
    loc, cl, md, elev, maod, clim, sy_df = load_data()

    print("\n[2/4] Building well table...")
    wt, climate_stats = build_well_table(loc, cl, md, elev, maod, clim, sy_df)

    print("\n[3/4] Loading KML polygons from DATA_DIR...")
    print(f"  DATA_DIR = {DATA_DIR}")
    polys = load_kml_polygons()

    print("\n[4/4] Generating HTML...")
    wells_list   = serialise_wells(wt, projection_coefficient_sets(wt))
    # 2.33.0 (D-332): the clusters the viewer withholds (no well with a Model B set), named in its note
    _withheld = [c for c in sorted(CLUSTER_LABELS)
                 if not any(w["cl"] == c and w["pB"] for w in wells_list)]
    withheld_text = ("withheld: " + ", ".join(CLUSTER_LABELS[c] for c in _withheld)
                     if _withheld else "none at present")
    climate_data = serialise_climate(wt, climate_stats)
    sy_floor_js  = {str(k): v for k, v in SY_FLOOR.items()}
    sy_lower_js  = {str(k): v for k, v in SY_DEFAULTS.items()}

    print("  Building DEM hillshade basemap...")
    hillshade_b64 = build_hillshade_base64(polys.get("site"))

    print("  Building DEM grid for ridge masking...")
    dem_grid = build_dem_grid(polys.get("site"))

    print("  Building the kriging operator (Script 01b's water table)...")
    krig, krig_chk = build_kriging_operator(wt, maod, polys["site"])
    if krig is None:
        error(f"viewer not written: {krig_chk}")
        return 1

    _wa_path = DIR_19.parents[1] / "living" / "wet_area_model.json"
    if _wa_path.exists():
        _wa = json.loads(_wa_path.read_text(encoding="utf-8"))
        _wr = _wa["fitted_range_m"]   # feed stores it as {min,max}; the JS wants [lo,hi]
        _wrange = ([float(_wr["min"]), float(_wr["max"])] if isinstance(_wr, dict)
                   else [float(x) for x in _wr])
        _wc = {k: {kk: (float(vv) if isinstance(vv, str) else vv) for kk, vv in v.items()}
               for k, v in _wa["curves"].items()}   # coerce any stringised curve params
        _wa_area = (_wa.get("cells") or {}).get("floor_ha")
        _wa_embed = json.dumps({"curves": _wc, "fitted_range_m": _wrange,
                                "study_area_ha": (float(_wa_area) if _wa_area is not None else None)},
                               separators=(",", ":"))
    else:
        _wa_embed = "null"
        print("  [wet area] living/wet_area_model.json absent - scenario wet-area panel will hide")
    wet_area_block = _wa_js(_wa_embed)
    def _clearfell_trial_range():
        """2.45.0 (D-357 item 9): the clearfell step's range over the drift and climate models, from the keys behind
        Paper 2's range fields and the User Manual's, at 2 dp: "about -0.09 and +0.12"."""
        from utils.paths import OUT_10A_REPORT
        rn = pd.read_csv(OUT_10A_REPORT)
        vals = []
        for k in ("Canopy_clim_Impact_ewma_3_12_post_step", "ANCOVA_Forest_Impact_clearfell_step"):
            hit = rn.loc[rn["Parameter"] == k, "Value"]
            if hit.empty:
                raise KeyError(f"{k} not in {OUT_10A_REPORT.name} - run Script 10a")
            vals.append(float(hit.iloc[0]))
        lo, hi = (f"{v:+.2f}".replace("-", "\u2212") for v in (min(vals), max(vals)))
        return f"{lo} and {hi}"
    html = HTML_TEMPLATE.format(
        n_wells=len(wt),
        wells_json=json.dumps(wells_list, separators=(",", ":")),
        polys_json=json.dumps(polys, separators=(",", ":")),
        climate_json=json.dumps(climate_data, separators=(",", ":")),
        sy_floor_json=json.dumps(sy_floor_js, separators=(",", ":")),
        sy_lower_json=json.dumps(sy_lower_js, separators=(",", ":")),
        forest_interception=FOREST_INTERCEPTION,
        broadleaf_interception=BROADLEAF_INTERCEPTION,
        thinning_fraction=THINNING_FRACTION,
        clearfell_si_c5=round(FOREST_INTERCEPTION * (1 - CLEARFELL_FRAC["f"]), 4),
        thinning_si_c5=round(FOREST_INTERCEPTION * (1 - CLEARFELL_FRAC["f"] * THINNING_FRACTION), 4),
        clearfell_f_pct=f'{100 * CLEARFELL_FRAC["f"]:.0f}',
        thinning_f_pct=f'{100 * THINNING_FRACTION * CLEARFELL_FRAC["f"]:.0f}',
        clearfell_f_range=f'{100 * CLEARFELL_FRAC["f_lo"]:.0f}\u2013{100 * CLEARFELL_FRAC["f_hi"]:.0f}%',
        clearfell_step_text=(f'{CLEARFELL_STEP["annual"][0]:+.3f} m a year, {CLEARFELL_STEP["winter"][0]:+.3f} m in '
                             f'October\u2013March and none in June\u2013September with the drift before felling fitted, '
                             f'but {CLEARFELL_RANGE["no_drift"]["annual"]:+.3f} m a year with no drift term: a trial '
                             f'the record cannot decide, since it cannot choose between the two drift models'
                             ).replace("-", "\u2212"),   # 2.42.0 (D-357)
        clearfell_trial_range=_clearfell_trial_range(),   # 2.45.0 (D-357 item 9)
        end_state_text=_end_state_text(climate_stats),
        broadleaf_b2_winter=BROADLEAF_B2_WINTER,
        broadleaf_b2_summer=BROADLEAF_B2_SUMMER,
        hillshade_b64=hillshade_b64,
        dem_grid_json=json.dumps(dem_grid, separators=(",", ":")),
        krig_json=json.dumps(krig, separators=(",", ":")),
        ridge_threshold=RIDGE_MASK_THRESHOLD,
        viewer_emin=VIEWER_EMIN,
        viewer_emax=VIEWER_EMAX,
        viewer_nmin=VIEWER_NMIN,
        viewer_nmax=VIEWER_NMAX,
        viewer_version=__version__,
        sd15b=SD15b, sd16=SD16,
        hillshade_alpha=VIEWER_HILLSHADE_ALPHA,
        cluster_labels_json=json.dumps(
            {str(k): v for k, v in CLUSTER_LABELS.items()},
            separators=(",", ":")),
        cluster_colours_json=json.dumps(
            {str(k): CLUSTER_COLOURS[k] for k in CLUSTER_LABELS},
            separators=(",", ":")),
        wet_area_block=wet_area_block,
        withheld_text=withheld_text,
        # 2.44.0 (D-384 web-tools note, card 11): citations and References from tools/self_citations.csv
        cite_m=self_refs.cite_html("Paper M"), cite_u=self_refs.cite_html("Paper U"),
        cite_1=self_refs.cite_html("Paper 1"), cite_2=self_refs.cite_html("Paper 2"),
        cite_report=self_refs.cite_html("Technical report"),
        references_html=(self_refs.references_html(["Paper M", "Paper U", "Paper 1", "Paper 2", "Technical report"])
                         + "\n" + self_refs.external_html(["Betson2002", "Freeman2008", "Komatsu2011"])),
    )

    size_kb = len(html.encode("utf-8")) / 1024
    if size_kb > VIEWER_MAX_KB:
        error(f"viewer not written: {size_kb:.0f} kB exceeds VIEWER_MAX_KB ({VIEWER_MAX_KB:.0f} kB)")
        return 1
    out_path.write_text(html, encoding="utf-8")

    # Scenario summary CSV -- mirrors the viewer's calculation exactly,
    # providing a citeable output for Section 4.9 of the manuscript.
    compute_scenario_summary(wt, climate_stats, DIR_19)

    print(f"\n  Saved   : {out_path}")
    print(f"  Version : v{__version__}")
    print(f"  Size    : {size_kb:.1f} KB")
    print(f"  Wells   : {len(wt)} total  "
          f"(beta available: {wt['b1'].notna().sum()})")
    print(f"  Extent  : E {VIEWER_EMIN}-{VIEWER_EMAX}, N {VIEWER_NMIN}-{VIEWER_NMAX}")
    print(f"  KML     : {list(polys.keys())}")
    print("\n--- Script 19 complete ---")
    print(f"Open {out_path.name} in any browser.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Script 19 -- Generate self-contained scenario viewer HTML")
    parser.add_argument(
        "--out", default=None,
        help="Output path (default: outputs/19_spatial_groundwater/"
             "scenario_viewer.html)")
    args = parser.parse_args()
    sys.exit(main(out_path=args.out) or 0)
