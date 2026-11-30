"""fall_decomposition.py — the 2009 fall taken apart: what weather and memory alone would have done, and what is left.

Paper C (Martin, 2026-11-30). Every well's Model B (the headline fit: fit_ssm(intercept=True), censored at its dry
months, the LCSC_DATA_LIMIT window from RECORD_FIT_START — the same call as Script 03, so beta_3 is the published
one) is fitted on the years AFTER the fall and run open-loop from the well's first reading on the observed weather.
The simulated fall is weather plus that well's memory; observed minus simulated is what neither explains.

Quantities, each per well:
  fall           mean spring level (MSL: MSL_SPRING_MONTHS, all MSL_MIN_MONTHS_PER_SPRING months read; D-189) over
                 FALL_EARLY_YEARS minus over FALL_LATE_YEARS (m, positive = fell); FALL_MIN_SPRINGS complete springs on
                 each side. 1.2.0: was the April-September minimum, which a dry or unread month leaves incomplete.
  sim_fall       the same from the free run, on the springs the well was read.
  early_excess   mean (observed - free run) over TWO_STORE_EARLY_YEARS minus over E8E_LATER_YEARS: E13's "2006-08
                 excess" (Script 50e, D-273) per well.
  t_half         first month after FALL_HALF_SEARCH[0] at which the FALL_HALF_SMOOTH-month centred mean of the residual
                 falls below half-way between its FALL_EXCESS_EARLY_FOR_HALF and FALL_EXCESS_LATE_FOR_HALF means
                 (wells whose drop exceeds FALL_HALF_MIN_DROP_M only).
  post11         OLS slope of the residual over FALL_POST_WINDOW (mm/yr).
A well whose free run fails on its own fit window (R2 of level below FALL_DEGENERATE_R2) is flagged degenerate and left
out of every regression: the beta_3 ~ 0.01 ridge wells (C4; Script 30's identifiability problem).

Geometry for the alternative explanations: distance to the clay exposure (DATA_KML_CLAY), distance to the 20 m ridge
(Script 25's ridge_distances), and RIDGE-FED — a trace up the FALL_HEAD_WINDOW mean water-table surface (mAOD,
interpolated from the wells) passes within FALL_RIDGE_FED_M of the ridge.

Hollingham (2026) — 1.0.0 — 2026-11-30 (Paper C replacement; chat '2009 fall analysis').
"""
from __future__ import annotations

__version__ = "1.4.0"  # 2026-11-30 (Martin: "shorten the comparison window to only where all wells have water in them during the summer"): window_sensitivity() - the fall on FALL_SENSITIVITY_WINDOWS and on the derived all-wet windows, both measures (25_29; keys fall_win_*), and the dry-summer counts per year (fall_dry_summer_wells_*). Was "1.3.0"  # 2026-11-30 (Martin: "I think we need to present both, which is more honest"): the fall on the mean spring level (fall_*) AND on the summer minimum (fall_smin_*), each on its own complete wells; the excess, timing and shore tests are unchanged. Was "1.2.0"  # 2026-11-30 (Martin: "The fall should be indexed by msl as summer minima are incomplete"): the fall and its simulation are on the mean spring level, observed springs 3-of-3, the free run read on the same years. Was "1.1.0"  # 2026-11-30: local_shore() - the early excess against the behaviour of the nearest shore (Script 40 normals). Was "1.0.0"

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import spearmanr

from utils import paths
from utils.model_utils import fit_ssm, dry_bounds
from utils.config import (DRAINAGE_DATUM, HEADLINE_LAG, LCSC_DATA_LIMIT, RECORD_FIT_START, SSM_MIN_OBS,
                          TWO_STORE_EARLY_YEARS, E8E_LATER_YEARS,
                          FALL_EARLY_YEARS, FALL_LATE_YEARS, FALL_MIN_SPRINGS, FALL_MIN_SUMMERS, FALL_SUMMER_MONTHS, FALL_INIT_LAST,
                          MSL_SPRING_MONTHS, MSL_MIN_MONTHS_PER_SPRING,
                          FALL_DEGENERATE_R2, FALL_HALF_SEARCH, FALL_HALF_SMOOTH, FALL_HALF_MIN_DROP_M,
                          FALL_EXCESS_EARLY_FOR_HALF, FALL_EXCESS_LATE_FOR_HALF, FALL_POST_WINDOW,
                          FALL_HEAD_WINDOW, FALL_RIDGE_FED_M, FALL_GRID_M, FALL_NEAR_MAX_M, FALL_FAR_MIN_M,
                          FALL_DIFFUSION_DELAY_YR, FALL_SENSITIVITY_WINDOWS, FALL_WET_SEARCH_EARLY,
                          FALL_WET_SEARCH_LATE, FALL_DRY_COUNT_YEARS, FALL_WIN_MIN_EARLY, FALL_WIN_MIN_LATE)


def _monthly(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.index = pd.to_datetime(df.index).to_period("M").to_timestamp()
    return df.groupby(level=0).mean().sort_index()


def wells_frame() -> pd.DataFrame:
    """Reference + extended wells, lower-case names, one row per calendar month."""
    wc = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    we = pd.read_csv(paths.INT_WELLS_EXTENDED, index_col=0, parse_dates=True)
    wc.columns = [c.strip().lower() for c in wc.columns]
    we.columns = [c.strip().lower() for c in we.columns]
    return _monthly(pd.concat([wc, we[[c for c in we.columns if c not in wc.columns]]], axis=1, sort=False))


def climate_frame() -> pd.DataFrame:
    cl = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)[["P_m", "PET"]]
    return _monthly(cl.apply(pd.to_numeric, errors="coerce"))


def summer_min(s: pd.Series) -> pd.Series:
    """Annual minimum over FALL_SUMMER_MONTHS (calendar year). 1.3.0: reported beside the spring level; it is
    understated where a well ran dry and missing where a summer month went unread."""
    x = s.dropna()
    x = x[x.index.month.isin(FALL_SUMMER_MONTHS)]
    return x.groupby(x.index.year).min()


def spring_level(s: pd.Series) -> pd.Series:
    """The mean spring level per calendar year: the mean over MSL_SPRING_MONTHS, only for years with all
    MSL_MIN_MONTHS_PER_SPRING of them read (the strict 3-of-3 rule of Scripts 25 and 26)."""
    x = s.dropna()
    x = x[x.index.month.isin(MSL_SPRING_MONTHS)]
    g = x.groupby(x.index.year)
    return g.mean()[g.count() >= MSL_MIN_MONTHS_PER_SPRING]


def model_b(wells: pd.DataFrame, climate: pd.DataFrame, well: str):
    """Script 03's headline per-well fit (Model B, censored, the comparison window)."""
    db = dry_bounds(well)
    db = None if db is None or db.empty else db
    return fit_ssm(wells[well], climate, intercept=True, start=RECORD_FIT_START, lag=HEADLINE_LAG,
                   window=LCSC_DATA_LIMIT, min_obs=SSM_MIN_OBS, dry_bound=db)


def free_run(h0: float, t0, fit: dict, climate: pd.DataFrame, end) -> pd.Series:
    """Open-loop Model B from h0 at t0: never reset to the observations. A month with no climate holds level."""
    idx = pd.date_range(t0, end, freq="MS")
    b1, b2, b3 = fit["beta_1_recharge"], fit["beta_2_atmospheric_draw"], fit["beta_3_drainage"]
    a = fit.get("alpha", 0.0)
    out = np.empty(len(idx))
    h = float(h0)
    out[0] = h
    for i, t in enumerate(idx[1:], start=1):
        if t in climate.index and np.isfinite(climate.loc[t]).all():
            h = h + b1 * climate.at[t, "P_m"] - b2 * climate.at[t, "PET"] - b3 * (DRAINAGE_DATUM + h) + a
        out[i] = h
    return pd.Series(out, index=idx)


def _r2(obs: pd.Series, sim: pd.Series) -> float:
    m = obs.notna() & sim.notna()
    if m.sum() < 10:
        return np.nan
    o, s = obs[m], sim[m]
    return float(1 - ((o - s) ** 2).sum() / ((o - o.mean()) ** 2).sum())


def _ridge_and_clay(G: pd.DataFrame, s25_ridge_distances, clay_geom) -> pd.DataFrame:
    """dist_ridge_m and dist_clay_m per well (index well, columns E, N)."""
    from shapely.geometry import Point
    rd, _ = s25_ridge_distances(G[["E", "N"]])
    G = G.join(rd[["dist_ridge_m", "inside_ridge"]])
    G["dist_clay_m"] = ([clay_geom.distance(Point(e, n)) for e, n in zip(G["E"], G["N"])]
                        if clay_geom is not None else np.nan)
    return G


def ridge_fed(G: pd.DataFrame, ridge_contour_m: float) -> pd.DataFrame:
    """Trace each well up the FALL_HEAD_WINDOW mean water-table surface (mAOD, linear interpolation between wells on
    a FALL_GRID_M grid); record the closest the trace comes to the 20 m ridge. The surface stops at the network's
    convex hull, so a trace that leaves it ends there: 'ridge-fed' is a trace passing within FALL_RIDGE_FED_M of the
    ridge, not a proven flow line."""
    import rasterio
    from scipy import ndimage
    from scipy.interpolate import griddata
    maod = pd.read_csv(paths.INT_WELLS_CLEAN_MAOD, index_col=0, parse_dates=True)
    maod.columns = [c.strip().lower() for c in maod.columns]
    hbar = maod.loc[FALL_HEAD_WINDOW[0]:FALL_HEAD_WINDOW[1]].mean().dropna()
    P = G[["E", "N"]].join(hbar.rename("head")).dropna()
    g = float(FALL_GRID_M)
    xi = np.arange(P.E.min() - 10 * g, P.E.max() + 10 * g, g)
    yi = np.arange(P.N.min() - 10 * g, P.N.max() + 10 * g, g)
    XX, YY = np.meshgrid(xi, yi)
    H = griddata(P[["E", "N"]].values, P["head"].values, (XX, YY), method="linear")
    gy, gx = np.gradient(H, g, g)
    with rasterio.open(paths.DATA_DEM) as src:
        z = src.read(1, masked=True).astype(float).filled(np.nan)
        tr = src.transform
    high = np.isfinite(z) & (z >= ridge_contour_m)
    lab, n = ndimage.label(high)
    k = int(np.argmax(ndimage.sum(high, lab, range(1, n + 1)))) + 1
    dR = ndimage.distance_transform_edt(~ndimage.binary_fill_holes(lab == k)) * abs(tr.a)

    def d_ridge(e, nn):
        c, r = int((e - tr.c) / tr.a), int((nn - tr.f) / tr.e)
        return dR[r, c] if 0 <= r < dR.shape[0] and 0 <= c < dR.shape[1] else np.nan

    rows = {}
    for w, r in G.iterrows():
        e, nn = float(r.E), float(r.N)
        dmin, L = d_ridge(e, nn), 0.0
        while L < 4000.0:
            i, j = int((nn - yi[0]) / g), int((e - xi[0]) / g)
            if not (0 <= i < len(yi) and 0 <= j < len(xi)) or not (np.isfinite(gx[i, j]) and np.isfinite(gy[i, j])):
                break
            m = np.hypot(gx[i, j], gy[i, j])
            if m < 1e-5:
                break
            e += g * gx[i, j] / m
            nn += g * gy[i, j] / m
            L += g
            d = d_ridge(e, nn)
            if np.isfinite(d):
                dmin = min(dmin, d)
        rows[w] = (dmin, L)
    out = pd.DataFrame(rows, index=["upgrad_min_dist_ridge_m", "upgrad_path_m"]).T
    out["ridge_fed"] = out["upgrad_min_dist_ridge_m"] <= FALL_RIDGE_FED_M
    return out


LAST_SIMS: dict = {}  # 1.4.0: each well's free run from the last decompose(), for window_sensitivity()


def decompose(dist: pd.DataFrame, s25_ridge_distances=None, clay_geom=None, ridge_contour_m: float = 20.0):
    """Per-well table and the monthly residual frame. `dist` has index well and columns E, N, dist_coast_m."""
    W = wells_frame()
    C = climate_frame()
    end = W.index.max()
    smo_all = {}
    rows, resid, sims = [], {}, {}
    LAST_SIMS.clear()
    for w in W.columns:
        if w not in dist.index:
            continue
        s = W[w].dropna()
        smo = spring_level(s)
        e, l = smo.loc[FALL_EARLY_YEARS[0]:FALL_EARLY_YEARS[1]], smo.loc[FALL_LATE_YEARS[0]:FALL_LATE_YEARS[1]]
        ok_msl = len(e) >= FALL_MIN_SPRINGS and len(l) >= FALL_MIN_SPRINGS
        # 1.3.0 (Martin: "present both, which is more honest"): the summer minimum beside the spring level
        smn = summer_min(s)
        es, ls = smn.loc[FALL_EARLY_YEARS[0]:FALL_EARLY_YEARS[1]], smn.loc[FALL_LATE_YEARS[0]:FALL_LATE_YEARS[1]]
        ok_smin = len(es) >= FALL_MIN_SUMMERS and len(ls) >= FALL_MIN_SUMMERS
        if not (ok_msl or ok_smin):
            continue
        s0 = s.loc[:FALL_INIT_LAST]
        if s0.empty:
            continue
        fit = model_b(W, C, w)
        if fit is None:
            continue
        h = free_run(s0.iloc[0], s0.index[0], fit, C, end)
        sms = spring_level(h).reindex(smo.index)
        smm = summer_min(h).reindex(smn.index)
        r = (s - h.reindex(s.index)).dropna()
        resid[w], sims[w] = r, h
        LAST_SIMS[w] = h
        fit_win = s.index[-LCSC_DATA_LIMIT:] if len(s) >= LCSC_DATA_LIMIT else s.index
        ea, la = r.loc[str(TWO_STORE_EARLY_YEARS[0]):str(TWO_STORE_EARLY_YEARS[1])], r.loc[str(E8E_LATER_YEARS[0]):str(E8E_LATER_YEARS[1])]
        sm12 = r.rolling(FALL_HALF_SMOOTH, center=True, min_periods=int(0.67 * FALL_HALF_SMOOTH)).mean()
        a_ = r.loc[str(FALL_EXCESS_EARLY_FOR_HALF[0]):str(FALL_EXCESS_EARLY_FOR_HALF[1])].mean()
        b_ = r.loc[str(FALL_EXCESS_LATE_FOR_HALF[0]):str(FALL_EXCESS_LATE_FOR_HALF[1])].mean()
        after = sm12.loc[FALL_HALF_SEARCH[0]:FALL_HALF_SEARCH[1]]
        cross = after[after < (a_ + b_) / 2] if np.isfinite(a_) and np.isfinite(b_) else after.iloc[:0]
        t_half = cross.index[0] if (a_ - b_) > FALL_HALF_MIN_DROP_M and len(cross) else pd.NaT
        p = r.loc[FALL_POST_WINDOW[0]:FALL_POST_WINDOW[1]]
        x = (p.index - p.index[0]).days / 365.25
        rows.append({
            "well": w, "dist_coast_m": float(dist.at[w, "dist_coast_m"]),
            "first_reading": s.index[0].strftime("%Y-%m"),
            "beta_1": fit["beta_1_recharge"], "beta_2": fit["beta_2_atmospheric_draw"],
            "beta_3": fit["beta_3_drainage"], "alpha": fit.get("alpha", np.nan), "R2_fit": fit["R2"],
            "r2_level_fit_window": _r2(s.reindex(fit_win), h.reindex(fit_win)),
            "obs_fall_m": float(e.mean() - l.mean()) if ok_msl else np.nan,
            "sim_fall_m": float(sms.loc[FALL_EARLY_YEARS[0]:FALL_EARLY_YEARS[1]].mean()
                                - sms.loc[FALL_LATE_YEARS[0]:FALL_LATE_YEARS[1]].mean()) if ok_msl else np.nan,
            "smin_obs_fall_m": float(es.mean() - ls.mean()) if ok_smin else np.nan,
            "smin_sim_fall_m": float(smm.loc[FALL_EARLY_YEARS[0]:FALL_EARLY_YEARS[1]].mean()
                                     - smm.loc[FALL_LATE_YEARS[0]:FALL_LATE_YEARS[1]].mean()) if ok_smin else np.nan,
            "bias_early_m": float((h - s).loc[str(FALL_EARLY_YEARS[0]):str(FALL_EARLY_YEARS[1])].mean()),
            "bias_late_m": float((h - s).loc[str(FALL_LATE_YEARS[0]):str(FALL_LATE_YEARS[1])].mean()),
            "early_excess_m": float(ea.mean() - la.mean()) if len(ea) >= 12 else np.nan,
            "t_half": t_half.strftime("%Y-%m") if pd.notna(t_half) else "",
            "t_half_decimal": (t_half.year + (t_half.month - 0.5) / 12) if pd.notna(t_half) else np.nan,
            "post_window_slope_mm_yr": float(np.polyfit(x, p.values, 1)[0] * 1000) if len(p) > 24 else np.nan,
        })
    T = pd.DataFrame(rows).set_index("well")
    T["resid_fall_m"] = T["obs_fall_m"] - T["sim_fall_m"]
    T["smin_resid_fall_m"] = T["smin_obs_fall_m"] - T["smin_sim_fall_m"]
    T["degenerate"] = T["r2_level_fit_window"] < FALL_DEGENERATE_R2
    if s25_ridge_distances is not None:
        G = _ridge_and_clay(dist.loc[T.index, ["E", "N"]], s25_ridge_distances, clay_geom)
        # the head surface is interpolated from EVERY well with a level in FALL_HEAD_WINDOW, not only these
        T = T.join(G[["dist_ridge_m", "dist_clay_m"]]).join(ridge_fed(dist[["E", "N"]].dropna(), ridge_contour_m))
    R = pd.DataFrame(resid)
    near = [w for w in T.index[~T.degenerate] if T.at[w, "dist_coast_m"] < FALL_NEAR_MAX_M]
    far = [w for w in T.index[~T.degenerate] if T.at[w, "dist_coast_m"] > FALL_FAR_MIN_M]
    R["near_minus_far_m"] = R[near].mean(axis=1) - R[far].mean(axis=1)
    return T, R


def _ols(y: pd.Series, X: pd.DataFrame) -> dict:
    d = pd.concat([y, X], axis=1).dropna()
    f = sm.OLS(d.iloc[:, 0].astype(float), sm.add_constant(d.iloc[:, 1:].astype(float))).fit()
    return {"params": f.params, "p": f.pvalues, "n": int(f.nobs), "r2": float(f.rsquared)}


def summary_rows(T: pd.DataFrame, bands) -> tuple[list[dict], pd.DataFrame]:
    """Report numbers fall_* and the band table (pipeline distance bands)."""
    U = T[~T["degenerate"]]
    rows = []

    def add(k, v, unit, note):
        rows.append({"Parameter": f"fall_{k}", "Well": "", "Era": "", "Value": float(v) if pd.notna(v) else np.nan,
                     "Unit": unit, "Note": f"25_23 fall decomposition ({__version__}): {note}."})

    span = f"{FALL_EARLY_YEARS[0]}-{str(FALL_EARLY_YEARS[1])[2:]} to {FALL_LATE_YEARS[0]}-{str(FALL_LATE_YEARS[1])[2:]}"
    add("n_degenerate", int(T["degenerate"].sum()), "wells", "wells whose free run fails on its own fit window (left out)")
    add("bias_early_mean_m", U["bias_early_m"].mean(), "m", f"mean free run minus observed, {FALL_EARLY_YEARS[0]}-{FALL_EARLY_YEARS[1]}")
    add("bias_late_mean_m", U["bias_late_m"].mean(), "m", f"mean free run minus observed, {FALL_LATE_YEARS[0]}-{FALL_LATE_YEARS[1]}")
    add("r2_fit_window_median", U["r2_level_fit_window"].median(), "R2", "median R2 of the free run's level on its own fit window")
    add("n_regression", int(U["early_excess_m"].notna().sum()), "wells", "wells in the excess, timing and shore regressions")
    # 1.3.0 (Martin: "present both, which is more honest"): each measure on its own complete wells.
    for pre, oc, sc, rc, what in (("", "obs_fall_m", "sim_fall_m", "resid_fall_m", "the mean spring level"),
                                  ("smin_", "smin_obs_fall_m", "smin_sim_fall_m", "smin_resid_fall_m", "the summer minimum")):
        Tm, Um = T.dropna(subset=[oc]), U.dropna(subset=[oc])
        add(f"{pre}n_wells", len(Tm), "wells", f"wells with the fall in {what} {span} and a Model B fit")
        add(f"{pre}n_nondeg", len(Um), "wells", f"the same, degenerate wells out")
        add(f"{pre}obs_mean_m", Tm[oc].mean(), "m", f"mean observed fall in {what}, {span}")
        add(f"{pre}sim_mean_m", Tm[sc].mean(), "m", f"mean fall of the free run in {what}, all wells")
        add(f"{pre}sim_share_all_pct", 100 * Tm[sc].mean() / Tm[oc].mean(), "%", f"simulated as a share of observed, {what}, all wells")
        add(f"{pre}obs_mean_nondeg_m", Um[oc].mean(), "m", f"mean observed fall in {what}, degenerate wells out")
        add(f"{pre}sim_mean_nondeg_m", Um[sc].mean(), "m", f"mean simulated fall in {what}, degenerate wells out")
        add(f"{pre}sim_share_pct", 100 * Um[sc].mean() / Um[oc].mean(), "%", f"simulated as a share of observed, {what}, degenerate wells out")
        add(f"{pre}sim_share_median_pct", 100 * (Um[sc] / Um[oc]).median(), "%", f"median per-well share, {what}, degenerate wells out")
        r = spearmanr(Um[oc], Um[sc])
        add(f"{pre}rho_obs_sim_nondeg", r[0], "rho", f"Spearman, observed against simulated fall in {what}, degenerate wells out")
        add(f"{pre}rho_obs_sim_nondeg_p", r[1], "p", "its p-value")
        o = _ols(Um[rc], Um[["dist_coast_m"]])
        add(f"{pre}resid_const_m", o["params"]["const"], "m", f"unexplained fall in {what} at the shoreline (OLS on distance)")
        add(f"{pre}resid_slope_m_per_km", o["params"]["dist_coast_m"] * 1000, "m/km", f"unexplained fall in {what} per km from the shore")
        add(f"{pre}resid_slope_p", o["p"]["dist_coast_m"], "p", "its p-value")
        o2 = _ols(Um[rc], Um[["dist_coast_m", "beta_3"]])
        add(f"{pre}resid_beta3_p", o2["p"]["beta_3"], "p", f"beta_3 with distance in the model (unexplained fall in {what})")
    r = spearmanr(U["dist_coast_m"], U["early_excess_m"], nan_policy="omit")
    add("excess_mean_m", U["early_excess_m"].mean(), "m", f"mean early excess ({TWO_STORE_EARLY_YEARS[0]}-{TWO_STORE_EARLY_YEARS[1]} minus {E8E_LATER_YEARS[0]}-{E8E_LATER_YEARS[1]} residual)")
    add("excess_rho_dist", r[0], "rho", "Spearman, early excess against distance from the shore")
    add("excess_rho_dist_p", r[1], "p", "its p-value")
    o3 = _ols(U["early_excess_m"], U[["dist_coast_m", "beta_3"]])
    add("excess_const_m", o3["params"]["const"], "m", "early excess at the shoreline (OLS on distance and beta_3)")
    add("excess_slope_m_per_km", o3["params"]["dist_coast_m"] * 1000, "m/km", "early excess per km from the shore")
    add("excess_slope_p", o3["p"]["dist_coast_m"], "p", "its p-value")
    add("excess_beta3_p", o3["p"]["beta_3"], "p", "beta_3 in the same regression")
    v = U.dropna(subset=["t_half_decimal"])
    o4 = _ols(v["t_half_decimal"], v[["dist_coast_m"]])
    add("thalf_n", len(v), "wells", f"wells with a half-way date (drop > {FALL_HALF_MIN_DROP_M:g} m)")
    add("thalf_median_decimal", v["t_half_decimal"].median(), "year", "median half-way date")
    add("thalf_min_decimal", v["t_half_decimal"].min(), "year", "earliest half-way date")
    add("thalf_max_decimal", v["t_half_decimal"].max(), "year", "latest half-way date")
    add("thalf_slope_yr_per_km", o4["params"]["dist_coast_m"] * 1000, "yr/km", "half-way date against distance")
    add("thalf_slope_p", o4["p"]["dist_coast_m"], "p", "its p-value")
    for d_m, dly in FALL_DIFFUSION_DELAY_YR.items():
        add(f"diffusion_delay_{int(d_m)}m_yr", dly, "yr", f"delay a propagating boundary would show at {int(d_m)} m (Paper C's diffusion argument)")
    r = spearmanr(U["dist_coast_m"], U["post_window_slope_mm_yr"], nan_policy="omit")
    add("post_rho_dist", r[0], "rho", f"Spearman, residual slope {FALL_POST_WINDOW[0][:4]}-{FALL_POST_WINDOW[1][:4]} against distance")
    add("post_rho_dist_p", r[1], "p", "its p-value")
    nn = U[U["dist_coast_m"] < FALL_NEAR_MAX_M]["post_window_slope_mm_yr"]
    add("post_near_min_mm_yr", nn.min(), "mm/yr", f"steepest residual slope within {FALL_NEAR_MAX_M:g} m")
    add("post_near_max_mm_yr", nn[nn < 0].max(), "mm/yr", f"shallowest falling residual slope within {FALL_NEAR_MAX_M:g} m")
    if "dist_clay_m" in U:
        o5 = _ols(U["early_excess_m"], U[["dist_coast_m", "dist_clay_m"]])
        add("clay_coef_m_per_km", o5["params"]["dist_clay_m"] * 1000, "m/km", "early excess per km from the clay exposure (distance from shore in)")
        add("clay_coef_p", o5["p"]["dist_clay_m"], "p", "its p-value")
        fed = U[U["ridge_fed"].astype(bool)]
        add("ridge_fed_n", len(fed), "wells", f"wells whose up-gradient trace passes within {FALL_RIDGE_FED_M:g} m of the ridge")
        mm = []
        for w, rr in fed.iterrows():
            nb = U[(~U["ridge_fed"].astype(bool)) & ((U["dist_coast_m"] - rr["dist_coast_m"]).abs() <= 150)]
            if len(nb):
                mm.append(rr["early_excess_m"] - nb["early_excess_m"].mean())
        add("ridge_fed_matched_diff_m", np.mean(mm) if mm else np.nan, "m", "ridge-fed minus distance-matched (±150 m) not-fed, early excess")
        o6 = _ols(U["early_excess_m"], U[["dist_coast_m"]].assign(ridge_fed=U["ridge_fed"].astype(float)))
        add("ridge_fed_p", o6["p"]["ridge_fed"], "p", "ridge-fed term with distance in")
        add("ridge_fed_thalf_median_decimal", fed["t_half_decimal"].median(), "year", "median half-way date, ridge-fed wells")
    B = []
    for lo, hi in bands:
        sub = T[(T["dist_coast_m"] >= lo) & (T["dist_coast_m"] < hi)]
        key = f"{int(lo)}_{'plus' if not np.isfinite(hi) else int(hi)}"
        B.append({"band": key, "d_lo_m": lo, "d_hi_m": hi, "n_wells": len(sub),
                  "wells": " ".join(sorted(sub.index)),
                  "obs_fall_m": sub["obs_fall_m"].mean(), "sim_fall_m": sub["sim_fall_m"].mean(),
                  "resid_fall_m": sub["resid_fall_m"].mean(), "bias_early_m": sub["bias_early_m"].mean(),
                  "n_wells_msl": int(sub["obs_fall_m"].notna().sum()), "n_wells_smin": int(sub["smin_obs_fall_m"].notna().sum()),
                  "smin_obs_fall_m": sub["smin_obs_fall_m"].mean(), "smin_sim_fall_m": sub["smin_sim_fall_m"].mean(),
                  "smin_resid_fall_m": sub["smin_resid_fall_m"].mean(),
                  "early_excess_m": sub["early_excess_m"].mean()})
        for c in ("n_wells", "n_wells_msl", "n_wells_smin", "obs_fall_m", "sim_fall_m", "resid_fall_m", "bias_early_m",
                  "smin_obs_fall_m", "smin_sim_fall_m", "smin_resid_fall_m"):
            add(f"band_{key}_{c}", B[-1][c], "wells" if c.startswith("n_wells") else "m", f"band {key} m: {c}")
    return rows, pd.DataFrame(B)


def memory_covariates(panel_wells, wb_anomaly: pd.Series) -> dict:
    """Per-well climate covariates whose memory differs by well, for Script 25's panel fit (in place of its common
    cumulative water balance). Returned as {name: {well: series, mm, centred}}:
      beta3_accumulator  A(t) = (1 - beta_3) A(t-1) + (P - PET)'(t): the water-balance anomaly with the well's own
                         drainage rate as its memory (half-life ln 0.5 / ln(1 - beta_3) months);
      own_ssm_response   the well's own Model B stepped on climate alone from zero (the beta3_recursion covariate of
                         Script 25, per well instead of with panel medians).
    A well with no Model B fit is left out of both (counted by the caller)."""
    W, C = wells_frame(), climate_frame()
    # the same span as Script 25's water-balance series: every covariate is a transformation of one climate record
    idx = C.dropna().index
    idx = idx[(idx >= wb_anomaly.index.min()) & (idx <= wb_anomaly.index.max())]
    acc, own = {}, {}
    for w in panel_wells:
        if w not in W:
            continue
        f = model_b(W, C, w)
        if f is None:
            continue
        phi = 1.0 - float(np.clip(f["beta_3_drainage"], 0.005, 0.9))
        r, v = 0.0, []
        for x in wb_anomaly.values:
            r = phi * r + float(x)
            v.append(r)
        a = pd.Series(v, index=wb_anomaly.index)
        acc[w] = a - a.mean()
        h, v = 0.0, []
        for t in idx:
            h = (h + f["beta_1_recharge"] * C.at[t, "P_m"] - f["beta_2_atmospheric_draw"] * C.at[t, "PET"]
                 - f["beta_3_drainage"] * (DRAINAGE_DATUM + h) + f.get("alpha", 0.0))
            v.append(h * 1000.0)
        o = pd.Series(v, index=idx)
        own[w] = o - o.mean()
    return {"beta3_accumulator": acc, "own_ssm_response": own}


def local_shore(T: pd.DataFrame, dist: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """The shoreline nearest each well, per coastline epoch: the mean signed retreat (m/yr, + = landward) at the
    FALL_NEAREST_NORMALS Script 40 normals nearest it that carry both the 2006-09 and 2009-17 displacements (40_02,
    from the previous run: Script 40 runs after 25), and the TURN (2009-17 rate minus 2006-09 rate). Does the early
    excess follow what the nearest shore did, once distance is allowed for? For a well far inland the 'nearest'
    normal is 1-2 km away, so the within-reach subset (dist < FALL_LOCAL_SHORE_MAX_M) is reported beside all wells."""
    from utils.config import FALL_NEAREST_NORMALS, FALL_LOCAL_SHORE_MAX_M
    if not (paths.OUT_40_NORMALS.exists() and paths.OUT_40_EPOCH_SERIES.exists()):
        return T, []
    N = pd.read_csv(paths.OUT_40_NORMALS).dropna(subset=["common_2006_2009_m", "common_2009_2017_m"])
    Ep = pd.read_csv(paths.OUT_40_EPOCH_SERIES)
    Ep = Ep[Ep["basis"] == "pair_extent"]
    yrs = {(str(a), str(b)): float(y) for a, b, y in zip(Ep["from_epoch"], Ep["to_epoch"], Ep["years"])}
    T = T.copy()
    for w in T.index:
        k = N.assign(d=np.hypot(N["E_osgb"] - dist.at[w, "E"], N["N_osgb"] - dist.at[w, "N"])).nsmallest(FALL_NEAREST_NORMALS, "d")
        T.loc[w, "shore_normal_dist_m"] = k["d"].mean()
        T.loc[w, "shore_rate_2006_2009_m_yr"] = k["common_2006_2009_m"].mean() / yrs[("2006", "2009")]
        T.loc[w, "shore_rate_2009_2017_m_yr"] = k["common_2009_2017_m"].mean() / yrs[("2009", "2017")]
    T["shore_turn_m_yr"] = T["shore_rate_2009_2017_m_yr"] - T["shore_rate_2006_2009_m_yr"]
    rows = []
    for lab, U in (("all", T[~T["degenerate"]]), ("near", T[(~T["degenerate"]) & (T["dist_coast_m"] < FALL_LOCAL_SHORE_MAX_M)])):
        for col, key in (("shore_rate_2006_2009_m_yr", "r0609"), ("shore_turn_m_yr", "turn")):
            r = spearmanr(U["early_excess_m"], U[col], nan_policy="omit")
            rows += [{"Parameter": f"fall_shore_{lab}_rho_{key}", "Well": "", "Era": "", "Value": float(r[0]), "Unit": "rho",
                      "Note": f"25_23 ({__version__}): Spearman, early excess against {col}, {lab} wells (n {len(U)})."},
                     {"Parameter": f"fall_shore_{lab}_rho_{key}_p", "Well": "", "Era": "", "Value": float(r[1]), "Unit": "p",
                      "Note": "its p-value."}]
        o = _ols(U["early_excess_m"], U[["dist_coast_m", "shore_rate_2006_2009_m_yr"]])
        rows += [{"Parameter": f"fall_shore_{lab}_r0609_coef_p", "Well": "", "Era": "", "Value": float(o["p"]["shore_rate_2006_2009_m_yr"]),
                  "Unit": "p", "Note": f"25_23 ({__version__}): the 2006-09 local shore rate with distance in, {lab} wells."},
                 {"Parameter": f"fall_shore_{lab}_n", "Well": "", "Era": "", "Value": float(o["n"]), "Unit": "wells", "Note": "wells in it."}]
    near = T[(~T["degenerate"]) & (T["dist_coast_m"] < FALL_LOCAL_SHORE_MAX_M)]
    rows += [{"Parameter": "fall_shore_near_n_prograding_0609", "Well": "", "Era": "", "Unit": "wells",
              "Value": float((near["shore_rate_2006_2009_m_yr"] < 0).sum()),
              "Note": f"25_23 ({__version__}): within {FALL_LOCAL_SHORE_MAX_M:g} m, wells whose nearest shore built seaward 2006-09."}]
    for w in near.index:
        for col, key in (("shore_rate_2006_2009_m_yr", "0609"), ("shore_rate_2009_2017_m_yr", "0917")):
            rows.append({"Parameter": f"fall_shore_{w}_{key}_m_yr", "Well": w.upper(), "Era": "", "Value": float(near.at[w, col]),
                         "Unit": "m/yr", "Note": f"25_23 ({__version__}): mean retreat at the nearest normals, {key[:2]}-{key[2:]}."})
    return T, rows


def _summer_dry_years(w: str) -> set:
    db = dry_bounds(w)
    return set() if db is None or db.empty else set(db.index[db.index.month.isin(FALL_SUMMER_MONTHS)].year)


def window_sensitivity(T: pd.DataFrame) -> tuple[list[dict], pd.DataFrame]:
    """1.4.0 (Martin, 2026-11-30): the fall re-measured on other comparison windows, both measures, from the free runs
    of the last decompose(). The all-wet windows are derived: the years in FALL_WET_SEARCH_* in which no summer-minimum
    well (all_wet), or at most one (wet_but_one), was dry in a summer month. On the summer minimum a well's own dry
    years are left out of its means. Keys fall_win_{window}_{measure}_*, and fall_dry_summer_wells_{year}."""
    W = wells_frame()
    rows = []

    def add(k, v, unit, note):
        rows.append({"Parameter": f"fall_{k}", "Well": "", "Era": "", "Value": float(v) if pd.notna(v) else np.nan,
                     "Unit": unit, "Note": f"25_29 fall window sensitivity ({__version__}): {note}."})

    smin_wells = [w for w in T.index if pd.notna(T.at[w, "smin_obs_fall_m"])]
    dry = {w: _summer_dry_years(w) for w in T.index}
    count = {y: sum(y in dry[w] for w in smin_wells) for y in range(FALL_DRY_COUNT_YEARS[0], FALL_DRY_COUNT_YEARS[1] + 1)}
    for y, n in count.items():
        add(f"dry_summer_wells_{y}", n, "wells", f"summer-minimum wells with a dry month in {FALL_SUMMER_MONTHS[0]}-{FALL_SUMMER_MONTHS[-1]} of {y}")
    ever = [w for w in smin_wells if dry[w] & set(range(FALL_WET_SEARCH_EARLY[0], FALL_WET_SEARCH_LATE[1] + 1))]
    after = [w for w in ever if dry[w] & set(range(FALL_WET_SEARCH_LATE[0], FALL_WET_SEARCH_LATE[1] + 1))]
    add("smin_n_dry_any", len(ever), "wells", f"summer-minimum wells with a dry summer month {FALL_WET_SEARCH_EARLY[0]}-{FALL_WET_SEARCH_LATE[1]}")
    add("smin_n_dry_late", len(after), "wells", f"of those, dry in a summer of {FALL_WET_SEARCH_LATE[0]}-{FALL_WET_SEARCH_LATE[1]} (after the fall)")
    add("smin_n_dry_late_only", sum(not (dry[w] & set(range(FALL_WET_SEARCH_EARLY[0], FALL_WET_SEARCH_EARLY[1] + 1))) for w in after),
        "wells", "of those, never dry before the fall")

    def wet(span, k):
        return tuple(y for y in range(span[0], span[1] + 1) if count.get(y, 0) <= k)
    wins = [("headline", tuple(range(FALL_EARLY_YEARS[0], FALL_EARLY_YEARS[1] + 1)),
             tuple(range(FALL_LATE_YEARS[0], FALL_LATE_YEARS[1] + 1))),
            ("all_wet", wet(FALL_WET_SEARCH_EARLY, 0), wet(FALL_WET_SEARCH_LATE, 0)),
            ("wet_but_one", wet(FALL_WET_SEARCH_EARLY, 1), wet(FALL_WET_SEARCH_LATE, 1))] + list(FALL_SENSITIVITY_WINDOWS)
    out = []
    for key, early, late in wins:
        for meas, f in (("msl", spring_level), ("smin", summer_min)):
            recs = []
            for w in T.index:
                if w not in LAST_SIMS:
                    continue
                o = f(W[w].dropna())
                h = f(LAST_SIMS[w]).reindex(o.index)
                skip = dry[w] if meas == "smin" else set()
                ey = [y for y in early if y in o.index and y not in skip]
                ly = [y for y in late if y in o.index and y not in skip]
                if len(ey) < FALL_WIN_MIN_EARLY or len(ly) < FALL_WIN_MIN_LATE:
                    continue
                recs.append({"well": w, "dist_coast_m": T.at[w, "dist_coast_m"], "degenerate": bool(T.at[w, "degenerate"]),
                             "obs": o[ey].mean() - o[ly].mean(), "sim": h[ey].mean() - h[ly].mean()})
            D = pd.DataFrame(recs)
            U = D[~D["degenerate"]] if len(D) else D
            res = {"window": key, "measure": meas, "early_years": " ".join(map(str, early)), "late_years": " ".join(map(str, late)),
                   "n_wells": len(D), "n_nondeg": len(U)}
            if len(U) >= 3:
                ols = _ols(U["obs"] - U["sim"], U[["dist_coast_m"]])
                share = 100 * U["sim"].mean() / U["obs"].mean() if U["obs"].mean() > 0 and U["sim"].mean() > 0 else np.nan
                res.update({"obs_mean_m": U["obs"].mean(), "sim_mean_m": U["sim"].mean(), "sim_share_pct": share,
                            "resid_const_m": ols["params"]["const"], "resid_slope_m_per_km": ols["params"]["dist_coast_m"] * 1000,
                            "resid_slope_p": ols["p"]["dist_coast_m"]})
            out.append(res)
            what = "the mean spring level" if meas == "msl" else "the summer minimum"
            span = f"{'/'.join(map(str, early))} v {'/'.join(map(str, late))}"
            for col, unit, note in (("n_nondeg", "wells", "wells, degenerate out"),
                                    ("obs_mean_m", "m", "mean observed fall"), ("sim_mean_m", "m", "mean fall of the free run"),
                                    ("sim_share_pct", "%", "simulated as a share of observed (blank where either is not positive)"),
                                    ("resid_const_m", "m", "unexplained fall at the shoreline"),
                                    ("resid_slope_m_per_km", "m/km", "unexplained fall per km from the shore"),
                                    ("resid_slope_p", "p", "its p-value")):
                add(f"win_{key}_{meas}_{col}", res.get(col, np.nan), unit, f"{note}, {what}, {span}")
    O = pd.DataFrame(out)
    if "resid_const_m" in O:
        add("win_resid_const_min_m", O["resid_const_m"].min(), "m", "smallest unexplained fall at the shoreline over all windows and both measures")
        add("win_resid_const_max_m", O["resid_const_m"].max(), "m", "largest unexplained fall at the shoreline over all windows and both measures")
        add("win_resid_slope_max_m_per_km", O["resid_slope_m_per_km"].max(), "m/km", "least steep decline of the unexplained fall per km, over all windows")
        add("win_resid_slope_p_max", O["resid_slope_p"].max(), "p", "largest p of the distance slope over all windows and both measures")
    return rows, O
