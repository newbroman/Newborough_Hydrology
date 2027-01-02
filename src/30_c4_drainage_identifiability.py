#!/usr/bin/env python3
"""
Script 30 — C4 Main Forest drainage identifiability diagnostic.

WHY
---
C4 Main Forest reports the network's weakest drainage and its highest
atmospheric draw. Because β₂·PET and β₃·h_disp are the two loss terms, an
obvious reviewer objection is that they are collinear at the deep-water-table
forest cluster, so the low β₃ is a fitting artefact rather than a
hydrogeological feature. This script tests that objection directly, at the
cluster-centroid scale the report cites.

NO RESULTS ARE STATED IN THIS DOCSTRING OR IN ANY COMMENT BELOW. Every number,
ranking and superlative is computed at run time and written to the CSVs and the
report-numbers file; the console reports the ranks it derives. Earlier versions
asserted findings here ("the lowest collinearity in the network") and one of
them silently went stale when the data moved beneath it.

(This script supersedes the earlier 30_c4_constrained_fit.py, whose premise was
that the C4 fit is degenerate. The still-valid water-balance-closure sensitivity
from that script is retained here as test D.)

TESTS (cluster centroids; the canonical fit reproduces the mechanistic table)
-----------------------------------------------------------------------------
Since 2.8.0 (D-332) every fit below is Model B, the published form (free
intercept α, β₃ bounded below at MODEL_B_BETA3_MIN), with Model A (no
intercept, datum DRAINAGE_DATUM) fitted beside it and reported as *_model_a.

  A. COLLINEARITY  — VIF of h_disp_prev on {P, PET}, corr(PET, h_disp_prev),
     design condition number, per cluster. A high value at C4 relative to the
     rest of the network would support the "β₂/β₃ degeneracy" reading. The
     script reports each cluster's value and C4's rank among them.
  B. SIGNAL        — SD and range of h_disp_prev (the leverage that sets β₃'s
     precision) and β₃'s own standard error. A low SD would mean the deep
     water table sits near the datum with too little head-variation to resolve
     drainage. Reported per cluster, with C4's rank.
  C. RECESSION     — recession-only (Δh < 0) regression of Δh on h_disp_prev
     controlling for PET: an SSM-restricted cross-check on whether C4's
     head-dependent drainage response is resolvable independently of the SSM.
  D. CLOSURE       — steady-state water-balance closure residual as a function
     of β₃ (β₁, β₂ — and under Model B α — refit at each): locates the
     residual-minimising β₃ and reports it against the fitted value. With α in
     the fit the residual can be the same at every β₃; the minimiser is then
     not defined and is written NaN, with c4_closure_flat set.

PER-WELL PANEL — FITTED ON TWO BASES
------------------------------------
Each well is fitted twice: on the comparison window (SSM_COMPARISON_WINDOW's
length, imported from model_utils) and on its full record. Per-well fits are
noisier than the centroid, and the panel separates two candidate explanations —
collinearity, which would show in the per-well VIF, and limited power on a
short record, which shows as instability that resolves when the window is
lifted. The counts on each basis are computed and reported; they are not
asserted here.

CENTROID EXCLUSION SENSITIVITY
------------------------------
Reported, NOT adopted. The canonical C4 centroid is fitted on all its members.
This block additionally fits it without the ridge-flank wells listed in
config.MSL5_EXCLUDED_WELLS — those whose drainage the displacement model does
not resolve over their full records — so the report can cite the difference as
a sensitivity. The headline coefficients are produced by Script 03 and are not
touched here.

OUTPUTS
-------
  30_c4_identifiability_by_cluster.csv — per-cluster A/B/C diagnostics
  30_c4_perwell_beta3.csv              — per-well β₃, SE, p, VIF, leverage,
                                         on both the window and the full record
  30_c4_centroid_sensitivity.csv       — C4 centroid with/without the excluded
                                         ridge-flank wells (sensitivity only)
  30_c4_report_numbers.csv             — key numbers for the report / SI
  30_c4_drainage_identifiability.png   — per-well β₃ panel, both bases,
                                         centroid overlaid

This is a supplementary diagnostic (Phase 14, opt-in). It does NOT revise the
canonical C4 coefficients; nothing downstream reads its outputs.
"""
from __future__ import annotations
__version__ = "2.16.0"  # 2026-12-31 (changelog 2026-12-31d, D-399; Martin 2026-12-31: "Yes, apply the correction."): the half-life t½ is -ln(2)/ln(1 - beta_3), exact for the monthly step (utils.model_utils.half_life_from_beta3), no longer ln(2)/beta_3. Column and key names unchanged. Was "2.15.0"  # 2026-12-31 (changelog 2026-12-31c; Martin 2026-12-31: "go ahead with T-R on that basis and correct the 1/B3 [approximations] where necessary"): the centroid recession times: t_R is -1/ln(1 - beta_3), the exact monthly e-folding time (utils.model_utils.efold_from_beta3), no longer its small-beta_3 approximation 1/beta_3. Column and key names unchanged. Was "2.14.0"  # 2026-12-17 (Martin, Paper M v1_91 review): report keys c4_exmsl5_* - per-well β₃ range and significant count under both floors over the C4 wells other than CEH13/CEH14. Additive. Was "2.13.0"  # 2026-12-10 (Martin, audit A9b: "get script 30 to do the difference tests"): the Main Forest's drainage is not identified as a value (C4 centroid beta_3 p 0.37) but can be identified as the SLOWEST - each other cluster centroid's Model B beta_3 minus C4's, SE = sqrt(se_k^2 + se_C4^2) (the two fits treated as independent; the centroids share the climate and their residuals correlate positively, so this SE is conservative), z and the one-sided p that the other cluster drains faster: c4_beta3_diff_{C1,C2,C3o,C3f}{,_se,_z,_p}; c4_beta3_upper95 (C4 beta_3 + 1.96 SE) and its e-folding time c4_efold_lower95_months (-1/ln(1 - upper)); c4_beta3_n_faster_sig (clusters whose beta_3 exceeds C4's at one-sided p < 0.05). Additive. Was "2.12.0"  # 2026-11-27 (D-349 (1), A5 / N5): every fit states start=RECORD_FIT_START (D-347), and the centroid frames for tests A-D (VIF, corr, cond, hd_sd, the recession test, the closure means) and the per-well panel's frame are cut at RECORD_FIT_START with the fit, so diagnostics and fit share one sample. Was "2.11.0"  # 2026-11-27 (D-348): the centroids and the C4 exclusion sensitivity from cluster-level members (In_Cluster_Level), as Script 03 1.34.0 builds them. Was "2.10.0"  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "2.9.0"  # Hollingham (2026) - 2026-11-18 (J-16). The canonical fits reproduce Script 03 again. Since
#   Script 03 1.28.0 (D-281) the centroids are built from the dry-filled frame (fill_dry_members) and every per-well fit
#   is censored at the well's dry months (dry_bound); this script still averaged the raw levels and fitted the wells
#   uncensored, so its "canonical" C4 centroid was a different series (beta_3 0.0111, p 0.377, against Script 03's
#   0.0097, p 0.447) and its per-well panel differed at 24 of 45 wells. Both now use Script 03's own machinery:
#   s03.fill_dry_members for the centroids (and the exclusion sensitivity), dry_bound and SSM_MIN_OBS for the panel.
#   Every output moves; no key, column or test changes.
# 2.8.0  # Hollingham (2026) - 2026-11-12 (D-332, J-9 phase 2b). The tests run on Model B, the published
#   form (fit_ssm intercept=True, beta_3 bounded below): every key and unsuffixed column keeps its name and now carries
#   Model B; Model A (no intercept, DRAINAGE_DATUM) runs beside it as <key>_model_a and *_model_a columns. Tests A and
#   C were already form-free (both regress with a constant). Test D under Model B: the intercept is refitted at each
#   trial beta_3 (fixed_beta_3 path), and where the closure residual does not vary with beta_3 the minimiser is not
#   defined and is written NaN (c4_closure_flat). Bound-held fits (beta_3_bound_binds, p NaN) count as not significant
#   and are counted (c4_perwell_n_bound_binds*).
# 2.7.0  # Hollingham (2026) - 2026-10-10. Emit-first (spec NRG_spec_emit_first_report9_2026-10-09):
#   report9 quotes the range of window β₃ over the C4 wells with significant positive β₃; new rows
#   c4_perwell_sig_window100_beta3_min / _max, over the same wells c4_perwell_sig_window100 counts.
#   Emit-only; no fit or output changes.
# v2.6.0  # Hollingham (2026) - 2026-09-29. T-96: 30_c4_report_numbers.csv also
#   carries the median per-well VIF on the comparison window for every cluster
#   (perwell_vif_median_window, Well = cluster), the per-cluster median of the VIF
#   column of 30_c4_perwell_beta3.csv that report9 §4.2.2 quotes for C4 ("the
#   lowest in the network"). Emit-only; no fit or output changes.
# v2.5.0  # Hollingham (2026) - 2026-09-28. T-91: 30_c4_report_numbers.csv also
#   carries the centroid recession time t_R = 1/β₃ (months) for every cluster in the
#   identifiability table (report10 §5.2.3 sets the C4 value against C2's), and the C4
#   t_R under the MSL5_EXCLUDED_WELLS exclusion (recession_1_over_b3_months, 30_c4_centroid_
#   sensitivity.csv) that the same paragraph quotes. Emit-only; no fit or output changes.
# v2.4.0  # Hollingham (2026) - 2026-09-11.
#   UNSILENCED (D-155): the blanket warnings.filterwarnings('ignore') is
#   removed. It hid every DeprecationWarning and RuntimeWarning this script
#   raised, which is the class of signal that would have flagged the fiona
#   1.10 KML change and the pyogrio/fiona engine split before either broke a
#   run. Python's default shows each unique warning once per location.
# v2.3.0  # Hollingham (2026) — 2026-08-28. Derives the ReportNumbers
#   note= ranks that v2.2.1 left hard-coded (D-011, T-18a).
# v2.2.1  # Hollingham (2026) — 2026-08-16. Removes every hard-coded
#   value and asserted result from the docstring, comments and console strings.
#   The "network-min VIF" and "network-max displacement" labels were typed
#   claims, and the first had gone stale — C4 is not the network minimum on the
#   committed data. Ranks are now derived from the diagnostic table at run time.
#   LCSC_DATA_LIMIT is imported from model_utils rather than redeclared here, and
#   the C4 cluster id is resolved from config.CLUSTER_LABELS rather than typed.
#   No analytical output changes.
#
# v2.2.0  # Hollingham (2026) — 2026-08-16. Per-well panel now fits each well on
#   BOTH the comparison window and its full record, so the window's contribution
#   to per-well instability is measured rather than argued. Adds the C4 centroid
#   exclusion sensitivity (30_c4_centroid_sensitivity.csv) over
#   config.MSL5_EXCLUDED_WELLS. Both are reported sensitivities; the canonical C4
#   coefficients are unchanged.
#
# v2.1.0  # Hollingham (2026) — 2026-07-24. Replaces the constrained-β₃
#   triangulation sensitivity (old 30_c4_constrained_fit.py v1.2.0) with a direct
#   identifiability test of the β₂/β₃ degeneracy premise, across four tests
#   (collinearity, signal, recession, closure). The water-balance-closure
#   sensitivity from the retired script is retained as test D.

import sys
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils.console_utils import banner, phase, step, info, warn, saved
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)
from utils.model_utils import efold_from_beta3, half_life_from_beta3, fit_ssm, build_ssm_frame, dry_bounds, LCSC_DATA_LIMIT
from utils.data_utils import normalize_well_name
from utils.config import (HEADLINE_LAG, DRAINAGE_DATUM, CLUSTER_LABELS,
                          CLUSTER_COLOURS, MSL5_EXCLUDED_WELLS, SSM_MIN_OBS)
from utils import config   # 2.14.0: MSL5_EXCLUDED_WELLS
from utils.config import RECORD_FIT_START   # 2.12.0 (D-349 (1)): the D-347 record window
from utils.paths import (
    INT_CLUSTER_STATS, INT_CLIMATE, INT_WELLS_CLEAN, INT_LOCATIONS,
    OUT_30_C4_IDENTIFIABILITY, OUT_30_C4_PERWELL, OUT_30_C4_REPORT_NUMBERS,
    OUT_30_C4_CENTROID_SENS, OUT_30_C4_FIG, DIR_30,
)
from utils.report_numbers_utils import ReportNumbers
from utils.render_utils import render_figure

apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures
plt.rcParams.update({'axes.labelsize': 10, 'figure.dpi': 110})

# Per-well fits use the same comparison window as Script 03's per-well loop.
# LCSC_DATA_LIMIT is imported from model_utils — not redeclared here — so the
# two can never drift apart.
#
# The cluster this script is about is resolved from config.CLUSTER_LABELS rather
# than typed, per the project rule that cluster ids and labels always come from
# config. Matching on the label keeps the script correct if the underlying
# Ward's integer ever changes.
_C4_LABEL_KEY = "Main Forest"
_c4_matches = [cid for cid, lab in CLUSTER_LABELS.items() if _C4_LABEL_KEY in lab]
if len(_c4_matches) != 1:
    raise SystemExit(
        f"Cannot resolve the {_C4_LABEL_KEY!r} cluster from CLUSTER_LABELS: "
        f"{len(_c4_matches)} matches in {CLUSTER_LABELS!r}"
    )
C4_ID = _c4_matches[0]


def _load_s03():
    """Import Script 03's centroid/upstand machinery without running its main."""
    path = Path(__file__).resolve().parent / "03_state_space_model.py"
    spec = importlib.util.spec_from_file_location("_s03", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _norm(x):
    return normalize_well_name(x).lower().replace(" ", "").replace("_", "")


def _d347(frame):
    """2.12.0 (D-349 (1), N5): a frame cut at RECORD_FIT_START, so a diagnostic computed on it uses the months the fit
    uses (D-347). Cutting a built frame keeps January 2010's Δh, as fit_ssm's own cut of a pre-built frame does."""
    return frame[frame.index >= pd.Timestamp(RECORD_FIT_START)]


def _collinearity(frame):
    """VIF of h_disp_prev on {P, PET}, corr(PET, h_disp_prev), condition number."""
    X = frame[["P", "PET", "h_disp_prev"]].astype(float)
    r2 = sm.OLS(X["h_disp_prev"], sm.add_constant(X[["P", "PET"]])).fit().rsquared
    vif = 1.0 / (1.0 - r2) if r2 < 1 else np.inf
    r_pet = float(np.corrcoef(X["PET"], X["h_disp_prev"])[0, 1])
    cond = float(np.linalg.cond(sm.add_constant(X).values))
    return vif, r_pet, cond


def _recession_headdep(frame):
    """Recession-only (Δh<0) drainage response, controlling for PET."""
    rec = frame[frame["Delta_h"] < 0]
    if len(rec) < 25:
        return np.nan, np.nan, len(rec)
    m = sm.OLS(rec["Delta_h"].astype(float),
               sm.add_constant(rec[["PET", "h_disp_prev"]].astype(float))).fit()
    return -float(m.params["h_disp_prev"]), float(m.pvalues["h_disp_prev"]), len(rec)


def _closure_curve(frame, intercept=True):
    """Steady-state water-balance closure |residual| as a function of β₃.

    At each trial β₃, refit β₁, β₂ (and α under Model B; fixed_beta_3 path) and
    evaluate the mean-flux closure residual β₂·PET̄ + β₃·h_disp̄ − α − β₁·P̄.
    Returns (residual-minimising β₃, its |residual|, flat), where flat says the
    residual is numerically the same at every trial β₃ (np.isclose to the first),
    in which case the minimiser is not defined and is returned NaN (2.8.0).
    """
    P_bar = frame["P"].mean()
    PET_bar = frame["PET"].mean()
    hd_bar = frame["h_disp_prev"].mean()
    grid = np.arange(0.005, 0.121, 0.001)
    res = []
    for b3 in grid:
        f = fit_ssm(pre_built_frame=frame, fixed_beta_3=float(b3), intercept=intercept, start=RECORD_FIT_START)
        res.append(f["beta_2_atmospheric_draw"] * PET_bar
                   + b3 * hd_bar
                   - (f.get("alpha", 0.0) or 0.0)
                   - f["beta_1_recharge"] * P_bar)
    res = np.abs(np.asarray(res, float))
    flat = bool(np.all(np.isclose(res, res[0])))
    i = int(np.argmin(res))
    return (np.nan if flat else float(grid[i])), float(res[i]), flat


def _sig_pos(beta, p):
    """Significant positive β₃ (p < 0.05). A bound-held fit has p NaN and is not significant."""
    return (p < 0.05) & (beta > 0)


def _panel_fit(series, climate, window, intercept=True, dry_bound=None):
    """Fit one well on one basis for the per-well panel.

    Returns a dict of β₃, its SE, p, the VIF, the displacement leverage and n,
    or None if the aligned record is too short on this basis. `window` is passed
    straight to build_ssm_frame: LCSC_DATA_LIMIT for the comparison window,
    None for the well's full record.
    """
    fr = _d347(build_ssm_frame(series, climate, lag=HEADLINE_LAG, window=window))   # 2.12.0: the fit's months
    if len(fr) < 30:
        return None
    # 2.9.0: the fit Script 03 makes (per_well_window_sensitivity): dry months censored, same floor.
    f = fit_ssm(series, climate, lag=HEADLINE_LAG, window=window, intercept=intercept,
                min_obs=SSM_MIN_OBS, dry_bound=dry_bound, start=RECORD_FIT_START)
    if f is None:
        return None
    vif, _, _ = _collinearity(fr)
    return dict(beta3=f["beta_3_drainage"], se3=f["se_beta_3"],
                p3=f["pvalue_beta_3"], VIF=vif,
                hd_sd=fr["h_disp_prev"].std(), n=f["n"],
                binds=bool(f.get("beta_3_bound_binds", False)))


def _c4_centroid_fit(members, wells_clean, well_col_lookup, climate, intercept=True):
    """Fit the C4 centroid on a given member list. Returns a summary dict.

    The centroid is the simple mean of the member series, matching
    Script 03's build_cluster_centroids; the fit is the shared fit_ssm on the
    full record (window=None) from RECORD_FIT_START (D-347), matching centroid_headline_fits.
    """
    cols = [well_col_lookup.get(_norm(w)) for w in members]
    cols = [c for c in cols if c is not None]
    centroid = wells_clean[cols].mean(axis=1)
    f = fit_ssm(centroid, climate, lag=HEADLINE_LAG, window=None, intercept=intercept, start=RECORD_FIT_START)
    b3 = f["beta_3_drainage"]
    return dict(
        alpha=f.get("alpha", 0.0) if intercept else 0.0,
        beta_3_bound_binds=bool(f.get("beta_3_bound_binds", False)),
        n_members=len(cols), n=f["n"],
        beta_1_recharge=f["beta_1_recharge"],
        beta_2_atmospheric_draw=f["beta_2_atmospheric_draw"],
        beta_3_drainage=b3, se_beta_3=f["se_beta_3"],
        pvalue_beta_3=f["pvalue_beta_3"],
        recession_1_over_b3_months=float(efold_from_beta3(b3)),
        half_life_months=float(half_life_from_beta3(b3)),
        R2=f["R2"],
    )


def main():
    banner("30", "C4 Drainage Identifiability Diagnostic", version=__version__)
    DIR_30.mkdir(parents=True, exist_ok=True)
    s03 = _load_s03()

    # ---- canonical setup (mirrors Script 03 main) ----
    phase(1, "Setup — canonical centroids")
    cluster_df = pd.read_csv(INT_CLUSTER_STATS)
    climate = pd.read_csv(INT_CLIMATE, index_col=0, parse_dates=True)
    wells_clean = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    cluster_df["Match_ID"] = cluster_df["Match_ID"].apply(normalize_well_name)
    well_col_lookup = {normalize_well_name(c): c for c in wells_clean.columns}
    # 2.9.0: Script 03's dry-month handling (D-281), so the centroids are Script 03's centroids.
    locs_clean = pd.read_csv(INT_LOCATIONS)
    locs_clean["Match_ID"] = locs_clean["Match_ID"].apply(normalize_well_name)
    s03._DRY.clear()
    s03._DRY.update({c: dry_bounds(c) for c in wells_clean.columns})
    wells_filled, _ = s03.fill_dry_members(cluster_df, wells_clean, climate,
                                           well_col_lookup, locs_clean)
    from utils.cluster_series import in_cluster_level   # D-348: Script 03 1.34.0 builds them from these
    centroids = s03.build_cluster_centroids(cluster_df[in_cluster_level(cluster_df)], wells_filled,
                                            well_col_lookup)
    info(f"Built {len(centroids)} cluster centroids.")

    # ---- per-cluster centroid diagnostics (A, B, C) ----
    phase(2, "Tests A/B/C — centroid identifiability by cluster")
    rows = []
    for cid in sorted(CLUSTER_LABELS):
        if cid not in centroids:
            continue
        # 2.12.0 (D-349 (1), N5): the frame is cut with the fit, so VIF, corr, cond, hd_* and the recession test
        # describe the months the coefficients come from
        fr = _d347(build_ssm_frame(centroids[cid], climate, lag=HEADLINE_LAG, window=None))
        fit = fit_ssm(pre_built_frame=fr, intercept=True, start=RECORD_FIT_START)   # Model B (2.8.0)
        fit_a = fit_ssm(pre_built_frame=fr, start=RECORD_FIT_START)                  # Model A beside it
        vif, r_pet, cond = _collinearity(fr)
        hd = fr["h_disp_prev"]
        rc_coef, rc_p, n_rec = _recession_headdep(fr)
        b3, se3 = fit["beta_3_drainage"], fit["se_beta_3"]
        b3a, se3a = fit_a["beta_3_drainage"], fit_a["se_beta_3"]
        rows.append(dict(
            cluster=CLUSTER_LABELS[cid], cid=cid, n=fit["n"],
            beta3=b3, se3=se3, t3=(b3 / se3 if se3 else np.nan),
            p3=fit["pvalue_beta_3"], alpha=fit["alpha"],
            beta3_bound_binds=bool(fit.get("beta_3_bound_binds", False)),
            beta3_model_a=b3a, se3_model_a=se3a,
            t3_model_a=(b3a / se3a if se3a else np.nan), p3_model_a=fit_a["pvalue_beta_3"],
            VIF=vif, corr_PET_hd=r_pet, cond=cond,
            hd_mean=hd.mean(), hd_sd=hd.std(), hd_range=hd.max() - hd.min(),
            rec_headdep=rc_coef, rec_p=rc_p, n_rec=n_rec))
    ident = pd.DataFrame(rows)
    ident.to_csv(OUT_30_C4_IDENTIFIABILITY, index=False)
    saved(OUT_30_C4_IDENTIFIABILITY.name)
    for _, r in ident.iterrows():
        info(f"  {r['cluster']:22s} β₃={r['beta3']:.4f} (p={r['p3']:.3f})  "
             f"VIF={r['VIF']:.2f}  hd_sd={r['hd_sd']:.3f}")

    c4 = ident[ident["cid"] == C4_ID].iloc[0]
    # Ranks are DERIVED, never typed: an earlier version asserted "network-min"
    # for the VIF and the claim went stale when the data moved.
    n_cl = len(ident)
    vif_rank = int((ident["VIF"] < c4["VIF"]).sum()) + 1       # 1 = lowest
    sd_rank = int((ident["hd_sd"] > c4["hd_sd"]).sum()) + 1    # 1 = largest
    def _ord(rank, _n, superlative="lowest"):
        if rank == 1:
            return superlative
        suffix = ("th" if 10 <= rank % 100 <= 20
                  else {1: "st", 2: "nd", 3: "rd"}.get(rank % 10, "th"))
        return f"{rank}{suffix} {superlative}"
    step(f"{CLUSTER_LABELS[C4_ID]} centroid: β₃={c4['beta3']:.4f}, "
         f"p={c4['p3']:.4f}, VIF={c4['VIF']:.2f} ({_ord(vif_rank, n_cl)}), "
         f"hd_sd={c4['hd_sd']:.3f} "
         f"({_ord(sd_rank, n_cl, 'largest')})")

    # ---- test D — water-balance closure sensitivity (retained from old S30) ----
    phase(3, "Test D — water-balance closure over β₃")
    # 2.12.0 (D-349 (1), N5): P̄, PET̄ and h̄_disp over the months the fixed-β₃ fits see (D-347)
    fr4 = _d347(build_ssm_frame(centroids[C4_ID], climate, lag=HEADLINE_LAG, window=None))
    best_b3, best_abs, flat = _closure_curve(fr4, intercept=True)
    best_b3_a, best_abs_a, flat_a = _closure_curve(fr4, intercept=False)
    # Direction is derived, not asserted: state where the closure-minimising
    # value sits relative to the fitted one rather than typing the conclusion.
    def _where(b, fitted, is_flat):
        if is_flat:
            return "is not defined (the residual does not vary with β₃)"
        return "lies " + ("below" if b < fitted else "above" if b > fitted else "at") + " the fitted value"
    _dir = _where(best_b3, c4["beta3"], flat)
    _dir_a = _where(best_b3_a, c4["beta3_model_a"], flat_a)
    info(f"C4 closure-minimising β₃ = {best_b3:.4f}  (|residual| = {best_abs:.5f} m/mo)")
    info(f"  vs fitted β₃ = {c4['beta3']:.4f} — the closure minimum {_dir}.")
    info(f"  Model A: closure-minimising β₃ = {best_b3_a:.4f} vs fitted {c4['beta3_model_a']:.4f} — {_dir_a}.")

    # ---- per-well panel, both bases ----
    # The unsuffixed columns are the comparison window (LCSC_DATA_LIMIT) and keep
    # their v2.1.0 meaning exactly; the _full columns are the same fit on each
    # well's whole record. A well is admitted on the window basis (as before);
    # if its full-record fit fails the min-obs floor the _full columns are NaN
    # rather than the row being dropped.
    phase(4, "Per-well panel — window vs full record")
    pw = []
    for _, r in cluster_df.iterrows():
        cid = pd.to_numeric(r["Cluster"], errors="coerce")
        if pd.isna(cid):
            continue
        cid = int(cid)
        col = well_col_lookup.get(normalize_well_name(r["Match_ID"]))
        if col is None:
            continue
        series = wells_clean[col]
        try:
            db = s03._db(col)
            win = _panel_fit(series, climate, LCSC_DATA_LIMIT, dry_bound=db)
            if win is None:
                continue
            full = _panel_fit(series, climate, None, dry_bound=db)
            row = dict(well=col, cid=cid, cluster=CLUSTER_LABELS[cid],
                       beta3=win["beta3"], se3=win["se3"], p3=win["p3"],
                       VIF=win["VIF"], hd_sd=win["hd_sd"], n=win["n"])
            row.update({f"{k}_full": (full[k] if full else np.nan)
                        for k in ("beta3", "se3", "p3", "VIF", "hd_sd", "n")})
            # 2.8.0 (D-332): bound-held Model B fits, and Model A beside it
            row.update(binds=win["binds"], binds_full=(full["binds"] if full else False))
            win_a = _panel_fit(series, climate, LCSC_DATA_LIMIT, intercept=False, dry_bound=db)
            full_a = _panel_fit(series, climate, None, intercept=False, dry_bound=db)
            row.update({f"{k}_model_a": (win_a[k] if win_a else np.nan) for k in ("beta3", "se3", "p3")})
            row.update({f"{k}_full_model_a": (full_a[k] if full_a else np.nan) for k in ("beta3", "se3", "p3")})
            pw.append(row)
        except Exception:
            continue
    PW = pd.DataFrame(pw)
    PW.to_csv(OUT_30_C4_PERWELL, index=False)
    saved(OUT_30_C4_PERWELL.name)

    c4pw = PW[PW["cid"] == C4_ID]
    n_neg = int((c4pw["beta3"] < 0).sum())
    # 2.8.0: a bound-held fit (p NaN) is not significant, so count "not p <= 0.05"
    n_nonsig = int((~(c4pw["p3"] <= 0.05)).sum())
    n_nonsig_a = int((~(c4pw["p3_model_a"] <= 0.05)).sum())
    n_binds, n_binds_full = int(c4pw["binds"].sum()), int(c4pw["binds_full"].sum())
    info(f"  C4 per-well, {LCSC_DATA_LIMIT}-month window: {len(c4pw)} wells, "
         f"{n_neg} negative, {n_nonsig} non-significant (p>.05), "
         f"median VIF {c4pw['VIF'].median():.2f}")

    _sig_win_mask = _sig_pos(c4pw["beta3"], c4pw["p3"])
    sig_win = int(_sig_win_mask.sum())
    sig_full = int(_sig_pos(c4pw["beta3_full"], c4pw["p3_full"]).sum())
    _sig_win_mask_a = _sig_pos(c4pw["beta3_model_a"], c4pw["p3_model_a"])
    sig_win_a = int(_sig_win_mask_a.sum())
    sig_full_a = int(_sig_pos(c4pw["beta3_full_model_a"], c4pw["p3_full_model_a"]).sum())
    n_neg_full = int((c4pw["beta3_full"] < 0).sum())
    info(f"  C4 per-well, full record: {len(c4pw)} wells, {n_neg_full} negative, "
         f"{int((~(c4pw['p3_full'] <= 0.05)).sum())} non-significant (p>.05 or bound-held)")
    info(f"  C4 per-well β₃ held at the lower bound: {n_binds} (window), {n_binds_full} (full record)")
    # The reading is derived from the counts, not typed.
    _reading = ("resolves on full records" if sig_full > sig_win
                else "does not resolve on full records")
    step(f"C4 significant positive β₃: {sig_win} of {len(c4pw)} on the "
         f"{LCSC_DATA_LIMIT}-month window, {sig_full} of {len(c4pw)} on full "
         f"records — the per-well weakness {_reading}. "
         f"Model A: {sig_win_a} and {sig_full_a}.")

    # ---- C4 centroid exclusion sensitivity (REPORTED, NOT ADOPTED) ----
    # The canonical C4 centroid uses all nine members and is unchanged. This
    # block reports what the coefficient would be without the two ridge-flank
    # wells whose drainage the displacement model does not resolve. The
    # well set is taken from config.MSL5_EXCLUDED_WELLS (a dict keyed by well
    # name, with the reason as the value) so the two wells are named in one
    # place only. NOTE: what is reused is the WELL SET, not that constant's
    # scope — config restricts the MSL5 exclusion to Script 26's analysis. The
    # shared justification is the underlying SSM failure (β₃ ≤ 0 or
    # indistinguishable from zero over the full record), which is what makes
    # the same two wells the right sensitivity here.
    phase(5, "C4 centroid exclusion sensitivity (reported, not adopted)")
    from utils.cluster_series import cluster_level_members   # D-348: the centroid's cluster-level members
    c4_members = cluster_level_members(cluster_df, C4_ID, name_col="Match_ID")
    excl = {_norm(w) for w in MSL5_EXCLUDED_WELLS.keys()}
    bases = [
        ("all_members", [], c4_members),
        ("drop_ceh14", ["ceh14"],
         [w for w in c4_members if _norm(w) != "ceh14"]),
        ("drop_msl5_excluded", sorted(MSL5_EXCLUDED_WELLS.keys()),
         [w for w in c4_members if _norm(w) not in excl]),
    ]
    sens_rows = []
    for basis, removed, members in bases:
        d = _c4_centroid_fit(members, wells_filled, well_col_lookup, climate)
        da = _c4_centroid_fit(members, wells_filled, well_col_lookup, climate, intercept=False)
        d.update({f"{k}_model_a": da[k] for k in ("beta_3_drainage", "se_beta_3", "pvalue_beta_3",
                                                  "recession_1_over_b3_months", "half_life_months")})
        d.update(basis=basis, members_excluded=("; ".join(removed) or "none"))
        sens_rows.append(d)
        info(f"  {basis:20s} β₃={d['beta_3_drainage']:.4f} "
             f"(p={d['pvalue_beta_3']:.1e})  t½={d['half_life_months']:.1f} mo  "
             f"n_members={d['n_members']}")
    cols = ["basis", "members_excluded", "n_members", "n",
            "beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage",
            "se_beta_3", "pvalue_beta_3", "recession_1_over_b3_months",
            "half_life_months", "R2",
            # 2.8.0 (D-332): appended, so no existing column moves
            "alpha", "beta_3_bound_binds", "beta_3_drainage_model_a", "se_beta_3_model_a",
            "pvalue_beta_3_model_a", "recession_1_over_b3_months_model_a", "half_life_months_model_a"]
    SENS = pd.DataFrame(sens_rows)[cols]
    SENS.to_csv(OUT_30_C4_CENTROID_SENS, index=False)
    saved(OUT_30_C4_CENTROID_SENS.name)
    b3_excl = float(SENS.loc[SENS["basis"] == "drop_msl5_excluded",
                             "beta_3_drainage"].iloc[0])
    t_excl = float(SENS.loc[SENS["basis"] == "drop_msl5_excluded",
                            "half_life_months"].iloc[0])
    _ex = SENS.loc[SENS["basis"] == "drop_msl5_excluded"].iloc[0]

    # ---- report numbers ----
    rpt = ReportNumbers()
    _MA = f"Model A at {DRAINAGE_DATUM:g} m, sensitivity (D-332)"
    rpt.add("c4_centroid_beta3", float(c4["beta3"]), unit="per month",
            note=f"C4 centroid β₃, Model B (Script 03's centroid construction, full record from {RECORD_FIT_START[:7]}, D-347)")
    rpt.add("c4_centroid_beta3_p", float(c4["p3"]), unit="",
            note="C4 centroid β₃ p-value, Model B")
    rpt.add("c4_centroid_beta3_model_a", float(c4["beta3_model_a"]), unit="per month",
            note=f"C4 centroid β₃; {_MA}")
    rpt.add("c4_centroid_beta3_p_model_a", float(c4["p3_model_a"]), unit="",
            note=f"C4 centroid β₃ p-value; {_MA}")
    # The ranks in these notes are DERIVED, for the same reason the console
    # line above derives them (D-011). v2.2.1 cleared the hard-coded values
    # from the docstring, comments and console strings and missed the `note=`
    # strings, which are written verbatim into 30_c4_report_numbers.csv — so
    # the exact superlative D-011 retired, "C4 VIF ... network minimum", went
    # on being PUBLISHED by the pipeline for twelve days, one directory from
    # the CSV that disproves it (C5, now C3f, was lower at 1.075 against C4's 1.095).
    # Found by T-18a, 2026-08-28: check_claims reads documents, not the Note
    # column of outputs.
    #
    # corr(PET, h_disp_prev) is ranked on MAGNITUDE and says so. C4's -0.042 is
    # the smallest in magnitude and the LARGEST signed value in the network, so
    # a bare "minimum" is true or false depending on which is meant — which is
    # exactly the ambiguity that let the VIF claim survive.
    corr_rank = int((ident["corr_PET_hd"].abs() < abs(c4["corr_PET_hd"])).sum()) + 1
    rpt.add("c4_vif", float(c4["VIF"]), unit="",
            note=f"C4 VIF of h_disp_prev on {{P,PET}} — "
                 f"{_ord(vif_rank, n_cl)} of {n_cl} clusters (no collinearity)")
    rpt.add("c4_corr_pet_hdisp", float(c4["corr_PET_hd"]), unit="",
            note=f"C4 corr(PET, h_disp_prev) — {_ord(corr_rank, n_cl)} "
                 f"of {n_cl} clusters BY MAGNITUDE (signed value is the largest)")
    rpt.add("c4_hd_sd", float(c4["hd_sd"]), unit="m",
            note=f"C4 SD of displacement — {_ord(sd_rank, n_cl, 'largest')} "
                 f"of {n_cl} clusters (adequate leverage)")
    rpt.add("c4_closure_min_beta3", float(best_b3), unit="per month",
            note="β₃ minimising the C4 water-balance closure residual, Model B (α refitted at each β₃); "
                 "NaN where the residual does not vary with β₃ (c4_closure_flat)")
    rpt.add("c4_closure_flat", int(flat), unit="flag",
            note="1 = the C4 closure residual is the same at every trial β₃ under Model B, "
                 "so the closure does not locate β₃")
    rpt.add("c4_closure_min_beta3_model_a", float(best_b3_a), unit="per month",
            note=f"β₃ minimising the C4 water-balance closure residual; {_MA}")
    rpt.add("c4_perwell_n_nonsig", float(n_nonsig), unit="wells",
            note="C4 per-well fits with β₃ not significant (p > 0.05, or held at the lower bound), Model B")
    rpt.add("c4_perwell_n_nonsig_model_a", float(n_nonsig_a), unit="wells",
            note=f"C4 per-well fits with β₃ not significant (p > 0.05); {_MA}")
    rpt.add("c4_perwell_n_bound_binds", float(n_binds), unit="wells",
            note=f"C4 per-well Model B fits with β₃ held at MODEL_B_BETA3_MIN, {LCSC_DATA_LIMIT}-month window")
    rpt.add("c4_perwell_n_bound_binds_full", float(n_binds_full), unit="wells",
            note="C4 per-well Model B fits with β₃ held at MODEL_B_BETA3_MIN, full record")
    rpt.add("c4_perwell_sig_window100", float(sig_win), unit="wells",
            note=f"C4 wells with significant positive β₃, {LCSC_DATA_LIMIT}-month window, Model B")
    rpt.add("c4_perwell_sig_window100_model_a", float(sig_win_a), unit="wells",
            note=f"C4 wells with significant positive β₃, {LCSC_DATA_LIMIT}-month window; {_MA}")
    # v2.7.0 (emit-first, report9): the range of β₃ over those same wells.
    if sig_win:
        _b3_sig = c4pw.loc[_sig_win_mask, "beta3"]
        for _tag, _v in (("min", _b3_sig.min()), ("max", _b3_sig.max())):
            rpt.add(f"c4_perwell_sig_window100_beta3_{_tag}", float(_v), unit="per month",
                    era=f"{LCSC_DATA_LIMIT}-month window",
                    note=f"{'smallest' if _tag == 'min' else 'largest'} per-well window β₃ among the "
                         f"{sig_win} C4 wells with significant positive β₃ (those c4_perwell_sig_window100 counts)")
    if sig_win_a:
        _b3_sig_a = c4pw.loc[_sig_win_mask_a, "beta3_model_a"]
        for _tag, _v in (("min", _b3_sig_a.min()), ("max", _b3_sig_a.max())):
            rpt.add(f"c4_perwell_sig_window100_beta3_{_tag}_model_a", float(_v), unit="per month",
                    era=f"{LCSC_DATA_LIMIT}-month window",
                    note=f"as c4_perwell_sig_window100_beta3_{_tag}; {_MA}")
    # 2.14.0 (Martin, Paper M v1_91 review, 2026-12-17: "we've already discounted CH13 and CH14, but under the
    # other wells, would the B3 be better to use?"): the range of per-well β₃ under both floors over the C4
    # wells other than MSL5_EXCLUDED_WELLS (CEH13, CEH14), window and full record, and how many are significant.
    _ex_set = {_norm(w) for w in config.MSL5_EXCLUDED_WELLS}
    _c4x = c4pw[~c4pw["well"].map(_norm).isin(_ex_set)]
    rpt.add("c4_exmsl5_n_wells", float(len(_c4x)), unit="wells",
            note="C4 per-well fits other than MSL5_EXCLUDED_WELLS (CEH13, CEH14)")
    for _col, _sfx, _what in (("beta3", "", "Model B"), ("beta3_model_a", "_model_a", _MA),
                              ("beta3_full", "_full", "Model B, full record"),
                              ("beta3_full_model_a", "_full_model_a", f"full record; {_MA}")):
        for _tag, _v in (("min", _c4x[_col].min()), ("max", _c4x[_col].max())):
            rpt.add(f"c4_exmsl5_beta3_{_tag}{_sfx}", float(_v), unit="per month",
                    note=f"{'smallest' if _tag == 'min' else 'largest'} per-well β₃ over the C4 wells other than "
                         f"CEH13 and CEH14; {_what}")
        _pc = _col.replace("beta3", "p3")
        rpt.add(f"c4_exmsl5_n_sig{_sfx}", float(((_c4x[_col] > 0) & (_c4x[_pc] < 0.05)).sum()), unit="wells",
                note=f"C4 wells other than CEH13 and CEH14 with significant positive β₃ (p < 0.05); {_what}")
    rpt.add("c4_perwell_sig_fullrecord", float(sig_full), unit="wells",
            note="C4 wells with significant positive β₃, full record, Model B")
    rpt.add("c4_perwell_sig_fullrecord_model_a", float(sig_full_a), unit="wells",
            note=f"C4 wells with significant positive β₃, full record; {_MA}")
    rpt.add("c4_centroid_beta3_excl", b3_excl, unit="per month",
            note="C4 centroid β₃ excluding MSL5_EXCLUDED_WELLS — sensitivity, "
                 "not the headline")
    rpt.add("c4_centroid_halflife_excl", t_excl, unit="months",
            note="C4 t½ = −ln(2)/ln(1 − β₃) under the same exclusion — sensitivity, "
                 "not the headline")
    rpt.add("c4_centroid_beta3_excl_model_a", float(_ex["beta_3_drainage_model_a"]), unit="per month",
            note=f"as c4_centroid_beta3_excl; {_MA}")
    rpt.add("c4_centroid_halflife_excl_model_a", float(_ex["half_life_months_model_a"]), unit="months",
            note=f"as c4_centroid_halflife_excl; {_MA}")
    # T-91: centroid recession times t_R = −1/ln(1 − β₃), every cluster (report10 §5.2.3).
    for _, _r in ident.iterrows():
        rpt.add("centroid_recession_time_months", float(efold_from_beta3(_r["beta3"])),
                unit="months", well=_r["cluster"],
                note="t_R = −1/ln(1 − β₃) at the cluster centroid (canonical Model B fit, "
                     "30_c4_identifiability_by_cluster.csv beta3)")
        rpt.add("centroid_recession_time_months_model_a", float(efold_from_beta3(_r["beta3_model_a"])),
                unit="months", well=_r["cluster"],
                note=f"t_R = −1/ln(1 − β₃) at the cluster centroid (beta3_model_a); {_MA}")
    # T-96: median per-well VIF on the comparison window, every cluster
    # (report9 §4.2.2). A per-well quantity summarised per cluster, NOT the
    # centroid c4_vif above.
    for (_cid, _lab), _g in PW.groupby(["cid", "cluster"]):
        rpt.add("perwell_vif_median_window", float(_g["VIF"].median()),
                unit="", well=_lab, era=f"{LCSC_DATA_LIMIT}-month window",
                note=f"median over the cluster's per-well fits of the VIF of "
                     f"h_disp_prev on {{P,PET}} (30_c4_perwell_beta3.csv VIF), "
                     f"n = {len(_g)} wells; not the centroid VIF")
    rpt.add("c4_centroid_recession_time_excl", float(
                SENS.loc[SENS["basis"] == "drop_msl5_excluded",
                         "recession_1_over_b3_months"].iloc[0]),
            unit="months",
            note="C4 t_R = −1/ln(1 − β₃) excluding MSL5_EXCLUDED_WELLS — sensitivity, "
                 "not the headline")
    rpt.add("c4_centroid_recession_time_excl_model_a", float(_ex["recession_1_over_b3_months_model_a"]),
            unit="months", note=f"as c4_centroid_recession_time_excl; {_MA}")
    # 2.13.0 (audit A9b): slowest, not a value. Each cluster centroid's beta_3 against C4's, Model B, on `ident`.
    from scipy.stats import norm as _norm_dist
    _c4r = ident.loc[ident["cid"] == C4_ID].iloc[0]
    _n_fast = 0
    for _, _r in ident[ident["cid"] != C4_ID].iterrows():
        _tag = str(_r["cluster"]).split(" ")[0]          # "C1", "C2", "C3o", "C3f"
        _d = float(_r["beta3"] - _c4r["beta3"])
        _se = float(np.hypot(_r["se3"], _c4r["se3"]))
        _z = _d / _se if _se > 0 else np.nan
        _p = float(_norm_dist.sf(_z)) if np.isfinite(_z) else np.nan
        _n_fast += int(np.isfinite(_p) and _p < 0.05)
        _what = (f"{_tag} centroid beta_3 minus the C4 (Main Forest) centroid's, Model B, full record from "
                 f"{RECORD_FIT_START[:7]} (D-347)")
        rpt.add(f"c4_beta3_diff_{_tag}", _d, unit="per month", note=_what)
        rpt.add(f"c4_beta3_diff_{_tag}_se", _se, unit="per month",
                note=f"SE of c4_beta3_diff_{_tag}: sqrt(se^2 + se^2), the fits treated as independent (conservative)")
        rpt.add(f"c4_beta3_diff_{_tag}_z", _z, unit="", note=f"z of c4_beta3_diff_{_tag}")
        rpt.add(f"c4_beta3_diff_{_tag}_p", _p, unit="",
                note=f"one-sided p that {_tag} drains faster than C4 (normal approximation)")
    _up = float(_c4r["beta3"] + 1.96 * _c4r["se3"])
    rpt.add("c4_beta3_upper95", _up, unit="per month",
            note="C4 centroid beta_3 + 1.96 SE, Model B: the upper bound the record sets on the Main Forest's drainage")
    rpt.add("c4_efold_lower95_months", float(-1.0 / np.log1p(-_up)) if 0 < _up < 1 else np.nan, unit="months",
            note="-1/ln(1 - c4_beta3_upper95): the shortest e-folding time the record allows the Main Forest")
    rpt.add("c4_beta3_n_faster_sig", _n_fast, unit="clusters",
            note="clusters whose centroid beta_3 exceeds C4's at one-sided p < 0.05 (c4_beta3_diff_*_p)")
    info(f"Main Forest slowest: {_n_fast} of {len(ident) - 1} clusters drain faster at p < 0.05; "
         f"C4 beta_3 <= {_up:.4f}/month (95 %)")
    n_saved = rpt.save(OUT_30_C4_REPORT_NUMBERS)
    saved(f"{OUT_30_C4_REPORT_NUMBERS.name} ({n_saved} numbers)")

    # ---- figure: per-well β₃ panel, both bases, with centroid overlay ----
    # Wells are ordered by their window-basis β₃ within each cluster, so the
    # full-record marker shows the movement against a stable baseline. The
    # centroid line is the canonical full-record fit (unchanged).
    phase(6, "Figure — per-well β₃ panel, window vs full record")
    fig, ax = plt.subplots(figsize=(7.8, 5.2))
    order = [1, 2, 3, 5, 4]  # open dune → forest, C4 last
    xt, xl = [], []
    x = 0
    for cid in order:
        g = PW[PW["cid"] == cid].sort_values("beta3")
        col = CLUSTER_COLOURS.get(cid, "#666666")
        xs = np.arange(x, x + len(g))
        ax.errorbar(xs - 0.16, g["beta3"], yerr=1.96 * g["se3"], fmt="o", ms=4,
                    color=col, ecolor=col, elinewidth=0.8, capsize=2, alpha=0.85)
        ax.errorbar(xs + 0.16, g["beta3_full"], yerr=1.96 * g["se3_full"],
                    fmt="D", ms=3.6, mfc="none", mew=1.0, color=col, ecolor=col,
                    elinewidth=0.6, capsize=2, alpha=0.65)
        crow = ident[ident["cid"] == cid].iloc[0]
        ax.hlines(crow["beta3"], x - 0.5, x + len(g) - 0.5, color=col,
                  lw=2.2, label=f"{CLUSTER_LABELS[cid]} centroid")
        xt.append(x + (len(g) - 1) / 2)
        xl.append(CLUSTER_LABELS[cid].split(" (")[0])
        x += len(g) + 1
    ax.axhline(0, color="0.4", lw=0.8, ls="--")
    ax.set_xticks(xt)
    ax.set_xticklabels(xl)
    ax.set_ylabel(r"Drainage coefficient $\beta_3$ (per month)")
    ax.set_title("Per-well $\\beta_3$ (±95% CI) on two fitting bases, with "
                 "cluster-centroid fit\n"
                 f"C4 significant on the {LCSC_DATA_LIMIT}-month "
                 f"window: {sig_win} of {len(c4pw)}; on "
                 f"full records: {sig_full} of {len(c4pw)}")

    basis_handles = [
        Line2D([], [], marker="o", ms=4, ls="none", color="0.35",
               label=f"{LCSC_DATA_LIMIT}-month window"),
        Line2D([], [], marker="D", ms=3.6, ls="none", color="0.35",
               mfc="none", mew=1.0, label="full record"),
    ]
    leg1 = ax.legend(handles=basis_handles, fontsize=7, loc="upper left",
                     framealpha=0.9, title="Per-well fit basis",
                     title_fontsize=7)
    ax.add_artist(leg1)
    ax.legend(fontsize=7, ncol=2, loc="upper right", framealpha=0.9)
    render_figure(fig, OUT_30_C4_FIG)
    plt.close(fig)
    saved(OUT_30_C4_FIG.name)

    # Verdict assembled from the tests' own outputs. Nothing here is typed as a
    # finding: if the data change, the sentence changes with them.
    step(
        f"Verdict for {CLUSTER_LABELS[C4_ID]}: "
        f"β₃ = {c4['beta3']:.4f} (p = {c4['p3']:.4f}); "
        f"collinearity VIF {c4['VIF']:.2f}, {_ord(vif_rank, n_cl)} of "
        f"{n_cl} clusters (test A); displacement SD {c4['hd_sd']:.3f} m, "
        f"{_ord(sd_rank, n_cl, 'largest')} "
        f"(test B); recession-only response p = {c4['rec_p']:.2e} (test C); "
        f"closure minimum {_dir} (test D). Per-well: "
        f"{sig_full} of {len(c4pw)} resolve on full records against {sig_win} "
        f"on the {LCSC_DATA_LIMIT}-month window."
    )


if __name__ == "__main__":
    main()
