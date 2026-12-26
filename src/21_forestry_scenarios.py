"""
21_forestry_scenarios.py — Forest management scenario analysis for the Newborough Warren dune aquifer.
========================
Forest management scenario analysis for Newborough Warren coastal dune aquifer.

Produces two figures:
  OUT_21_HYDROGRAPH   — Synthetic mean-year hydrograph: the observed C4 Main Forest
                         cycle under the standing pine, with the control-differenced
                         clearfell step at the felled well (WMC3) added season by season
  OUT_21_DISTRIBUTIONS — Observed annual summer minimum depth distributions
                          by cluster and C4 phase (pre/post felling)

Method
------
Hydrograph figure:
  The figure draws the observed C4 mean monthly depth cycle and adds to it, season by
  season, the control-differenced clearfell step at the felled well (WMC3 against the
  Forest controls, Script 10a): the October-March step, the June-September step and, in
  April and May, the annual step, read at run time from 10a_report_numbers.csv by
  _init_baci_params(). The step is drawn at one drift model and is suggestive, not
  established; the figure's note gives the annual step's range across the drift and climate
  models (an inconclusive trial, D-357). No scenario is drawn as a line and none is carried
  to a C4 level, because C4's drainage coefficient beta_3 is not identified (D-333).

Scenarios (21_report_numbers.csv, 21_forestry_05/06):
  Each scenario's monthly forcing change,

      Δh(m) = β₁·(P_eff_scen(m) − P_eff_base(m))
            − (β₂_scen(m) − β₂_base)·PET(m)

  is carried to a sustained level through the group's beta_3
  (model_utils.sustained_monthly_response, since 1.13.0), as the climate projections are,
  at C3f only, where beta_3 is identified. A clearfell returns a share f of the canopy's
  interception as recharge (clearfell_common.clearfell_return_fraction(), f calibrated on
  the step at the felled well); a thinning returns f × config.THINNING_FRACTION, a share in
  proportion to the canopy removed (half assumed). Broadleaf conversion uses seasonally-varying
  β₂ to capture deciduous phenology: lower ET in winter (leaves off, Nov-Apr) and higher in
  summer (leaves on, May-Oct), combined with reduced annual interception
  (config.BROADLEAF_INTERCEPTION, a uniform annual average approximating a higher
  growing-season interception with zero winter interception, vs config.FOREST_INTERCEPTION
  for pine). The 12-month β₂ multiplier profile averages to canonical values from
  utils.config under the canonical Nov-Apr / May-Oct windows:
  BROADLEAF_B2_WINTER = 0.8817, BROADLEAF_B2_SUMMER = 1.0750.

Distribution figure:
  Violin/strip plot of observed annual summer minimum depths by cluster
  and phase, from January 2010 (D-347; 1.17.0, D-349 A17) on the fixed-effects group series. No modelling.

Inputs
------
  03_master_data.csv              — per-well SSM β coefficients and cluster
  01_climate.csv                  — monthly P and PET (RAF Valley)
  03_regional_averages_maod.csv   — cluster-mean maOD heads
  well_metadata.csv               — DEM and pipe top elevations
  Newborough_Cleaned_For_Model.csv — raw well depth data (for distributions)

Outputs
-------
  OUT_21_HYDROGRAPH      — 21_forestry_01_hydrograph.png
  OUT_21_HYDROGRAPH_CSV  — 21_forestry_01_hydrograph.csv (monthly depths +
                           trough/separation summary for the figure)
  OUT_21_DISTRIBUTIONS   — 21_forestry_02_distributions.png

Usage
-----
  python 21_forestry_scenarios.py [--preview]

References
----------
  Curreli et al. (2013) — ecological thresholds SD15b, SD16
  Freeman (2008)        — pine canopy interception (config.FOREST_INTERCEPTION);
                          broadleaf annual average (config.BROADLEAF_INTERCEPTION,
                          Komatsu et al. 2011 — zero winter interception assumed)
  Hollingham (2026)     — BACI clearfell result loaded from
                          10a_report_numbers.csv (ANCOVA Forest-control
                          Impact tier) at runtime; see _init_baci_params().
"""

__version__ = "1.19.4"  # 2026-12-26 (changelog 2026-12-26c; Martin 2026-12-26, approved draft Script21_thinning_refresh_draft_2026-12-26 C-1, C-2, C-6, C-9 and Q5): the thinning share is f * config.THINNING_FRACTION, not the literal f / 2.0 (0.5, no value moves); 21_forestry_05's legend reads "Thinning 50% (in proportion to canopy removed; half assumed)", was "(at most half)"; the thinning rows' note in 21_report_numbers.csv names f × THINNING_FRACTION, was "f/2 (an upper bound)"; the module and plot_hydrograph docstrings describe what the figure draws (the observed C4 cycle plus the step at WMC3 by season; scenarios as sustained levels at C3f; _init_baci_params). No key or value changes. Was "1.19.3"  # 2026-12-25 (changelog 2026-12-25l; Martin 2026-12-25: "Thinning effect depends on the canopy removed. Half seem arbitrary. We can assume half for modelling"): 21_forestry_01's annotation reads "thinning: a share in proportion to the canopy removed (half assumed)", was "thinning is at most half of it". Figure wording only; no row, key, value or output file changes. Was "1.19.2"  # 2026-12-25 (D-357 item 8, D-348; Martin, coordinator page 2026-12-25: "D-357 wording: Approve all, without the optional clauses"): 21_forestry_01's clearfell legend reads "step at the felled well on one drift model (suggestive, not established; not propagated to C4)"; its annotation adds the annual step's range over the drift and climate models, read from 10a_report_numbers.csv (Canopy_clim_Impact_ewma_3_12_post_step and ANCOVA_Forest_Impact_clearfell_step, the keys behind Paper 2's range fields), and says "estimated at", not "measured at"; the title and context lines use the D-348 names C4 Main Forest, C1 Lake Edge and C2 Dune. 21_forestry_05's title drops "(D-333)". Figures only; no row, key or value changes (the companion CSV keeps its series names). Was "1.19.1"  # 2026-12-24 (D-348 cluster labels; NRG coordinator, Paper 2 Figure 6 re-embed): the 21_forestry_05 title says "four clusters; the Western Dune split into open and forest", not "(five groups)"; its second line reads "each bar's own β₃ × Sy" (was "each group's β₃ × its Sy"). Wording only; no value, row or output file changes. Was "1.19.0"  # 2026-12-04 (D-357, J-41; Martin 2026-12-04 "A: two members (drift_free +0.108; no_drift +0.016, f not estimated)"): the clearfell anchor follows clearfell_common 1.19.0 - members drift_free and no_drift (annual only); rows and scenario bounds only for values that exist (was D-349 B3's three members, drift_fixed empty since D-354). Was "1.18.0"  # 2026-11-28 (Martin: the canopy return divides by (1 - F): a beta_1 fitted under canopy on gross rain is the open-ground beta_1 times (1 - F), so a change of interception from I0 to Is moves recharge by beta_1 P sP (I0 - Is)/(1 - I0)). Was "1.17.0"  # 2026-11-27 (D-349 A15, A17, B2, B3): the phase distributions start at RECORD_FIT_START on the fixed-effects group series (cluster_series.fixed_effect_series, D-202), phases named by date (no "post-felling" for groups with no felled well); the clearfell f calibrated on WMC3's own fit and named (Well = WMC3); the anchor range (drift free / drift fixed / drift-free DiD) carried through the C3f flux-sensitivity rows (era "anchor_<member>") and emitted (clearfell_anchor_step_m_anchor_*, clearfell_return_fraction_anchor_*); 21_forestry_05/06 bars a sustained storage change (scraping_common 1.16.0), column Delta_storage_sustained_mm; BETA3_UNIDENTIFIED_CLUSTERS from Script 48's rule; C4/C2 context DEMs from cluster-level wells, cycles from 2010. Was "1.16.0"  # 2026-11-27 (D-348): cluster member-mean summer-minimum series and the fallback cluster beta means from cluster-level wells; forest groups from FOREST_CIDS (levels stay at C3f, group 5, where beta_3 is identified); figure groups and text name C3o and C3f. Was "1.15.0"  # Hollingham (2026) - 2026-11-20 (T-209, D-333; changelog 2026-11-20b; Martin: "Both, flux as
#   sensitivity", thinning "at most half"). The clearfell is rebuilt on the observed BACI step: its headline is the
#   10a step at the felled well by season (clearfell_anchor_step_m*), drawn on the C4 hydrograph as a benchmark and
#   not carried to C4 (beta_3 not identified); its flux sensitivity returns a share f of the interception
#   (clearfell_return_fraction*, calibrated on the step through C3) and is carried to a level at C5 only
#   (scenario_flux_sensitivity_head_m / _storage_mm, central / lo / hi); thinning returns f/2, an upper bound. The
#   beta_2-multiplier values and their D-333 flags, status columns and count key are gone. No scenario level is
#   carried through 1/beta_3 at C4 (D-333): broadleaf levels are given at C5 only, the C5:C4 ratio retired.
# 1.14.1  # Hollingham (2026) - 2026-11-19 (J-16, changelog 2026-11-19f). The D-333 withdrawn-key count is
#   emitted as scenario_n_keys_withdrawn_d333_21: Scripts 09b, 19 and 21 each wrote the same name for their own
#   count (1, 11, 32), which number_ledger reads as one quantity with three values. Nothing reads the key.
# 1.14.0  # Hollingham (2026) - 2026-11-12 (D-333, J-9 phase 2b). The clearfell and 50 % thinning
#   scenarios take a beta_2 multiplier of single-well era refits (the Impact-tier beta_2 multiplier loader of clearfell_common, retired by T-209)
#   and are WITHDRAWN under D-333 pending T-209. No value changes: their 21_report_numbers rows (head shift, storage
#   change, C5:C4 ratio, hydrograph separations) get config.D333_WITHDRAWN_NOTE appended to the note, a count key
#   scenario_n_keys_withdrawn_d333 is written, one warn() names them, 21_forestry_01_hydrograph.csv (both blocks),
#   21_forestry_05 and 21_forestry_06 gain a `status` column ("withdrawn (D-333)" on those rows), and the figures'
#   legend entries say "withdrawn (D-333)" (21_forestry_05 legend moved outside the axes). Broadleaf (config.BROADLEAF_B2_MONTHLY_MULT) and the climate bars stay.
# 1.13.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.13.0  # Hollingham (2026) - 2026-10-04 (T-97, D-239; Martin: "approved"). The forestry scenarios
#   are anchored to the December 2017 felling: the canopy's draw takes the felled well's measured beta_2 change
#   (Impact tier net of the Climate controls, the Impact-tier beta_2 multiplier loader of clearfell_common, retired by T-209; thinning half;
#   broadleaf its monthly profile) and there is NO interception recharge term (P unchanged in every scenario) -
#   the felled well's beta_1 did not rise. Each scenario is the sustained LEVEL response (model_utils
#   .sustained_monthly_response on the cluster's beta_3), as the climate projections are (D-216), so the
#   hydrograph and the scenario_head_shift_m keys now carry a level, not a one-month perturbation.
# 1.12.0  # Hollingham (2026) - 2026-09-29. T-96: 21_report_numbers.csv also carries
#   scenario_water_equivalent_ratio_C5_to_C4 per scenario (annual), the C5:C4 ratio of the
#   water-equivalent gains report10 §5.5.2 quotes as "roughly 30% more". Emit-only.
# 1.11.0  # Hollingham (2026) - 2026-09-28. T-91: 21_report_numbers.csv also carries
#   the C4 synthetic-hydrograph separations report10 §5.7.4 quotes (Figure 21_forestry_01):
#   for each management scenario, the separation from the observed C4 baseline at the
#   baseline trough month and the largest Jun–Sep separation with its month (positive =
#   shallower), unrounded — the same quantities BLOCK 2 of 21_forestry_01_hydrograph.csv
#   carries to 4 d.p. plot_hydrograph() now returns them and emit_scenario_report_numbers()
#   takes them, so its call moves after the hydrograph plot. No plotted or CSV value changes.
# 1.10.0  # Hollingham (2026) - 2026-09-24. Conclusion 7's numbers get a source:
#   emit_scenario_report_numbers() writes 21_report_numbers.csv — for each scenario
#   (clearfell, 50 % thinning, broadleaf) × forest cluster (C4, C5) × season (annual,
#   winter Oct–Mar, summer Jun–Sep) the mean monthly head perturbation (m) and its
#   water-equivalent (mm/month, × the cluster's pipeline-params Sy), with the Sy used.
#   build_scenarios() takes a cluster (it was C4 only; the C5 head shifts §4.13.2
#   quoted had no live source). The broadleaf monthly β₂ multipliers move to
#   config.BROADLEAF_B2_MONTHLY_MULT (values unchanged). Martin 2026-09-24:
#   "conclusion 7 needs annual and summer figures. the BL complicates."
# 1.9.0  # Hollingham (2026) - 2026-09-21. The thinning scenario's 0.5 is
#   config.THINNING_FRACTION (value unchanged) so the documents' "50% thinning" traces.
# 1.8.0  # Hollingham (2026) - 2026-08-31. SUMMER_MONTHS now imported from config.SUMMER_MINIMUM_MONTHS.
#   Batch two of the seasonal-windows migration (D-100): the window's
#   MONTHS ARE UNCHANGED and the constant is asserted equal to the literal it
#   replaced, in value and in type, read mechanically out of git HEAD. No
#   committed value moves.
#
# v1.7.0  # 2026-08-29 — the three private copies of the scraping
#   dates now come from utils.config (D-084); FELL_DATE_21 keeps its value and
#   gains a note that it is the post-felling ERA BOUNDARY, not the felling date,
#   its previous comment having said "December 2017 clearfell" against a value of
#   2018-01-01. No value changes.
# v1.6.2  # 2026-08-21 — the BACI-zone violin (Figure 30) is
#   pinned to clearfell_common.CORE_TIERS, the published five-tier design,
#   rather than TIERS, which now also carries the far-field control tier.
#   Zone membership, the figure and 21_forestry_04 are unchanged.
#
# v1.6.1  # 2026-07-02 — 21_forestry_06 re-based to VOLUMETRIC.
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import argparse
import warnings
import numpy as np
import pandas as pd
import matplotlib

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.lines import Line2D

from utils.paths import (
    INT_MASTER_DATA, INT_CLIMATE, INT_CLUSTER_AVG_MAOD, INT_WELL_ELEVATIONS,
    INT_WELLS_CLEAN, INT_WELLS_EXTENDED, INT_WELLS_PROVENANCE, make_all_dirs,
    OUT_21_HYDROGRAPH, OUT_21_HYDROGRAPH_CSV, OUT_21_DISTRIBUTIONS,
    OUT_21_DISTRIBUTIONS_CSV, OUT_21_SCRAPING, OUT_21_SCRAPING_CSV,
    OUT_21_BACI_VIOLIN, OUT_21_BACI_CSV, OUT_21_SCENARIO_COMPARE,
    OUT_21_SCENARIO_CSV, OUT_10A_REPORT, OUT_10E_COEFF_SHIFTS,
    OUT_09C_SUMMER_MINIMA, OUT_21_REPORT_NUMBERS,
)
from utils.config import (
    THINNING_FRACTION,
    SUMMER_MINIMUM_MONTHS, WINTER_RECHARGE_MONTHS, BROADLEAF_B2_MONTHLY_MULT,
    CLUSTER_LABELS, FOREST_CIDS,
    BW_MODE, FOREST_INTERCEPTION, BROADLEAF_INTERCEPTION,
    REFERENCE_CUTOFF_DATE, CLUSTER_COLOURS as CONFIG_CLUSTER_COLOURS, SD15b,
    SD16, SD16_REC,
    SCRAPING_DATE_ISO as _SCRAPING_DATE_ISO,
    SCRAPING_DATE_2_ISO as _SCRAPING_DATE_2_ISO,
    RECORD_FIT_START,
)
from utils.model_utils import monthly_perturbation, sustained_monthly_response
from utils.cluster_series import fixed_effect_series   # 1.17.0 (D-349 A17, D-202)
from utils.report_numbers_utils import ReportNumbers


# ============================================================================
# OUTPUT PATHS
# ============================================================================

# ============================================================================
# CONSTANTS
# ============================================================================
# FOREST_INTERCEPTION, BROADLEAF_INTERCEPTION, SD15b, SD15b_REC, SD16,
# SD16_REC all imported from config.py.

# ── 1.15.0 (T-209, D-333): the clearfell's anchor and its flux sensitivity ─────
# The clearfell scenario's headline is the observed control-differenced BACI step at the felled well
# (Script 10a, Forest controls, HAC), by season, at the scale of the felled compartment. Its flux
# sensitivity returns a share f of the canopy's interception as recharge (f calibrated on that step through
# the felled well's own fit, clearfell_common.clearfell_return_fraction 1.18.0, D-349) and is carried to a level only
# where Model B's beta_3 is identified - C5, not C4 (D-333). Thinning returns f × THINNING_FRACTION.
CF_STEP = None       # {season: (step_m, ci_lo, ci_hi)}  - set by _init_baci_params()
CF_FRAC = None       # dict(f, f_lo, f_hi, basis, ...)
CF_RANGE = None      # 1.17.0 (D-349 B3): {anchor member: {"annual", "winter"}} (clearfell_common)
CF_FRAC_RANGE = None # 1.17.0 (D-349 B3): {anchor member: f}
# No clearfell level through 1/beta_3 at a group whose Model B beta_3 is not identified (D-333). 1.17.0: set by
# _init_baci_params() from Script 48's rule on 03_03 (scraping_common.beta3_identified_groups; C4 on the committed
# run), the rule 09b's bars use, instead of a typed tuple.
BETA3_UNIDENTIFIED_CLUSTERS = ("C4",)

def _fmt_step(v):
    """A step for a figure label: '≈ 0 m' when it rounds to zero at 2 dp."""
    return "≈ 0 m" if round(v, 2) == 0 else f"{v:+.2f} m".replace("-", "−")


def _init_baci_params():
    """Call once at runtime to read the clearfell anchor and its interception-return fraction."""
    global CF_STEP, CF_FRAC, CF_RANGE, CF_FRAC_RANGE, BETA3_UNIDENTIFIED_CLUSTERS
    from utils.clearfell_common import (load_clearfell_observed_step, clearfell_return_fraction,
                                        load_clearfell_anchor_range, clearfell_return_fraction_range)
    from utils.scraping_common import beta3_identified_groups
    CF_STEP = load_clearfell_observed_step()
    CF_FRAC = clearfell_return_fraction()
    CF_RANGE = load_clearfell_anchor_range()
    CF_FRAC_RANGE = clearfell_return_fraction_range()
    BETA3_UNIDENTIFIED_CLUSTERS = tuple(f"C{g}" for g, ok in sorted(beta3_identified_groups().items()) if not ok)


# Summer months (Jun-Sep inclusive, 1-based)
SUMMER_MONTHS = list(SUMMER_MINIMUM_MONTHS)
FELLING_DATE  = "2018-01-01"

MONTHS = ["Jan","Feb","Mar","Apr","May","Jun",
          "Jul","Aug","Sep","Oct","Nov","Dec"]

# Figure settings
FIG_DPI    = 300
FIG_FONT   = None  # use matplotlib default (DejaVu Sans); avoids Arial-not-found warnings

SCENARIO_COLOURS = {
    "Baseline (Corsican pine)":     CONFIG_CLUSTER_COLOURS[4],  # match C4 config
    "Full clearfell":               "#D73027",
    "50% thinning":                 "#F46D43",
    "Broadleaf conversion":         "#4DAC26",
}
SCENARIO_STYLES = {
    "Baseline (Corsican pine)":     "-",
    "Full clearfell":               "--",
    "50% thinning":                 "-.",
    "Broadleaf conversion":         ":",
}
SCENARIO_LW = {
    "Baseline (Corsican pine)":     2.5,
    "Full clearfell":               2.0,
    "50% thinning":                 2.0,
    "Broadleaf conversion":         2.2,
}

CLUSTER_COLOURS = {
    "C1\nEastern\nlake-buffer":          CONFIG_CLUSTER_COLOURS[1],
    "C2\nEastern\nmature dune":          CONFIG_CLUSTER_COLOURS[2],
    "C3\nWestern\nmature dune":          CONFIG_CLUSTER_COLOURS[3],
    "C4 Forest\npre-felling\n2005–17":   CONFIG_CLUSTER_COLOURS[4],
    "C4 Forest\npost-felling\n2018–25":  "#D55E00",
}


# ============================================================================
# DATA LOADING
# ============================================================================

def load_data():
    master  = pd.read_csv(INT_MASTER_DATA)
    elev    = pd.read_csv(INT_WELL_ELEVATIONS)
    reg     = pd.read_csv(INT_CLUSTER_AVG_MAOD,
                          parse_dates=["Date"]).set_index("Date")
    climate = pd.read_csv(INT_CLIMATE, parse_dates=["Date"]).set_index("Date")

    master["well"]  = master["Name_Original"].str.lower().str.replace(" ", "")
    # INT_WELL_ELEVATIONS has Name_norm already; also derive "well" for compat
    elev["well"]    = elev["Name"].str.lower().str.replace(" ", "")

    return master, elev, reg, climate


def load_raw_well_data():
    """Load well depth data from 01_wells_clean.csv (pipeline output).

    Switched from Newborough_Cleaned_For_Model.csv to ensure the most
    up-to-date quality-controlled data is used, including 2025 field
    readings that were not present in the original raw input file.

    Returns (df, dates, well_names) in a format compatible with all
    downstream functions via get_well_monthly().
    """
    df_main = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    df_main.columns = df_main.columns.str.strip().str.lower().str.replace(" ", "")
    if INT_WELLS_EXTENDED.exists():
        df_ext = pd.read_csv(INT_WELLS_EXTENDED, index_col=0, parse_dates=True)
        df_ext.columns = df_ext.columns.str.strip().str.lower().str.replace(" ", "")
        new_cols = [c for c in df_ext.columns if c not in df_main.columns]
        df = pd.concat([df_main, df_ext[new_cols]], axis=1, sort=False)
    else:
        df = df_main
    dates      = df.index
    well_names = df.columns.values
    return df, dates, well_names


def get_well_monthly(w, df, dates, well_names):
    """Return monthly-resampled depth series for a single well.

    Handles both the old raw-file format (df is a 2D array with well
    names in column 0) and the new clean-file format (df is a DataFrame
    with well names as columns).
    """
    if isinstance(df, pd.DataFrame) and w in df.columns:
        return df[w].dropna().resample("MS").mean()
    # Legacy fallback for old raw format
    row = [i for i, n in enumerate(well_names) if n == w]
    if not row:
        return None
    d = pd.to_numeric(df.iloc[row[0] + 2, 1:], errors="coerce").values
    return pd.Series(d, index=dates).dropna().resample("MS").mean()


def get_maod(w, df, dates, well_names, elev):
    """Convert level to maOD: maOD = ground_elev_m + level (ground-referenced)."""
    raw = get_well_monthly(w, df, dates, well_names)
    g   = elev[elev["well"] == w]["ground_elev_m"]
    if raw is None or g.empty:
        return None
    return g.values[0] + raw


def _cluster_level_master(master):
    """D-348: the master rows a cluster-level quantity uses (In_Cluster_Level; boundary and set-aside out)."""
    from utils.cluster_series import in_cluster_level
    return master[in_cluster_level(master)]


def cluster_summer_mins(cl, master, df, dates, well_names, elev,
                        pre_post="all"):
    """
    Return array of annual summer minimum depths below ground for a cluster.
    pre_post: 'all', 'pre' (before FELLING_DATE), 'post' (after).
    D-348: over its cluster-level wells. 1.17.0 (D-349 A17): from RECORD_FIT_START, on the fixed-effects
    group series (D-202), through _wells_summer_mins.
    """
    _m = _cluster_level_master(master)
    wells = _m[pd.to_numeric(_m["Cluster"], errors="coerce") == cl]["well"].tolist()
    return _wells_summer_mins(wells, df, dates, well_names, elev, master,
                              start=(FELLING_DATE if pre_post == "post" else None),
                              end=(FELLING_DATE if pre_post == "pre" else None))


# ============================================================================
# SCENARIO COMPUTATION
# ============================================================================


def build_scenarios(master, climate, cluster="C4", frac=None):
    """Build scenario monthly head perturbations for a forest cluster (C4 by
    default — the hydrograph figure; C5 = C3f, D-348, for the report numbers).

    Reads β coefficients from pipeline_scenario_params.csv (single source
    of truth) with fallback to 03_master_data.csv for backward compatibility.
    Monthly climate is always computed from the climate CSV (pipeline params
    only stores summer means).
    """
    cid = int(cluster[1])
    master = _cluster_level_master(master)   # D-348: the fallback cluster mean over cluster-level wells
    # ── β coefficients: prefer pipeline params ────────────────────────────
    try:
        from utils.pipeline_params import load_params
        _p = load_params(warn_defaults=False)
        cp = _p["clusters"][cluster]
        b1, b2, b3 = cp["b1"], cp["b2"], cp["b3"]
        print(f"  {cluster} scenario β from pipeline params: "
              f"β₁={b1:.4f}  β₂={b2:.4f}  β₃={b3:.4f}")
    except Exception:
        b1 = master[master["Cluster"] == cid]["beta_1_recharge"].mean()
        b2 = master[master["Cluster"] == cid]["beta_2_atmospheric_draw"].mean()
        b3 = master[master["Cluster"] == cid]["beta_3_drainage"].mean()
        print(f"  {cluster} scenario β from master CSV (fallback): "
              f"β₁={b1:.4f}  β₂={b2:.4f}  β₃={b3:.4f}")

    # ── Monthly climate (full 12-month profile needed for perturbation) ───
    clim = climate.loc["2005-04-01":REFERENCE_CUTOFF_DATE].copy()
    monthly_P   = clim.groupby(clim.index.month)["P_m"].mean().values
    monthly_PET = clim.groupby(clim.index.month)["PET"].mean().values

    # 1.18.0 (Martin 2026-11-28): the forest group's beta_1 is fitted on gross rain, so it is the open-ground beta_1
    # times (1 - F); applied to throughfall below it is divided by (1 - F), so the canopy's return is b1 P F share/(1 - F).
    b1_tf = b1 / (1 - FOREST_INTERCEPTION)   # the throughfall-basis beta_1; b1 itself is returned unchanged
    # P_eff under the pine; broadleaf keeps it (no interception recharge, D-239)
    P_base = monthly_P * (1 - FOREST_INTERCEPTION)
    b2_flat = np.full(12, b2)

    # Broadleaf: deciduous phenology — lower ET Nov-Apr (leaves off),
    # higher ET May-Oct (leaves on, full LAI). The 12-month profile below
    # averages to BROADLEAF_B2_WINTER=0.8817 over Nov-Apr and
    # BROADLEAF_B2_SUMMER=1.0750 over May-Oct (canonical config values).
    b2_bl = b2 * np.asarray(BROADLEAF_B2_MONTHLY_MULT, dtype=float)

    # 1.13.0 (T-97): each scenario's one-month forcing change, carried to its sustained level
    # (the periodic steady state on the cluster's beta_3), as the climate projections are (D-216).
    def _level(f12):
        return sustained_monthly_response(b3, np.asarray(f12, dtype=float))
    scenario_shifts = {"Baseline (Corsican pine)": np.zeros(12)}
    # 1.15.0 (T-209, D-333): no level is carried through 1/beta_3 at a cluster whose beta_3 is not identified
    # (C4) - for any scenario: there the clearfell is the observed step and the others are not quantified.
    # Clearfell flux sensitivity: a share f of the interception returned as recharge, draw unchanged; thinning f × THINNING_FRACTION.
    if cluster not in BETA3_UNIDENTIFIED_CLUSTERS:
        scenario_shifts["Broadleaf conversion"] = _level(monthly_perturbation(
            b1_tf, b2, b2_bl, P_base, P_base, monthly_PET))
        f = CF_FRAC["f"] if frac is None else float(frac)
        for name, share in (("Full clearfell", f), ("50% thinning", f * THINNING_FRACTION)):
            P_s = monthly_P * (1 - FOREST_INTERCEPTION * (1 - share))
            scenario_shifts[name] = _level(monthly_perturbation(b1_tf, b2, b2_flat, P_base, P_s, monthly_PET))

    return scenario_shifts, monthly_P, monthly_PET, b1, b2, b3


def emit_scenario_report_numbers(master, climate, hydro_separations=None):
    """
    The scenario numbers the report quotes (§4.13.2, the abstract, Conclusion 7),
    with a committed source at last: for each scenario × forest group (C4, C3f = key C5)
    × season, the mean monthly head perturbation (m, positive = shallower) and
    its water-equivalent (mm/month = head × Sy × 1000, the cluster's
    pipeline-params Sy). Seasons: annual (all twelve months), winter
    (WINTER_RECHARGE_MONTHS, Oct–Mar) and summer (SUMMER_MINIMUM_MONTHS,
    Jun–Sep). Broadleaf is the reason for the triplet — its β₂ varies by month
    (BROADLEAF_B2_MONTHLY_MULT), so its winter and summer responses have
    opposite signs and an annual figure alone hides the summer cost.

    The head shifts are the same series plot_hydrograph() draws for C4 (so the
    C4 annual clearfell value here equals the hydrograph-derived +0.041 m the
    report carries); the water-equivalents are those shifts × Sy, which is the
    conversion the documents used but never registered. 21_forestry_05 keeps
    its summer-flux definition (byte-identical with 09b by construction).
    """
    from utils.pipeline_params import load_params
    params = load_params(warn_defaults=False)
    rpt = ReportNumbers()
    seasons = {"annual": tuple(range(1, 13)),
               "winter": tuple(WINTER_RECHARGE_MONTHS),
               "summer": tuple(SUMMER_MINIMUM_MONTHS)}
    # 1.15.0 (T-209, D-333): the clearfell's headline is the observed step at the felled well (10a), carried
    # here so every scenario number reads from this file; its flux sensitivity, f, and the C5 levels follow.
    for season, (st, lo, hi) in CF_STEP.items():
        months = {"annual": "all months", "winter": "Oct-Mar", "summer": "Jun-Sep"}[season]
        for tag, v in (("", st), ("_ci_lo", lo), ("_ci_hi", hi)):
            rpt.add(f"clearfell_anchor_step_m{tag}", v, unit="m", well="WMC3", era=season,
                    note=f"the clearfell scenario's headline (D-333): the control-differenced BACI step at the felled "
                         f"well against the Forest controls, {months}"
                         + ("" if not tag else f", HAC 95% CI {'lower' if tag.endswith('lo') else 'upper'} bound")
                         + "; at the scale of the 4.2 ha compartment, not propagated (10a ANCOVA_Forest_Impact_clearfell_step*)")
    # 1.17.0 (D-349 B3): the anchor range - the central value depends on the drift model
    # 1.19.0 (D-357, J-41; Martin 2026-12-04 "A"): two members, drift_free and no_drift (annual only; its Oct-Mar
    # step and f are not estimated). A row is written only for a value that exists; no NaN rows.
    from utils.clearfell_common import CLEARFELL_ANCHORS, CLEARFELL_ANCHOR_LABELS
    for m in CLEARFELL_ANCHORS:
        if m == "drift_free":
            continue
        _ne = "" if np.isfinite(CF_FRAC_RANGE[m]) else ("; its Oct-Mar step and return fraction are not estimated "
                                                        "(D-357), so the scenarios keep f from the drift-free member")
        for season in ("annual", "winter"):
            if not np.isfinite(CF_RANGE[m][season]):
                continue
            rpt.add(f"clearfell_anchor_step_m_anchor_{m}", CF_RANGE[m][season], unit="m", well="WMC3", era=season,
                    note=f"the clearfell anchor's {m} member (D-357): {CLEARFELL_ANCHOR_LABELS[m]}; "
                         f"{'all months' if season == 'annual' else 'Oct-Mar'} ({CF_RANGE[m]['keys'][0 if season == 'annual' else 1]}); "
                         "the headline clearfell_anchor_step_m is the drift-free member; the record cannot choose "
                         f"between them (an inconclusive trial){_ne}")
    # 1.17.0 (D-349 A15): calibrated on WMC3's own fit, named in Well and the note (was the C3o centroid)
    for tag, k in (("", "f"), ("_lo", "f_lo"), ("_hi", "f_hi")):
        rpt.add(f"clearfell_return_fraction{tag}", CF_FRAC[k], unit="-", well=CF_FRAC["basis"],
                note="flux sensitivity: share of the canopy interception returned as recharge that reproduces the "
                     f"observed Oct-Mar step at WMC3 through {CF_FRAC['basis_note']}; anchor drift free"
                     + ("" if not tag else f" (from the step's HAC {'lower' if tag == '_lo' else 'upper'} bound, floored at 0)"))
    for m in CLEARFELL_ANCHORS:
        if m != "drift_free" and np.isfinite(CF_FRAC_RANGE[m]):   # 1.19.0 (D-357): no row for an f not estimated
            rpt.add(f"clearfell_return_fraction_anchor_{m}", CF_FRAC_RANGE[m], unit="-", well=CF_FRAC["basis"],
                    note=f"as clearfell_return_fraction, calibrated on the anchor's {m} member: "
                         f"{CLEARFELL_ANCHOR_LABELS[m]} (D-357)")
    rpt.add("clearfell_full_return_winter_m", CF_FRAC["full_return_winter_m"], unit="m", well=CF_FRAC["basis"],
            note=f"sustained Oct-Mar level response to returning all the interception (f = 1) through "
                 f"{CF_FRAC['basis_note']}; f = observed winter step / this")

    names = {"Full clearfell": "clearfell", "50% thinning": "thinning_50pct",
             "Broadleaf conversion": "broadleaf"}
    print("  Scenario head shifts and water-equivalents (mean monthly, m / mm w.e. per month):")
    we = {}   # (cluster, scenario key, season) -> mm, for the C5:C4 broadleaf ratio (T-96)
    for cluster in [f"C{c}" for c in FOREST_CIDS]:   # C4 and C5 (D-348: C5 = C3f, where beta_3 is identified)
        sy = float(params["clusters"][cluster]["Sy"])
        label = CLUSTER_LABELS.get(int(cluster[1]), cluster)
        rpt.add("scenario_sy_used", sy, unit="-", well=label,
                note="specific yield the water-equivalent conversion uses (pipeline_scenario_params.csv)")
        bounds = {"central": None}
        if cluster not in BETA3_UNIDENTIFIED_CLUSTERS:
            bounds.update(lo=CF_FRAC["f_lo"], hi=CF_FRAC["f_hi"])
            # 1.17.0 (D-349 B3): the anchor range's other members; 1.19.0 (D-357): only those whose f is estimated
            bounds.update({f"anchor_{m}": CF_FRAC_RANGE[m] for m in CF_FRAC_RANGE
                           if m != "drift_free" and np.isfinite(CF_FRAC_RANGE[m])})
        for bound, frac in bounds.items():
            shifts, _, _, _, _, _ = build_scenarios(master, climate, cluster=cluster, frac=frac)
            for scen, key in names.items():
                if scen not in shifts or (key == "broadleaf" and bound != "central"):
                    continue
                arr = np.asarray(shifts[scen], dtype=float)
                for season, months in seasons.items():
                    head = float(np.mean(arr[[m - 1 for m in months]]))
                    if key == "broadleaf":
                        k_head, k_store = "scenario_head_shift_m", "scenario_storage_change_mm"
                        era = f"{key} · {season}"
                        why = "mean sustained level response (1.13.0, D-239), positive = shallower"
                    else:
                        # 1.15.0 (T-209): new keys, so no citation of the withdrawn multiplier values keeps its meaning
                        k_head, k_store = "scenario_flux_sensitivity_head_m", "scenario_flux_sensitivity_storage_mm"
                        era = f"{key} · {season} · {bound}"
                        why = ("flux sensitivity (T-209): sustained level response to returning "
                               + ("f" if key == "clearfell" else "f × THINNING_FRACTION (a share in proportion to the canopy removed; "
                                  f"{THINNING_FRACTION:g} assumed)")
                               + f" of the interception ({bound}); positive = shallower. The form spreads the gain "
                                 "over the year; the observed step is Oct-Mar only")
                    rpt.add(k_head, head, unit="m", well=label, era=era,
                            note=f"{why}; months {','.join(str(m) for m in months)}")
                    rpt.add(k_store, head * sy * 1000.0, unit="mm", well=label, era=era,
                            note=f"sustained level × Sy ({sy:.3f}) × 1000: the change in stored water")
                    we[(cluster, key, season, bound)] = head * sy * 1000.0
                    if season == "annual":
                        print(f"    {label:22s} {key:15s} {bound:7s} {season:6s}  {head:+.3f} m")
        if cluster in BETA3_UNIDENTIFIED_CLUSTERS:
            print(f"    {label:22s} scenario levels: not quantified (beta_3 not identified, D-333)")
    # T-91: C4 synthetic-hydrograph separations (report10 §5.7.4), scenario series only, unrounded.
    for sep in (hydro_separations or []):
        key = names.get(sep["series"], sep["series"])
        rpt.add("hydrograph_sep_at_baseline_trough_m", sep["sep_at_base_trough_m"],
                unit="m", well="C4", era=key,
                note=f"separation from the observed C4 baseline at the baseline trough "
                     f"month ({sep['base_trough_month']}), positive = shallower "
                     "(21_forestry_01_hydrograph.csv BLOCK 2)")
        rpt.add("hydrograph_max_summer_separation_m", sep["max_summer_sep_m"],
                unit="m", well="C4", era=key,
                note=f"largest-magnitude Jun-Sep separation from the observed C4 "
                     f"baseline, in {sep['max_summer_month']}; positive = shallower, "
                     "negative = deeper (21_forestry_01_hydrograph.csv BLOCK 2)")
        rpt.add("hydrograph_max_summer_separation_month", sep["max_summer_month"],
                unit="", well="C4", era=key,
                note="month of hydrograph_max_summer_separation_m")
    n = rpt.save(OUT_21_REPORT_NUMBERS)
    print(f"  Saved → {OUT_21_REPORT_NUMBERS.name} ({n} rows)")


def get_observed_seasonal_cycle(reg, elev, master):
    """
    Return observed C4 mean monthly depth below ground from regional averages.
    """
    _m = _cluster_level_master(master)   # 1.17.0 (D-349): the cluster-level wells the centroid is built on
    c4_wells = _m[pd.to_numeric(_m["Cluster"], errors="coerce") == 4]["well"].tolist()
    c4_dem   = np.mean([
        elev[elev["well"] == w]["ground_elev_m"].values[0]
        for w in c4_wells
        if not elev[elev["well"] == w].empty
    ])
    depth_c4    = c4_dem - reg["C4"].dropna()
    depth_c4    = depth_c4[depth_c4.index >= PHASE_START]   # 1.17.0 (D-349): D-347's window
    obs_monthly = depth_c4.groupby(depth_c4.index.month).mean().values  # 12 vals
    return obs_monthly, c4_dem


def get_cluster_obs_cycle(cl, reg, elev, master):
    """Observed mean monthly depth for C1 or C2 (for context lines)."""
    _m = _cluster_level_master(master)   # 1.17.0 (D-349, item 10): C2's DEM mean without CEH10, D38, T41A
    wells = _m[pd.to_numeric(_m["Cluster"], errors="coerce") == cl]["well"].tolist()
    dem   = np.mean([
        elev[elev["well"] == w]["ground_elev_m"].values[0]
        for w in wells
        if not elev[elev["well"] == w].empty
    ])
    depth = dem - reg[f"C{cl}"].dropna()
    depth = depth[depth.index >= PHASE_START]   # 1.17.0 (D-349): D-347's window
    return depth.groupby(depth.index.month).mean().values


# ============================================================================
# FIGURE 1 — SYNTHETIC HYDROGRAPH
# ============================================================================

def plot_hydrograph(scenario_shifts, obs_monthly, monthly_P, monthly_PET,
                    obs_c1, obs_c2, dpi=FIG_DPI):
    """
    Synthetic mean-year hydrograph for C4: the observed C4 cycle under the standing pine, with the
    control-differenced clearfell step at the felled well (WMC3) added season by season (positive
    step = shallower); the annual step's range over the drift and climate models goes in the note.
    No scenario is carried to a C4 level (beta_3 not identified, D-333). C1 and C2 observed cycles
    shown for ecological context.
    """
    # Apply shifts to observed seasonal cycle
    depths = {
        name: obs_monthly - shift
        for name, shift in scenario_shifts.items()
    }

    # 1.15.0 (T-209, D-333): the clearfell benchmark is the observed step at the felled well, by season
    # (Oct-Mar winter step, Jun-Sep summer step, Apr-May the annual step); positive step = shallower.
    anchor_step = np.array([CF_STEP["winter"][0] if m in WINTER_RECHARGE_MONTHS
                            else CF_STEP["summer"][0] if m in SUMMER_MINIMUM_MONTHS
                            else CF_STEP["annual"][0] for m in range(1, 13)])
    anchor = obs_monthly - anchor_step
    baci_annual = obs_monthly - CF_STEP["annual"][0]

    x    = np.arange(1, 13)
    YMIN = 0.35
    # Compute YMAX dynamically so the BACI benchmark line isn't clipped
    all_depths = list(depths.values()) + [anchor, baci_annual]
    if obs_c1 is not None:
        all_depths.append(obs_c1)
    if obs_c2 is not None:
        all_depths.append(obs_c2)
    data_max = max(np.nanmax(d) for d in all_depths)
    YMAX = max(1.45, round(data_max + 0.15, 1))  # at least 1.45, with 0.15 m padding

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11, 10), facecolor="white",
        gridspec_kw={"height_ratios": [3, 1]})

    # ── Ecological zone shading ───────────────────────────────────────────────
    for ylo, yhi, col in [
        ( 0.00, SD15b,     "#a8d8a8"),
        ( SD15b, SD16,     "#ffffb2"),
        ( SD16,  SD16_REC, "#fd8d3c"),
        ( SD16_REC, YMAX,  "#f4c2a1"),
    ]:
        ax1.axhspan(max(ylo, YMIN), min(yhi, YMAX),
                    alpha=0.18, color=col, zorder=0)

    # Zone labels
    below_rec_y = SD16_REC + (YMAX - SD16_REC) * 0.55   # mid-point of bottom zone
    for y, lbl in [(0.48, "SD15b wet slack"), (0.80, "SD16 dry slack"),
                   (1.09, "SD16 recovery"),   (below_rec_y, "Below recovery")]:
        if YMIN < y < YMAX:
            ax1.text(0.62, y, lbl, fontsize=6.5, color="dimgrey",
                     va="center", style="italic")

    # Threshold lines
    for thresh, lbl, col in [
        (SD15b,    f"SD15b  {SD15b} m",    "#005fa3"),
        (SD16,     f"SD16  {SD16} m",      "#a30000"),
        (SD16_REC, "SD16 recovery",        "#4a0000"),
    ]:
        ax1.axhline(thresh, color=col, lw=0.9, ls="--", alpha=0.85, zorder=1)
        ax1.text(12.25, thresh, lbl, fontsize=7, color=col, va="center")

    # Clearfell anchor band - the observed step at the felled well against the C4 baseline
    ax1.fill_between(x, obs_monthly, np.clip(anchor, YMIN, YMAX),
                     color="#D73027", alpha=0.08, zorder=2)
    ax1.plot(x, np.clip(anchor, YMIN, YMAX),
             color="#D73027", lw=1.6, ls=(0, (3, 1, 1, 1)), alpha=0.8, zorder=3,
             label="Clearfell: step at the felled well on one drift model (suggestive, not established; not propagated to C4)")

    # C1 and C2 observed for ecological context
    for obs_cl, lbl, col in [(obs_c1, "C1 Lake Edge (observed)", "#aaa"),   # 1.19.2 (D-348): plot labels only; CSV series names unchanged
                              (obs_c2, "C2 Dune (observed)",  "#666")]:
        ax1.plot(x, np.clip(obs_cl, YMIN, YMAX),
                 color=col, lw=1.0, ls="--", alpha=0.6, zorder=2,
                 label=lbl)

    # Scenario lines
    for name, d in depths.items():
        ax1.plot(x, d, color=SCENARIO_COLOURS[name],
                 lw=SCENARIO_LW[name], ls=SCENARIO_STYLES[name],
                 zorder=4, label=name)

    # Summer shading
    ax1.axvspan(5.5, 9.5, alpha=0.07, color="orange", zorder=0)
    ax1.text(7.5, YMAX - 0.05, "Summer\nwindow", fontsize=7.5,
             ha="center", color="darkorange", alpha=0.9)

    ax1.set_xlim(0.5, 13.8)
    ax1.set_ylim(YMAX, YMIN)   # inverted
    ax1.set_xticks(x)
    ax1.set_xticklabels(MONTHS, fontsize=9)
    ax1.set_ylabel("Depth below ground surface (m)", fontsize=10,
                   )
    ax1.set_title(
        "C4 Main Forest — Synthetic Mean-Year Hydrograph\n"   # 1.19.2 (D-348): was "C4 Forest Cluster"
        "Forest Management Scenarios  |  Newborough Warren 2005–2026  |  "
        "Ecological thresholds: Curreli et al. (2013)",
        fontsize=10, fontweight="bold")
    ax1.legend(loc="upper left", fontsize=7.5, framealpha=0.92, ncol=3)
    ax1.grid(axis="y", alpha=0.25, lw=0.5)

    # 1.19.2 (D-357 item 8): the range over the drift and climate models, from the keys behind Paper 2's range
    # fields (10a_19 climate-covariate step; the ANCOVA Forest-control step), read here, never typed.
    _rn10a = pd.read_csv(OUT_10A_REPORT)
    _cf_rng = []
    for _k in ("Canopy_clim_Impact_ewma_3_12_post_step", "ANCOVA_Forest_Impact_clearfell_step"):
        _hit = _rn10a.loc[_rn10a["Parameter"] == _k, "Value"]
        if _hit.empty:
            raise KeyError(f"{_k} not in {OUT_10A_REPORT.name} - run Script 10a")
        _cf_rng.append(float(_hit.iloc[0]))
    _cf_lo, _cf_hi = (f"{v:+.3f}".replace("-", "\u2212") for v in (min(_cf_rng), max(_cf_rng)))
    ax1.annotate(
        "Clearfell: the control-differenced step at the felled well (WMC3 against the Forest controls),\n"
        f"Oct-Mar {_fmt_step(CF_STEP['winter'][0])}, Jun-Sep {_fmt_step(CF_STEP['summer'][0])}, drawn on the observed C4 cycle.\n"
        f"On the drift and climate models the annual step lies between {_cf_lo} and {_cf_hi} m:\n"
        "the trial is inconclusive. It is estimated at the scale of the 4.2 ha compartment;\n"
        "thinning: a share in proportion to the canopy removed (half assumed).\n"   # 1.19.3 (2026-12-25l)
        "No scenario is carried to a C4 level: its drainage coefficient is not identified\n"
        "(broadleaf and the flux sensitivities are given at C3f).\n"
        "C1 and C2 unaffected by any forest management scenario.",
        xy=(0.02, 0.03), xycoords="axes fraction", fontsize=7.0,
        color="dimgrey",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", alpha=0.88))

    # ── Climate forcing panel ─────────────────────────────────────────────────
    width = 0.35
    _p_hatch = "" if not BW_MODE else ""
    _pet_hatch = "" if not BW_MODE else "///"
    _p_col = "steelblue" if not BW_MODE else "#555555"
    _pet_col = "tomato" if not BW_MODE else "#aaaaaa"
    ax2.bar(x - width/2, monthly_P  * 1000, width,
            color=_p_col, alpha=0.75, label="Mean P (mm)",
            hatch=_p_hatch, edgecolor="black", linewidth=0.5)
    ax2.bar(x + width/2, monthly_PET * 1000, width,
            color=_pet_col,    alpha=0.75, label="Mean PET (mm)",
            hatch=_pet_hatch, edgecolor="black", linewidth=0.5)
    ax2.axvspan(5.5, 9.5, alpha=0.07, color="orange")
    ax2.set_xlim(0.5, 13.8)
    ax2.set_xticks(x)
    ax2.set_xticklabels(MONTHS, fontsize=9)
    ax2.set_ylabel("mm / month", fontsize=9)
    ax2.set_title("Mean Monthly Climate Forcing — RAF Valley 2005–2026",
                  fontsize=9)
    ax2.legend(fontsize=8, loc="upper right")
    ax2.grid(axis="y", alpha=0.25, lw=0.5)

    fig.tight_layout(h_pad=2.5)
    render_figure(fig, OUT_21_HYDROGRAPH)
    plt.close(fig)
    saved(f"{OUT_21_HYDROGRAPH.name}")

    # ── Companion CSV — the values plotted on Figure 21_forestry_01 ───────────
    # Emitted so the report (§5.7.4) can cite the synthetic-hydrograph
    # separations from a canonical pipeline output rather than an eyeball
    # read of the PNG.  Tidy long format: one row per (Series, Month).
    #   Series_type = "scenario"  — the four management-scenario hydrographs
    #                 "benchmark" — the BACI-observed benchmark lines
    #                 "observed"  — observed C4 baseline cycle and C1/C2 context
    # Depth_m is depth below ground (positive, deeper = larger), exactly the
    # value plotted.  The benchmark rows store the UN-clipped depth (the plot
    # clips only for display); for "BACI summer benchmark" the non-summer
    # months equal the observed C4 baseline by construction.
    series = {}
    for name, d in depths.items():
        series[(name, "scenario")] = np.asarray(d, dtype=float)
    series[("Observed C4 baseline", "observed")] = np.asarray(obs_monthly,
                                                              dtype=float)
    series[("Clearfell observed step, annual", "benchmark")] = np.asarray(baci_annual, dtype=float)
    series[("Clearfell observed step, by season", "benchmark")] = np.asarray(anchor, dtype=float)
    if obs_c1 is not None:
        series[("C1 Eastern lake-buffer (observed)", "observed")] = \
            np.asarray(obs_c1, dtype=float)
    if obs_c2 is not None:
        series[("C2 Eastern mature dune (observed)", "observed")] = \
            np.asarray(obs_c2, dtype=float)

    rows = []
    for (name, stype), arr in series.items():
        for m in range(12):
            rows.append({
                "Series":      name,
                "Series_type": stype,
                "Month_num":   m + 1,
                "Month":       MONTHS[m],
                "Depth_m":     round(float(arr[m]), 4),
            })
    hydro_df = pd.DataFrame(rows)

    # Trough / separation summary.  A single "trough separation" is
    # ambiguous because the scenario shifts move the deepest month: the
    # observed C4 baseline troughs in one month, but a shifted scenario can
    # trough a month earlier.  To give §5.7.4 unambiguous, month-labelled
    # numbers, each series reports:
    #   - its own deepest month and depth (Trough_month / Trough_depth_m);
    #   - the separation from the observed C4 baseline measured at the
    #     BASELINE's trough month — a single consistent anchor across all
    #     series (Sep_vs_baseline_at_baseline_trough_m);
    #   - the maximum separation from baseline anywhere in the Jun–Sep
    #     summer window, with the month it occurs (Max_summer_separation_m /
    #     Max_summer_separation_month).
    # Separation sign: positive = shallower than the observed C4 baseline.
    base_arr = np.asarray(obs_monthly, dtype=float)
    base_trough_idx = int(np.nanargmax(base_arr))
    SUMMER_IDX = [5, 6, 7, 8]   # 0-based Jun, Jul, Aug, Sep
    trough_rows = []
    separations = []   # T-91: unrounded, scenario series, for 21_report_numbers.csv
    for (name, stype), arr in series.items():
        t_idx = int(np.nanargmax(arr))
        sep_series = base_arr - arr           # +ve = shallower than baseline
        sep_at_base_trough = float(sep_series[base_trough_idx])
        summer_seps = sep_series[SUMMER_IDX]
        # "Max" separation in the sense of largest absolute departure, so a
        # deeper-than-baseline scenario (broadleaf) reports its true sign.
        k = int(np.nanargmax(np.abs(summer_seps)))
        max_summer_idx = SUMMER_IDX[k]
        trough_rows.append({
            "Series":            name,
            "Series_type":       stype,
            "Trough_month":      MONTHS[t_idx],
            "Trough_month_num":  t_idx + 1,
            "Trough_depth_m":    round(float(arr[t_idx]), 4),
            "Sep_vs_baseline_at_baseline_trough_m":
                round(sep_at_base_trough, 4),
            "Max_summer_separation_m":
                round(float(summer_seps[k]), 4),
            "Max_summer_separation_month": MONTHS[max_summer_idx],
        })
        if stype == "scenario":
            separations.append({
                "series": name,
                "base_trough_month": MONTHS[base_trough_idx],
                "sep_at_base_trough_m": sep_at_base_trough,
                "max_summer_sep_m": float(summer_seps[k]),
                "max_summer_month": MONTHS[max_summer_idx],
            })
    trough_df = pd.DataFrame(trough_rows)

    # Write both blocks to one CSV: the 12-month long table, then a blank
    # line, then the trough summary, each with its own header.
    with open(OUT_21_HYDROGRAPH_CSV, "w", newline="") as fh:
        fh.write("# C4 synthetic mean-year hydrograph — values plotted on "
                 "21_forestry_01_hydrograph.png\n")
        fh.write("# Depth_m: depth below ground (m, positive = deeper). "
                 "Source: Script 21 plot_hydrograph().\n")
        fh.write(f"# Observed C4 baseline trough month: "
                 f"{MONTHS[base_trough_idx]}.\n")
        fh.write("# Separation sign: positive = shallower than the observed "
                 "C4 baseline.\n")
        fh.write("# BLOCK 1 — monthly depths (long format)\n")
        hydro_df.to_csv(fh, index=False)
        fh.write("\n# BLOCK 2 — trough / separation summary. "
                 "Sep_vs_baseline_at_baseline_trough_m anchors all series "
                 "at the baseline trough month; Max_summer_separation_m is "
                 "the largest Jun-Sep departure from baseline.\n")
        trough_df.to_csv(fh, index=False)
    saved(f"{OUT_21_HYDROGRAPH_CSV.name}")

    # Print summary table
    print("\n  === Monthly depth below ground — scenario summary (m) ===")
    print(f"  {'Month':<5}", end="")
    for name in scenario_shifts:
        print(f"  {name[:14]:<14}", end="")
    print(f"  {'Observed':>8}")
    for m in range(12):
        print(f"  {MONTHS[m]:<5}", end="")
        for name, d in depths.items():
            print(f"  {d[m]:>14.3f}", end="")
        print(f"  {obs_monthly[m]:>8.3f}")

    print("\n  === Summer minimum (Aug, m below ground) ===")
    for name, d in depths.items():
        shift = obs_monthly[7] - d[7]
        print(f"  {name:<30}: {d[7]:.3f}  (shift vs baseline: {shift:>+.3f} m)")
    print(f"  {'Clearfell observed step, Aug':<30}: {anchor[7]:.3f}")
    return separations


# ============================================================================
# FIGURE 2 — SUMMER MINIMA DISTRIBUTIONS
# Five-group three-phase violin/strip plot
# Groups (spatial order, open warren → forest):
#   C1, C2, C3-interior, C3-adjacent, C4
# Phases: pre-scrape (2005–14), scraping era (2015–17), post-felling (2018+)
# C3 split at 550 m from C4 centroid — adjacent wells may show management signal
# ============================================================================

# C3 well lists — split by proximity to C4 centroid
SCRAPE_DATE  = _SCRAPING_DATE_ISO   # April 2015 scraping (utils.config, D-084)

# NOT the felling date, despite the name. This is the POST-FELLING ERA BOUNDARY,
# placed at 2018-01-01 so that summers (Jun-Sep) fall cleanly into exactly one
# BACI phase - see _phase_year_range(). The clearfell itself is 2017-12-01
# (config.CLEARFELL_DATE_ISO). The comment here read "December 2017 clearfell"
# until 2026-08-29, which described the event rather than the constant and made
# a deliberate modelling choice look like a wrong date. Value unchanged.
FELL_DATE_21 = "2018-01-01"   # post-felling era boundary; see note above


def _get_maod_monthly_21(w, df, dates, well_names, elev):
    """Return monthly maOD series for one well."""
    raw = get_well_monthly(w, df, dates, well_names)
    if raw is None:
        return None
    g = elev[elev["well"] == w]["ground_elev_m"]
    if g.empty:
        return None
    return g.values[0] + raw


# 1.17.0 (D-349 A17): the phases start in D-347's window. From 2005 the first phase was the 2005-09 high stand
# on a thin, growing network (C3f's 2006 was NW9 alone), and C4's "deepens" reversed sign (+0.16 m from 2005,
# -0.13 m from 2010).
PHASE_START = pd.Timestamp(RECORD_FIT_START)


def _wells_summer_mins(well_list, df, dates, well_names, elev,
                       master, start=None, end=None):
    """
    Return array of annual summer minimum depths (m below ground)
    for a list of wells over an optional date range.

    1.17.0 (D-349 A17): the group series is the fixed-effects series (cluster_series.fixed_effect_series, D-202)
    fitted on the group's whole panel from PHASE_START (RECORD_FIT_START), then cut to [start, end), so a well
    that joins or leaves moves no phase; start=None means PHASE_START, not the start of the record.
    """
    SUMMER = [6, 7, 8, 9]
    start = PHASE_START if start is None else max(pd.Timestamp(start), PHASE_START)
    well_depths = []
    for w in well_list:
        maod = _get_maod_monthly_21(w, df, dates, well_names, elev)
        dem_r = elev[elev["well"] == w]["ground_elev_m"]
        if maod is None or dem_r.empty:
            continue
        depth = (dem_r.values[0] - maod).rename(w)
        depth = depth[depth.index >= PHASE_START]
        well_depths.append(depth)
    if not well_depths:
        return np.array([])
    import warnings
    with warnings.catch_warnings():
        # D-155: named, not blanket. pd.concat of per-well depth series with unequal and
        # partly non-monotonic indices warns about sort order, expected when a well is absent
        # for a span. Anything else pandas raises is heard. (1.17.0: the "Mean of empty slice"
        # filter went with the plain .mean(); the fixed-effects series uses pandas means.)
        warnings.filterwarnings("ignore", message=".*sort.*", category=FutureWarning)
        panel = pd.concat(well_depths, axis=1, sort=False).sort_index()
    combined = fixed_effect_series(panel)
    combined = combined[combined.index >= start]
    if end:
        combined = combined[combined.index < pd.Timestamp(end)]
    mins = []
    for yr in sorted(combined.index.year.unique()):
        mask = ((combined.index.year == yr) &
                (combined.index.month.isin(SUMMER)))
        d = combined[mask].dropna()
        if len(d) >= 2:
            mins.append(float(d.max()))
    return np.array(mins)


def _cluster_summer_mins_21(cl, df, dates, well_names, elev,
                             master, start=None, end=None):
    _m = _cluster_level_master(master)   # D-348: cluster-level wells
    wells = _m[pd.to_numeric(_m["Cluster"], errors="coerce") == cl]["well"].tolist()
    return _wells_summer_mins(wells, df, dates, well_names, elev,
                               master, start, end)


def plot_distributions(master, df, dates, well_names, elev, dpi=FIG_DPI):
    """
    Five-group three-phase violin/strip plot of observed annual summer
    minimum depths. Groups in spatial order: C1, C2, C3o, C3f, C4 (D-348).
    C4 and C3f are both forested (Corsican pine); C4 is plotted last
    as it is typically the deepest. Three phases, named by date (1.17.0, D-349 A17: no group but the clearfell's
    holds a felled well, so none is "post-felling"): 2010–14 (from RECORD_FIT_START, D-347), 2015–17 (the
    scraping era) and 2018+, on the fixed-effects group series (D-202). Pure observational — no modelling.
    """
    _p0 = f"{PHASE_START.year}\u2013{pd.Timestamp(SCRAPE_DATE).year - 1 - 2000:02d}"
    phases = [
        (f"Pre-scrape\n{_p0}",    None,        SCRAPE_DATE,  "o", 0.50),
        ("Scraping era\n2015–17", SCRAPE_DATE, FELL_DATE_21, "s", 0.38),
        ("From 2018",             FELL_DATE_21, None,        "^", 0.50),
    ]

    groups = [
        ("C1\nEastern\nlake-buffer",
         CONFIG_CLUSTER_COLOURS[1],
         lambda s, e: _cluster_summer_mins_21(1, df, dates, well_names,
                                               elev, master, s, e)),
        ("C2\nEastern\nmature dune",
         CONFIG_CLUSTER_COLOURS[2],
         lambda s, e: _cluster_summer_mins_21(2, df, dates, well_names,
                                               elev, master, s, e)),
        ("C3o\nWestern Dune\nopen",
         CONFIG_CLUSTER_COLOURS[3],
         lambda s, e: _cluster_summer_mins_21(3, df, dates, well_names,
                                               elev, master, s, e)),
        ("C3f\nWestern Dune\nforest",
         CONFIG_CLUSTER_COLOURS[5],
         lambda s, e: _cluster_summer_mins_21(5, df, dates, well_names,
                                               elev, master, s, e)),
        ("C4\nMain\nforest",
         CONFIG_CLUSTER_COLOURS[4],
         lambda s, e: _cluster_summer_mins_21(4, df, dates, well_names,
                                               elev, master, s, e)),
    ]
    # All clusters use their config base colour; phases distinguished by
    # marker shape and alpha only (consistent visual language across groups)

    group_centres = np.array([1.0, 2.6, 4.2, 5.8, 7.4])
    offsets       = np.array([-0.48, 0.0, 0.48])
    rng           = np.random.RandomState(42)

    fig, ax = plt.subplots(figsize=(12, 10.5), facecolor="white")
    fig.subplots_adjust(bottom=0.22, top=0.93, left=0.09, right=0.88)

    # Ecological zone shading
    for ylo, yhi, col in [
        (-0.3,      0,       "#1a7abf"),
        (0,         SD15b,   "#a8d8a8"),
        (SD15b,     SD16,    "#ffffb2"),
        (SD16,      SD16_REC,"#fd8d3c"),
        (SD16_REC,  2.8,     "#f4c2a1"),
    ]:
        ax.axhspan(ylo, yhi, alpha=0.15, color=col, zorder=0)

    # Threshold lines — labels inside plot, right-aligned
    for thresh, lbl, col in [
        (SD15b,    "SD15b 0.61 m",     "#005fa3"),
        (SD16,     "SD16 0.98 m",      "#a30000"),
        (SD16_REC, "SD16 rec 1.20 m",  "#4a0000"),
    ]:
        ax.axhline(thresh, color=col, lw=1.0, ls="--", alpha=0.85, zorder=1)
        ax.text(8.28, thresh + 0.04, lbl, fontsize=7.5, color=col,
                va="bottom", ha="right",
                bbox=dict(fc="white", alpha=0.7, edgecolor="none", pad=1))

    # Zone labels — left margin
    for y, lbl in [
        (-0.15, "Flooding"),      (0.30, "SD15b wet slack"),
        (0.80,  "SD16 dry slack"), (1.09, "SD16 recovery"),
        (1.90,  "Below recovery"),
    ]:
        ax.text(0.10, y, lbl, fontsize=6.5, color="dimgrey",
                va="center", style="italic")

    # Spatial gradient arrow
    ax.annotate("", xy=(7.85, -0.28), xytext=(0.15, -0.28),
                arrowprops=dict(arrowstyle="->", color="dimgrey",
                                lw=1.3, mutation_scale=12))
    ax.text(4.0, -0.36,
            "Open dune \u2192 Warren interior \u2192 Forest clusters",
            ha="center", fontsize=8, color="dimgrey", style="italic")

    # Draw violins and strips
    for gi, (grp_lbl, base_col, mins_fn) in enumerate(groups):
        gc     = group_centres[gi]

        for pi, (phase_lbl, start, end, mk, alpha) in enumerate(phases):
            pos = gc + offsets[pi]
            arr = mins_fn(start, end)
            col = base_col

            if len(arr) == 0:
                continue

            # Violin
            if len(arr) >= 4:
                vp = ax.violinplot(arr, positions=[pos], widths=0.40,
                                   showmedians=False, showextrema=False)
                for body in vp["bodies"]:
                    body.set_facecolor(col)
                    body.set_edgecolor("white")
                    body.set_alpha(alpha)

            # Strip
            jitter = rng.uniform(-0.08, 0.08, size=len(arr))
            ax.scatter(pos + jitter, arr, color=col, s=25, zorder=5,
                       edgecolors="white", lw=0.4, alpha=0.88, marker=mk)

            # Median
            ax.hlines(np.median(arr), pos - 0.16, pos + 0.16,
                      colors=col, lw=2.2, zorder=6)

            # Mean diamond
            ax.scatter([pos], [arr.mean()], marker="D", s=24,
                       color="white", edgecolors=col, lw=1.3, zorder=7)

            # ±1 SD bracket
            mn, sd = arr.mean(), arr.std() if len(arr) > 1 else 0
            if sd > 0:
                ax.vlines(pos + 0.22, mn - sd, mn + sd,
                          colors=col, lw=1.1, alpha=0.55, zorder=4)

            # n label
            ax.text(pos, min(arr) - 0.05, f"n={len(arr)}",
                    ha="center", va="top", fontsize=5.8, color=col)

        # Group label below axis
        ax.text(gc, 2.88, grp_lbl,
                ha="center", va="top", fontsize=8.5,
                fontweight="bold", color=base_col,
                multialignment="center")

    # Forest group bracket — C3f + C4 together
    ax.annotate("", xy=(7.84, 3.18), xytext=(5.36, 3.18),
                arrowprops=dict(arrowstyle="|-|", color="#555555",
                                lw=1.5, mutation_scale=4))
    ax.text(6.60, 3.23, "Forest groups (Corsican pine canopy)",
            ha="center", fontsize=7.5, color="#555555", style="italic")

    # Phase labels — below C3 bracket, under each group
    for gi in range(len(groups)):
        gc = group_centres[gi]
        for pi, (phase_lbl, _, _, _, _) in enumerate(phases):
            pos = gc + offsets[pi]
            ax.text(pos, 3.38, phase_lbl,
                    ha="center", va="top", fontsize=6.2,
                    color="dimgrey", style="italic",
                    multialignment="center")

    # Cluster dividers
    for x_div in [1.84, 3.44, 5.04, 6.64]:
        ax.axvline(x_div, color="grey", lw=0.8, ls=":", alpha=0.35)

    ax.set_xlim(0.15, 8.5)
    ax.set_ylim(3.85, -0.45)
    ax.set_xticks([])
    ax.set_ylabel("Mean annual summer minimum depth below ground (m)",
                  fontsize=10)
    ax.set_title(
        "Summer Minimum Depth by Management Phase \u2014 All Clusters\n"
        f"Newborough Warren {PHASE_START.year}\u20132026  |  "
        "Ecological thresholds: Curreli et al. (2013)",
        fontsize=11, fontweight="bold")
    ax.grid(axis="y", alpha=0.2, lw=0.5)

    # Legend — upper right
    legend_elements = [
        Line2D([0],[0], marker="o", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label=f"Pre-scrape {_p0}"),
        Line2D([0],[0], marker="s", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="Scraping era 2015\u201317"),
        Line2D([0],[0], marker="^", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="From 2018"),
        Line2D([0],[0], color="grey", lw=2.2, label="Median"),
        Line2D([0],[0], marker="D", color="w", markerfacecolor="white",
               markeredgecolor="grey", ms=6, label="Mean"),
        mpatches.Patch(facecolor="#a8d8a8", alpha=0.5,
                       label="SD15b (0\u20130.61 m)"),
        mpatches.Patch(facecolor="#ffffb2", alpha=0.5,
                       label="SD16 (0.61\u20130.98 m)"),
        mpatches.Patch(facecolor="#fd8d3c", alpha=0.5,
                       label="SD16 recovery"),
        mpatches.Patch(facecolor="#f4c2a1", alpha=0.5,
                       label="Below recovery"),
    ]
    ax.legend(handles=legend_elements, fontsize=7.5, loc="upper right",
              framealpha=0.92, ncol=2, bbox_to_anchor=(0.995, 0.995))

    # Compute C4 pre/post shift for the text box
    _c4_fn = None
    for grp_lbl, _, mins_fn in groups:
        if "C4" in grp_lbl:
            _c4_fn = mins_fn
            break
    if _c4_fn is not None:
        _c4_pre  = _c4_fn(None, FELL_DATE_21)
        _c4_post = _c4_fn(FELL_DATE_21, None)
        if len(_c4_pre) > 0 and len(_c4_post) > 0:
            _shift_summer = _c4_post.mean() - _c4_pre.mean()
            _shift_text = (   # 1.17.0 (D-349 A17): named by date, and the sign is read, not assumed
                f"C4 from 2018 (\u25b2) against {PHASE_START.year}\u201317:\n"
                f"{abs(_shift_summer):.3f} m {'deeper' if _shift_summer > 0 else 'shallower'} (summer mean)."
            )
        else:
            _shift_text = ""
    else:
        _shift_text = ""

    # Explanation box — at ~2.0 m level, clear of y axis
    ax.text(0.65, 2.02,
            "How to read this figure: Each violin shows the distribution of\n"
            "annual summer minimum depths \u2014 width indicates how many years\n"
            "fell at that depth (wider = more common). Each dot is one year.\n"
            "The bar is the median; the diamond is the mean; bracket = \u00b11 SD.\n"
            "Shapes distinguish phases (\u25cf=pre-scrape, \u25a0=scraping era,\n"
            "\u25b2=from 2018). Scraping era n=3 \u2014 interpret mean only.\n\n"
            "General deepening trend across all groups = background\n"
            f"climate drying signal. {_shift_text}",
            fontsize=7.2, color="dimgrey", va="top",
            bbox=dict(boxstyle="round,pad=0.4", fc="white", alpha=0.92,
                      edgecolor="lightgrey"),
            zorder=10)

    render_figure(fig, OUT_21_DISTRIBUTIONS)
    plt.close(fig)
    saved(f"{OUT_21_DISTRIBUTIONS.name}")

    # Print summary statistics and save CSV
    print("\n  === Summer minimum distributions — summary statistics ===")
    print(f"  {'Group':<28} {'Phase':<20} {'n':>4} {'Mean':>7} "
          f"{'SD':>7} {'%>SD16':>8}")
    print("  " + "-" * 76)
    import pandas as _pd
    dist_rows = []
    for gi, (grp_lbl, _, mins_fn) in enumerate(groups):
        for pi, (phase_lbl, start, end, _, _) in enumerate(phases):
            arr = mins_fn(start, end)
            if len(arr) == 0:
                continue
            p16 = 100 * (arr > SD16).sum() / len(arr)
            g = grp_lbl.replace("\n", " ")
            p = phase_lbl.replace("\n", " ")
            print(f"  {g:<28} {p:<20} {len(arr):>4} "
                  f"{arr.mean():>7.3f} {arr.std():>7.3f} {p16:>7.0f}%")
            dist_rows.append({
                "Group":          g,
                "Phase":          p,
                "Phase_start":    start or PHASE_START.strftime("%Y-%m-%d"),   # 1.17.0 (D-349 A17)
                "Phase_end":      end   or "record_end",
                "N_summers":      len(arr),
                "Mean_depth_m":   round(float(arr.mean()),  4),
                "Median_depth_m": round(float(np.median(arr)), 4),
                "SD_depth_m":     round(float(arr.std()),   4) if len(arr) > 1 else None,
                "Min_depth_m":    round(float(arr.min()),   4),
                "Max_depth_m":    round(float(arr.max()),   4),
                "Pct_below_SD16": round(p16, 1),
            })
    _pd.DataFrame(dist_rows).to_csv(OUT_21_DISTRIBUTIONS_CSV, index=False)
    saved(f"{OUT_21_DISTRIBUTIONS_CSV.name}")


# ============================================================================
# FIGURE 3 — SCRAPING TREATMENT AND CONTROL WELLS BY ERA
# ============================================================================

SCRAPE_DATE_21  = _SCRAPING_DATE_ISO     # April 2015 scraping (utils.config, D-084)
SCRAPE2_DATE_21 = _SCRAPING_DATE_2_ISO   # October 2023 re-scraping

SCRAPING_WELLS = {
    "CEH36\n(scraped)": "ceh36",
    "CEH18\n(scraped)": "ceh18",
    "CEH21\n(scraped)": "ceh21",
    "CEH4\n(control)":  "ceh4",
}
SCRAPING_COLOURS = {
    "CEH36\n(scraped)": "#2166AC",
    "CEH18\n(scraped)": "#4DAC26",
    "CEH21\n(scraped)": "#8B0AA5",
    "CEH4\n(control)":  "#888888",
}


def _well_summer_mins_era(w, df, dates, well_names, elev,
                           start=None, end=None):
    """
    Annual summer minimum depths for a single well over an era.

    Reads per-year summer minima from Script 09c output
    (09c_01_summer_minima.csv) to ensure consistency with the BACI
    analysis. Values are returned as POSITIVE depth below ground (m).

    Falls back to local computation if the 09c CSV is missing or does
    not contain the requested well.
    """
    SUMMER = [6, 7, 8, 9]

    # ── Try reading from Script 09c output (single source of truth) ───────
    well_upper = w.upper()
    if OUT_09C_SUMMER_MINIMA.exists():
        sm = pd.read_csv(OUT_09C_SUMMER_MINIMA)
        sm_well = sm[sm["Well"] == well_upper]
        if not sm_well.empty:
            # 09c stores negative values (below ground = negative);
            # Script 21 convention is positive depth below ground
            years = sm_well["Year"].values
            depths_neg = sm_well["Summer_min_m"].values  # negative

            # Filter by era boundaries (year-based)
            if start is not None:
                start_year = pd.Timestamp(start).year
                # If start is before June, that summer counts;
                # if after September, it doesn't
                start_month = pd.Timestamp(start).month
                if start_month > 9:
                    start_year += 1
                mask_start = years >= start_year
            else:
                mask_start = np.ones(len(years), dtype=bool)

            if end is not None:
                end_year = pd.Timestamp(end).year
                end_month = pd.Timestamp(end).month
                # If end is before June, that summer doesn't count
                if end_month < 6:
                    end_year -= 1
                mask_end = years <= end_year
            else:
                mask_end = np.ones(len(years), dtype=bool)

            valid = mask_start & mask_end
            if valid.sum() > 0:
                return -depths_neg[valid]  # positive depth below ground

    # ── Fallback: local computation (mirrors original logic) ──────────────
    raw = get_well_monthly(w, df, dates, well_names)
    if raw is None:
        return np.array([])
    dem = elev[elev["well"] == w]["ground_elev_m"]
    if dem.empty:
        return np.array([])
    maod  = dem.values[0] + raw
    depth = dem.values[0] - maod
    if start:
        depth = depth[depth.index >= start]
    if end:
        depth = depth[depth.index < end]
    mins = []
    for yr in sorted(depth.index.year.unique()):
        mask = ((depth.index.year == yr) &
                (depth.index.month.isin(SUMMER)))
        d = depth[mask].dropna()
        if len(d) >= 2:
            mins.append(float(d.max()))
    return np.array(mins)


def plot_scraping_eras(df, dates, well_names, elev, dpi=FIG_DPI):
    """
    Strip/dot plot of annual summer minimum depths for scraping treatment
    wells (CEH36, CEH18, CEH21) and control well (CEH4) across four
    management eras. Each point is one summer. Open symbol = era mean.

    Scraping dates:
      CEH36 — scraped April 2015 and October 2023
      CEH18, CEH21 — scraped October 2023 only
      CEH4  — control, not scraped

    Coloured vertical bands mark each well's specific scraping era.
    The 2015–17 era for CEH18/CEH21 is unscraped monitoring.
    """
    import matplotlib.patches as mpatches

    SCRAPE36_DATE = _SCRAPING_DATE_ISO   # utils.config, D-084

    eras = [
        ("Pre-2015",              None,          SCRAPE36_DATE, "o"),
        ("2015\u201317",          SCRAPE36_DATE, FELL_DATE_21,  "s"),
        ("Post-fell\n2018\u201323", FELL_DATE_21, SCRAPE2_DATE_21, "^"),
        ("Post-rescrape\n2024+",  SCRAPE2_DATE_21, None,         "D"),
    ]

    wells_cfg = [
        ("CEH36",          "ceh36", "#2166AC"),
        ("CEH18",          "ceh18", "#4DAC26"),
        ("CEH21",          "ceh21", "#8B0AA5"),
        ("CEH4\n(control)","ceh4",  "#888888"),
    ]
    well_positions = [1.0, 2.0, 3.0, 3.9]
    offsets = [-0.30, -0.10, +0.10, +0.30]
    rng = np.random.RandomState(42)

    fig, ax = plt.subplots(figsize=(10, 7.5), facecolor="white")
    fig.subplots_adjust(bottom=0.18, top=0.91, left=0.09, right=0.88)

    # Ecological zones
    for ylo, yhi, col in [
        (-0.3,      0,        "#1a7abf"),
        (0,         SD15b,    "#a8d8a8"),
        (SD15b,     SD16,     "#ffffb2"),
        (SD16,      SD16_REC, "#fd8d3c"),
        (SD16_REC,  1.7,      "#f4c2a1"),
    ]:
        ax.axhspan(ylo, yhi, alpha=0.15, color=col, zorder=0)

    # Threshold lines — labels just inside right spine using axes transform
    for thresh, lbl, col in [
        (SD15b,    "SD15b 0.61 m",    "#005fa3"),
        (SD16,     "SD16 0.98 m",     "#a30000"),
        (SD16_REC, "SD16 rec 1.20 m", "#4a0000"),
    ]:
        ax.axhline(thresh, color=col, lw=0.9, ls="--", alpha=0.8, zorder=1)
        ax.annotate(lbl, xy=(1.0, thresh),
                    xycoords=("axes fraction", "data"),
                    fontsize=7.5, color=col, va="center", ha="right",
                    xytext=(-4, 4), textcoords="offset points",
                    bbox=dict(fc="white", alpha=0.75, edgecolor="none", pad=1))

    # Zone labels left
    for y, lbl in [
        (-0.15, "Flooding"),       (0.30, "SD15b wet slack"),
        (0.80,  "SD16 dry slack"), (1.09, "SD16 recovery"),
        (1.48,  "Below recovery"),
    ]:
        ax.text(0.44, y, lbl, fontsize=6.5, color="dimgrey",
                va="center", style="italic")

    # Control shading and divider
    ax.axvspan(3.52, 4.28, alpha=0.06, color="grey")
    ax.axvline(3.42, color="grey", lw=0.8, ls=":", alpha=0.4)

    # Well-specific scraping era bands
    # CEH36: era 2 (2015-17) = offsets[1]
    x36 = well_positions[0] + offsets[1]
    ax.axvspan(x36 - 0.10, x36 + 0.10, alpha=0.18, color="#2166AC", zorder=0)
    # CEH18 and CEH21: era 4 (2024+) = offsets[3]
    for wi, wcol in [(1, "#4DAC26"), (2, "#8B0AA5")]:
        x4 = well_positions[wi] + offsets[3]
        ax.axvspan(x4 - 0.10, x4 + 0.10, alpha=0.18, color=wcol, zorder=0)

    # Draw data for each well
    for w_pos, (well_lbl, well_id, col) in zip(well_positions, wells_cfg):
        means = []
        for pi, (era_lbl, start, end, mk) in enumerate(eras):
            arr = _well_summer_mins_era(well_id, df, dates, well_names, elev,
                                        start, end)
            x = w_pos + offsets[pi]
            if len(arr) == 0:
                means.append(None)
                continue
            jitter = rng.uniform(-0.04, 0.04, size=len(arr))
            ax.scatter(x + jitter, arr, color=col, s=50, marker=mk,
                       edgecolors="white", lw=0.5, zorder=5, alpha=0.85)
            mn = arr.mean()
            sd = arr.std() if len(arr) > 1 else 0
            ax.scatter([x], [mn], marker=mk, s=85, color="white",
                       edgecolors=col, lw=2.0, zorder=7)
            if sd > 0:
                ax.vlines(x, mn - sd, mn + sd,
                          colors=col, lw=1.5, alpha=0.6, zorder=4)
            means.append(mn)
            ax.text(x, min(arr) - 0.04, f"n={len(arr)}",
                    ha="center", va="top", fontsize=6, color=col)

        # Connect era means
        valid = [(w_pos + offsets[pi], m)
                 for pi, m in enumerate(means) if m is not None]
        if len(valid) >= 2:
            xs, ys = zip(*valid)
            ax.plot(xs, ys, color=col, lw=1.2, ls="-", alpha=0.45, zorder=3)

        # Well label below axes
        ax.text(w_pos, 1.82, well_lbl,
                ha="center", fontsize=9.5, fontweight="bold", color=col,
                multialignment="center")

    ax.set_xlim(0.4, 4.75)
    ax.set_ylim(2.05, -0.55)
    ax.set_xticks([])
    ax.set_ylabel("Summer minimum depth below ground (m)", fontsize=10,
                  )
    ax.set_title(
        "Summer Minimum Depth \u2014 Scraping Treatment and Control Wells\n"
        "Newborough Warren  |  CEH36 scraped Apr 2015 & Oct 2023  |  "
        "CEH18 & CEH21 scraped Oct 2023  |  Clearfell Dec 2017",
        fontsize=9.5, fontweight="bold")
    ax.grid(axis="y", alpha=0.2, lw=0.5)

    # Legend — upper left, starting inline with CEH36
    legend_elements = [
        Line2D([0],[0], marker="o", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="Pre-2015 monitoring"),
        Line2D([0],[0], marker="s", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7,
               label="Post-scrape CEH36 2015\u201317"),
        Line2D([0],[0], marker="^", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="Post-felling 2018\u201323"),
        Line2D([0],[0], marker="D", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7,
               label="Post-scrape CEH18 & CEH21 2024+"),
        Line2D([0],[0], marker="o", color="w", markerfacecolor="white",
               markeredgecolor="dimgrey", ms=8, label="Open symbol = era mean"),
        mpatches.Patch(facecolor="#2166AC", alpha=0.4,
                       label="CEH36 scraped Apr 2015"),
        mpatches.Patch(facecolor="#4DAC26", alpha=0.4,
                       label="CEH18 scraped Oct 2023"),
        mpatches.Patch(facecolor="#8B0AA5", alpha=0.4,
                       label="CEH21 scraped Oct 2023"),
    ]
    ax.legend(handles=legend_elements, fontsize=7.2, loc="upper left",
              framealpha=0.92, ncol=1, bbox_to_anchor=(0.14, 0.99))

    # Annotation box — upper right
    ax.text(0.99, 0.99,
            "Each point = one summer (Jun\u2013Sep).\n"
            "Open symbol = era mean; bar = \u00b11 SD.\n"
            "Shaded columns = well-specific scraping eras.\n"
            "CEH18 & CEH21 not scraped in 2015;\n"
            "  their 2015\u201317 era is unscraped monitoring.\n"
            "CEH4: progressive deepening =\n"
            "  background climate drying signal.",
            fontsize=7.2, color="dimgrey", va="top", ha="right",
            transform=ax.transAxes,
            bbox=dict(boxstyle="round,pad=0.4", fc="white", alpha=0.92,
                      edgecolor="lightgrey"),
            zorder=10)

    render_figure(fig, OUT_21_SCRAPING)
    plt.close(fig)
    saved(f"{OUT_21_SCRAPING.name}")

    # Export era means and SDs to CSV for reporting verification
    rows = []
    for w_pos, (well_lbl, well_id, col) in zip(well_positions, wells_cfg):
        for pi, (era_lbl, start, end, mk) in enumerate(eras):
            arr = _well_summer_mins_era(well_id, df, dates, well_names, elev,
                                        start, end)
            rows.append({
                "Well":     well_lbl.replace("\n", " ").strip(),
                "Well_ID":  well_id,
                "Era":      era_lbl.replace("\n", " ").strip(),
                "Era_start": start or "record_start",
                "Era_end":   end   or "record_end",
                "N_summers": len(arr),
                "Mean_depth_m": round(float(arr.mean()), 4) if len(arr) > 0 else None,
                "SD_depth_m":   round(float(arr.std()),  4) if len(arr) > 1 else None,
                "Min_depth_m":  round(float(arr.min()),  4) if len(arr) > 0 else None,
                "Max_depth_m":  round(float(arr.max()),  4) if len(arr) > 0 else None,
            })
    import pandas as _pd
    era_df = _pd.DataFrame(rows)
    era_df.to_csv(OUT_21_SCRAPING_CSV, index=False)
    saved(f"{OUT_21_SCRAPING_CSV.name}")


# ============================================================================
# FIGURE 4 — BACI ZONE SUMMER MINIMUM VIOLIN
# ============================================================================

# BACI experimental zone definitions
# 5-tier BACI network — read from clearfell_common (single source of truth)
#
# CORE_TIERS, not TIERS: this figure and its CSV are the published five-tier
# BACI design. clearfell_common.TIERS additionally carries the far-field
# control tier, a distance-contrast diagnostic for the Script 10a/25
# corroboration that has no place in a zone violin of the felling experiment —
# and iterating it here would have added a sixth zone to a published figure as
# a side effect. Zone membership and every 21 output are unchanged.
from utils.clearfell_common import (
    CORE_TIERS, TIER_COLOURS, annual_summer_minimum as _cc_annual_summer_minimum,
)
from utils.render_utils import render_figure

# Build display labels from the tier definitions
BACI_ZONE_WELLS = {}
BACI_ZONE_COLOURS = {}
for _tier_name, _tier_wells in CORE_TIERS.items():
    _well_labels = ", ".join(w.upper() for w in _tier_wells)
    _lbl = f"{_tier_name}\n({_well_labels})"
    BACI_ZONE_WELLS[_lbl] = list(_tier_wells)
    BACI_ZONE_COLOURS[_lbl] = TIER_COLOURS[_tier_name]


# ----------------------------------------------------------------------------
# BACI-zone summer minima — canonical estimator (clearfell_common migration)
# ----------------------------------------------------------------------------
# `_zone_summer_mins()` was historically a local reimplementation that had
# drifted from the canonical Script 10d clearfell-BACI estimator in five
# ways (see FINDINGS_script21_summer_minima.md / CHAPTER_FLAGS_TO_REVIEW.md):
#   1. min-of-centroid, not per-well-then-aggregate;
#   2. no provenance / min_measured filter — admitted Defect-E phantom
#      interpolated summer minima (the WMC3/NW6/NW7 2019 cases);
#   3. an unbounded pre-2015 window — the pre-2015 centroid was a
#      composition-varying 1-to-5-well mean running back to 2007;
#   4. a local reimplementation rather than the shared helper;
#   5. an N_summers column that counted unbounded-window years.
#
# As of v1.1.0 (Option 2, Martin 2026-05-26) the function is migrated to the
# shared `clearfell_common.annual_summer_minimum()` estimator.  Each well's
# per-year summer minimum is computed individually, with the Defect-E
# provenance / min_measured=2 filter, and the per-year zone value is the
# MEAN across wells (per-well-then-aggregate).  This matches Script 10d's
# method by construction.  Figure 30 stays a centroid-year violin — one
# value per zone per year — only the per-year estimator changes.
#
# UNITS.  Figure 30 plots depth BELOW GROUND (positive, deeper = larger),
# against the Curreli SD15b/SD16 thresholds which are depth-below-ground.
# `clearfell_common` works in raw pipe-relative depth (negative below pipe
# top) and Script 10d's 10d_01_summer_minima.csv is in those raw units.
# The conversion depth_bg = DEM − (PipeTop + raw) carries a PER-WELL
# upstand offset, so it must be applied per well, inside the loop, BEFORE
# the cross-well mean — a single post-hoc offset would be wrong (the
# Forest-Control upstands span 0.04–0.71 m).  The negated depth-below-ground
# series is passed to annual_summer_minimum() so its .min() still selects
# the deepest summer level; the result is negated back to positive
# depth-below-ground.  Script 21's regenerated per-year values therefore
# match Script 10d by METHOD; they differ from 10d_01_summer_minima.csv
# only by sign and the per-well upstand offset (units, not method).

# Year-window floor for the pre-2015 BACI phase — matches Script 10d's
# `first_year = max(2011, …)` (clearfell_common v1.7.0 / Script 10d v1.2.0).
# 2011 is the first full calendar year clear of the 2010 install ramp.
_BACI_ZONE_FIRST_YEAR = 2011
_BACI_ZONE_LAST_YEAR  = 2025

# Lazy module-level cache of the cleaned wells frame and its provenance,
# loaded the same way clearfell_common.load_clearfell_data() loads them:
# 01_wells_clean.csv (+ extended) on the full monthly index (NaN for gaps,
# interpolated values present), and 01_wells_provenance.csv aligned to it.
# A full monthly index is required because annual_summer_minimum()'s
# provenance path counts measured/interpolated/missing cells positionally;
# get_well_monthly()'s .dropna() would desynchronise that alignment.
_BACI_ZONE_WELLS_CACHE = None


def _load_baci_zone_wells_and_provenance():
    """Load cleaned wells + per-cell provenance for the BACI-zone violin.

    Returns (wells_df, prov_df), both with a full monthly DatetimeIndex and
    lowercase, space-stripped column names.  Mirrors the loading in
    `clearfell_common.load_clearfell_data()` so the BACI-zone estimator
    operates on exactly the same data as Script 10d.
    """
    global _BACI_ZONE_WELLS_CACHE
    if _BACI_ZONE_WELLS_CACHE is not None:
        return _BACI_ZONE_WELLS_CACHE

    wells_main = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wells_main.index = pd.to_datetime(wells_main.index)
    wells_main.columns = (wells_main.columns.str.strip()
                          .str.lower().str.replace(" ", ""))
    if INT_WELLS_EXTENDED.exists():
        wells_ext = pd.read_csv(INT_WELLS_EXTENDED, index_col=0,
                                parse_dates=True)
        wells_ext.index = pd.to_datetime(wells_ext.index)
        wells_ext.columns = (wells_ext.columns.str.strip()
                             .str.lower().str.replace(" ", ""))
        new_cols = [c for c in wells_ext.columns
                    if c not in wells_main.columns]
        wells_df = pd.concat([wells_main, wells_ext[new_cols]], axis=1, sort=False)
    else:
        wells_df = wells_main.copy()

    if INT_WELLS_PROVENANCE.exists():
        prov = pd.read_csv(INT_WELLS_PROVENANCE, index_col=0,
                           parse_dates=True)
        prov.index = pd.to_datetime(prov.index)
        prov.columns = prov.columns.str.strip().str.lower().str.replace(" ", "")
        prov_df = pd.DataFrame("measured", index=wells_df.index,
                               columns=wells_df.columns, dtype=object)
        common = [c for c in wells_df.columns if c in prov.columns]
        prov_df.loc[:, common] = prov.reindex(index=wells_df.index,
                                              columns=common)
        prov_df = prov_df.fillna("missing")
    else:
        warnings.warn(
            f"INT_WELLS_PROVENANCE not found at {INT_WELLS_PROVENANCE}; "
            f"BACI-zone summer minima will treat all cells as measured. "
            f"Re-run Script 01 to generate the provenance file.",
            stacklevel=2)
        prov_df = pd.DataFrame("measured", index=wells_df.index,
                               columns=wells_df.columns, dtype=object)

    _BACI_ZONE_WELLS_CACHE = (wells_df, prov_df)
    return _BACI_ZONE_WELLS_CACHE


def _phase_year_range(start, end):
    """Translate a BACI phase date window to an inclusive (y0, y1) year range.

    The three BACI phases are bounded at 2015-04-01 (scraping) and
    2018-01-01 (felling).  Summer is Jun–Sep — entirely after April and
    before January — so every summer falls cleanly into exactly one phase
    and a year-range translation is exact for a summer-extremum estimator:

      Pre-2015        [None, 2015-04-01)  -> summers of years <= 2014
      2015-17         [2015-04-01, 2018-01-01) -> summers of 2015–2017
      Post-fell 2018+ [2018-01-01, None)  -> summers of 2018 onward

    The lower bound is floored at `_BACI_ZONE_FIRST_YEAR` (2011) — the
    fixed-membership floor that fixes the unbounded-pre-2015-window defect.
    """
    if start is None:
        y0 = _BACI_ZONE_FIRST_YEAR
    else:
        y0 = max(_BACI_ZONE_FIRST_YEAR, pd.Timestamp(start).year)
    if end is None:
        y1 = _BACI_ZONE_LAST_YEAR
    else:
        end_ts = pd.Timestamp(end)
        # A summer (Jun–Sep) of year Y is < end iff Y < end.year (every
        # phase boundary is in Jan or Apr, before Jun).
        y1 = min(_BACI_ZONE_LAST_YEAR, end_ts.year - 1)
    return y0, y1


def _zone_summer_mins(wells, df, dates, well_names, elev, start=None, end=None):
    """Per-year zone summer minimum depths (m below ground), centroid-year.

    Migrated to the canonical `clearfell_common.annual_summer_minimum()`
    estimator (v1.1.0 — Option 2, see the block comment above).  For each
    well the annual Jun–Sep minimum is computed individually with the
    Defect-E provenance / min_measured=2 filter; the per-year zone value is
    the mean across the wells that yielded a minimum that year, requiring
    at least `min_wells` contributors.

    Parameters
    ----------
    wells : list of str
        Zone well roster (lowercase names) from `BACI_ZONE_WELLS`.
    df, dates, well_names :
        Legacy positional arguments — retained for call-site compatibility,
        no longer used (the cleaned wells frame is loaded internally so the
        provenance alignment is exact).
    elev : pd.DataFrame
        Well elevation table with `well`, `ground_elev_m`.
    start, end : str or None
        BACI phase date window; translated to an inclusive year range by
        `_phase_year_range()`.

    Returns
    -------
    np.ndarray
        One positive depth-below-ground value per year in the phase window
        for which the zone cleared `min_wells`.  Deeper water = larger
        value, consistent with the Figure 30 violin axis.
    """
    wells_df, prov_df = _load_baci_zone_wells_and_provenance()
    y0, y1 = _phase_year_range(start, end)
    if y1 < y0:
        return np.array([])

    # The Impact zone is the single well WMC3; a one-well "centroid" needs
    # min_wells=1 or it would be silently empty.  Option (ii), Martin
    # 2026-05-26: a centroid of one well is just that well's series, so the
    # single-well case is handled by the same per-well loop with the
    # contributor threshold relaxed to 1.  (Numerically identical to
    # forest_control_centroid_summer_min(..., min_wells=1).)
    roster = [w for w in wells if w in wells_df.columns]
    min_wells = 1 if len(roster) == 1 else 2

    # Per-well annual summer minima, in positive depth-below-ground.
    per_well = {}
    for w in roster:
        e = elev[elev["well"] == w]
        if e.empty:
            continue
        dem = e["ground_elev_m"].values[0]
        # `raw` is the ground-referenced level from 01_wells_clean.csv (master
        # `depth from surface` = upstand - dip): negative below ground, full
        # monthly index with NaN for gaps — the form the helper expects.
        raw = wells_df[w]
        # depth_bg is positive below ground, so depth_bg = dem - maOD
        # = dem - (dem + raw) = -raw. Negated again here so the helper's .min()
        # selects the DEEPEST summer level.
        neg_depth_bg = raw
        prov_w = prov_df[w] if w in prov_df.columns else None
        neg_mins = _cc_annual_summer_minimum(
            neg_depth_bg, y0, y1, provenance=prov_w, min_measured=2)
        # Negate back to positive depth below ground.
        per_well[w] = {yr: -v for yr, v in neg_mins.items()}

    if not per_well:
        return np.array([])

    all_years = set()
    for wm in per_well.values():
        all_years |= set(wm.keys())

    mins = []
    for yr in sorted(all_years):
        vals = [per_well[w][yr] for w in per_well if yr in per_well[w]]
        if len(vals) >= min_wells:
            mins.append(float(np.mean(vals)))
    return np.array(mins)


def plot_baci_zone_violin(df, dates, well_names, elev, dpi=FIG_DPI):
    """
    Three-phase violin plot of annual summer minimum depths by BACI
    experimental zone (5-tier network): pre-2015 baseline, 2015-17
    scraping era, post-felling 2018+.

    Impact tier pre-2015 has only WMC3 (FE wells excluded from the
    5-tier network entirely after the FE removal decision).
    """
    BACI_PHASES = [
        ("Pre-2015",          None,         SCRAPE_DATE_21, "o", 0.35),
        ("2015\u201317",      SCRAPE_DATE_21, FELL_DATE_21,  "s", 0.45),
        ("Post-fell\n2018+",  FELL_DATE_21, None,           "^", 0.55),
    ]
    offsets        = [-0.42, 0.0, +0.42]
    group_centres  = np.array([1.0, 2.6, 4.2, 5.8, 7.4])
    rng            = np.random.RandomState(42)

    fig, ax = plt.subplots(figsize=(14.5, 8.5), facecolor="white")
    fig.subplots_adjust(bottom=0.22, top=0.91, left=0.08, right=0.88)

    # Ecological zone backgrounds
    for ylo, yhi, col in [
        (-0.3,      0,        "#1a7abf"),
        (0,         SD15b,    "#a8d8a8"),
        (SD15b,     SD16,     "#ffffb2"),
        (SD16,      SD16_REC, "#fd8d3c"),
        (SD16_REC,  2.2,      "#f4c2a1"),
    ]:
        ax.axhspan(ylo, yhi, alpha=0.15, color=col, zorder=0)

    # Threshold lines — flush to right spine
    for thresh, lbl, col in [
        (SD15b,    "SD15b 0.61 m",    "#005fa3"),
        (SD16,     "SD16 0.98 m",     "#a30000"),
        (SD16_REC, "SD16 rec 1.20 m", "#4a0000"),
    ]:
        ax.axhline(thresh, color=col, lw=0.9, ls="--", alpha=0.8, zorder=1)
        ax.annotate(lbl, xy=(1.0, thresh),
                    xycoords=("axes fraction", "data"),
                    fontsize=7.5, color=col, va="center", ha="right",
                    xytext=(-4, 4), textcoords="offset points",
                    bbox=dict(fc="white", alpha=0.75, edgecolor="none", pad=1))

    # Zone labels left
    for y, lbl in [
        (-0.15, "Flooding"),       (0.30, "SD15b wet slack"),
        (0.80,  "SD16 dry slack"), (1.09, "SD16 recovery"),
        (1.70,  "Below recovery"),
    ]:
        ax.text(0.44, y, lbl, fontsize=6.5, color="dimgrey",
                va="center", style="italic")

    # Draw data for each zone
    for gc, (zone_lbl, wells) in zip(group_centres, BACI_ZONE_WELLS.items()):
        col     = BACI_ZONE_COLOURS[zone_lbl]
        is_impact = "Impact" in zone_lbl

        for pi, (phase_lbl, start, end, mk, alpha) in enumerate(BACI_PHASES):
            arr = _zone_summer_mins(wells, df, dates, well_names, elev,
                                    start, end)
            pos = gc + offsets[pi]
            if len(arr) == 0:
                continue

            if len(arr) >= 4:
                vp = ax.violinplot(arr, positions=[pos], widths=0.60,
                                   showmedians=False, showextrema=False)
                for body in vp["bodies"]:
                    body.set_facecolor(col)
                    body.set_edgecolor("white")
                    if is_impact and pi == 0:
                        body.set_hatch("///")
                        body.set_alpha(0.4)
                    else:
                        body.set_alpha(alpha * 0.8)

            jitter = rng.uniform(-0.09, 0.09, size=len(arr))
            ax.scatter(pos + jitter, arr, color=col, s=32, zorder=5,
                       edgecolors="white", lw=0.4, alpha=0.9, marker=mk)
            ax.hlines(np.median(arr), pos - 0.18, pos + 0.18,
                      colors=col, lw=2.2, zorder=6)
            ax.scatter([pos], [arr.mean()], marker="D", s=26,
                       color="white", edgecolors=col, lw=1.4, zorder=7)
            mn = arr.mean()
            sd = arr.std() if len(arr) > 1 else 0
            if sd > 0:
                ax.vlines(pos + 0.23, mn - sd, mn + sd,
                          colors=col, lw=1.1, alpha=0.55, zorder=4)
            ax.text(pos, min(arr) - 0.05, f"n={len(arr)}",
                    ha="center", va="top", fontsize=6, color=col)

        # Zone label below axes — tier name bold, wells smaller
        _tier_name = zone_lbl.split("\n")[0]
        _well_str  = zone_lbl.split("\n")[1] if "\n" in zone_lbl else ""
        ax.text(gc, 2.12, _tier_name,
                ha="center", va="top", fontsize=8.5,
                fontweight="bold", color=col,
                multialignment="center")
        ax.text(gc, 2.24, _well_str,
                ha="center", va="top", fontsize=6.0,
                color=col, multialignment="center")

    # Phase labels
    for pi, (phase_lbl, _, _, _, _) in enumerate(BACI_PHASES):
        x_mid = np.mean(group_centres + offsets[pi])
        ax.text(x_mid, 1.97, phase_lbl,
                ha="center", va="top", fontsize=7.5,
                color="dimgrey", style="italic",
                multialignment="center")

    # Zone dividers
    for x_div in [1.82, 3.42, 5.02, 6.62]:
        ax.axvline(x_div, color="grey", lw=0.7, ls=":", alpha=0.35)

    ax.set_xlim(0.3, 8.3)
    ax.set_ylim(2.30, -0.50)
    ax.set_xticks([])
    ax.set_ylabel("Mean annual summer minimum depth below ground (m)",
                  fontsize=10)
    ax.set_title(
        "Summer Minimum Depth by BACI 5-Tier Network\n"
        "Newborough Warren  |  Pre-2015, 2015\u201317, Post-felling 2018+  |  "
        "Curreli et al. (2013) ecological thresholds",
        fontsize=10, fontweight="bold")
    ax.grid(axis="y", alpha=0.2, lw=0.5)

    # Legend — upper right, top at y=0.97
    legend_elements = [
        Line2D([0],[0], marker="o", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="Pre-2015"),
        Line2D([0],[0], marker="s", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="2015\u201317"),
        Line2D([0],[0], marker="^", color="w", markerfacecolor="dimgrey",
               markeredgecolor="dimgrey", ms=7, label="Post-felling 2018+"),
        Line2D([0],[0], color="grey", lw=2.2, label="Median"),
        Line2D([0],[0], marker="D", color="w", markerfacecolor="white",
               markeredgecolor="grey", ms=6, label="Mean"),
        mpatches.Patch(facecolor="#a8d8a8", alpha=0.5,
                       label="SD15b (0\u20130.61 m)"),
        mpatches.Patch(facecolor="#ffffb2", alpha=0.5,
                       label="SD16 (0.61\u20130.98 m)"),
        mpatches.Patch(facecolor="#fd8d3c", alpha=0.5,
                       label="SD16 recovery"),
        mpatches.Patch(facecolor="#f4c2a1", alpha=0.5,
                       label="Below recovery"),
    ]
    ax.legend(handles=legend_elements, fontsize=7.5, loc="upper right",
              framealpha=0.92, ncol=2, bbox_to_anchor=(0.995, 0.97))

    # Annotation box — upper left
    _tier_desc = []
    for _lbl, _wells in BACI_ZONE_WELLS.items():
        _name = _lbl.split("\n")[0]
        _wstr = ", ".join(w.upper() for w in _wells)
        _tier_desc.append(f"{_name}: {_wstr}")
    ax.text(0.01, 0.97,
            "Each point = one summer (Jun\u2013Sep). "
            "Median bar; diamond = mean; bar = \u00b11 SD.\n"
            "Impact tier pre-2015 violin (hatched) = WMC3 only.\n"
            + "\n".join(_tier_desc)
            + "\nFE1\u20134, LIS1, NW8, NW8B excluded from 5-tier network.",
            fontsize=7.0, color="dimgrey", va="top", ha="left",
            transform=ax.transAxes,
            bbox=dict(boxstyle="round,pad=0.4", fc="white", alpha=0.92,
                      edgecolor="lightgrey"),
            zorder=10)

    render_figure(fig, OUT_21_BACI_VIOLIN)
    plt.close(fig)
    saved(f"{OUT_21_BACI_VIOLIN.name}")

    # Summary statistics and CSV export
    print(f"\n  {'Zone':<22} {'Phase':<16} {'n':>4} "
          f"{'Mean':>7} {'SD':>7}")
    print("  " + "-" * 60)
    import pandas as _pd
    baci_rows = []
    for zone_lbl, wells in BACI_ZONE_WELLS.items():
        for phase_lbl, start, end, _, _ in BACI_PHASES:
            arr = _zone_summer_mins(wells, df, dates, well_names, elev,
                                    start, end)
            if len(arr) > 0:
                z = zone_lbl.replace("\n", " ")[:22]
                p = phase_lbl.replace("\n", " ")
                print(f"  {z:<22} {p:<16} {len(arr):>4} "
                      f"{arr.mean():>7.3f} {arr.std():>7.3f}")
                baci_rows.append({
                    "Zone":          z,
                    "Phase":         p,
                    "Phase_start":   start or "record_start",
                    "Phase_end":     end   or "record_end",
                    "N_summers":     len(arr),
                    "Mean_depth_m":  round(float(arr.mean()),     4),
                    "Median_depth_m":round(float(np.median(arr)), 4),
                    "SD_depth_m":    round(float(arr.std()),      4) if len(arr) > 1 else None,
                    "Min_depth_m":   round(float(arr.min()),      4),
                    "Max_depth_m":   round(float(arr.max()),      4),
                })
    _pd.DataFrame(baci_rows).to_csv(OUT_21_BACI_CSV, index=False)
    saved(f"{OUT_21_BACI_CSV.name}")


# ============================================================================
# MAIN
# ============================================================================

# ============================================================================
# FIGURE 5 — SCENARIO COMPARISON (BAR CHART)
# ============================================================================

def plot_scenario_comparison(master, climate, dpi=300):
    """Produce the scenario comparison grouped bar chart and CSV.

    Uses compute_scenario_bars_from_params() from scraping_common,
    which reads from the consolidated pipeline_scenario_params.csv.
    """
    from utils.scraping_common import compute_scenario_bars_from_params
    scenario_values, _, _, _ = compute_scenario_bars_from_params()

    clusters = [f"C{c}" for c in CLUSTER_LABELS]   # D-348: four clusters, the Western Dune split into C3o and C3f (key C5 = C3f)
    _ticks = {"C1": "C1\nLake Edge", "C2": "C2\nDune", "C3": "C3o\nWestern Dune\nopen",
              "C4": "C4\nMain\nForest", "C5": "C3f\nWestern Dune\nforest"}
    cluster_labels = [_ticks.get(c, c) for c in clusters]

    colour_map = {
        "Clearfell": "#8B4513", "Thinning 50%": "#D2691E",
        "Broadleaf": "#228B22",
        "Climate dry": "#FF6347", "Climate wet": "#4169E1",
    }
    # BW mode: distinct grey tones + hatching grouped by intervention type
    bw_colour_map = {
        "Clearfell": "#333333", "Thinning 50%": "#666666",
        "Broadleaf": "#999999",
        "Climate dry": "#444444", "Climate wet": "#bbbbbb",
    }
    bw_hatch_map = {
        "Clearfell": "xxx", "Thinning 50%": "///",
        "Broadleaf": "...",
        "Climate dry": "\\\\\\", "Climate wet": "",
    }
    scenarios_order = [s for s in ["Clearfell", "Thinning 50%", "Broadleaf",
                                    "Climate dry", "Climate wet"]
                       if s in scenario_values]

    n_scen = len(scenarios_order)
    x = np.arange(len(clusters))
    width = 0.14
    offsets = np.linspace(-(n_scen - 1) / 2 * width,
                           (n_scen - 1) / 2 * width, n_scen)

    fig, ax = plt.subplots(1, 1, figsize=(14, 7.5))

    for i, s_name in enumerate(scenarios_order):
        vals = [scenario_values[s_name].get(c, 0) for c in clusters]
        _col = bw_colour_map.get(s_name, "#999") if BW_MODE else colour_map.get(s_name, "#999")
        _hatch = bw_hatch_map.get(s_name, "") if BW_MODE else ""
        _lbl = {"Clearfell": "Clearfell (flux sensitivity)",
                "Thinning 50%": "Thinning 50% (in proportion to canopy removed; half assumed)"}.get(s_name, s_name)   # 1.15.0 (T-209)
        ax.bar(x + offsets[i], vals, width, label=_lbl,
               color=_col, alpha=0.85, hatch=_hatch,
               edgecolor="black", linewidth=0.5)

    ax.axhline(0, color="black", lw=0.8)
    ax.set_xticks(x)
    ax.set_xticklabels(cluster_labels, fontsize=14)
    ax.set_ylabel("\u0394 stored water, sustained\n"
                  "(mm water equiv.)", fontsize=15)   # 1.17.0 (D-349 B2): a level, not a monthly rate
    ax.tick_params(axis="y", labelsize=13)
    ax.set_title(
        "Scenario comparison: forest management and climate\n"
        "(four clusters; the Western Dune split into open and forest)\n"   # 1.19.1 (D-348): was "(five groups)"
        "Sustained level change on each bar's own \u03b2\u2083 \u00d7 Sy; C4: \u03b2\u2083 not identified",   # 1.19.2: "(D-333)" dropped from a paper figure
        fontsize=15, fontweight="bold")
    ax.legend(fontsize=12, loc="upper left", bbox_to_anchor=(1.01, 1.0))   # 1.14.0: outside the axes, off the bars
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    render_figure(fig, OUT_21_SCENARIO_COMPARE, format="jpeg",
                  pil_kwargs={"quality": 85})
    plt.close(fig)
    saved(f"{OUT_21_SCENARIO_COMPARE.name}")

    # Export CSV
    rows = []
    for s_name in scenarios_order:
        for c in clusters:
            rows.append({"Scenario": s_name, "Cluster": c,   # 1.17.0 (D-349 B2): a sustained storage change
                         "Delta_storage_sustained_mm": scenario_values[s_name].get(c, 0)})
    pd.DataFrame(rows).to_csv(OUT_21_SCENARIO_CSV, index=False,
                              float_format="%.1f")
    saved(f"{OUT_21_SCENARIO_CSV.name}")

    # --- Volumetric summer-forcing scenario metric (21_forestry_06) --------
    # 1.17.0 (D-349 B2): the sustained change in stored water (mm water-equiv.) per group for the
    # forest-management scenarios, taken DIRECTLY from the scenario values (was a one-month flux). Re-based 2026-07-02 (v1.4.0): the previous ÷Sy × mean->minimum
    # amplification conversion to a summer-MINIMUM depth is removed — the SSM
    # equilibrium framework has no transient and cannot resolve a summer
    # minimum, and the amplification slope is least reliable at the forest.
    # Every bar is now the equilibrium volumetric response, consistent with
    # 09b_05 and Script 09d. Byte-identical with 09b_05's forestry rows by
    # construction (same source values). Climate scenarios stay with 09b_05.
    from utils.paths import OUT_21_SUMMER_SCENARIO_CSV
    FORESTRY_SCENARIOS = ["Clearfell", "Thinning 50%", "Broadleaf"]
    summer_rows = []
    for s_name in FORESTRY_SCENARIOS:
        for c in clusters:
            vol = scenario_values.get(s_name, {}).get(c, 0.0)
            summer_rows.append({"Scenario": s_name, "Cluster": c,
                                "Delta_storage_sustained_mm": round(vol, 1)})   # 1.17.0 (D-349 B2)
    pd.DataFrame(summer_rows).to_csv(OUT_21_SUMMER_SCENARIO_CSV, index=False)
    saved(f"{OUT_21_SUMMER_SCENARIO_CSV.name}")


def main(preview=False):
    banner("21", "Forestry Scenarios", version=__version__)
    dpi = 150 if preview else FIG_DPI
    make_all_dirs()

    print("\n=== 21_forestry_scenarios.py ===")
    print(f"  DPI: {dpi}  ({'preview' if preview else 'publication'})")

    print("\n[0/6] Loading BACI parameters from Script 10 outputs...")
    _init_baci_params()
    print(f"  clearfell anchor (annual) {CF_STEP['annual'][0]:+.3f} m; interception-return fraction "
          f"f = {CF_FRAC['f']:.3f} [{CF_FRAC['f_lo']:.3f}, {CF_FRAC['f_hi']:.3f}]")

    print("\n[1/6] Loading data...")
    master, elev, reg, climate = load_data()
    print(f"  Master: {len(master)} wells  |  "
          f"Climate: {climate.index[0].date()} to {climate.index[-1].date()}")

    print("\n[2/6] Building scenarios...")
    scenario_shifts, monthly_P, monthly_PET, b1, b2, b3 = build_scenarios(
        master, climate)
    obs_monthly, c4_dem = get_observed_seasonal_cycle(reg, elev, master)
    obs_c1 = get_cluster_obs_cycle(1, reg, elev, master)
    obs_c2 = get_cluster_obs_cycle(2, reg, elev, master)
    print(f"  C4 mean DEM: {c4_dem:.2f} m AOD")
    print(f"  β₁={b1:.4f}  β₂={b2:.4f}  β₃={b3:.4f}")
    print(f"  Scenarios: {list(scenario_shifts.keys())}")

    print("\n[3/6] Plotting hydrograph figure...")
    hydro_seps = plot_hydrograph(scenario_shifts, obs_monthly, monthly_P, monthly_PET,
                                 obs_c1, obs_c2, dpi=dpi)
    # T-91: after the hydrograph, so its separations reach 21_report_numbers.csv.
    emit_scenario_report_numbers(master, climate, hydro_separations=hydro_seps)

    print("\n[4/6] Loading raw well data...")
    df, dates, well_names = load_raw_well_data()

    print("\n[4/6] Plotting distributions figure...")
    plot_distributions(master, df, dates, well_names, elev, dpi=dpi)

    print("\n[5/6] Plotting scraping eras figure...")
    plot_scraping_eras(df, dates, well_names, elev, dpi=dpi)

    print("\n[5/6] Plotting BACI zone violin figure...")
    plot_baci_zone_violin(df, dates, well_names, elev, dpi=dpi)

    print("\n[6/6] Plotting scenario comparison figure...")
    plot_scenario_comparison(master, climate, dpi=dpi)

    print("\n=== Script 21 complete ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Script 21 \u2014 Forest management scenario analysis")
    parser.add_argument("--preview", action="store_true",
                        help="Render at 150 dpi for quick preview")
    args = parser.parse_args()
    main(preview=args.preview)
