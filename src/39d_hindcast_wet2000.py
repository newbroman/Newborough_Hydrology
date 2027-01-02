"""
39d_hindcast_wet2000.py - Did the wet run of 1998-2002 leave water in a slow store that held 2005 up?
=====================================================================================================

A pipeline step of its own (CLAUDE.md section 1: a new number gets its own pipeline step). Registered first in the
question register as SQ-13, the rule written there before the step was first run. Martin, NRG coordinator chat,
2026-12-29: "I believe there was exceptionally heavy rainfall in 2000." then "yes, register the 2000 rainfall test and
build it". It runs after Scripts 39, 39b and 39c, whose functions and outputs it reads (tier X, opt-in, as they are).

QUESTION
  Run freely from 1930 on its comparison-window coefficients, the fitted-floor model is too low over 2005-09 at the
  median open-ground well (Script 39b, hc0509_1930_open_bias_m_median_B) and its annual error shrinks every year from
  2005 to 2009 (Script 39c, extremes_b_error_m_2005.._2009): an offset draining away. Valley rainfall was high through
  1998-2002 and exceptional in 2000; there are no dipwell readings 1997-2004. Does a slow store, its time scale FIXED
  IN ADVANCE and its gain set WITHOUT 2005-09, recharged by those wet years and added to the fitted-floor run,
  reproduce the 2005 offset and its decay, without spoiling 1989-96 and the modern record? A question for Paper 1.

WHY SQ-12 DID NOT ANSWER IT
  Script 39c fitted Script 50d's slow store on the 2018-26 comparison window, which holds no year like 2000: its share
  went to about zero and, where identified, its time scale sat on a TWO_STORE_SLOW_BOUNDS_DAYS bound. Here nothing is
  fitted on the modern record: the time scale is fixed and the gain is set on the other extreme, 1989-96.

NOT REPEATED (SQ-13): evaporation (D-273); storms, surges and sea level (Script 40 phase 10, D-353); the 2009-10 fall
  decomposition (Script 25); the centroid two-store test (D-231); the early excess as a dated transient (D-232).

METHOD (Scripts 39, 39b and 39c imported, never copied; the rule in config.WET2000_* and the register, SQ-13)
  * Wells: as Script 39c - Script 39's open-ground wells for 1989-96, Script 39b's for 2005-09.
  * The store, per well: S(t) = a S(t-1) + (1-a) F(t), F = beta_1 P - beta_2 PET (the well's own fitted-floor forcing),
    a = exp(-1/(12 tau)), started at the climate record's mean F. Added to the fitted-floor run from 1930
    (hindcast_utils.hindcast_well, unchanged): h = h_B + (g / beta_3) (S - mean of S over the comparison window), so
    the store adds nothing on average over the window the floor is fitted on. g is dimensionless (the store's long-run
    response as a multiple of the fitted floor's own) and one value for every well.
  * tau in WET2000_TAU_YEARS, fixed in advance. For each tau, g is the value on 0..WET2000_GAIN_MAX by
    WET2000_GAIN_STEP that brings the open-ground median 1989-96 bias closest to zero (ties to the smaller g).
  * Scores, with g: L, the 2005-09 open-ground median bias; D, the least-squares slope of Script 39c's annual error over
    the scored years of 2005-2009, times four; guards: the 1989-96 median RMSE, Script 39's modern spans (largest
    |bias|), and the median RMSE at the 2005-09 wells over RECORD_FIT_START..REFERENCE_CUTOFF_DATE (filled months not
    scored, D-387).
  * Reproduction check: with g = 0 every fitted-floor bias and median (Scripts 39, 39b), the 2005-09 annual errors
    (Script 39c) and the modern spans' range (Script 39) must be reproduced, or the step stops.
  * Verdict: the register's wording, in its order (verdict()).

OUTPUTS (outputs/39d_hindcast_wet2000/, paths.DIR_39D; --out writes elsewhere, for a trial)
  39d_01_wet2000_per_tau.csv    one row per tau: g (1989-96), g that 2005-09 alone would ask for, L, D, the guards, flags
  39d_02_wet2000_per_well.csv   one row per well x period x tau (and the fitted floor): n read, bias, RMSE
  39d_03_wet2000_per_year.csv   one row per calendar year 1989-2009: annual error (fitted floor and each tau), the
                                store's term at the median well (gap years included), Valley calendar-year rainfall
  39d_04_wet2000.png            the 2005-09 annual error, fitted floor against each tau, and the store through the gap
  39d_report_numbers.csv        the wet2000_* keys
"""
from __future__ import annotations

__version__ = "1.1.2"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30b; D-393, D-397): chart labels say "balance-level model" (was "fitted-floor model"). Labels only; no value moves. Was "1.1.0"  # 2026-12-30 (changelog 2026-12-29e; Martin 2026-12-29: "98 to 2000 was actually quite wet, and that's where the decline is coming from"): wet2000_net_* keys, the rainfall less PET of 1998-2000 and its rank. Additive; no score moves. Was "1.0.0"  # Hollingham (2026) - 2026-12-29 (changelog 2026-12-29c; SQ-13; Martin, NRG coordinator chat: "yes, register the 2000 rainfall test and build it"). First issue.

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402
import matplotlib                                             # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                               # noqa: E402
from scipy.signal import lfilter                              # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.paths import (DIR_39D, OUT_39D_REPORT_NUMBERS, OUT_39D_PER_TAU, OUT_39D_PER_WELL,  # noqa: E402
                         OUT_39D_PER_YEAR, OUT_39D_FIG)
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import hindcast_well, equilibrium_depth, load_ccw  # noqa: E402
from utils.model_utils import drop_filled                     # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, warn, note, saved, result  # noqa: E402

# The rule (config.WET2000_*, fixed in the question register, SQ-13, before the first run)
WET2000_TAU_YEARS = config.WET2000_TAU_YEARS
WET2000_GAIN_STEP = config.WET2000_GAIN_STEP
WET2000_GAIN_MAX = config.WET2000_GAIN_MAX
WET2000_TOL_M = config.WET2000_TOL_M
WET2000_DECAY_YEARS = config.WET2000_DECAY_YEARS
WET2000_GAP_YEARS = config.WET2000_GAP_YEARS
WET2000_CONTEXT_YEARS = config.WET2000_CONTEXT_YEARS

SCRIPT_ID = "39d"
PERIODS = ("8996", "0509")
PLABEL = {"8996": "1989\u201396", "0509": "2005\u201309"}
GREEN = "#1f7a4d"
GREY = "#6e6e6e"
DECAY_SPAN_YEARS = WET2000_DECAY_YEARS[1] - WET2000_DECAY_YEARS[0]
MATCH_TOL_SPAN = 1e-9   # the modern spans' range, recomputed with g = 0, must equal Script 39's keys to this


def load_script(fname: str, alias: str):
    """Import a numbered pipeline script read-only (its functions, never its main), as Scripts 39b, 39c and 48b do."""
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def gain_grid() -> np.ndarray:
    n = int(round(WET2000_GAIN_MAX / WET2000_GAIN_STEP))
    return np.round(np.arange(n + 1) * WET2000_GAIN_STEP, 10)


def unit_store(cl: pd.DataFrame, betas: tuple, tau_years: float) -> pd.Series:
    """The store's term with g = 1 over the whole climate record: (S - mean of S over the comparison window) / beta_3,
    S the exponential reservoir of the well's own fitted-floor forcing F = beta_1 P - beta_2 PET, started at mean F."""
    b1, b2, b3 = betas
    f = b1 * cl["P_m"].to_numpy(float) - b2 * cl["PET"].to_numpy(float)
    a = float(np.exp(-1.0 / (12.0 * tau_years)))
    s, _ = lfilter([1.0 - a], [1.0, -a], f, zi=[a * float(f.mean())])
    s = pd.Series(s, index=cl.index)
    centre = s.loc[pd.Timestamp(config.COMPARISON_WINDOW_START):pd.Timestamp(config.REFERENCE_CUTOFF_DATE)].mean()
    return (s - float(centre)) / b3


def ols_change(years, err) -> float:
    """The least-squares slope of the annual error on the year, times DECAY_SPAN_YEARS: the change 2005 -> 2009 (m)."""
    x, y = np.asarray(years, float), np.asarray(err, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < config.EXTREMES_MIN_YEARS_PER_PERIOD:
        return np.nan
    return float(np.polyfit(x[ok], y[ok], 1)[0] * DECAY_SPAN_YEARS)


def annual_errors(errs: dict, years) -> pd.DataFrame:
    """Script 39c's annual error (its rule, its constants): per calendar year, the median over the wells with at least
    EXTREMES_MIN_MONTHS_PER_YEAR read months of each well's mean error; scored with at least EXTREMES_MIN_WELLS."""
    rows = []
    for y in years:
        per = [float(e[e.index.year == y].mean()) for e in errs.values()
               if (e.index.year == y).sum() >= config.EXTREMES_MIN_MONTHS_PER_YEAR]
        rows.append(dict(year=y, n_wells=len(per),
                         error_m=float(np.median(per)) if len(per) >= config.EXTREMES_MIN_WELLS else np.nan))
    return pd.DataFrame(rows)


def verdict(per_tau: pd.DataFrame, n_wells: dict, n_decay_years: int) -> str:
    """The register's rule for SQ-13, fixed before the first run, in its order."""
    if min(n_wells.values()) < config.EXTREMES_MIN_WELLS or n_decay_years < config.EXTREMES_MIN_YEARS_PER_PERIOD:
        return "not decided"
    t = per_tau
    pos = t[t["gain"] > 0]
    ok = pos[~pos["spoiled"]]
    both = ok[ok["level_narrowed"] & ok["decay_narrowed"]]
    if len(both):
        taus = ", ".join(f"{v:g}" for v in both["tau_years"])
        return (f"consistent with a slow store recharged by the wet years (tau = {taus} years): set on 1989\u201396, it "
                f"narrows both the 2005 offset and its decay. A weak test: with no readings 1997\u20132004 it cannot be "
                f"told apart from any other offset that drained over 2005\u201309")
    lv, dc = ok[ok["level_narrowed"]], ok[ok["decay_narrowed"]]
    if len(lv) or len(dc):
        part = "level" if len(lv) else "decay"
        taus = ", ".join(f"{v:g}" for v in (lv if len(lv) else dc)["tau_years"])
        return f"partly: a slow store set on 1989\u201396 narrows the 2005\u201309 {part} only (tau = {taus} years)"
    if not len(pos):
        return "not supported: 1989\u201396 does not call for a slow store of this form"
    if not pos["material"].any():
        return (f"cannot be told apart: a slow store set on 1989\u201396 moves 2005\u201309 by less than "
                f"{WET2000_TOL_M:g} m")
    spoilers = pos[pos["spoiled"] & (pos["level_narrowed"] | pos["decay_narrowed"])]
    if len(spoilers):
        what = sorted({w for s in spoilers["spoiled_by"] for w in s.split("; ") if w})
        return f"not supported: it narrows 2005\u201309 only by spoiling {' and '.join(what)}"
    return "not supported: a slow store set on 1989\u201396 does not narrow 2005\u201309"


def plot(yr: pd.DataFrame, taus, gains: dict, fig_path) -> None:
    """Left: the 2005-09 annual error, fitted floor and each tau. Right: the store's term at the median well, 1997-2009,
    the years with no readings shaded. Values come in; nothing is computed here."""
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.6, 4.2))
    d = yr[(yr["year"] >= WET2000_DECAY_YEARS[0]) & (yr["year"] <= WET2000_DECAY_YEARS[1])]
    ax.axhline(0.0, color="#1b1b1b", lw=0.7)
    ax.plot(d["year"], d["error_m_B"], "o-", color=GREEN, lw=1.6, label="fitted-level model")
    for i, t in enumerate(taus):
        ax.plot(d["year"], d[f"error_m_tau{t:g}"], "--", lw=1.0, color=plt.cm.Greys(0.45 + 0.15 * i),
                label=f"with the store, \u03c4 = {t:g} y, g = {gains[t]:.2f}")
    ax.set_xticks(list(d["year"]))
    ax.set_ylabel("annual mean error (m), median open-ground well;\npositive = model too high", fontsize=8.5)
    ax.set_title("2005\u201309: the error and its decay", fontsize=9, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    c = yr[(yr["year"] >= WET2000_CONTEXT_YEARS[0]) & (yr["year"] <= WET2000_CONTEXT_YEARS[1])]
    bx.axvspan(WET2000_GAP_YEARS[0] - 0.5, WET2000_GAP_YEARS[1] + 0.5, color="#eeeeee", lw=0, label="no readings")
    bx.axhline(0.0, color="#1b1b1b", lw=0.7)
    for i, t in enumerate(taus):
        bx.plot(c["year"], c[f"store_m_tau{t:g}"], "-", lw=1.2, color=plt.cm.Greys(0.45 + 0.15 * i),
                label=f"\u03c4 = {t:g} y")
    bx.set_ylabel("the store's term (m), median 2005\u201309 well", fontsize=8.5)
    bx.set_title("The store through the gap in readings", fontsize=9, loc="left")
    bx.legend(fontsize=7.5, frameon=False)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "The wet run of 1998\u20132002: a slow store with a fixed time scale (SQ-13)", __version__)
    out = Path(out_dir) if out_dir else DIR_39D
    out.mkdir(parents=True, exist_ok=True)
    f_tau, f_well, f_year, f_fig, f_rn = (out / p_.name for p_ in (OUT_39D_PER_TAU, OUT_39D_PER_WELL, OUT_39D_PER_YEAR,
                                                                  OUT_39D_FIG, OUT_39D_REPORT_NUMBERS))

    phase(1, "Load Scripts 39, 39b and 39c's machinery, and the wells each scored")
    s39c = load_script("39c_hindcast_extremes.py", "_s39c_for_39d")
    n39, n39b, n39c = (s39c.read_rn(p) for p in (paths.OUT_39_REPORT_NUMBERS, paths.OUT_39B_REPORT_NUMBERS,
                                                 paths.OUT_39C_REPORT_NUMBERS))
    if n39 is None or n39b is None or n39c is None or not paths.OUT_39B_PER_WELL.exists():
        warn("Script 39's, 39b's or 39c's outputs are absent (they skipped or have not run), so 39d skips too")
        return 0
    s39 = load_script("39_ccw_hindcast.py", "_s39_for_39d")
    s39b = load_script("39b_hindcast_2005_09.py", "_s39b_for_39d")
    obs_ccw, _cmap = load_ccw()
    _o, _c, cl, _md, _loc, _ch = s39.load_inputs()
    wells_clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc_cols = {normalize_well_name(c): c for c in wells_clean.columns}
    p_mean, pet_mean = float(cl["P_m"].mean()), float(cl["PET"].mean())
    mb, _mb_undef, _mb_binds = s39.load_model_b()
    pw39_all = pd.read_csv(paths.OUT_39_PER_WELL)
    pw39 = pw39_all[s39._open(pw39_all)]
    tf39 = pd.read_csv(paths.OUT_39_THREE_FORMS)
    tf39 = tf39[tf39["form"].eq("B")].assign(k=lambda d: d["well"].map(normalize_well_name)).set_index("k")
    b39b = pd.read_csv(paths.OUT_39B_PER_WELL)
    b39b = b39b[b39b["scored"].astype(bool) & b39b["group"].eq("open ground") & b39b["form"].eq("B")].set_index("well")
    win = {"8996": (obs_ccw["month"].min(), obs_ccw["month"].max()), "0509": (s39b.T0, s39b.T1)}
    wells = {"8996": [], "0509": []}       # (well, observed frame, datum offset), as Script 39c builds them
    for r in pw39.itertuples():
        k = normalize_well_name(r.well)
        ob = obs_ccw[obs_ccw["code"] == r.code].copy()
        ob["code"] = k
        wells["8996"].append((k, ob, float(r.datum_offset_m)))
    for k in b39b.index:
        wells["0509"].append((k, s39b.well_obs(wells_clean, wc_cols[k], k), 0.0))
    n_wells = {p: len(wells[p]) for p in PERIODS}
    try:
        from utils.well_sets import open_set_wells
        o43 = set(open_set_wells())
    except Exception as e:                                            # noqa: BLE001
        warn(f"the D-392 open set could not be read ({type(e).__name__}: {e}); its counts are left blank")
        o43 = None
    info(f"1989-96: {n_wells['8996']} open-ground wells; 2005-09: {n_wells['0509']}")
    grid = gain_grid()
    gtag = [f"g{i}" for i in range(len(grid))]

    phase(2, "Each well: the fitted floor from 1930, and the store's unit term at each tau")
    base, unit = {}, {}
    for p in PERIODS:
        for k, _ob, _off in wells[p]:
            bb, db = mb[k]
            h0 = equilibrium_depth(bb, p_mean, pet_mean, drainage_datum=db)
            base[(p, k)] = hindcast_well(cl, bb, h0, win[p][0], win[p][1], 1.0, drainage_datum=db)[0]
            for t in WET2000_TAU_YEARS:
                if (k, t) not in unit:
                    unit[(k, t)] = unit_store(cl, bb, t)

    def scores(p, t):
        """{well: {gain tag: three_form_scores row}} for period p at tau t over the whole gain grid (t None: g = 0)."""
        res = {}
        for k, ob, off in wells[p]:
            b = base[(p, k)]
            preds = ({"g0": b} if t is None else
                     {gtag[i]: b + g * unit[(k, t)].reindex(b.index) for i, g in enumerate(grid)})
            res[k] = {r_["form"]: r_ for r_ in s39.three_form_scores(ob, k, off, preds)}
        return res

    def errors(p, t, g):
        """{well: predicted less observed over the read months}, Script 39c's read_errors."""
        return {k: s39c.read_errors(ob, off, base[(p, k)] + (g * unit[(k, t)].reindex(base[(p, k)].index)
                                                             if t is not None else 0.0))
                for k, ob, off in wells[p]}

    def modern_spans(t, g) -> dict:
        """Script 39's modern spans with the store added: its modern_window_bias, run with full_hindcast_well wrapped
        (restored at once). {window start year: bias}."""
        orig = s39.full_hindcast_well

        def wrapped(cl_, betas, h0, datum=s39.DATUM):
            sim = orig(cl_, betas, h0, datum)
            return sim if (t is None or g == 0) else sim + g * unit_store(cl_, betas, t).reindex(sim.index)
        s39.full_hindcast_well = wrapped
        try:
            ex = s39.modern_window_bias(pw39_all, cl, wells_clean, p_mean, pet_mean, win["8996"][0], win["8996"][1])
        finally:
            s39.full_hindcast_well = orig
        return {kk.rsplit("_", 1)[1]: float(v[0]) for kk, v in ex.items() if kk.startswith("ccw_modern_window_bias_m_")}

    m0, m1 = pd.Timestamp(config.RECORD_FIT_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    modern_obs, modern_base = {}, {}
    for k, _ob, _off in wells["0509"]:
        col = wc_cols[k]
        o = pd.to_numeric(wells_clean[col], errors="coerce").dropna()
        o.index = pd.DatetimeIndex(o.index).to_period("M").to_timestamp()
        modern_obs[k] = drop_filled(o.rename(col), col).loc[m0:m1]
        bb, db = mb[k]
        h0 = equilibrium_depth(bb, p_mean, pet_mean, drainage_datum=db)
        modern_base[k] = hindcast_well(cl, bb, h0, m0, m1, 1.0, drainage_datum=db)[0]

    def modern_rmse(t, g) -> float:
        per = []
        for k, o in modern_obs.items():
            pr = modern_base[k] + (g * unit[(k, t)].reindex(modern_base[k].index) if t is not None else 0.0)
            c = o.index.intersection(pr.index)
            if len(c):
                per.append(float(np.sqrt(((pr.loc[c] - o.loc[c]) ** 2).mean())))
        return float(np.median(per)) if per else np.nan

    phase(3, "Reproduction check: with g = 0, Scripts 39, 39b and 39c")
    sc0 = {p: scores(p, None) for p in PERIODS}
    bad = []
    for p in PERIODS:
        for k, d in sc0[p].items():
            ref = float(tf39.loc[k, "bias_m"]) if p == "8996" else float(b39b.loc[k, "bias_m"])
            if not abs(d["g0"]["bias_m"] - ref) <= s39c.MATCH_TOL_CSV:
                bad.append(f"{k} {PLABEL[p]}: {d['g0']['bias_m']:+.6f} against {ref:+.6f}")
    med0 = {p: float(np.median([d["g0"]["bias_m"] for d in sc0[p].values()])) for p in PERIODS}
    for p, key, s in (("8996", "ccw_1930_open_bias_m_median_B", n39), ("0509", "hc0509_1930_open_bias_m_median_B", n39b)):
        if not abs(med0[p] - s39c._num(s, key)) <= s39c.MATCH_TOL:
            bad.append(f"median {PLABEL[p]}: {med0[p]:+.6f} against {key} {s39c._num(s, key):+.6f}")
    years_all = {p: list(range(win[p][0].year, win[p][1].year + 1)) for p in PERIODS}
    ann0 = {p: annual_errors(errors(p, None, 0.0), years_all[p]) for p in PERIODS}
    for p in PERIODS:
        for r in ann0[p].itertuples():
            ref = s39c._num(n39c, f"extremes_b_error_m_{r.year}")
            if np.isfinite(ref) or np.isfinite(r.error_m):
                if not (np.isfinite(ref) and np.isfinite(r.error_m) and abs(r.error_m - ref) <= s39c.MATCH_TOL_CSV):
                    bad.append(f"annual error {r.year}: {r.error_m:+.6f} against 39c {ref:+.6f}")
    sp0 = modern_spans(None, 0.0)
    for key, v in (("ccw_modern_window_bias_min_m", min(sp0.values()) if sp0 else np.nan),
                   ("ccw_modern_window_bias_max_m", max(sp0.values()) if sp0 else np.nan)):
        if not abs(v - s39c._num(n39, key)) <= MATCH_TOL_SPAN:
            bad.append(f"{key}: {v:+.6f} against {s39c._num(n39, key):+.6f}")
    if bad:
        warn("with g = 0 the step does not reproduce Scripts 39/39b/39c: " + "; ".join(bad))
        return 1
    note("with g = 0: every fitted-floor bias, both medians, the annual errors and the modern spans' range reproduce "
         "Scripts 39, 39b and 39c")
    rmse0 = {"8996": float(np.median([d["g0"]["rmse_read_m"] for d in sc0["8996"].values()])),
             "modern": modern_rmse(None, 0.0)}
    span0 = max(abs(v) for v in sp0.values())
    dec_years = list(range(WET2000_DECAY_YEARS[0], WET2000_DECAY_YEARS[1] + 1))
    a0 = ann0["0509"].set_index("year").loc[dec_years]
    n_decay_years = int(a0["error_m"].notna().sum())
    D0 = ols_change(a0.index, a0["error_m"])

    phase(4, "Each tau: g set on 1989-96, then 2005-09 scored, and the guards")
    rows_tau, rows_well, yr_cols = [], [], {}
    for p in PERIODS:
        for k, d in sc0[p].items():
            rows_well.append(dict(well=k, period=PLABEL[p], model="B", tau_years=np.nan, gain=0.0,
                                  n_read=d["g0"]["n_read"], bias_m=d["g0"]["bias_m"], rmse_read_m=d["g0"]["rmse_read_m"],
                                  nse=d["g0"]["nse"]))
    for t in WET2000_TAU_YEARS:
        sc = {p: scores(p, t) for p in PERIODS}
        medg = {p: np.array([np.median([sc[p][k][gt]["bias_m"] for k in sc[p]]) for gt in gtag]) for p in PERIODS}
        i8 = int(np.flatnonzero(np.isclose(np.abs(medg["8996"]), np.abs(medg["8996"]).min(), rtol=0, atol=1e-12))[0])
        i5 = int(np.flatnonzero(np.isclose(np.abs(medg["0509"]), np.abs(medg["0509"]).min(), rtol=0, atol=1e-12))[0])
        g, gt = float(grid[i8]), gtag[i8]
        L = float(medg["0509"][i8])
        an = annual_errors(errors("0509", t, g), years_all["0509"]).set_index("year")
        D = ols_change(dec_years, an.loc[dec_years, "error_m"])
        rm8 = float(np.median([sc["8996"][k][gt]["rmse_read_m"] for k in sc["8996"]]))
        spg = modern_spans(t, g)
        span_g = max(abs(v) for v in spg.values()) if spg else np.nan
        rm_mod = modern_rmse(t, g)
        term = []
        for k, ob, _off in wells["0509"]:
            rd = pd.DatetimeIndex(ob.loc[~ob["censored_at_pipe_base"].astype(bool), "month"])
            term.append(float((g * unit[(k, t)]).reindex(rd).mean()))
        term_med = float(np.median(term))
        spoiled_by = [w for w, bad_ in (("1989\u201396", rm8 - rmse0["8996"] > WET2000_TOL_M),
                                        ("the modern spans", span_g - span0 > WET2000_TOL_M),
                                        ("the modern record", rm_mod - rmse0["modern"] > WET2000_TOL_M)) if bad_]
        rows_tau.append(dict(
            tau_years=t, gain=g, gain_at_bound=bool(np.isclose(g, WET2000_GAIN_MAX)),
            gain_8996_median_bias_m=float(medg["8996"][i8]), gain_0509_alone=float(grid[i5]),
            level_bias_m_B=med0["0509"], level_bias_m=L,
            level_narrowed=bool(g > 0 and abs(L) <= abs(med0["0509"]) - WET2000_TOL_M),
            decay_change_m_B=D0, decay_change_m=D,
            decay_narrowed=bool(g > 0 and np.isfinite(D) and np.isfinite(D0) and abs(D) <= abs(D0) - WET2000_TOL_M),
            rmse_8996_m_B=rmse0["8996"], rmse_8996_m=rm8, span_abs_bias_max_m_B=span0, span_abs_bias_max_m=span_g,
            modern_rmse_m_B=rmse0["modern"], modern_rmse_m=rm_mod, store_term_0509_median_m=term_med,
            material=bool(abs(term_med) >= WET2000_TOL_M), spoiled=bool(spoiled_by), spoiled_by="; ".join(spoiled_by)))
        for p in PERIODS:
            for k in sc[p]:
                a_ = sc[p][k][gt]
                rows_well.append(dict(well=k, period=PLABEL[p], model="store", tau_years=t, gain=g, n_read=a_["n_read"],
                                      bias_m=a_["bias_m"], rmse_read_m=a_["rmse_read_m"], nse=a_["nse"]))
        ae = {p: annual_errors(errors(p, t, g), years_all[p]).set_index("year")["error_m"] for p in PERIODS}
        yr_cols[f"error_m_tau{t:g}"] = pd.concat(ae.values())
        ctx = list(range(WET2000_CONTEXT_YEARS[0], WET2000_CONTEXT_YEARS[1] + 1))
        st = {y: float(np.median([(g * unit[(k, t)])[unit[(k, t)].index.year == y].mean() for k, *_ in wells["0509"]]))
              for y in ctx}
        yr_cols[f"store_m_tau{t:g}"] = pd.Series(st)
        step(f"tau {t:g} y: g {g:.2f} (2005-09 alone would ask {grid[i5]:.2f}); L {L:+.3f} (B {med0['0509']:+.3f}); "
             f"D {D:+.3f} (B {D0:+.3f}); spoiled: {', '.join(spoiled_by) or 'no'}")
    per_tau = pd.DataFrame(rows_tau)
    per_tau.to_csv(f_tau, index=False, float_format="%.6g")
    saved(f"{f_tau.name} ({len(per_tau)} rows)")
    pd.DataFrame(rows_well).to_csv(f_well, index=False, float_format="%.6g")
    saved(f"{f_well.name} ({len(rows_well)} rows)")

    # the per-year table: annual errors (both periods), the store through the gap, Valley calendar-year rainfall
    pm = cl["P_m"].astype(float)
    ann_rain = pm.groupby(pm.index.year).agg(["sum", "count"])
    full_years = ann_rain[ann_rain["count"] == 12]["sum"] * 1000
    rain_mean = float(full_years.mean())
    years = sorted(set(range(win["8996"][0].year, WET2000_CONTEXT_YEARS[1] + 1)))
    yr = pd.DataFrame({"year": years}).set_index("year")
    yr["error_m_B"] = pd.concat([ann0[p].set_index("year")["error_m"] for p in PERIODS])
    for c_, s_ in yr_cols.items():
        yr[c_] = s_
    yr["valley_rain_mm"] = full_years.reindex(yr.index)
    yr["no_readings"] = [WET2000_GAP_YEARS[0] <= y <= WET2000_GAP_YEARS[1] for y in yr.index]
    yr = yr.reset_index()
    yr.to_csv(f_year, index=False, float_format="%.6g")
    saved(f"{f_year.name} ({len(yr)} rows)")
    if not no_fig:
        plot(yr, WET2000_TAU_YEARS, dict(zip(per_tau["tau_years"], per_tau["gain"])), f_fig)
        saved(f_fig.name)

    phase(5, "Report numbers and the verdict")
    v = verdict(per_tau, n_wells, n_decay_years)
    rn = ReportNumbers()
    for k_, val, u, n_ in (
            ("wet2000_tol_m", WET2000_TOL_M, "m", "narrowed / spoiled / material tolerance (EXTREMES_NARROW_M, BASIS_TOL_BIAS_M)"),
            ("wet2000_gain_step", WET2000_GAIN_STEP, "", "the gain grid's step"),
            ("wet2000_gain_max", WET2000_GAIN_MAX, "", "the gain grid's top"),
            ("wet2000_n_tau", len(WET2000_TAU_YEARS), "values", "time scales tried, fixed in advance"),
            ("wet2000_8996_n_wells", n_wells["8996"], "wells", "open-ground wells scored in 1989\u201396 (Script 39), which set g"),
            ("wet2000_0509_n_wells", n_wells["0509"], "wells", "open-ground wells scored in 2005\u201309 (Script 39b)"),
            ("wet2000_0509_n_decay_years", n_decay_years, "years", "scored calendar years 2005\u20132009 (Script 39c's rule)"),
            ("wet2000_rain_mean_mm_yr", rain_mean, "mm/yr", "Valley mean calendar-year rainfall over the complete years of the climate record")):
        rn.add(k_, val, unit=u, note=n_)
    if o43 is not None:
        rn.add("wet2000_0509_n_in_open43", sum(k in o43 for k, *_ in wells["0509"]), unit="wells",
               note=f"of the 2005\u201309 wells, those in D-392's open set ({config.OPEN_SET_NAME})")
        rn.add("wet2000_8996_n_in_open43", sum(k in o43 for k, *_ in wells["8996"]), unit="wells",
               note=f"of the 1989\u201396 wells, those in D-392's open set ({config.OPEN_SET_NAME})")
    for t in WET2000_TAU_YEARS:
        r = per_tau.set_index("tau_years").loc[t]
        tg = f"tau{t:g}"
        for col, u, n_ in (("gain", "", "g, set on 1989\u201396 (the open-ground median bias closest to zero)"),
                           ("gain_0509_alone", "", "the g 2005\u201309 alone would ask for (reported, not a test)"),
                           ("level_bias_m", "m", "L: 2005\u201309 open-ground median bias with the store"),
                           ("decay_change_m", "m", "D: the 2005\u21922009 change in annual error on the fitted line, with the store"),
                           ("rmse_8996_m", "m", "1989\u201396 median RMSE with the store"),
                           ("span_abs_bias_max_m", "m", "largest |modern span bias| with the store (Script 39's spans)"),
                           ("modern_rmse_m", "m", "median RMSE 2010\u201326 at the 2005\u201309 wells with the store"),
                           ("store_term_0509_median_m", "m", "the store's own term over 2005\u201309, median well")):
            rn.add(f"wet2000_{tg}_{col}", float(r[col]), unit=u, note=f"tau {t:g} years: {n_}")
        for col in ("gain_at_bound", "level_narrowed", "decay_narrowed", "material", "spoiled"):
            rn.add(f"wet2000_{tg}_{col}", str(bool(r[col])), unit="text", note=f"tau {t:g} years: {col.replace('_', ' ')} (SQ-13 rule)")
    for col, val, n_ in (("level_bias_m_B", med0["0509"], "2005\u201309 open-ground median bias, fitted floor (= hc0509_1930_open_bias_m_median_B)"),
                         ("decay_change_m_B", D0, "the 2005\u21922009 change in annual error on the fitted line, fitted floor"),
                         ("rmse_8996_m_B", rmse0["8996"], "1989\u201396 median RMSE, fitted floor"),
                         ("span_abs_bias_max_m_B", span0, "largest |modern span bias|, fitted floor"),
                         ("modern_rmse_m_B", rmse0["modern"], "median RMSE 2010\u201326 at the 2005\u201309 wells, fitted floor")):
        rn.add(f"wet2000_{col}", float(val), unit="m", note=n_)
    for r in yr.itertuples():
        if np.isfinite(r.valley_rain_mm) and WET2000_CONTEXT_YEARS[0] <= r.year <= WET2000_CONTEXT_YEARS[1]:
            rn.add(f"wet2000_valley_rain_mm_{r.year}", float(r.valley_rain_mm), unit="mm",
                   note=f"Valley rainfall, calendar year {r.year} (01_climate.csv)")
    _w = pd.read_csv(paths.INT_CLIMATE, index_col=0, parse_dates=True)
    _w = (pd.to_numeric(_w["P_m"], errors="coerce") - pd.to_numeric(_w["PET"], errors="coerce")) * 1000.0
    _n = _w.groupby(_w.index.year).count()
    _y = _w.groupby(_w.index.year).sum()[_n == 12]
    _r3 = _y.rolling(3).mean().dropna()
    rn.add("wet2000_net_mm_yr_1998_2000", float(_y.loc[1998:2000].mean()), unit="mm/yr", note="rainfall less PET, mean of calendar years 1998-2000")
    rn.add("wet2000_net_3yr_rank_1998_2000", int((_r3 > _r3.loc[2000]).sum() + 1), unit="rank", note=f"its rank among every run of three complete calendar years, {int(_y.index.min())}-{int(_y.index.max())} (1 = wettest)")
    rn.add("wet2000_net_first_year", int(_y.index.min()), unit="year", note="first complete calendar year of rainfall less PET")
    rn.add("wet2000_verdict", v, unit="text", note="the SQ-13 rule, fixed in the question register before the first run; a weak test")
    rn.save(f_rn)
    saved(f"{f_rn.name} ({len(rn.rows)} rows)")
    result("verdict", v)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The wet run of 1998-2002: a slow store with a fixed time scale (SQ-13)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_39D (a trial: scratch/sq13_trial)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig))
