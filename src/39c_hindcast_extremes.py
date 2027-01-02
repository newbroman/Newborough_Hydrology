"""
39c_hindcast_extremes.py - The two extremes together: a slower store, and a common driver?
==========================================================================================

A pipeline step of its own (CLAUDE.md section 1: a new number gets its own pipeline step). Registered first in the
question register as SQ-12, the rule in config.EXTREMES_* before the step was first run. Martin, NRG coordinator chat,
2026-12-29: "I guess it also begs the question, is there something in the climate record that would point to a larger
swing which may affect the extremely wet and extremely dry periods that we're not picking up? Is there something that's
correlated to them?" ... "But what we haven't done is look at the 1989 to 96 dry spell along with the 2005 to 2009 wet
spell to see what there might be". It runs after Scripts 39 and 39b, whose functions and outputs it reads, at the end
of Phase 19 (tier X, opt-in, as 39b and 48d are).

QUESTION
  Run freely from 1930 on its comparison-window coefficients, the fitted-floor model puts the open-ground water table
  too high over the dry 1989-96 (Script 39, ccw_1930_open_bias_m_median_B) and too low over the wet 2005-09 (Script
  39b, hc0509_1930_open_bias_m_median_B): it swings less than the water table did. Taken together, (A) does a slower
  store narrow both errors, and (B) does anything in the climate record move with the error from year to year in both
  periods? A question for Paper 1; Paper M may at most say the extremes were checked.

NOT REPEATED (SQ-12): evaporation (D-273, E13); storms, surges and sea level (Script 40 phase 10, 40_12/40_13; Paper C,
  D-353), so neither enters B; the 2009-10 fall decomposition (Script 25, 25_23-25_26); the two-store test at the
  cluster centroids over the modern record (D-231, E8). A here is per well, fitted on the comparison window only, and
  scored out of sample on both extremes.

METHOD (Scripts 39, 39b and 50d imported, never copied; the rule in config.EXTREMES_*)
  * Wells: the open-ground wells scored in either period, each in the period(s) it was scored in - Script 39's for
    1989-96 (39_01 with its _open; the code's readings and datum offset, as 39_10 scores them) and Script 39b's for
    2005-09 (39b_01, group "open ground"; its well_obs). The fitted floor (Script 39 load_model_b, run from 1930 at its
    equilibrium by hindcast_utils.hindcast_well, exactly as both scripts run it) is scored again here; each well's bias
    and the two medians must equal Scripts 39's and 39b's, or the step stops.
  * A. Script 50d's two-store Pastas form (_ts_model: DoubleExponential, linear recharge, TWO_STORE_* bounds and starts,
    no noise model) and its single-store form beside it, fitted at each well on the comparison window the fitted floor
    is fitted on (03_16 fit_start..fit_end), warmed up from the climate record's last gap (pastas_utils
    continuous_start, as E8), and run freely over both periods; each month-end value is the month's level, as the
    month-end heads are fitted. Scored by Script 39's three_form_scores. Narrowed: |median bias, two stores| <= |median
    bias, fitted floor| - EXTREMES_NARROW_M, over the same wells.
  * B. Calendar years. A well-year counts with >= EXTREMES_MIN_MONTHS_PER_YEAR read months, a year with >=
    EXTREMES_MIN_WELLS counted wells; the annual error is the median over them of each well's mean error (fitted floor,
    predicted less observed). Candidates: Valley rainfall's cumulative departure from the climate record's monthly mean
    over the EXTREMES_RAIN_WINDOWS_MONTHS months ending in December; the count of months at or above the
    EXTREMES_HEAVY_MONTH_QUANTILE of all months; Hurrell's station-based DJF NAO (data/NAO_PROVENANCE.md; skipped,
    and said so, when the private file is absent). Supported: |pooled Pearson r| >= EXTREMES_R_MIN and the r within each
    period has the pooled sign (>= EXTREMES_MIN_YEARS_PER_PERIOD years each). A weak test, said in the register.

OUTPUTS (outputs/39c_hindcast_extremes/)
  39c_01_extremes_per_year.csv   one row per calendar year of either period: wells counted, the annual median error
                                 (fitted floor; the two Pastas forms beside it), and every candidate's value
  39c_02_extremes_per_well.csv   one row per well x period x model: n read, n dry, bias, NSE; the two-store fit's slow
                                 share and e-folding time, identified or not
  39c_03_extremes_driver.png     the annual error against the candidate with the largest pooled |r|, both periods
  39c_report_numbers.csv         the extremes_* keys
"""
from __future__ import annotations

__version__ = "1.0.2"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30b; D-393, D-397): chart labels say "balance-level model" (was "fitted-floor model"). Labels only; no value moves. Was "1.0.0"  # Hollingham (2026) - 2026-12-29 (changelog 2026-12-29a; SQ-12; Martin, NRG coordinator chat: "But what we haven't done is look at the 1989 to 96 dry spell along with the 2005 to 2009 wet spell to see what there might be"). First issue.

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

from utils import config, paths                               # noqa: E402
from utils.paths import (DIR_39C, OUT_39C_REPORT_NUMBERS, OUT_39C_PER_YEAR, OUT_39C_PER_WELL,  # noqa: E402
                         OUT_39C_FIG, DATA_NAO_HURRELL)
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import hindcast_well, equilibrium_depth, load_ccw  # noqa: E402
from utils.pastas_utils import spread_daily, continuous_start  # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, warn, note, saved, result  # noqa: E402

SCRIPT_ID = "39c"
PERIODS = ("8996", "0509")
PLABEL = {"8996": "1989\u201396", "0509": "2005\u201309"}
MODELS = ("B", "TS2", "TS1")
MLABEL = {"B": "the fitted-level model", "TS2": "the two-store Pastas model (Script 50d's form)",
          "TS1": "the single-store Pastas model (Script 50d's form)"}
GREEN = "#1f7a4d"
DRY_FACE = "#d9a441"
MATCH_TOL = 1e-9        # the fitted floor's medians re-scored here must equal Scripts 39's and 39b's report numbers to this
MATCH_TOL_CSV = 1e-5    # and each well's bias the per-well CSVs, which are written to six significant figures


def load_script(fname: str, alias: str):
    """Import a numbered pipeline script read-only (its functions, never its main), as Scripts 39b and 48b do."""
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def _num(s: pd.Series, k: str) -> float:
    return float(pd.to_numeric(s.get(k), errors="coerce")) if k in s.index else np.nan


def read_rn(p) -> pd.Series | None:
    if not Path(p).exists():
        return None
    return pd.read_csv(p).set_index("Parameter")["Value"]


def read_errors(ob: pd.DataFrame, offset_m: float, pred: pd.Series | None) -> pd.Series:
    """Predicted less observed over the read months (a dry month never enters), indexed by month: the months and the
    sign Script 39's three_form_scores takes its bias over."""
    if pred is None:
        return pd.Series(dtype=float)
    g = ob[~ob["censored_at_pipe_base"].astype(bool)].sort_values("month")
    off = offset_m if np.isfinite(offset_m) else 0.0
    lvl = pd.Series(g["depth_m_bg"].values + off, index=pd.DatetimeIndex(g["month"].values))
    c = lvl.index.intersection(pred.index)
    e = (pred.loc[c] - lvl.loc[c]).dropna()
    return e


def nao_djf(path) -> pd.Series:
    """Hurrell's station-based DJF NAO by the year of the January (data/NAO_PROVENANCE.md); empty when absent."""
    if not Path(path).exists():
        return pd.Series(dtype=float)
    rows = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[0].isdigit() and len(parts[0]) == 4:
            try:
                v = float(parts[1])
            except ValueError:
                continue
            if v > -900:
                rows[int(parts[0])] = v
    return pd.Series(rows, dtype=float)


def pastas_fit(ps, s50d, h: pd.Series, P, E, double: bool, name: str):
    """Script 50d's form at one well, fitted on its comparison window (month-end heads), no noise model."""
    ml = s50d._ts_model(ps, h, P, E, double, False, name)
    return s50d._ts_solve(ml, P)


def pastas_run(s50d, ml, P, t0: pd.Timestamp, t1: pd.Timestamp) -> pd.Series:
    """The free run over t0..t1 (month starts), its month-end value taken as the month's level."""
    me = pd.date_range(t0, t1, freq="MS") + pd.offsets.MonthEnd(0)
    sim = s50d._ts_sim(ml, P, me[0], me[-1]).reindex(me)
    sim.index = sim.index.to_period("M").to_timestamp()
    return sim


def pearson(x, y) -> float:
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 3 or np.std(x[ok]) == 0 or np.std(y[ok]) == 0:
        return np.nan
    return float(np.corrcoef(x[ok], y[ok])[0, 1])


def verdict_a(med: dict, nfit: dict) -> tuple[str, dict]:
    """config.EXTREMES_* rule A, fixed before the first run. med[(period, model)] = median bias."""
    narrowed = {}
    for p in PERIODS:
        if nfit[p] < config.EXTREMES_MIN_WELLS or not np.isfinite(med[(p, "TS2")]) or not np.isfinite(med[(p, "B")]):
            return "not decided", {}
        narrowed[p] = bool(abs(med[(p, "TS2")]) <= abs(med[(p, "B")]) - config.EXTREMES_NARROW_M)
    if all(narrowed.values()):
        return "a slower store narrows both errors", narrowed
    if narrowed["8996"]:
        return "a slower store narrows the 1989\u201396 error only", narrowed
    if narrowed["0509"]:
        return "a slower store narrows the 2005\u201309 error only", narrowed
    return "a slower store does not narrow the errors", narrowed


def plot(yr: pd.DataFrame, cand: str, clabel: str, r: dict, fig_path) -> None:
    """The annual error against one candidate, 1989-96 and 2005-09 marked apart. Values come in; nothing is computed."""
    apply_house_style()
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.axhline(0.0, color="#1b1b1b", lw=0.7)
    for p, face, mk in (("8996", DRY_FACE, "o"), ("0509", GREEN, "s")):
        d = yr[yr["scored"] & yr["period_key"].eq(p)]
        ax.plot(d[cand], d["error_m_B"], mk, ls="none", ms=7, mfc=face, mec=GREEN, mew=1.4,
                label=f"{PLABEL[p]} (r within the period {r[p]:+.2f}, {len(d)} years)")
        for x, y, t in zip(d[cand], d["error_m_B"], d["year"]):
            ax.annotate(str(int(t)), (x, y), xytext=(4, 3), textcoords="offset points", fontsize=7, color="#333333")
    ax.set_xlabel(clabel, fontsize=8.5)
    ax.set_ylabel("annual mean error of the fitted-level model (m),\nmedian open-ground well; positive = model too high",
                  fontsize=8.5)
    ax.set_title(f"Annual hindcast error against {clabel.split(' (')[0]}: r over both periods {r['pooled']:+.2f}",
                 fontsize=9, loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=1, fontsize=8, frameon=False)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "The two extremes together: a slower store, and a common driver?", __version__)
    DIR_39C.mkdir(parents=True, exist_ok=True)

    phase(1, "Load Scripts 39, 39b and 50d's machinery, and the wells each scored")
    n39, n39b = read_rn(paths.OUT_39_REPORT_NUMBERS), read_rn(paths.OUT_39B_REPORT_NUMBERS)
    if n39 is None or n39b is None or not paths.OUT_39B_PER_WELL.exists():
        warn("Script 39's or 39b's outputs are absent (they skipped or have not run), so 39c skips too")
        return 0
    s39 = load_script("39_ccw_hindcast.py", "_s39_for_39c")
    s39b = load_script("39b_hindcast_2005_09.py", "_s39b_for_39c")
    s50d = load_script("50d_two_stores.py", "_s50d_for_39c")
    import pastas as ps
    ps.set_log_level("ERROR")          # as Script 50d's E8 sets it for the same form; no warnings filter is set
    obs_ccw, _cmap = load_ccw()
    _o, _c, cl, _md, loc, _ch = s39.load_inputs()
    wells_clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc_cols = {normalize_well_name(c): c for c in wells_clean.columns}
    p_mean, pet_mean = float(cl["P_m"].mean()), float(cl["PET"].mean())
    mb, _mb_undef, _mb_binds = s39.load_model_b()
    m16 = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
    m16 = m16[m16["level"] == "well"].assign(k=lambda d: d["well"].map(normalize_well_name)).set_index("k")
    pw39 = pd.read_csv(paths.OUT_39_PER_WELL)
    pw39 = pw39[s39._open(pw39)]
    tf39 = pd.read_csv(paths.OUT_39_THREE_FORMS)
    tf39 = tf39[tf39["form"].eq("B")].assign(k=lambda d: d["well"].map(normalize_well_name)).set_index("k")
    b39b = pd.read_csv(paths.OUT_39B_PER_WELL)
    b39b = b39b[b39b["scored"].astype(bool) & b39b["group"].eq("open ground") & b39b["form"].eq("B")].set_index("well")
    win = {"8996": (obs_ccw["month"].min(), obs_ccw["month"].max()), "0509": (s39b.T0, s39b.T1)}
    wells = {"8996": [], "0509": []}       # (well, observed frame, datum offset)
    for r in pw39.itertuples():
        k = normalize_well_name(r.well)
        ob = obs_ccw[obs_ccw["code"] == r.code].copy()
        ob["code"] = k                      # three_form_scores selects by code; this frame holds one code
        wells["8996"].append((k, ob, float(r.datum_offset_m)))
    for k in b39b.index:
        wells["0509"].append((k, s39b.well_obs(wells_clean, wc_cols[k], k), 0.0))
    union = sorted({w for p in PERIODS for w, _o_, _f in wells[p]})
    info(f"1989-96: {len(wells['8996'])} open-ground wells ({win['8996'][0]:%Y-%m}..{win['8996'][1]:%Y-%m}); "
         f"2005-09: {len(wells['0509'])} ({win['0509'][0]:%Y-%m}..{win['0509'][1]:%Y-%m}); {len(union)} in either")

    phase(2, "A. Each well: the fitted floor from 1930; the two Pastas forms on its comparison window, run freely")
    start = continuous_start(cl)
    P, E = spread_daily(cl, start)
    fits, rows, err = {}, [], {}
    for k in union:
        bb, db = mb[k]
        col = wc_cols[k]
        fs, fe = str(m16.loc[k, "fit_start"]), str(m16.loc[k, "fit_end"])
        h = pd.to_numeric(wells_clean[col], errors="coerce").dropna()
        h = h.loc[pd.Timestamp(fs):pd.Timestamp(fe)]
        h.index = h.index + pd.offsets.MonthEnd(0)
        fits[k] = {}
        for m_, dbl in (("TS2", True), ("TS1", False)):
            try:
                ml = pastas_fit(ps, s50d, h, P, E, dbl, f"{k}_{m_}")
                o_ = ml.parameters["optimal"]
                par = {"slow_share": float(o_["rch_alpha"]) if dbl else 0.0,
                       "fast_efold_months": float(o_["rch_a1"] if dbl else o_["rch_a"]) / config.DAYS_PER_MONTH,
                       "slow_efold_months": float(o_["rch_a2"]) / config.DAYS_PER_MONTH if dbl else np.nan,
                       "rsq_fit": float(ml.stats.rsq())}
                par = s50d._identify(par, dbl)
                fits[k][m_] = (ml, par)
            except Exception as e:                                    # noqa: BLE001
                warn(f"{k}: Pastas {m_} fit failed ({type(e).__name__}: {e}); not counted for {m_}")
                fits[k][m_] = (None, {})
        for p in PERIODS:
            for w, ob, off in wells[p]:
                if w != k:
                    continue
                t0, t1 = win[p]
                h0 = equilibrium_depth(bb, p_mean, pet_mean, drainage_datum=db)
                preds = {"B": hindcast_well(cl, bb, h0, t0, t1, 1.0, drainage_datum=db)[0]}
                for m_ in ("TS2", "TS1"):
                    ml = fits[k][m_][0]
                    preds[m_] = pastas_run(s50d, ml, P, t0, t1) if ml is not None else None
                sc = {r_["form"]: r_ for r_ in s39.three_form_scores(ob, k, off, preds)}
                for m_ in MODELS:
                    par = fits[k].get(m_, (None, {}))[1] if m_ != "B" else {}
                    a = sc.get(m_, {})
                    rows.append(dict(well=k, period=PLABEL[p], period_key=p, model=m_,
                                     n_read=a.get("n_read", np.nan), n_dry=a.get("n_dry", np.nan),
                                     bias_m=a.get("bias_m", np.nan), nse=a.get("nse", np.nan),
                                     rmse_read_m=a.get("rmse_read_m", np.nan),
                                     fit_start=fs, fit_end=fe, n_fit_months=int(len(h)),
                                     slow_share=par.get("slow_share", np.nan),
                                     slow_efold_months=par.get("slow_efold_months", np.nan),
                                     slow_efold_months_raw=par.get("slow_efold_months_raw", np.nan),
                                     slow_identified=par.get("slow_identified", np.nan),
                                     slow_at_bound=par.get("slow_at_bound", ""),
                                     fast_efold_months=par.get("fast_efold_months", np.nan),
                                     rsq_fit=par.get("rsq_fit", np.nan)))
                    err[(p, k, m_)] = read_errors(ob, off, preds[m_])
                step(f"{PLABEL[p]} {k.upper():6s} bias B {sc['B']['bias_m']:+.3f}  two stores "
                     f"{sc.get('TS2', {}).get('bias_m', np.nan):+.3f}  one store {sc.get('TS1', {}).get('bias_m', np.nan):+.3f} m")
    tab = pd.DataFrame(rows)
    tab.drop(columns=["period_key"]).to_csv(OUT_39C_PER_WELL, index=False, float_format="%.6g")
    saved(f"{OUT_39C_PER_WELL.name} ({len(tab)} rows)")

    # the fitted floor re-scored here must be Scripts 39's and 39b's, well by well and in the medians
    bad = []
    for r in tab[tab["model"].eq("B")].itertuples():
        ref = float(tf39.loc[r.well, "bias_m"]) if r.period_key == "8996" else float(b39b.loc[r.well, "bias_m"])
        if not abs(r.bias_m - ref) <= MATCH_TOL_CSV:
            bad.append(f"{r.well} {r.period}: {r.bias_m:+.6f} against {ref:+.6f}")
    med = {(p, m_): float(tab[tab["period_key"].eq(p) & tab["model"].eq(m_)]["bias_m"].median())
           for p in PERIODS for m_ in MODELS}
    for p, key, s in (("8996", "ccw_1930_open_bias_m_median_B", n39), ("0509", "hc0509_1930_open_bias_m_median_B", n39b)):
        if not abs(med[(p, "B")] - _num(s, key)) <= MATCH_TOL:
            bad.append(f"median {PLABEL[p]}: {med[(p, 'B')]:+.6f} against {key} {_num(s, key):+.6f}")
    if bad:
        warn("the fitted floor re-scored here does not reproduce Scripts 39/39b: " + "; ".join(bad))
        return 1
    note("the fitted floor's per-well biases and both medians reproduce Scripts 39 and 39b")

    phase(3, "B. Annual errors (calendar years) and the candidates")
    pm = cl["P_m"].astype(float)
    p_month_mean = float(pm.mean())
    heavy_q = float(pm.quantile(config.EXTREMES_HEAVY_MONTH_QUANTILE))
    nao = nao_djf(DATA_NAO_HURRELL)
    if nao.empty:
        warn(f"{DATA_NAO_HURRELL.name} absent (a private input, data/NAO_PROVENANCE.md): the NAO candidate is skipped")
    cands = [f"rain_dep_{n}m_mm" for n in config.EXTREMES_RAIN_WINDOWS_MONTHS] + ["heavy_months"] + (
        ["nao_djf"] if not nao.empty else [])
    clabel = {**{f"rain_dep_{n}m_mm": f"Valley rainfall's departure over the {n} months to December (mm)"
                 for n in config.EXTREMES_RAIN_WINDOWS_MONTHS},
              "heavy_months": f"months with rainfall at or above {heavy_q * 1000:.0f} mm "
                              f"(the record's {config.EXTREMES_HEAVY_MONTH_QUANTILE:.0%} quantile)",
              "nao_djf": "the winter NAO (Hurrell, station-based, December to February)"}
    yrows = []
    for p in PERIODS:
        t0, t1 = win[p]
        for y in range(t0.year, t1.year + 1):
            row = dict(period=PLABEL[p], period_key=p, year=y)
            for m_ in MODELS:
                per = []
                for w, _ob, _off in wells[p]:
                    e = err.get((p, w, m_), pd.Series(dtype=float))
                    ey = e[e.index.year == y]
                    if len(ey) >= config.EXTREMES_MIN_MONTHS_PER_YEAR:
                        per.append(float(ey.mean()))
                row[f"n_wells_{m_}"] = len(per)
                row[f"error_m_{m_}"] = float(np.median(per)) if len(per) >= config.EXTREMES_MIN_WELLS else np.nan
            row["scored"] = bool(row["n_wells_B"] >= config.EXTREMES_MIN_WELLS)
            dec = pd.Timestamp(year=y, month=12, day=1)
            for n in config.EXTREMES_RAIN_WINDOWS_MONTHS:
                months = pd.date_range(end=dec, periods=n, freq="MS")
                v = pm.reindex(months)
                row[f"rain_dep_{n}m_mm"] = float((v - p_month_mean).sum() * 1000) if v.notna().all() else np.nan
            v = pm.reindex(pd.date_range(f"{y}-01-01", f"{y}-12-01", freq="MS"))
            row["heavy_months"] = int((v >= heavy_q).sum()) if v.notna().all() else np.nan
            row["nao_djf"] = float(nao.get(y, np.nan)) if not nao.empty else np.nan
            yrows.append(row)
    yr = pd.DataFrame(yrows)
    yr.drop(columns=["period_key"]).to_csv(OUT_39C_PER_YEAR, index=False, float_format="%.6g")
    saved(f"{OUT_39C_PER_YEAR.name} ({len(yr)} rows)")
    sy = yr[yr["scored"]]
    nyr = {p: int(sy["period_key"].eq(p).sum()) for p in PERIODS}
    rr_ = {}
    for c in cands:
        rr_[c] = {"pooled": pearson(sy[c], sy["error_m_B"])}
        for p in PERIODS:
            d = sy[sy["period_key"].eq(p)]
            rr_[c][p] = pearson(d[c], d["error_m_B"])
        rp = rr_[c]["pooled"]
        rr_[c]["supported"] = bool(
            all(n >= config.EXTREMES_MIN_YEARS_PER_PERIOD for n in nyr.values()) and np.isfinite(rp)
            and abs(rp) >= config.EXTREMES_R_MIN
            and all(np.isfinite(rr_[c][p]) and np.sign(rr_[c][p]) == np.sign(rp) for p in PERIODS))
        step(f"{c:18s} r pooled {rp:+.2f}; 1989-96 {rr_[c]['8996']:+.2f}; 2005-09 {rr_[c]['0509']:+.2f}"
             f"{'  SUPPORTED' if rr_[c]['supported'] else ''}")
    if any(n < config.EXTREMES_MIN_YEARS_PER_PERIOD for n in nyr.values()):
        vb = "not decided"
    else:
        sup = [c for c in cands if rr_[c]["supported"]]
        vb = (f"a common driver is suggested: {', '.join(sup)} (a weak test)" if sup
              else "no common driver found among the candidates (a weak test)")
    best = max(cands, key=lambda c: abs(rr_[c]["pooled"]) if np.isfinite(rr_[c]["pooled"]) else -1)
    if not no_fig:
        plot(yr, best, clabel[best], rr_[best], OUT_39C_FIG)
        saved(OUT_39C_FIG.name)

    phase(4, "Report numbers and the verdicts")
    rn = ReportNumbers()
    for k_, v, u, n_ in (
            ("extremes_narrow_m", config.EXTREMES_NARROW_M, "m", "config.EXTREMES_NARROW_M: the narrowing a period's median bias needs (BASIS_TOL_BIAS_M)"),
            ("extremes_min_wells", config.EXTREMES_MIN_WELLS, "wells", "config.EXTREMES_MIN_WELLS: wells a period needs in A, and a year in B"),
            ("extremes_min_months_per_year", config.EXTREMES_MIN_MONTHS_PER_YEAR, "months", "config.EXTREMES_MIN_MONTHS_PER_YEAR: read months a well-year needs"),
            ("extremes_min_years_per_period", config.EXTREMES_MIN_YEARS_PER_PERIOD, "years", "config.EXTREMES_MIN_YEARS_PER_PERIOD: scored years a period needs for the within-period sign"),
            ("extremes_heavy_month_quantile", config.EXTREMES_HEAVY_MONTH_QUANTILE, "", "config.EXTREMES_HEAVY_MONTH_QUANTILE"),
            ("extremes_r_min", config.EXTREMES_R_MIN, "", "config.EXTREMES_R_MIN: the pooled |r| a candidate needs")):
        rn.add(k_, v, unit=u, note=n_)
    for p in PERIODS:
        rn.add(f"extremes_{p}_first_month", f"{win[p][0]:%Y-%m}", unit="month", note=f"first month of {PLABEL[p]} as scored (Script {'39' if p == '8996' else '39b'})")
        rn.add(f"extremes_{p}_last_month", f"{win[p][1]:%Y-%m}", unit="month", note=f"last month of {PLABEL[p]} as scored")
        rn.add(f"extremes_a_{p}_n_wells", len(wells[p]), unit="wells", note=f"open-ground wells scored in {PLABEL[p]} (Script {'39' if p == '8996' else '39b'})")
    rn.add("extremes_n_wells_either", len(union), unit="wells", note="open-ground wells scored in either period")
    rn.add("extremes_n_wells_both", len(set(w for w, *_ in wells["8996"]) & set(w for w, *_ in wells["0509"])), unit="wells",
           note="open-ground wells scored in both periods")
    rn.add("extremes_pastas_warmup_first_month", f"{start:%Y-%m}", unit="month", note="first month of the Pastas warm-up (the climate record's last gap, pastas_utils continuous_start, as E8)")
    nfit = {}
    for p in PERIODS:
        for m_ in MODELS:
            d = tab[tab["period_key"].eq(p) & tab["model"].eq(m_)]
            nb = int(d["bias_m"].notna().sum())
            if m_ == "TS2":
                nfit[p] = nb
            rn.add(f"extremes_a_{p}_bias_m_median_{m_}", med[(p, m_)], unit="m",
                   note=f"median per-well bias, predicted less observed, over {PLABEL[p]}, {MLABEL[m_]}, run freely; open ground, n = {nb}")
            rn.add(f"extremes_a_{p}_nse_median_{m_}", float(d["nse"].median()), unit="",
                   note=f"median per-well NSE over {PLABEL[p]}, {MLABEL[m_]}, run freely; open ground, n = {int(d['nse'].notna().sum())}")
        for m_ in ("TS2", "TS1"):
            rn.add(f"extremes_a_{p}_abs_bias_change_m_{m_}", abs(med[(p, m_)]) - abs(med[(p, "B")]), unit="m",
                   note=f"size of {MLABEL[m_]}'s median bias less the fitted floor's, {PLABEL[p]} (negative: narrower)")
    va, narrowed = verdict_a(med, nfit)
    for p in PERIODS:
        rn.add(f"extremes_a_{p}_narrowed", str(narrowed.get(p, "")), unit="text",
               note=f"config.EXTREMES_* rule A: |two-store median bias| <= |fitted floor's| - {config.EXTREMES_NARROW_M:g} m over {PLABEL[p]}")
    rn.add("extremes_a_verdict", va, unit="text", note="config.EXTREMES_* rule A, fixed before the first run (SQ-12)")
    attr = bool(all(abs(med[(p, "TS2")]) <= abs(med[(p, "TS1")]) - config.EXTREMES_NARROW_M for p in PERIODS))
    rn.add("extremes_a_slow_store_attributable", str(attr), unit="text",
           note=f"does the two-store model also beat the single-store Pastas model by {config.EXTREMES_NARROW_M:g} m in both periods (reported, not deciding)")
    pars = pd.DataFrame([dict(well=k, **fits[k]["TS2"][1]) for k in union if fits[k]["TS2"][0] is not None])
    rn.add("extremes_a_n_wells_fitted_TS2", len(pars), unit="wells", note="wells with a two-store Pastas fit")
    rn.add("extremes_a_n_wells_fitted_TS1", int(sum(fits[k]["TS1"][0] is not None for k in union)), unit="wells", note="wells with a single-store Pastas fit")
    if len(pars):
        ident = pars["slow_identified"].astype(bool)
        rn.add("extremes_a_n_slow_identified", int(ident.sum()), unit="wells",
               note=f"wells where the slow store carries at least {config.TWO_STORE_SHARE_MIN:g} of the response (identified, D-266)")
        rn.add("extremes_a_n_slow_at_bound", int((pars["slow_at_bound"].astype(str) != "").sum()), unit="wells",
               note="wells whose identified slow e-folding time sits on a TWO_STORE_SLOW_BOUNDS_DAYS bound")
        rn.add("extremes_a_slow_share_median", float(pars["slow_share"].median()), unit="",
               note="median share of the recharge through the slow store, two-store fits")
        rn.add("extremes_a_slow_share_max", float(pars["slow_share"].max()), unit="", note="largest slow share, two-store fits")
        rn.add("extremes_a_slow_efold_months_median", float(pars.loc[ident, "slow_efold_months"].median()) if ident.any() else np.nan,
               unit="months", note="median slow e-folding time over the wells where the slow store is identified")
    for r in tab.itertuples():
        rn.add(f"extremes_a_well_{r.well}_{r.period_key}_bias_m_{r.model}", float(r.bias_m), unit="m", well=r.well.upper(),
               note=f"{r.well.upper()}: bias over {r.period}, {MLABEL[r.model]}")
    rn.add("extremes_b_heavy_threshold_mm", heavy_q * 1000, unit="mm", note=f"monthly rainfall at the {config.EXTREMES_HEAVY_MONTH_QUANTILE:.0%} quantile of every month in the climate record")
    rn.add("extremes_b_rain_mean_mm_month", p_month_mean * 1000, unit="mm", note="the climate record's mean monthly rainfall, the departures' baseline (it does not change r)")
    rn.add("extremes_b_climate_first_month", f"{cl.index.min():%Y-%m}", unit="month", note="first month of the climate record the quantile and mean are taken over")
    rn.add("extremes_b_climate_last_month", f"{cl.index.max():%Y-%m}", unit="month", note="last month of that record")
    rn.add("extremes_b_nao_available", str(not nao.empty), unit="text", note="was the private NAO file present (data/NAO_PROVENANCE.md)")
    rn.add("extremes_b_n_candidates", len(cands), unit="candidates", note="candidates tested")
    for p in PERIODS:
        d = sy[sy["period_key"].eq(p)]
        rn.add(f"extremes_b_{p}_n_years", nyr[p], unit="years", note=f"scored calendar years in {PLABEL[p]}")
        rn.add(f"extremes_b_{p}_first_year", str(int(d["year"].min())) if len(d) else "", unit="year", note=f"first scored year in {PLABEL[p]}")
        rn.add(f"extremes_b_{p}_last_year", str(int(d["year"].max())) if len(d) else "", unit="year", note=f"last scored year in {PLABEL[p]}")
    rn.add("extremes_b_n_years", int(len(sy)), unit="years", note="scored years, both periods")
    for r in yr.itertuples():
        rn.add(f"extremes_b_error_m_{r.year}", float(r.error_m_B), unit="m",
               note=f"{r.year}: median over {r.n_wells_B} open-ground wells of each well's mean error, the fitted floor ({'scored' if r.scored else 'not scored'})")
    for c in cands:
        rn.add(f"extremes_b_r_{c}_pooled", rr_[c]["pooled"], unit="", note=f"Pearson r, {clabel[c]} against the annual error, every scored year of both periods")
        for p in PERIODS:
            rn.add(f"extremes_b_r_{c}_{p}", rr_[c][p], unit="", note=f"Pearson r within {PLABEL[p]} alone, n = {nyr[p]}")
        rn.add(f"extremes_b_{c}_supported", str(rr_[c]["supported"]), unit="text", note="config.EXTREMES_* rule B")
    rn.add("extremes_b_best_candidate", best, unit="text", note="the candidate with the largest pooled |r| (the figure's), supported or not")
    rn.add("extremes_b_verdict", vb, unit="text", note="config.EXTREMES_* rule B, fixed before the first run (SQ-12); a weak test")
    rn.save(OUT_39C_REPORT_NUMBERS)
    saved(f"{OUT_39C_REPORT_NUMBERS.name} ({len(rn.rows)} rows)")
    for p in PERIODS:
        result(f"A, {PLABEL[p]} median bias", f"fitted floor {med[(p, 'B')]:+.3f}; two stores {med[(p, 'TS2')]:+.3f}; "
               f"one store {med[(p, 'TS1')]:+.3f} m (n {nfit[p]})")
    result("A verdict", va)
    result("B best candidate", f"{best}: r {rr_[best]['pooled']:+.2f} (within {rr_[best]['8996']:+.2f}, {rr_[best]['0509']:+.2f})")
    result("B verdict", vb)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The two extremes together (SQ-12)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(no_fig=args.no_fig))
