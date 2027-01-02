"""
48h_moving_level.py - A balance level that moves with the weather of the years before
=====================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-29: "it's about the balance level
shifting in wetter and drier climates. And what we need to be able to do is try and predict that shift if possible." The
question and its rule are SQ-20 in notes/reference/QUESTION_REGISTER.md, written before the first run; config.MOVING_*.

METHOD
  dh = b1 P - b2 PET - b3 (h - d - k W): the balance-level model (Script 48's fitted-floor model B) with a level that moves
  by k times W, the rainfall less evapotranspiration of the 36 months before, as an annual rate, less its 2010-26 mean. k is
  shared by every well; b1, b2, b3 and d are fitted per well by least squares, as the model is.
  1. k is set on 2010-26 alone: the January 2018 split at the 43 open wells of D-392.
  2. It is tested on 1989-96, run from 1930, at Script 39's five open wells; 2005-09 at Script 39b's sixteen is beside it.
  k = 0 must reproduce Script 48's split scores and Script 39's and 39b's errors, or the step stops.

OUTPUTS (outputs/48h_moving_level/, paths.DIR_48H; --out writes elsewhere, for a trial)
  48h_01_sensitivity_grid.csv, 48h_02_past_periods_per_well.csv, 48h_03_moving_level.png, 48h_report_numbers.csv (moving_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-29 (changelog 2026-12-29e; SQ-20; Martin, NRG coordinator thread). First issue.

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
from scipy.optimize import minimize                           # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.config import HEADLINE_LAG, MODEL_AB_SPLIT_DATE, MODEL_B_BETA3_MIN, OPEN_SET_NAME  # noqa: E402
from utils.paths import DIR_48H, OUT_48H_REPORT_NUMBERS, OUT_48H_GRID, OUT_48H_PER_WELL, OUT_48H_FIG  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils import model_utils as mu                           # noqa: E402
from utils.model_utils import drop_filled                     # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, saved, result, track  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48h"
PERIODS = {"8996": "1989–96", "0509": "2005–09"}
GREEN, GREY, BLUE = "#1f7a4d", "#6e6e6e", "#2b6ca3"
MATCH_TOL = 1e-4


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def past_weather(cl: pd.DataFrame, months: int) -> pd.Series:
    """W: rainfall less evapotranspiration of the `months` months before each month, m a year, less its mean over the
    fitted record. Zero (the mean) while the climate record is too short to give it."""
    wb = (cl["P_m"] - cl["PET"]).asfreq("MS")
    w = 12.0 * wb.rolling(months, min_periods=int(config.MOVING_MIN_MONTHS_SHARE * months)).mean().shift(1)
    a, b = pd.Timestamp(config.RECORD_FIT_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    return (w - w.loc[a:b].mean()).fillna(0.0)


def fit(fr: pd.DataFrame, w: pd.Series, k: float) -> tuple:
    """(b1, b2, b3, depth of the balance level at W = 0), with the balance-level model's bound on b3 (D-332)."""
    p, e, y = fr["P"].to_numpy(), fr["PET"].to_numpy(), fr["Delta_h"].to_numpy()
    h = fr["h_prev"].to_numpy() - k * w.reindex(fr.index).to_numpy()
    b = np.linalg.lstsq(np.c_[p, -e, -h, np.ones(len(y))], y, rcond=None)[0]
    if b[2] < MODEL_B_BETA3_MIN:
        c = np.linalg.lstsq(np.c_[p, -e, np.ones(len(y))], y + MODEL_B_BETA3_MIN * h, rcond=None)[0]
        b = np.array([c[0], c[1], MODEL_B_BETA3_MIN, c[2]])
    return float(b[0]), float(b[1]), float(b[2]), float(b[3] / b[2])


def fit_window(h: pd.Series, cl: pd.DataFrame, bound: pd.Series, w: pd.Series, k: float, t0, t1, start: tuple | None) -> tuple:
    """fit() on the comparison window. Where the well was found dry in it, those months enter as levels below the pipe's
    base (D-281), by the likelihood Script 03 fits with (model_utils._censored_negll), its datum moved by k W."""
    fr = mu.build_ssm_frame(h, cl, lag=HEADLINE_LAG).loc[t0:t1]
    lay = mu._censored_layout(h.loc[:t1], cl, bound, HEADLINE_LAG, len(pd.date_range(t0, t1, freq="MS")))
    trans, runs = mu._censored_pieces(lay)
    if not any(len(q[1]) for q in runs):
        return fit(fr, w, k)
    z0 = -k * w.reindex(lay["df"].index).fillna(0.0).to_numpy()
    b = start or fit(fr, w, k)
    th = [*b[:3], b[2] * b[3], b[4] if len(b) > 4 else np.log(0.1)]
    fn = lambda t: mu._censored_negll(np.asarray(t), lay, trans, runs, z0, True)              # noqa: E731
    x = minimize(fn, th, method="BFGS", options={"gtol": 1e-6, "maxiter": 2000}).x
    if x[2] < MODEL_B_BETA3_MIN:
        q = minimize(lambda t: fn(np.insert(t, 2, MODEL_B_BETA3_MIN)), np.delete(x, 2), method="BFGS").x
        x = np.insert(q, 2, MODEL_B_BETA3_MIN)
    return float(x[0]), float(x[1]), float(x[2]), float(x[3] / x[2]), float(x[4])


def run(h0: float, months: pd.DatetimeIndex, cl: pd.DataFrame, w: pd.Series, f: tuple, k: float) -> pd.Series:
    b1, b2, b3, d = f[:4]
    c = cl.reindex(months)
    push = b1 * c["P_m"].to_numpy() - b2 * c["PET"].to_numpy() + b3 * (d + k * w.reindex(months).to_numpy())
    x = np.empty(len(months))
    x[0] = h0
    for i in range(1, len(months)):
        x[i] = x[i - 1] * (1.0 - b3) + push[i]
    return pd.Series(x[1:], index=months[1:])


def nse(o: pd.Series, s: pd.Series) -> float:
    s = s.reindex(o.index)
    ok = s.notna()
    o, s = o[ok], s[ok]
    return 1.0 - float(((o - s) ** 2).sum()) / float(((o - o.mean()) ** 2).sum())


def verdict(k: float, gain: float, shrink: float, rmse0: float, rmse1: float) -> str:
    if k == 0 or gain < config.MOVING_NSE_GAIN:
        return "2010-26 does not set it"
    return "supported" if shrink >= config.MOVING_NARROW_M and rmse1 < rmse0 else "not supported"


def plot(g: pd.DataFrame, k_mod: float, fig_path) -> None:
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.0))
    ax.plot(g["k"], g["nse_fwd"], color=GREEN, label="forward")
    ax.plot(g["k"], g["nse_rev"], color=GREEN, ls="--", label="backward")
    ax.set_ylabel("median NSE, January 2018 split", fontsize=8.5)
    ax.set_title("(a) What 2010–26 asks for", fontsize=9, loc="left")
    for p, c in (("8996", BLUE), ("0509", GREY)):
        bx.plot(g["k"], g[f"bias_{p}_m"], color=c, label=PERIODS[p])
    bx.axhline(0, color="#1b1b1b", lw=0.7)
    bx.set_ylabel("median error, model less observed (m)", fontsize=8.5)
    bx.set_title("(b) What it does to the past periods", fontsize=9, loc="left")
    for a in (ax, bx):
        a.axvline(k_mod, color="#c98b2b", lw=1, ls=":", label=f"set on 2010–26, {k_mod:g}")
        a.set_xlabel("movement of the fitted level (m for each m a year of past weather)", fontsize=8.5)
        a.legend(fontsize=7.5, frameon=False)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "A fitted level that moves with the weather of the years before (SQ-20)", __version__)
    out = Path(out_dir) if out_dir else DIR_48H
    out.mkdir(parents=True, exist_ok=True)
    f_grid, f_well, f_fig, f_rn = (out / p.name for p in (OUT_48H_GRID, OUT_48H_PER_WELL, OUT_48H_FIG, OUT_48H_REPORT_NUMBERS))

    phase(1, "Inputs")
    s48 = load_sibling("48e_balance_level.py", "s48e_for_48h")
    s39 = load_sibling("39_ccw_hindcast.py", "s39_for_48h")
    s39b = load_sibling("39b_hindcast_2005_09.py", "s39b_for_48h")
    s39c = load_sibling("39c_hindcast_extremes.py", "s39c_for_48h")
    lev, cols, cl, _master = s48.load_inputs()
    wells = list(open_set_wells())
    split = pd.Timestamp(MODEL_AB_SPLIT_DATE)
    cw0, cw1 = pd.Timestamp(config.COMPARISON_WINDOW_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    obs_ccw, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {normalize_well_name(c): c for c in clean.columns}
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    pw = pw[s39._open(pw)]
    b9 = pd.read_csv(paths.OUT_39B_PER_WELL)
    b9 = b9[b9["scored"].astype(bool) & b9["group"].eq("open ground") & b9["form"].eq("B")]
    past = {"8996": [(normalize_well_name(r.well), obs_ccw[obs_ccw["code"].eq(r.code)], float(r.datum_offset_m)) for r in pw.itertuples()],
            "0509": [(normalize_well_name(w), s39b.well_obs(clean, wc[normalize_well_name(w)], w), 0.0) for w in b9["well"]]}
    last = {"8996": obs_ccw["month"].max(), "0509": s39b.T1}
    ab = pd.read_csv(paths.OUT_48_MODEL_AB)
    ab.index = ab["well"].map(normalize_well_name)
    a_, b_, s_ = config.MOVING_GRID
    grid = np.round(np.arange(a_, b_ + s_ / 2, s_), 6)
    data = {}
    for w in wells:
        h = lev[cols[w]].dropna()
        q = {}
        for d, tr, te in (("fwd", h[h.index < split], h[h.index >= split]), ("rev", h[h.index >= split], h[h.index < split])):
            q[d] = (s48.build_ssm_frame(tr, cl, lag=HEADLINE_LAG), float(te.iloc[0]),
                    pd.date_range(te.index[0], te.index[-1], freq="MS"), drop_filled(te.iloc[1:], cols[w]))
        data[w] = q
    levels = {k: lev[cols[k]].dropna() for p in past for k, _o, _f in past[p]}
    bounds = {k: mu.dry_bounds(cols[k]) for k in levels}
    warm: dict = {}                                           # each censored fit starts from the last sensitivity's
    info(f"{len(wells)} open wells ({OPEN_SET_NAME}) set the sensitivity; {len(past['8996'])} test it on 1989-96; {len(past['0509'])} in 2005-09")

    def split_scores(w_, k):
        r = {d: [] for d in ("fwd", "rev")}
        for q in data.values():
            for d, (fr, h0, months, o) in q.items():
                r[d].append(nse(o, run(h0, months, cl, w_, fit(fr, w_, k), k)))
        return r

    def past_errors(w_, k):
        rows, fits = [], {}
        for p, lst in past.items():
            months = pd.date_range(cl.index[0], last[p], freq="MS")
            for well, ob, off in lst:
                if (well, k) not in fits:
                    fits[well, k] = fit_window(levels[well], cl, bounds[well], w_, k, cw0, cw1, warm.get(well))
                f = fits[well, k]
                if len(f) > 4:
                    warm[well] = f
                h0 = (f[0] * cl["P_m"].mean() - f[1] * cl["PET"].mean()) / f[2] + f[3]
                e = s39c.read_errors(ob, off, run(h0, months, cl, w_, f, k))
                rows.append(dict(period=p, well=well, k=k, bias_m=float(e.mean()), rmse_m=float(np.sqrt((e ** 2).mean()))))
        return pd.DataFrame(rows)

    phase(2, "The sensitivity, set on 2010-26, and the past periods it was not set on")
    rows, per = [], []
    clw = cl.asfreq("MS")
    clw = clw.fillna(clw.groupby(clw.index.month).transform("mean"))
    cl = clw                                                  # one missing month (June 1941) takes its calendar mean
    for n in (config.MOVING_MONTHS, *config.MOVING_MONTHS_BESIDE):
        w_ = past_weather(cl, n)
        warm.clear()
        for k in track(grid if n == config.MOVING_MONTHS else grid[::2], f"{n} months"):   # the rule's window on the whole grid
            s, e = split_scores(w_, float(k)), past_errors(w_, float(k))
            m = e.groupby("period")[["bias_m", "rmse_m"]].median()
            rows.append(dict(months=n, k=float(k), nse_fwd=float(np.median(s["fwd"])), nse_rev=float(np.median(s["rev"])),
                             nse_mean=float(np.median((np.array(s["fwd"]) + np.array(s["rev"])) / 2)),
                             **{f"{c[:-2]}_{p}_m": float(m.at[p, c]) for p in past for c in ("bias_m", "rmse_m")}))
            per.append(e.assign(months=n))
            if k == 0 and n == config.MOVING_MONTHS:
                bad = [f"{w} {d}: {v:.5f} against {ab.at[w, f'nse_{d}_B']:.5f}" for d in s for w, v in zip(wells, s[d])
                       if abs(v - ab.at[w, f"nse_{d}_B"]) > MATCH_TOL]
                ref = {"8996": pd.read_csv(paths.OUT_39_THREE_FORMS).query("form == 'B'").set_index("well")["bias_m"], "0509": b9.set_index("well")["bias_m"]}
                bad += [f"{r.well} {r.period}: {r.bias_m:+.5f} against {ref[r.period][r.well]:+.5f}" for r in e.itertuples()
                        if abs(r.bias_m - ref[r.period][r.well]) > MATCH_TOL]
                if bad:
                    raise SystemExit("48h: k = 0 does not reproduce the fitted-level model:\n  " + "\n  ".join(bad[:12]))
                info("k = 0 reproduces Scripts 48, 39 and 39b")
    g, per = pd.DataFrame(rows), pd.concat(per, ignore_index=True)

    rn = ReportNumbers()

    def add(key, val, u, note):
        rn.add(f"moving_{key}", val, unit=u, note=note)
    add("n_wells", len(wells), "wells", f"open wells the sensitivity is set at (D-392, {OPEN_SET_NAME})")
    for p, lab in PERIODS.items():
        add(f"n_wells_{p}", len(past[p]), "wells", f"open wells read in {lab}")
    v = None
    for n in (config.MOVING_MONTHS, *config.MOVING_MONTHS_BESIDE):
        q = g[g["months"].eq(n)].reset_index(drop=True)
        z, b = q.iloc[0], q.iloc[int(q["nse_mean"].idxmax())]
        own = q.iloc[int(q["bias_8996_m"].abs().idxmin())]
        x = verdict(b["k"], b["nse_mean"] - z["nse_mean"], abs(z["bias_8996_m"]) - abs(b["bias_8996_m"]), z["rmse_8996_m"], b["rmse_8996_m"])
        s = "" if n == config.MOVING_MONTHS else f"_{n}m"
        where = f"past weather over {n} months"
        add(f"k{s}", b["k"], "m per m/yr", f"SQ-20, {where}: the sensitivity 2010-26 asks for")
        add(f"nse_gain{s}", b["nse_mean"] - z["nse_mean"], "", f"{where}: the split score gained by it (median of each well's mean of forward and backward)")
        for tag, r, lab in (("fixed", z, "a level that does not move"), ("set", b, "the sensitivity set on 2010-26"), ("own", own, "the sensitivity 1989-96 alone asks for (fitted on the test)")):
            for c, u in (("nse_fwd", ""), ("nse_rev", ""), ("bias_8996_m", "m"), ("rmse_8996_m", "m"), ("bias_0509_m", "m"), ("rmse_0509_m", "m")):
                add(f"{c.removesuffix('_m')}_{tag}{s}{'_m' if u else ''}", r[c], u, f"{where}, {lab}: median {c}")
        add(f"k_own{s}", own["k"], "m per m/yr", f"{where}: the sensitivity 1989-96 alone asks for; not a test")
        add(f"verdict{s}", x, "text", f"SQ-20 at {n} months" + ("" if s == "" else " (beside the rule)"))
        step(f"{n} months: 2010-26 asks for k = {b['k']:g} (gain {b['nse_mean'] - z['nse_mean']:+.3f}); 1989-96 error {z['bias_8996_m']:+.3f} -> {b['bias_8996_m']:+.3f} m, 2005-09 {z['bias_0509_m']:+.3f} -> {b['bias_0509_m']:+.3f} m; "
             f"1989-96 alone asks for {own['k']:g}; {x}")
        v = v or x
    k_own = float(rn.rows[[r["Parameter"] for r in rn.rows].index("moving_k_own")]["Value"]) if rn.rows and isinstance(rn.rows[0], dict) else None
    w_ = past_weather(cl, config.MOVING_MONTHS)
    a, b = pd.Timestamp(config.RECORD_FIT_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    for tag, x0, x1, lab in (("modern", a, b, "2010-26"), ("8996", obs_ccw["month"].min(), last["8996"], "1989-96"), ("0509", s39b.T0, s39b.T1, "2005-09")):
        for st in ("min", "max", "mean"):
            add(f"weather_{st}_{tag}_mm_yr", 1000 * float(getattr(w_.loc[x0:x1], st)()), "mm/yr", f"past weather over {config.MOVING_MONTHS} months, less its 2010-26 mean: {st} over {lab}")
    if k_own is not None:
        n50 = pd.read_csv(paths.OUT_50B_REPORT_NUMBERS).set_index("Parameter")["Value"]
        for scen in config.UKCP18_SCENARIOS:
            sh = float(n50[f"projection_{scen}_annual_wb_mm_yr"]) - float(n50["projection_baseline_annual_wb_mm_yr"])
            add(f"extra_fall_{scen}_own_m", -k_own * sh / 1000, "m", f"UKCP18 {scen}: the fall of the fitted level itself at the sensitivity 1989-96 alone asks for, over the sustained annual change of {sh:.0f} mm/yr; illustrative, not a forecast")
    g.to_csv(f_grid, index=False, float_format="%.6g")
    keep = per[per["k"].isin([0.0]) | per["k"].eq(float(g[g["months"].eq(config.MOVING_MONTHS)].reset_index(drop=True).pipe(lambda q: q.loc[q["nse_mean"].idxmax(), "k"]))) | per["k"].eq(k_own)]
    keep[["months", "period", "well", "k", "bias_m", "rmse_m"]].to_csv(f_well, index=False, float_format="%.6g")
    saved(f"{f_grid.name} ({len(g)} rows)")
    saved(f"{f_well.name} ({len(keep)} rows)")
    if not no_fig:
        q = g[g["months"].eq(config.MOVING_MONTHS)].reset_index(drop=True)
        plot(q, float(q.loc[q["nse_mean"].idxmax(), "k"]), f_fig)
        saved(f_fig.name)
    rn.save(f_rn)
    saved(f"{f_rn.name} ({len(rn.rows)} rows)")
    result("SQ-20", v)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="A fitted level that moves with the weather of the years before (SQ-20)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_48H (a trial)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig))
