r"""

====================================================================================
10a — THREE-COUNTERFACTUAL ANCOVA-BACI ANALYSIS
====================================================================================
Purpose
-------
Primary clearfell result.  Runs the same ANCOVA model three times with
different control centroids (forest, climate, combined), applied to both
the impact and edge tiers, yielding six ANCOVA results.  Distance-weighted
scraping (exponential decay, λ = clearfell_common.SCRAPING_DECAY_LAMBDA)
replaces the binary scraping dummy.
An easting × post-felling interaction captures coastal erosion trends for
the climate and combined controls (dropped for the forest control where
easting range is insufficient).

Outputs
-------
CSV:
  10a_01_ancova_comparison_table.csv   — 6-row summary: 3 controls × 2 zones
  10a_02_ancova_full_coefficients.csv  — full model coefficients for all 6 runs
  10a_03_baci_timeseries.csv           — BACI displacement time-series data
  10a_report_numbers.csv               — all citable values

Figures:
  10a_04_baci_timeseries_impact.png    — 3-panel: displacement, corrected, CUSUM
  10a_05_baci_timeseries_edge.png      — same for edge zone
  10a_06_climate_sensitivity.png       — CWB vs BACI scatter (pre/post) per control

References
----------
Hollingham (2026), §4.6.  Part of the Script 10 clearfell analysis suite.
====================================================================================
"""

__version__ = "1.35.0"  # 2026-12-16 (Martin, option 1 on card sep-climate-2026-12-16): 10a_19_climate_timescale.csv -- the WMC3- and Edge-Forest5 era steps, the whole-period step and its October-March form, with the climate as P-PET weighted means (half-lives 3-24 months) instead of the cumulative water balance, and with a separate pre-felling climate model for each side; keys Canopy_clim_*. Additive. Was "1.34.0"  # 2026-12-16 (2026-12-16s; Martin approved card report-fading-qualified-draft): 10a_13 gains the Newey-West p of each era step (column p_hac; keys Canopy_era_*_p_hac per drift mode), the single free slope (Canopy_era_*_free_global_slope) and the steps year by year against before felling, no drift (Canopy_year_*_step_<year>). Additive. Was "1.33.0"  # 2026-12-10 (N07b, Martin: "option 1, and add the scaled sentence"): trial_2017_mds_m_base2_after3, trial_2017_full_effect_m_base2_after3, trial_total_area_ha_mds10_keep80, trial_2017_observed_full_effect_m[_lo/_hi]. Additive. Was "1.32.0"  # 2026-12-05 (J-51; Martin 23:11, review-2026-12-05-forest5-wording): Canopy_era_{Impact,Edge}_{early,late}_step_p, the OLS p of the fixed_s25 era steps already in 10a_13_era_split.csv. Additive, no new fit. Was "1.31.0"  # 2026-12-03 (J-39; Martin 08:30Z/08:31Z): the trial noise on the pre-scrape months too (trial_*_prescrape rows), and 10a_18_trial_design_table.csv -- blocks 1-8 x block size x baseline 2-15 yr x after 3/5/10 yr -> step detectable at the wells and full effect, both noise bases. Additive. Was "1.30.0"  # 2026-12-03 (J-39, D-357(2); methods approved by Martin 2026-12-02): 10a_17_trial_detectable_step.csv and the trial_* rows -- the smallest step a designed felling trial could detect, by baseline, wells per block and blocks. Additive. Was "1.29.0"  # 2026-11-27 (D-349 B3): ANCOVA_Forest_Impact_clearfell_step_winter_s_fixed1, the Oct-Mar step with s_coast fixed at 1 (the drift-fixed member of the clearfell anchor range that clearfell_common carries through every forest scenario). Additive. Was "1.28.0"  # Hollingham (2026) — 2026-11-26 (Martin: "Add the 2014–15 term inside Script 10a as a
#   sensitivity"). 10a_16_control_step_2014_sensitivity.csv: every control tier x zone refitted with one extra
#   regressor, a step 1[t >= t*] at the best-AIC month of 2014-06..2015-06 (the winter 2014-15 drop at CEH17/CEH19 and
#   across the site, inside the clearfell BEFORE period); Ctrl_step_2014_* report rows. run_ancova() gains
#   extra_cols=None. Additive: results[] untouched, guarded.
# 1.27.0  # Hollingham (2026) — 2026-11-24 (J-16 §4.6; Martin: "bind the 4 fields"). Four p-values
#   report9 quotes get rows of their own: ancova_{forest,climate}_impact_cwb_x_fell_p, ancova_climate_edge_cwb_x_fell_p
#   and ancova_forest_impact_curv_jointF_p. They were in Notes only, and the text showed them through unrelated
#   fields that happened to display the same digits (ANCOVA_Combined_Impact_Oct2023_step, ...). Emit-only.
# 1.26.0  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "1.25.0"  # Hollingham (2026) - 2026-11-20 (T-209, D-333; changelog 2026-11-20b). paired_attribution():
#   WMC3 minus each control tier (and every control against the rest of its tier, the placebos) on the monthly
#   change, HAC; step, Oct-Mar / Apr-Sep, rain- and PET-scaled steps, monthly profile against the rain and PET
#   climatologies -> 10a_15_paired_attribution.csv and paired_* report keys. Ported from the D-333 review (s3.py),
#   whose figures it reproduces. Additive: no existing output or key changes.
# 1.24.0  # Hollingham (2026) — 2026-10-17. T-125 (spec NRG_spec_paper2_emit_keys_2026-10-17,
#   Martin 22:12 "3 yes"): the ordinary-error p of each zone's scraping step and clearfell step gets
#   its own row (_scraping_step_p, _clearfell_step_p; the value each Note already prints), so Paper 2's
#   robustness-table p is a field. Emit-only.
# 1.23.0  # Hollingham (2026) — 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the forest-edge CWB x felling p, the forest-edge curvature joint-F p, the lag-1
#   autocorrelation of the Forest x Impact residuals, and the p and 95% CI (mm) of the Jun-Sep
#   CWB-dropped step; new rows ancova_forest_edge_cwb_x_fell_p, ancova_forest_edge_curv_jointF_p,
#   ancova_forest_impact_resid_lag1_autocorr, ancova_forest_impact_summer_nocwb_p, _ci_lo_mm, _ci_hi_mm.
#   Emit-only.
# 1.22.0  # Hollingham (2026) — 2026-10-06. T-106 (D-240 Revisit-if): the scraping step in the
#   same models carries Newey-West errors too: <prefix>_scraping_step_p_hac / _se_hac rows and
#   Scraping_p_hac in 10a_01. No estimate moves.
# v1.21.0  # Hollingham (2026) — 2026-10-04. D-240: every clearfell ANCOVA step now carries
#   autocorrelation-robust (Newey-West, Bartlett) errors beside the OLS ones. The residuals are strongly
#   autocorrelated (lag-1 about 0.85 at Forest x Impact), so OLS overstates significance: the headline +108 mm
#   goes from p = 0.003 to p = 0.10. Lags: config.BACI_HAC_MAXLAGS_MONTHS for the monthly fits, one year of
#   the subset's own months for the Jun-Sep and Oct-Mar fits. New rows: <prefix>_clearfell_step_se_hac,
#   _p_hac, _ci_lo_hac, _ci_hi_hac (and the _summer / _winter equivalents), and
#   ANCOVA_Forest_Impact_clearfell_step_winter_minus_summer (+ _se_hac, _p_hac) from one fully interacted
#   Jun-Mar model whose step estimates equal the two separate fits; and the comparison table
#   10a_01 gains Clearfell_se_hac_m / _CI_lo_hac_m / _CI_hi_hac_m / _p_hac / _sig_hac. No point estimate moves (Martin,
#   2026-10-04: "let's do the autocorrelation robust errors for the clear fell headline").
# v1.20.0  # Hollingham (2026) — 2026-10-04. Changelog 2026-10-04d: a direct
#   winter (Oct-Mar, WINTER_RECHARGE_MONTHS, D-100) ANCOVA for Forest x Impact, the
#   counterpart of the Jun-Sep fit, with the same full specification. Emits
#   ANCOVA_Forest_Impact_clearfell_step_winter (+ _winter_R2, _winter_N) to
#   10a_report_numbers.csv, so Paper 2 Section 5.6 can quote the winter benefit
#   beside the summer non-result (Martin, 2026-10-04). Emit-only; no value moves.
# v1.19.0  # Hollingham (2026) — 2026-09-29. T-96: emit-only rows in
#   10a_report_numbers.csv for quantities the report quoted with no row behind them:
#   Network_n_wells (the five-tier design count; report Abstract, report6 Section 1);
#   Fell_centroid_distance per network well + _min/_max per tier (report8 Section 3.5.4
#   control-well distance ranges); Scraping_to_clearfell_months (report9 Section 4.6.1);
#   ANCOVA_Forest_<zone>_coeff_cwb2_x_fell_p, the curvature-term p as its own Value
#   (report10 Sections 5.3.2 / 5.6.1); ANCOVA_<ctrl>_<zone>_absorbed_minus_predicted_drift
#   (report10 Section 5.5); Drift_term_cost_impact_step, all5 free_trend minus no_trend
#   (report10 Section 5.5). No analysis change; no existing value moves.
# v1.18.0  # Hollingham (2026) — 2026-09-28. T-91: adds
#   Easting_vs_dist_coast_r to 10a_report_numbers.csv -- the Pearson correlation
#   between well easting (load_clearfell_data well_locations) and distance to the
#   coast (well_distances_to_coast) across the primary design panel, Impact + Edge
#   + Forest control + Climate control wells, which report10 Section 5.5.1 / 5.7.7
#   quote as the reason easting x time is not a coastal term. Emit-only.
# v1.17.0  # Hollingham (2026) — 2026-09-28. T-91: adds
#   Pre_felling_baseline_years (+ per-tier min/max) rows to
#   10a_report_numbers.csv -- pre-felling monitoring-record length for
#   every Impact/Edge/Forest-control/Coastal-control/Climate-control well,
#   for report8 Section 3.5.4. Uses wells_observed (pre-CEH34-hindcast).
#   No existing value moves; emit-only change.
# v1.16.0  # Hollingham (2026) - 2026-09-26. T-86: the retyped days-per-month literal is now
#   config.DAYS_PER_MONTH, imported (config 1.49.0 named it). No value changes.
# v1.15.0  # Hollingham (2026) - 2026-09-11.
#   UNSILENCED (D-155): the blanket warnings.filterwarnings('ignore') is
#   removed. It hid every DeprecationWarning and RuntimeWarning this script
#   raised, which is the class of signal that would have flagged the fiona
#   1.10 KML change and the pyogrio/fiona engine split before either broke a
#   run. Python's default shows each unique warning once per location.
# v1.14.0  # Hollingham (2026) - 2026-09-07. W96/D-141: 10a_14
#   era-split decay figure (Impact/Edge early vs late x 4 drift modes).
# v1.13.0  # Hollingham (2026) - 2026-09-06. W96/D-141: 10a_13
#   era-split gains a drift-treatment axis (fixed_s25 / none / free_global /
#   free_per_era) so the early->late Forest-control decay can be tested for a
#   coastal-drift artefact before it is interpreted; new drift_mode column
#   (5 contrasts x 4 modes x 2 eras = 40 rows). report_numbers Canopy_era_*
#   still read the fixed_s25 rows -- values unchanged. No headline change.
# v1.12.1  # Hollingham (2026) - 2026-09-06. W96/D-141: fix
#   10a_13 era-split predictor build -- index-comparison arrays are already
#   ndarrays, dropped the erroneous .values on _d_early/_d_late (was
#   AttributeError). No numeric change to any committed output.
# v1.12.0  # Hollingham (2026) - 2026-09-06. W96/D-141: additive
#   canopy-confound sensitivity outputs. 10a_11_replant_proximity.csv (per-well
#   1998-replant proximity + exposure index), 10a_12_control_subset_sensitivity.csv
#   (Impact step under Forest-control subsets x {free_trend, fixed_s1, no_trend})
#   and 10a_13_era_split.csv (early/late decay, drift fixed to the Script 25
#   field). Reads the new 01_locations replant columns and drawdown_lambda from
#   20_report_numbers.csv. A GUARD asserts the all5/free_trend Forest/Impact step
#   still reproduces the committed 10a_01 headline (~+113.1 mm) -- 10a_01..10a_10
#   are byte-identical in method. New report-number rows. NO new registered step.
# v1.11.1  # Hollingham (2026) - 2026-09-02. 1.11.0 DID NOT
#   IMPORT THE PATH IT USED. OUT_10A_DRIFT_EQUIVALENCE was added to paths.py and
#   referenced at module level here, but not added to the `from utils.paths
#   import ...` list - so the module raised NameError on import and run_10 failed
#   at 10a with 13 of 14 sub-scripts already done.
#
#   HOW IT GOT PAST VERIFICATION, WHICH IS THE POINT. The new export block was
#   checked by slicing it out of this file and exec'ing it against a stubbed
#   namespace - and that namespace SUPPLIED OUT_DRIFT_EQUIV directly, so the
#   missing import was invisible to the only test that ran. Testing a fragment
#   in a namespace you built yourself cannot see what the module fails to bring
#   into scope. ast.parse() cannot either: the file was always syntactically
#   valid.
#
#   pyflakes WOULD have caught it, in one command, and was not run. Confirmed
#   after the fact by removing the import again: `undefined name
#   'OUT_10A_DRIFT_EQUIVALENCE'` at the exact line. It is now the first check on
#   any script edited from the bridge, where the module cannot be imported
#   because statsmodels and scipy are absent.
#
# v1.11.0  # Hollingham (2026) - 2026-09-02. D-111'S EQUIVALENCE
#   IS NOW AN ARTEFACT, NOT ONLY AN ASSERTION. Since 1.10.0 this script has
#   fitted the easting design on every run purely to check D-111's premise -
#   that with s_coast FREE the coastal form is that design re-parameterised,
#   identical step, p and AIC to machine precision - and then DISCARDED the fit.
#   So the claim the decision rests on passed silently when it held and stopped
#   the run when it did not, and a reader of the report had nothing to check it
#   against. The fit is already computed; keeping it costs nothing.
#
#   New output 10a_02b_drift_design_equivalence.csv: two rows per contrast,
#   coastal_free and easting, each carrying its drift coefficient IN ITS OWN
#   UNITS beside the step, p and AIC that must agree between them. It is the
#   source for report9 Table 8's easting columns, which until now had no live
#   CSV behind them at all - the published design stopped emitting
#   easting_x_time and the table would have been quoting a superseded run.
#
#   SEPARATE FILE ON PURPOSE. Appending easting_x_time rows to
#   10a_02_ancova_full_coefficients.csv would put two DRIFT_COLUMNS members in
#   one table and trip drift_term()'s two-at-once guard - a guard that exists
#   precisely because a coefficient table ambiguous about which drift the step
#   is net of is worse than one that refuses to load.
#
#   The units column is not decoration. Script 25 v1.20.0 fed the dimensionless
#   s_coast into the easting conversion, coef x dE x 12 x 1000, and emitted an
#   absorbed drift of -309,628,313 mm/yr into this table's own consumer.
#
# v1.10.0  # Hollingham (2026) - 2026-09-02. BACI_DRIFT_DESIGN
#   (D-111, M14). The differential-drift covariate is selectable: "easting" as
#   before, "coastal_free" (adopted, the default) and "coastal_fixed1" (D-111's
#   stated sensitivity, the term subtracted from y as an OFFSET, which is what
#   fixed-at-1 has to mean rather than fitted-and-hoped-near-1).
#
#   THE COLUMN NAME IS NO LONGER TESTED ANYWHERE. `easting_x_time` was a literal
#   string in 28 places here, five of them `if 'easting_x_time' in
#   fit['col_names']` guarding a CORRECTION. A second design under a second
#   column name would have left every one of those False - and a False guard
#   there does not raise, it skips the correction and returns a "corrected"
#   series that was never corrected. Silent, plausible and wrong, in the
#   headline script, under the new default. So downstream asks
#   clearfell_common.drift_term() for THE drift term and never names a design,
#   and the one place a missing column is loud is run_ancova(), once.
#
#   The coastal differential is READ from the committed 25_14 rather than
#   recomputed - evaluating Script 25's decay function a second time here is how
#   two "coastal gradients" begin to disagree. Script 25 runs after Script 10,
#   so this is a second-pass read with a documented first-pass default, the
#   09b/09d/09f pattern. The column is scaled by the differential so the fitted
#   coefficient IS s_coast, directly testable against 1.
#
#   THE DIFFERENTIAL IS PER ZONE x CONTROL, not per control. The first cut of
#   this keyed it on the control alone and so scaled every Edge contrast by the
#   Impact differential; s_coast came out low by exactly Impact-Forest over
#   Edge-Forest = 1.127. It was caught only because the older
#   coastal_drift_differential() still printed the correct Delta-delta beside
#   the wrong s_coast, and the two disagreed in the console. Had both numbers
#   come from the same place they would have agreed with each other and been
#   wrong together, which is the failure this note exists to prevent repeating.
#
#   D-111's premise is ASSERTED, not remembered: with s_coast free the fit must
#   reproduce the easting design's step, p and AIC to machine precision, and the
#   run stops if it does not. That equivalence is the whole reason the change
#   was judged to cost nothing.
#
# v1.9.0
#   Batch two of the seasonal-windows migration (D-100): the window's
#   MONTHS ARE UNCHANGED and the constant is asserted equal to the literal it
#   replaced, in value and in type, read mechanically out of git HEAD. No
#   committed value moves.
#
# v1.8.0  # Hollingham (2026) — 2026-08-29. the clearfell date constant is now named CLEARFELL_DATE (T-17).
#   No value changes; verified by re-run against the 2026-08-29 pipeline outputs.
# v1.7.0  # Hollingham (2026) -- 2026-08-28. s_coast derived from psi
#   (M14 / D-076) and the fixed-at-1 sensitivity committed.
# 1.6.0  # Hollingham (2026) -- 2026-08-21. Far-field control tier added
#   to CONTROLS, plus the per-control-well spread refits behind
#   10a_09_control_well_spread.csv.
#
#   The far-field tier is a control set chosen for DISTANCE CONTRAST against
#   the impact zone rather than for matching its setting, so the BACI
#   easting x time covariate can be tested against the Script 25 coastal-
#   gradient model on a contrast large enough to carry the test. Membership,
#   its admission criterion and the reason NW4 is excluded from it all live in
#   clearfell_common.
#
#   'Combined' is deliberately NOT extended to include the new tier: folding it
#   in would move a published number and buys nothing analytically, since the
#   far-field tier is reported in its own right. See the CONTROLS comment.
#
#   The tier spans a wide band of distances and its members need not respond
#   alike, so the tier estimate is not reported alone: every control tier is
#   also refit one control well at a time and the resulting spread is emitted
#   beside it, for the new tier and the existing ones on the same footing.
#   Additive only -- the six published control x zone fits are untouched.
#
# v1.5.1  # Hollingham (2026) -- 2026-08-18. Store-time rounding removed (D-035): these values
#   are written to CSV at the precision they were computed, and rounding
#   happens where they are displayed. Three decimals is a display rule for
#   quantities of order one; applied at storage it costs a significant
#   figure on the small ones - beta_3 ~ 0.018, Sy ~ 0.31 - and the loss
#   compounds through every statistic taken afterwards.
#
# v1.5.0  # Hollingham (2026) — 2026-07-03
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); del _sys, _os

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)

from utils.clearfell_common import (
    load_clearfell_data, apply_ceh34_hindcast, IMPACT_WELLS, EDGE_WELLS,
    FOREST_CONTROL_WELLS, COASTAL_CONTROL_WELLS, CLIMATE_CONTROL_WELLS,
    FAR_FIELD_CONTROL_WELLS, FAR_FIELD_CONTROL_LABEL,
    ALL_NETWORK_WELLS, CLEARFELL_DATE, SCRAPING_DATE, SCRAPING_DATE_2,
    PRE_FELL_START, SCRAPING_DECAY_LAMBDA, compute_baci_displacement,
    compute_cwb, build_scraping_covariate_centroid, distance_from_ceh36,
    distance_from_fell_centroid, coastal_drift_differential,
    scraping_weight, ReportNumbers, print_network_summary,
    well_distances_to_coast, tier_distance_stats, far_field_tier_audit,
)
from utils.paths import (make_all_dirs, DIR_10, OUT_10A_CONTROL_WELL_SPREAD, OUT_10A_PAIRED_ATTRIBUTION,
                        OUT_10A_DRIFT_EQUIVALENCE,
                        OUT_10A_REPLANT_PROXIMITY, OUT_10A_CONTROL_SUBSET, OUT_10A_CTRL_STEP_2014,
                        OUT_10A_ERA_SPLIT, OUT_10A_ERA_FIG, OUT_20_REPORT_NUMBERS, INT_LOCATIONS,
                        DATA_FELLING_1998_1, DATA_FELLING_1998_2,
                        DATA_FELLING_1998_3)
from utils.config import BACI_DRIFT_DESIGN, CLEARFELL_ERA_SPLIT
from utils.clearfell_common import (
    drift_term, coastal_differential_mm_yr, CONTROL_TIER_COMPOSITION,
    DRIFT_COLUMNS,
)
from utils.render_utils import render_figure
from utils.config import SUMMER_MINIMUM_MONTHS
from utils.config import WINTER_RECHARGE_MONTHS
from utils.config import BACI_HAC_MAXLAGS_MONTHS
from utils.config import CLIMATE_EWMA_HALFLIVES_MONTHS, CLIMATE_EWMA_SPECS
OUT_10A_CLIMATE_TIMESCALE = DIR_10 / "10a_19_climate_timescale.csv"
import statsmodels.api as sm
from utils.config import DAYS_PER_MONTH
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from scipy import stats as sp_stats
import json


# ============================================================================
# 1.25.0 (T-209, D-333): the paired attribution test, ported from the D-333 review (s3.py)
# ============================================================================
def paired_attribution(wells, climate, rpt, out_path):
    """WMC3's monthly water-table change minus the mean of a control tier, regressed on rain, PET and both
    heads (centred, so the step is datum-free), with a post-felling step, a winter/summer split, a step that
    scales with rain and one that scales with PET, the monthly profile, and the same test on every control
    well against the rest of its tier (the placebos). D-333's attribution figures read from this output."""
    from utils.model_utils import build_ssm_frame
    win_months = list(WINTER_RECHARGE_MONTHS)

    def frame(w):
        f = build_ssm_frame(wells[w], climate)
        f = f[f.index >= PRE_FELL_START].copy()
        f["post"] = (f.index >= CLEARFELL_DATE).astype(float)
        f["S"] = (f.index >= SCRAPING_DATE).astype(float)
        return f

    def paired(target, ctrl):
        f = frame(target)
        C = pd.concat([frame(c)[["Delta_h", "h_prev"]].add_suffix("_" + c) for c in ctrl], axis=1)
        f = f.join(C, how="inner").dropna()
        dC = f[[f"Delta_h_{c}" for c in ctrl]].mean(axis=1)
        hC = f[[f"h_prev_{c}" for c in ctrl]].mean(axis=1)
        y = f.Delta_h - dC
        Pc, Ec = f.P - f.P.mean(), f.PET - f.PET.mean()
        base = pd.DataFrame({"const": 1.0, "P": f.P, "mPET": -f.PET,
                             "mhW": -(f.h_prev - f.h_prev.mean()), "mhC": -(hC - hC.mean()), "S": f.S},
                            index=f.index)

        def fit(extra):
            X = base.assign(**extra)
            return sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
        m0, ma = fit({}), fit({"post": f.post})
        mP, mE = fit({"postP": f.post * f.P}), fit({"postPET": -f.post * f.PET})
        win = f.index.month.isin(win_months).astype(float)
        ms = fit({"post_winter": f.post * win, "post_summer": f.post * (1 - win)})
        r = dict(n=len(f), step=ma.params["post"], p_step=ma.pvalues["post"],
                 winter=ms.params["post_winter"], p_winter=ms.pvalues["post_winter"],
                 summer=ms.params["post_summer"], p_summer=ms.pvalues["post_summer"],
                 p_winter_eq_summer=float(ms.t_test("post_winter - post_summer = 0").pvalue),
                 dB1_rain=mP.params["postP"], p_rain=mP.pvalues["postP"],
                 dB2_pet=mE.params["postPET"], p_pet=mE.pvalues["postPET"],
                 dAIC_step=ma.aic - m0.aic, dAIC_rain=mP.aic - m0.aic, dAIC_pet=mE.aic - m0.aic)
        prof = None
        X = base.copy()
        for m in range(1, 13):
            X[f"m{m}"] = f.post * (f.index.month == m)
        mm = sm.OLS(y, X).fit()
        prof = np.array([mm.params[f"m{m}"] for m in range(1, 13)])
        Pcl = np.array([f.P[f.index.month == m].mean() for m in range(1, 13)])
        Ecl = np.array([f.PET[f.index.month == m].mean() for m in range(1, 13)])
        r["profile_corr_rain"] = float(np.corrcoef(prof, Pcl)[0, 1])
        r["profile_corr_pet"] = float(np.corrcoef(prof, Ecl)[0, 1])
        return r

    FC = [w for w in FOREST_CONTROL_WELLS if w in wells.columns]
    FCp = [w for w in FC if w != "nw10"]
    CC = [w for w in CLIMATE_CONTROL_WELLS if w in wells.columns]
    rows = []
    for lab, ctrl in (("WMC3-Forest", FC), ("WMC3-Forest(pine)", FCp),
                      ("WMC3-Climate", CC), ("WMC3-Forest+Climate", FC + CC)):
        rows.append(dict(pair=lab, kind="impact", **paired("wmc3", ctrl)))
    for grp, nm in ((FC, "Forest"), (CC, "Climate")):
        for c in grp:
            rows.append(dict(pair=f"{c.upper()}-{nm}(rest)", kind="placebo",
                             **paired(c, [x for x in grp if x != c])))
    R = pd.DataFrame(rows)
    R.to_csv(out_path, index=False)
    saved(f"{out_path.name} ({len(R)} rows)")

    imp = R.set_index("pair").loc["WMC3-Forest"]
    pl = R[R.kind == "placebo"]
    src = "10a_15_paired_attribution.csv"
    for col, unit, what in (("step", "m/month", "post-felling step in monthly change"),
                            ("winter", "m/month", "Oct-Mar post-felling step"),
                            ("summer", "m/month", "Apr-Sep post-felling step"),
                            ("dB1_rain", "-", "post-felling change in the rain coefficient"),
                            ("dB2_pet", "-", "post-felling change in the PET coefficient")):
        rpt.add(f"paired_WMC3_Forest_{col}", float(imp[col]), unit=unit, well="WMC3",
                note=f"{what}, WMC3 minus the Forest-control mean, HAC (6 lags) ({src})")
        pcol = {"step": "p_step", "winter": "p_winter", "summer": "p_summer",
                "dB1_rain": "p_rain", "dB2_pet": "p_pet"}[col]
        rpt.add(f"paired_WMC3_Forest_{col}_p", float(imp[pcol]), unit="", well="WMC3",
                note=f"HAC p of paired_WMC3_Forest_{col} ({src})")
        n_big = int((pl[col].abs() >= abs(imp[col])).sum())
        rpt.add(f"paired_placebo_{col}_n_as_large", n_big, unit="wells", well="placebos",
                note=f"control wells (each against the rest of its tier, n={len(pl)}) whose {col} is at least "
                     f"as large in magnitude as WMC3-Forest's ({src})")
        rpt.add(f"paired_placebo_{col}_sd", float(pl[col].std(ddof=1)), unit=unit, well="placebos",
                note=f"standard deviation of the placebo {col} values, n={len(pl)} ({src})")
    rpt.add("paired_placebo_n", int(len(pl)), unit="wells", well="placebos",
            note=f"placebo pairs: each Forest and Climate control well against the rest of its tier ({src})")
    for k in ("dAIC_rain", "dAIC_pet", "profile_corr_rain", "profile_corr_pet", "p_winter_eq_summer"):
        rpt.add(f"paired_WMC3_Forest_{k}", float(imp[k]), unit="", well="WMC3",
                note={"dAIC_rain": "AIC change for a step that scales with rain, against no step",
                      "dAIC_pet": "AIC change for a step that scales with PET, against no step",
                      "profile_corr_rain": "correlation of the monthly post-felling profile with the rain climatology",
                      "profile_corr_pet": "correlation of the monthly post-felling profile with the PET climatology",
                      "p_winter_eq_summer": "HAC p that the winter and summer steps are equal"}[k] + f" ({src})")
    return R


def main():
    make_all_dirs()

    # ============================================================================
    # OUTPUT PATHS
    # ============================================================================
    OUT_COMPARISON    = DIR_10 / "10a_01_ancova_comparison_table.csv"
    OUT_FULL_COEFFS   = DIR_10 / "10a_02_ancova_full_coefficients.csv"
    OUT_DRIFT_EQUIV   = OUT_10A_DRIFT_EQUIVALENCE      # paths.py — Script 25 reads it
    OUT_TIMESERIES    = DIR_10 / "10a_03_baci_timeseries.csv"
    OUT_REPORT        = DIR_10 / "10a_report_numbers.csv"
    OUT_WELL_SPREAD   = OUT_10A_CONTROL_WELL_SPREAD   # paths.py — Script 25 reads it
    OUT_COASTAL_SCALE = DIR_10 / "10a_09_coastal_scale_factor.csv"
    OUT_COASTAL_FIXED1= DIR_10 / "10a_10_coastal_fixed1_sensitivity.csv"
    # Primary figures (Forest control only — for report)
    OUT_FIG_IMPACT    = DIR_10 / "10a_04_baci_timeseries_impact.png"
    OUT_FIG_EDGE      = DIR_10 / "10a_05_baci_timeseries_edge.png"
    OUT_FIG_SCATTER   = DIR_10 / "10a_06_climate_sensitivity.png"
    OUT_FIG_CUSUM_IMP = DIR_10 / "10a_07_cusum_impact.png"
    OUT_FIG_CUSUM_EDGE= DIR_10 / "10a_08_cusum_edge.png"
    # Supplementary figures (three-panel, all controls)
    OUT_FIG_IMPACT_3P = DIR_10 / "10a_S1_baci_timeseries_impact_3panel.png"
    OUT_FIG_EDGE_3P   = DIR_10 / "10a_S2_baci_timeseries_edge_3panel.png"
    OUT_FIG_SCATTER_3P= DIR_10 / "10a_S3_climate_sensitivity_3panel.png"

    # ============================================================================
    # MATPLOTLIB DEFAULTS
    # ============================================================================
    apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures

    # Colour-blind-safe palette
    CB_FOREST  = '#4DAC26'
    CB_CLIMATE = '#4575B4'
    CB_COMBINED = '#7570B3'  # muted purple
    CB_IMPACT  = '#D73027'
    CB_EDGE    = '#F46D43'
    # The controls the FIGURES plot. This is deliberately narrower than CONTROLS:
    # the supplementary three-panel figures are the three published counterfactuals
    # and their panel geometry is fixed to that set. The far-field tier is a
    # distance-contrast diagnostic feeding the Script 25 corroboration and is
    # reported through the CSVs, so adding it here would change published figures
    # for no analytical gain.
    CONTROL_COLOURS = {
        'Forest':   CB_FOREST,
        'Climate':  CB_CLIMATE,
        'Combined': CB_COMBINED,
    }


    # ============================================================================
    # UTILITY: OLS WITH SE, P, R², AIC
    # ============================================================================

    def ols_fit(y, X):
        """OLS fit returning coefficients, standard errors, p-values, R², AIC.

    Parameters
    ----------
    y : 1-D array
    X : 2-D array with intercept column included

    Returns
    -------
    dict with keys: b, se, p, r2, aic, n, k, resid
    """
        y = np.asarray(y, dtype=float)
        X = np.asarray(X, dtype=float)
        n, k = X.shape
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        resid = y - X @ b
        ss_res = float(resid @ resid)
        ss_tot = float(((y - y.mean()) ** 2).sum())
        r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else np.nan
        s2 = ss_res / (n - k) if n > k else np.nan
        try:
            cov = s2 * np.linalg.inv(X.T @ X)
            se = np.sqrt(np.diag(cov))
        except np.linalg.LinAlgError:
            se = np.full(k, np.nan)
        t_stat = b / se
        p_vals = 2 * sp_stats.t.sf(np.abs(t_stat), df=n - k)
        aic = n * np.log(ss_res / n) + 2 * k if n > 0 and ss_res > 0 else np.nan
        return dict(b=b, se=se, p=p_vals, r2=r2, aic=aic,
                    n=n, k=k, resid=resid)


    def format_p(p):
        """Format p-value for console output."""
        if pd.isna(p):
            return "NA"
        if p < 0.001:
            return "<0.001"
        return f"{p:.4f}"


    def p_to_sig(p):
        if pd.isna(p):
            return ""
        if p < 0.001:
            return "***"
        if p < 0.01:
            return "**"
        if p < 0.05:
            return "*"
        return "ns"


    # ============================================================================
    # LOAD DATA
    # ============================================================================
    banner("10a", "THREE-COUNTERFACTUAL ANCOVA-BACI", version=__version__)

    phase(1, "Loading data")
    wells, _wells_prov, climate, master, well_locations, valid_tiers = load_clearfell_data()
    # T-91: kept pre-hindcast for Pre_felling_baseline_years -- the CEH34
    # hindcast splices in synthetic donor-regression values before
    # 2010-08-01 (a single-well sensitivity tool per its own docstring,
    # not observational data), which would overstate CEH34's actual
    # monitoring record.
    wells_observed = wells
    wells = apply_ceh34_hindcast(wells)
    print_network_summary(valid_tiers)

    # The far-field tier states its own geometry rather than a comment asserting
    # it: distances come from the committed well metadata and the admission
    # threshold is config.FAR_FIELD_REACH_MULTIPLE x the fitted cross-shore reach,
    # read live from Script 25's panel-fit table.
    _ff_audit = far_field_tier_audit()
    if not _ff_audit.empty:
        _r0 = _ff_audit.iloc[0]
        info(f"Far-field control tier: {len(_ff_audit)} wells, "
             f"mean {_r0['tier_mean_dist_m']:.0f} m from the coast, "
             f"span {_r0['tier_span_m']:.0f} m, "
             f"contrast {_r0['contrast_vs_impact_m']:.0f} m against the impact "
             f"zone at {_r0['impact_dist_m']:.0f} m")
        info(f"  admission threshold {_r0['admission_threshold_m']:.0f} m "
             f"= {_r0['admission_threshold_m'] / _r0['reach_L_m']:.2f} x the "
             f"fitted reach {_r0['reach_L_m']:.0f} m ({_r0['reach_source']}); "
             f"members clearing it: "
             f"{int(_ff_audit['clears_threshold'].sum())}/{len(_ff_audit)}")
        for _, _rw in _ff_audit.iterrows():
            print(f"     {_rw['well']:<8}  d = {_rw['dist_coast_m']:7.1f} m"
                  f"   {'clears' if _rw['clears_threshold'] else 'BELOW'} "
                  f"threshold")

    # ============================================================================
    # BUILD BACI DISPLACEMENT TIME-SERIES (for each control)
    # ============================================================================
    phase(2, "Building BACI displacement time-series")
    # NOTE on 'Combined'.  It is the union of the three tiers it names and NOTHING
    # ELSE.  The far-field tier is a separate entry below and is deliberately NOT
    # folded into 'Combined': doing so would change a published clearfell step for
    # no analytical gain, since the far-field result is reported in its own right
    # and its value lies in the distance contrast that pooling would dilute.
    CONTROLS = {
        'Forest':   FOREST_CONTROL_WELLS,                    # C4 only (5 wells)
        'Climate':  CLIMATE_CONTROL_WELLS,                   # C3 (5 wells)
        'Combined': (FOREST_CONTROL_WELLS +                  # All 12 controls
                     COASTAL_CONTROL_WELLS +
                     CLIMATE_CONTROL_WELLS),
        # Chosen for distance contrast, not for matching the impact zone's
        # setting — see clearfell_common.FAR_FIELD_CONTROL_WELLS for the
        # admission criteria and for why NW4 is excluded from it.
        FAR_FIELD_CONTROL_LABEL: FAR_FIELD_CONTROL_WELLS,
    }

    ZONES = {
        'Impact': IMPACT_WELLS,
        'Edge':   EDGE_WELLS,
    }


    def build_ancova_frame(wells, climate, target_wells, control_wells,
                           well_locations, lambda_m=SCRAPING_DECAY_LAMBDA,
                           control_label=None, zone_label='Impact'):
        """Build the ANCOVA design matrix for one zone × one control.

    Returns a DataFrame with columns:
      baci_disp, cwb_c, D_scrape, D_fell, cwb_x_fell,
      easting_x_fell (optional — only if eastings span > 200 m among
      the union of target + control wells)
    plus metadata columns: Post, Scraped.
    """
        # ── BACI displacement ────────────────────────────────────────────
        baci = compute_baci_displacement(wells, target_wells, control_wells)

        # ── CWB ──────────────────────────────────────────────────────────
        cwb = compute_cwb(climate)
        common = baci.index.intersection(cwb.index)
        df = pd.DataFrame({
            'baci_disp': baci.loc[common],
            'cwb':       cwb.loc[common],
        }).dropna()

        # ── Record-length-balance cutoff ─────────────────────────────────
        # Pooled BACI inference requires that target and control centroids
        # are aggregated over a period in which all wells contribute equally.
        # See clearfell_common.py docstring for the principle.
        df = df.loc[df.index >= PRE_FELL_START]

        if len(df) < 20:
            return None

        # Centre CWB on its own mean
        df['cwb_c'] = df['cwb'] - df['cwb'].mean()

        # ── Scraping covariate (distance-weighted) ───────────────────────
        # The BACI displacement is target_centroid − control_centroid, so
        # the scraping covariate for the BACI should also be a differential:
        # target scraping weight − control scraping weight.
        target_scrape = build_scraping_covariate_centroid(
            df.index, SCRAPING_DATE, well_locations, target_wells, lambda_m)
        control_scrape = build_scraping_covariate_centroid(
            df.index, SCRAPING_DATE, well_locations, control_wells, lambda_m)
        df['D_scrape'] = target_scrape.loc[df.index] - control_scrape.loc[df.index]

        # ── Re-scraping (Oct 2023) ───────────────────────────────────────
        target_scrape2 = build_scraping_covariate_centroid(
            df.index, SCRAPING_DATE_2, well_locations, target_wells, lambda_m)
        control_scrape2 = build_scraping_covariate_centroid(
            df.index, SCRAPING_DATE_2, well_locations, control_wells, lambda_m)
        df['D_scrape2'] = target_scrape2.loc[df.index] - control_scrape2.loc[df.index]

        # ── Clearfell dummy ──────────────────────────────────────────────
        df['D_fell'] = (df.index >= CLEARFELL_DATE).astype(float)

        # ── CWB × clearfell interaction ──────────────────────────────────
        df['cwb_x_fell'] = df['cwb_c'] * df['D_fell']

        # ── Easting interaction (coastal erosion gradient) ────────────────
        # Compute the mean easting of each well in the combined set, then
        # check whether the easting range > 200 m (otherwise the term is
        # uninformative).
        all_wells_in_model = list(set(target_wells + control_wells))
        eastings = []
        for w in all_wells_in_model:
            if w in well_locations:
                eastings.append(well_locations[w]['easting'])
        easting_range = max(eastings) - min(eastings) if len(eastings) >= 2 else 0

        # For the BACI displacement, the easting signal enters as the
        # difference between target centroid easting and control centroid
        # easting, interacted with post-felling time.  If the easting range
        # among all wells < 200 m (i.e. forest control wells all clustered
        # together), we drop this term.
        # Months since the start of the frame, kept as a COLUMN rather than a
        # local. It was local until 2026-08-28 and computed only inside the easting
        # branch, so the elapsed-time axis every drift term shares was reachable
        # only through a term that may not exist. The s_coast fixed-at-1 sensitivity
        # (D-076) needs the same axis, and rebuilding it downstream from df.index
        # would be one more place for the epoch to disagree.
        t0 = df.index.min()
        df['months_since'] = (df.index - t0).days / DAYS_PER_MONTH

        # ── The drift term (D-111) ───────────────────────────────────────
        # Which covariate carries the differential drift is config.BACI_DRIFT_DESIGN.
        # A per-well control (control_label=None) has no 25_14 tier row and so no
        # coastal differential; it keeps the easting design whatever the flag says,
        # and that is stated rather than silently defaulted — the per-well table is
        # a diagnostic breakdown, not the headline.
        design = (BACI_DRIFT_DESIGN if control_label in CONTROL_TIER_COMPOSITION
                  else 'easting')

        df['has_easting'] = False
        df['has_drift'] = False

        if design == 'easting':
            if easting_range > 200:
                target_eastings = [well_locations[w]['easting'] for w in target_wells
                                   if w in well_locations]
                control_eastings = [well_locations[w]['easting'] for w in control_wells
                                    if w in well_locations]
                if target_eastings and control_eastings:
                    delta_easting = np.mean(target_eastings) - np.mean(control_eastings)
                    df['easting_x_time'] = delta_easting * df['months_since']
                    df['has_easting'] = True
                    df['has_drift'] = True
        else:
            # SCALED SO THE COEFFICIENT IS s_coast ITSELF. The differential is
            # mm/yr and baci_disp is metres, so /1000 and /12 put the column in
            # metres per month; the fitted coefficient is then dimensionless and
            # s_coast = 1 means "the panel drifts at exactly the amplitude Script 25
            # fitted network-wide", which is the quantity D-111 tests against 1.
            d_delta = coastal_differential_mm_yr(control_label, zone_label)
            df['coastal_x_time'] = (d_delta / 12000.0) * df['months_since']
            df['has_drift'] = True

        return df


    def run_ancova(df, include_drift=None, include_scrape2=False,
                   include_easting=None, hac_lags=None, extra_cols=None):
        """Run ANCOVA on a prepared DataFrame.

    Parameters
    ----------
    df : DataFrame from build_ancova_frame()
    include_drift : bool or None
        If None, auto-detect from df['has_drift'].
    include_scrape2 : bool
        If True, add Oct 2023 re-scraping term and compare AIC.
    include_easting : bool or None
        Accepted spelling of include_drift, kept so callers written against the
        easting-only design keep working. The term is no longer necessarily an
        easting one — see config.BACI_DRIFT_DESIGN.

    Returns
    -------
    dict with full results
    """
        if include_easting is not None and include_drift is None:
            include_drift = include_easting
        if include_drift is None:
            include_drift = (df['has_drift'].iloc[0] if 'has_drift' in df
                             else (df['has_easting'].iloc[0]
                                   if 'has_easting' in df else False))

        # Build design matrix
        cols = ['cwb_c', 'D_scrape', 'D_fell', 'cwb_x_fell']
        col_names = ['intercept', 'cwb', 'scraping', 'clearfell', 'cwb_x_fell']
        y = df['baci_disp'].values

        # THE ONE PLACE A MISSING DRIFT COLUMN IS LOUD. Every downstream site asks
        # drift_term(..., required=False) and skips when there is none, which is
        # correct there and would be silent here: a design that declares a drift
        # term and finds no column would fit a model with no drift correction at all
        # and report it as the headline. So it raises here, once.
        dcol = drift_term(df, required=False)
        if include_drift and dcol is None:
            raise KeyError(
                f"BACI_DRIFT_DESIGN={BACI_DRIFT_DESIGN!r} declares a drift term but "
                f"the frame carries no column from {list(DRIFT_COLUMNS)}. "
                "build_ancova_frame() was called without control_label, or the "
                "coastal donor could not be read.")

        if include_drift and dcol is not None:
            if BACI_DRIFT_DESIGN == 'coastal_fixed1':
                # FIXED AT 1 MEANS NOT FITTED. Subtracting the column from y as an
                # offset is what pins the coefficient at exactly 1; adding it to the
                # design matrix and hoping it comes out near 1 is a different claim.
                y = y - df[dcol].values
            else:
                cols.append(dcol)
                col_names.append(dcol)

        # 1.28.0: extra regressors for a sensitivity (10a_16). None - every published fit - adds nothing.
        for c in (extra_cols or []):
            cols.append(c)
            col_names.append(c)

        X = np.column_stack([np.ones(len(df))] + [df[c].values for c in cols])

        fit = ols_fit(y, X)
        fit['col_names'] = col_names

        # CI for clearfell step
        fell_idx = col_names.index('clearfell')
        ci_lo = fit['b'][fell_idx] - 1.96 * fit['se'][fell_idx]
        ci_hi = fit['b'][fell_idx] + 1.96 * fit['se'][fell_idx]
        fit['clearfell_step'] = fit['b'][fell_idx]
        fit['clearfell_p'] = fit['p'][fell_idx]
        fit['clearfell_ci'] = (ci_lo, ci_hi)

        # Autocorrelation-robust errors (D-240). Newey-West needs the rows in time
        # order; the frame is monthly and sorted, and this asserts it rather than
        # assuming it.
        if not df.index.is_monotonic_increasing:
            raise ValueError("ANCOVA frame is not in time order; Newey-West lags would be meaningless")
        _L = BACI_HAC_MAXLAGS_MONTHS if hac_lags is None else int(hac_lags)
        _h = sm.OLS(y, X).fit(cov_type='HAC', cov_kwds={'maxlags': _L})
        _se = float(_h.bse[fell_idx])
        fit['hac_lags'] = _L
        fit['clearfell_se_hac'] = _se
        fit['clearfell_p_hac'] = float(_h.pvalues[fell_idx])
        fit['clearfell_ci_hac'] = (fit['clearfell_step'] - 1.96 * _se,
                                   fit['clearfell_step'] + 1.96 * _se)
        _si = col_names.index('scraping')
        fit['scraping_se_hac'] = float(_h.bse[_si])
        fit['scraping_p_hac'] = float(_h.pvalues[_si])

        # Scraping step
        scr_idx = col_names.index('scraping')
        fit['scraping_step'] = fit['b'][scr_idx]
        fit['scraping_p'] = fit['p'][scr_idx]

        # Oct 2023 re-scraping test (Model 3)
        if include_scrape2 and 'D_scrape2' in df.columns:
            cols2 = cols + ['D_scrape2']
            X2 = np.column_stack([np.ones(len(df))] + [df[c].values for c in cols2])
            fit2 = ols_fit(y, X2)
            fit['m3_scrape2_coef'] = fit2['b'][-1]
            fit['m3_scrape2_p'] = fit2['p'][-1]
            fit['m3_aic'] = fit2['aic']
            fit['m2_aic'] = fit['aic']
            fit['daic'] = fit2['aic'] - fit['aic']
        else:
            fit['m3_scrape2_coef'] = np.nan
            fit['m3_scrape2_p'] = np.nan
            fit['daic'] = np.nan

        return fit


    # ============================================================================
    # RUN THREE-COUNTERFACTUAL ANCOVA
    # ============================================================================
    phase(3, "Running three-counterfactual ANCOVA")
    results = {}       # keyed by (control_label, zone_label)
    # The easting-design fit kept beside each coastal fit, for the D-111
    # equivalence artefact. Empty unless BACI_DRIFT_DESIGN == 'coastal_free'.
    easting_equivalence = {}
    ancova_frames = {} # keyed the same way

    for ctrl_label, ctrl_wells in CONTROLS.items():
        for zone_label, zone_wells in ZONES.items():
            key = (ctrl_label, zone_label)
            print(f"   {ctrl_label} control × {zone_label}...", end=" ")

            df = build_ancova_frame(
                wells, climate, zone_wells, ctrl_wells,
                well_locations, lambda_m=SCRAPING_DECAY_LAMBDA,
                control_label=ctrl_label, zone_label=zone_label)

            if df is None or len(df) < 20:
                skipped("(insufficient data)")
                continue

            ancova_frames[key] = df

            # Drift term: auto-detect from the frame the design built.
            use_easting = df['has_drift'].iloc[0]

            fit = run_ancova(df, include_drift=use_easting,
                             include_scrape2=True)
            results[key] = fit

            # ── D-111's premise, asserted rather than remembered ─────────
            # D-111 adopts coastal_free on the grounds that with s_coast FREE the
            # decay term is the easting design RE-PARAMETERISED: identical step,
            # p-value and AIC to machine precision, so no published number moves.
            # That is the entire reason the change was judged to cost nothing. If it
            # ever stops holding, the decision's basis has gone, and it should stop
            # the run rather than quietly publish a different number under a
            # decision that assumed this one.
            if BACI_DRIFT_DESIGN == 'coastal_free' and use_easting:
                df_e = build_ancova_frame(
                    wells, climate, zone_wells, ctrl_wells,
                    well_locations, lambda_m=SCRAPING_DECAY_LAMBDA,
                    control_label=None, zone_label=zone_label)  # None -> easting
                if df_e is not None and bool(df_e['has_drift'].iloc[0]):
                    fit_e = run_ancova(df_e, include_drift=True)
                    # KEEP IT. Until 2026-09-02 this fit was made, compared, and
                    # thrown away, so D-111's premise was asserted on every run and
                    # evidenced on none: a reader of the report had no artefact
                    # against which to check the claim the decision rests on. It
                    # costs nothing to retain — the fit is already computed — and it
                    # is what report9 Table 8's easting columns are sourced from.
                    easting_equivalence[(ctrl_label, zone_label)] = fit_e
                    for field, tol in (('clearfell_step', 1e-9),
                                       ('clearfell_p', 1e-9),
                                       ('aic', 1e-6)):
                        a, b_ = float(fit[field]), float(fit_e[field])
                        if not np.isclose(a, b_, rtol=0, atol=tol):
                            raise AssertionError(
                                f"D-111 equivalence FAILED at {ctrl_label} x "
                                f"{zone_label}: {field} is {a!r} under coastal_free "
                                f"and {b_!r} under easting (atol {tol}). With "
                                f"s_coast free these must agree to machine "
                                f"precision; D-111 rests on it.")

            step_mm = fit['clearfell_step'] * 1000
            ci_mm = (fit['clearfell_ci'][0] * 1000, fit['clearfell_ci'][1] * 1000)
            print(f"step = {step_mm:+.0f} mm  "
                  f"CI = [{ci_mm[0]:+.0f}, {ci_mm[1]:+.0f}]  "
                  f"p = {format_p(fit['clearfell_p'])}  "
                  f"R² = {fit['r2']:.3f}")

    # ============================================================================
    # DIRECT SUMMER FIT (Jun-Sep) — Forest × Impact only
    # ============================================================================
    # Replaces the arithmetic SUMMER_SCALING_RATIO construct in Script 21
    # (Defect 14).  Re-fits the same ANCOVA specification on the Jun-Sep
    # subset of the existing Forest × Impact ANCOVA frame; emits the
    # directly-fitted summer clearfell step plus a no-CWB sensitivity
    # variant.  Only the Forest × Impact case is fit because:
    #   (a) the summer band in Script 21 is constructed only for the
    #       headline forecaster preset (Forest control, Impact zone);
    #   (b) other control × zone combinations are reported as annual-only
    #       in the comparison table and not used in any seasonal scenario.
    # ============================================================================
    print("\n3a. Direct summer (Jun-Sep) ANCOVA — Forest × Impact...")

    summer_results = {}
    SUMMER_MONTHS = list(SUMMER_MINIMUM_MONTHS)
    SUMMER_KEY = ('Forest', 'Impact')

    if SUMMER_KEY in ancova_frames:
        df_summer = ancova_frames[SUMMER_KEY].loc[
            ancova_frames[SUMMER_KEY].index.month.isin(SUMMER_MONTHS)
        ].copy()
        n_pre  = int((df_summer['D_fell'] == 0).sum())
        n_post = int((df_summer['D_fell'] == 1).sum())
        print(f"   Summer panel: N = {len(df_summer)}  (pre-fell {n_pre}, post-fell {n_post})")

        # --- Fit A: full spec (mirrors annual model) ---
        use_easting = bool(df_summer['has_drift'].iloc[0])
        summer_fit_full = run_ancova(df_summer, include_drift=use_easting,
                                     include_scrape2=False,
                                     hac_lags=len(SUMMER_MONTHS))
        summer_results['full'] = summer_fit_full

        step_mm = summer_fit_full['clearfell_step'] * 1000
        ci_mm = (summer_fit_full['clearfell_ci'][0] * 1000,
                 summer_fit_full['clearfell_ci'][1] * 1000)
        print(f"   Full spec  : step = {step_mm:+.0f} mm  "
              f"CI = [{ci_mm[0]:+.0f}, {ci_mm[1]:+.0f}]  "
              f"p = {format_p(summer_fit_full['clearfell_p'])}  "
              f"R² = {summer_fit_full['r2']:.3f}  "
              f"AIC = {summer_fit_full['aic']:.2f}")

        # --- Fit B: CWB dropped (sensitivity variant) ---
        # Reuses the design-matrix construction from run_ancova but with
        # cwb_c and cwb_x_fell columns omitted.
        cols_noCWB = ['D_scrape', 'D_fell']
        names_noCWB = ['intercept', 'scraping', 'clearfell']
        _d = drift_term(df_summer, required=False)
        if use_easting and _d is not None and BACI_DRIFT_DESIGN != 'coastal_fixed1':
            cols_noCWB.append(_d)
            names_noCWB.append(_d)
        X_noCWB = np.column_stack([np.ones(len(df_summer))]
                                  + [df_summer[c].values for c in cols_noCWB])
        y_summer = df_summer['baci_disp'].values
        fit_noCWB = ols_fit(y_summer, X_noCWB)
        fit_noCWB['col_names'] = names_noCWB
        fell_idx = names_noCWB.index('clearfell')
        ci_lo = fit_noCWB['b'][fell_idx] - 1.96 * fit_noCWB['se'][fell_idx]
        ci_hi = fit_noCWB['b'][fell_idx] + 1.96 * fit_noCWB['se'][fell_idx]
        fit_noCWB['clearfell_step'] = fit_noCWB['b'][fell_idx]
        fit_noCWB['clearfell_p'] = fit_noCWB['p'][fell_idx]
        fit_noCWB['clearfell_ci'] = (ci_lo, ci_hi)
        summer_results['noCWB'] = fit_noCWB

        step_mm = fit_noCWB['clearfell_step'] * 1000
        ci_mm = (ci_lo * 1000, ci_hi * 1000)
        print(f"   No-CWB     : step = {step_mm:+.0f} mm  "
              f"CI = [{ci_mm[0]:+.0f}, {ci_mm[1]:+.0f}]  "
              f"p = {format_p(fit_noCWB['clearfell_p'])}  "
              f"R² = {fit_noCWB['r2']:.3f}  "
              f"AIC = {fit_noCWB['aic']:.2f}")

        # ΔAIC: full vs no-CWB
        daic = summer_fit_full['aic'] - fit_noCWB['aic']
        print(f"   ΔAIC (full − no-CWB) = {daic:+.2f}  "
              f"({'CWB retained' if daic < 0 else 'CWB dropped'} preferred)")
    else:
        skipped("Forest × Impact ANCOVA frame unavailable")

    # ============================================================================
    # 3a-w. DIRECT WINTER (Oct-Mar) ANCOVA — Forest × Impact (v1.20.0)
    # The counterpart of the Jun-Sep fit above: the same full specification on
    # the WINTER_RECHARGE_MONTHS subset (D-100), so the clearfell step can be read
    # in the recharge half of the year as well as the summer-minimum months.
    # ============================================================================
    print("\n3a-w. Direct winter (Oct-Mar) ANCOVA — Forest × Impact...")
    winter_results = {}
    if SUMMER_KEY in ancova_frames:
        df_winter = ancova_frames[SUMMER_KEY].loc[
            ancova_frames[SUMMER_KEY].index.month.isin(list(WINTER_RECHARGE_MONTHS))
        ].copy()
        n_pre  = int((df_winter['D_fell'] == 0).sum())
        n_post = int((df_winter['D_fell'] == 1).sum())
        print(f"   Winter panel: N = {len(df_winter)}  (pre-fell {n_pre}, post-fell {n_post})")
        winter_fit = run_ancova(df_winter,
                                include_drift=bool(df_winter['has_drift'].iloc[0]),
                                include_scrape2=False,
                                hac_lags=len(WINTER_RECHARGE_MONTHS))
        winter_results['full'] = winter_fit

        # Winter minus summer (D-240): one fully interacted model on the Jun-Mar
        # months, so both steps equal the separate fits above and their difference
        # gets a Newey-West error over one year of those months.
        if 'full' in summer_results:
            _df = ancova_frames[SUMMER_KEY]
            _df = _df.loc[_df.index.month.isin(list(WINTER_RECHARGE_MONTHS) + SUMMER_MONTHS)]
            _y = _df['baci_disp'].values.astype(float)
            _cols = ['cwb_c', 'D_scrape', 'D_fell', 'cwb_x_fell']
            _dc = drift_term(_df, required=False)
            if bool(_df['has_drift'].iloc[0]) and _dc is not None:
                if BACI_DRIFT_DESIGN == 'coastal_fixed1':
                    _y = _y - _df[_dc].values
                else:
                    _cols.append(_dc)
            _W = _df.index.month.isin(list(WINTER_RECHARGE_MONTHS)).astype(float)
            _X = np.column_stack([np.ones(len(_df))] + [_df[c].values for c in _cols] + [_W]
                                 + [_W * _df[c].values for c in _cols])
            _iw = 1 + len(_cols) + 1 + _cols.index('D_fell')
            _L = len(WINTER_RECHARGE_MONTHS) + len(SUMMER_MONTHS)
            _hd = sm.OLS(_y, _X).fit(cov_type='HAC', cov_kwds={'maxlags': _L})
            winter_results['minus_summer'] = dict(
                diff=float(_hd.params[_iw]), se_hac=float(_hd.bse[_iw]),
                p_hac=float(_hd.pvalues[_iw]), lags=_L, n=len(_df))
            print(f"   Winter − summer: {_hd.params[_iw]*1000:+.0f} mm  "
                  f"Newey-West se {_hd.bse[_iw]*1000:.0f} mm, p = {format_p(_hd.pvalues[_iw])}")
        print(f"   Full spec  : step = {winter_fit['clearfell_step'] * 1000:+.0f} mm  "
              f"CI = [{winter_fit['clearfell_ci'][0] * 1000:+.0f}, "
              f"{winter_fit['clearfell_ci'][1] * 1000:+.0f}]  "
              f"p = {format_p(winter_fit['clearfell_p'])}  "
              f"R² = {winter_fit['r2']:.3f}")
    else:
        skipped("Forest × Impact ANCOVA frame unavailable")

    # ============================================================================
    # 3b. CURVATURE (CWB² × felling) SENSITIVITY VARIANT — Forest Impact + Edge
    # ============================================================================
    # The headline ANCOVA fits a LINEAR CWB × felling interaction, which tests
    # whether felling changed the *linear* climate sensitivity of the water
    # table.  That interaction is non-significant (the linear buffering test is
    # null).  A linear slope is, however, a blunt instrument for a hypothesis
    # about climate *extremes*: a buffering effect concentrated at the wet/dry
    # tails can average to zero across the full CWB range.
    #
    # This block fits a non-linear extension — the headline design matrix plus
    # a centred CWB² main effect and a CWB² × felling interaction — on the
    # full-data Forest control frames for the Impact and Edge zones.  It is a
    # REPORTED SENSITIVITY VARIANT only: the headline clearfell step and the
    # linear model are unchanged.  The variant exists so §4.6 can cite the
    # curvature result (and its ΔAIC against the linear model) from a pipeline
    # output rather than an external diagnostic.
    #
    # Interpretation note for the report: a significant cwb2_x_fell term
    # indicates the felling response is CWB-state-dependent (concave — larger
    # uplift in dry/low-CWB conditions).  This is consistent with — but not on
    # its own proof of — a dry-period canopy-buffering mechanism; state
    # dependence has alternative explanations (post-felling non-stationary
    # drift, the coastal-erosion gradient).  Report neutrally and as
    # preliminary.  See FINDING_canopy_buffering_consolidated.md.
    print("\n3b. Curvature (CWB² × felling) variant — Forest × Impact, Edge...")

    curvature_results = {}
    for zone_label in ZONES.keys():
        ckey = ('Forest', zone_label)
        if ckey not in ancova_frames:
            print(f"   {zone_label}: SKIPPED — Forest ANCOVA frame unavailable")
            continue

        df_c = ancova_frames[ckey].copy()
        use_easting = bool(df_c['has_drift'].iloc[0])

        # Centred CWB² main effect and its interaction with the felling dummy.
        # cwb_c is already mean-centred in build_ancova_frame(); squaring it
        # keeps the curvature term on the same centred basis as the linear term.
        df_c['cwb2_c'] = df_c['cwb_c'] ** 2
        df_c['cwb2_x_fell'] = df_c['cwb2_c'] * df_c['D_fell']

        # Linear (headline-shape) model — refit here so the ΔAIC comparison is
        # on the identical row set as the curvature model.
        lin_cols = ['cwb_c', 'D_scrape', 'D_fell', 'cwb_x_fell']
        lin_names = ['intercept', 'cwb', 'scraping', 'clearfell', 'cwb_x_fell']
        _d = drift_term(df_c, required=False)
        if use_easting and _d is not None and BACI_DRIFT_DESIGN != 'coastal_fixed1':
            lin_cols.append(_d)
            lin_names.append(_d)
        y_c = df_c['baci_disp'].values
        X_lin = np.column_stack([np.ones(len(df_c))]
                                + [df_c[c].values for c in lin_cols])
        fit_lin = ols_fit(y_c, X_lin)

        # Curvature model — headline design + cwb2_c + cwb2_x_fell
        cur_cols = lin_cols + ['cwb2_c', 'cwb2_x_fell']
        cur_names = lin_names + ['cwb2_c', 'cwb2_x_fell']
        X_cur = np.column_stack([np.ones(len(df_c))]
                                + [df_c[c].values for c in cur_cols])
        fit_cur = ols_fit(y_c, X_cur)
        fit_cur['col_names'] = cur_names

        # Clearfell step CI (re-referenced under the curvature model)
        fell_idx = cur_names.index('clearfell')
        ci_lo = fit_cur['b'][fell_idx] - 1.96 * fit_cur['se'][fell_idx]
        ci_hi = fit_cur['b'][fell_idx] + 1.96 * fit_cur['se'][fell_idx]
        fit_cur['clearfell_step'] = fit_cur['b'][fell_idx]
        fit_cur['clearfell_p'] = fit_cur['p'][fell_idx]
        fit_cur['clearfell_ci'] = (ci_lo, ci_hi)

        # ΔAIC: curvature vs linear (negative = curvature preferred)
        fit_cur['daic_vs_linear'] = fit_cur['aic'] - fit_lin['aic']

        # Joint F-test for the two added curvature terms
        n, k_cur = fit_cur['n'], fit_cur['k']
        rss_lin = float(fit_lin['resid'] @ fit_lin['resid'])
        rss_cur = float(fit_cur['resid'] @ fit_cur['resid'])
        f_stat = ((rss_lin - rss_cur) / 2.0) / (rss_cur / (n - k_cur))
        fit_cur['joint_F'] = f_stat
        fit_cur['joint_F_p'] = float(sp_stats.f.sf(f_stat, 2, n - k_cur))

        curvature_results[zone_label] = fit_cur

        c2_idx = cur_names.index('cwb2_x_fell')
        print(f"   {zone_label}: cwb2_x_fell = {fit_cur['b'][c2_idx]:+.3e}  "
              f"p = {format_p(fit_cur['p'][c2_idx])}  "
              f"ΔAIC = {fit_cur['daic_vs_linear']:+.2f}  "
              f"joint F = {f_stat:.2f} (p = {format_p(fit_cur['joint_F_p'])})  "
              f"step {fit_lin['b'][lin_names.index('clearfell')]*1000:+.0f}→"
              f"{fit_cur['clearfell_step']*1000:+.0f} mm")

    # ============================================================================
    # PER-CONTROL-WELL SPREAD
    # ============================================================================
    # A control tier's ANCOVA is fitted against the tier CENTROID, so the result is
    # a tier mean and says nothing about whether the tier's members agree.  That
    # matters most for a tier selected on distance rather than on setting: its
    # members can sit a long way apart and need not respond alike, in which case
    # the tier mean is the less meaningful summary and a reader has to be able to
    # see it.
    #
    # The spread is measured by refitting the SAME specification with each control
    # well used singly as the control set, and reporting the resulting range beside
    # the tier estimate.  It is computed for EVERY control tier, not only the new
    # one: a spread is only interpretable against the spread the established tiers
    # show, and quoting it for one tier alone would invite the reader to judge it
    # against zero.
    #
    # These are diagnostics.  None of them replaces a tier fit, and the tier fits
    # above are untouched by this section.
    print("\n3c. Per-control-well spread — refitting each tier one control well "
          "at a time...")

    _coast_dists = well_distances_to_coast()
    spread_rows = []

    for ctrl_label, ctrl_wells in CONTROLS.items():
        tier_stats = tier_distance_stats(ctrl_wells, _coast_dists)
        for zone_label, zone_wells in ZONES.items():
            tier_fit = results.get((ctrl_label, zone_label))
            if tier_fit is None:
                continue

            tier_east = np.nan
            _d = drift_term(tier_fit['col_names'], required=False)
            if _d is not None:
                tier_east = float(tier_fit['b'][tier_fit['col_names'].index(_d)])

            per_well = []
            for cw in ctrl_wells:
                df_w = build_ancova_frame(
                    wells, climate, zone_wells, [cw],
                    well_locations, lambda_m=SCRAPING_DECAY_LAMBDA)
                if df_w is None or len(df_w) < 20:
                    skipped(f"{ctrl_label} × {zone_label}: {cw.upper()} "
                            f"(insufficient data)")
                    continue
                fit_w = run_ancova(
                    df_w, include_drift=bool(df_w['has_drift'].iloc[0]))
                e_coef = e_se = e_p = np.nan
                _dw = drift_term(fit_w['col_names'], required=False)
                if _dw is not None:
                    _k = fit_w['col_names'].index(_dw)
                    e_coef = float(fit_w['b'][_k])
                    e_se = float(fit_w['se'][_k])
                    e_p = float(fit_w['p'][_k])
                per_well.append({
                    'Control': ctrl_label,
                    'Zone': zone_label,
                    'Control_well': cw.upper(),
                    'Control_dist_coast_m': _coast_dists.get(cw, np.nan),
                    'Clearfell_step_m': float(fit_w['clearfell_step']),
                    'Clearfell_p': float(fit_w['clearfell_p']),
                    'Easting_coef': e_coef,
                    'Easting_se': e_se,
                    'Easting_p': e_p,
                    'R2': float(fit_w['r2']),
                    'N': int(fit_w['n']),
                })

            if not per_well:
                continue

            steps = np.array([r['Clearfell_step_m'] for r in per_well], dtype=float)
            easts = np.array([r['Easting_coef'] for r in per_well], dtype=float)
            for r in per_well:
                r.update({
                    'N_control_wells': len(per_well),
                    'Tier_mean_dist_coast_m': tier_stats['mean_m'],
                    'Tier_dist_span_m': tier_stats['span_m'],
                    'Tier_clearfell_step_m': float(tier_fit['clearfell_step']),
                    'Tier_easting_coef': tier_east,
                    'Spread_step_min_m': float(np.nanmin(steps)),
                    'Spread_step_max_m': float(np.nanmax(steps)),
                    'Spread_step_sd_m': (float(np.nanstd(steps, ddof=1))
                                         if len(steps) > 1 else np.nan),
                    'Spread_easting_min': (float(np.nanmin(easts))
                                           if np.isfinite(easts).any() else np.nan),
                    'Spread_easting_max': (float(np.nanmax(easts))
                                           if np.isfinite(easts).any() else np.nan),
                    'Spread_easting_sd': (float(np.nanstd(easts, ddof=1))
                                          if np.isfinite(easts).sum() > 1
                                          else np.nan),
                })
            spread_rows.extend(per_well)

            if len(steps) > 1:
                detail = (f"per-well steps {np.nanmin(steps) * 1000:+.0f} to "
                          f"{np.nanmax(steps) * 1000:+.0f} mm "
                          f"(n={len(per_well)}, "
                          f"SD={np.nanstd(steps, ddof=1) * 1000:.0f} mm)")
            else:
                detail = "single control well — no spread to report"
            print(f"   {ctrl_label:<10} × {zone_label:<7} "
                  f"tier step = {tier_fit['clearfell_step'] * 1000:+.0f} mm   "
                  f"{detail}")

    spread_df = pd.DataFrame(spread_rows)

    # ============================================================================
    # SENSITIVITY: scraping decay length
    # ============================================================================
    phase(4, "Scraping decay sensitivity (λ = 200 m, 500 m)")
    sensitivity_rows = []
    for lam in [200, 500]:
        for ctrl_label, ctrl_wells in CONTROLS.items():
            for zone_label, zone_wells in ZONES.items():
                df = build_ancova_frame(
                    wells, climate, zone_wells, ctrl_wells,
                    well_locations, lambda_m=lam, control_label=ctrl_label,
                    zone_label=zone_label)
                if df is None:
                    continue
                use_easting = df['has_drift'].iloc[0]
                fit = run_ancova(df, include_drift=use_easting)
                sensitivity_rows.append({
                    'Lambda_m': lam,
                    'Control': ctrl_label,
                    'Zone': zone_label,
                    'Clearfell_step_m': fit['clearfell_step'],
                    'Clearfell_p': fit['clearfell_p'],
                    'R2': fit['r2'],
                })

    sensitivity_df = pd.DataFrame(sensitivity_rows)
    if not sensitivity_df.empty:
        print("   Clearfell steps by λ:")
        for _, row in sensitivity_df.iterrows():
            print(f"     λ={row['Lambda_m']:.0f}  {row['Control']:<10} {row['Zone']:<8}  "
                  f"step = {row['Clearfell_step_m']*1000:+.0f} mm  p = {format_p(row['Clearfell_p'])}")

    # ============================================================================
    # EXPORT: COMPARISON TABLE
    # ============================================================================
    phase(5, "Exporting comparison table")
    comp_rows = []
    for (ctrl_label, zone_label), fit in results.items():
        easting_coef = np.nan
        easting_p = np.nan
        _d = drift_term(fit['col_names'], required=False)
        if _d is not None:
            idx = fit['col_names'].index(_d)
            easting_coef = fit['b'][idx]
            easting_p = fit['p'][idx]

        comp_rows.append({
            'Control': ctrl_label,
            'Zone': zone_label,
            'Clearfell_step_m': float(fit['clearfell_step']),
            'Clearfell_CI_lo_m': float(fit['clearfell_ci'][0]),
            'Clearfell_CI_hi_m': float(fit['clearfell_ci'][1]),
            'Clearfell_p': fit['clearfell_p'],
            'Clearfell_sig': p_to_sig(fit['clearfell_p']),
            'Scraping_step_m': float(fit['scraping_step']),
            'Scraping_p': fit['scraping_p'],
            'Easting_coef': easting_coef if not np.isnan(easting_coef) else '',
            'Easting_p': easting_p if not np.isnan(easting_p) else '',
            'R2': float(fit['r2']),
            'N': fit['n'],
            'Oct2023_step_m': float(fit['m3_scrape2_coef']) if not np.isnan(fit['m3_scrape2_coef']) else '',
            'Oct2023_p': fit['m3_scrape2_p'] if not np.isnan(fit['m3_scrape2_p']) else '',
            'dAIC_M3_M2': float(fit['daic']) if not np.isnan(fit['daic']) else '',
            # D-240: the autocorrelation-robust inference the tables now show.
            'Clearfell_se_hac_m': fit['clearfell_se_hac'],
            'Clearfell_CI_lo_hac_m': fit['clearfell_ci_hac'][0],
            'Clearfell_CI_hi_hac_m': fit['clearfell_ci_hac'][1],
            'Clearfell_p_hac': fit['clearfell_p_hac'],
            'Clearfell_sig_hac': p_to_sig(fit['clearfell_p_hac']),
            'Scraping_p_hac': fit['scraping_p_hac'],
        })

    comp_df = pd.DataFrame(comp_rows)

    # Net clearfell effect: step minus Climate background step (per zone)
    # The Climate control step represents background climate shift at the
    # felling date. Subtracting it isolates the clearfell-attributable component.
    for zone in comp_df['Zone'].unique():
        mask_zone = comp_df['Zone'] == zone
        climate_step = comp_df.loc[mask_zone & (comp_df['Control'] == 'Climate'),
                                   'Clearfell_step_m']
        if len(climate_step) == 1:
            bg = climate_step.iloc[0]
            comp_df.loc[mask_zone, 'Climate_background_m'] = float(bg)
            comp_df.loc[mask_zone, 'Net_clearfell_m'] = (
                comp_df.loc[mask_zone, 'Clearfell_step_m'] - bg)
        else:
            comp_df.loc[mask_zone, 'Climate_background_m'] = np.nan
            comp_df.loc[mask_zone, 'Net_clearfell_m'] = np.nan

    comp_df.to_csv(OUT_COMPARISON, index=False)
    saved(f"{OUT_COMPARISON.name} ({len(comp_df)} rows)")

    # ============================================================================
    # EXPORT: FULL COEFFICIENTS TABLE
    # ============================================================================
    coeff_rows = []
    for (ctrl_label, zone_label), fit in results.items():
        for i, cname in enumerate(fit['col_names']):
            coeff_rows.append({
                'Control': ctrl_label,
                'Zone': zone_label,
                'Coefficient': cname,
                'Value': float(fit['b'][i]),
                'SE': float(fit['se'][i]),
                'p': fit['p'][i],
                'Sig': p_to_sig(fit['p'][i]),
            })

    coeff_df = pd.DataFrame(coeff_rows)
    coeff_df.to_csv(OUT_FULL_COEFFS, index=False)
    saved(f"{OUT_FULL_COEFFS.name} ({len(coeff_df)} rows)")

    # ============================================================================
    # EXPORT: DRIFT-DESIGN EQUIVALENCE (D-111 made checkable)
    # ============================================================================
    # Two rows per contrast — the published coastal_free fit and the easting fit
    # already made above to assert D-111 — carrying each design's drift coefficient
    # in ITS OWN UNITS beside the step, p and AIC that must agree between them.
    #
    # The units differ and the table says so, because conflating them is not
    # hypothetical: Script 25 v1.20.0 fed the dimensionless s_coast into the
    # easting design's coef x dE x 12 x 1000 conversion and emitted an absorbed
    # drift of -309,628,313 mm/yr into report9 Table 8's source.
    #
    #   coastal_x_time   s_coast, DIMENSIONLESS. 1 = exactly the network-scale
    #                    field. Becomes mm/yr by multiplying the tier's coastal
    #                    differential (clearfell_common.coastal_differential_mm_yr).
    #   easting_x_time   m of head per m of easting per month. Becomes mm/yr by
    #                    coef x delta_E x 12 x 1000.
    #
    # clearfell_step_m, clearfell_p and aic are the D-111 equivalence itself: they
    # must match across the two rows to the tolerances asserted above, and a reader
    # can now verify that rather than take it on the decision's word.
    if easting_equivalence:
        equiv_rows = []
        for (ctrl_label, zone_label), fit_e in easting_equivalence.items():
            fit_c = results.get((ctrl_label, zone_label))
            if fit_c is None:
                continue
            for design, fit_x in (('coastal_free', fit_c), ('easting', fit_e)):
                dcol = drift_term(fit_x['col_names'], required=False)
                if dcol is None:
                    continue
                i = list(fit_x['col_names']).index(dcol)
                equiv_rows.append({
                    'Control': ctrl_label,
                    'Zone': zone_label,
                    'drift_design': design,
                    'drift_coefficient': dcol,
                    'drift_value': float(fit_x['b'][i]),
                    'drift_se': float(fit_x['se'][i]),
                    'drift_p': fit_x['p'][i],
                    'drift_units': ('dimensionless (s_coast)' if design == 'coastal_free'
                                    else 'm head / m easting / month'),
                    'clearfell_step_m': float(fit_x['clearfell_step']),
                    'clearfell_p': float(fit_x['clearfell_p']),
                    'aic': float(fit_x['aic']),
                })
        equiv_df = pd.DataFrame(equiv_rows)
        equiv_df.to_csv(OUT_DRIFT_EQUIV, index=False)
        saved(f"{OUT_DRIFT_EQUIV.name} ({len(equiv_df)} rows)")
    else:
        info(f"{OUT_DRIFT_EQUIV.name} not written: no easting equivalence fits "
             f"(BACI_DRIFT_DESIGN = {BACI_DRIFT_DESIGN!r}). The committed file is "
             f"left alone rather than emptied.")

    # ── Per-control-well spread (see the section that built it) ──────────────
    spread_df.to_csv(OUT_WELL_SPREAD, index=False)
    saved(f"{OUT_WELL_SPREAD.name} ({len(spread_df)} rows)")

    # ============================================================================
    # EXPORT: BACI TIMESERIES DATA
    # ============================================================================
    phase(6, "Exporting BACI time-series data")
    ts_frames = []
    for (ctrl_label, zone_label), df in ancova_frames.items():
        if (ctrl_label, zone_label) not in results:
            continue
        fit = results[(ctrl_label, zone_label)]
        # Climate-corrected BACI: remove CWB and interaction effects
        cwb_idx = fit['col_names'].index('cwb')
        cwb_fell_idx = fit['col_names'].index('cwb_x_fell')
        corrected = (df['baci_disp']
                     - fit['b'][cwb_idx] * df['cwb_c']
                     - fit['b'][cwb_fell_idx] * df['cwb_c'] * df['D_fell'])

        # Also remove the drift term if present. Under coastal_fixed1 there is no
        # fitted drift column because the term was subtracted from y before fitting,
        # so there is correctly nothing to remove here.
        _d = drift_term(fit['col_names'], required=False)
        if _d is not None:
            east_idx = fit['col_names'].index(_d)
            corrected = corrected - fit['b'][east_idx] * df[_d]

        ts_out = pd.DataFrame({
            'Date': df.index,
            'Control': ctrl_label,
            'Zone': zone_label,
            'BACI_raw': df['baci_disp'].values,
            'BACI_corrected': corrected.values,
            'CWB': df['cwb'].values,
        })
        ts_frames.append(ts_out)

    ts_df = pd.concat(ts_frames, ignore_index=True)
    ts_df.to_csv(OUT_TIMESERIES, index=False)
    saved(f"{OUT_TIMESERIES.name} ({len(ts_df)} rows)")

    # ============================================================================
    # FIGURES
    # ============================================================================
    phase(7, "Generating figures")
    CB_FOREST = '#4DAC26'


    def _vlines(ax):
        """Add intervention date lines."""
        ax.axvline(SCRAPING_DATE, color='#999999', ls='--', lw=0.8, zorder=1)
        ax.axvline(CLEARFELL_DATE, color='#333333', ls='-', lw=1.2, zorder=1)
        ax.axvline(SCRAPING_DATE_2, color='#999999', ls=':', lw=0.8, zorder=1)


    def _compute_corrected(df, fit):
        """Compute climate-corrected BACI displacement."""
        cwb_idx = fit['col_names'].index('cwb')
        cwb_fell_idx = fit['col_names'].index('cwb_x_fell')
        corrected = (df['baci_disp']
                     - fit['b'][cwb_idx] * df['cwb_c']
                     - fit['b'][cwb_fell_idx] * df['cwb_c'] * df['D_fell'])
        _d = drift_term(fit['col_names'], required=False)
        if _d is not None:
            east_idx = fit['col_names'].index(_d)
            corrected = corrected - fit['b'][east_idx] * df[_d]
        return corrected


    def _plot_era_means(ax, df, corrected_mm, color=None):
        """Draw era mean horizontal lines from the corrected series.

    Parameters
    ----------
    color : str or None
        Line colour matched to the series being plotted.
        Falls back to '#555555' if None.
    """
        line_color = color if color is not None else '#555555'
        for mask, x0, x1 in [
            (df.index < SCRAPING_DATE,
             df.index[0], SCRAPING_DATE),
            ((df.index >= SCRAPING_DATE) & (df.index < CLEARFELL_DATE),
             SCRAPING_DATE, CLEARFELL_DATE),
            (df.index >= CLEARFELL_DATE,
             CLEARFELL_DATE, df.index[-1]),
        ]:
            era_data = corrected_mm[mask]
            if len(era_data) > 0:
                ax.hlines(era_data.mean(), x0, x1,
                          colors=line_color, ls='--', lw=1.8, alpha=0.85,
                          zorder=3)


    # ── Primary figures: Forest control only (for report) ────────────────────────

    def plot_forest_timeseries(zone_label, out_path):
        """Single-panel Forest control BACI timeseries."""
        key = ('Forest', zone_label)
        if key not in ancova_frames or key not in results:
            skipped(f"Forest × {zone_label} not available")
            return

        df = ancova_frames[key]
        fit = results[key]

        fig, ax = plt.subplots(figsize=(14, 5), dpi=300)

        ax.plot(df.index, df['baci_disp'] * 1000, color=CB_FOREST, alpha=0.4,
                lw=0.8, label='Raw')

        corrected = _compute_corrected(df, fit)
        ax.plot(df.index, corrected * 1000, color=CB_FOREST, lw=1.5,
                label='Climate-corrected')

        _plot_era_means(ax, df, corrected * 1000, color=CB_FOREST)
        _vlines(ax)

        ax.set_ylabel('BACI displacement (mm)')
        fell_step = fit['clearfell_step'] * 1000
        ci_mm = (fit['clearfell_ci'][0] * 1000, fit['clearfell_ci'][1] * 1000)
        ax.set_title(
            f'Forest control — {zone_label} zone   |   '
            f'Clearfell = {fell_step:+.0f} mm  '
            f'[{ci_mm[0]:+.0f}, {ci_mm[1]:+.0f}]  '
            f'p = {format_p(fit["clearfell_p"])}  '
            f'R² = {fit["r2"]:.3f}',
            fontsize=12)
        ax.legend(loc='upper left', frameon=False, fontsize=9)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

        fig.tight_layout()
        render_figure(fig, out_path, facecolor='white')
        plt.close(fig)
        saved(f"{out_path.name}")


    plot_forest_timeseries('Impact', OUT_FIG_IMPACT)
    plot_forest_timeseries('Edge', OUT_FIG_EDGE)


    # ── Climate sensitivity scatter: Forest control, Impact + Edge ───────────────
    #
    # The trend lines are the ANCOVA-FITTED climate-response lines, NOT free
    # per-period polyfits.  A free polyfit per era diverges unconstrained and
    # visually implies a slope change that the (non-significant) linear
    # cwb_x_fell interaction does not support — i.e. it plots a different model
    # than the panel title's step.  The fitted lines below are drawn from the
    # headline ANCOVA: for each era, BACI displacement vs CWB holding the
    # scraping and easting covariates at their era-mean values, so the vertical
    # gap between the two lines IS the fitted clearfell step in the title.

    print("   Climate sensitivity (Forest control)...")

    fig, axes = plt.subplots(1, 2, figsize=(14, 5), dpi=300)
    fig.subplots_adjust(wspace=0.30)

    for j, zone_label in enumerate(ZONES.keys()):
        ax = axes[j]
        key = ('Forest', zone_label)
        if key not in ancova_frames:
            continue

        df = ancova_frames[key]
        fit = results[key]
        pre = df[df.index < CLEARFELL_DATE]
        post = df[df.index >= CLEARFELL_DATE]

        ax.scatter(pre['cwb'], pre['baci_disp'] * 1000,
                   color=CB_FOREST, alpha=0.4, s=20, label='Pre-felling (data)')
        ax.scatter(post['cwb'], post['baci_disp'] * 1000,
                   color=CB_FOREST, marker='x', s=30, label='Post-felling (data)')

        # ANCOVA-fitted climate-response lines.  The model is fitted on centred
        # CWB (cwb_c); convert back to raw CWB for the x-axis.  Other covariates
        # (scraping, easting) are held at their era-mean so the line is the pure
        # CWB response and the pre/post vertical offset is the fitted step.
        cn = fit['col_names']
        b = fit['b']
        cwb_mean = df['cwb'].mean()
        b_int  = b[cn.index('intercept')]
        b_cwb  = b[cn.index('cwb')]
        b_fell = b[cn.index('clearfell')]
        b_cxf  = b[cn.index('cwb_x_fell')]
        b_scr  = b[cn.index('scraping')]
        _d     = drift_term(cn, required=False)
        has_e  = _d is not None
        b_east = b[cn.index(_d)] if has_e else 0.0

        for subset, ls, lbl, d_fell in [
                (pre,  '--', 'Pre-felling (ANCOVA fit)',  0.0),
                (post, '-',  'Post-felling (ANCOVA fit)', 1.0)]:
            if len(subset) <= 5:
                continue
            x_raw = np.linspace(subset['cwb'].min(), subset['cwb'].max(), 50)
            x_c = x_raw - cwb_mean
            scr_mean = subset['D_scrape'].mean()
            east_mean = subset[_d].mean() if has_e else 0.0
            y_fit = (b_int
                     + b_cwb * x_c
                     + b_fell * d_fell
                     + b_cxf * x_c * d_fell
                     + b_scr * scr_mean
                     + b_east * east_mean) * 1000
            ax.plot(x_raw, y_fit, color='grey', ls=ls, lw=1.4, label=lbl)

        ax.set_xlabel('Cumulative water balance (mm)')
        ax.set_ylabel(f'{zone_label} BACI disp. (mm)')
        fell_step = fit['clearfell_step'] * 1000
        ax.set_title(f'{zone_label} zone   |   step = {fell_step:+.0f} mm  '
                     f'p = {format_p(fit["clearfell_p"])}', fontsize=11)
        if j == 0:
            ax.legend(loc='best', frameon=False, fontsize=8)

    fig.suptitle('Climate sensitivity: CWB vs BACI displacement — Forest control',
                 fontsize=13, y=1.02)
    render_figure(fig, OUT_FIG_SCATTER, facecolor='white')
    plt.close(fig)
    saved(f"{OUT_FIG_SCATTER.name}")


    # ── CUSUM: Forest control, Impact + Edge ─────────────────────────────────────

    print("   CUSUM (Forest control)...")

    for zone_label, out_path in [('Impact', OUT_FIG_CUSUM_IMP),
                                  ('Edge', OUT_FIG_CUSUM_EDGE)]:
        key = ('Forest', zone_label)
        if key not in ancova_frames or key not in results:
            skipped(f"Forest × {zone_label} not available for CUSUM")
            continue

        df = ancova_frames[key]
        fit = results[key]
        corrected = _compute_corrected(df, fit)

        # CUSUM: demeaned on pre-felling baseline
        pre_fell_mean = corrected[corrected.index < CLEARFELL_DATE].mean()
        detrended = corrected - pre_fell_mean
        cusum = detrended.cumsum() * 1000  # mm

        fig, axes = plt.subplots(2, 1, figsize=(14, 8), dpi=300,
                                 gridspec_kw={'height_ratios': [2, 1]})
        fig.subplots_adjust(hspace=0.25)

        # Top: climate-corrected timeseries
        ax = axes[0]
        ax.plot(df.index, df['baci_disp'] * 1000, color=CB_FOREST, alpha=0.4,
                lw=0.8, label='Raw')
        ax.plot(corrected.index, corrected * 1000, color=CB_FOREST, lw=1.5,
                label='Climate-corrected')
        _plot_era_means(ax, df, corrected * 1000, color=CB_FOREST)
        _vlines(ax)
        ax.set_ylabel('BACI displacement (mm)')
        fell_step = fit['clearfell_step'] * 1000
        ci_mm = (fit['clearfell_ci'][0] * 1000, fit['clearfell_ci'][1] * 1000)
        ax.set_title(
            f'Forest control — {zone_label} zone   |   '
            f'Clearfell = {fell_step:+.0f} mm  '
            f'[{ci_mm[0]:+.0f}, {ci_mm[1]:+.0f}]  '
            f'p = {format_p(fit["clearfell_p"])}',
            fontsize=11)
        ax.legend(loc='upper left', frameon=False, fontsize=9)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

        # Bottom: CUSUM
        ax = axes[1]
        ax.fill_between(cusum.index, 0, cusum.values, color=CB_FOREST, alpha=0.3)
        ax.plot(cusum.index, cusum.values, color=CB_FOREST, lw=1.5)
        ax.axhline(0, color='grey', lw=0.5)
        _vlines(ax)

        cusum_at_fell = cusum.loc[cusum.index >= CLEARFELL_DATE]
        if len(cusum_at_fell) > 0:
            ax.annotate(f'At clearfell: {cusum_at_fell.iloc[0]:.0f} mm',
                        xy=(CLEARFELL_DATE, cusum_at_fell.iloc[0]),
                        fontsize=9, ha='left', va='bottom',
                        xytext=(10, 5), textcoords='offset points')
        cusum_final = cusum.iloc[-1]
        ax.annotate(f'Final: {cusum_final:.0f} mm',
                    xy=(cusum.index[-1], cusum_final),
                    fontsize=9, ha='right', va='bottom',
                    xytext=(-10, 5), textcoords='offset points')

        ax.set_ylabel('CUSUM (mm)')
        ax.set_title('Climate-corrected CUSUM (demeaned on pre-felling baseline)',
                     fontsize=11)
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

        fig.suptitle(f'CUSUM — {zone_label} zone vs Forest Control',
                     fontsize=13, y=0.98)
        render_figure(fig, out_path, facecolor='white')
        plt.close(fig)
        saved(f"{out_path.name}")


    # ── Supplementary figures: three-panel (all controls) ────────────────────────

    print("   Supplementary three-panel figures...")


    def plot_baci_timeseries_3panel(zone_label, out_path):
        """Plot 3-panel BACI timeseries for one zone, all three controls."""
        fig, axes = plt.subplots(3, 1, figsize=(14, 12), dpi=300)
        fig.subplots_adjust(hspace=0.30)

        for i, (ctrl_label, colour) in enumerate(CONTROL_COLOURS.items()):
            key = (ctrl_label, zone_label)
            ax = axes[i]

            if key not in ancova_frames or key not in results:
                ax.text(0.5, 0.5, f'No data for {ctrl_label} × {zone_label}',
                        ha='center', va='center', transform=ax.transAxes)
                continue

            df = ancova_frames[key]
            fit = results[key]

            ax.plot(df.index, df['baci_disp'] * 1000, color=colour, alpha=0.4,
                    lw=0.8, label='Raw')

            corrected = _compute_corrected(df, fit)
            ax.plot(df.index, corrected * 1000, color=colour, lw=1.5,
                    label='Climate-corrected')

            _plot_era_means(ax, df, corrected * 1000, color=colour)
            _vlines(ax)
            ax.set_ylabel('BACI displacement (mm)')
            fell_step = fit['clearfell_step'] * 1000
            ci_mm = (fit['clearfell_ci'][0] * 1000, fit['clearfell_ci'][1] * 1000)
            ax.set_title(
                f'{ctrl_label} control — {zone_label} zone   |   '
                f'Clearfell = {fell_step:+.0f} mm  '
                f'[{ci_mm[0]:+.0f}, {ci_mm[1]:+.0f}]  '
                f'p = {format_p(fit["clearfell_p"])}  '
                f'R² = {fit["r2"]:.3f}',
                fontsize=11)
            ax.legend(loc='upper left', frameon=False, fontsize=9)
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))

        fig.suptitle(
            f'ANCOVA-BACI: {zone_label} zone — three counterfactuals\n'
            f'Distance-weighted scraping (λ = {SCRAPING_DECAY_LAMBDA:.0f} m)',
            fontsize=13, y=0.98)
        render_figure(fig, out_path, facecolor='white', full_page=True)
        plt.close(fig)
        saved(f"{out_path.name}")


    plot_baci_timeseries_3panel('Impact', OUT_FIG_IMPACT_3P)
    plot_baci_timeseries_3panel('Edge', OUT_FIG_EDGE_3P)

    # Supplementary scatter (all controls)
    fig, axes = plt.subplots(2, 3, figsize=(16, 10), dpi=300)
    fig.subplots_adjust(hspace=0.35, wspace=0.30)
    for j, zone_label in enumerate(ZONES.keys()):
        for i, (ctrl_label, colour) in enumerate(CONTROL_COLOURS.items()):
            ax = axes[j, i]
            key = (ctrl_label, zone_label)
            if key not in ancova_frames:
                ax.text(0.5, 0.5, 'No data', ha='center', va='center',
                        transform=ax.transAxes)
                continue
            df = ancova_frames[key]
            fit = results[key]
            pre = df[df.index < CLEARFELL_DATE]
            post = df[df.index >= CLEARFELL_DATE]
            ax.scatter(pre['cwb'], pre['baci_disp'] * 1000,
                       color=colour, alpha=0.4, s=20, label='Pre-felling')
            ax.scatter(post['cwb'], post['baci_disp'] * 1000,
                       color=colour, marker='x', s=30, label='Post-felling')
            for subset, ls in [(pre, '--'), (post, '-')]:
                if len(subset) > 5:
                    slope, intercept = np.polyfit(subset['cwb'],
                                                 subset['baci_disp'] * 1000, 1)
                    x_line = np.linspace(subset['cwb'].min(),
                                         subset['cwb'].max(), 50)
                    ax.plot(x_line, slope * x_line + intercept, color='grey',
                            ls=ls, lw=1)
            ax.set_xlabel('Cumulative water balance (mm)')
            ax.set_ylabel(f'{zone_label} BACI disp. (mm)')
            ax.set_title(f'{ctrl_label} control', fontsize=11)
            if j == 0 and i == 0:
                ax.legend(loc='best', frameon=False, fontsize=8)
    fig.suptitle('Climate sensitivity: CWB vs BACI displacement',
                 fontsize=13, y=0.98)
    render_figure(fig, OUT_FIG_SCATTER_3P, facecolor='white')
    plt.close(fig)
    saved(f"{OUT_FIG_SCATTER_3P.name}")

    # ============================================================================
    # CANOPY-CONFOUND SENSITIVITY (W96 / D-141) -- ADDITIVE, HEADLINE UNTOUCHED
    # ============================================================================
    # Martin's point (W96): the maturing 1998 replant at and around the BACI forest
    # controls and the Edge wells muddies the clearfell BACI. These outputs bound
    # the control-side confound and show the +113 mm step decaying as the developing
    # canopy matures. The headline estimator (10a_01..10a_10) is NOT touched.
    phase(8, "Canopy-confound sensitivity (W96 / D-141)")

    # -- forest-drawdown reach lambda, live from Script 20 (documented fallback) --
    def _load_drawdown_lambda():
        try:
            _d = pd.read_csv(OUT_20_REPORT_NUMBERS)
            _row = _d[_d['Parameter'] == 'drawdown_lambda']
            if not _row.empty:
                return float(_row['Value'].iloc[0])
        except (FileNotFoundError, KeyError, ValueError):
            pass
        from utils.pipeline_params import default_value
        lam = float(default_value('drawdown_lambda_m'))
        warn(f"20_report_numbers.csv not read -- exposure uses fallback "
             f"lambda = {lam:.1f} m (run Script 20 for the live value).")
        return lam

    lam_reach = _load_drawdown_lambda()

    # -- per-well replant proximity from 01_locations (Script 01 v1.15.0) ---------
    rp = {}
    if INT_LOCATIONS.exists():
        _loc = pd.read_csv(INT_LOCATIONS)
        _need = {'Match_ID', 'in_1998_replant', 'dist_1998_replant_m',
                 'dist_broadleaf_restock_m'}
        if _need.issubset(_loc.columns):
            for _, _r in _loc.iterrows():
                _w = str(_r['Match_ID']).lower().replace(' ', '')
                _ia = _r['in_1998_replant']
                _ia = '' if (pd.isna(_ia) or str(_ia) == 'nan') else str(_ia)
                rp[_w] = {
                    'in_1998_replant': _ia,
                    'dist_1998_replant_m': (float(_r['dist_1998_replant_m'])
                        if pd.notna(_r['dist_1998_replant_m']) else np.nan),
                    'dist_broadleaf_restock_m': (float(_r['dist_broadleaf_restock_m'])
                        if pd.notna(_r['dist_broadleaf_restock_m']) else np.nan),
                }
        else:
            warn("01_locations.csv lacks the replant columns -- run Script 01 "
                 "v1.15.0 first; canopy-confound proximity fields left blank.")
    else:
        warn("01_locations.csv not found; canopy-confound proximity fields blank.")

    def _rp(w, key, default=np.nan):
        return rp.get(w, {}).get(key, default)

    # -- exposure index: sum_b exp(-d_block / lambda) over the three 1998 blocks --
    _felling_rings = []
    for _fp in (DATA_FELLING_1998_1, DATA_FELLING_1998_2, DATA_FELLING_1998_3):
        if _fp.exists():
            _gj = json.loads(_fp.read_text())
            _felling_rings.append(
                np.asarray(_gj['features'][0]['geometry']['coordinates'][0],
                           dtype=float))
        else:
            _felling_rings.append(None)
            warn(f"{_fp.name} not found; exposure index omits that block.")

    def _pt_in_ring(E, N, ring):
        x1, y1 = ring[:-1, 0], ring[:-1, 1]
        x2, y2 = ring[1:, 0], ring[1:, 1]
        inside = False
        for ax, ay, bx, by in zip(x1, y1, x2, y2):
            if ay == by:
                continue
            if ((ay > N) != (by > N)) and (E < (bx - ax) * (N - ay) / (by - ay) + ax):
                inside = not inside
        return inside

    def _pt_ring_dist(E, N, ring):
        seg_a = ring[:-1]
        seg_b = ring[1:]
        seg_ab = seg_b - seg_a
        seg_ab2 = (seg_ab ** 2).sum(axis=1)
        pt = np.array([E, N], dtype=float)
        ap = pt - seg_a
        t = np.clip((ap * seg_ab).sum(axis=1)
                    / np.where(seg_ab2 == 0.0, 1.0, seg_ab2), 0.0, 1.0)
        proj = seg_a + t[:, None] * seg_ab
        return float(np.sqrt(((pt - proj) ** 2).sum(axis=1)).min())

    def _exposure(E, N):
        tot = 0.0
        for ring in _felling_rings:
            if ring is None:
                continue
            d = 0.0 if _pt_in_ring(E, N, ring) else _pt_ring_dist(E, N, ring)
            tot += float(np.exp(-d / lam_reach))
        return tot

    # tier membership for the proximity table
    _tier_of = {}
    for _wl, _tl in ((IMPACT_WELLS, 'Impact'), (EDGE_WELLS, 'Edge'),
                     (FOREST_CONTROL_WELLS, 'Forest'),
                     (COASTAL_CONTROL_WELLS, 'Coastal'),
                     (CLIMATE_CONTROL_WELLS, 'Climate'),
                     (FAR_FIELD_CONTROL_WELLS, 'FarField')):
        for _w in _wl:
            _tier_of.setdefault(_w, _tl)

    # ---- 10a_11: per-well replant proximity + exposure -------------------------
    prox_rows = []
    for _w, _tier in _tier_of.items():
        _loc = well_locations.get(_w)
        _E = float(_loc['easting']) if _loc else np.nan
        _N = float(_loc['northing']) if _loc else np.nan
        _expo = _exposure(_E, _N) if (_loc and any(r is not None for r in _felling_rings)) else np.nan
        prox_rows.append({
            'well': _w,
            'tier': _tier,
            'E': _E,
            'N': _N,
            'in_1998_replant': _rp(_w, 'in_1998_replant', ''),
            'dist_1998_replant_m': _rp(_w, 'dist_1998_replant_m'),
            'dist_broadleaf_restock_m': _rp(_w, 'dist_broadleaf_restock_m'),
            'exposure': _expo,
        })
    prox_df = pd.DataFrame(prox_rows)
    prox_df.to_csv(OUT_10A_REPLANT_PROXIMITY, index=False)
    saved(f"{OUT_10A_REPLANT_PROXIMITY.name} ({len(prox_df)} rows)")

    # in-block / clean-outside control sets, derived from the proximity columns --
    in_block_ctrls = [w for w in FOREST_CONTROL_WELLS
                      if str(_rp(w, 'in_1998_replant', '')) not in ('', 'nan')]
    outside_ctrls = [w for w in FOREST_CONTROL_WELLS
                     if (_rp(w, 'dist_1998_replant_m') > 0)
                     and (_rp(w, 'dist_broadleaf_restock_m') > 0)]
    info(f"forest controls in a 1998 block: "
         f"{', '.join(w.upper() for w in in_block_ctrls) or 'none'}; "
         f"clean-outside: {', '.join(w.upper() for w in outside_ctrls) or 'none'}")

    # ---- 10a_12: control-subset sensitivity + HEADLINE GUARD -------------------
    def _forest_subset_step(ctrl_wells, variant):
        """Clearfell step for the Impact zone under a Forest-control subset.

        variant: 'free_trend' (the published coastal_free design), 'fixed_s1'
        (coastal drift pinned to the Script 25 field, subtracted as an offset --
        the 10a_10 mechanism) or 'no_trend' (no drift term).
        """
        if not ctrl_wells:
            return None
        dfx = build_ancova_frame(
            wells, climate, IMPACT_WELLS, ctrl_wells, well_locations,
            lambda_m=SCRAPING_DECAY_LAMBDA, control_label='Forest',
            zone_label='Impact')
        if dfx is None or len(dfx) < 20:
            return None
        if variant == 'fixed_s1':
            d_delta = coastal_differential_mm_yr('Forest', 'Impact')
            off = (d_delta / 12.0 / 1000.0) * dfx['months_since'].values
            cols = ['cwb_c', 'D_scrape', 'D_fell', 'cwb_x_fell']
            X = np.column_stack([np.ones(len(dfx))] + [dfx[c].values for c in cols])
            f1 = ols_fit(dfx['baci_disp'].values - off, X)
            j = 3   # clearfell, with the intercept prepended
            return dict(step_m=float(f1['b'][j]), se_m=float(f1['se'][j]),
                        p=float(f1['p'][j]), n=len(ctrl_wells))
        fit = run_ancova(dfx, include_drift=(variant == 'free_trend'))
        ci = fit['col_names'].index('clearfell')
        return dict(step_m=float(fit['clearfell_step']), se_m=float(fit['se'][ci]),
                    p=float(fit['clearfell_p']), n=len(ctrl_wells))

    forest_subsets = {
        'all5': list(FOREST_CONTROL_WELLS),
        'drop_in_block': [w for w in FOREST_CONTROL_WELLS if w not in in_block_ctrls],
        'drop_CEH32': [w for w in FOREST_CONTROL_WELLS if w != 'ceh32'],
        'outside_only': list(outside_ctrls),
        'drop_NW10': [w for w in FOREST_CONTROL_WELLS if w != 'nw10'],
        'in_block_only': list(in_block_ctrls),
    }
    subset_rows = []
    subset_lookup = {}
    for _sub_name, _sub_wells in forest_subsets.items():
        for _variant in ('free_trend', 'fixed_s1', 'no_trend'):
            _res = _forest_subset_step(_sub_wells, _variant)
            if _res is None:
                continue
            subset_lookup[(_sub_name, _variant)] = _res
            subset_rows.append({
                'subset': _sub_name,
                'drift_variant': _variant,
                'n_controls': _res['n'],
                'controls_used': ';'.join(_sub_wells),
                'step_mm': _res['step_m'] * 1000.0,
                'se_mm': _res['se_m'] * 1000.0,
                'p': _res['p'],
            })
    subset_df = pd.DataFrame(subset_rows)
    subset_df.to_csv(OUT_10A_CONTROL_SUBSET, index=False)
    saved(f"{OUT_10A_CONTROL_SUBSET.name} ({len(subset_df)} rows)")

    # GUARD: the all5/free_trend Forest/Impact step is the headline, recomputed.
    # It MUST reproduce the committed 10a_01 value (~+113.1 mm) to machine
    # precision -- these outputs are additive and may not move the headline.
    _all5 = subset_lookup.get(('all5', 'free_trend'))
    _headline = float(results[('Forest', 'Impact')]['clearfell_step'])
    if _all5 is None or not np.isclose(_all5['step_m'], _headline, rtol=0, atol=1e-9):
        raise AssertionError(
            "10a_12 GUARD FAILED: the all5/free_trend Forest/Impact clearfell step "
            f"({'None' if _all5 is None else format(_all5['step_m'] * 1000, '+.4f') + ' mm'}) "
            "does not reproduce the committed 10a_01 headline "
            f"({_headline * 1000:+.4f} mm; ~+113.1 mm expected) to 1e-9 m. The "
            "canopy-confound outputs are ADDITIVE and must not move the headline -- "
            "STOP and reconcile rather than rebaselining.")
    info(f"10a_12 guard OK: all5/free_trend step {_all5['step_m'] * 1000:+.1f} mm "
         "reproduces the 10a_01 headline to 1e-9 m.")

    # ---- 10a_16: a 2014-15 step at the controls (1.28.0; Martin 2026-11-26) ------
    # The coastal controls CEH17/CEH19 (in the Combined tier) and other wells dropped in winter 2014-15, inside the
    # clearfell BEFORE period; the drift term is a straight line and cannot take a step. Each tier x zone is refitted
    # with one extra regressor 1[t >= t*], t* the best-AIC month in CTRL_STEP_2014_SEARCH, everything else as published.
    # SENSITIVITY, not the headline: results[] is not touched, and the guard below proves it.
    CTRL_STEP_2014_SEARCH = ('2014-06-01', '2015-06-01')
    rows16 = []
    for (_cl, _zl), _df0 in ancova_frames.items():
        _base = results[(_cl, _zl)]
        _best = None
        for _t in pd.date_range(*CTRL_STEP_2014_SEARCH, freq='MS'):
            _dfx = _df0.copy()
            _dfx['ctrl_step_2014'] = (_dfx.index >= _t).astype(float)
            _f = run_ancova(_dfx, include_drift=bool(_df0['has_drift'].iloc[0]), extra_cols=['ctrl_step_2014'])
            if _best is None or _f['aic'] < _best[1]['aic']:
                _best = (_t, _f)
        _t, _f = _best
        _j = _f['col_names'].index('ctrl_step_2014')
        rows16.append({
            'control': _cl, 'zone': _zl, 'n': int(_f['n']),
            'published_step_mm': float(_base['clearfell_step']) * 1000.0,
            'published_se_hac_mm': float(_base['clearfell_se_hac']) * 1000.0,
            'step_2014_date': f"{_t:%Y-%m}",
            'step_2014_mm': float(_f['b'][_j]) * 1000.0, 'step_2014_se_mm': float(_f['se'][_j]) * 1000.0,
            'dAIC_with_step': float(_f['aic'] - _base['aic']),
            'with_step_clearfell_mm': float(_f['clearfell_step']) * 1000.0,
            'with_step_se_hac_mm': float(_f['clearfell_se_hac']) * 1000.0,
            'with_step_p_hac': float(_f['clearfell_p_hac']),
            'change_mm': (float(_f['clearfell_step']) - float(_base['clearfell_step'])) * 1000.0,
        })
    ctrl_step_df = pd.DataFrame(rows16)
    ctrl_step_df.to_csv(OUT_10A_CTRL_STEP_2014, index=False)
    saved(f"{OUT_10A_CTRL_STEP_2014.name} ({len(ctrl_step_df)} rows)")
    _pub = pd.Series({(r['control'], r['zone']): r['published_step_mm'] for r in rows16})
    for (_cl, _zl), _v in _pub.items():
        if not np.isclose(_v, float(results[(_cl, _zl)]['clearfell_step']) * 1000.0, rtol=0, atol=1e-9):
            raise AssertionError(f"10a_16 GUARD FAILED: {_cl}/{_zl} published step moved")
    for r in rows16:
        info(f"10a_16 {r['control']}/{r['zone']}: clearfell {r['published_step_mm']:+.1f} -> "
             f"{r['with_step_clearfell_mm']:+.1f} mm with a control step {r['step_2014_mm']:+.1f} mm at "
             f"{r['step_2014_date']} (dAIC {r['dAIC_with_step']:+.1f})")

    # ---- 10a_13: era split x drift-treatment robustness -----------------------
    # W96/D-141 gate: is the early->late decay of the Forest-control step a real
    # relaxation, or an artefact of pinning the coastal drift to one whole-record
    # value while retreat may have accelerated post-split? Each contrast is
    # refitted under four drift treatments and the early/late steps compared; if
    # the decay survives all four it is not a drift artefact.
    #   fixed_s25    - drift pinned to the Script 25 field (the D-111 convention)
    #   none         - no drift term
    #   free_global  - one free linear drift slope over the whole record
    #   free_per_era - a free linear drift slope in EACH era (the direct test of
    #                  an accelerating-retreat confound); months_since is centred
    #                  within each era so the era dummies stay era-mean levels.
    _split = pd.Timestamp(CLEARFELL_ERA_SPLIT)
    _cd_fi = coastal_differential_mm_yr('Forest', 'Impact')
    _cd_fe = coastal_differential_mm_yr('Forest', 'Edge')

    def _outside_lbl():
        return '(' + '+'.join(w.upper() for w in outside_ctrls) + ')'

    era_contrasts = [
        ('WMC3-Forest5', IMPACT_WELLS, list(FOREST_CONTROL_WELLS), _cd_fi),
        ('Edge-Forest5', EDGE_WELLS, list(FOREST_CONTROL_WELLS), _cd_fe),
        ('WMC3-Edge', IMPACT_WELLS, EDGE_WELLS, _cd_fi - _cd_fe),
    ]
    if in_block_ctrls and outside_ctrls:
        era_contrasts.append(
            ('(' + '+'.join(w.upper() for w in in_block_ctrls) + ')-' + _outside_lbl(),
             list(in_block_ctrls), list(outside_ctrls), 0.0))
    if outside_ctrls:
        era_contrasts.append(
            ('NW10-' + _outside_lbl(), ['nw10'], list(outside_ctrls), 0.0))

    _DRIFT_MODES = ('fixed_s25', 'none', 'free_global', 'free_per_era')
    _early_end = _split - pd.DateOffset(months=1)
    era_rows = []
    era_lookup = {}
    era_extra = {}    # 1.34.0: robust p and the free slope, per contrast and drift mode
    year_steps = {}   # 1.34.0: year-by-year steps against before felling, no drift
    clim_rows = []    # 1.35.0: era steps under other climate terms (10a_19)
    for _c_name, _tgt, _ctl, _diff_mm_yr in era_contrasts:
        dfe = build_ancova_frame(
            wells, climate, _tgt, _ctl, well_locations,
            lambda_m=SCRAPING_DECAY_LAMBDA, control_label=None, zone_label='Impact')
        if dfe is None or len(dfe) < 20:
            skipped(f"era split {_c_name}: insufficient data")
            continue
        _ms = dfe['months_since'].values.astype(float)
        _base = np.column_stack([
            np.ones(len(dfe)), dfe['cwb_c'].values, dfe['D_scrape'].values])
        _d_early = ((dfe.index >= CLEARFELL_DATE) & (dfe.index < _split)).astype(float)
        _d_late = (dfe.index >= _split).astype(float)
        _fell = dfe['cwb_x_fell'].values
        _off_s25 = (_diff_mm_yr / 12.0 / 1000.0) * _ms
        _e_mask = _d_early.astype(bool)
        _l_mask = _d_late.astype(bool)
        _lbl_early = f"{CLEARFELL_DATE.strftime('%Y-%m')}..{_early_end.strftime('%Y-%m')}"
        _lbl_late = f"{_split.strftime('%Y-%m')}..{dfe.index.max().strftime('%Y-%m')}"
        for _mode in _DRIFT_MODES:
            if _mode == 'fixed_s25':
                _y = dfe['baci_disp'].values - _off_s25
                X = np.column_stack([_base, _d_early, _d_late, _fell])
            elif _mode == 'none':
                _y = dfe['baci_disp'].values
                X = np.column_stack([_base, _d_early, _d_late, _fell])
            elif _mode == 'free_global':
                _y = dfe['baci_disp'].values
                X = np.column_stack([_base, _d_early, _d_late, _fell, _ms])
            else:  # free_per_era: era-centred free drift slopes
                _y = dfe['baci_disp'].values
                _me = _ms[_e_mask].mean() if _e_mask.any() else 0.0
                _ml = _ms[_l_mask].mean() if _l_mask.any() else 0.0
                _sl_e = (_ms - _me) * _d_early
                _sl_l = (_ms - _ml) * _d_late
                X = np.column_stack([_base, _d_early, _d_late, _fell, _sl_e, _sl_l])
            fe = ols_fit(_y, X)
            if not np.all(np.isfinite(fe['se'][:5])):
                warn(f"era split {_c_name}/{_mode}: singular design, SE not finite")
            # 1.34.0 (card report-fading-qualified-draft): Newey-West p beside the OLS p, as the
            # headline ANCOVA reports (D-240); the residuals are strongly autocorrelated.
            if not dfe.index.is_monotonic_increasing:
                raise ValueError("era-split frame is not in time order; Newey-West lags would be meaningless")
            _fh = sm.OLS(_y, X).fit(cov_type='HAC', cov_kwds={'maxlags': BACI_HAC_MAXLAGS_MONTHS})
            era_extra.setdefault(_c_name, {})[_mode] = {
                'p_hac_early': float(_fh.pvalues[3]), 'p_hac_late': float(_fh.pvalues[4]),
                'slope_mm_yr': (float(fe['b'][6]) * 12000.0 if _mode == 'free_global' else float('nan'))}
            for _era_lbl, _j, _ndum in ((_lbl_early, 3, _d_early),
                                        (_lbl_late, 4, _d_late)):
                era_rows.append({
                    'contrast': _c_name,
                    'drift_mode': _mode,
                    'era': _era_lbl,
                    'step_mm': float(fe['b'][_j]) * 1000.0,
                    'se_mm': float(fe['se'][_j]) * 1000.0,
                    'p': float(fe['p'][_j]),
                    'p_hac': float(_fh.pvalues[_j]),
                    'n_months': int(_ndum.sum()),
                })
            if _mode == 'fixed_s25':
                era_lookup[_c_name] = {
                    'early': float(fe['b'][3]) * 1000.0,
                    'late': float(fe['b'][4]) * 1000.0,
                    'p_early': float(fe['p'][3]),
                    'p_late': float(fe['p'][4]),
                    'lbl_early': _lbl_early, 'lbl_late': _lbl_late,
                }
        # 1.34.0: the steps year by year, against before felling, no drift term (the late era is not one
        # level). December of the felling year is counted with the following year.
        if _c_name in ('WMC3-Forest5', 'Edge-Forest5'):
            _post = dfe.index >= CLEARFELL_DATE
            _yr = np.where(dfe.index.year == CLEARFELL_DATE.year, CLEARFELL_DATE.year + 1, dfe.index.year)
            _years = sorted(set(_yr[_post]))
            _yd = np.column_stack([(_post & (_yr == _y0)).astype(float) for _y0 in _years])
            _Xy = np.column_stack([_base, _fell, _yd])
            _fy = ols_fit(dfe['baci_disp'].values, _Xy)
            _fyh = sm.OLS(dfe['baci_disp'].values, _Xy).fit(cov_type='HAC', cov_kwds={'maxlags': BACI_HAC_MAXLAGS_MONTHS})
            year_steps[_c_name] = [
                {'year': int(_y0), 'step_mm': float(_fy['b'][4 + _i]) * 1000.0,
                 'p_hac': float(_fyh.pvalues[4 + _i]), 'n_months': int(_yd[:, _i].sum())}
                for _i, _y0 in enumerate(_years)]
        # 1.35.0 (2026-12-16; Martin chose option 1 on card sep-climate-2026-12-16): the era steps under
        # other climate terms. The cumulative water balance has no decay, so the two sides can differ only
        # in the size of one slow response. Here the climate enters instead as exponentially weighted means
        # of monthly P-PET with half-lives of 3-24 months, alone and together, and -- separately -- each side
        # gets its own pre-felling climate model, run forward, and the gap between their residuals is the
        # step. No drift term (as the 'none' mode above). Writes 10a_19_climate_timescale.csv.
        if _c_name in ('WMC3-Forest5', 'Edge-Forest5'):
            from utils.clearfell_common import compute_control_centroid
            _wb = (pd.to_numeric(climate['P_m'], errors='coerce')
                   - pd.to_numeric(climate['PET'], errors='coerce')).dropna()
            _wb = _wb - _wb.mean()
            _pre = dfe.index < CLEARFELL_DATE
            _ew = {}
            for _h in CLIMATE_EWMA_HALFLIVES_MONTHS:
                _s = _wb.ewm(halflife=_h, adjust=False).mean().reindex(dfe.index)
                _ew[_h] = (_s - _s[_pre].mean()).values
            _specs = [('cumulative_cwb_with_interaction', 'cumulative CWB + CWB x felling (the none mode)',
                       [dfe['cwb_c'].values, _fell])]
            _specs.append(('cumulative_cwb', 'cumulative CWB', [dfe['cwb_c'].values]))
            for _hs in CLIMATE_EWMA_SPECS:
                _specs.append(('ewma_' + '_'.join(str(_h) for _h in _hs),
                               'P-PET weighted means, half-lives ' + ', '.join(str(_h) for _h in _hs) + ' months',
                               [_ew[_h] for _h in _hs]))
            _specs.append(('cumulative_cwb_ewma_12', 'cumulative CWB + 12-month weighted mean',
                           [dfe['cwb_c'].values, _ew[12]]))
            _yb = dfe['baci_disp'].values
            for _sk, _sd, _terms in _specs:
                _Xc = np.column_stack([np.ones(len(dfe))] + _terms + [dfe['D_scrape'].values, _d_early, _d_late])
                _j = 1 + len(_terms) + 1
                _fc = sm.OLS(_yb, _Xc).fit(cov_type='HAC', cov_kwds={'maxlags': BACI_HAC_MAXLAGS_MONTHS})
                for _per, _jj, _nd in (('early', _j, _d_early), ('late', _j + 1, _d_late)):
                    clim_rows.append({'contrast': _c_name, 'spec': _sk, 'climate_terms': _sd, 'period': _per,
                                      'step_mm': float(_fc.params[_jj]) * 1000.0,
                                      'p_hac': float(_fc.pvalues[_jj]), 'aic': float(_fc.aic),
                                      'n_months': int(_nd.sum())})
                # one step over the whole period since felling (the published no-drift step is the first spec),
                # on every month and on October-March only (a seasonal subset takes one year of its own months
                # as its Newey-West window)
                _dpost = (dfe.index >= CLEARFELL_DATE).astype(float)
                _Xp = np.column_stack([np.ones(len(dfe))] + _terms + [dfe['D_scrape'].values, _dpost])
                _wm = np.isin(dfe.index.month, WINTER_RECHARGE_MONTHS)
                for _per, _msk, _lg in (('post', np.ones(len(dfe), bool), BACI_HAC_MAXLAGS_MONTHS),
                                        ('post_winter', _wm, len(WINTER_RECHARGE_MONTHS))):
                    _fp = sm.OLS(_yb[_msk], _Xp[_msk]).fit(cov_type='HAC', cov_kwds={'maxlags': _lg})
                    clim_rows.append({'contrast': _c_name, 'spec': _sk, 'climate_terms': _sd, 'period': _per,
                                      'step_mm': float(_fp.params[-1]) * 1000.0,
                                      'p_hac': float(_fp.pvalues[-1]), 'aic': float(_fp.aic),
                                      'n_months': int((_dpost.astype(bool) & _msk).sum())})
            # separate climate model for each side, fitted before felling and run forward
            _tc = compute_control_centroid(wells, _tgt).reindex(dfe.index)
            _cc = compute_control_centroid(wells, _ctl).reindex(dfe.index)
            _Xs = np.column_stack([np.ones(len(dfe))] + [_ew[_h] for _h in CLIMATE_EWMA_HALFLIVES_MONTHS]
                                  + [dfe['D_scrape'].values])
            _res = {}
            for _side, _ser in (('target', _tc), ('control', _cc)):
                _v = _ser.values.astype(float)
                _ok = _pre & np.isfinite(_v)
                _fs = sm.OLS(_v[_ok], _Xs[_ok]).fit()
                _pred = _Xs @ _fs.params
                _res[_side] = _v - _pred
                clim_rows.append({'contrast': _c_name, 'spec': 'separate_pre_felling_models',
                                  'climate_terms': f'{_side} side: sd of the climate-driven level before felling',
                                  'period': f'swing_sd_{_side}', 'step_mm': float(np.std(_pred[_ok])) * 1000.0,
                                  'p_hac': float('nan'), 'aic': float('nan'), 'n_months': int(_ok.sum())})
            _gap = _res['target'] - _res['control']
            _okg = np.isfinite(_gap)
            _Xg = np.column_stack([np.ones(len(dfe)), _d_early, _d_late])[_okg]
            _fg = sm.OLS(_gap[_okg], _Xg).fit(cov_type='HAC', cov_kwds={'maxlags': BACI_HAC_MAXLAGS_MONTHS})
            for _per, _jj, _nd in (('early', 1, _d_early), ('late', 2, _d_late)):
                clim_rows.append({'contrast': _c_name, 'spec': 'separate_pre_felling_models',
                                  'climate_terms': 'each side its own pre-felling model, weighted means '
                                                   + ', '.join(str(_h) for _h in CLIMATE_EWMA_HALFLIVES_MONTHS),
                                  'period': _per, 'step_mm': float(_fg.params[_jj]) * 1000.0,
                                  'p_hac': float(_fg.pvalues[_jj]), 'aic': float('nan'),
                                  'n_months': int(_nd[_okg].sum())})
            _gs = pd.Series(_gap, index=dfe.index)
            _g0 = _gs[_pre].mean()
            _gy = _gs[~_pre].groupby(np.where(dfe.index[~_pre].year == CLEARFELL_DATE.year,
                                              CLEARFELL_DATE.year + 1, dfe.index[~_pre].year))
            for _y0, _gv in _gy:
                clim_rows.append({'contrast': _c_name, 'spec': 'separate_pre_felling_models',
                                  'climate_terms': 'residual gap against before felling (December of the felling '
                                                   'year counted with the next)',
                                  'period': str(int(_y0)), 'step_mm': float(_gv.mean() - _g0) * 1000.0,
                                  'p_hac': float('nan'), 'aic': float('nan'), 'n_months': int(_gv.notna().sum())})
        print(f"   {_c_name:<28} early -> late by drift mode:")
        for _m in _DRIFT_MODES:
            _rr = [r for r in era_rows
                   if r['contrast'] == _c_name and r['drift_mode'] == _m]
            _ee = next((r['step_mm'] for r in _rr if r['era'] == _lbl_early), float('nan'))
            _ll = next((r['step_mm'] for r in _rr if r['era'] == _lbl_late), float('nan'))
            print(f"       {_m:<13} {_ee:+7.0f} -> {_ll:+7.0f} mm  (delta {_ee - _ll:+.0f})")
    era_df = pd.DataFrame(era_rows)
    era_df.to_csv(OUT_10A_ERA_SPLIT, index=False)
    saved(f"{OUT_10A_ERA_SPLIT.name} ({len(era_df)} rows)")
    clim_df = pd.DataFrame(clim_rows)
    clim_df.to_csv(OUT_10A_CLIMATE_TIMESCALE, index=False)
    saved(f"{OUT_10A_CLIMATE_TIMESCALE.name} ({len(clim_df)} rows)")

    # ---- 10a_14: era-split decay figure (W96 / D-141) -------------------------
    try:
        _eras = sorted(era_df['era'].unique())   # early era sorts before late
        if len(_eras) == 2:
            _xpos = {_eras[0]: 0, _eras[1]: 1}
            _figE, _axE = plt.subplots(figsize=(7.0, 5.2))
            _cs = {'WMC3-Forest5': ('Impact - Forest control', '#b2182b'),
                   'Edge-Forest5': ('Edge - Forest control', '#ef8a62')}
            for _cn, (_lab, _col) in _cs.items():
                _sub = era_df[era_df['contrast'] == _cn]
                _fx = _sub[_sub['drift_mode'] == 'fixed_s25']
                if len(_fx) == 2:
                    _fx = _fx.set_index('era').loc[_eras]
                    _axE.errorbar([0, 1], _fx['step_mm'].to_numpy(),
                                  yerr=_fx['se_mm'].to_numpy(), color=_col, marker='o',
                                  ms=8, lw=2.2, capsize=4, zorder=5,
                                  label=f'{_lab} (published drift)')
                for _m in ('none', 'free_global', 'free_per_era'):
                    for _, _r in _sub[_sub['drift_mode'] == _m].iterrows():
                        _axE.plot(_xpos[_r['era']] + 0.10, _r['step_mm'], 'o', ms=4.5,
                                  mfc='white', mec=_col, mew=1.1, alpha=0.8, zorder=3)
            _axE.axhline(0, color='#999', lw=0.8)
            _axE.set_xticks([0, 1]); _axE.set_xticklabels(_eras)
            _axE.set_ylabel('BACI step (mm)')
            _axE.set_title('Clearfell step: early vs late era, four drift treatments')
            _axE.annotate('filled = published drift +/- 1 SE\nopen = no-drift, free-global, free-per-era',
                          xy=(0.02, 0.03), xycoords='axes fraction', fontsize=7, va='bottom')
            _axE.legend(fontsize=8, loc='upper right')
            render_figure(_figE, OUT_10A_ERA_FIG, facecolor='white')
            saved(OUT_10A_ERA_FIG.name)
    except Exception as _e:
        warn(f"10a_14 era-split figure skipped: {_e}")

    # ============================================================================
    # EXPORT: REPORT NUMBERS
    # ============================================================================
    phase(9, "Exporting report numbers")
    # ============================================================================
    # COASTAL SCALE FACTOR s_coast  (M14 / D-076)
    # ============================================================================
    # WHY THIS IS A DERIVATION AND NOT A REFIT.
    #
    # D-050 withdrew the reading of psi -- the easting x time coefficient -- as a
    # measurement of coastal retreat, because within this panel easting carries no
    # information about distance to the shore (r = +0.022 across the fifteen
    # clearfell wells) and the term is a nuisance control nobody could interpret.
    # M14 asked whether replacing it with the fitted coastal decay evaluated at
    # each well's own distance would make it interpretable.
    #
    # In a PAIRED BACI the answer is that the two are the same column. Both are one
    # scalar times elapsed months -- `delta_easting x months` and
    # `delta_delta x months / 12000` -- so they span the same one-dimensional space
    # and the two designs are the same model: same clearfell step, same p, same
    # AIC to machine precision. Measured, not assumed (M14_RESULT_2026-08-28.md).
    #
    # So refitting would be work with risk and no information: it would change the
    # name of a column that Script 25's baci_corroboration() matches on, and return
    # the numbers already committed. What the re-parameterisation actually buys is
    # a MEANING, and a meaning can be derived exactly:
    #
    #     s_coast = psi * delta_easting * 12 * 1000 / delta_delta
    #     se      = se_psi * |delta_easting| * 12 * 1000 / |delta_delta|
    #
    # s_coast = 1 means the pair feels precisely the amplitude Script 25 fitted.
    # The departure from 1 is the finding, and unlike psi it has a scale.
    #
    # READ THE DENOMINATOR BEFORE READING THE RATIO. Where a control tier sits at
    # nearly the impact zone's distance from the shore, delta_delta is near zero,
    # s_coast is a small denominator rather than a measurement, and the row says so
    # in its `identified` column instead of leaving the reader to notice.
    print("\n3d. Coastal scale factor s_coast (M14 / D-076) ...")

    # IDENTIFICATION IS JUDGED ON THE SCALE FACTOR'S OWN SE, NOT ON A DISTANCE.
    #
    # A threshold on |delta_delta| looks like the natural guard and is the wrong
    # one: it asks whether the tiers are far apart, when the question is whether
    # the ratio is determined. The two hypotheses this quantity exists to separate
    # are s = 1 (the pair feels exactly the fitted field) and s = 0 (it feels none
    # of it), and they are ONE APART -- so an estimate whose standard error exceeds
    # 1 cannot distinguish them, and one whose SE exceeds 2 is not evidence about
    # either. That is a statement about the estimate, and it holds whatever the
    # geometry that produced it.
    #
    # On the committed panel this separates the rows the way reading them by hand
    # does: the Climate pairs, whose differentials are -0.94 and +0.26 mm/yr,
    # return SEs of 3.3 and 15.3 and are excluded; the Combined pairs, at -3.74 and
    # -2.54 mm/yr, return 0.61 and 0.67 and are kept. A distance floor set anywhere
    # high enough to exclude the first would have taken the second with it.
    S_COAST_MAX_SE = 2.0
    S_COAST_MIN_DIFFERENTIAL = 0.5   # mm/yr — only to keep the division honest

    coastal_rows = []
    for (ctrl_label, zone_label), fit in results.items():
        _d = drift_term(fit['col_names'], required=False)
        if _d is None:
            continue
        zone_wells = ZONES[zone_label]
        ctrl_wells = CONTROLS[ctrl_label]
        d_delta, d0, L, prov = coastal_drift_differential(
            zone_wells, ctrl_wells, verbose=False)
        df_k = ancova_frames[(ctrl_label, zone_label)]
        te = [well_locations[w]['easting'] for w in zone_wells if w in well_locations]
        ce = [well_locations[w]['easting'] for w in ctrl_wells if w in well_locations]
        dE = np.mean(te) - np.mean(ce)
        i = fit['col_names'].index(_d)
        if _d == 'coastal_x_time':
            # THE COEFFICIENT IS s_coast. The column was scaled by the differential
            # when it was built, so no division is needed and none is done — the
            # ratio below would divide by the same quantity twice.
            s, s_se = float(fit['b'][i]), float(fit['se'][i])
            absorbed = s * d_delta
            absorbed_se = s_se * abs(d_delta)
            t1 = (s - 1.0) / s_se if s_se > 0 else np.nan
            p1 = (2 * sp_stats.t.sf(abs(t1), df=fit['n'] - fit['k'])
                  if np.isfinite(t1) else np.nan)
        else:
            absorbed = fit['b'][i] * dE * 12 * 1000.0          # mm/yr
            absorbed_se = fit['se'][i] * abs(dE) * 12 * 1000.0
            s = s_se = p1 = np.nan
        if _d != 'coastal_x_time' and np.isfinite(d_delta) and abs(d_delta) >= S_COAST_MIN_DIFFERENTIAL:
            s = absorbed / d_delta
            s_se = absorbed_se / abs(d_delta)
            t1 = (s - 1.0) / s_se
            p1 = 2 * sp_stats.t.sf(abs(t1), df=fit['n'] - fit['k'])
        elif _d != 'coastal_x_time':
            s = s_se = p1 = np.nan
        identified = bool(np.isfinite(s_se) and s_se <= S_COAST_MAX_SE)
        coastal_rows.append({
            'control_tier': ctrl_label, 'zone': zone_label,
            'coastal_differential_mm_yr': d_delta,
            'delta_0_mm_yr': d0, 'reach_L_m': L, 'donor': prov,
            'delta_easting_m': dE,
            'absorbed_drift_mm_yr': absorbed,
            'absorbed_drift_se_mm_yr': absorbed_se,
            's_coast': s, 's_coast_se': s_se,
            'p_vs_zero': fit['p'][i],      # identical to psi's: a ratio by a constant
            'p_vs_one': p1,
            'identified': identified,
            'n_months': fit['n'],
        })
        if identified:
            print(f"   {ctrl_label:<9} {zone_label:<7} "
                  f"Δδ={d_delta:+6.2f} mm/yr  absorbed={absorbed:+6.2f}  "
                  f"s_coast={s:+.3f} ± {s_se:.3f}  "
                  f"(p vs 0 {format_p(fit['p'][i])}, p vs 1 {format_p(p1)})")
        else:
            print(f"   {ctrl_label:<9} {zone_label:<7} "
                  f"Δδ={d_delta:+6.2f} mm/yr  s_coast={s:+.2f} ± {s_se:.2f}  "
                  f"— NOT IDENTIFIED (SE > {S_COAST_MAX_SE}: cannot separate "
                  f"s = 1 from s = 0; these tiers sit at nearly the same distance "
                  f"from the shore)")

    coastal_df = pd.DataFrame(coastal_rows)
    coastal_df.to_csv(OUT_COASTAL_SCALE, index=False)
    saved(f"{OUT_COASTAL_SCALE.name} ({len(coastal_df)} rows)")

    # --- the fixed-at-1 sensitivity ---------------------------------------------
    # D-076 keeps s_coast FREE as canonical and reports fixed-at-1 as a sensitivity.
    # Fixing it is NOT a re-parameterisation -- it is a different model, because the
    # term stops being fitted and becomes an offset subtracted from the response.
    # That is the variant that moves the headline step, and it is committed here so
    # the number is a pipeline output rather than a figure in a working note.
    sens_rows = []
    winter_fixed1 = None   # 1.29.0 (D-349 B3)
    for row in coastal_rows:
        if not row['identified']:
            continue
        key = (row['control_tier'], row['zone'])
        df_k = ancova_frames[key]
        off = (row['coastal_differential_mm_yr'] / 12.0 / 1000.0) \
            * df_k['months_since'].values if 'months_since' in df_k.columns else None
        if off is None:
            continue
        cols = ['cwb_c', 'D_scrape', 'D_fell', 'cwb_x_fell']
        X = np.column_stack([np.ones(len(df_k))] + [df_k[c].values for c in cols])
        f1 = ols_fit(df_k['baci_disp'].values - off, X)
        j = 3   # D_fell, with the intercept prepended
        # 1.29.0 (D-349 B3): the same offset on the Oct-Mar months, the step the clearfell return fraction is
        # calibrated on, so the anchor range has a drift-fixed winter member (Forest x Impact only).
        if key == SUMMER_KEY:
            _wm = df_k.index.month.isin(list(WINTER_RECHARGE_MONTHS))
            _fw = ols_fit(df_k['baci_disp'].values[_wm] - off[_wm], X[_wm])
            winter_fixed1 = {'step': _fw['b'][j], 'se': _fw['se'][j], 'p': _fw['p'][j], 'n': int(_wm.sum())}
        sens_rows.append({
            'control_tier': row['control_tier'], 'zone': row['zone'],
            'clearfell_step_free_m': results[key]['clearfell_step'],
            'clearfell_step_free_p': results[key]['clearfell_p'],
            's_coast_fitted': row['s_coast'],
            'clearfell_step_fixed1_m': f1['b'][j],
            'clearfell_step_fixed1_se_m': f1['se'][j],
            'clearfell_step_fixed1_p': f1['p'][j],
            'shift_mm': (f1['b'][j] - results[key]['clearfell_step']) * 1000.0,
        })
        print(f"   {row['control_tier']:<9} {row['zone']:<7} "
              f"step {results[key]['clearfell_step']*1000:+.1f} mm (s free) -> "
              f"{f1['b'][j]*1000:+.1f} mm (s fixed at 1, "
              f"p={format_p(f1['p'][j])})")
    sens_df = pd.DataFrame(sens_rows)
    sens_df.to_csv(OUT_COASTAL_FIXED1, index=False)
    saved(f"{OUT_COASTAL_FIXED1.name} ({len(sens_df)} rows)")

    rpt = ReportNumbers()

    def _emit_hac(rpt, key, fit, well, era):
        """D-240: the autocorrelation-robust error, p and 95% CI beside an OLS step."""
        _n = f"Newey-West (Bartlett), {fit['hac_lags']} lags"
        rpt.add(f"{key}_se_hac", fit['clearfell_se_hac'], well=well, era=era, note=_n)
        rpt.add(f"{key}_p_hac", fit['clearfell_p_hac'], unit="", well=well, era=era, note=_n)
        rpt.add(f"{key}_ci_lo_hac", fit['clearfell_ci_hac'][0], well=well, era=era, note=_n)
        rpt.add(f"{key}_ci_hi_hac", fit['clearfell_ci_hac'][1], well=well, era=era, note=_n)

    for (ctrl_label, zone_label), fit in results.items():
        prefix = f"ANCOVA_{ctrl_label}_{zone_label}"

        rpt.add(f"{prefix}_clearfell_step", fit['clearfell_step'],
                well=zone_label, era="Post_felling",
                note=f"p={format_p(fit['clearfell_p'])}, "
                     f"CI=[{fit['clearfell_ci'][0]:.4f},{fit['clearfell_ci'][1]:.4f}]")

        rpt.add(f"{prefix}_clearfell_step_p", fit['clearfell_p'], unit="",
                well=zone_label, era="Post_felling", note="ordinary-error p of the clearfell step")
        _emit_hac(rpt, f"{prefix}_clearfell_step", fit, zone_label, "Post_felling")

        rpt.add(f"{prefix}_scraping_step", fit['scraping_step'],
                well=zone_label, era="Post_scraping",
                note=f"p={format_p(fit['scraping_p'])}")
        rpt.add(f"{prefix}_scraping_step_p", fit['scraping_p'], unit="",
                well=zone_label, era="Post_scraping", note="ordinary-error p of the scraping step")
        rpt.add(f"{prefix}_scraping_step_se_hac", fit['scraping_se_hac'],
                well=zone_label, era="Post_scraping", note=f"Newey-West (Bartlett), {fit['hac_lags']} lags (T-106)")
        rpt.add(f"{prefix}_scraping_step_p_hac", fit['scraping_p_hac'], unit="",
                well=zone_label, era="Post_scraping", note=f"Newey-West (Bartlett), {fit['hac_lags']} lags (T-106)")

        rpt.add(f"{prefix}_R2", fit['r2'], unit="",
                well=zone_label, note="Model R²")

        rpt.add(f"{prefix}_N", fit['n'], unit="months",
                well=zone_label, note="Sample size")

        # Full model coefficients
        for i, cname in enumerate(fit['col_names']):
            rpt.add(f"{prefix}_coeff_{cname}", fit['b'][i],
                    well=zone_label,
                    note=f"SE={fit['se'][i]:.6f}, p={format_p(fit['p'][i])}")

        # s_coast (M14 / D-076) — the interpretable form of the drift coefficient.
        # Emitted per pair so a document can cite the scale factor rather than psi,
        # and always with `identified` in the note, because the ratio is meaningless
        # where the two tiers sit at the same distance from the shore.
        _cs = [r for r in coastal_rows
               if r['control_tier'] == ctrl_label and r['zone'] == zone_label]
        if _cs:
            _r = _cs[0]
            if _r['identified']:
                rpt.add(f"{prefix}_s_coast", _r['s_coast'], unit="",
                        well=zone_label,
                        note=(f"SE={_r['s_coast_se']:.4f}, "
                              f"p vs 0={format_p(_r['p_vs_zero'])}, "
                              f"p vs 1={format_p(_r['p_vs_one'])}; "
                              f"the amplitude of the Script 25 coastal gradient "
                              f"this pair feels, 1 = exactly the fitted field. "
                              f"Differential {_r['coastal_differential_mm_yr']:+.2f} "
                              f"mm/yr from {_r['donor']}"))
                # T-96: absorbed minus predicted coastal drift -- how far the
                # drift the design absorbs sits from the rate the Script 25
                # network gradient predicts for this pair.
                rpt.add(f"{prefix}_absorbed_minus_predicted_drift",
                        _r['absorbed_drift_mm_yr'] - _r['coastal_differential_mm_yr'],
                        unit="mm/yr", well=zone_label,
                        note=(f"absorbed_drift_mm_yr "
                              f"{_r['absorbed_drift_mm_yr']:+.4f} minus "
                              f"coastal_differential_mm_yr "
                              f"{_r['coastal_differential_mm_yr']:+.4f} "
                              f"(10a_09_coastal_scale_factor.csv); absorbed "
                              f"SE {_r['absorbed_drift_se_mm_yr']:.4f} mm/yr"))
            else:
                rpt.add(f"{prefix}_s_coast_identified", 0.0, unit="",
                        well=zone_label,
                        note=(f"NOT IDENTIFIED: s_coast = {_r['s_coast']:+.2f} "
                              f"± {_r['s_coast_se']:.2f}, and an SE above "
                              f"{S_COAST_MAX_SE} cannot separate s = 1 from "
                              f"s = 0. The coastal differential here is "
                              f"{_r['coastal_differential_mm_yr']:+.2f} mm/yr — "
                              f"these tiers sit at nearly the same distance from "
                              f"the shore, so the ratio is a small denominator, "
                              f"not a measurement"))
        _sn = [r for r in sens_rows
               if r['control_tier'] == ctrl_label and r['zone'] == zone_label]
        if _sn:
            _s = _sn[0]
            rpt.add(f"{prefix}_clearfell_step_s_fixed1", _s['clearfell_step_fixed1_m'],
                    well=zone_label, era="Post_felling",
                    note=(f"SENSITIVITY, not the headline (D-076): the clearfell "
                          f"step with the coastal correction imposed at the fitted "
                          f"amplitude (s_coast = 1) instead of estimated. "
                          f"p={format_p(_s['clearfell_step_fixed1_p'])}; moves the "
                          f"headline by {_s['shift_mm']:+.1f} mm"))

        # Oct 2023 re-scraping test
        if not np.isnan(fit['m3_scrape2_coef']):
            rpt.add(f"{prefix}_Oct2023_step", fit['m3_scrape2_coef'],
                    well=zone_label, era="Oct2023",
                    note=f"p={format_p(fit['m3_scrape2_p'])}, dAIC={fit['daic']:.2f}")

    # Emit-first (report9): two values the documents quote from the monthly fits.
    _fe = results.get(('Forest', 'Edge'))
    if _fe is not None and 'cwb_x_fell' in _fe['col_names']:
        _i = _fe['col_names'].index('cwb_x_fell')
        rpt.add("ancova_forest_edge_cwb_x_fell_p", _fe['p'][_i], unit="", well="Edge",
                note="p of the CWB x clearfell interaction coefficient, monthly ANCOVA, "
                     f"forest control, edge zone, ordinary OLS errors, n={_fe['n']} months")
    # 1.27.0 (J-16 §4.6, Martin 2026-11-24 "bind the 4 fields"): the same p for the other three contrasts report9
    # quotes; until now they lived only in a Note and the text borrowed unrelated fields that showed the same digits.
    for _ctrl, _zone in (("Forest", "Impact"), ("Climate", "Impact"), ("Climate", "Edge")):
        _r = results.get((_ctrl, _zone))
        if _r is not None and 'cwb_x_fell' in _r['col_names']:
            _j = _r['col_names'].index('cwb_x_fell')
            rpt.add(f"ancova_{_ctrl.lower()}_{_zone.lower()}_cwb_x_fell_p", _r['p'][_j], unit="", well=_zone,
                    note="p of the CWB x clearfell interaction coefficient, monthly ANCOVA, "
                         f"{_ctrl.lower()} control, {_zone.lower()} zone, ordinary OLS errors, n={_r['n']} months")
    _fi = results.get(SUMMER_KEY)
    if _fi is not None and len(_fi['resid']) > 2:
        _e = np.asarray(_fi['resid'], dtype=float)
        rpt.add("ancova_forest_impact_resid_lag1_autocorr",
                float(np.corrcoef(_e[:-1], _e[1:])[0, 1]), unit="", well="Impact",
                note="lag-1 autocorrelation (Pearson, consecutive rows) of the monthly ANCOVA "
                     f"residuals, forest control x impact zone, n={_fi['n']} months; why the "
                     "Newey-West errors are used")

    # Summer (Jun-Sep) ANCOVA — Forest × Impact (Defect 14 fix)
    # These rows are consumed by Script 21's _load_baci_params() to construct
    # the seasonal BACI band on the forestry scenario hydrograph.
    if 'full' in summer_results:
        sf = summer_results['full']
        prefix = "ANCOVA_Forest_Impact"
        rpt.add(f"{prefix}_clearfell_step_summer", sf['clearfell_step'],
                well="Impact", era="Post_felling_Jun-Sep",
                note=f"p={format_p(sf['clearfell_p'])}, "
                     f"CI=[{sf['clearfell_ci'][0]:.4f},{sf['clearfell_ci'][1]:.4f}], "
                     f"Jun-Sep subset, full ANCOVA spec")
        _emit_hac(rpt, f"{prefix}_clearfell_step_summer", sf, "Impact", "Post_felling_Jun-Sep")
        rpt.add(f"{prefix}_summer_R2", sf['r2'], unit="",
                well="Impact", era="Jun-Sep",
                note="Summer model R² (full spec)")
        rpt.add(f"{prefix}_summer_N", sf['n'], unit="months",
                well="Impact", era="Jun-Sep",
                note="Summer sample size (Jun-Sep months only)")
        for i, cname in enumerate(sf['col_names']):
            rpt.add(f"{prefix}_coeff_{cname}_summer", sf['b'][i],
                    well="Impact", era="Jun-Sep",
                    note=f"SE={sf['se'][i]:.6f}, p={format_p(sf['p'][i])}")

    if 'full' in winter_results:
        wf = winter_results['full']
        prefix = "ANCOVA_Forest_Impact"
        rpt.add(f"{prefix}_clearfell_step_winter", wf['clearfell_step'],
                well="Impact", era="Post_felling_Oct-Mar",
                note=f"p={format_p(wf['clearfell_p'])}, "
                     f"CI=[{wf['clearfell_ci'][0]:.4f},{wf['clearfell_ci'][1]:.4f}], "
                     f"Oct-Mar subset (WINTER_RECHARGE_MONTHS), full ANCOVA spec")
        _emit_hac(rpt, f"{prefix}_clearfell_step_winter", wf, "Impact", "Post_felling_Oct-Mar")
        if 'minus_summer' in winter_results:
            _d = winter_results['minus_summer']
            _n = (f"Oct-Mar step minus Jun-Sep step, one fully interacted Jun-Mar model (n={_d['n']}); "
                  f"Newey-West (Bartlett), {_d['lags']} lags")
            rpt.add(f"{prefix}_clearfell_step_winter_minus_summer", _d['diff'], well="Impact", era="Post_felling", note=_n)
            rpt.add(f"{prefix}_clearfell_step_winter_minus_summer_se_hac", _d['se_hac'], well="Impact", era="Post_felling", note=_n)
            rpt.add(f"{prefix}_clearfell_step_winter_minus_summer_p_hac", _d['p_hac'], unit="", well="Impact", era="Post_felling", note=_n)
        if winter_fixed1 is not None:   # 1.29.0 (D-349 B3): the anchor range's drift-fixed winter member
            rpt.add(f"{prefix}_clearfell_step_winter_s_fixed1", winter_fixed1['step'],
                    well="Impact", era="Post_felling_Oct-Mar",
                    note=(f"SENSITIVITY, not the headline (D-076, D-349 B3): the Oct-Mar clearfell step with the "
                          f"coastal correction imposed at the fitted amplitude (s_coast = 1) as an offset; "
                          f"p={format_p(winter_fixed1['p'])}, n={winter_fixed1['n']}; the drift-fixed member of "
                          f"the clearfell anchor range"))
        rpt.add(f"{prefix}_winter_R2", wf['r2'], unit="",
                well="Impact", era="Oct-Mar",
                note="Winter model R² (full spec)")
        rpt.add(f"{prefix}_winter_N", wf['n'], unit="months",
                well="Impact", era="Oct-Mar",
                note="Winter sample size (Oct-Mar months only)")

    if 'noCWB' in summer_results:
        sn = summer_results['noCWB']
        prefix = "ANCOVA_Forest_Impact"
        rpt.add(f"{prefix}_clearfell_step_summer_noCWB", sn['clearfell_step'],
                well="Impact", era="Post_felling_Jun-Sep",
                note=f"p={format_p(sn['clearfell_p'])}, "
                     f"CI=[{sn['clearfell_ci'][0]:.4f},{sn['clearfell_ci'][1]:.4f}], "
                     f"Jun-Sep subset, CWB dropped (sensitivity variant)")
        rpt.add(f"{prefix}_summer_noCWB_R2", sn['r2'], unit="",
                well="Impact", era="Jun-Sep",
                note="Summer model R² (CWB dropped)")
        rpt.add(f"{prefix}_summer_noCWB_N", sn['n'], unit="months",
                well="Impact", era="Jun-Sep",
                note="Summer sample size (CWB dropped fit, Jun-Sep only)")
        # Emit-first (report9): the p and the 95% CI bounds (in mm) of this step, Note-only until now.
        rpt.add("ancova_forest_impact_summer_nocwb_p", sn['clearfell_p'], unit="",
                well="Impact", era="Post_felling_Jun-Sep",
                note="p of the Jun-Sep clearfell step, Forest x Impact, with the CWB terms dropped "
                     "(sensitivity variant), ordinary OLS errors")
        rpt.add("ancova_forest_impact_summer_nocwb_ci_lo_mm", sn['clearfell_ci'][0] * 1000.0,
                unit="mm", well="Impact", era="Post_felling_Jun-Sep",
                note="lower 95% CI bound (step - 1.96 SE, ordinary errors) of the Jun-Sep clearfell "
                     "step with CWB dropped, Forest x Impact, in mm")
        rpt.add("ancova_forest_impact_summer_nocwb_ci_hi_mm", sn['clearfell_ci'][1] * 1000.0,
                unit="mm", well="Impact", era="Post_felling_Jun-Sep",
                note="upper 95% CI bound (step + 1.96 SE, ordinary errors) of the Jun-Sep clearfell "
                     "step with CWB dropped, Forest x Impact, in mm")

    # Curvature (CWB² × felling) variant — Forest Impact + Edge (§4.6 buffering).
    # Reported SENSITIVITY VARIANT — the headline clearfell_step rows above are
    # the linear model and are unchanged.  cwb2_x_fell is the buffering-relevant
    # term; the clearfell_step_curv row is the step RE-REFERENCED under the
    # curvature model (it differs from the headline step — see the note).
    #
    # The cwb2 coefficients are O(1e-6) in native units (m per mm²), which the
    # ReportNumbers 4-dp Value rounding would collapse to 0.0 (the same display
    # limitation already affects the cwb and easting_x_time rows).  The curvature
    # coefficient IS the citable number for §4.6, so it is stored here SCALED to
    # mm of displacement per (100 mm CWB)² — a readable O(10) magnitude — with the
    # unit string recording the scaling.  The native-unit value and SE are also
    # given in the note for completeness.  Scale factor: native (m/mm²) × 1000
    # (m→mm) × 100² (per-mm² → per-(100mm)²) = ×1e7.
    CWB2_SCALE = 1.0e7  # native m/mm²  ->  mm per (100 mm CWB)²
    for zone_label, fc in curvature_results.items():
        prefix = f"ANCOVA_Forest_{zone_label}"
        c2_idx = fc['col_names'].index('cwb2_x_fell')
        c2m_idx = fc['col_names'].index('cwb2_c')
        rpt.add(f"{prefix}_coeff_cwb2_x_fell", fc['b'][c2_idx] * CWB2_SCALE,
                unit="mm per (100mm CWB)^2",
                well=zone_label,
                note=f"native={fc['b'][c2_idx]:.6e} m/mm^2, "
                     f"SE_native={fc['se'][c2_idx]:.6e}, "
                     f"p={format_p(fc['p'][c2_idx])}, "
                     f"curvature variant — buffering term")
        # T-96: the p of the buffering term as its own Value (it was Note-only).
        rpt.add(f"{prefix}_coeff_cwb2_x_fell_p", fc['p'][c2_idx], unit="",
                well=zone_label,
                note=f"p-value of {prefix}_coeff_cwb2_x_fell (CWB² × felling "
                     f"interaction, curvature variant), n={fc['n']} months")
        rpt.add(f"{prefix}_coeff_cwb2_c", fc['b'][c2m_idx] * CWB2_SCALE,
                unit="mm per (100mm CWB)^2",
                well=zone_label,
                note=f"native={fc['b'][c2m_idx]:.6e} m/mm^2, "
                     f"SE_native={fc['se'][c2m_idx]:.6e}, "
                     f"p={format_p(fc['p'][c2m_idx])}, "
                     f"curvature variant — CWB² main effect")
        rpt.add(f"{prefix}_curv_clearfell_step", fc['clearfell_step'],
                well=zone_label, era="Post_felling",
                note=f"p={format_p(fc['clearfell_p'])}, "
                     f"CI=[{fc['clearfell_ci'][0]:.4f},{fc['clearfell_ci'][1]:.4f}], "
                     f"clearfell step re-referenced under curvature model "
                     f"(NOT the headline step)")
        rpt.add(f"{prefix}_curv_R2", fc['r2'], unit="",
                well=zone_label, note="Curvature model R²")
        rpt.add(f"{prefix}_curv_dAIC", fc['daic_vs_linear'], unit="",
                well=zone_label,
                note="AIC(curvature) − AIC(linear); negative = curvature preferred")
        rpt.add(f"{prefix}_curv_jointF", fc['joint_F'], unit="",
                well=zone_label,
                note=f"joint F-test, cwb2_c + cwb2_x_fell, p={format_p(fc['joint_F_p'])}")
        # Emit-first (report9): the joint-F p at the edge zone as its own value.
        if zone_label in ('Edge', 'Impact'):   # 1.27.0: Impact too ("bind the 4 fields")
            rpt.add(f"ancova_forest_{zone_label.lower()}_curv_jointF_p", fc['joint_F_p'], unit="",
                    well=zone_label,
                    note="p of the joint F-test that both CWB-squared terms (cwb2_c, cwb2_x_fell) "
                         f"are zero, curvature variant, forest control, {zone_label.lower()} zone, n={fc['n']} months")

    # Sensitivity results
    for _, row in sensitivity_df.iterrows():
        rpt.add(f"Sensitivity_lambda{row['Lambda_m']:.0f}_{row['Control']}_{row['Zone']}_clearfell",
                row['Clearfell_step_m'],
                well=row['Zone'],
                note=f"p={format_p(row['Clearfell_p'])}, R²={row['R2']:.3f}")

    # Far-field tier geometry — derived, so a document can cite the contrast the
    # corroboration test rests on without any script typing a distance.
    if not _ff_audit.empty:
        _r0 = _ff_audit.iloc[0]
        rpt.add("FarField_tier_mean_dist_coast", _r0['tier_mean_dist_m'],
                unit="m", well="FarField",
                note=f"n_wells={len(_ff_audit)}, "
                     f"span={_r0['tier_span_m']:.1f} m, "
                     f"members={', '.join(_ff_audit['well'])}")
        rpt.add("FarField_contrast_vs_impact", _r0['contrast_vs_impact_m'],
                unit="m", well="FarField",
                note=f"impact zone at {_r0['impact_dist_m']:.1f} m; the "
                     f"distance contrast the Script 25 BACI corroboration is "
                     f"tested on")
        rpt.add("FarField_admission_threshold", _r0['admission_threshold_m'],
                unit="m", well="FarField",
                note=f"FAR_FIELD_REACH_MULTIPLE x fitted reach "
                     f"{_r0['reach_L_m']:.1f} m (source: {_r0['reach_source']})")

    # Per-control-well spread — the range each tier's members give when used
    # singly, emitted so no tier estimate is quoted without it.
    _spread_groups = ([] if spread_df.empty
                      else list(spread_df.groupby(['Control', 'Zone'])))
    for (_c, _z), _g in _spread_groups:
        _row = _g.iloc[0]
        rpt.add(f"Spread_{_c}_{_z}_step_range",
                _row['Spread_step_max_m'] - _row['Spread_step_min_m'],
                well=_z,
                note=f"single-control-well refits: "
                     f"[{_row['Spread_step_min_m']:.4f}, "
                     f"{_row['Spread_step_max_m']:.4f}] m over "
                     f"{int(_row['N_control_wells'])} wells; "
                     f"tier step {_row['Tier_clearfell_step_m']:.4f} m")

    # Scraping distance weights for network wells
    print("   Scraping distance weights:")
    for w in ALL_NETWORK_WELLS:
        if w in well_locations:
            loc = well_locations[w]
            d = distance_from_ceh36(loc['easting'], loc['northing'])
            wt = scraping_weight(d)
            rpt.add("Scraping_distance_weight", wt, unit="",
                    well=w.upper(), note=f"d={d:.0f}m, λ={SCRAPING_DECAY_LAMBDA:.0f}m")
            print(f"     {w.upper():<8}  d = {d:6.0f} m   weight = {wt:.3f}")

    # -- 10a_16 (1.28.0): the clearfell step with a 2014-15 control step, per tier (sensitivity) --
    for r in rows16:
        rpt.add(f"Ctrl_step_2014_{r['control']}_{r['zone']}_clearfell_step", r['with_step_clearfell_mm'] / 1000.0,
                well=r['zone'], era="Post_felling",
                note=(f"SENSITIVITY, not the headline: {r['control']} controls, a step 1[t >= {r['step_2014_date']}] "
                      f"added ({r['step_2014_mm']:+.1f} mm, dAIC {r['dAIC_with_step']:+.1f}); published "
                      f"{r['published_step_mm']:+.1f} mm; 10a_16_control_step_2014_sensitivity.csv"))
        rpt.add(f"Ctrl_step_2014_{r['control']}_{r['zone']}_change", r['change_mm'] / 1000.0,
                well=r['zone'], era="Post_felling",
                note="10a_16: with-step clearfell step minus the published one")

    # -- canopy-confound quotable figures (W96 / D-141) --------------------------
    _dib = subset_lookup.get(('drop_in_block', 'free_trend'))
    if _dib is not None:
        rpt.add("Canopy_drop_in_block_step", _dib['step_m'],
                well="Impact", era="Post_felling",
                note=f"Forest controls minus in-block (CEH32/CEH33); "
                     f"{_dib['step_m'] * 1000:+.1f} mm, p={format_p(_dib['p'])}; "
                     f"~+93 mm expected")
    # T-96: what the drift term costs the Impact step -- all five forest
    # controls, free coastal trend minus no trend (10a_12 rows).
    _nt = subset_lookup.get(('all5', 'no_trend'))
    if _all5 is not None and _nt is not None:
        rpt.add("Drift_term_cost_impact_step", _all5['step_m'] - _nt['step_m'],
                well="Impact", era="Post_felling",
                note=(f"all5 free_trend step {_all5['step_m'] * 1000:+.2f} mm "
                      f"minus all5 no_trend step {_nt['step_m'] * 1000:+.2f} mm "
                      f"(10a_12_control_subset_sensitivity.csv), n_controls="
                      f"{_all5['n']}"))
    rpt.add("Canopy_n_controls_in_block", float(len(in_block_ctrls)),
            unit="wells", well="Forest",
            note="forest controls inside a 1998 replant block "
                 f"({', '.join(w.upper() for w in in_block_ctrls) or 'none'})")
    for _cn, _pfx in (('WMC3-Forest5', 'Canopy_era_Impact'),
                      ('Edge-Forest5', 'Canopy_era_Edge')):
        # 1.34.0 (card report-fading-qualified-draft): Newey-West p of each era step, the single
        # free slope and its late step, and the steps year by year (no drift).
        for _m, _x in era_extra.get(_cn, {}).items():
            _sfx = "" if _m == 'fixed_s25' else f"_{_m}"
            rpt.add(f"{_pfx}{_sfx}_early_step_p_hac", _x['p_hac_early'], unit="", well=_cn,
                    note=f"Newey-West ({BACI_HAC_MAXLAGS_MONTHS} lags) p, early era step, drift mode {_m} (10a_13)")
            rpt.add(f"{_pfx}{_sfx}_late_step_p_hac", _x['p_hac_late'], unit="", well=_cn,
                    note=f"Newey-West ({BACI_HAC_MAXLAGS_MONTHS} lags) p, late era step, drift mode {_m} (10a_13)")
            if _m == 'free_global':
                rpt.add(f"{_pfx}_free_global_slope", _x['slope_mm_yr'], unit="mm/yr", well=_cn,
                        note="the single free drift slope over the record in 10a_13 (= the easting x time term "
                             "in a paired contrast)")
        for _r in year_steps.get(_cn, []):
            rpt.add(f"{_pfx.replace('_era_', '_year_')}_step_{_r['year']}", _r['step_mm'] / 1000.0, well=_cn,
                    era=str(_r['year']),
                    note=f"{_r['step_mm']:+.0f} mm against before felling, no drift term, {_r['n_months']} "
                         f"months; Newey-West p {_r['p_hac']:.3f}")
        # 1.35.0: the era steps under other climate terms (10a_19).
        for _r in clim_rows:
            if _r['contrast'] != _cn:
                continue
            _k = f"{_pfx.replace('_era_', '_clim_')}_{_r['spec']}_{_r['period']}"
            if _r['period'] in ('early', 'late', 'post', 'post_winter'):
                rpt.add(f"{_k}_step", _r['step_mm'] / 1000.0, well=_cn,
                        note=f"{_r['climate_terms']}; {_r['step_mm']:+.0f} mm, Newey-West p {_r['p_hac']:.3f}, "
                             f"{_r['n_months']} months (10a_19)")
                rpt.add(f"{_k}_step_p_hac", _r['p_hac'], unit="", well=_cn,
                        note=f"Newey-West p, {_r['period']} step, {_r['spec']} (10a_19)")
                if _r['period'] == 'early' and np.isfinite(_r['aic']):
                    rpt.add(f"{_pfx.replace('_era_', '_clim_')}_{_r['spec']}_aic", _r['aic'], unit="", well=_cn,
                            note=f"AIC of the fit, {_r['climate_terms']} (10a_19)")
            elif _r['period'].startswith('swing_sd_'):
                rpt.add(_k, _r['step_mm'] / 1000.0, well=_cn, note=f"{_r['climate_terms']} (10a_19)")
            else:
                rpt.add(f"{_pfx.replace('_era_', '_clim_')}_separate_gap_{_r['period']}", _r['step_mm'] / 1000.0,
                        well=_cn, era=_r['period'],
                        note=f"{_r['climate_terms']}, {_r['n_months']} months (10a_19)")
        _e = era_lookup.get(_cn)
        if _e is None:
            continue
        rpt.add(f"{_pfx}_early_step", _e['early'] / 1000.0,
                well=_cn, era=_e['lbl_early'],
                note=f"{_e['early']:+.1f} mm (early era)")
        rpt.add(f"{_pfx}_late_step", _e['late'] / 1000.0,
                well=_cn, era=_e['lbl_late'],
                note=f"{_e['late']:+.1f} mm (late era)")
        # 1.32.0 (J-51; Martin 2026-12-05 23:11, review-2026-12-05-forest5-wording):
        # the two-sided OLS p of each era step, from the SAME fit as the step keys
        # above -- drift mode fixed_s25 (the coastal drift fixed at the Script 25
        # field, subtracted from the response, so no drift slope is estimated),
        # columns 3 and 4 of the design [1, cwb_c, D_scrape, D_early, D_late,
        # cwb_x_fell]. Plain OLS standard errors, not HAC: the same p written to
        # 10a_13_era_split.csv's fixed_s25 rows, so this is no new fit. The other
        # three drift modes stay in 10a_13 only; under free_global the late step
        # is significant, which is why the summaries name the fixed_s25 reading.
        rpt.add(f"{_pfx}_early_step_p", _e['p_early'], unit="",
                well=_cn, era=_e['lbl_early'],
                note=f"p={format_p(_e['p_early'])} (early era step, fixed_s25, OLS; 10a_13)")
        rpt.add(f"{_pfx}_late_step_p", _e['p_late'], unit="",
                well=_cn, era=_e['lbl_late'],
                note=f"p={format_p(_e['p_late'])} (late era step, fixed_s25, OLS; 10a_13)")

    # Pre-felling baseline record length (T-91), for report8 Section 3.5.4.
    # "Pre-felling record" is defined the way the felling indicator itself
    # splits the record: D_fell marks a month post-felling once its date is
    # >= CLEARFELL_DATE, so the pre-felling span for a well is its own
    # observed record from its first valid monitoring month to its last
    # valid month before CLEARFELL_DATE (read off the data directly, not
    # assumed to be exactly one calendar month before -- a well with a gap
    # right before the felling would have an earlier last pre-felling
    # month). Uses wells_observed (pre-hindcast) so CEH34's donor-based
    # pre-2010-08 values do not inflate its apparent record length.
    _baseline_tiers = {
        'Impact':          IMPACT_WELLS,
        'Edge':            EDGE_WELLS,
        'Forest control':  FOREST_CONTROL_WELLS,
        'Coastal control': COASTAL_CONTROL_WELLS,
        'Climate control': CLIMATE_CONTROL_WELLS,
    }
    for _tier_label, _tier_wells in _baseline_tiers.items():
        _tier_years = {}
        for _bw in _tier_wells:
            if _bw not in wells_observed.columns:
                continue
            _bw_series = wells_observed[_bw].dropna()
            if _bw_series.empty:
                continue
            _first_valid = _bw_series.index.min()
            _pre_fell = _bw_series[_bw_series.index < CLEARFELL_DATE]
            if _pre_fell.empty:
                continue
            _last_pre_fell = _pre_fell.index.max()
            _years = (_last_pre_fell - _first_valid).days / 365.25
            _tier_years[_bw] = _years
            rpt.add("Pre_felling_baseline_years", _years, unit="years",
                    well=_bw.upper(), era=_tier_label,
                    note=f"first valid monitoring month "
                         f"({_first_valid:%Y-%m}) to last valid month before "
                         f"CLEARFELL_DATE ({_last_pre_fell:%Y-%m})")
        if _tier_years:
            _min_well = min(_tier_years, key=_tier_years.get)
            _max_well = max(_tier_years, key=_tier_years.get)
            rpt.add("Pre_felling_baseline_years_min", _tier_years[_min_well],
                    unit="years", well=_min_well.upper(), era=_tier_label,
                    note=f"minimum across the {_tier_label} tier "
                         f"({', '.join(w.upper() for w in _tier_years)})")
            rpt.add("Pre_felling_baseline_years_max", _tier_years[_max_well],
                    unit="years", well=_max_well.upper(), era=_tier_label,
                    note=f"maximum across the {_tier_label} tier "
                         f"({', '.join(w.upper() for w in _tier_years)})")

    # T-96: the size of the five-tier design, counted from the tier lists over
    # the wells that carry data (report Abstract, report6 Section 1).
    _net_members = {_t: [w for w in _tw if w in wells_observed.columns]
                    for _t, _tw in _baseline_tiers.items()}
    rpt.add("Network_n_wells", float(sum(len(v) for v in _net_members.values())),
            unit="wells", well="Network",
            note="five-tier clearfell BACI design: " + "; ".join(
                f"{_t} {len(v)} ({', '.join(w.upper() for w in v)})"
                for _t, v in _net_members.items()))

    # T-96: each network well's distance from the felling-compartment centroid
    # (clearfell_common.FELL_CENTROID_*), with the per-tier range report8
    # Section 3.5.4 quotes beside the baseline years.
    for _tier_label, _tier_wells in _net_members.items():
        _tier_d = {}
        for _dw in _tier_wells:
            if _dw not in well_locations:
                continue
            _tier_d[_dw] = float(distance_from_fell_centroid(
                well_locations[_dw]['easting'], well_locations[_dw]['northing']))
            rpt.add("Fell_centroid_distance", _tier_d[_dw], unit="m",
                    well=_dw.upper(), era=_tier_label,
                    note="Euclidean distance from the felling-compartment "
                         "centroid (FELL_CENTROID_EASTING/NORTHING)")
        if _tier_d:
            _dmin = min(_tier_d, key=_tier_d.get)
            _dmax = max(_tier_d, key=_tier_d.get)
            rpt.add("Fell_centroid_distance_min", _tier_d[_dmin], unit="m",
                    well=_dmin.upper(), era=_tier_label,
                    note=f"minimum across the {_tier_label} tier "
                         f"({', '.join(w.upper() for w in _tier_d)})")
            rpt.add("Fell_centroid_distance_max", _tier_d[_dmax], unit="m",
                    well=_dmax.upper(), era=_tier_label,
                    note=f"maximum across the {_tier_label} tier "
                         f"({', '.join(w.upper() for w in _tier_d)})")

    # T-96: calendar months from the CEH36 scraping to the clearfell
    # (report9 Section 4.6.1), a difference of the two clearfell_common dates.
    rpt.add("Scraping_to_clearfell_months",
            float((CLEARFELL_DATE.year - SCRAPING_DATE.year) * 12
                  + (CLEARFELL_DATE.month - SCRAPING_DATE.month)),
            unit="months",
            note=f"SCRAPING_DATE ({SCRAPING_DATE:%Y-%m}) to CLEARFELL_DATE "
                 f"({CLEARFELL_DATE:%Y-%m})")

    # T-91: within the primary design panel, does easting carry distance to
    # the shore? Pearson r between the easting the drift term uses and the
    # committed distance to the coast (report10 Section 5.5.1 / 5.7.7).
    _panel_wells = [w for w in (IMPACT_WELLS + EDGE_WELLS +
                                FOREST_CONTROL_WELLS + CLIMATE_CONTROL_WELLS)
                    if w in well_locations]
    _dist = well_distances_to_coast()
    _pw = [w for w in _panel_wells if w in _dist and np.isfinite(_dist[w])]
    if len(_pw) > 2:
        _e = np.array([well_locations[w]['easting'] for w in _pw], dtype=float)
        _d = np.array([_dist[w] for w in _pw], dtype=float)
        rpt.add("Easting_vs_dist_coast_r", float(np.corrcoef(_e, _d)[0, 1]),
                unit="r", era="primary design panel",
                note=f"Pearson r, well easting vs distance to coast, n={len(_pw)} "
                     f"wells (Impact + Edge + Forest control + Climate control: "
                     f"{', '.join(w.upper() for w in _pw)})")
    # 1.30.0 (J-39, D-357(2); method approved by Martin 2026-12-02, draft sections R, T, U): the smallest
    # clearfell step a designed trial could detect. Each Impact and Edge well minus the mean of the five Forest
    # controls, over the pre-felling months of this script's own frame (PRE_FELL_START to CLEARFELL_DATE), fitted
    # with the terms that apply to one pair (level, CWB, the 2015 scrape covariate, a free linear drift); the
    # residuals give the noise (SD, lag-1 autocorrelation) and how far the wells share it (mean pairwise
    # correlation rho). The variance of the step under AR(1) noise and a free drift is the exact sandwich
    # (X'X)^-1 X' S X (X'X)^-1, S_ij = sigma^2 phi^|i-j|; MDS = (z_{1-a/2} + z_power) * SE, a 0.05, power 0.8.
    # The mean of n wells carries variance factor rho + (1 - rho)/n; k independent blocks divide the MDS by
    # sqrt(k). Dilution: a 4.2 ha block keeps clearfell_gain_retained_wmc3 (Script 20) of a full local gain at
    # WMC3, so the full gain detectable is MDS / that share.
    from scipy.stats import norm as _norm
    OUT_10A_17 = DIR_10 / "10a_17_trial_detectable_step.csv"
    _z = float(_norm.ppf(0.975) + _norm.ppf(0.80))
    def _trial_noise(end):
        """Residual SD, lag-1 and between-well correlation of the single-pair fits over PRE_FELL_START..end.
        Before the April 2015 scrape the scrape covariate is all zero and is left out of the fit."""
        res = {}
        for _w in IMPACT_WELLS + EDGE_WELLS:
            if _w not in wells.columns:
                continue
            _dft = build_ancova_frame(wells, climate, [_w], list(FOREST_CONTROL_WELLS), well_locations,
                                      lambda_m=SCRAPING_DECAY_LAMBDA, control_label='Forest', zone_label='Impact')
            if _dft is None:
                continue
            _pre = _dft[_dft.index < end]
            if len(_pre) < 24:
                continue
            cols = [np.ones(len(_pre)), _pre['cwb_c'].values]
            if np.ptp(_pre['D_scrape'].values) > 0:
                cols.append(_pre['D_scrape'].values)
            cols.append(_pre['months_since'].values)
            _f = ols_fit(_pre['baci_disp'].values, np.column_stack(cols))
            res[_w] = pd.Series(_f['resid'], index=_pre.index)
        if not res:
            return None
        sig = float(np.median([r.std(ddof=4) for r in res.values()]))
        phi = float(np.median([r.asfreq('MS').autocorr(1) for r in res.values()]))
        R = pd.DataFrame(res)
        pairs = []
        for _i, _a in enumerate(R.columns):
            for _b in R.columns[_i + 1:]:
                _c = R[[_a, _b]].dropna()
                if len(_c) >= 24:
                    pairs.append(float(np.corrcoef(_c[_a], _c[_b])[0, 1]))
        return dict(sig=sig, phi=phi, rho=float(np.mean(pairs)) if pairs else np.nan, pairs=len(pairs),
                    wells=list(res), n_months=int(max(len(r) for r in res.values())))

    _NB = {'pre_felling': _trial_noise(CLEARFELL_DATE), 'pre_scrape': _trial_noise(SCRAPING_DATE)}
    _resid = _NB['pre_felling']
    if _resid:
        _sig, _phi, _rho = _resid['sig'], _resid['phi'], _resid['rho']
        _pairs = [None] * _resid['pairs']

        def _mds1(base_yr, after_yr, sig=None, phi=None):
            sig = _sig if sig is None else sig
            phi = _phi if phi is None else phi
            nb, na = int(12 * base_yr), int(12 * after_yr)
            i = np.arange(nb + na)
            X = np.column_stack([np.ones(nb + na), i / 12.0, (i >= nb).astype(float)])
            S = sig ** 2 * phi ** np.abs(i[:, None] - i[None, :])
            A = np.linalg.inv(X.T @ X)
            return float(np.sqrt((A @ X.T @ S @ X @ A)[2, 2]))

        try:
            _d20 = pd.read_csv(OUT_20_REPORT_NUMBERS)
            _share = float(_d20.loc[_d20['Parameter'] == 'clearfell_gain_retained_wmc3', 'Value'].iloc[0])
        except (FileNotFoundError, KeyError, ValueError, IndexError):
            _share = np.nan
            warn("20_report_numbers.csv has no clearfell_gain_retained_wmc3 -- full_gain_detectable_m left NaN")

        _rows = []
        for _after in (3, 5):
            for _base in range(2, 16):
                _se1 = _mds1(_base, _after)
                for _k in (1, 2, 3):
                    for _n in (1, 3, 5, 10):
                        _se = _se1 * np.sqrt(_rho + (1.0 - _rho) / _n) / np.sqrt(_k)
                        _rows.append(dict(baseline_years=_base, after_years=_after, blocks_k=_k, wells_n=_n,
                                          se_m=_se, mds_m=_z * _se, full_gain_detectable_m=_z * _se / _share))
        _T = pd.DataFrame(_rows)
        _T.to_csv(OUT_10A_17, index=False)
        saved(f"{OUT_10A_17.name} ({len(_T)} rows)")

        _wl = ', '.join(w.upper() for w in _resid['wells'])
        _cl = ', '.join(w.upper() for w in FOREST_CONTROL_WELLS)
        _how = (f"pre-felling {PRE_FELL_START:%Y-%m}..{(CLEARFELL_DATE - pd.DateOffset(months=1)):%Y-%m}, "
                f"each of {_wl} minus the mean of {_cl}; level + CWB + scrape covariate + free linear drift")
        rpt.add("trial_gap_resid_sd_m", _sig, unit="m", note=f"median residual SD; {_how}")
        rpt.add("trial_gap_resid_ar1", _phi, unit="", note=f"median lag-1 autocorrelation of the residuals; {_how}")
        rpt.add("trial_wells_resid_corr", _rho, unit="",
                note=f"mean pairwise correlation of the residuals over common months; {_how}")
        rpt.add("trial_wells_resid_pairs_n", len(_pairs), unit="pairs", note="well pairs behind trial_wells_resid_corr")
        _spec = "a 0.05 two-sided, power 0.8, AR(1) + free linear drift"
        _m1 = _z * _mds1(5, 3)
        for _n in (1, 3, 5, 10):
            _m = _m1 * np.sqrt(_rho + (1.0 - _rho) / _n)
            rpt.add(f"trial_mds_m_wells{_n}_base5_after3", _m, unit="m",
                    note=f"minimum detectable step, mean of {_n} well(s) in one block, 5-yr baseline, 3-yr after; {_spec}")
            rpt.add(f"trial_full_gain_detectable_m_wells{_n}", _m / _share, unit="m",
                    note=f"full local gain detectable with {_n} well(s) in a 4.2 ha block: MDS / "
                         f"clearfell_gain_retained_wmc3 ({_share:.3f})")
        _floor = _m1 * np.sqrt(_rho)
        rpt.add("trial_mds_floor_m_base5_after3", _floor, unit="m",
                note="MDS as wells per block grows without limit (the part the wells share, incl. the common "
                     "control mean's noise): MDS(1) x sqrt(rho)")
        for _tgt, _tag in ((0.10, "10"), (0.05, "05")):
            if np.isfinite(_floor) and _floor < _tgt:
                _nn = int(np.ceil((1.0 - _rho) / ((_tgt / _m1) ** 2 - _rho)))
                rpt.add(f"trial_wells_needed_mds{_tag}", max(_nn, 1), unit="wells",
                        note=f"wells in one block for MDS <= {_tgt:.2f} m at a 5-yr baseline, 3-yr after; {_spec}")
            else:
                rpt.add(f"trial_wells_needed_mds{_tag}", np.nan, unit="wells",
                        note=f"not reachable: the shared floor ({_floor:.3f} m) is above {_tgt:.2f} m")
            rpt.add(f"trial_blocks_needed_mds{_tag}_base5_after3", int(np.ceil((_m1 / _tgt) ** 2)), unit="blocks",
                    note=f"independent one-well blocks for MDS <= {_tgt:.2f} m at a 5-yr baseline, 3-yr after; {_spec}")
            for _k in (1, 2, 3):
                _ok = [b for b in range(2, 16) if _z * _mds1(b, 3) / np.sqrt(_k) <= _tgt]
                rpt.add(f"trial_baseline_years_mds{_tag}_after3_k{_k}", float(_ok[0]) if _ok else np.nan,
                        unit="years",
                        note=(f"shortest baseline (2-15 yr) for MDS <= {_tgt:.2f} m with {_k} one-well block(s)"
                              if _ok else f"not reachable within 15 years with {_k} one-well block(s)"))
        # 1.31.0 (J-39; Martin 2026-12-03 08:31Z "Yes, run it both ways"): the same noise on the months before the
        # April 2015 scrape only, where no scrape term is needed, and the headline figures on that basis.
        _ps = _NB['pre_scrape']
        if _ps:
            _howps = (f"pre-scrape {PRE_FELL_START:%Y-%m}..{(SCRAPING_DATE - pd.DateOffset(months=1)):%Y-%m} "
                      f"({_ps['n_months']} months), same pairs; level + CWB + free linear drift")
            rpt.add("trial_gap_resid_sd_m_prescrape", _ps['sig'], unit="m", note=f"median residual SD; {_howps}")
            rpt.add("trial_gap_resid_ar1_prescrape", _ps['phi'], unit="", note=f"median lag-1; {_howps}")
            rpt.add("trial_wells_resid_corr_prescrape", _ps['rho'], unit="",
                    note=f"mean pairwise correlation ({_ps['pairs']} pairs); {_howps}")
            _m1p = _z * _mds1(5, 3, _ps['sig'], _ps['phi'])
            for _n in (1, 10):
                rpt.add(f"trial_mds_m_wells{_n}_base5_after3_prescrape",
                        _m1p * np.sqrt(_ps['rho'] + (1.0 - _ps['rho']) / _n), unit="m",
                        note=f"as trial_mds_m_wells{_n}_base5_after3, noise from the pre-scrape months")
            rpt.add("trial_mds_floor_m_base5_after3_prescrape", _m1p * np.sqrt(_ps['rho']), unit="m",
                    note="as trial_mds_floor_m_base5_after3, noise from the pre-scrape months")
            for _tgt, _tag in ((0.10, "10"), (0.05, "05")):
                rpt.add(f"trial_blocks_needed_mds{_tag}_base5_after3_prescrape", int(np.ceil((_m1p / _tgt) ** 2)),
                        unit="blocks", note=f"as trial_blocks_needed_mds{_tag}_base5_after3, pre-scrape noise")

        # 1.31.0 (J-39; Martin 2026-12-03 08:30Z: "give the researchers the options"): the design table for
        # Paper 2 section 5.2.4 -- blocks x block size x baseline x after-period -> the step detectable at the wells
        # (one well per block) and the full felling effect that implies, on both noise bases. Block sizes are
        # Script 20's trial_block_area_ha_keep{50,80,90} (share 0.5/0.8/0.9 at the centre by construction) and
        # the 2017 compartment (clearfell_compartment_area_ha, clearfell_gain_retained_centre).
        OUT_10A_18 = DIR_10 / "10a_18_trial_design_table.csv"
        try:
            _p20 = pd.read_csv(OUT_20_REPORT_NUMBERS).set_index('Parameter')['Value']
            _sizes = [('2017', float(_p20['clearfell_compartment_area_ha']),
                       float(_p20['clearfell_gain_retained_centre']))]
            _sizes += [(f'keep{int(s * 100)}', float(_p20[f'trial_block_area_ha_keep{int(s * 100)}']), s)
                       for s in (0.5, 0.8, 0.9)]
        except (FileNotFoundError, KeyError, ValueError):
            _sizes = []
            warn("20_report_numbers.csv lacks the block-size rows -- 10a_18 written without block sizes")
        _drows = []
        for _basis, _nb in _NB.items():
            if not _nb:
                continue
            for _after in (3, 5, 10):
                for _base in range(2, 16):
                    _m = _z * _mds1(_base, _after, _nb['sig'], _nb['phi'])
                    for _k in range(1, 9):
                        _mk = _m / np.sqrt(_k)
                        for _lab, _ha, _sh in (_sizes or [('none', np.nan, np.nan)]):
                            _drows.append(dict(noise_basis=_basis, blocks_k=_k, block=_lab, block_area_ha=_ha,
                                               share_at_centre=_sh, baseline_years=_base, after_years=_after,
                                               mds_at_wells_m=_mk, full_effect_detectable_m=_mk / _sh))
        pd.DataFrame(_drows).to_csv(OUT_10A_18, index=False)
        saved(f"{OUT_10A_18.name} ({len(_drows)} rows)")
        # 1.33.0 (N07b; Martin 2026-12-10: "option 1, and add the scaled sentence"): the 2017 felling as it was --
        # one block, the clean baseline after the April 2015 scrape (2 yr), 3 yr after -- the total felling that
        # 0.10 m would take at the keep-80% block size, and the observed step scaled to a full block.
        if _sizes and _sizes[0][0] == '2017':
            _sh17 = _sizes[0][2]
            _nb17 = _NB.get('pre_felling')
            if _nb17:
                _m17 = _z * _mds1(2, 3, _nb17['sig'], _nb17['phi'])
                rpt.add("trial_2017_mds_m_base2_after3", _m17, unit="m",
                        note=f"the 2017 design: one block, 2-yr clean baseline (after the April 2015 scrape), 3-yr after; {_spec}")
                rpt.add("trial_2017_full_effect_m_base2_after3", _m17 / _sh17, unit="m",
                        note=f"full effect that design could detect: trial_2017_mds_m_base2_after3 / clearfell_gain_retained_centre ({_sh17:.3f})")
            _k80 = [h for lab, h, _ in _sizes if lab == 'keep80']
            if _k80:
                _nblk = int(np.ceil((_m1 / 0.10) ** 2))
                rpt.add("trial_total_area_ha_mds10_keep80", _nblk * _k80[0], unit="ha",
                        note=f"trial_blocks_needed_mds10_base5_after3 ({_nblk}) x trial_block_area_ha_keep80 ({_k80[0]:.1f} ha)")
            _rd = rpt.to_dataframe().set_index('Parameter')['Value']
            for _sfx, _src in (("", "ANCOVA_Forest_Impact_clearfell_step"),
                               ("_lo", "ANCOVA_Forest_Impact_clearfell_step_ci_lo_hac"),
                               ("_hi", "ANCOVA_Forest_Impact_clearfell_step_ci_hi_hac")):
                if _src in _rd.index:
                    rpt.add(f"trial_2017_observed_full_effect_m{_sfx}", float(pd.Series(_rd[_src]).iloc[0]) / _sh17, unit="m",
                            note=f"{_src} scaled to a full block: / clearfell_gain_retained_centre ({_sh17:.3f})")
    else:
        warn("trial detectable step skipped: no Impact/Edge well had a usable pre-felling frame")

    # 1.25.0 (T-209, D-333): the paired attribution test, read by the scenario rebuild and the documents
    paired_attribution(wells, climate, rpt, OUT_10A_PAIRED_ATTRIBUTION)
    n_saved = rpt.save(OUT_REPORT)
    saved(f"{OUT_REPORT.name} ({n_saved} rows)")

    # ============================================================================
    # CONSOLE SUMMARY
    # ============================================================================
    print("\n" + "=" * 72)
    print("ANCOVA-BACI SUMMARY")
    print("=" * 72)

    for zone_label in ZONES.keys():
        print(f"\n  {zone_label} zone:")
        print(f"  {'Control':<12} {'Step (mm)':>10} {'CI':>20} {'p':>10} {'R²':>6}")
        print(f"  {'-'*60}")
        for ctrl_label in CONTROLS.keys():
            key = (ctrl_label, zone_label)
            if key in results:
                fit = results[key]
                step_mm = fit['clearfell_step'] * 1000
                ci_mm = (fit['clearfell_ci'][0] * 1000, fit['clearfell_ci'][1] * 1000)
                print(f"  {ctrl_label:<12} {step_mm:>+10.0f} "
                      f"[{ci_mm[0]:>+7.0f}, {ci_mm[1]:>+7.0f}] "
                      f"{format_p(fit['clearfell_p']):>10} "
                      f"{fit['r2']:>6.3f}")

    print(f"\n  Scraping decay λ = {SCRAPING_DECAY_LAMBDA:.0f} m")
    print("=" * 72)
    print("Script 10a complete.\n")


if __name__ == "__main__":
    main()
