"""
16_water_bal.py — Mean monthly water balance decomposition by cluster, 2010-2026 (D-347).
===============
Mean Monthly Water Balance Decomposition by Cluster — Newborough Warren, from RECORD_FIT_START (2010) to 2026

Produces the outputs supporting Section 4.2.3 of the report:

  Table 3a (head-space decomposition):
    16_water_bal_table.csv

  Table 3b (volumetric partition):
    16_water_bal_vol_table.csv

  Table 1.4b (seasonal-recession partition):
    16_water_bal_rec_table.csv

  Figure 8 (two-panel combined):
    16_water_bal_bar_ms.png         — manuscript (white, 300 dpi)
    16_water_bal_bar_lay.png        — lay version (coloured background)

  Panel (a): Head-space SSM decomposition
    Recharge (β₁·P̄) vs ET draw (β₂·PET̄) + Drainage (β₃·h̄_disp)
    The balance closes to < 2.5% residual in all clusters.

  Panel (b): Volumetric water balance partition
    P vs Losses (ET + Drainage + Interception)
    ET/Drainage boundary bracketed by two independent methods:
      - SSM headspace β₂/β₃ ratio
      - Seasonal recession curve analysis (winter vs summer decline rates)
    Interception (config.FOREST_INTERCEPTION of P, forest clusters only;
    Freeman 2008) appears
    identically on both input and loss bars, cancelling in the net surplus.

Head-space components (m/month):
    Recharge     =  β₁ · P̄             (m head per m rainfall)
    ET draw      =  β₂ · PET̄           (m head per m PET)
    Drainage     =  β₃ · h̄_disp        (m head per m displacement above datum)
    h_disp       =  DRAINAGE_DATUM + h  (displacement above drainage base)

Volumetric water balance (mm/yr):
    P            =  measured rainfall (RAF Valley, identical for all clusters)
    PET          =  Thornthwaite PET (identical for all clusters)
    Pᵢ           =  0.24 × P (forest only; measured by Freeman 2008; D-365)
    Net recharge =  P − Pᵢ  (throughfall)
    ET + drainage=  P_net, split by the cluster's drainage fraction (1.22.0, D-349 (3):
                    interception's water loss is carried by beta_1, so the split
                    is of throughfall; D-370)

    Pᵢ is subtracted ONCE, from the input, and appears on the loss bar as part of
    total evaporation, Pᵢ + P_net·(1 − df): it is counted once as a loss and is
    not added on top of the split (1.22.0; the two appearances no longer cancel in
    a net surplus). It is NOT computed as PET − Pᵢ. That identity states the energy partition correctly as
    an ANNUAL MEAN, but it is not what this script evaluates and it cannot be
    evaluated monthly: 0.24·P exceeds Thornthwaite PET in December and January
    (23.0 vs 18.8 mm, 20.4 vs 16.9 mm), so the residual demand would go negative.
    Wet-canopy evaporation is advection-driven and routinely outruns the
    temperature-based demand of the same month. See INTERCEPTION_TREATMENT.md §4.
    P − PET      =  computed at runtime from the live climate record
                    (RAF Valley, 2005–present). No figure is quoted here
                    deliberately: it moves with every climate update. The
                    live value is written to the pipeline_site_observations.csv
                    registry (key: 'site_p_minus_pet_annual') and to
                    16_water_bal_vol_table.csv (column P_minus_PET_mm_yr);
                    read it from there.

    The ET/Drainage partition is estimated by two independent methods:
      SSM:       ratio of β₂·PET̄ to β₃·h̄_disp from the closed headspace balance
      Recession: ratio of winter to summer hydrograph recession rates

The displacement datum (DRAINAGE_DATUM) is imported from utils/config.py.
It was identified by sensitivity analysis (Script 03, output 03_08) as the
minimum depth below ground at which all five cluster β₃ values are positive
and significant (p < 0.05), ensuring physically consistent Darcy-compatible
drainage behaviour. See Section 3.4.1 of the report.

References:
    Freeman, S. (2008) Hydrological impact of Corsican pine at Newborough Warren.
    Healy, R.W. & Cook, P.G. (2002) Using groundwater levels to estimate recharge.
    Hollingham, M. (2026) Hydrogeological Dynamics... Newborough Warren.
    von Asmuth, J.R. et al. (2002) Transfer function-noise modelling. WRR 38(12).
    Knotters, M. & Bierkens, M.F.P. (2000) Physical basis of time series models
      for water table depths. WRR 36(1), 181–188.
"""

__version__ = "1.25.3"  # 2026-12-30 (changelog 2026-12-30b; second review of Paper 1): panel (b)'s reference lines and their labels are the complete-year means the table gives (P 1010, PET 654), not every reporting month's. Figure only. Was "1.25.2"  # 2026-12-25 (T-229, D-342; Martin asked for the report's out-of-date figures to be fixed): 16_water_bal_bar_ms/_lay.png: panel titles and notes say "SSM" (titles "(SSM)", "partition from the SSM"), the datum bracket "Fixed-floor boundary", in place of "Model B" / "Model A"; the barred P, PET and h_disp are written "mean P", "mean PET", "mean h_disp"; the x tick labels are wrapped so neighbours no longer overlap, the D/ET percentages go on two lines, the notes are wrapped to the axes so they no longer widen the canvas, and panel (b)'s legend moves under the axis so the blank right quarter (xlim to len + 1.2) is gone. Figure labels and layout only; every CSV, key and value unchanged. Was "1.25.1"  # 2026-12-05 (D-370; Martin 12:51 card review-2026-12-05-d370-followons, E): docstring and the 1.22.0 split comment to D-370 and Pᵢ (D-365) - interception's water loss is carried by beta_1, beta_2 may carry its energy use; the loss bar no longer "cancels" (1.22.0 arithmetic). Comments only: no output moves. Was "1.25.0"  # 2026-12-03 (J-40, D-362; Martin: "we need to calculate a per-well value. And make the pipeline additions necessary"; "yes, 8 months is fine"): compute_recession_per_well() applies compute_recession_partition() to each reference well on 01_wells_clean.csv, the series the centroids average; 16_water_bal_rec_per_well.csv and rec_drain_frac_* report numbers (network and by land cover). The method was fixed before the first run (survey §7). Additive: no existing value moves. Was "1.24.0"  # 2026-11-29 (Martin: "have script 16 output the [forest] evaporation figures so they can be quoted"): per group water_balance_pet_pm_mm_yr, water_balance_winter_allowance_mm_yr, water_balance_et_total_bydiff_mm_yr and water_balance_drain_floor_mm_yr (the 669 / 84 / 710 / 132 mm/yr Paper 1 and Paper M quote). Additive. Was "1.23.0"  # 2026-11-28 (D-022 Note, Martin approved): site_cap_means(); report numbers water_balance_cap_mm_yr, water_balance_et_total_over_cap and water_balance_et_total_bydiff_over_cap per group, the cap being Penman-Monteith PET plus the November-February interception at the forest groups; the C4 comment no longer gives "its total evaporation exceeds PET" as a reason for the flag. No existing value moves. Was "1.22.0"  # 2026-11-27 (D-349 (3) B1, A14): the volumetric split at the forest groups is of THROUGHFALL, rain less FOREST_INTERCEPTION: drainage = P_net*df, evaporation after interception = P_net*(1-df), total evaporation = I + P_net*(1-df). Interception sits in recharge, not in evaporation (a fit on gross rain absorbs I = F*P as (1-F)*beta_1; C3f's beta_1 is 0.751 of C3o's), so the 1.15.0 rationale (beta_2*PET carries the canopy loss) is withdrawn. Open groups are unchanged (P_net = P). Partition_identified (Model B beta_3 p < 0.05) flags the row whose split is not an estimate (C4); report numbers carry it. The rainfall note and docstring state the window: complete calendar years from RECORD_FIT_START (2010-2025), Script 00's mean_annual_rain_record_fit_window, not mean_annual_rain_well_record (2006-2025). Was "1.21.0"  # 2026-11-27 (D-348): comments name the forest groups C4 and C3f; the balance reads Script 03's cluster-level centroids, no code change. Was "1.20.0"  # Hollingham (2026) — 2026-11-26 (D-347): the water balance is computed from
#   config.RECORD_FIT_START (January 2010), the window of the coefficients it uses.
# 1.19.1  # Hollingham (2026) — 2026-11-24. The site-wide P and PET are the mean over COMPLETE calendar
#   years (site_annual_means, Script 00's definition: 891 mm), not mean monthly x 12 over every reporting month, which the
#   2005 and 2026 part-years pulled to 889 mm. The registry's site P - PET keeps its every-month basis.
# 1.19.0  # Hollingham (2026) — 2026-11-24 (Paper 1 review, Martin: "I'm tempted just to cite 891mm as
#   the average for all"). Table 7 / Paper 1 Table 3 and panel (b) give every cluster the site-wide P and PET (mean over
#   every reporting month) instead of its own fitted months; P is one value, not 889-893.
# 1.18.1  # Hollingham (2026) — 2026-11-24 (T-221, Martin: "approve"). The *_lo/_hi key Notes said
#   "the three estimators"; they now name the two that set the range. Notes only; no value changes.
# 1.18.0  # Hollingham (2026) — 2026-11-24 (T-221, D-334). The partition range (Lo/Hi_drain_frac, the
#   *_lo/_hi keys, Figure 11b's hatched band) spans Model B and the recession ratio only; the depth-dependent estimator,
#   floor-dependent like Model A, stays in DDP_* as a record.
# "1.17.0"  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "1.16.0"  # Hollingham (2026) - 2026-11-22. Drainage by difference (recharge - atmospheric draw) beside
#   Model B's beta_3 drainage: 16_water_bal_table Drainage_bydiff_B_*, 16_water_bal_vol_table Bydiff_* / *_bydiff_mm_yr.
#   Paper 1 Tables 2-3 print C4 from these, marked, because Model B does not identify C4's beta_3 (Martin).
__version_prev__ = "1.15.0"  # Hollingham (2026) - 2026-11-17 (T-213 review Q3; Martin: "Fix Script 16"). The SSM is fitted on
#   gross rainfall and above-canopy PET, so beta_2*PET already carries the canopy's interception loss. The volumetric
#   split now applies to GROSS rainfall: Drain = P*df, ET_total = P*(1-df) with interception inside it, ET (after
#   interception) = ET_total - I. Until 1.14.0 the split was applied to P_net and I added on top, counting the canopy
#   loss twice (C4 total evaporation 695 mm/yr, 1.06 x PET; now 633 mm/yr, 0.97 x PET). Figure panel (b) stacks
#   ET, I, drainage. Column and key names unchanged.
__version_prev__ = "1.14.0"  # Hollingham (2026) - 2026-11-17 (D-334, T-213; Martin: "drop the Model A column", "do it now").
#   The partition range (Lo/Hi_drain_frac, Spread_pp, the report keys *_lo/_hi, the hatched band of Figure 11b) spans
#   Model B, the depth-dependent model and the recession ratio; Model A's fraction stays in SSM_drain_frac and the
#   *_A_pct keys as the robustness record but no longer widens the range. The figure drops the Model A datum bracket;
#   the recession table keeps its datum columns. Table 5 (table_configs) now shows the Model B columns.
# 1.13.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). Script 03 1.31.0 writes Model B in
#   03_03's headline columns, so the Model A bracket now reads the *_model_a columns (beta_*_model_a, LCSC_percent_model_a;
#   values unchanged) and Model B, the headline, is read from 03_03 itself (alpha, beta_*, implied_datum_m) in place of
#   03_16 (the same centroid fit): its drainage is beta_3 * (h + implied_datum_m) = beta_3 * (DRAINAGE_DATUM + h) - alpha,
#   never B's beta_3 at the fixed datum. A centroid whose implied base is not below ground is left out of the B
#   partition and counted (water_balance_n_clusters_model_b_excluded_datum). The closure keys water_balance_residual_pct and
#   water_balance_closure_max_pct now carry Model B's closure; Model A's moves to *_model_a.
# 1.12.1  # Hollingham (2026) - 2026-11-11. Docstring only: its first line now says what the script does, for pipeline_index.html (T-197 follow-up). No code change.
# 1.12.0  # Hollingham (2026) - 2026-10-27 (D-283; Martin 02:37 "lets adopt it, but we also need the c4 and
#   c5 ET/ drainage partition estimates", 02:41 "proceed"). The headline ET/drainage partition is Model B's (03_16 centroid:
#   drainage = beta_3_B * h_disp - alpha_B, the same at every datum); the range spans Model A, Model B, the depth-dependent
#   model and the recession ratio (Lo/Hi_drain_frac). Until 1.11.0 the headline was the midpoint of Model A and the
#   recession ratio. Table 7 and Figure 8 follow (panel (a) is Model B's decomposition); the forest clusters carry
#   interception as before. water_balance_* partition report numbers per cluster.
# 1.11.0  # Hollingham (2026) - 2026-10-27 (D-279; Martin 01:25 "3rd estimator - additive"). The
#   volumetric and recession tables gain the depth-dependent estimator (Script 15 1.8.0, full record):
#   DDP_drain_frac / DDP_ET_frac, and DDP_drain_mm_yr / DDP_ET_mm_yr in the volumetric table. Additive: it does
#   not enter Mid_drain_frac or the lo/hi range, so no published value moves.
# 1.10.0  # Hollingham (2026) - 2026-10-14. Total evaporation (Martin 2026-10-14: "the paper implies
#   that ET in C2 is greater than in C4"; "add the I + ET column"): the volumetric table gains
#   ET_total_mid/lo/hi_mm_yr = I + ET, the canopy interception plus the evaporation after it, so a
#   table can show a forest's whole evaporative loss. No existing column moves.
# 1.9.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the lowest, highest and approximate annual rainfall across the clusters of the
#   volumetric balance (Table 7 P_mm_yr); new rows water_balance_P_mm_yr_min, _max and _mean, from
#   each cluster's own mean monthly P x 12 x 1000, as Table 7 computes it. No existing value moves.
# 1.8.0  # Hollingham (2026) - 2026-10-03. T-101 (Martin: Table 6 and Figure 11b carry the
#   admissible datum range): the recession table gains the SSM drainage fraction at the shallowest and
#   deepest admissible datum (Script 03 partition_drainage_share_pct_at_min_datum / _at_max_datum) and
#   those datums; Figure 11b draws that range as a bracket at each loss bar, separate from the hatched
#   SSM-recession band, which is unchanged, as is Table 7's mid-point.
# 1.7.0  # Hollingham (2026) - 2026-09-30. Each cluster's own forcing in the
#   volumetric balance (Martin 2026-09-30, option a): Table 7 (16_water_bal_vol_table.csv) and
#   Figure 11b panel (b) used C1's P and PET ("same for all") for every cluster, although each
#   cluster's partition is computed over its own fitted months, so C2/C3/C5 carried a rainfall
#   0.7-3.8 mm/yr off their own (under 0.5 %). P, PET, interception and P_net are now per cluster.
#   The site-wide P - PET registry value (site_p_minus_pet_annual) and panel (b)'s reference lines
#   use the climate over every month any cluster reports (site_climate_means), not C1's months.
#   The head-space table and its report numbers do not move.
# 1.6.0  # Hollingham (2026) - 2026-09-27. T-84: the climate forcing is
#   emitted — water_balance_P_mean_mm / _PET_mean_mm per cluster and their network
#   min/max — and panel (a)'s footnote states the range. It said "All clusters receive
#   identical forcing: P̄ = …" and printed the FIRST cluster's mean; the means differ in
#   the first decimal because each cluster averages over its own wells' months. No
#   balance term moves.
# v1.5.0  # Hollingham (2026) - 2026-09-21. Emits 16_report_numbers.csv:
#   the closure of the head-space balance, |Residual| / Total_loss in per cent, per
#   cluster and its maximum. The front matter, report11 §4.9 and report12 quote
#   "closes to within 1.8%" and the figure was a ratio of two table cells nothing
#   emitted (proof pass, 2026-09-21). No existing output moves.
#
# v1.4.0  # Hollingham (2026) - 2026-09-19. save_recession_table
#   gains ET_mm_month = |summer| - |winter|, the drainage/ET split in depth
#   units rather than as a ratio. Report Table 4b showed winter, summer and
#   a fraction; the subtraction between them was left to the reader and was
#   misread once on the day it shipped.
#
# v1.3.0  # Hollingham (2026) - 2026-09-19. The seasonal-recession
#   partition is now REPORTED, not just consumed: save_recession_table writes
#   16_water_bal_rec_table.csv with the winter and summer mean recession rates,
#   the month counts behind each, and the recession / SSM / midpoint drainage
#   fractions at full precision. The vol table rounds its fractions to 1 dp at
#   write time, which is not enough to tabulate the bracket. Report §4.2.3,
#   Table 1.4c. No existing output changes.
#
# v1.2.0  # Hollingham (2026) - 2026-08-31. SUMMER_MONTHS now imported from config.SUMMER_MINIMUM_MONTHS.
#   Batch two of the seasonal-windows migration (D-100): the window's
#   MONTHS ARE UNCHANGED and the constant is asserted equal to the literal it
#   replaced, in value and in type, read mechanically out of git HEAD. No
#   committed value moves.
#
# v1.1.3  # Hollingham (2026) — 2026-08-30. WINTER_MONTHS now imported
#   from config.WINTER_RECESSION_MONTHS — same months, one definition
#   (D-100). No behavioural change; asserted equal to the literal it replaced.
#
# v1.1.2  # Hollingham (2026) — 2026-08-26: removed stale P−PET literal from docstring (T-14 E10)
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

import pandas as pd
import numpy as np
import matplotlib

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import matplotlib.patches as mpatches

from utils.paths import (
    make_all_dirs, INT_REGIONAL_AVG, OUT_16_TABLE, OUT_16_VOL_TABLE,
    OUT_16_REC_TABLE, OUT_16_REC_PER_WELL, OUT_16_REPORT_NUMBERS,
    OUT_16_BAR_LAY, OUT_16_BAR_MS, OUT_03_MECHANISTIC_TABLE, OUT_03_REPORT_NUMBERS, OUT_15_REPORT_NUMBERS,
    OUT_03_MODEL_B_PERSISTENCE,
)
from utils.report_numbers_utils import ReportNumbers
from utils.config import (
    SUMMER_MINIMUM_MONTHS,
    WINTER_RECESSION_MONTHS, REC_PER_WELL_MIN_FALLS,
    BW_MODE, CLUSTER_LABELS as _CFG_LABELS, DRAINAGE_DATUM,
    FOREST_INTERCEPTION, FOREST_CIDS,
)
make_all_dirs()

# ── Constants ──────────────────────────────────────────────────────────────────
# FOREST_INTERCEPTION imported from config.py (Freeman 2008, 0.24).
# FOREST_CIDS imported from config.py — the forest groups (4, 5): C4 and C3f (D-348).

# Recession analysis seasons (calendar months)
WINTER_MONTHS = list(WINTER_RECESSION_MONTHS)   # Nov-Feb; March excluded
                                               # as transitional (D-100)
SUMMER_MONTHS = list(SUMMER_MINIMUM_MONTHS)

# ── Figure colours ─────────────────────────────────────────────────────────────
C_RECH  = "#4A90D9"   # blue — recharge
C_ET    = "#E8724A"   # warm orange — ET draw
C_DRAIN = "#7A6B5D"   # brown-grey — drainage
C_INTCP = "#5BA55B"   # green — interception
C_P     = "#4A7FB5"   # steel blue — rainfall

if BW_MODE:
    C_RECH  = "#888888"
    C_ET    = "#444444"
    C_DRAIN = "#aaaaaa"
    C_INTCP = "#cccccc"
    C_P     = "#666666"

# BW hatching patterns for water balance components
H_RECH  = ""      if not BW_MODE else ""
H_ET    = ""      if not BW_MODE else "///"
H_DRAIN = ""      if not BW_MODE else "..."
H_INTCP = ""      if not BW_MODE else "xxx"
H_P     = ""      if not BW_MODE else ""

# ── Label helpers ──────────────────────────────────────────────────────────────
def _two_line(label: str) -> str:
    """'C1 (Lake Edge)' -> 'C1\\n(Lake Edge)' for narrow figure x-axes."""
    if "(" in label:
        ctag, rest = label.split("(", 1)
        return f"{ctag.strip()}\n({rest.strip()}"
    return label

CLUSTER_LABELS_FIG = {cid: _two_line(label) for cid, label in _CFG_LABELS.items()}


def _tick_label(cid) -> str:
    """1.25.2 (T-229): the bar figure's x tick label, its parenthesis wrapped to ~11 characters a line so that
    neighbouring labels ("C3o (Western Dune, open)", "C4 (Main Forest)") no longer run into each other."""
    import textwrap
    head, _, rest = CLUSTER_LABELS_FIG[cid].partition("\n")
    return head + ("\n" + textwrap.fill(rest, width=11) if rest else "")


# ═══════════════════════════════════════════════════════════════════════════════
# DATA LOADING
# ═══════════════════════════════════════════════════════════════════════════════

def load_data():
    """Load regional averages and cluster-centroid SSM coefficients.

    Climate (P_mm, PET_mm) is taken directly from 03_regional_averages.csv,
    which already carries these columns — no separate climate file merge.
    Converted to metres in-script for consistency with β units (m/m).

    Betas come from 03_cluster_mechanistic_coefficients.csv (centroid
    headline fit with HEADLINE_LAG = 0, i.e. contemporaneous rainfall,
    and displacement datum). Column names:
    beta_1, beta_2, beta_3, drainage_datum_m.
    """
    df = pd.read_csv(INT_REGIONAL_AVG, parse_dates=["Date"])
    # D-347 (2026-11-26): the water balance is computed on the same record window as the fits it uses
    from utils.config import RECORD_FIT_START
    df = df[df["Date"] >= pd.Timestamp(RECORD_FIT_START)].reset_index(drop=True)

    # Convert P and PET from mm to metres (β coefficients are in m/m)
    df["P_m"]  = df["P_mm"]  / 1000.0
    df["PET"]  = df["PET_mm"] / 1000.0

    mech = pd.read_csv(OUT_03_MECHANISTIC_TABLE)
    # 1.13.0 (D-332): Script 03 1.31.0 writes Model B in the headline columns; the Model A bracket reads
    # Model A's own columns, renamed to the names this script uses internally for the A partition.
    _a = {"beta_1_recharge_model_a": "beta_1_recharge", "beta_2_atmospheric_draw_model_a": "beta_2_atmospheric_draw",
          "beta_3_drainage_model_a": "beta_3_drainage", "LCSC_percent_model_a": "LCSC_percent"}
    missing = [c for c in _a if c not in mech.columns]
    if missing:
        error(f"{OUT_03_MECHANISTIC_TABLE.name} lacks the Model A columns {missing}: re-run Script 03 (>= 1.31.0)")
        sys.exit(1)
    betas = mech.set_index("Cluster")[list(_a) + ["drainage_datum_m"]].rename(columns=_a)

    # Verify datum consistency
    file_datum = mech["drainage_datum_m"].iloc[0]
    if abs(file_datum - DRAINAGE_DATUM) > 0.01:
        warn(f"Datum mismatch: config.DRAINAGE_DATUM = {DRAINAGE_DATUM}, coefficients file = {file_datum}. Using file value.")

    return df, betas


def load_model_b() -> pd.DataFrame:
    """Model B, the free-intercept form, fitted to each cluster centroid on the full record (D-283, D-332).

    1.13.0 (D-332): read from Script 03's coefficient table (03_03, headline columns: alpha, beta_1..beta_3,
    implied_datum_m), which since Script 03 1.31.0 is Model B; until 1.12.1 from 03_16 (the same fit).
    Kept under this script's *_B names. A centroid whose implied base is not below ground
    (implied_datum_m <= 0) is dropped here and counted by the caller, as Scripts 39 and 44 do."""
    mech = pd.read_csv(OUT_03_MECHANISTIC_TABLE)
    need = ["alpha", "beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage", "pvalue_beta_3",
            "implied_datum_m", "LCSC_percent"]
    missing = [c for c in need if c not in mech.columns]
    if missing:
        error(f"{OUT_03_MECHANISTIC_TABLE.name} lacks the Model B columns {missing}: re-run Script 03 (>= 1.31.0)")
        sys.exit(1)
    mb = mech.set_index("Cluster")[need].rename(columns={
        "alpha": "alpha_B", "beta_1_recharge": "beta_1_B", "beta_2_atmospheric_draw": "beta_2_B",
        "beta_3_drainage": "beta_3_B", "pvalue_beta_3": "pvalue_beta_3_B", "implied_datum_m": "implied_datum_B",
        "LCSC_percent": "LCSC_B"})
    mb.index = mb.index.astype(int)
    out = mb[~(mb["implied_datum_B"] > 0)]
    for cid, r in out.iterrows():
        warn(f"C{cid}: Model B implied drainage base {r['implied_datum_B']:+.2f} m is not below ground; "
             f"left out of the Model B partition (D-332)")
    mb.attrs["excluded_datum"] = {int(c): float(v) for c, v in out["implied_datum_B"].items()}
    return mb[mb["implied_datum_B"] > 0]


# ═══════════════════════════════════════════════════════════════════════════════
# HEADSPACE WATER BALANCE
# ═══════════════════════════════════════════════════════════════════════════════

def compute_headspace(df, betas, mb=None):
    """Compute mean monthly head-space water balance components.

    SSM equation (displacement formulation, HEADLINE_LAG = 0):
        Δh = β₁·P(t) − β₂·PET(t) − β₃·h_disp_prev(t)

    where h_disp = DRAINAGE_DATUM + h_depth (displacement above datum)
    and h_disp_prev is end-of-previous-month displacement (the drainage
    term uses end-of-previous-month head, not contemporaneous).

    Components:
        Recharge  = β₁ · P̄        (mean monthly, m/month)
        ET draw   = β₂ · PET̄      (mean monthly, m/month)
        Drainage  = β₃ · h̄_disp   (mean monthly, m/month)
        Residual  = Recharge − (ET draw + Drainage)
    """
    datum = betas["drainage_datum_m"].iloc[0]

    col_map = {cid: f"C{cid}" for cid in sorted(_CFG_LABELS.keys())
               if f"C{cid}" in df.columns}
    summary = {}

    for cid, col in col_map.items():
        sub = df[[col, "P_m", "PET"]].dropna()
        b1 = betas.loc[cid, "beta_1_recharge"]
        b2 = betas.loc[cid, "beta_2_atmospheric_draw"]
        b3 = betas.loc[cid, "beta_3_drainage"]
        lcsc = betas.loc[cid, "LCSC_percent"]

        P_m   = sub["P_m"].mean()
        PET_m = sub["PET"].mean()
        h_depth_mean = sub[col].mean()            # negative (below surface)
        h_disp_mean  = datum + h_depth_mean        # displacement above datum

        recharge   = b1 * P_m
        et_draw    = b2 * PET_m
        drainage   = b3 * h_disp_mean
        total_loss = et_draw + drainage
        residual   = recharge - total_loss

        drain_pct = 100.0 * drainage / total_loss if total_loss > 0 else 0
        et_pct    = 100.0 * et_draw / total_loss if total_loss > 0 else 0

        # 1.12.0 (D-283): Model B's partition on the same months. Its drainage is the head term less
        # the intercept, beta_3_B * h_disp - alpha_B: a datum shift moves the intercept and nothing else,
        # so this split is the same at every datum and rests on beta_1_B and beta_2_B.
        if mb is not None and len(mb) and cid in mb.index:
            m = mb.loc[cid]
            rB, eB = m["beta_1_B"] * P_m, m["beta_2_B"] * PET_m
            # 1.13.0 (D-332): at Model B's own implied base, beta_3_B * (h + implied_datum_B), which is
            # beta_3_B * (DRAINAGE_DATUM + h) - alpha_B exactly; never B's beta_3 at the fixed datum alone.
            h_disp_B = h_depth_mean + m["implied_datum_B"]
            dB = m["beta_3_B"] * h_disp_B
            lB = eB + dB
            bpart = dict(recharge_B=rB, et_draw_B=eB, drainage_B=dB, total_loss_B=lB, residual_B=rB - lB,
                         drain_pct_B=100.0 * dB / lB if lB > 0 else np.nan,
                         et_pct_B=100.0 * eB / lB if lB > 0 else np.nan,
                         b1_B=m["beta_1_B"], b2_B=m["beta_2_B"], b3_B=m["beta_3_B"], alpha_B=m["alpha_B"],
                         p_b3_B=m["pvalue_beta_3_B"], implied_datum_B=m["implied_datum_B"],
                         h_disp_mean_B=h_disp_B, lcsc_B=m["LCSC_B"])
        else:
            bpart = dict(recharge_B=np.nan, et_draw_B=np.nan, drainage_B=np.nan, total_loss_B=np.nan,
                         residual_B=np.nan, drain_pct_B=np.nan, et_pct_B=np.nan, b1_B=np.nan, b2_B=np.nan,
                         b3_B=np.nan, alpha_B=np.nan, p_b3_B=np.nan, implied_datum_B=np.nan,
                         h_disp_mean_B=np.nan, lcsc_B=np.nan)

        summary[cid] = dict(**bpart,
            lcsc=lcsc, b1=b1, b2=b2, b3=b3,
            P_m=P_m, PET_m=PET_m,
            h_depth_mean=h_depth_mean, h_disp_mean=h_disp_mean,
            recharge=recharge, et_draw=et_draw, drainage=drainage,
            total_loss=total_loss, residual=residual,
            drain_pct=drain_pct, et_pct=et_pct,
        )

    return summary


# ═══════════════════════════════════════════════════════════════════════════════
# RECESSION ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

def compute_recession_partition(df):
    """Estimate ET/drainage partition from seasonal recession rates.

    Winter recession (Nov–Feb, PET low) ≈ drainage only.
    Summer recession (Jun–Sep, PET high) = drainage + ET.
    Ratio winter/summer gives drainage fraction of summer losses.

    Returns dict {cid: drain_frac} where drain_frac = winter_rate / summer_rate.
    """
    df = df.copy()
    df["month"] = df["Date"].dt.month

    col_map = {cid: f"C{cid}" for cid in sorted(_CFG_LABELS.keys())
               if f"C{cid}" in df.columns}

    recession = {}
    for cid, col in col_map.items():
        s = df[["month", col]].copy()
        s["dh"] = df[col].diff()
        rec = s[s["dh"] < 0]

        w = rec[rec["month"].isin(WINTER_MONTHS)]["dh"].mean()
        sm = rec[rec["month"].isin(SUMMER_MONTHS)]["dh"].mean()

        if pd.notna(w) and pd.notna(sm) and sm < 0:
            recession[cid] = {
                "winter_rate": w,
                "summer_rate": sm,
                "drain_frac": w / sm,    # fraction of summer recession = drainage
                "et_frac": 1 - w / sm,   # fraction = ET
                "n_winter": len(rec[rec["month"].isin(WINTER_MONTHS)]),
                "n_summer": len(rec[rec["month"].isin(SUMMER_MONTHS)]),
            }
        else:
            recession[cid] = {"drain_frac": np.nan, "et_frac": np.nan}

    return recession


def compute_recession_per_well():
    """D-362 (J-40, 2026-12-03): compute_recession_partition()'s ratio at each reference well, nothing else changed.

    Input: each of the 66 reference wells' monthly series in 01_wells_clean.csv (the series Script 03 averages into
    the centroids), from RECORD_FIT_START as load_data() cuts the centroids. A step dh is used only when both months
    are read (the calendar is complete, so a gap gives NaN and is never bridged). Falling months only; the ratio of
    the mean winter fall to the mean summer fall. A well gets a ratio only with at least REC_PER_WELL_MIN_FALLS
    falling months in EACH season (fixed before the first run); the rest are kept in the table with no ratio."""
    from utils.config import RECORD_FIT_START
    from utils.paths import INT_WELLS_CLEAN, INT_MASTER_DATA
    wells = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True).sort_index()
    wells = wells.asfreq("MS")
    master = pd.read_csv(INT_MASTER_DATA)
    rows = []
    for r in master.itertuples():
        name = r.Name_Original
        h = pd.to_numeric(wells[name], errors="coerce")
        dh = h.diff()
        dh = dh[dh.index >= pd.Timestamp(RECORD_FIT_START)]
        fall = dh[dh < 0]
        w = fall[fall.index.month.isin(WINTER_MONTHS)]
        sm = fall[fall.index.month.isin(SUMMER_MONTHS)]
        ok = len(w) >= REC_PER_WELL_MIN_FALLS and len(sm) >= REC_PER_WELL_MIN_FALLS and sm.mean() < 0
        rows.append(dict(well=name, Land_Cover=r.Land_Cover,
                         winter_rate=w.mean() if len(w) else np.nan, n_winter=len(w),
                         summer_rate=sm.mean() if len(sm) else np.nan, n_summer=len(sm),
                         rec_drain_frac=(w.mean() / sm.mean()) if ok else np.nan,
                         meets_min=bool(ok)))
    return pd.DataFrame(rows)


def save_recession_per_well(per: pd.DataFrame, path) -> None:
    per.to_csv(path, index=False, float_format="%.6g")
    saved(f"{path.name} ({int(per['meets_min'].sum())} of {len(per)} wells with a ratio)")


def add_recession_per_well_numbers(rr, per: pd.DataFrame) -> None:
    """Report numbers for the per-well ratio: median, 10th and 90th percentile and n, for the network and by land
    cover, with the median falling-month counts behind them (D-362)."""
    ok = per[per["meets_min"]]
    groups = [("all", ok)] + [(lc, ok[ok["Land_Cover"] == lc]) for lc in sorted(ok["Land_Cover"].unique())]
    for name, g in groups:
        f = g["rec_drain_frac"]
        rr.add(f"rec_drain_frac_median_{name}", f.median(), unit="fraction",
               note=f"median over wells of the per-well recession ratio (winter over summer mean fall); n = {len(g)} "
                    f"wells with >= {REC_PER_WELL_MIN_FALLS} falling months in each season (D-362)")
        rr.add(f"rec_drain_frac_p10_{name}", f.quantile(0.10), unit="fraction",
               note=f"10th percentile over wells of the per-well recession ratio; n = {len(g)} (D-362)")
        rr.add(f"rec_drain_frac_p90_{name}", f.quantile(0.90), unit="fraction",
               note=f"90th percentile over wells of the per-well recession ratio; n = {len(g)} (D-362)")
        rr.add(f"rec_drain_frac_n_{name}", len(g), unit="wells",
               note=f"wells with >= {REC_PER_WELL_MIN_FALLS} falling winter and summer months (D-362)")
        rr.add(f"rec_n_winter_median_{name}", g["n_winter"].median(), unit="months",
               note="median over those wells of the falling winter (Nov-Feb) months behind the ratio (D-362)")
        rr.add(f"rec_n_summer_median_{name}", g["n_summer"].median(), unit="months",
               note="median over those wells of the falling summer (Jun-Sep) months behind the ratio (D-362)")
    rr.add("rec_drain_frac_n_below_min", int((~per["meets_min"]).sum()), unit="wells",
           note=f"reference wells without a per-well ratio: fewer than {REC_PER_WELL_MIN_FALLS} falling months in a "
                "season; listed in 16_water_bal_rec_per_well.csv (D-362)")


# ═══════════════════════════════════════════════════════════════════════════════
# TABLE OUTPUTS
# ═══════════════════════════════════════════════════════════════════════════════

def save_headspace_table(summary, path):
    """Save Table 3a: head-space water balance decomposition."""
    rows = []
    for cid in sorted(summary.keys()):
        s = summary[cid]
        rows.append({
            "Cluster": cid,
            "Label": _CFG_LABELS[cid],
            "beta_1_recharge": s["b1"],
            "beta_2_atmospheric_draw": s["b2"],
            "beta_3_drainage": s["b3"],
            "LCSC_pct": s["lcsc"],
            "P_mean_m_month": s["P_m"],
            "PET_mean_m_month": s["PET_m"],
            "h_disp_mean_m": s["h_disp_mean"],
            "Recharge_m_month": s["recharge"],
            "ET_draw_m_month": s["et_draw"],
            "Drainage_m_month": s["drainage"],
            "Total_loss_m_month": s["total_loss"],
            "Residual_m_month": s["residual"],
            "Drainage_pct": s["drain_pct"],
            "ET_pct": s["et_pct"],
            # 1.12.0 (D-283): Model B on the same months
            "alpha_B": s["alpha_B"],
            "beta_1_B": s["b1_B"],
            "beta_2_B": s["b2_B"],
            "beta_3_B": s["b3_B"],
            "pvalue_beta_3_B": s["p_b3_B"],
            "implied_datum_B_m": s["implied_datum_B"],     # 1.13.0 (D-332)
            "h_disp_mean_B_m": s["h_disp_mean_B"],
            "Recharge_B_m_month": s["recharge_B"],
            "ET_draw_B_m_month": s["et_draw_B"],
            "Drainage_B_m_month": s["drainage_B"],
            "Total_loss_B_m_month": s["total_loss_B"],   # 1.14.0 (D-334): Table 5 is Model B's
            "Residual_B_m_month": s["residual_B"],
            "Drainage_B_pct": s["drain_pct_B"],
            "ET_B_pct": s["et_pct_B"],
            "LCSC_B_pct": s["lcsc_B"],                   # 1.14.0: Script 03's headline (Model B) LCSC
            # 1.16.0: drainage BY DIFFERENCE (recharge less atmospheric draw, the balance closed), for a cluster
            # whose beta_3 Model B does not identify (C4, p = 0.45): Paper 1 Tables 2-3 print it, marked (Martin).
            "Drainage_bydiff_B_m_month": s["recharge_B"] - s["et_draw_B"],
            "Drainage_bydiff_B_pct": 100.0 * (s["recharge_B"] - s["et_draw_B"]) / s["recharge_B"],
            "ET_bydiff_B_pct": 100.0 * s["et_draw_B"] / s["recharge_B"],
        })
    pd.DataFrame(rows).to_csv(path, index=False, float_format="%.6f")
    saved(f"{path.name}")


def site_climate_means(df):
    """(P_m, PET_m): mean monthly climate over every month in which any cluster reports.

    The site-wide forcing for quantities that belong to no one cluster (the registry's
    site P - PET, panel (b)'s reference lines). Each cluster's own balance keeps its own
    months (compute_headspace); this is the union of them, not C1's.
    """
    cols = [f"C{cid}" for cid in sorted(_CFG_LABELS.keys()) if f"C{cid}" in df.columns]
    sub = df[df[cols].notna().any(axis=1)][["P_m", "PET"]].dropna()
    return float(sub["P_m"].mean()), float(sub["PET"].mean())


def site_annual_means(df):
    """(P_mm_yr, PET_mm_yr): the mean over the COMPLETE calendar years in which any cluster reports (1.19.1).

    Script 00's definition (complete calendar years), on THIS script's frame, which starts at RECORD_FIT_START (D-347):
    the years 2010-2025, Script 00's mean_annual_rain_record_fit_window. It is not mean_annual_rain_well_record
    (2006-2025), which is about 5 mm higher (1.22.0, D-349 A14: the note said they were equal). A mean monthly value
    x 12 over every reporting month (1.19.0) is pulled off by the part-year at the record's end.
    """
    cols = [f"C{cid}" for cid in sorted(_CFG_LABELS.keys()) if f"C{cid}" in df.columns]
    sub = df[df[cols].notna().any(axis=1)][["Date", "P_m", "PET"]].dropna()
    yr = sub.groupby(sub["Date"].dt.year)
    full = yr.size()[lambda n: n == 12].index
    ann = yr[["P_m", "PET"]].sum().loc[full] * 1000.0
    return float(ann["P_m"].mean()), float(ann["PET"].mean())


def site_cap_means(df):
    """1.23.0 (D-022 Note, Martin approved 2026-11-28): (PM_mm_yr, winter_I_mm_yr) over the same complete years as
    site_annual_means: Thornthwaite scaled month by month to Penman-Monteith (utils.pet_alternatives
    .pm_ratio_climatology, for the CAP only: the model stays forced with Thornthwaite), and FOREST_INTERCEPTION of the
    November-February rain, the winter allowance for wet-canopy evaporation drawn from the passing air. A forest
    group's total evaporative loss I + ET is held to PM + winter_I; an open group's to PM."""
    from utils.pet_alternatives import pm_ratio_climatology
    cols = [f"C{cid}" for cid in sorted(_CFG_LABELS.keys()) if f"C{cid}" in df.columns]
    sub = df[df[cols].notna().any(axis=1)][["Date", "P_m", "PET"]].dropna().copy()
    yr = sub.groupby(sub["Date"].dt.year)
    full = yr.size()[lambda n: n == 12].index
    sub = sub[sub["Date"].dt.year.isin(full)]
    r = pm_ratio_climatology()
    sub["PM"] = sub["PET"] * sub["Date"].dt.month.map(r).to_numpy(dtype=float)
    sub["Iw"] = np.where(sub["Date"].dt.month.isin([11, 12, 1, 2]), FOREST_INTERCEPTION * sub["P_m"], 0.0)
    ann = sub.groupby(sub["Date"].dt.year)[["PM", "Iw"]].sum() * 1000.0
    return float(ann["PM"].mean()), float(ann["Iw"].mean())


def partition_estimates(s: dict, r: dict, ddp_frac=np.nan) -> dict:
    """1.12.0 (D-283): the drainage fraction of the loss by each estimator, the headline and its range.
    Headline: Model B (falls back to Model A where Model B is absent). Range: the lowest and highest
    of Model B, the depth-dependent model and the recession ratio, wherever each exists. 1.14.0 (D-334):
    Model A's fraction stays in est["A"] (the robustness record) but no longer widens the range."""
    est = {"A": s["drain_pct"] / 100.0, "B": s.get("drain_pct_B", np.nan) / 100.0,
           "DDP": ddp_frac, "Rec": r.get("drain_frac", np.nan)}
    # 1.18.0 (T-221, D-334): the depth-dependent estimator is a floor-dependent reading, so like Model A it stays in
    # est["DDP"] and the DDP_* columns as a record but no longer widens the range: the band is Model B and the recession.
    vals = [v for k, v in est.items() if k not in ("A", "DDP") and pd.notna(v)]
    head = est["B"] if pd.notna(est["B"]) else est["A"]
    return dict(est=est, mid=head, lo=min(vals), hi=max(vals))


def save_volumetric_table(summary, recession, path, site_P_m, site_PET_m, ddp=None, site_annual=None):
    """Save Table 3b: volumetric water balance partition.

    Shows P, I, and the ET/Drainage partition bracketed by SSM and recession
    methods. No Sy-dependent conversion — the partition is derived from
    headspace ratios (SSM) and observed recession rates.
    """
    site_P_annual = site_P_m * 12 * 1000       # mm/yr, over every reporting month (the registry's site P - PET)
    site_PET_annual = site_PET_m * 12 * 1000
    # 1.19.1: the table's P and PET are the complete-calendar-year means (site_annual_means), as Script 00 quotes them
    tab_P_annual, tab_PET_annual = site_annual if site_annual else (site_P_annual, site_PET_annual)

    # Publish the site-wide P − PET to the observations registry for
    # downstream consumers (and to satisfy the "no hardcoded values"
    # principle — see Item E11 in flags log).  Cluster-invariant
    # because P and PET come from the single climate record.
    from utils.site_observations import update_site_observation
    update_site_observation("site_p_minus_pet_annual",
                            (site_P_annual - site_PET_annual) / 1000.0,  # to m/yr
                            producer_script="16")

    rows = []
    for cid in sorted(summary.keys()):
        s = summary[cid]
        r = recession.get(cid, {})
        # 1.19.0 (Martin 2026-11-24, Paper 1 review): one site-wide P and PET for every cluster, the mean over every
        # reporting month (site_climate_means). Until 1.18.1 each cluster used its own fitted months (1.7.0), which
        # printed P as 889-893 mm/yr and read as if the clusters got different rain. The head-space fractions are
        # unchanged; applying them to the site mean moves no figure by more than 2 mm/yr.
        P_annual = tab_P_annual
        PET_annual = tab_PET_annual

        is_forest = cid in FOREST_CIDS
        I_val = FOREST_INTERCEPTION * P_annual if is_forest else 0.0
        P_net = P_annual - I_val

        # SSM partition (from headspace ratios): Model A, and Model B (1.12.0, D-283)
        ssm_drain_frac = s["drain_pct"] / 100.0
        ssm_et_frac = s["et_pct"] / 100.0

        # Recession partition
        rec_drain_frac = r.get("drain_frac", np.nan)
        rec_et_frac = r.get("et_frac", np.nan)

        # 1.12.0 (D-283): the headline is Model B's fraction; the range spans the four estimators
        # (until 1.11.0 the midpoint of Model A and the recession ratio, and the range between them)
        pe = partition_estimates(s, r, (ddp or {}).get(cid, np.nan))
        df_mid, df_lo, df_hi = pe["mid"], pe["lo"], pe["hi"]
        # 1.22.0 (D-349 (3), B1; Martin 2026-11-27): the split is of THROUGHFALL at the forest groups. The SSM is
        # fitted on gross rainfall, so an interception loss P_i = F*P sits in RECHARGE: the regression absorbs it as
        # (1 - F)*beta_1 (C3f's beta_1 is 0.75 of C3o's, the same hydrogeology in the open). beta_2*PET may carry part
        # of its energy use (C3f's beta_2 is 0.68 of C3o's), not separable from rooting and water-table depth (D-370,
        # 2026-12-05, which withdrew this comment's earlier "beta_2*PET does not carry it"; Script 03
        # c3f_over_c3o_beta_1_recharge / _beta_2_atmospheric_draw). The 1.15.0 rationale (beta_2*PET carries the canopy loss; split gross rain) is withdrawn: on gross
        # rain C3f drained more than any open group. Drainage = P_net*df, evaporation after interception =
        # P_net*(1-df), total evaporation = I + P_net*(1-df). Open groups: P_net = P, nothing moves. C4's row is
        # flagged: its beta_3 is not identified, so its split is not an estimate. (1.23.0: its total evaporation,
        # above Thornthwaite PET, is inside the cap of the D-022 Note: Penman-Monteith PET plus the winter interception.)
        Pg = P_net
        identified = bool(pd.notna(s.get("p_b3_B")) and s["p_b3_B"] < 0.05)

        rows.append({
            "Cluster": cid,
            "Label": _CFG_LABELS[cid],
            "P_mm_yr": P_annual,
            "PET_mm_yr": PET_annual,
            "I_mm_yr": I_val,
            "P_net_mm_yr": P_net,
            "P_minus_PET_mm_yr": P_annual - PET_annual,
            "SSM_drain_frac": ssm_drain_frac,
            "SSM_ET_frac": ssm_et_frac,
            "B_drain_frac": pe["est"]["B"],
            "B_ET_frac": 1.0 - pe["est"]["B"],
            "Rec_drain_frac": rec_drain_frac,
            "Rec_ET_frac": rec_et_frac,
            "Mid_drain_frac": df_mid,
            "Lo_drain_frac": df_lo,
            "Hi_drain_frac": df_hi,
            # ET = evaporation after interception (from throughfall and the water table); ET_total = I + ET.
            # 1.22.0 (D-349 (3)): the split is of throughfall Pg = P_net (= P in the open)
            "ET_mid_mm_yr": Pg * (1 - df_mid),
            "ET_lo_mm_yr": Pg * (1 - df_hi),
            "ET_hi_mm_yr": Pg * (1 - df_lo),
            "Drain_mid_mm_yr": Pg * df_mid,
            "Drain_lo_mm_yr": Pg * df_lo,
            "Drain_hi_mm_yr": Pg * df_hi,
            "ET_total_mid_mm_yr": I_val + Pg * (1 - df_mid),
            "ET_total_lo_mm_yr": I_val + Pg * (1 - df_hi),
            "ET_total_hi_mm_yr": I_val + Pg * (1 - df_lo),
            # 1.11.0: the third estimator, additive - not in Mid/lo/hi. DDP_ET_mm_yr is total evaporation, as before.
            "DDP_drain_frac": (ddp or {}).get(cid, np.nan),
            "DDP_ET_frac": 1.0 - (ddp or {}).get(cid, np.nan),
            "DDP_drain_mm_yr": Pg * (ddp or {}).get(cid, np.nan),
            "DDP_ET_mm_yr": I_val + Pg * (1.0 - (ddp or {}).get(cid, np.nan)),
            # 1.16.0: the split by difference (drainage = recharge - atmospheric draw, as a share of recharge),
            # for the cluster whose beta_3 Model B does not identify; same Pg convention as the mid columns
            "Bydiff_drain_frac": (s["recharge_B"] - s["et_draw_B"]) / s["recharge_B"],
            "Drain_bydiff_mm_yr": Pg * (s["recharge_B"] - s["et_draw_B"]) / s["recharge_B"],
            "ET_bydiff_mm_yr": Pg * s["et_draw_B"] / s["recharge_B"],
            "ET_total_bydiff_mm_yr": I_val + Pg * s["et_draw_B"] / s["recharge_B"],
            # 1.22.0 (D-349 (3)): appended. False where Model B does not identify beta_3 (p >= 0.05): the split
            # there rests on an unidentified coefficient and is not an estimate (C4)
            "Rain_basis": "throughfall" if is_forest else "gross",
            "Partition_identified": identified,
        })

    pd.DataFrame(rows).to_csv(path, index=False, float_format="%.4f")   # 1.12.0: fractions need more than 1 dp
    saved(f"{path.name}")


def load_ddp_share() -> dict:
    """1.11.0 (D-279; Martin 2026-10-27 01:25 "3rd estimator - additive"): the depth-dependent drainage share
    of the modelled mean loss per cluster, full record, as Script 15 emits it
    (depth_dependent_pet_drainage_share_ddp_full_pct). {cid: fraction}; empty if Script 15's report numbers
    are absent. Carried beside the SSM and recession fractions as a third estimator; it does NOT enter
    Mid_drain_frac or the lo/hi range, so no published value moves."""
    out = {}
    if not OUT_15_REPORT_NUMBERS.exists():
        return out
    rn = pd.read_csv(OUT_15_REPORT_NUMBERS)
    for cid in _CFG_LABELS:
        r = rn[(rn["Parameter"] == "depth_dependent_pet_drainage_share_ddp_full_pct") & (rn["Well"] == f"C{cid}")]
        if not r.empty:
            out[cid] = float(r["Value"].iloc[0]) / 100.0
    return out


def load_datum_range() -> dict:
    """1.8.0 (T-101, Martin 2026-10-03: Table 6 and Figure 11b carry the admissible datum range): the SSM
    drainage share at the shallowest and deepest admissible datum, per cluster, as Script 03 emits it
    (partition_drainage_share_pct_at_min_datum / _at_max_datum). {cid: (frac_min, frac_max, datum_min, datum_max)};
    empty if Script 03's report numbers are absent, and the table and figure then carry no range."""
    out = {}
    if not OUT_03_REPORT_NUMBERS.exists():
        return out
    rn = pd.read_csv(OUT_03_REPORT_NUMBERS)
    for cid, lab in _CFG_LABELS.items():
        def _get(k):
            r = rn[(rn["Parameter"] == k) & (rn["Well"] == lab)]
            if r.empty:
                return np.nan, np.nan
            d = pd.to_numeric(str(r["Era"].iloc[0]).replace("datum", "").replace("m", "").strip(), errors="coerce")
            return float(r["Value"].iloc[0]) / 100.0, float(d)
        lo, dlo = _get("partition_drainage_share_pct_at_min_datum")
        hi, dhi = _get("partition_drainage_share_pct_at_max_datum")
        if np.isfinite(lo) and np.isfinite(hi):
            out[cid] = (lo, hi, dlo, dhi)
    return out


def save_recession_table(summary, recession, path, datum_range=None, ddp=None):
    """Save Table 1.4c: the seasonal-recession partition, method by method.

    The ET/drainage split quoted in Table 1.4b is the midpoint of two
    estimators. This file reports the second of them — the seasonal recession
    ratio — in full, so the bracket in Figure 11b can be read as numbers:

      winter_dh   mean month-on-month decline over Nov–Feb months with dh < 0
      summer_dh   the same over Jun–Sep
      drain_frac  winter_dh / summer_dh — winter loss is drainage-only to the
                  extent that winter PET is negligible, so its share of the
                  summer loss estimates the drainage fraction

    Both rates are head declines, so specific yield cancels in the ratio: the
    partition is Sy-free (§S.11). n_winter and n_summer are the numbers of
    falling months behind each mean, not events — the estimator is a ratio of
    two seasonal means, not a per-event distribution.
    """
    datum_range = datum_range or {}
    rows = []
    for cid in sorted(summary.keys()):
        s = summary[cid]
        r = recession.get(cid, {})
        rec_drain = r.get("drain_frac", np.nan)
        ssm_drain = s["drain_pct"] / 100.0
        pe = partition_estimates(s, r, (ddp or {}).get(cid, np.nan))
        rows.append({
            "Cluster": cid,
            "Label": _CFG_LABELS[cid],
            "Winter_dh_mm_month": r.get("winter_rate", np.nan) * 1000,
            "N_winter":           r.get("n_winter", np.nan),
            "Summer_dh_mm_month": r.get("summer_rate", np.nan) * 1000,
            "N_summer":           r.get("n_summer", np.nan),
            # summer loss less the drainage-only winter loss. The fraction is
            # the ratio of the two rates; this is the same arithmetic in depth
            # units, put in the table so a reader does not have to do it (the
            # header says "fraction", and on 2026-09-19 that was read as a depth).
            "ET_mm_month":        (abs(r.get("summer_rate", np.nan))
                                   - abs(r.get("winter_rate", np.nan))) * 1000,
            "Rec_drain_frac":     rec_drain,
            "Rec_ET_frac":        r.get("et_frac", np.nan),
            "SSM_drain_frac":     ssm_drain,
            "SSM_ET_frac":        s["et_pct"] / 100.0,
            # 1.12.0 (D-283): the headline is Model B; the spread is that of all four estimators
            "B_drain_frac":       pe["est"]["B"],
            "B_ET_frac":          1.0 - pe["est"]["B"],
            "Mid_drain_frac":     pe["mid"],
            "Lo_drain_frac":      pe["lo"],
            "Hi_drain_frac":      pe["hi"],
            "Spread_pp":          (pe["hi"] - pe["lo"]) * 100,
            # 1.8.0 (T-101): the SSM fraction across the admissible datum range (Script 03)
            "SSM_drain_frac_min_datum": datum_range.get(cid, (np.nan,) * 4)[0],
            "SSM_drain_frac_max_datum": datum_range.get(cid, (np.nan,) * 4)[1],
            "Datum_min_m":        datum_range.get(cid, (np.nan,) * 4)[2],
            "Datum_max_m":        datum_range.get(cid, (np.nan,) * 4)[3],
            # 1.11.0: the depth-dependent estimator (Script 15, full record), beside the other two
            "DDP_drain_frac":     (ddp or {}).get(cid, np.nan),
            "DDP_ET_frac":        1.0 - (ddp or {}).get(cid, np.nan),
        })
    pd.DataFrame(rows).to_csv(path, index=False, float_format="%.4f")
    saved(f"{path.name}")


# ═══════════════════════════════════════════════════════════════════════════════
# FIGURE
# ═══════════════════════════════════════════════════════════════════════════════

def make_figure(summary, recession, site_P_m, site_PET_m, ms=True, datum_range=None, ddp=None, site_annual=None):
    """Two-panel Figure 8.

    Panel (a): Head-space SSM decomposition — recharge vs ET + drainage.
    Panel (b): Volumetric partition — P vs losses, with hatched uncertainty
               band at ET/drainage boundary.
    """
    cids = sorted(summary.keys())
    x = np.arange(len(cids))

    site_P_annual = site_P_m * 12 * 1000       # reference lines: every reporting month (1.7.0)
    site_PET_annual = site_PET_m * 12 * 1000
    _tabP = site_annual[0] if site_annual else site_P_annual   # 1.19.1: complete-year mean, as the table
    _tabPET = site_annual[1] if site_annual else site_PET_annual
    P_by_cid = {c: _tabP for c in cids}   # 1.19.0: one site-wide P (save_volumetric_table)

    if ms:
        apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures
        plt.rcParams.update({'axes.labelsize': 10})
        bg_color = "white"
    else:
        bg_color = "#F5F0E8"

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 12), facecolor=bg_color)
    for ax in (ax1, ax2):
        ax.set_facecolor(bg_color)

    # ── Panel (a): Headspace ──────────────────────────────────────────────
    width = 0.35
    # 1.12.0 (D-283): panel (a) is Model B's decomposition, the form the partition is quoted from
    _B = all(pd.notna(summary[c].get("drain_pct_B")) for c in cids)
    _k = (lambda c, key: summary[c][f"{key}_B"]) if _B else (lambda c, key: summary[c][key])
    rech_vals = [_k(c, "recharge") for c in cids]
    et_vals   = [_k(c, "et_draw")  for c in cids]
    drain_vals = [_k(c, "drainage") for c in cids]

    ax1.bar(x - width/2, rech_vals, width, color=C_RECH, edgecolor="black" if BW_MODE else "white",
            linewidth=0.5, label="Recharge (β₁·mean P)", zorder=3, hatch=H_RECH)   # 1.25.2: no barred letters
    ax1.bar(x + width/2, et_vals, width, color=C_ET, edgecolor="black" if BW_MODE else "white",
            linewidth=0.5, label="ET draw (β₂·mean PET)", zorder=3, hatch=H_ET)
    ax1.bar(x + width/2, drain_vals, width, bottom=et_vals, color=C_DRAIN,
            edgecolor="black" if BW_MODE else "white", linewidth=0.5,
            label=("Drainage (β₃·mean h_disp − α)" if _B else "Drainage (β₃·mean h_disp)"), zorder=3, hatch=H_DRAIN)

    for i, cid in enumerate(cids):
        s0 = summary[cid]
        s = ({k: s0[f"{k}_B"] for k in ("recharge", "et_draw", "drainage", "drain_pct", "et_pct")}
             if _B else s0)
        # Recharge label above bar
        ax1.text(i - width/2, s["recharge"] + 0.004, f'{s["recharge"]:.3f}',
                 ha='center', va='bottom', fontsize=8, color='#333')
        # ET label inside bar
        if s["et_draw"] > 0.04:
            ax1.text(i + width/2, s["et_draw"]/2, f'{s["et_draw"]:.3f}',
                     ha='center', va='center', fontsize=8, color='white',
                     fontweight='bold')
        # Drainage label inside or above bar
        if s["drainage"] > 0.04:
            ax1.text(i + width/2, s["et_draw"] + s["drainage"]/2,
                     f'{s["drainage"]:.3f}', ha='center', va='center',
                     fontsize=8, color='white', fontweight='bold')
        else:
            ax1.text(i + width/2, s["et_draw"] + s["drainage"] + 0.004,
                     f'{s["drainage"]:.3f}', ha='center', va='bottom',
                     fontsize=8, color='#555')
        # Partition percentages in space below zero line
        ax1.text(i, -0.027,
                 f'D {s["drain_pct"]:.0f}%\nET {s["et_pct"]:.0f}%',   # 1.25.2: two lines, clear of the neighbours
                 ha='center', va='center', fontsize=8, color='#555', linespacing=1.15)

    ax1.set_xticks(x)
    ax1.set_xticklabels([_tick_label(c) for c in cids], fontsize=9.5)   # 1.25.2 (T-229): wrapped
    ax1.set_ylabel("Head-space flux (m/month)", fontsize=11)
    ax1.set_title("(a) Mean monthly head-space water balance decomposition"
                  + (" (SSM)" if _B else ""),   # 1.25.2 (T-229, D-342): was "(Model B)"
                  fontsize=12, fontweight='bold')
    ax1.legend(loc='upper right', fontsize=9, framealpha=0.9)
    ax1.set_xlim(-0.6, len(cids) - 0.4)
    ax1.set_ylim(-0.055, max(rech_vals) * 1.15)
    ax1.spines['top'].set_visible(False)
    ax1.spines['right'].set_visible(False)
    ax1.axhline(0, color='#999', linewidth=0.5, zorder=1)
    ax1.grid(axis='y', alpha=0.3, zorder=0)

    P_all = [summary[c]["P_m"] * 1000 for c in cids]
    PET_all = [summary[c]["PET_m"] * 1000 for c in cids]
    datum = DRAINAGE_DATUM
    _rk, _lk = ("residual_B", "total_loss_B") if _B else ("residual", "total_loss")
    max_resid_pct = max(
        100 * abs(summary[c][_rk]) / summary[c][_lk]
        for c in cids if summary[c][_lk] > 0
    )
    import textwrap   # 1.25.2 (T-229): the notes are wrapped to the axes' width, so they no longer set the canvas
    ax1.text(0.5, -0.20, textwrap.fill(
             f"All clusters receive near-identical forcing: mean P = {min(P_all):.1f}–{max(P_all):.1f} mm/month, "
             f"mean PET = {min(PET_all):.1f}–{max(PET_all):.1f} mm/month. "
             f"Residuals < {max_resid_pct:.1f}% of losses. "
             + ("Drainage to each cluster's implied base, DRAINAGE_DATUM − α/β₃."
                .replace("DRAINAGE_DATUM", f"{datum:.1f} m") if _B else f"Datum = {datum:.1f} m b.g.s."),
             width=125),
             transform=ax1.transAxes, ha='center', va='top', fontsize=9,
             color='#666', style='italic')

    # ── Panel (b): Volumetric ─────────────────────────────────────────────
    width_p = 0.30
    width_loss = 0.30
    gap = 0.04

    for i, cid in enumerate(cids):
        P_annual = P_by_cid[cid]               # the site-wide forcing (1.19.0)
        is_forest = cid in FOREST_CIDS
        I_val = FOREST_INTERCEPTION * P_annual if is_forest else 0
        P_net = P_annual - I_val

        # Partition fractions: Model B headline, range over the four estimators (1.12.0, D-283)
        pe = partition_estimates(summary[cid], recession.get(cid, {}), (ddp or {}).get(cid, np.nan))
        df_lo, df_hi, df_mid = pe["lo"], pe["hi"], pe["mid"]

        # 1.22.0 (D-349 (3)): the split is of THROUGHFALL P_net; the loss bar stacks ET after interception, then
        # interception, then drainage, and sums to P
        et_mid    = P_net * (1 - df_mid)               # evaporation after interception
        drain_mid = P_net * df_mid
        et_lo     = I_val + P_net * (1 - df_hi)    # ET/drainage boundary (top of ET + I), lowest (most drainage)
        et_hi     = I_val + P_net * (1 - df_lo)    # boundary highest (most ET)
        _p3 = summary[cid].get("p_b3_B")
        unident = not (pd.notna(_p3) and _p3 < 0.05)   # 1.22.0: beta_3 not identified - the split is not an estimate

        x_p = i - width_p/2 - gap/2
        x_l = i + width_loss/2 + gap/2

        # INPUT bar: P with interception at top
        ax2.bar(x_p, P_net, width_p, color=C_P,
                edgecolor="black" if BW_MODE else "white",
                linewidth=0.5, zorder=3, hatch=H_P)
        if is_forest:
            ax2.bar(x_p, I_val, width_p, bottom=P_net, color=C_INTCP,
                    edgecolor="black" if BW_MODE else "white",
                    linewidth=0.5, zorder=3,
                    hatch=H_INTCP if BW_MODE else '///', alpha=0.85)

        # LOSS bar: ET after interception (bottom) + interception + drainage (top) = P
        ax2.bar(x_l, et_mid, width_loss, color=C_ET,
                edgecolor="black" if BW_MODE else "white",
                linewidth=0.5, zorder=3, hatch=H_ET)
        if is_forest:
            ax2.bar(x_l, I_val, width_loss, bottom=et_mid, color=C_INTCP,
                    edgecolor="black" if BW_MODE else "white",
                    linewidth=0.5, zorder=3,
                    hatch=H_INTCP if BW_MODE else '///', alpha=0.85)
        ax2.bar(x_l, drain_mid, width_loss, bottom=et_mid + I_val, color=C_DRAIN,
                edgecolor="black" if BW_MODE else "white",
                linewidth=0.5, zorder=3, hatch=H_DRAIN)

        # Uncertainty band: hatched rectangle at ET/drainage boundary
        band_bottom = et_lo
        band_height = et_hi - et_lo
        if band_height > 1:   # only draw if range is visible
            rect = mpatches.FancyBboxPatch(
                (x_l - width_loss/2, band_bottom), width_loss, band_height,
                boxstyle="square,pad=0",
                facecolor='white', edgecolor='#333', linewidth=0.8,
                alpha=0.45, hatch='\\\\\\', zorder=4,
            )
            ax2.add_patch(rect)

        # 1.8.0 (T-101): the SSM ET/drainage boundary across the admissible datum range, as a bracket at
        # the loss bar's right edge (separate from the hatched SSM-recession band, which it does not widen)
        if datum_range and cid in datum_range:
            f_lo, f_hi = datum_range[cid][0], datum_range[cid][1]
            y_a, y_b = I_val + P_net * (1 - f_hi), I_val + P_net * (1 - f_lo)   # 1.22.0: top of ET + I
            xb = x_l + width_loss / 2 + 0.03
            ax2.plot([xb, xb], [y_a, y_b], color="black", lw=1.1, zorder=6)
            ax2.plot([xb - 0.02, xb + 0.02], [y_a, y_a], color="black", lw=1.1, zorder=6)
            ax2.plot([xb - 0.02, xb + 0.02], [y_b, y_b], color="black", lw=1.1, zorder=6)

        # Value labels
        et_label_y = min(et_mid, et_lo) / 2 if min(et_mid, et_lo) > 100 else et_mid / 2
        if et_mid > 120:
            ax2.text(x_l, et_label_y, f'{et_mid:.0f}', ha='center', va='center',
                     fontsize=8.5, color='white', fontweight='bold', zorder=5)
        drain_label_y = (et_hi + (P_annual - et_hi) / 2 if (P_annual - et_hi) > 100
                         else et_mid + I_val + drain_mid / 2)
        if drain_mid > 120:
            ax2.text(x_l, drain_label_y, f'{drain_mid:.0f}', ha='center',
                     va='center', fontsize=8.5, color='white', fontweight='bold',
                     zorder=5)
        elif drain_mid > 50:
            ax2.text(x_l, et_mid + I_val + drain_mid/2, f'{drain_mid:.0f}', ha='center',
                     va='center', fontsize=8, color='white', zorder=5)

        # Interception labels
        if is_forest:
            ax2.text(x_p, P_net + I_val/2, f'I={I_val:.0f}', ha='center',
                     va='center', fontsize=8, color='white', fontweight='bold')
            ax2.text(x_l, et_mid + I_val/2, f'I={I_val:.0f}', ha='center',
                     va='center', fontsize=8, color='white', fontweight='bold')

        # Column headers
        ax2.text(x_p, P_annual + 30, 'P', ha='center', va='bottom', fontsize=9,
                 color=C_P, fontweight='bold')
        ax2.text(x_l, P_annual + 30, 'Losses*' if unident else 'Losses', ha='center', va='bottom',
                 fontsize=8.5, color='#444')

    # Reference lines
    ax2.axhline(_tabP, color=C_P, linewidth=0.6, linestyle='--', alpha=0.25,
                zorder=1)
    ax2.axhline(_tabPET, color='#999', linewidth=0.6, linestyle=':', alpha=0.25,
                zorder=1)
    ax2.text(-0.72, _tabP, f'P = {_tabP:.0f}', va='center', fontsize=8.5,
             color=C_P, fontweight='bold')
    ax2.text(-0.72, _tabPET, f'PET = {_tabPET:.0f}', va='center',
             fontsize=8.5, color='#888')

    # Legend
    legend_elements = [
        Patch(facecolor=C_P, edgecolor='white', label='Rainfall (P)'),
        Patch(facecolor=C_ET, edgecolor='white', label='Evapotranspiration'),
        Patch(facecolor=C_DRAIN, edgecolor='white', label='Lateral drainage'),
        Patch(facecolor=C_INTCP, edgecolor='white',
              label='Interception (Freeman 2008)', hatch='///'),
        Patch(facecolor='white', edgecolor='#333',
              label='Partition range (SSM,\ndepth-dependent, recession)',   # 1.25.2 (D-342)
              hatch='\\\\\\', alpha=0.45, linewidth=0.8),
    ]
    if datum_range:
        from matplotlib.lines import Line2D
        d0 = min(v[2] for v in datum_range.values()); d1 = max(v[3] for v in datum_range.values())
        legend_elements.append(Line2D([0], [0], color="black", lw=1.1,
                                      label=f"Fixed-floor boundary across the\nadmissible datum ({d0:g}–{d1:g} m)"))
    # 1.25.2 (T-229): the legend sits under the axis, so the panel no longer keeps a blank right quarter for it
    ax2.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.215), fontsize=8.5,
               ncol=3, framealpha=0.9)

    ax2.set_xticks(x)
    ax2.set_xticklabels([_tick_label(c) for c in cids], fontsize=9.5)   # 1.25.2 (T-229): wrapped
    ax2.set_ylabel("Annual flux (mm/yr)", fontsize=11)
    ax2.set_title("(b) Volumetric water balance: ET/drainage partition from the SSM, "   # 1.25.2 (D-342)
                  "bracketed by the recession ratio",
                  fontsize=12, fontweight='bold')
    ax2.set_xlim(-0.8, len(cids) - 0.4)   # 1.25.2 (T-229): was len + 1.2, the legend's blank quarter
    ax2.set_ylim(0, max(P_by_cid.values()) * 1.12)
    ax2.spines['top'].set_visible(False)
    ax2.spines['right'].set_visible(False)
    ax2.grid(axis='y', alpha=0.3, zorder=0)

    I_pct = int(FOREST_INTERCEPTION * 100)
    ax2.text(0.5, -0.37, textwrap.fill(
             f"Rainfall P = {_tabP:.0f} mm/yr at every cluster "
             f"(the site mean over the record). At steady state, "
             f"total losses = P. The bars split the losses by the SSM; at the forest groups the split is of throughfall (P less interception); the hatched band spans the ET/drainage boundary "
             f"between the SSM and seasonal recession analysis. "
             f"Forest interception ({I_pct}% of P; Freeman 2008) "
             f"is drawn as its own loss. * drainage coefficient not identified (SSM β₃ p ≥ 0.05): the split is not an estimate.",
             width=135),
             transform=ax2.transAxes, ha='center', va='top', fontsize=8.5,
             color='#666', style='italic')

    plt.tight_layout(h_pad=5.0)   # 1.25.2: room under (a) for the wrapped note
    return fig


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def save_report_numbers(summary, path, recession=None, ddp=None, excluded_datum=None, site_annual=None, site_cap=None,
                        rec_per_well=None):
    """The closure of the head-space balance: |residual| as a percentage of total
    losses, per cluster, and the largest of them — the "closes to within N%" the
    documents quote."""
    rr = ReportNumbers()
    # 1.13.0 (D-332): the closure quoted is Model B's (the headline partition); Model A's is the *_model_a
    # sensitivity. Until 1.12.1 both keys carried Model A's closure.
    worst, worst_a = None, None
    for cid in sorted(summary.keys()):
        s = summary[cid]
        pct_a = abs(s["residual"]) / s["total_loss"] * 100.0
        pct = (abs(s["residual_B"]) / s["total_loss_B"] * 100.0
               if pd.notna(s["total_loss_B"]) and s["total_loss_B"] > 0 else np.nan)
        rr.add("water_balance_residual_pct", pct, unit="%", well=_CFG_LABELS[cid],
               note="Model B (D-332): |Residual_B_m_month| / (ET_draw_B + Drainage_B) of 16_water_bal_table.csv")
        rr.add("water_balance_residual_pct_model_a", pct_a, unit="%", well=_CFG_LABELS[cid],
               note="Model A at DRAINAGE_DATUM: |Residual_m_month| / Total_loss_m_month of 16_water_bal_table.csv")
        if pd.notna(pct) and (worst is None or pct > worst[1]):
            worst = (_CFG_LABELS[cid], pct)
        if worst_a is None or pct_a > worst_a[1]:
            worst_a = (_CFG_LABELS[cid], pct_a)
    excl = excluded_datum or {}
    rr.add("water_balance_n_clusters_model_b_excluded_datum", len(excl), unit="clusters",
           note="centroids left out of the Model B partition: implied base DRAINAGE_DATUM - alpha/beta_3 not below "
                "ground (D-332)" + (" (" + ", ".join(f"C{c} {v:+.2f} m" for c, v in sorted(excl.items())) + ")"
                                    if excl else ""))
    # The climate forcing each cluster's balance is computed on (T-84): the
    # figure footnote and its caption quote it.
    P_mm = {cid: summary[cid]["P_m"] * 1000.0 for cid in summary}
    PET_mm = {cid: summary[cid]["PET_m"] * 1000.0 for cid in summary}
    for cid in sorted(summary.keys()):
        rr.add("water_balance_P_mean_mm", P_mm[cid], unit="mm/month", well=_CFG_LABELS[cid],
               note="mean monthly rainfall over the cluster's fitted months (P_mean_m_month × 1000)")
        rr.add("water_balance_PET_mean_mm", PET_mm[cid], unit="mm/month", well=_CFG_LABELS[cid],
               note="mean monthly Thornthwaite PET over the cluster's fitted months (PET_mean_m_month × 1000)")
    for name, d in (("P", P_mm), ("PET", PET_mm)):
        rr.add(f"water_balance_{name}_mean_mm_min", min(d.values()), unit="mm/month",
               note=f"lowest cluster mean {name}")
        rr.add(f"water_balance_{name}_mean_mm_max", max(d.values()), unit="mm/month",
               note=f"highest cluster mean {name}")
    # Emit-first (1.9.0): annual rainfall per cluster as Table 7 (16_water_bal_vol_table.csv
    # P_mm_yr) computes it, and its range and mean across clusters.
    # 1.19.1: every cluster's annual P is the site mean over complete calendar years (site_annual_means), as Table 7
    # now prints it; min, max and mean are kept as keys and are now equal.
    _sP = site_annual[0] if site_annual else None
    P_yr = [(_sP if _sP is not None else summary[cid]["P_m"] * 12 * 1000) for cid in summary]
    rr.add("water_balance_P_mm_yr_min", min(P_yr), unit="mm/yr",
           note="lowest cluster annual rainfall (Table 7 P_mm_yr); one site value since 1.19.1")
    rr.add("water_balance_P_mm_yr_max", max(P_yr), unit="mm/yr",
           note="highest cluster annual rainfall (Table 7 P_mm_yr); one site value since 1.19.1")
    rr.add("water_balance_P_mm_yr_mean", float(np.mean(P_yr)), unit="mm/yr",
           note="annual rainfall at every cluster (Table 7 P_mm_yr): the site mean over the complete calendar years "
                "from RECORD_FIT_START (D-347), as Script 00's mean_annual_rain_record_fit_window; not "
                "mean_annual_rain_well_record, which runs from 2006 (1.22.0, D-349 A14)")
    rr.add("water_balance_closure_max_pct", worst[1] if worst else np.nan, unit="%",
           note=f"Model B (D-332): largest per-cluster residual as a share of total losses "
                f"({worst[0] if worst else 'none'}): the balance closes to within this at every cluster")
    rr.add("water_balance_closure_max_pct_model_a", worst_a[1], unit="%",
           note=f"Model A at DRAINAGE_DATUM: largest per-cluster residual as a share of total losses ({worst_a[0]})")
    # 1.12.0 (D-283): the partition as quoted. Model B's drainage share of the modelled loss is the
    # headline; the range spans Model A, Model B, the depth-dependent model and the recession ratio.
    # 1.22.0 (D-349 (3)): volumes split THROUGHFALL at the forest groups (P less FOREST_INTERCEPTION of P at C4, C3f).
    recession = recession or {}
    for cid in sorted(summary.keys()):
        s = summary[cid]
        pe = partition_estimates(s, recession.get(cid, {}), (ddp or {}).get(cid, np.nan))
        lab = _CFG_LABELS[cid]
        P_yr = site_annual[0] if site_annual else s["P_m"] * 12 * 1000      # 1.19.1: as Table 7
        PET_yr = site_annual[1] if site_annual else s["PET_m"] * 12 * 1000
        I_yr = FOREST_INTERCEPTION * P_yr if cid in FOREST_CIDS else 0.0
        Pn = P_yr - I_yr
        _cap = (site_cap[0] + (site_cap[1] if cid in FOREST_CIDS else 0.0)) if site_cap else np.nan
        for key, val, unit, note in (
            ("water_balance_drain_share_pct", 100 * pe["mid"], "%",
             "drainage share of the modelled loss, the headline (Model B, D-283)"),
            ("water_balance_et_share_pct", 100 * (1 - pe["mid"]), "%",
             "evaporation share of the modelled loss, the headline (Model B, D-283)"),
            ("water_balance_drain_share_lo_pct", 100 * pe["lo"], "%",
             "lowest drainage share of the two range estimators (Model B and the recession ratio; D-334, T-221)"),
            ("water_balance_drain_share_hi_pct", 100 * pe["hi"], "%",
             "highest drainage share of the two range estimators (Model B and the recession ratio; D-334, T-221)"),
            ("water_balance_drain_share_A_pct", 100 * pe["est"]["A"], "%",
             "drainage share of the modelled loss under Model A at DRAINAGE_DATUM (bracket)"),
            ("water_balance_drain_share_B_pct", 100 * pe["est"]["B"], "%",
             "drainage share of the modelled loss under Model B (the headline)"),
            ("water_balance_drain_mm_yr", Pn * pe["mid"], "mm/yr",
             "drainage, headline share of throughfall (gross rain in the open; Table 7 Drain_mid_mm_yr; 1.22.0, D-349 (3))"),
            ("water_balance_et_wt_mm_yr", Pn * (1 - pe["mid"]), "mm/yr",
             "evaporation after interception: the headline evaporation share of throughfall (Table 7 ET_mid_mm_yr)"),
            ("water_balance_interception_mm_yr", I_yr, "mm/yr",
             "canopy interception, FOREST_INTERCEPTION of P at the forest clusters, else 0"),
            ("water_balance_et_total_mm_yr", I_yr + Pn * (1 - pe["mid"]), "mm/yr",
             "total evaporation, interception included: I plus the headline evaporation share of throughfall (Table 7 ET_total_mid_mm_yr)"),
            ("water_balance_et_total_over_pet", (I_yr + Pn * (1 - pe["mid"])) / PET_yr, "ratio",
             "total evaporation over Thornthwaite PET over the cluster's months"),
            # 1.23.0 (D-022 Note, 2026-11-28): the cap Martin approved: Penman-Monteith PET, plus the
            # November-February interception at the forest groups (the winter wet-canopy allowance)
            ("water_balance_cap_mm_yr", _cap, "mm/yr",
             "cap on the total evaporative loss I + ET: Penman-Monteith PET (Thornthwaite scaled by the 2010-2023 "
             "monthly ratios), plus the November-February interception at the forest groups (D-022 Note)"),
            ("water_balance_et_total_over_cap", (I_yr + Pn * (1 - pe["mid"])) / _cap, "ratio",
             "total evaporation, interception included, over the cap (D-022 Note); at most 1 is allowed"),
            ("water_balance_et_total_bydiff_over_cap",
             (I_yr + Pn * s["et_draw_B"] / s["recharge_B"]) / _cap if s.get("recharge_B") else np.nan, "ratio",
             "total evaporation of the split taken by difference (recharge less atmospheric draw, Model B) over the "
             "cap: C4's row, whose beta_3 is not identified, is permitted but not identified when this is at most 1"),
            # 1.24.0 (Martin, 2026-11-29: "have Script 16 output the forest evaporation figures so they can be
            # quoted"): the cap's parts, the by-difference total in mm/yr and the drainage floor the cap leaves
            ("water_balance_pet_pm_mm_yr", site_cap[0] if site_cap else np.nan, "mm/yr",
             "Penman-Monteith PET over the record-fit window: Thornthwaite scaled by the 2010-2023 monthly ratios (the "
             "cap's first part, D-022 Note)"),
            ("water_balance_winter_allowance_mm_yr", (site_cap[1] if (site_cap and cid in FOREST_CIDS) else 0.0), "mm/yr",
             "the winter wet-canopy allowance: the November-February interception, added to the cap at the forest "
             "groups only (D-022 Note)"),
            ("water_balance_et_total_bydiff_mm_yr",
             (I_yr + Pn * s["et_draw_B"] / s["recharge_B"]) if s.get("recharge_B") else np.nan, "mm/yr",
             "total evaporation of the split taken by difference (recharge less atmospheric draw, Model B), mm/yr: the "
             "numerator of water_balance_et_total_bydiff_over_cap"),
            ("water_balance_drain_floor_mm_yr", (Pn + I_yr) - _cap, "mm/yr",
             "gross rainfall less the cap: the least drainage the cap leaves (D-022 Note)"),
            ("water_balance_partition_identified", int(pd.notna(s.get("p_b3_B")) and s["p_b3_B"] < 0.05), "flag",
             "1 = Model B identifies beta_3 (p < 0.05); 0 = it does not, and this cluster's split is not an estimate "
             "(D-349 (3): C4's row is flagged)"),
            ("water_balance_residual_B_pct", 100 * abs(s["residual_B"]) / s["total_loss_B"]
             if s["total_loss_B"] and s["total_loss_B"] > 0 else np.nan, "%",
             "|Residual_B_m_month| / total Model B loss of 16_water_bal_table.csv"),
        ):
            rr.add(key, val, unit=unit, well=lab, note=note)
    if rec_per_well is not None:                      # 1.25.0 (D-362)
        add_recession_per_well_numbers(rr, rec_per_well)
    n = rr.save(path)
    saved(f"{path.name} ({n} rows)")


def main():
    banner("16", "Water Balance", version=__version__)
    print("Starting 16: Water Balance Decomposition...")

    df, betas = load_data()
    mb = load_model_b()

    # ── Headspace balance ──
    summary = compute_headspace(df, betas, mb)

    print("\n  HEAD-SPACE WATER BALANCE (m/month), Model A at DRAINAGE_DATUM (the bracket)")
    print(f"  {'Cluster':<22} {'Rech':>8} {'ET':>8} {'Drain':>8} "
          f"{'Losses':>8} {'Resid':>9} {'D%':>5} {'ET%':>5}")
    for cid in sorted(summary.keys()):
        s = summary[cid]
        print(f"  {_CFG_LABELS[cid]:<22} "
              f"{s['recharge']:>8.4f} {s['et_draw']:>8.4f} {s['drainage']:>8.4f} "
              f"{s['total_loss']:>8.4f} {s['residual']:>+9.4f} "
              f"{s['drain_pct']:>4.0f}% {s['et_pct']:>4.0f}%")
    print("\n  HEAD-SPACE WATER BALANCE (m/month), Model B at each implied base (the headline, D-332)")
    for cid in sorted(summary.keys()):
        s = summary[cid]
        print(f"  {_CFG_LABELS[cid]:<22} "
              f"{s['recharge_B']:>8.4f} {s['et_draw_B']:>8.4f} {s['drainage_B']:>8.4f} "
              f"{s['total_loss_B']:>8.4f} {s['residual_B']:>+9.4f} "
              f"{s['drain_pct_B']:>4.0f}% {s['et_pct_B']:>4.0f}%")

    save_headspace_table(summary, OUT_16_TABLE)

    # ── Recession analysis ──
    recession = compute_recession_partition(df)

    print("\n  RECESSION PARTITION (winter/summer ratio)")
    print(f"  {'Cluster':<22} {'Win Δh':>9} {'Sum Δh':>9} {'D_frac':>7} "
          f"{'n_w':>5} {'n_s':>5}")
    for cid in sorted(recession.keys()):
        r = recession[cid]
        if pd.notna(r.get("winter_rate")):
            print(f"  {_CFG_LABELS[cid]:<22} "
                  f"{r['winter_rate']:>9.4f} {r['summer_rate']:>9.4f} "
                  f"{r['drain_frac']:>7.2f} {r['n_winter']:>5} {r['n_summer']:>5}")

    site_P_m, site_PET_m = site_climate_means(df)
    ddp = load_ddp_share()
    _site_annual = site_annual_means(df)
    save_volumetric_table(summary, recession, OUT_16_VOL_TABLE, site_P_m, site_PET_m, ddp=ddp, site_annual=_site_annual)
    datum_range = load_datum_range()
    save_recession_table(summary, recession, OUT_16_REC_TABLE, datum_range, ddp=ddp)
    rec_per_well = compute_recession_per_well()       # 1.25.0 (D-362)
    save_recession_per_well(rec_per_well, OUT_16_REC_PER_WELL)
    save_report_numbers(summary, OUT_16_REPORT_NUMBERS, recession=recession, ddp=ddp,
                        excluded_datum=mb.attrs.get("excluded_datum", {}), site_annual=_site_annual,
                        site_cap=site_cap_means(df), rec_per_well=rec_per_well)

    # ── Figure 8 ──
    # Manuscript version
    # 1.14.0 (D-334): no Model A datum bracket in the figure; 16_water_bal_rec_table.csv keeps those columns
    fig = make_figure(summary, recession, site_P_m, site_PET_m, ms=True, datum_range=None, ddp=ddp, site_annual=_site_annual)
    fig.savefig(OUT_16_BAR_MS, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    saved(f"{OUT_16_BAR_MS.name}")

    # Lay version
    fig = make_figure(summary, recession, site_P_m, site_PET_m, ms=False, datum_range=None, ddp=ddp, site_annual=_site_annual)
    fig.savefig(OUT_16_BAR_LAY, dpi=150, bbox_inches='tight')
    plt.close(fig)
    saved(f"{OUT_16_BAR_LAY.name}")

    print("\n  Done.")


if __name__ == "__main__":
    main()
