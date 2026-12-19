"""
====================================================================================
23_ridge_recharge_lag_test.py — Test the ridge-derived recharge hypothesis
====================================================================================

LIMITATION NOTE (2026-05-17):
    This diagnostic is retained for completeness but its result should not
    be cited as confirmation or refutation of ridge-derived recharge.

    The test design — peak-correlation lag of residuals against rainfall,
    Spearman-correlated with distance from a ridge reference point — was
    investigated in detail in May 2026 and found to be statistically
    degenerate against this dataset for four structural reasons:

      1. Monthly time resolution cannot resolve sub-monthly to ~2-month
         travel times across a ~2 km transect. 60+ of 64 wells peak at
         lag 1 or 2 regardless of distance from the ridge, even under a
         clean Box-Jenkins pre-whitened reformulation.

      2. Peak-lag is a poor summary of the cross-correlation function.
         It discards amplitude and shape information, and the argmax over
         a bounded discrete lag grid has no clean sampling distribution
         under standard statistical inference.

      3. The water-balance residual that the ridge mechanism would explain
         is ~2.5% of annual flux — at or below the per-well α uncertainty
         of the headline SSM. A signal of this magnitude is at the noise
         floor of the data regardless of test design.

      4. A methodological floor at short lags. OLS residuals are orthogonal
         to the fitted rainfall regressors at lags 0 and 1 by construction,
         so the peak-lag statistic is partly determined by the fitting
         procedure rather than by hydrology. 43 of the 51 significant peaks
         fall at lag 2. The concentration at lag 2 is therefore not a
         travel-time observation and must not be reported as one.

    The ridge-recharge hypothesis is therefore neither confirmed nor
    refuted by the current monitoring design; this is a limitation of the
    data, not of the test. As of the 2026-08-06 correction to Script 20 the
    question is moot in any case: the water-balance residual field carries no
    spatial structure, so there is no ridge-margin anomaly for lateral
    recharge to explain. See §4.9.7 and §5.2.1 of the main report and §S.16
    of the Methods Supplement for the final framing.

Purpose:
    Tests whether the water-balance residual attributed to ridge-derived recharge
    in earlier revisions of the report (then §4.4.2 / §5.3; now §4.9.7 /
    §5.2.1) behaves like genuine lateral recharge
    from the northern rock ridge, or whether it is more likely to be model
    misspecification absorbing under a common label.

    The physical hypothesis:
        If the residual is genuinely ridge-derived recharge, then water arriving
        at any given well had to travel from the ridge to that well. This travel
        has a time, and that time must increase with distance from the ridge.
        The lag structure of the residual series, cross-correlated against
        rainfall, should therefore show a peak-correlation lag that increases
        with distance from the ridge reference point.

        If no such distance-lag relationship exists, the residual cannot be
        attributed to ridge recharge on mechanistic grounds alone.

    Methodological note:
        Script 22 characterises the headline SSM residuals
        (Delta_h = a + b1*P(t) - b2*PET(t) - b3*h_disp_prev(t)) across the
        reference network. The residuals are close to white with a small
        NEGATIVE first-order autocorrelation: network mean phi = -0.126,
        median -0.129, and only three of 64 wells exceed |phi| = 0.3
        (22_model_b_fits.csv). There is therefore no positive persistence
        for a vadose-zone moisture-memory reading to rest on, and the
        premise that a generic first-order rainfall lag needs absorbing
        is weaker than earlier revisions of this docstring asserted.

        This script nonetheless refits with BOTH P(t) and P(t-1) as
        regressors, so that the residuals of the richer model cannot carry
        a generic first-order rainfall confound by construction. See the
        LIMITATION NOTE above, reason (4): that same construction makes the
        peak-lag statistic partly an artefact of the fit rather than an
        observation of travel time.

    The report's fitted b1, b2, b3 and alpha values are UNCHANGED by this script
    and remain authoritative. This is a diagnostic analysis, not a revision.

    SSM specification note:
        The β₃ term uses the displacement formulation (h_disp = DRAINAGE_DATUM +
        h_depth), matching Script 03. This ensures the β₃ coefficient is on the
        same scale as the pipeline's headline fits.

        DESIGN NOTE: The extended model deliberately includes both P(t) and P(t-1)
        to absorb a generic vadose-zone lag. Now
        that the headline model uses HEADLINE_LAG from config, an alternative
        would be to shift both terms accordingly. The current formulation
        (P(t) + P(t-1)) is retained pending a scientific review of whether
        the two-month spanning window serves the same absorb-the-generic-lag
        purpose regardless of the headline lag choice.
        See MODEL_SPECIFICATION_AUDIT.md, Scientific Question B.

Outputs:
    INT_23_RESIDUALS_WIDE      — cleaner residuals from the P(t)+P(t-1) model
    INT_23_FITS_TABLE          — per-well fits with b10, b11, alpha, R2, etc.
    OUT_23_CCF_HEADLINE        — CCFs overlaid for headline ridge wells
    OUT_23_LAG_VS_DISTANCE     — the KEY FIGURE: peak lag vs distance from ridge
    OUT_23_LAG_MAP             — spatial map of peak-correlation lag
    OUT_23_BETAS_BY_CLUSTER    — b10 vs b11 by cluster (diagnostic check)
    OUT_23_TEST_SUMMARY        — plain-text summary of the hypothesis test result

Ridge reference point: config.RIDGE_REF_E / config.RIDGE_REF_N (OSGB36)
====================================================================================
"""

__version__ = "1.9.0"  # 2026-12-19 (changelog 2026-12-19g): the peak-lag distribution and per-cluster mean lag and mean |peak r| over every significant-peak well with a cluster, for SM S5.4. Was "1.8.0"  # 2026-11-27 (D-349 (1), A5): the extended Model B (its own OLS) is fitted on D-347's window, from RECORD_FIT_START; the h_prev of January 2010 is December 2009's head, as fit_ssm keeps it. Was "1.7.0"  # 2026-11-27 (D-348): the C4 vs C2+C3o peak-lag test, cluster-mean and cluster-median b11 keys and the cluster-mean ratio bars from cluster-level wells; per-well fits, maps and the network Spearman test keep every well; C5 notes read C3f. Was "1.6.0"  # Hollingham (2026) — 2026-11-24 (T-178, D-317). The house style: render_utils.apply_house_style()
#   replaces this script's inline rcParams dict, so MPL_DEFAULTS (fonts, T-176's hinting pins) reaches its figures;
#   only the keys where it departs from the house are set after it. Figures move on the next run.
# "1.5.0"  # Hollingham (2026) — 2026-09-29. T-96: 23_report_numbers.csv also carries
#   ridge_lag_n_significant_peak_wells, the n of the Spearman peak-lag test as a value row
#   (report10 §5.2.1). Emit-only.
# 1.4.0  # Hollingham (2026) — 2026-09-28. T-91: emit report numbers
#   (wells analysed, C4-vs-C2/C3 peak-lag Mann-Whitney U, peak-lag/distance
#   Spearman rho, per-cluster beta_11 lagged-fraction median/mean, and
#   P(t-1)/drainage-regressor collinearity mean+range) to OUT_23_REPORT_NUMBERS.
# 1.3.0  Hollingham (2026) — 2026-09-25. D-195 (a monthly change is one calendar month): h_prev is taken on the calendar
#   before incomplete months drop, and the AR(1) estimate and the pre-whitening run on a
#   calendar-indexed series, so t-1 is always the previous month.
# 1.2.1  Hollingham (2026) — 2026-08-26: comment on the inactive n_eff floor (T-14 D6)
#
# Nothing in this module should restate a pipeline result as a literal: model
# inputs come from utils/config.py, pipeline-derived quantities are read live
# from the committed CSVs (falling back to utils/pipeline_params.default_value()
# with a console warning on a first pass).

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); del _sys, _os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm

from utils.paths import (
    make_all_dirs,
    DATA_DIR,
    INT_WELLS_CLEAN, INT_CLIMATE, INT_LOCATIONS, INT_CLUSTER_STATS,
    # New Script 23 paths — added to paths.py by accompanying patch:
    INT_23_RESIDUALS_WIDE, INT_23_FITS_TABLE,
    OUT_23_CCF_HEADLINE, OUT_23_LAG_VS_DISTANCE, OUT_23_LAG_MAP,
    OUT_23_BETAS_BY_CLUSTER, OUT_23_TEST_SUMMARY,
    OUT_23_REPORT_NUMBERS,
)
from utils.render_utils import apply_house_style  # noqa: E402  (T-178)
from utils.report_numbers_utils import ReportNumbers
from utils.data_utils import normalize_well_name
from utils.map_utils import add_kml_features, add_en_axes
from utils.config import (RESIDUAL_DIAG_MIN_MONTHS,
                          RESIDUAL_DIAG_EXCLUDED_WELLS,
                          CLUSTER_LABELS, CLUSTER_COLOURS, DRAINAGE_DATUM,
                          RIDGE_REF_E, RIDGE_REF_N, RIDGE_MAX_DISTANCE_M)
from utils.config import RECORD_FIT_START   # 1.8.0 (D-349 (1)): the D-347 record window

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils.render_utils import render_figure


# ==========================================
# CONFIGURATION
# ==========================================
MAX_LAG = 12

# Record-length floor and the excluded-well set are shared with Script 24 and
# defined in config.py; see RESIDUAL_DIAG_EXCLUDED_WELLS for the rationale per
# well, including the Llyn Rhos-Ddu lake gauge, which is not a classified dipwell.
MIN_MONTHS          = RESIDUAL_DIAG_MIN_MONTHS
EXCLUDED_WELLS_NORM = RESIDUAL_DIAG_EXCLUDED_WELLS

# Ridge reference point (OSGB36)
RIDGE_E = RIDGE_REF_E   # config.py — shared ridge reference point
RIDGE_N = RIDGE_REF_N

# Site extent filter to drop garbage coordinates (e.g. a 'pdfs' record at
# 300+ km from the site). Anything outside ~3 km of the ridge reference is
# not a real Newborough well.
MAX_RIDGE_DISTANCE_M = RIDGE_MAX_DISTANCE_M   # config.py

# CLUSTER_LABELS and CLUSTER_COLOURS imported from utils.config (k=5 partition).

# Wells highlighted in the headline CCF figure
HEADLINE_WELLS = ['ceh14', 'ceh34', 'ceh13', 'ceh2']

apply_house_style()  # T-178: render_utils.MPL_DEFAULTS, then this script's own departures


# ==========================================
# CORE COMPUTATION
# ==========================================

def ridge_distance(easting, northing):
    """Euclidean distance (m) from the ridge reference point."""
    return float(np.sqrt((easting - RIDGE_E) ** 2 + (northing - RIDGE_N) ** 2))


def fit_extended_model(well_series, climate,
                       drainage_datum=DRAINAGE_DATUM):
    """
    Fit the extended Model B:
        Delta_h(t) = alpha + b10*P(t) + b11*P(t-1)
                     - b2*PET(t) - b3*h_disp_prev(t)

    where h_disp_prev = DRAINAGE_DATUM + h_prev  (displacement formulation,
    matching Script 03), on D-347's window from RECORD_FIT_START (1.8.0).

    Including P(t-1) absorbs the generic vadose-zone lag that Script 22
    demonstrated contaminates the single-period SSM residuals everywhere.

    Returns dict with params and residual series, or None if the fit fails.
    """
    P_full = pd.to_numeric(climate['P_m'], errors='coerce')
    P_lag1 = P_full.shift(1)

    df = pd.DataFrame({
        'h':      pd.to_numeric(well_series, errors='coerce'),
        'P':      P_full,
        'P_lag1': P_lag1,
        'PET':    pd.to_numeric(climate['PET'], errors='coerce'),
    }).sort_index()

    if len(df.dropna()) < MIN_MONTHS:
        return None

    # h_prev on the monthly calendar, before incomplete months drop (D-195)
    df['h_prev']  = df['h'].shift(1)
    df['Delta_h'] = df['h'] - df['h_prev']

    # Displacement above drainage datum for β₃ predictor
    df['h_disp_prev'] = drainage_datum + df['h_prev']

    df = df.dropna()
    df = df[df.index >= pd.Timestamp(RECORD_FIT_START)]   # 1.8.0 (D-349 (1), A5): D-347's window

    if len(df) < MIN_MONTHS - 1:
        return None

    X = pd.DataFrame({
        'P':          df['P'].values,
        'P_lag1':     df['P_lag1'].values,
        'beta_2_atmospheric_draw': -df['PET'].values,
        'beta_3_drainage': -df['h_disp_prev'].values,
    }, index=df.index)
    X = sm.add_constant(X, has_constant='add')

    try:
        model = sm.OLS(df['Delta_h'].values, X).fit()
    except Exception:
        return None

    return {
        'alpha':   float(model.params['const']),
        'beta_10': float(model.params['P']),           # contemporaneous rainfall
        'beta_11': float(model.params['P_lag1']),      # one-month-lagged rainfall
        'beta_2':  float(model.params['beta_2_atmospheric_draw']),
        'beta_3':  float(model.params['beta_3_drainage']),  # positive = drainage increases with head
        'R2':      float(model.rsquared),
        'n':       int(len(df)),
        # T-91: collinearity of the two regressors b11 and b3 compete over —
        # P(t-1) and the drainage regressor h_disp_prev — on this well's fitted
        # frame. Not persisted to INT_23_FITS_TABLE; used only for the
        # network-wide report-number emit in main().
        'corr_p_lag1_h_disp_prev': float(df['P_lag1'].corr(df['h_disp_prev'])),
        'resid':   pd.Series(model.resid, index=df.index, name='resid'),
        'pvalue_b11': float(model.pvalues['P_lag1']),
    }


def _calendar(series):
    """The series on one row per month (D-195): a residual series has holes where
    the well was not read, and a shift across one is not a one-month lag."""
    s = pd.Series(series)
    if isinstance(s.index, pd.DatetimeIndex) and len(s) > 1:
        s = s.reindex(pd.date_range(s.index.min(), s.index.max(), freq='MS'))
    return s


def ar1_phi(x):
    """AR(1) coefficient via OLS, on consecutive calendar months only."""
    s = _calendar(x)
    prev = s.shift(1)
    ok = s.notna() & prev.notna()
    if int(ok.sum()) < 30:
        return 0.0
    X = sm.add_constant(prev[ok].values)
    try:
        return float(sm.OLS(s[ok].values, X).fit().params[1])
    except Exception:
        return 0.0


def prewhiten(series, phi):
    """Apply filter y(t) = x(t) - phi*x(t-1), with t-1 the previous calendar month."""
    s = _calendar(series)
    return s - phi * s.shift(1)


def crosscorr_at_lag(x, y, lag):
    """Pearson r between x(t) and y(t-lag). Series must share the same index."""
    y_lagged = y.shift(lag)
    merged = pd.DataFrame({'x': x, 'y': y_lagged}).dropna()
    if len(merged) < 30:
        return np.nan, len(merged)
    return float(np.corrcoef(merged['x'], merged['y'])[0, 1]), len(merged)


def compute_ccf(residual_pw, P_pw, max_lag=MAX_LAG):
    """Pre-whitened cross-correlation at lags 0..max_lag."""
    out = {}
    for lag in range(0, max_lag + 1):
        r, n = crosscorr_at_lag(residual_pw, P_pw, lag)
        out[f'r_lag{lag:02d}'] = r
        out[f'n_lag{lag:02d}'] = n
    return out


# ==========================================
# PLOTTING
# ==========================================

def plot_ccf_headline(ccf_df, output_path, sig_threshold):
    """Overlay CCF curves for the four headline ridge-adjacent wells."""
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)

    colours_headline = ['#D55E00', '#E69F00', '#CC79A7', '#009E73']
    for well, col in zip(HEADLINE_WELLS, colours_headline):
        row = ccf_df[ccf_df['Well_Normalized'] == well]
        if row.empty:
            continue
        r_vals = [row[f'r_lag{lag:02d}'].iloc[0] for lag in range(MAX_LAG + 1)]
        d = row['ridge_distance_m'].iloc[0]
        ax.plot(range(MAX_LAG + 1), r_vals, marker='o', lw=2.0,
                color=col, label=f"{well.upper()}  (d = {d:.0f} m from ridge)")

    ax.axhline(0, color='black', lw=0.8, ls='-', alpha=0.5)
    ax.axhspan(-sig_threshold, sig_threshold, color='grey', alpha=0.12,
               label=f'Bartlett 95% CI (|r| < {sig_threshold:.2f})')
    ax.set_xlabel('Lag N (months): correlation of residual(t) with P(t - N)')
    ax.set_ylabel('Pearson r (pre-whitened)')
    ax.set_title("Cross-correlation of extended-model residuals with past rainfall\n"
                 "Headline ridge-adjacent wells (after removing generic vadose-zone lag)",
                 fontweight='bold')
    ax.set_xticks(range(MAX_LAG + 1))
    ax.grid(ls='--', alpha=0.4)
    ax.legend(loc='upper right', frameon=True, edgecolor='black', fontsize=9)
    plt.tight_layout()
    render_figure(plt.gcf(), output_path)
    plt.close()
    saved(f"{output_path.name}")


def plot_lag_vs_distance(ccf_df, output_path, sig_threshold, trend_stats):
    """
    The key hypothesis-test figure:
    x-axis = distance from ridge reference point
    y-axis = peak-correlation lag N*
    If ridge recharge has travel-time structure, a positive trend is expected.
    """
    fig, ax = plt.subplots(figsize=(10, 6.5), dpi=300)

    for cid in CLUSTER_LABELS:
        col = CLUSTER_COLOURS[cid]
        sub = ccf_df[(ccf_df['Cluster'] == cid) & ccf_df['peak_significant']]
        if len(sub):
            ax.scatter(sub['ridge_distance_m'], sub['peak_lag'],
                       s=70 + 200 * sub['peak_r'].abs(),
                       color=col, edgecolor='black', linewidth=0.7,
                       alpha=0.85, zorder=3,
                       label=f"{CLUSTER_LABELS[cid]} (n={len(sub)})")

    # Non-significant wells (greyed out)
    sub_ns = ccf_df[~ccf_df['peak_significant']]
    if len(sub_ns):
        ax.scatter(sub_ns['ridge_distance_m'], sub_ns['peak_lag'],
                   s=35, color='lightgrey', edgecolor='grey', linewidth=0.4,
                   alpha=0.5, zorder=2,
                   label=f'No significant peak (n={len(sub_ns)})')

    # Label the key headline wells
    for target in HEADLINE_WELLS + ['nw10', 'nw1']:
        row = ccf_df[ccf_df['Well_Normalized'] == target]
        if not row.empty:
            ax.annotate(target.upper(),
                        xy=(row['ridge_distance_m'].iloc[0], row['peak_lag'].iloc[0]),
                        xytext=(6, 6), textcoords='offset points',
                        fontsize=8, fontweight='bold', zorder=5)

    ax.set_xlabel(f'Distance from ridge reference point ({RIDGE_E:.0f}, {RIDGE_N:.0f}) — metres')
    ax.set_ylabel('Peak-correlation lag N* (months)')
    ax.set_yticks(range(0, MAX_LAG + 1))
    ax.set_ylim(-0.5, MAX_LAG + 0.5)

    # Annotate the trend test result
    stats_text = (
        f"Spearman rho = {trend_stats['spearman_r']:+.3f}, p = {trend_stats['spearman_p']:.3f}\n"
        f"n = {trend_stats['n']} significant-peak wells"
    )
    verdict = ("TREND CONSISTENT WITH RIDGE TRANSPORT"
               if (trend_stats['spearman_r'] > 0 and trend_stats['spearman_p'] < 0.05)
               else "NO DISTANCE-LAG TREND (residual attribution not corroborated)")
    ax.text(0.02, 0.98, stats_text + "\n" + verdict,
            transform=ax.transAxes, va='top', ha='left',
            fontsize=10, fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='white',
                      edgecolor='black', alpha=0.9))

    ax.set_title('Hypothesis test: does peak lag increase with distance from ridge?',
                 fontweight='bold')
    ax.grid(ls='--', alpha=0.4)
    ax.legend(loc='center right', frameon=True, edgecolor='black', fontsize=9)
    plt.tight_layout()
    render_figure(plt.gcf(), output_path)
    plt.close()
    saved(f"{output_path.name}")


def plot_lag_map(ccf_df, output_path):
    """Spatial map of peak-correlation lag."""
    fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

    sig = ccf_df[ccf_df['peak_significant'] &
                 ccf_df['Easting'].notna() & ccf_df['Northing'].notna()]
    nsig = ccf_df[~ccf_df['peak_significant'] &
                  ccf_df['Easting'].notna() & ccf_df['Northing'].notna()]

    if len(nsig):
        ax.scatter(nsig['Easting'], nsig['Northing'],
                   s=35, color='lightgrey', edgecolor='grey', linewidth=0.4,
                   alpha=0.6, zorder=3, label=f'Not significant (n={len(nsig)})')

    if len(sig):
        sc = ax.scatter(sig['Easting'], sig['Northing'],
                        c=sig['peak_lag'], cmap='viridis',
                        vmin=0, vmax=MAX_LAG,
                        s=80 + 150 * sig['peak_r'].abs(),
                        edgecolor='black', linewidth=0.7, zorder=4,
                        label=f'Significant (n={len(sig)})')
        cbar = plt.colorbar(sc, ax=ax, shrink=0.7, pad=0.02)
        cbar.set_label('Peak lag N* (months)', fontsize=11)

    # Ridge reference point
    ax.scatter(RIDGE_E, RIDGE_N, marker='*', s=500, color='red',
               edgecolor='black', linewidth=1.2, zorder=5,
               label='Ridge reference')

    try:
        add_kml_features(ax, DATA_DIR)
    except Exception as e:
        note(f"KML overlay skipped: {e}")

    ax.set_title("Peak-correlation lag across the network\n"
                 "(after removing generic vadose-zone rainfall response)",
                 fontweight='bold')
    add_en_axes(ax)
    ax.grid(ls='--', alpha=0.4)
    ax.legend(loc='lower right', frameon=True, edgecolor='black', fontsize=9)
    plt.tight_layout()
    render_figure(plt.gcf(), output_path)
    plt.close()
    saved(f"{output_path.name}")


def plot_betas_by_cluster(fits_df, output_path):
    """b10 vs b11 by cluster — diagnostic that the extended model is working."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

    clusters_present = sorted(fits_df['Cluster'].dropna().unique())
    for cid in clusters_present:
        sub = fits_df[fits_df['Cluster'] == cid]
        col = CLUSTER_COLOURS.get(int(cid), '#777777')
        ax1.scatter(sub['beta_10'], sub['beta_11'],
                    color=col, s=60, edgecolor='black', linewidth=0.6,
                    label=f"{CLUSTER_LABELS.get(int(cid), f'C{int(cid)}')} (n={len(sub)})",
                    alpha=0.85)

    ax1.axhline(0, color='grey', lw=0.7, ls='--', alpha=0.6)
    ax1.axvline(0, color='grey', lw=0.7, ls='--', alpha=0.6)
    # Diagonal y = x
    lims = [min(fits_df['beta_10'].min(), fits_df['beta_11'].min()) - 0.1,
            max(fits_df['beta_10'].max(), fits_df['beta_11'].max()) + 0.1]
    ax1.plot(lims, lims, color='grey', lw=0.7, ls=':', alpha=0.7, label='y = x')
    ax1.set_xlabel('beta_10 (response to P(t))')
    ax1.set_ylabel('beta_11 (response to P(t-1))')
    ax1.set_title('Contemporaneous vs lagged rainfall coefficients', fontweight='bold')
    ax1.grid(ls='--', alpha=0.4)
    ax1.legend(loc='best', frameon=True, edgecolor='black', fontsize=9)

    # Bar chart of b11/(b10+b11) ratio by cluster — fraction of response that is lagged
    ratios = []
    _fl = fits_df[fits_df['In_Cluster_Level'].astype(bool)] if 'In_Cluster_Level' in fits_df else fits_df
    for cid in clusters_present:
        sub = _fl[_fl['Cluster'] == cid]   # D-348: the cluster-mean ratio over cluster-level wells
        if (sub['beta_10'] + sub['beta_11']).abs().sum() > 0:
            # Use cluster-mean ratio
            total = sub['beta_10'].mean() + sub['beta_11'].mean()
            ratio = sub['beta_11'].mean() / total if total > 0 else np.nan
            ratios.append((cid, ratio, len(sub)))

    if ratios:
        cids = [r[0] for r in ratios]
        vals = [r[1] for r in ratios]
        ns   = [r[2] for r in ratios]
        colours = [CLUSTER_COLOURS.get(int(c), '#777777') for c in cids]
        labels = [f"{CLUSTER_LABELS.get(int(c), f'C{int(c)}')}\n(n={n})" for c, n in zip(cids, ns)]
        ax2.bar(labels, vals, color=colours, edgecolor='black', linewidth=0.8)
        ax2.axhline(0.5, color='grey', lw=0.8, ls='--', alpha=0.6,
                    label='50/50 split')
        ax2.set_ylabel('Mean b11 / (b10 + b11)')
        ax2.set_title('Fraction of rainfall response that is lagged (by cluster)',
                      fontweight='bold')
        ax2.grid(axis='y', ls='--', alpha=0.4)
        ax2.legend(loc='best', fontsize=9)

    plt.tight_layout()
    render_figure(plt.gcf(), output_path)
    plt.close()
    saved(f"{output_path.name}")


# ==========================================
# HYPOTHESIS TEST SUMMARY
# ==========================================

def write_test_summary(ccf_df, fits_df, trend_stats, output_path, rpt=None, collinearity_corrs=None):
    """Plain-text summary of the hypothesis test."""
    from scipy import stats as scipy_stats  # T-91: local import, mirrors main()'s own use
    sig = ccf_df[ccf_df['peak_significant']]

    lines = []
    lines.append("=" * 78)
    lines.append("  RIDGE-RECHARGE LAG HYPOTHESIS TEST — SUMMARY")
    lines.append("=" * 78)
    lines.append("")
    lines.append(f"  Ridge reference point: E = {RIDGE_E:.0f}, N = {RIDGE_N:.0f} (OSGB36)")
    lines.append("  Analysis model: Delta_h = alpha + b10*P(t) + b11*P(t-1)"
                 " - b2*PET(t) - b3*h_disp_prev(t)")
    lines.append(f"  Displacement formulation: h_disp = {DRAINAGE_DATUM} + h_depth")
    lines.append(f"  Wells analysed: {len(fits_df)} with n >= {MIN_MONTHS} months")
    lines.append(f"  Excluded: {sorted(EXCLUDED_WELLS_NORM)}")
    lines.append("")
    lines.append("-" * 78)
    lines.append("  HYPOTHESIS")
    lines.append("-" * 78)
    lines.append("  H1: If the water-balance residual reflects genuine lateral recharge from")
    lines.append("      the northern rock ridge, then the peak-correlation lag N* between")
    lines.append("      extended-model residuals and rainfall should increase with distance")
    lines.append("      from the ridge (longer travel time = longer lag).")
    lines.append("")
    lines.append("  H0: If the residual is model error rather than ridge recharge, no such")
    lines.append("      distance-lag relationship will exist.")
    lines.append("")
    lines.append("-" * 78)
    lines.append("  RESULT")
    lines.append("-" * 78)
    lines.append("  Spearman rank correlation of peak lag vs ridge distance:")
    lines.append(f"     rho = {trend_stats['spearman_r']:+.4f}")
    lines.append(f"     p   = {trend_stats['spearman_p']:.4f}")
    lines.append(f"     n   = {trend_stats['n']} wells with significant peak")
    lines.append("")
    lines.append(f"  Mean peak lag (all sig wells):      {sig['peak_lag'].mean():.2f} months")
    lines.append(f"  Median peak lag (all sig wells):    {sig['peak_lag'].median():.1f} months")
    lines.append(f"  Peak lag standard deviation:        {sig['peak_lag'].std():.2f} months")
    lines.append("")
    lines.append("  By cluster (significant wells only):")
    if len(sig):
        for cid in sorted(sig['Cluster'].dropna().unique()):
            sub = sig[sig['Cluster'] == cid]
            label = CLUSTER_LABELS.get(int(cid), f'C{int(cid)}')
            lines.append(f"     {label:15s} n={len(sub):2d}  mean lag = {sub['peak_lag'].mean():.2f}  "
                         f"mean |r| = {sub['peak_r'].abs().mean():.3f}")
    lines.append("")
    lines.append("-" * 78)
    lines.append("  INTERPRETATION")
    lines.append("-" * 78)
    if trend_stats['spearman_r'] > 0 and trend_stats['spearman_p'] < 0.05:
        lines.append("  H1 SUPPORTED: peak lag increases significantly with ridge distance.")
        lines.append("  The residual behaves as ridge-derived lateral recharge would behave")
        lines.append("  on first-principles hydrogeology. Ridge-recharge attribution corroborated.")
    elif trend_stats['spearman_p'] < 0.05 and trend_stats['spearman_r'] < 0:
        lines.append("  UNEXPECTED RESULT: peak lag DECREASES with ridge distance. This is")
        lines.append("  inconsistent with the physical ridge-transport hypothesis and requires")
        lines.append("  further investigation before any interpretation is offered.")
    else:
        lines.append("  H0 NOT REJECTED: no significant distance-lag relationship detected.")
        lines.append("  The water-balance residual cannot be attributed to ridge-derived recharge")
        lines.append("  on lag-structure evidence. Either (a) the residual is largely model error")
        lines.append("  and should be reported as such, or (b) ridge recharge is delivered via a")
        lines.append("  mechanism that does not produce a month-scale distance-dependent lag")
        lines.append("  (e.g. a near-steady baseflow that is effectively smoothed in time by the")
        lines.append("  time it reaches the dune field).")
        lines.append("")
        lines.append("  Path (b) is not ruled out by a null result here; but it also cannot be")
        lines.append("  claimed from these data alone, because a steady baseflow is")
        lines.append("  observationally indistinguishable from a constant alpha, which is already")
        lines.append("  what Model B absorbs.")
    lines.append("")
    lines.append("=" * 78)

    output_path.write_text("\n".join(lines))
    saved(f"{output_path.name}")
    # Also echo to stdout
    print("\n" + "\n".join(lines))

    if rpt is not None:
        # T-91 report-number emits — computed from the same DataFrames the
        # summary text above already used, not re-read from CSV.
        rpt.add("ridge_lag_test_n_wells_analysed", len(fits_df), unit="wells",
                note="Wells fitted by the Script 23 extended lag model "
                     "(n >= MIN_MONTHS months, ridge_distance_m <= "
                     "MAX_RIDGE_DISTANCE_M); Scripts 23 and 24 share this "
                     "candidate population.")

        rpt.add("ridge_lag_spearman_rho_peak_lag_vs_distance",
                trend_stats['spearman_r'], unit="",
                era=f"n={trend_stats['n']} significant-peak wells",
                note="Spearman rank correlation of peak cross-correlation lag "
                     "vs ridge distance, over wells with a Bartlett-significant "
                     "peak (see 23_05_hypothesis_test_summary.txt RESULT).")
        rpt.add("ridge_lag_spearman_p_peak_lag_vs_distance",
                trend_stats['spearman_p'], unit="",
                era=f"n={trend_stats['n']} significant-peak wells",
                note="p-value for the Spearman rho above.")
        # T-96: the n of the two rows above as a value of its own (report10 §5.2.1
        # quotes "n = 49"); until now it sat only in their Era cell.
        rpt.add("ridge_lag_n_significant_peak_wells", int(trend_stats['n']), unit="wells",
                note="wells with a Bartlett-significant peak cross-correlation lag, the "
                     "population of the Spearman test above")

        # 1.9.0 (changelog 2026-12-19g): the peak-lag distribution and the per-cluster means over
        # every significant-peak well with a cluster (SM S5.4 quotes them; until now typed there)
        _lags = sig['peak_lag'].astype(float)
        rpt.add("ridge_lag_peak_lag_mean", float(_lags.mean()), unit="months",
                note="Mean peak cross-correlation lag over the significant-peak wells.")
        rpt.add("ridge_lag_peak_lag_median", float(_lags.median()), unit="months",
                note="Median peak lag over the significant-peak wells.")
        rpt.add("ridge_lag_peak_lag_sd", float(_lags.std()), unit="months",
                note="Sample standard deviation of the peak lag over the significant-peak wells.")
        for _lag, _n in _lags.value_counts().sort_index().items():
            rpt.add("ridge_lag_n_wells_at_peak_lag", int(_n), unit="wells", well=f"lag {int(_lag)}",
                    note="Significant-peak wells whose peak cross-correlation falls at this lag (months).")
        _sig_c = sig[sig['Cluster'].notna()]
        rpt.add("ridge_lag_n_significant_with_cluster", int(len(_sig_c)), unit="wells",
                note="Significant-peak wells carrying a cluster assignment (any membership level).")
        for cid, grp in _sig_c.groupby('Cluster'):
            label = CLUSTER_LABELS.get(int(cid), f'C{int(cid)}')
            rpt.add("ridge_lag_cluster_n_significant", int(len(grp)), unit="wells", well=label,
                    note="Significant-peak wells assigned to the cluster (any membership level).")
            rpt.add("ridge_lag_cluster_mean_peak_lag", float(grp['peak_lag'].mean()), unit="months",
                    well=label, note="Mean peak lag over the cluster's significant-peak wells "
                                     "(any membership level).")
            rpt.add("ridge_lag_cluster_mean_abs_peak_r", float(grp['peak_r'].abs().mean()), unit="",
                    well=label, note="Mean |peak r| over the cluster's significant-peak wells "
                                     "(any membership level).")

        # D-348: the cluster test and cluster means below use cluster-level wells only
        _sig_l = sig[sig['In_Cluster_Level'].astype(bool)] if 'In_Cluster_Level' in sig else sig
        _fits_l = (fits_df[fits_df['In_Cluster_Level'].astype(bool)]
                   if 'In_Cluster_Level' in fits_df else fits_df)
        c4 = _sig_l[_sig_l['Cluster'] == 4]['peak_lag']
        c23 = _sig_l[_sig_l['Cluster'].isin([2, 3])]['peak_lag']   # C2 + C3o (group 3, D-348)
        if len(c4) > 0 and len(c23) > 0:
            u_stat, u_p = scipy_stats.mannwhitneyu(c4, c23, alternative='two-sided')
            rpt.add("ridge_lag_mannwhitney_U_C4_vs_C2C3",
                    float(u_stat), unit="",
                    well="C4 vs C2+C3",
                    era=f"n_C4={len(c4)}, n_C2+C3={len(c23)} significant-peak wells",
                    note="Mann-Whitney U comparing peak lag at C4 (ridge-adjacent) "
                         "against pooled C2+C3 (dune-body) significant-peak wells.")
            rpt.add("ridge_lag_mannwhitney_p_C4_vs_C2C3",
                    float(u_p), unit="",
                    well="C4 vs C2+C3",
                    era=f"n_C4={len(c4)}, n_C2+C3={len(c23)} significant-peak wells",
                    note="p-value for the Mann-Whitney U above (two-sided).")
            rpt.add("ridge_lag_mean_peak_lag_C4", float(c4.mean()), unit="months",
                    well="C4",
                    note="Mean peak-correlation lag, C4 significant-peak wells.")
            rpt.add("ridge_lag_mean_peak_lag_C2C3", float(c23.mean()), unit="months",
                    well="C2+C3",
                    note="Mean peak-correlation lag, pooled C2+C3 significant-peak wells.")

        frac = _fits_l['beta_11'] / (_fits_l['beta_10'] + _fits_l['beta_11'])
        for cid in sorted(_fits_l['Cluster'].dropna().unique()):
            cluster_frac = frac[_fits_l['Cluster'] == cid]
            label = CLUSTER_LABELS.get(int(cid), f'C{int(cid)}')
            rpt.add("ridge_lag_median_b11_lagged_fraction", float(cluster_frac.median()),
                    unit="", well=label,
                    note="Cluster-median of b11/(b10+b11), the lagged-rainfall "
                         "fraction of the Script 23 extended-model recharge "
                         "response, over the fitted cluster-level wells of the cluster "
                         "(D-348; not restricted to significant-peak wells).")

        c4_mean_b11 = _fits_l[_fits_l['Cluster'] == 4]['beta_11'].mean()
        c5_mean_b11 = _fits_l[_fits_l['Cluster'] == 5]['beta_11'].mean()   # D-348: key C5 = C3f
        rpt.add("ridge_lag_mean_b11_C4", float(c4_mean_b11), unit="",
                well="C4",
                note="Cluster-mean b11 (P(t-1) coefficient), the fitted cluster-level C4 wells.")
        rpt.add("ridge_lag_mean_b11_C5", float(c5_mean_b11), unit="",
                well="C5",
                note="Cluster-mean b11 (P(t-1) coefficient), the fitted cluster-level C3f wells "
                     "(group 5, key C5; D-348).")

        if collinearity_corrs:
            corrs = pd.Series(collinearity_corrs).dropna()
            rpt.add("ridge_lag_corr_P_lag1_vs_h_disp_prev_mean", float(corrs.mean()), unit="",
                    note="Network mean of the per-well Pearson correlation between "
                         "P(t-1) and the drainage regressor h_disp_prev, both as "
                         "fitted in the Script 23 extended model design matrix; "
                         "quantifies the b11/b3 collinearity.")
            rpt.add("ridge_lag_corr_P_lag1_vs_h_disp_prev_min", float(corrs.min()), unit="",
                    note="Minimum across the network of the same per-well correlation.")
            rpt.add("ridge_lag_corr_P_lag1_vs_h_disp_prev_max", float(corrs.max()), unit="",
                    note="Maximum across the network of the same per-well correlation.")


# ==========================================
# MAIN
# ==========================================

def main():
    banner("23", "Ridge Recharge Lag Test", version=__version__)
    from scipy import stats as scipy_stats
    make_all_dirs()
    print("Starting 23: Ridge-recharge lag hypothesis test...")

    wells      = pd.read_csv(INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    climate    = pd.read_csv(INT_CLIMATE,    index_col=0, parse_dates=True)
    locations  = pd.read_csv(INT_LOCATIONS)
    cluster_df = pd.read_csv(INT_CLUSTER_STATS)

    cluster_df['_norm'] = cluster_df['Match_ID'].apply(normalize_well_name)
    cluster_lookup = dict(zip(cluster_df['_norm'], cluster_df['Cluster']))
    # D-348: the wells cluster-level summaries use (In_Cluster_Level; boundary and set-aside wells out)
    from utils.cluster_series import in_cluster_level
    lvl_set = set(cluster_df.loc[in_cluster_level(cluster_df), '_norm'])

    locations['_norm'] = locations['Name'].apply(normalize_well_name)
    coords_lookup = {r['_norm']: (r['E'], r['N']) for _, r in locations.iterrows()}

    # Pre-whiten rainfall once
    P = pd.to_numeric(climate['P_m'], errors='coerce')
    phi_P = ar1_phi(P)
    P_pw = prewhiten(P, phi_P)
    step(f"Rainfall AR(1) phi = {phi_P:+.3f}; pre-whitened series built.")

    # Fit extended model and compute CCFs
    candidate_wells = [c for c in wells.columns
                       if normalize_well_name(c) not in EXCLUDED_WELLS_NORM]
    print(f" -> Candidate wells: {len(candidate_wells)} "
          f"(excluded: {sorted(EXCLUDED_WELLS_NORM)})")

    fit_rows = []
    ccf_rows = []
    residuals_dict = {}
    collinearity_corrs = []  # T-91: per-well corr(P_lag1, h_disp_prev)

    for well_col in candidate_wells:
        norm = normalize_well_name(well_col)
        coords = coords_lookup.get(norm, (np.nan, np.nan))

        # Drop nonsense coords
        if pd.isna(coords[0]):
            continue
        d_ridge = ridge_distance(coords[0], coords[1])
        if d_ridge > MAX_RIDGE_DISTANCE_M:
            continue

        result = fit_extended_model(wells[well_col], climate)
        if result is None:
            continue

        residuals_dict[norm] = result['resid']
        collinearity_corrs.append(result['corr_p_lag1_h_disp_prev'])

        fit_rows.append({
            'Well':            well_col,
            'Well_Normalized': norm,
            'Cluster':         cluster_lookup.get(norm, np.nan),
            'In_Cluster_Level': norm in lvl_set,                # D-348
            'Easting':         coords[0],
            'Northing':        coords[1],
            'ridge_distance_m': d_ridge,
            'n':               result['n'],
            'alpha':           result['alpha'],
            'beta_10':         result['beta_10'],
            'beta_11':         result['beta_11'],
            'beta_2':          result['beta_2'],
            'beta_3':          result['beta_3'],
            'R2':              result['R2'],
            'pvalue_b11':      result['pvalue_b11'],
        })

        # Pre-whitened residual
        phi_resid = ar1_phi(result['resid'])
        resid_pw = prewhiten(result['resid'], phi_P)
        # If residual itself is strongly autocorrelated, apply additional pre-whitening
        if abs(phi_resid) >= 0.2:
            r_cal = _calendar(result['resid'])
            resid_pw = prewhiten(r_cal - phi_resid * r_cal.shift(1), phi_P)

        ccf = compute_ccf(resid_pw, P_pw)
        # Peak lag and significance
        r_vals = np.array([ccf[f'r_lag{lag:02d}'] for lag in range(MAX_LAG + 1)])
        # Bartlett CI using the smallest n across the computed lags
        n_eff = min(ccf[f'n_lag{lag:02d}'] for lag in range(MAX_LAG + 1))
        # The max(..., 30) floor is inactive in this pipeline: MIN_MONTHS =
        # RESIDUAL_DIAG_MIN_MONTHS = 140 is enforced upstream (see the length
        # guards on the well loop), so n_eff cannot approach 30. It is kept
        # rather than removed so the Bartlett threshold stays safe if this
        # block is ever reused behind a looser length filter.
        sig_threshold = 1.96 / np.sqrt(max(n_eff, 30))

        peak_lag = int(np.nanargmax(np.abs(r_vals)))
        peak_r   = float(r_vals[peak_lag])
        peak_sig = abs(peak_r) >= sig_threshold

        ccf_rows.append({
            'Well_Normalized':   norm,
            'Cluster':           cluster_lookup.get(norm, np.nan),
            'In_Cluster_Level':  norm in lvl_set,               # D-348
            'Easting':           coords[0],
            'Northing':          coords[1],
            'ridge_distance_m':  d_ridge,
            'phi_resid':         phi_resid,
            'peak_lag':          peak_lag,
            'peak_r':            peak_r,
            'peak_significant':  peak_sig,
            'sig_threshold':     sig_threshold,
            **{f'r_lag{lag:02d}': ccf[f'r_lag{lag:02d}'] for lag in range(MAX_LAG + 1)},
        })

    fits_df = pd.DataFrame(fit_rows)
    ccf_df  = pd.DataFrame(ccf_rows)
    step(f"Extended-model fit + CCF for {len(fits_df)} wells.")

    # Save intermediates
    residuals_wide = pd.DataFrame(residuals_dict).sort_index()
    residuals_wide.to_csv(INT_23_RESIDUALS_WIDE)
    saved(f"{INT_23_RESIDUALS_WIDE.name}")

    merged = fits_df.merge(ccf_df[['Well_Normalized', 'phi_resid', 'peak_lag',
                                   'peak_r', 'peak_significant', 'sig_threshold']],
                           on='Well_Normalized', how='left')
    merged.to_csv(INT_23_FITS_TABLE, index=False)
    saved(f"{INT_23_FITS_TABLE.name}")

    # ------ Hypothesis test: Spearman rho of peak lag vs ridge distance ------
    sig = ccf_df[ccf_df['peak_significant']]
    if len(sig) >= 5:
        rho, p = scipy_stats.spearmanr(sig['ridge_distance_m'], sig['peak_lag'])
        trend_stats = {'spearman_r': float(rho), 'spearman_p': float(p), 'n': int(len(sig))}
    else:
        trend_stats = {'spearman_r': np.nan, 'spearman_p': np.nan, 'n': int(len(sig))}

    # Mean threshold for the headline plot
    mean_sig_threshold = float(ccf_df['sig_threshold'].mean())

    # Plots
    plot_ccf_headline(ccf_df, OUT_23_CCF_HEADLINE, mean_sig_threshold)
    plot_lag_vs_distance(ccf_df, OUT_23_LAG_VS_DISTANCE, mean_sig_threshold, trend_stats)
    plot_lag_map(ccf_df, OUT_23_LAG_MAP)
    plot_betas_by_cluster(fits_df, OUT_23_BETAS_BY_CLUSTER)

    # Summary
    rpt = ReportNumbers()
    write_test_summary(ccf_df, fits_df, trend_stats, OUT_23_TEST_SUMMARY,
                       rpt=rpt, collinearity_corrs=collinearity_corrs)
    n_saved = rpt.save(OUT_23_REPORT_NUMBERS)
    saved(f"{OUT_23_REPORT_NUMBERS.name} ({n_saved} rows)")

    print("\n23 complete.")


if __name__ == "__main__":
    main()
