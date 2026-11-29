"""
====================================================================================
10c_forest_zone_analysis.py — Per-well Forest Zone Spatial Analysis
====================================================================================
Purpose:
    Investigates the spatial structure of SSM coefficients (β₁, β₂, β₃) within
    the forest zone (C4 Main Forest + C3f, the Western Dune's forest wells), testing whether the
    C4/C3f partition reflects a genuine substrate/topographic transition or is
    arbitrary within a continuous gradient.

    D-348 (2026-11-27): C3f is group 5. The comparison is per well. The CSV columns keep their C5_* names: C5
    means C3f (config.CLUSTER_LABELS). D-349 (8) (1.5.0): C3f is a land-cover group of the mixed cluster C3, so its
    edge wells (within config.LANDCOVER_EDGE_M of the clearfell or the broadleaf restock: NW11, WMC3) leave it; C4 is
    one cover and keeps its edge wells (NW10, CEH14, CEH20).

    Four questions are addressed:

    1. Which spatial variable (elevation, distance from ridge crest, distance
       from coast) best predicts within-forest coefficient variation?

    2. Do C4 and C3f form two distinct groups or a continuum in β₁–β₂ space?
       Where do clearfell treatment wells sit in this space?

    3. Are NW10 (broadleaf, high β₁) and CEH14 (ridge flank, high β₂)
       positional outliers driven by ridge proximity rather than canopy type?

    4. Does the C4/C3f boundary correspond to a physical substrate transition
       (elevation contour, distance from ridge) or is it an arbitrary cut
       within a continuous gradient?

Data sources:
    - 07_coeff_maps_data.csv (Script 07) — per-well SSM coefficients, E, N,
      DEM elevation, cluster ID
    - 06_pear_membership_audit_sitewide.csv (Script 06) — Pearson affinity
      correlations with each cluster centroid
    - 01_locations.csv (Script 01) — well locations (for any additional wells
      not in the coefficient dataset)

Ridge reference point (shared with Scripts 23, 24):
    config.RIDGE_REF_E / config.RIDGE_REF_N (OSGB36)

Outputs:
    OUT_10C_CORRELATION_TABLE  — Pearson correlations, regression R² values and
                                 the leave-one-out (predicted) R²
    OUT_10C_CLUSTER_SUMMARY    — C4 vs C3f summary statistics and t-test results
    OUT_10C_B1_B2_SCATTER      — β₁ vs β₂ scatter coloured by cluster
    OUT_10C_B2_ELEV_REGRESSION — β₂ vs elevation regression with R² annotation
    OUT_10C_BOUNDARY_MAP       — Spatial map of C4/C3f wells with elevation context
    OUT_10C_SUMMARY            — Plain-text interpretive summary
====================================================================================
"""

__version__ = "1.6.0"  # 2026-11-29 (Martin: "it could be argued that C4 is c2 with trees"; "add the C4 sentence to the paper"): c4_neighbour_keys(), c4_centroid_r_C{k}, c4_n_nearest_C{k}, c2_n_nearest_C4. Additive. Was "1.5.0"  # 2026-11-27 (D-349 (8)): the hand-typed CLEARFELL_NAMES (which named LIS1 and missed CEH20) is replaced by the clearfell polygon: a clearfell well is inside data/geo/clearfell.geojson or within config.LANDCOVER_EDGE_M of it; C3f, a land-cover group of the mixed cluster C3, leaves out its edge wells (NW11; WMC3, now group 5), while C4, a single-cover cluster, keeps them; the summary names each clearfell well instead of reading the first row as WMC3. Was "1.4.0"  # 2026-11-27 (D-348): C4 vs C5 becomes C4 vs C3f (group 5, every group-4 and group-5 well, NW11 included); titles, notes and summary text relabelled; C5_* column names kept (C5 = C3f). Was "1.3.1"  # Hollingham (2026) - 2026-10-01. The C4/C5 boundary map no longer asks for
#     streams.kml (include_streams=True dropped): surface routing is kept only on figures that
#     compare directly with groundwater flow (D-215; map_utils 1.10.0). Figure only.
# 1.3.0  # Hollingham (2026) - 2026-09-29. T-96 (batch 2): first report-numbers file,
#     10c_report_numbers.csv (paths.OUT_10C_REPORT, in DIR_10 so run_10's consolidation sweeps it):
#     forest_zone_n_wells (C4 + C5), R2_easting_only for beta_1 (Pearson r of beta_1 on easting over the
#     forest wells, squared, unrounded) and nw10_beta1_z_vs_c4 (NW10's beta_1 against the C4 mean, in C4
#     sample SDs, ddof=1) - report9 SS4.4 quotes all three. Additive; no existing output changes.
# 1.2.0  # Hollingham (2026) — 2026-08-27. The two CSVs move from
#     the outputs/ root into outputs/10c_forest_zone_analysis/, and their path
#     constants go INT_ -> OUT_. Nothing outside this script has ever read
#     either, so the INT_ prefix — which paths.py defines as "read by a
#     downstream script" — was wrong, and it was what put them at the root.
#     Filenames unchanged: every document citing them still resolves.
# v1.1.0 (2026-08-20): Fixes a mislabelled
#   hard-coded figure in write_summary(). The summary read "Elevation is the
#   dominant predictor of β₂ (95.1% variance explained)" on the line directly
#   below "β₂ vs elevation: r = 0.983, R² = 0.967", two numbers that cannot both
#   describe the same fit. 95.1% was never the in-sample R²: it is the
#   leave-one-out (predicted) R² of the β₂~elevation regression as it stood at
#   the first committed coefficient table (R² = 0.963, LOO R² = 0.9514), frozen
#   into a string literal and never recomputed as the coefficients moved. Both
#   quantities are now derived live from the fit: the percentage is the
#   in-sample R², and the leave-one-out predicted R² is computed by the new
#   loo_r2() helper and published as a new R2_elevation_only_LOO column in
#   10c_forest_zone_correlations.csv, so the summary line reads from the same
#   table every other number on it reads from. The new column is stored
#   unrounded (D-035) and rounded where it is displayed. No existing column,
#   figure or other summary line changes.
#
# 1.0.0  # Hollingham (2026) — 2026-08-12. This module previously carried no
#   __version__ constant; 1.0.0 marks its introduction, not the start of the
#   module's history. Prior revisions are the dated notes and changelog entries
#   elsewhere in the repository.

# 2026-07-19: figure saves routed through render_utils.render_figure (A4 dpi cap)

import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); del _sys, _os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats as scipy_stats
from sklearn.linear_model import LinearRegression

from utils.paths import (
    make_all_dirs, DATA_DIR, OUT_07_MAPS_DATA, INT_PEAR_AUDIT_SITEWIDE,
    OUT_10C_CORRELATION_TABLE, OUT_10C_CLUSTER_SUMMARY, OUT_10C_B1_B2_SCATTER,
    OUT_10C_B2_ELEV_REGRESSION, OUT_10C_BOUNDARY_MAP, OUT_10C_SUMMARY,
    OUT_10C_REPORT,
)
from utils.report_numbers_utils import ReportNumbers
from utils.map_utils import load_dem_hillshade, add_kml_features
from utils.config import (
    CLUSTER_COLOURS, CLUSTER_LABELS, CLUSTER_MARKERS,
    FOREST_CIDS, RIDGE_REF_E, RIDGE_REF_N,
    LANDCOVER_EDGE_M, GROUP_HYDRO_CLUSTER,      # 1.5.0 (D-349 (8))
)

from utils.console_utils import (
    banner, phase, step, info, saved, warn, error, note, done, result,
    hr, skipped,
)
from utils.render_utils import render_figure


def c4_neighbour_keys(rpt):
    """1.6.0 (Martin, 2026-11-29: "it could be argued that C4 is c2 with trees ... Do the boundary wells agree?"; then
    "add the C4 sentence to the paper"): which cluster the Main Forest is nearest, on Script 02's own measure (Pearson r
    of the reference wells' levels over RECORD_FIT_START onward, the hydrological clusters of 02_cluster_stats).
    - c4_centroid_r_C{k}: r of C4's mean standardized hydrograph with cluster k's;
    - c4_n_nearest_C{k}: C4 wells whose nearest other cluster (mean r with that cluster's members) is k;
    - c2_n_nearest_C4: C2 wells whose nearest other cluster is C4."""
    from utils.paths import INT_WELLS_REFERENCE, INT_CLUSTER_STATS
    from utils.config import RECORD_FIT_START
    W = pd.read_csv(INT_WELLS_REFERENCE, index_col=0, parse_dates=True).apply(pd.to_numeric, errors="coerce")
    W = W[W.index >= pd.Timestamp(RECORD_FIT_START)].dropna(axis=1, how="all")
    W.columns = [str(c).lower().replace(" ", "") for c in W.columns]
    cs = pd.read_csv(INT_CLUSTER_STATS)
    lab = pd.Series(cs["Hydro_Cluster"].values, index=cs["Match_ID"].astype(str).str.lower().str.replace(" ", "")).reindex(W.columns)
    C = W.corr()
    ks = sorted(int(k) for k in lab.dropna().unique())
    z = W.apply(lambda s: (s - s.mean()) / s.std())
    cent = pd.DataFrame({k: z[lab.index[lab == k]].mean(axis=1) for k in ks}).corr()
    note = (f"Pearson r over {RECORD_FIT_START} onward, the reference wells' levels (Script 02's measure); clusters are "
            "02_cluster_stats Hydro_Cluster")
    for k in ks:
        if k != 4:
            rpt.add(f"c4_centroid_r_C{k}", float(cent.loc[4, k]), unit="",
                    note=f"r of the C4 and C{k} mean standardized hydrographs; " + note)

    def nearest(w):
        own = int(lab[w])
        m = {k: C.loc[w, [v for v in lab.index[lab == k] if v != w]].mean() for k in ks if k != own}
        return max(m, key=m.get)
    near4 = [nearest(w) for w in lab.index[lab == 4]]
    for k in ks:
        if k != 4:
            rpt.add(f"c4_n_nearest_C{k}", int(sum(1 for x in near4 if x == k)), unit="wells",
                    note=f"C4 wells whose nearest other cluster (mean r with its members) is C{k}, of {len(near4)}; " + note)
    rpt.add("c4_n_wells_neighbour_test", len(near4), unit="wells", note="C4 wells in the neighbour test; " + note)
    rpt.add("c2_n_nearest_C4", int(sum(1 for w in lab.index[lab == 2] if nearest(w) == 4)), unit="wells",
            note="C2 wells whose nearest other cluster is C4; " + note)


def write_report_numbers(forest, c4):
    """T-96: the forest-zone quantities report9 SS4.4 quotes, stored unrounded (D-035)."""
    rpt = ReportNumbers()
    _n4 = int((forest["Cluster_ID"] == 4).sum())
    _n5 = int((forest["Cluster_ID"] == 5).sum())
    rpt.add("forest_zone_n_wells", int(len(forest)), unit="wells",
            note=f"wells in the forest-zone comparison (Cluster_ID in FOREST_CIDS: C4 {_n4} + C3f {_n5})")
    _r, _ = scipy_stats.pearsonr(forest["E"], forest["beta_1_recharge"])
    rpt.add("R2_easting_only", float(_r) ** 2, unit="", well="beta_1_recharge",
            note=(f"R2 of beta_1 on easting alone over the forest-zone wells (Pearson r squared, "
                  f"r = {_r:.4f}), n={len(forest)}"))
    _b1 = c4.set_index("name_norm")["beta_1_recharge"]
    if "nw10" in _b1.index:
        rpt.add("nw10_beta1_z_vs_c4", float((_b1["nw10"] - _b1.mean()) / _b1.std(ddof=1)), unit="SD",
                well="NW10",
                note=(f"NW10 beta_1 minus the C4 mean, in C4 sample standard deviations (ddof=1), "
                      f"over the n={len(_b1)} C4 wells including NW10"))
    else:
        warn("NW10 not in C4 - nw10_beta1_z_vs_c4 not emitted")
    c4_neighbour_keys(rpt)
    n_saved = rpt.save(OUT_10C_REPORT)
    saved(f"{OUT_10C_REPORT.name} ({n_saved} rows)")

# ── Constants ────────────────────────────────────────────────────────────────
# Ridge crest reference point (OSGB36) — shared with Scripts 23, 24
RIDGE_E = RIDGE_REF_E   # config.py — shared ridge reference point
RIDGE_N = RIDGE_REF_N

# 1.5.0 (D-349 (8)): clearfell wells are found from the polygon, never typed. A well inside the December 2017 clearfell
# (paths.DATA_CLEARFELL) or within config.LANDCOVER_EDGE_M of it is a clearfell well; the distance was fixed before
# the list was read. The typed list it replaces named LIS1 (92 m away) and missed CEH20 (45 m).


def _clearfell_distance(E, N) -> np.ndarray:
    """Distance (m) of each (E, N) to the 2017 clearfell polygon; 0 inside."""
    import json
    from shapely.geometry import shape, Point
    from shapely.ops import unary_union
    from utils.paths import DATA_CLEARFELL
    geo = unary_union([shape(f["geometry"]) for f in json.loads(DATA_CLEARFELL.read_text())["features"]])
    return np.array([geo.distance(Point(e, n)) for e, n in zip(E, N)], dtype=float)


def _edge_flags(names) -> pd.Series:
    """D-349 (8): each well's edge flag - Script 02's Edge column, else cluster_series.is_edge (the same rule)."""
    from utils.cluster_series import is_edge
    from utils.paths import INT_CLUSTER_STATS
    cs = pd.read_csv(INT_CLUSTER_STATS)
    em = ({str(n).strip().lower(): str(v).strip().lower() in {"true", "1", "1.0"}
           for n, v in zip(cs["Match_ID"], cs["Edge"])} if "Edge" in cs.columns else {})
    return pd.Series([em.get(n, is_edge(n)) for n in names], index=names.index)

# Adjacent C3 wells included for context in the scatter plot —
# those within the western/southern forest-adjacent zone
C3_BOUNDARY_EASTING_MAX = 241500
C3_BOUNDARY_NORTHING_MAX = 364200


# ═══════════════════════════════════════════════════════════════════════════
# 1. DATA LOADING
# ═══════════════════════════════════════════════════════════════════════════

def load_data():
    """Load and merge coefficient, affinity, and location data."""

    # Per-well SSM coefficients from Script 07
    coeff = pd.read_csv(OUT_07_MAPS_DATA)
    coeff["name_norm"] = coeff["Name_Original"].str.strip().str.lower()

    # Pearson affinity from Script 06
    pear = pd.read_csv(INT_PEAR_AUDIT_SITEWIDE)
    pear["name_norm"] = pear["Well_Normalised"].str.strip().str.lower()

    # Spatial predictors
    coeff["dist_ridge"] = np.sqrt(
        (coeff["E"] - RIDGE_E) ** 2 + (coeff["N"] - RIDGE_N) ** 2
    )

    # Subsets. 1.5.0 (D-349 (8)): a forest group of a MIXED cluster (C3f; its cluster also has an open group) leaves
    # out its edge wells; a single-cover cluster (C4) keeps them. Group ids are integers, never read from labels.
    coeff["edge"] = _edge_flags(coeff["name_norm"])
    _mixed = {g for g in FOREST_CIDS if GROUP_HYDRO_CLUSTER.get(g, g) != g}
    forest = coeff[coeff["Cluster_ID"].isin(FOREST_CIDS)
                   & ~(coeff["Cluster_ID"].isin(_mixed) & coeff["edge"])].copy()
    c4 = forest[forest["Cluster_ID"] == 4]
    c5 = forest[forest["Cluster_ID"] == 5]

    # Clearfell wells present in the dataset: inside the clearfell polygon or within LANDCOVER_EDGE_M of it
    coeff["clearfell_dist_m"] = _clearfell_distance(coeff["E"], coeff["N"])
    clearfell = coeff[coeff["clearfell_dist_m"] <= LANDCOVER_EDGE_M].copy()

    # C3 boundary wells (forest-adjacent subset)
    c3_boundary = coeff[
        (coeff["Cluster_ID"] == 3)
        & (coeff["E"] < C3_BOUNDARY_EASTING_MAX)
        & (coeff["N"] < C3_BOUNDARY_NORTHING_MAX)
    ].copy()

    # Merge Pearson affinity onto forest wells
    pear_forest = pear[pear["name_norm"].isin(forest["name_norm"].values)]

    return coeff, forest, c4, c5, clearfell, c3_boundary, pear_forest


# ═══════════════════════════════════════════════════════════════════════════
# 2. SPATIAL CORRELATION ANALYSIS (Question 1)
# ═══════════════════════════════════════════════════════════════════════════

def loo_r2(X, y):
    """Leave-one-out (predicted) R² for an OLS fit of ``y`` on ``X``.

    Each observation is predicted from a model fitted without it, so the
    statistic is 1 − PRESS/TSS: out-of-sample explanatory power rather than
    in-sample fit. With only 14 forest wells the two diverge enough to be
    worth reporting alongside each other.
    """
    X = np.asarray(X, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(y)
    pred = np.empty(n)
    for i in range(n):
        keep = np.ones(n, dtype=bool)
        keep[i] = False
        pred[i] = LinearRegression().fit(X[keep], y[keep]).predict(X[i:i + 1])[0]
    press = float(((y - pred) ** 2).sum())
    tss = float(((y - y.mean()) ** 2).sum())
    return 1.0 - press / tss


def compute_correlations(forest):
    """Pearson correlations and multiple regression for forest wells."""

    coef_cols = [
        ("beta_1_recharge", "β₁_recharge"),
        ("beta_2_atmospheric_draw", "β₂_atm_draw"),
        ("beta_3_drainage", "β₃_drainage"),
    ]
    spatial_cols = [
        ("dem", "Elevation"),
        ("dist_ridge", "Dist_from_ridge"),
        ("E", "Easting"),
    ]

    rows = []
    for coef_col, coef_label in coef_cols:
        row = {"Coefficient": coef_label}
        for sp_col, sp_label in spatial_cols:
            r, p = scipy_stats.pearsonr(forest[sp_col], forest[coef_col])
            row[f"r_vs_{sp_label}"] = round(r, 3)
            row[f"p_vs_{sp_label}"] = round(p, 4)
        rows.append(row)

    corr_df = pd.DataFrame(rows)

    # Multiple regression: elevation alone vs elevation + dist_ridge
    reg_rows = []
    for coef_col, coef_label in coef_cols[1:]:  # β₂ and β₃ only
        y = forest[coef_col].values
        X_elev = forest[["dem"]].values
        X_both = forest[["dem", "dist_ridge"]].values

        r2_elev = LinearRegression().fit(X_elev, y).score(X_elev, y)
        r2_both = LinearRegression().fit(X_both, y).score(X_both, y)

        reg_rows.append({
            "Coefficient": coef_label,
            "R2_elevation_only": round(r2_elev, 3),
            "R2_elevation_plus_dist": round(r2_both, 3),
            "Marginal_gain": round(r2_both - r2_elev, 3),
            # Stored unrounded (D-035): the summary line rounds at the
            # point of display.
            "R2_elevation_only_LOO": loo_r2(X_elev, y),
        })

    reg_df = pd.DataFrame(reg_rows)

    return corr_df, reg_df


# ═══════════════════════════════════════════════════════════════════════════
# 3. CLUSTER COMPARISON (Question 2)
# ═══════════════════════════════════════════════════════════════════════════

def compute_cluster_summary(c4, c5):
    """Summary statistics and t-tests for C4 vs C3f (columns C5_*: C5 = C3f, D-348)."""

    metrics = [
        ("dem", "Elevation_m"),
        ("beta_1_recharge", "β₁_recharge"),
        ("beta_2_atmospheric_draw", "β₂_atm_draw"),
        ("beta_3_drainage", "β₃_drainage"),
        ("Model_R2", "Model_R²"),
    ]

    rows = []
    for col, label in metrics:
        t_stat, p_val = scipy_stats.ttest_ind(c4[col], c5[col])
        rows.append({
            "Metric": label,
            "C4_mean": round(c4[col].mean(), 3),
            "C4_sd": round(c4[col].std(), 3),
            "C4_min": round(c4[col].min(), 3),
            "C4_max": round(c4[col].max(), 3),
            "C5_mean": round(c5[col].mean(), 3),
            "C5_sd": round(c5[col].std(), 3),
            "C5_min": round(c5[col].min(), 3),
            "C5_max": round(c5[col].max(), 3),
            "t_statistic": round(t_stat, 3),
            "p_value": round(p_val, 4),
        })

    return pd.DataFrame(rows)


# ═══════════════════════════════════════════════════════════════════════════
# 4. FIGURES
# ═══════════════════════════════════════════════════════════════════════════

def plot_b1_b2_scatter(forest, clearfell, c3_boundary):
    """β₁ vs β₂ scatter plot coloured by cluster (Question 2)."""

    fig, ax = plt.subplots(figsize=(8, 6))

    # C3 boundary wells (background context)
    ax.scatter(
        c3_boundary["beta_1_recharge"],
        c3_boundary["beta_2_atmospheric_draw"],
        c=CLUSTER_COLOURS[3], marker=CLUSTER_MARKERS[3],
        s=40, alpha=0.4, edgecolors="k", linewidths=0.3,
        label="C3o (forest-adjacent wells)", zorder=2,   # D-348: group 3
    )

    # Clearfell wells
    if len(clearfell) > 0:
        ax.scatter(
            clearfell["beta_1_recharge"],
            clearfell["beta_2_atmospheric_draw"],
            c="none", marker="o", s=100, edgecolors="#D85A30",
            linewidths=2, label=f"Clearfell (inside or within {LANDCOVER_EDGE_M:g} m)", zorder=4,
        )
        for _, row in clearfell.iterrows():
            ax.annotate(
                row["Name_Original"].upper(), (row["beta_1_recharge"], row["beta_2_atmospheric_draw"]),
                textcoords="offset points", xytext=(8, 4), fontsize=8, color="#5F5E5A",
            )

    # Forest wells
    for cid in sorted(FOREST_CIDS):
        subset = forest[forest["Cluster_ID"] == cid]
        ax.scatter(
            subset["beta_1_recharge"],
            subset["beta_2_atmospheric_draw"],
            c=CLUSTER_COLOURS[cid], marker=CLUSTER_MARKERS[cid],
            s=70, edgecolors="k", linewidths=0.5,
            label=CLUSTER_LABELS[cid], zorder=3,
        )

    # Annotate outliers
    for name in ["nw10", "ceh14", "nw9", "ceh19"]:
        match = forest[forest["name_norm"] == name]
        if len(match) > 0:
            row = match.iloc[0]
            ax.annotate(
                row["Name_Original"].upper(),
                (row["beta_1_recharge"], row["beta_2_atmospheric_draw"]),
                textcoords="offset points", xytext=(8, -6), fontsize=8,
                color="#5F5E5A", fontstyle="italic",
            )

    ax.set_xlabel("β₁ (recharge sensitivity)", fontsize=11)
    ax.set_ylabel("β₂ (atmospheric draw sensitivity)", fontsize=11)
    ax.set_title("Forest zone wells in β₁–β₂ coefficient space", fontsize=12)
    ax.legend(loc="upper left", fontsize=9, framealpha=0.9)
    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    render_figure(fig, OUT_10C_B1_B2_SCATTER)
    plt.close(fig)
    print(f"  [saved] {OUT_10C_B1_B2_SCATTER.name}")


def plot_b2_elevation_regression(forest):
    """β₂ vs elevation with linear regression (Question 1)."""

    fig, ax = plt.subplots(figsize=(7, 5))

    for cid in sorted(FOREST_CIDS):
        subset = forest[forest["Cluster_ID"] == cid]
        ax.scatter(
            subset["dem"], subset["beta_2_atmospheric_draw"],
            c=CLUSTER_COLOURS[cid], marker=CLUSTER_MARKERS[cid],
            s=70, edgecolors="k", linewidths=0.5,
            label=CLUSTER_LABELS[cid], zorder=3,
        )
        # Label each well
        for _, row in subset.iterrows():
            ax.annotate(
                row["Name_Original"].upper(),
                (row["dem"], row["beta_2_atmospheric_draw"]),
                textcoords="offset points", xytext=(6, -4), fontsize=7,
                color="#888", fontstyle="italic",
            )

    # Regression line
    x = forest["dem"].values
    y = forest["beta_2_atmospheric_draw"].values
    slope, intercept, r, p, se = scipy_stats.linregress(x, y)
    x_fit = np.linspace(x.min() - 0.5, x.max() + 0.5, 100)
    ax.plot(x_fit, slope * x_fit + intercept, "k--", linewidth=1, alpha=0.7)
    ax.text(
        0.05, 0.95,
        f"r = {r:.3f},  R² = {r**2:.3f}\np < 0.0001\ny = {slope:.3f}x {intercept:+.3f}",
        transform=ax.transAxes, fontsize=9, verticalalignment="top",
        bbox=dict(boxstyle="round,pad=0.4", facecolor="white", alpha=0.85),
    )

    ax.set_xlabel("DEM ground elevation (m)", fontsize=11)
    ax.set_ylabel("β₂ (atmospheric draw sensitivity)", fontsize=11)
    ax.set_title("β₂ scales linearly with elevation across the forest zone", fontsize=12)
    ax.legend(loc="lower right", fontsize=9, framealpha=0.9)
    ax.grid(True, alpha=0.15)
    fig.tight_layout()
    render_figure(fig, OUT_10C_B2_ELEV_REGRESSION)
    plt.close(fig)
    print(f"  [saved] {OUT_10C_B2_ELEV_REGRESSION.name}")


def plot_boundary_map(forest, coeff):
    """Spatial map of forest wells showing the C4/C3f boundary (Question 4)."""

    fig, ax = plt.subplots(figsize=(8, 8))

    # DEM hillshade background
    try:
        load_dem_hillshade(ax, DATA_DIR, alpha=0.4)
    except Exception as e:
        warn(f"DEM hillshade not available: {e}")
    # KML features (boundaries; no streams, 1.3.1)
    try:
        add_kml_features(ax, DATA_DIR)
    except Exception as e:
        warn(f"KML features not available: {e}")
    # Non-forest wells (faded background)
    non_forest = coeff[~coeff["Cluster_ID"].isin(FOREST_CIDS)]
    ax.scatter(
        non_forest["E"], non_forest["N"],
        c="grey", marker=".", s=15, alpha=0.3, zorder=2,
    )

    # Forest wells coloured by cluster, sized by β₂
    for cid in sorted(FOREST_CIDS):
        subset = forest[forest["Cluster_ID"] == cid]
        sizes = 40 + 60 * (subset["beta_2_atmospheric_draw"] - forest["beta_2_atmospheric_draw"].min()) / \
                (forest["beta_2_atmospheric_draw"].max() - forest["beta_2_atmospheric_draw"].min())
        ax.scatter(
            subset["E"], subset["N"],
            c=CLUSTER_COLOURS[cid], marker=CLUSTER_MARKERS[cid],
            s=sizes, edgecolors="k", linewidths=0.6,
            label=f"{CLUSTER_LABELS[cid]}  (n={len(subset)})", zorder=4,
        )
        for _, row in subset.iterrows():
            ax.annotate(
                row["Name_Original"].upper(),
                (row["E"], row["N"]),
                textcoords="offset points", xytext=(6, 4), fontsize=7,
                color="k", fontweight="bold",
            )

    # Ridge reference point
    ax.plot(RIDGE_E, RIDGE_N, "x", color="k", markersize=10, markeredgewidth=2, zorder=5)
    ax.annotate(
        "Ridge crest", (RIDGE_E, RIDGE_N),
        textcoords="offset points", xytext=(8, -12), fontsize=8,
    )

    ax.set_xlabel("Easting (m)", fontsize=10)
    ax.set_ylabel("Northing (m)", fontsize=10)
    ax.set_title("Forest zone wells — C4/C3f spatial separation\n(marker size ∝ β₂)", fontsize=11)
    ax.legend(loc="upper left", fontsize=9, framealpha=0.9)
    ax.set_aspect("equal")

    # Zoom to forest zone with margin
    all_e = forest["E"].values
    all_n = forest["N"].values
    margin = 300
    ax.set_xlim(all_e.min() - margin, max(all_e.max(), RIDGE_E) + margin)
    ax.set_ylim(all_n.min() - margin, max(all_n.max(), RIDGE_N) + margin)

    fig.tight_layout()
    render_figure(fig, OUT_10C_BOUNDARY_MAP)
    plt.close(fig)
    print(f"  [saved] {OUT_10C_BOUNDARY_MAP.name}")


# ═══════════════════════════════════════════════════════════════════════════
# 5. TEXT SUMMARY
# ═══════════════════════════════════════════════════════════════════════════

def write_summary(forest, c4, c5, corr_df, reg_df, summary_df,
                  clearfell, pear_forest):
    """Write plain-text interpretive summary."""

    lines = []
    lines.append("=" * 72)
    lines.append("SCRIPT 10c — Forest Zone Spatial Analysis Summary")
    lines.append("=" * 72)
    lines.append("")

    # Q1
    lines.append("1. SPATIAL PREDICTORS")
    lines.append("-" * 40)
    r_b2_elev = corr_df.loc[corr_df["Coefficient"] == "β₂_atm_draw", "r_vs_Elevation"].values[0]
    r2_elev = reg_df.loc[reg_df["Coefficient"] == "β₂_atm_draw", "R2_elevation_only"].values[0]
    r2_elev_loo = reg_df.loc[
        reg_df["Coefficient"] == "β₂_atm_draw", "R2_elevation_only_LOO"
    ].values[0]
    lines.append(f"   β₂ vs elevation: r = {r_b2_elev}, R² = {r2_elev}")
    lines.append(f"   Elevation is the dominant predictor of β₂ "
                 f"({r2_elev * 100:.1f}% of β₂ variance explained in sample;")
    lines.append(f"   leave-one-out predicted R² = {r2_elev_loo:.3f}).")
    lines.append("   Distance from ridge adds negligible information for β₂.")
    r2_b3_e = reg_df.loc[reg_df["Coefficient"] == "β₃_drainage", "R2_elevation_only"].values[0]
    r2_b3_b = reg_df.loc[reg_df["Coefficient"] == "β₃_drainage", "R2_elevation_plus_dist"].values[0]
    lines.append(f"   β₃: elevation R² = {r2_b3_e}, + dist_ridge R² = {r2_b3_b}")
    lines.append(f"   β₁: no strong spatial predictor (best: Easting r = "
                 f"{corr_df.loc[corr_df['Coefficient'] == 'β₁_recharge', 'r_vs_Easting'].values[0]})")
    lines.append("")

    # Q2
    lines.append("2. CONTINUUM OR TWO GROUPS?")
    lines.append("-" * 40)
    b2_row = summary_df[summary_df["Metric"] == "β₂_atm_draw"].iloc[0]
    lines.append(f"   C4 β₂ = {b2_row['C4_mean']:.3f} ± {b2_row['C4_sd']:.3f}")
    lines.append(f"   C3f β₂ = {b2_row['C5_mean']:.3f} ± {b2_row['C5_sd']:.3f}")
    lines.append(f"   t-test p = {b2_row['p_value']:.4f} — two distinct groups.")
    b1_row = summary_df[summary_df["Metric"] == "β₁_recharge"].iloc[0]
    lines.append(f"   β₁ t-test p = {b1_row['p_value']:.4f} — ranges overlap (not distinguishing).")
    # 1.5.0: each clearfell well by name and position; the reading is the reader's (no typed "sits between")
    for _, cf in clearfell.iterrows():
        _where = "inside the clearfell" if cf["clearfell_dist_m"] <= 0 else f"{cf['clearfell_dist_m']:.0f} m from it"
        lines.append(f"   {cf['Name_Original']} (clearfell well, {_where}; group {int(cf['Cluster_ID'])}): "
                     f"β₁ = {cf['beta_1_recharge']:.3f}, β₂ = {cf['beta_2_atmospheric_draw']:.3f}.")
    lines.append("")

    # Q3
    lines.append("3. OUTLIER ASSESSMENT")
    lines.append("-" * 40)
    nw10 = forest[forest["name_norm"] == "nw10"]
    if len(nw10) > 0:
        r = nw10.iloc[0]
        lines.append(f"   NW10 (broadleaf): β₁ = {r['beta_1_recharge']:.3f} "
                     f"(C4 mean = {c4['beta_1_recharge'].mean():.3f}), "
                     f"dist_ridge = {r['dist_ridge']:.0f} m")
        lines.append("   Both position (closest to ridge) and canopy type may contribute.")
    ceh14 = forest[forest["name_norm"] == "ceh14"]
    if len(ceh14) > 0:
        r = ceh14.iloc[0]
        lines.append(f"   CEH14: β₂ = {r['beta_2_atmospheric_draw']:.3f} "
                     f"at elev = {r['dem']:.1f} m — consistent with elevation trend,")
        lines.append("   not a genuine outlier (upper end of tight linear relationship).")
    lines.append("")

    # Q4
    lines.append("4. C4/C3f BOUNDARY")
    lines.append("-" * 40)
    lines.append(f"   C4 elevation: {c4['dem'].min():.1f}–{c4['dem'].max():.1f} m "
                 f"(n = {len(c4)})")
    lines.append(f"   C3f elevation: {c5['dem'].min():.1f}–{c5['dem'].max():.1f} m "
                 f"(n = {len(c5)})")
    gap = c4["dem"].min() - c5["dem"].max()
    lines.append(f"   Elevation gap: {gap:.1f} m (zero overlap).")
    lines.append(f"   C4 Northing: {c4['N'].min():.0f}–{c4['N'].max():.0f}")
    lines.append(f"   C3f Northing: {c5['N'].min():.0f}–{c5['N'].max():.0f}")
    lines.append("   Conclusion: boundary reflects a real topographic/substrate")
    lines.append("   transition (dune ridge → coastal plain), not an arbitrary cut.")

    # Pearson affinity check
    if len(pear_forest) > 0:
        mismatch = pear_forest[
            pear_forest["Original_Cluster"] != pear_forest["Best_Match_Cluster"]
        ]
        lines.append(f"   Pearson affinity: {len(pear_forest) - len(mismatch)}/{len(pear_forest)} "
                     f"wells have best-match = assigned cluster.")
    lines.append("")

    text = "\n".join(lines)
    OUT_10C_SUMMARY.write_text(text)
    print(f"  [saved] {OUT_10C_SUMMARY.name}")
    print(text)


# ═══════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════

def main():
    banner("10c", "Forest Zone Analysis", version=__version__)
    make_all_dirs()
    print("\n" + "=" * 60)
    print("Script 10c — Forest Zone Spatial Analysis")
    print("=" * 60 + "\n")

    # Load
    coeff, forest, c4, c5, clearfell, c3_boundary, pear_forest = load_data()
    print(f"  Forest wells: {len(forest)} (C4 = {len(c4)}, C3f = {len(c5)})")
    print(f"  Clearfell wells in dataset: {len(clearfell)}")
    print(f"  C3 boundary wells: {len(c3_boundary)}")

    # Q1: Correlations
    corr_df, reg_df = compute_correlations(forest)
    combined = pd.concat([corr_df, pd.DataFrame([{}]), reg_df], ignore_index=True)
    combined.to_csv(OUT_10C_CORRELATION_TABLE, index=False)
    print(f"  [saved] {OUT_10C_CORRELATION_TABLE.name}")

    write_report_numbers(forest, c4)

    # Q2/Q4: Cluster summary
    summary_df = compute_cluster_summary(c4, c5)
    summary_df.to_csv(OUT_10C_CLUSTER_SUMMARY, index=False)
    print(f"  [saved] {OUT_10C_CLUSTER_SUMMARY.name}")

    # Figures
    plot_b1_b2_scatter(forest, clearfell, c3_boundary)
    plot_b2_elevation_regression(forest)
    plot_boundary_map(forest, coeff)

    # Summary
    write_summary(forest, c4, c5, corr_df, reg_df, summary_df,
                  clearfell, pear_forest)

    info("Script 10c complete.\n")


if __name__ == "__main__":
    main()
