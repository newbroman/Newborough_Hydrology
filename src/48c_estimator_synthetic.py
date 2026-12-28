"""
48c_estimator_synthetic.py - Does the paper's estimator (OLS on the monthly changes) recover beta_3 and the response
time, and does Pastas (levels with an AR(1) noise model)? A synthetic test on the real forcing.

A pipeline step of its own (CLAUDE.md section 1: a new number gets its own pipeline step). Martin's coordinator card
on the Gemini review of PaperM_JoH v1_13, 2026-12-28, Q7: "Add it and build the synthetic test". Registered in the
question register as SQ-08. It runs after Script 48b, whose observed Pastas/fitted-floor offset it reads, at the end
of Phase 19 (tier X, opt-in, as 48b is).

QUESTION
  On the comparison window Pastas fits a beta_3 about 0.82 times the fitted-floor model's and a response time about
  1.24 times as long (Script 48b, pastasrob_cw_ratio_*). Gemini's review (M1) asks whether the paper's estimator is
  biased: regressing the monthly change on last month's level can overstate beta_3 when that level carries reading
  error (errors in variables) and on short records (finite-sample dynamic bias). Here both estimators fit series whose
  coefficients are known, so the bias of each is measured, not argued.

METHOD (every setting in config.ESTSYN_*, fixed on 2026-12-28 before the step was first run)
  Generating model: the fitted-floor model (Model B) itself,
      h(t) = h(t-1) + alpha + beta_1 P(t - lag) - beta_2 PET(t) - beta_3 (D + h(t-1)) + e(t),
  D = DRAINAGE_DATUM, on the real monthly RAF Valley rainfall and Thornthwaite PET from December 1930 (the one missing
  month, 1941-06, filled with its calendar-month mean, as Script 48b fills it), started at the model's own level.
  - beta_3 takes the ESTSYN_BETA3_PCTLS percentiles of the comparison-window Model B beta_3 over the identified
    reference wells (03_15: beta_3 > 0, p < 0.05, response time under half the months fitted); beta_1 and beta_2 are
    those wells' medians; alpha = beta_3 (D - z), z their median implied floor, so every set has the same floor.
  - e(t), the model error, is AR(1): e(t) = phi e(t-1) + eta(t). phi and the spread of e are the medians, over the
    same wells, of the lag-1 autocorrelation and the standard deviation of their own comparison-window OLS residuals,
    the reading noise's share of that spread (2 x its variance, a difference of two readings) taken out.
  - a reading is the level plus N(0, ESTSYN_READ_SD_M), rounded to ESTSYN_READ_ROUND_M.
  - each record ends at REFERENCE_CUTOFF_DATE; its length L is counted in monthly changes (L + 1 readings), as Script
    50a counts RECLEN_LENGTHS_MONTHS: ESTSYN_LENGTHS_MONTHS and the full record (RECORD_FIT_START onward). One
    realisation serves every length, so the shorter records are the ends of the longer ones, as in Script 50a.
  - ESTSYN_N_REPS realisations per beta_3, seeded from numpy SeedSequence(ESTSYN_SEED).
  Estimators:
  - OLS on the monthly changes: fit_ssm(intercept=True) on build_ssm_frame of the readings at DRAINAGE_DATUM, as
    Script 50a fits a record (MODEL_B_BETA3_MIN bound inside; a fit held at it is flagged).
  - Pastas: Script 48's fit_pastas with the AR(1) noise model on the same readings (stamped at month end), the daily
    stresses spread from the same monthly forcing; beta_3 = 1 - exp(-1/a). Script 48's identification flag is kept.
  Bias: recovered / true, for beta_3 and for the response time (-1 / ln(1 - beta_3)), median and quartiles over the
  replicates; Pastas / OLS paired by replicate.
  MATERIALITY (config): an estimator is BIASED at a length if its median ratio departs from 1 by more than
  ESTSYN_BIAS_TOL. ATTRIBUTION: on the median beta_3 at LCSC_DATA_LIMIT months, the share of the observed offset that
  the synthetic Pastas/OLS ratio reproduces, (1 - r_syn) / (1 - r_obs), r_obs = 48b's pastasrob_cw_ratio_beta_3_median:
  >= ESTSYN_EXPLAIN_MOST "explains most of it"; >= ESTSYN_EXPLAIN_PART "explains part of it"; else "does not explain it".

LIMITS
  The records are complete (no gaps, no dry months), and the generating model is the fitted-floor model, so the test
  measures each estimator on the model the paper fits. It does not say which model the dunes follow.

OUTPUTS (outputs/48c_estimator_synthetic/)
  48c_01_estimator_runs.csv      one row per beta_3 x replicate x length: true and recovered values, both estimators
  48c_02_estimator_summary.csv   beta_3 x length x estimator: median and quartiles of the ratios
  48c_03_estimator_bias.png      the median ratios against record length
  48c_report_numbers.csv         the estsyn_* keys
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-28 (changelog 2026-12-28a; Martin's coordinator card on the Gemini review of PaperM_JoH v1_13, Q7: "Add it and build the synthetic test"). First issue.

import argparse
import importlib.util
import multiprocessing as mp
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config                                      # noqa: E402
from utils.paths import (                                     # noqa: E402
    DIR_48C, OUT_48C_REPORT_NUMBERS, OUT_48C_RUNS, OUT_48C_SUMMARY, OUT_48C_FIG,
    INT_CLIMATE, INT_WELLS_CLEAN, OUT_03_PER_WELL_WINDOW_SENS, OUT_48B_REPORT_NUMBERS,
)
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.model_utils import build_ssm_frame, fit_ssm        # noqa: E402
from utils.pastas_utils import spread_daily                   # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, warn, saved, result  # noqa: E402

D = float(config.DRAINAGE_DATUM)
LAG = int(config.HEADLINE_LAG)
CW = int(config.LCSC_DATA_LIMIT)
TOL = float(config.ESTSYN_BIAS_TOL)
ESTS = ("ols", "pastas")
EST_LABEL = {"ols": "OLS on monthly changes (the paper's estimator)", "pastas": "Pastas, levels + AR(1) noise"}

_G: dict = {}            # read-only state for the worker processes (filled before the pool forks)


# ── inputs ───────────────────────────────────────────────────────────────────
def load_script(fname: str, alias: str):
    """Import a numbered pipeline script read-only (its functions, never its main)."""
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def filled_climate(cl: pd.DataFrame):
    """The monthly climate with its gap months filled by the calendar-month mean (as Script 48b's filled_climate)."""
    c = cl[["P_m", "PET"]].apply(pd.to_numeric, errors="coerce")
    full = pd.date_range(c.index.min(), c.index.max(), freq="MS")
    c = c.reindex(full)
    miss = c.index[c.isna().any(axis=1)]
    clim = c.groupby(c.index.month).mean()
    for t in miss:
        c.loc[t] = clim.loc[t.month].values
    return c, list(miss)


def efold(b3):
    b3 = np.asarray(b3, dtype=float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where((b3 > 0) & (b3 < 1), -1.0 / np.log1p(-np.where((b3 > 0) & (b3 < 1), b3, 0.5)), np.nan)


def identified_wells() -> pd.DataFrame:
    """The comparison-window Model B fits (03_15) at the identified reference wells: beta_3 > 0, p < 0.05 and a
    response time under PASTAS_IDENT_EFOLD_WINDOW_FRAC of the months fitted (reclen_common.describe's rule)."""
    ws = pd.read_csv(OUT_03_PER_WELL_WINDOW_SENS)
    cw = ws[ws["basis"] == "comparison_window"].copy()
    b3 = pd.to_numeric(cw["beta_3_drainage"], errors="coerce")
    ok = (b3 > 0) & (pd.to_numeric(cw["pvalue_beta_3"], errors="coerce") < 0.05)
    ok &= pd.Series(efold(b3), index=cw.index) < config.PASTAS_IDENT_EFOLD_WINDOW_FRAC * pd.to_numeric(cw["n"])
    return cw[ok].copy()


def residual_noise(cw: pd.DataFrame) -> pd.DataFrame:
    """Each identified well's own comparison-window OLS residuals (Model B, the readings as fitted, no censoring):
    their standard deviation and lag-1 autocorrelation over consecutive months."""
    lev = pd.read_csv(INT_WELLS_CLEAN, index_col=0)
    lev.index = pd.to_datetime(lev.index)
    lev = lev[lev.index >= pd.Timestamp(config.RECORD_FIT_START)]
    cl = pd.read_csv(INT_CLIMATE, index_col=0)
    cl.index = pd.to_datetime(cl.index)
    cols = {normalize_well_name(c): c for c in lev.columns}
    rows = []
    for w in cw["Name_Original"]:
        c = cols.get(normalize_well_name(w))
        if c is None:
            continue
        fr = build_ssm_frame(lev[c], cl, lag=LAG, window=CW, drainage_datum=D)
        fit = fit_ssm(pre_built_frame=fr, intercept=True, min_obs=config.RECLEN_MIN_FIT_MONTHS, start=None)
        if fit is None:
            continue
        r = pd.Series(np.asarray(fit["resid"], dtype=float), index=pd.DatetimeIndex(fit["resid"].index))
        nxt = r.reindex(r.index + pd.offsets.MonthBegin(1))
        pair = pd.DataFrame({"a": r.values, "b": nxt.values}).dropna()
        rows.append({"well": w, "n": len(r), "resid_sd_m": float(np.std(r.values, ddof=4)),
                     "resid_ar1": float(np.corrcoef(pair["a"], pair["b"])[0, 1]) if len(pair) > 10 else np.nan})
    return pd.DataFrame(rows)


# ── one realisation, fitted at every length ─────────────────────────────────
def _readings(rng, h: np.ndarray) -> np.ndarray:
    r = h + rng.normal(0.0, config.ESTSYN_READ_SD_M, size=len(h))
    q = config.ESTSYN_READ_ROUND_M
    return np.round(r / q) * q


def _one(job):
    """job = (beta-set index, replicate, seed). Returns one row per length."""
    k, rep, seed = job
    g = _G
    ps, s48 = g["ps"], g["s48"]
    b1, b2, b3, a = g["sets"][k]
    phi, sig_eta = g["phi"], g["sig_eta"]
    rng = np.random.default_rng(seed)
    P = g["clim"]["P_m"].to_numpy()
    E = g["clim"]["PET"].to_numpy()
    n = len(P)
    eta = rng.normal(0.0, sig_eta, size=n)
    e = np.zeros(n)
    e[0] = rng.normal(0.0, sig_eta / np.sqrt(1.0 - phi ** 2))
    for t in range(1, n):
        e[t] = phi * e[t - 1] + eta[t]
    Pl = np.concatenate([np.full(LAG, np.nan), P[:-LAG]]) if LAG else P
    h = np.empty(n)
    h[0] = -(D - a / b3)
    for t in range(1, n):
        pt = Pl[t] if np.isfinite(Pl[t]) else P[t]
        h[t] = h[t - 1] + a + b1 * pt - b2 * E[t] - b3 * (D + h[t - 1]) + e[t]
    y = pd.Series(_readings(rng, h), index=g["clim"].index)
    end = g["end_pos"]
    out = []
    for L in g["lengths"]:
        obs = y.iloc[end - L:end + 1]                       # L + 1 readings, L monthly changes
        row = {"beta_set": k, "beta3_pctl": g["pctls"][k], "rep": rep, "L": L,
               "beta_1_true": b1, "beta_2_true": b2, "beta_3_true": b3, "alpha_true": a,
               "efold_true": float(efold(b3))}
        try:
            fr = build_ssm_frame(obs, g["clim"], lag=LAG, drainage_datum=D)
            f = fit_ssm(pre_built_frame=fr, intercept=True, min_obs=config.RECLEN_MIN_FIT_MONTHS, start=None)
        except Exception:
            f = None
        row["ols_n"] = int(f["n"]) if f else 0
        row["ols_beta_3"] = float(f["beta_3_drainage"]) if f else np.nan
        row["ols_beta_1"] = float(f["beta_1_recharge"]) if f else np.nan
        row["ols_bound"] = bool(f.get("beta_3_bound_binds", False)) if f else False
        H = obs.copy()
        H.index = H.index + pd.offsets.MonthEnd(0)
        try:
            r = s48.fit_pastas(ps, H, g["Pd"], g["Ed"], f"syn_{k}_{rep}_{L}", noise=True)
            row["pastas_beta_3"] = float(r["beta_3_drainage"])
            row["pastas_beta_1"] = float(r["beta_1_recharge"])
            rel = r["efold_months_se"] / r["efold_months"] if r["efold_months"] > 0 else np.inf
            row["pastas_identified"] = bool(r["efold_months"] <= config.PASTAS_IDENT_EFOLD_WINDOW_FRAC * r["n_obs"]
                                            and rel <= config.PASTAS_IDENT_MAX_REL_SE)
        except Exception:
            row["pastas_beta_3"] = np.nan
            row["pastas_beta_1"] = np.nan
            row["pastas_identified"] = False
        for est in ESTS:
            row[f"{est}_efold"] = float(efold(row[f"{est}_beta_3"]))
            row[f"{est}_ratio_beta_3"] = row[f"{est}_beta_3"] / b3
            row[f"{est}_ratio_efold"] = row[f"{est}_efold"] / row["efold_true"]
        row["pastas_over_ols_beta_3"] = row["pastas_beta_3"] / row["ols_beta_3"]
        row["pastas_over_ols_efold"] = row["pastas_efold"] / row["ols_efold"]
        out.append(row)
    return out


# ── summary ──────────────────────────────────────────────────────────────────
def summarise(runs: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for (k, L), g in runs.groupby(["beta_set", "L"]):
        base = {"beta_set": k, "beta3_pctl": g["beta3_pctl"].iloc[0], "beta_3_true": g["beta_3_true"].iloc[0],
                "efold_true": g["efold_true"].iloc[0], "L": L}
        for est in ESTS + ("pastas_over_ols",):
            for q in ("beta_3", "efold"):
                col = f"{est}_ratio_{q}" if est != "pastas_over_ols" else f"pastas_over_ols_{q}"
                v = g[col].replace([np.inf, -np.inf], np.nan).dropna()
                med = float(v.median()) if len(v) else np.nan
                rows.append({**base, "estimator": est, "quantity": q, "n": len(v), "median": med,
                             "p25": float(v.quantile(0.25)) if len(v) else np.nan,
                             "p75": float(v.quantile(0.75)) if len(v) else np.nan,
                             "biased": (bool(np.isfinite(med) and abs(med - 1.0) > TOL) if est in ESTS else "")})
    return pd.DataFrame(rows)


def unbiased_from(sm: pd.DataFrame, est: str, q: str, lengths) -> float:
    """The shortest length from which the estimator is unbiased (|median ratio - 1| <= TOL) at every beta_3 set, at
    that length and every longer one; NaN if it is biased at the longest."""
    s = sm[(sm["estimator"] == est) & (sm["quantity"] == q)]
    best = np.nan
    for L in sorted(lengths, reverse=True):
        if not bool(s[s["L"] == L]["biased"].astype(bool).any()):
            best = float(L)
        else:
            break
    return best


def plot(sm: pd.DataFrame, mid: int) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    apply_house_style()
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), sharex=True)
    cols = {"ols": "#1f7a4d", "pastas": "#8a3ffc"}
    for ax, q, lab in zip(axes, ("beta_3", "efold"), ("β₃ recovered / true", "response time recovered / true")):
        ax.axhspan(1 - TOL, 1 + TOL, color="#dddddd", alpha=0.6, lw=0, zorder=0)
        ax.axhline(1.0, color="#666666", lw=0.7)
        for est in ESTS:
            for k, g in sm[(sm["estimator"] == est) & (sm["quantity"] == q)].groupby("beta_set"):
                g = g.sort_values("L")
                ax.plot(g["L"], g["median"], color=cols[est], lw=1.6 if k == mid else 0.6,
                        alpha=1.0 if k == mid else 0.5, marker="o" if k == mid else None, ms=3)
                if k == mid:
                    ax.fill_between(g["L"], g["p25"], g["p75"], color=cols[est], alpha=0.12, lw=0)
        ax.set_xscale("log")
        ticks = sorted(sm["L"].unique())
        ax.set_xticks(ticks)
        ax.set_xticklabels([str(int(t)) for t in ticks], fontsize=6.5)
        ax.minorticks_off()
        ax.set_xlabel("record length (monthly changes)", fontsize=8)
        ax.set_ylabel(lab, fontsize=8)
        ax.tick_params(axis="y", labelsize=7)
        ax.grid(True, ls="--", alpha=0.4, lw=0.5)
    hs = [Line2D([0], [0], color=cols[e], lw=1.6, marker="o", ms=3) for e in ESTS]
    fig.legend(hs, [EST_LABEL[e] for e in ESTS], loc="lower center", ncol=2, frameon=False, fontsize=7.5)
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    render_figure(fig, OUT_48C_FIG)
    plt.close(fig)


# ── the step ─────────────────────────────────────────────────────────────────
def main(no_fig: bool = False, reps: int | None = None) -> int:
    banner("48c", "The estimator synthetic test: OLS on monthly changes against Pastas levels + AR(1)", version=__version__)
    try:
        import pastas as ps
    except ImportError:
        warn("48c skipped: pastas is not importable - install it in the venv (requirements.txt)")
        return 0
    ps.set_log_level("ERROR")
    DIR_48C.mkdir(parents=True, exist_ok=True)
    s48 = load_script("48_pastas_crosscheck.py", "_s48_for_48c")

    phase(1, "The generating coefficients and the model error, from the identified reference wells")
    cw = identified_wells()
    pctls = tuple(config.ESTSYN_BETA3_PCTLS)
    b3s = [float(np.percentile(cw["beta_3_drainage"], p)) for p in pctls]
    b1 = float(cw["beta_1_recharge"].median())
    b2 = float(cw["beta_2_atmospheric_draw"].median())
    z = float(pd.to_numeric(cw["implied_datum_m"], errors="coerce").median())
    sets = [(b1, b2, b3, b3 * (D - z)) for b3 in b3s]
    rn = residual_noise(cw)
    sd_r = float(rn["resid_sd_m"].median())
    phi = float(rn["resid_ar1"].median())
    read_var = config.ESTSYN_READ_SD_M ** 2 + config.ESTSYN_READ_ROUND_M ** 2 / 12.0
    sd_e = float(np.sqrt(max(sd_r ** 2 - 2.0 * read_var, (0.5 * sd_r) ** 2)))
    sig_eta = sd_e * np.sqrt(1.0 - phi ** 2)
    info(f"{len(cw)} identified wells; beta_1 {b1:.3f}, beta_2 {b2:.3f}, implied floor {z:.2f} m; beta_3 at "
         + ", ".join(f"p{p} {v:.4f}" for p, v in zip(pctls, b3s)))
    info(f"model error: residual SD {sd_r:.4f} m (median over {len(rn)} wells), lag-1 autocorrelation {phi:.3f}; "
         f"AR(1) error SD {sd_e:.4f} m, innovation SD {sig_eta:.4f} m; reading noise SD "
         f"{config.ESTSYN_READ_SD_M:g} m, rounded to {config.ESTSYN_READ_ROUND_M:g} m")

    cl = pd.read_csv(INT_CLIMATE, index_col=0)
    cl.index = pd.to_datetime(cl.index)
    clim, miss = filled_climate(cl)
    Pd, Ed = spread_daily(clim, clim.index[0])
    end_pos = int(clim.index.get_loc(pd.Timestamp(config.REFERENCE_CUTOFF_DATE)))
    full_L = len(pd.date_range(config.RECORD_FIT_START, config.REFERENCE_CUTOFF_DATE, freq="MS")) - 1
    lengths = tuple(sorted(set(int(x) for x in config.ESTSYN_LENGTHS_MONTHS) | {full_L}))
    n_reps = int(reps or config.ESTSYN_N_REPS)
    info(f"forcing {clim.index[0]:%Y-%m} to {clim.index[-1]:%Y-%m} (filled: {', '.join(f'{t:%Y-%m}' for t in miss) or 'none'}); "
         f"records end {config.REFERENCE_CUTOFF_DATE[:7]}; lengths {', '.join(map(str, lengths))}; {n_reps} replicates")

    phase(2, f"{len(sets)} x {n_reps} realisations, each fitted at {len(lengths)} lengths by both estimators")
    _G.update(ps=ps, s48=s48, sets=sets, pctls=pctls, phi=phi, sig_eta=sig_eta, clim=clim, Pd=Pd, Ed=Ed,
              end_pos=end_pos, lengths=lengths)
    seeds = np.random.SeedSequence(config.ESTSYN_SEED).generate_state(len(sets) * n_reps)
    jobs = [(k, r, int(seeds[k * n_reps + r])) for k in range(len(sets)) for r in range(n_reps)]
    workers = max(1, min(int(os.environ.get("NRG_WORKERS", os.cpu_count() or 1)), 8))
    rows = []
    tick = max(1, len(jobs) // 10)
    if workers > 1:
        with mp.get_context("fork").Pool(workers) as pool:
            for i, out in enumerate(pool.imap(_one, jobs, chunksize=4), 1):
                rows.extend(out)
                if i % tick == 0:
                    step(f"{i}/{len(jobs)} realisations")
    else:
        for i, j in enumerate(jobs, 1):
            rows.extend(_one(j))
            if i % tick == 0:
                step(f"{i}/{len(jobs)} realisations")
    runs = pd.DataFrame(rows).sort_values(["beta_set", "rep", "L"]).reset_index(drop=True)
    runs.to_csv(OUT_48C_RUNS, index=False, float_format="%.6g"); saved(f"{OUT_48C_RUNS.name} ({len(runs)} rows)")
    sm = summarise(runs)
    sm.to_csv(OUT_48C_SUMMARY, index=False, float_format="%.6g"); saved(f"{OUT_48C_SUMMARY.name} ({len(sm)} rows)")
    mid = pctls.index(50) if 50 in pctls else len(pctls) // 2
    if not no_fig:
        plot(sm, mid); saved(OUT_48C_FIG.name)

    phase(3, "Report numbers and the verdict")
    rr = ReportNumbers()
    rr.add("estsyn_n_reps", n_reps, unit="count", note="replicates per beta_3 set (config.ESTSYN_N_REPS)")
    rr.add("estsyn_n_beta_sets", len(sets), unit="count", note="beta_3 values simulated (config.ESTSYN_BETA3_PCTLS)")
    rr.add("estsyn_n_wells_identified", len(cw), unit="count",
           note="identified reference wells whose comparison-window Model B fits set the generating coefficients")
    rr.add("estsyn_n_wells_noise", len(rn), unit="count", note="wells whose own OLS residuals set the model error")
    for p, v in zip(pctls, b3s):
        rr.add(f"estsyn_beta3_true_p{p}", v, unit="per month", note=f"generating beta_3: {p}th percentile over the identified wells")
        rr.add(f"estsyn_efold_true_p{p}", float(efold(v)), unit="months", note="its response time, -1/ln(1 - beta_3)")
    rr.add("estsyn_beta1_true", b1, unit="", note="generating beta_1: median over the identified wells")
    rr.add("estsyn_beta2_true", b2, unit="", note="generating beta_2: median over the identified wells")
    rr.add("estsyn_floor_true_m", z, unit="m", note="the generating sets' implied floor: median over the identified wells")
    rr.add("estsyn_resid_sd_m", sd_r, unit="m", note="median SD of the identified wells' comparison-window OLS residuals")
    rr.add("estsyn_resid_ar1", phi, unit="", note="median lag-1 autocorrelation of those residuals: the model error's phi")
    rr.add("estsyn_model_error_sd_m", sd_e, unit="m", note="the AR(1) model error's SD, the reading noise's share taken out")
    rr.add("estsyn_read_sd_m", config.ESTSYN_READ_SD_M, unit="m", note="reading noise SD (config.ESTSYN_READ_SD_M)")
    rr.add("estsyn_read_round_m", config.ESTSYN_READ_ROUND_M, unit="m", note="readings rounded to this (config)")
    rr.add("estsyn_L_min", min(lengths), unit="months", note="shortest record, in monthly changes")
    rr.add("estsyn_L_max", max(lengths), unit="months", note="the full record, RECORD_FIT_START to the cutoff, in monthly changes")
    rr.add("estsyn_L_cw", CW, unit="months", note="the comparison window (LCSC_DATA_LIMIT)")
    rr.add("estsyn_bias_tol", TOL, unit="", note="config.ESTSYN_BIAS_TOL: biased beyond this departure of the median ratio from 1")
    rr.add("estsyn_bias_tol_pct", 100.0 * TOL, unit="%", note="the same, as a percentage")
    m = sm.set_index(["estimator", "quantity", "beta_set", "L"])
    n_cells = len(sets) * len(lengths)
    rr.add("estsyn_n_cells", n_cells, unit="count", note="beta_3 sets x lengths")
    for est in ESTS + ("pastas_over_ols",):
        for q in ("beta_3", "efold"):
            for L in lengths:
                tag = f"L{L}" if L != full_L else "Lfull"
                v = float(m.loc[(est, q, mid, L), "median"])
                rr.add(f"estsyn_{est}_ratio_{q}_median_{tag}_p50", v, unit="",
                       note=f"{est}: median over replicates of recovered/true {q} (Pastas/OLS for pastas_over_ols), "
                            f"median beta_3, {L} monthly changes")
                allk = [float(m.loc[(est, q, k, L), "median"]) for k in range(len(sets))]
                rr.add(f"estsyn_{est}_ratio_{q}_min_{tag}", min(allk), unit="",
                       note=f"lowest such median over the {len(sets)} beta_3 sets, {L} months")
                rr.add(f"estsyn_{est}_ratio_{q}_max_{tag}", max(allk), unit="",
                       note=f"highest such median over the {len(sets)} beta_3 sets, {L} months")
            if est in ESTS:
                s = sm[(sm["estimator"] == est) & (sm["quantity"] == q)]
                rr.add(f"estsyn_{est}_n_cells_biased_{q}", int(s["biased"].astype(bool).sum()), unit="count",
                       note=f"beta_3 set x length cells (of {n_cells}) where {est}'s median {q} ratio departs from 1 by more than {TOL:g}")
                rr.add(f"estsyn_{est}_unbiased_from_L_{q}", unbiased_from(sm, est, q, lengths), unit="months",
                       note=f"shortest length from which {est} is unbiased in {q} at every beta_3 set, at it and every longer length (NaN: biased at the longest)")
                for p_tag, L in (("cw", CW), ("full", full_L), (f"L{min(lengths)}", min(lengths))):
                    v = float(m.loc[(est, q, mid, L), "median"])
                    rr.add(f"estsyn_{est}_{q}_bias_pct_{p_tag}_p50", 100.0 * (v - 1.0), unit="%",
                           note=f"{est}'s bias in {q}, median beta_3, {L} monthly changes: 100 x (median ratio - 1)")
                    rr.add(f"estsyn_{est}_{q}_biased_{p_tag}_p50", "biased" if abs(v - 1.0) > TOL else "not biased",
                           unit="text", note=f"the materiality rule (tolerance {TOL:g}), median beta_3, {L} monthly changes")
    ols_bound = runs.groupby("L")["ols_bound"].mean()
    rr.add(f"estsyn_ols_bound_share_L{min(lengths)}", float(ols_bound.get(min(lengths), np.nan)), unit="",
           note="share of OLS fits at the shortest length held at MODEL_B_BETA3_MIN")
    rr.add("estsyn_pastas_identified_share_cw_p50",
           float(runs[(runs["L"] == CW) & (runs["beta_set"] == mid)]["pastas_identified"].mean()),
           unit="", note="share of Pastas fits identified (Script 48's rule), median beta_3, comparison window")
    r_obs = np.nan
    if OUT_48B_REPORT_NUMBERS.exists():
        _b = pd.read_csv(OUT_48B_REPORT_NUMBERS).set_index("Parameter")["Value"]
        r_obs = float(pd.to_numeric(_b.get("pastasrob_cw_ratio_beta_3_median"), errors="coerce"))
    r_syn = float(m.loc[("pastas_over_ols", "beta_3", mid, CW), "median"])
    share = (1.0 - r_syn) / (1.0 - r_obs) if (np.isfinite(r_obs) and r_obs != 1) else np.nan
    verdict = (("explains most of it" if share >= config.ESTSYN_EXPLAIN_MOST else
                "explains part of it" if share >= config.ESTSYN_EXPLAIN_PART else "does not explain it")
               if np.isfinite(share) else "not assessed (Script 48b's ratio missing)")
    rr.add("estsyn_obs_ratio_beta_3_cw", r_obs, unit="", note="observed Pastas/fitted-floor beta_3, comparison window (Script 48b)")
    rr.add("estsyn_syn_ratio_beta_3_cw", r_syn, unit="", note="synthetic Pastas/OLS beta_3, median beta_3, comparison window")
    rr.add("estsyn_share_of_offset_explained", share, unit="", note="(1 - synthetic ratio) / (1 - observed ratio)")
    rr.add("estsyn_share_of_offset_explained_pct", 100.0 * share if np.isfinite(share) else np.nan, unit="%",
           note="the same, as a percentage")
    rr.add("estsyn_verdict", verdict, unit="text",
           note=f"config.ESTSYN_EXPLAIN_MOST {config.ESTSYN_EXPLAIN_MOST:g} / ESTSYN_EXPLAIN_PART {config.ESTSYN_EXPLAIN_PART:g}, fixed before the run")
    rr.add("estsyn_pastas_version", ps.__version__, unit="text", note="Pastas used")
    rr.save(OUT_48C_REPORT_NUMBERS); saved(f"{OUT_48C_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    for est in ESTS:
        result(EST_LABEL[est], ", ".join(
            f"L{L}: beta_3 x{float(m.loc[(est, 'beta_3', mid, L), 'median']):.3f}, "
            f"response x{float(m.loc[(est, 'efold', mid, L), 'median']):.3f}" for L in (min(lengths), CW, full_L)))
    result("Pastas / OLS, comparison window", f"beta_3 x{r_syn:.3f} against observed x{r_obs:.3f}: share {share:.2f} -> {verdict}")
    done("48c")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The estimator synthetic test (OLS on monthly changes against Pastas)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    ap.add_argument("--reps", type=int, default=None, help="replicates per set (default config.ESTSYN_N_REPS); for a trial only")
    args = ap.parse_args()
    raise SystemExit(main(no_fig=args.no_fig, reps=args.reps))
