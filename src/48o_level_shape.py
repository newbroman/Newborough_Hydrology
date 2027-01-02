"""
48o_level_shape.py - Is it the dome that moves the balance level, and does the ceiling come from flooding?
==========================================================================================================

A pipeline step of its own (CLAUDE.md section 1). An outside review of the moving-level tests (Gemini, sent by Martin in the NRG
coordinator thread, 2026-12-30 23:03 UTC) asked for these checks on the existing data. The question and its rules are SQ-34 in
notes/reference/QUESTION_REGISTER.md, written before the run. SQ-34's one run was made in scratch; this step repeats it from
the committed inputs. SQ-34's second part (the high-water ceiling and the earlier periods) is run here.

METHOD
  Fits, months and scores as Script 48n: plain least squares on the monthly change, each two-year block left out in turn, the
  January 2018 split both ways with everything set on the fitting side.
  still, dome, ceiling: Script 48n's three forms.
  store: no dome. The open wells' median b1 P - b2 PET, less its mean, smoothed exponentially and scaled to the spread of the dome's
  mean shift since 2010, the same at every well; its half-life and one share are chosen together.
  spill: an extra drainage bs x (height above a shallow threshold) at each well, bs fitted there and not negative, the threshold one number for
  every well; with the level still (spill) and with the dome's shift (dome_spill).
  high_water: the ceiling not chosen but set at the 90th percentile of the dome's mean shift since 2010, a winter high water.
  Shown beside the rule: the still model's error against the dome's anomaly, month by month; the errors of the wet years at wells that
  flooded and at wells that did not; what each form leaves in its errors; the coefficients; where 1989-96 and 2005-09 lie.

OUTPUTS (outputs/48o_level_shape/, paths.DIR_48O; --out writes elsewhere, for a trial)
  48o_01_scores_per_well.csv, 48o_02_error_against_wetness.png, 48o_03_error_against_wetness.csv,
  48o_04_forms.csv, 48o_report_numbers.csv (levelshape_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-30 (changelog 2026-12-30b; SQ-34; Gemini's review sent by Martin, NRG coordinator thread, 23:03 UTC). First issue.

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
from scipy.stats import spearmanr                             # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils.model_utils import drop_filled                     # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, saved, result, track  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48o"
GREY, RED, BLUE = "#9a9a9a", "#b2182b", "#2b6cb0"
NAMES = {"still": "level held still", "dome": "level moves with the dome", "store": "level moves with a slow store shared by the wells",
         "ceiling": "level sinks with the dome but stops rising at a ceiling", "high_water": "level moves with the dome but stops rising at a winter high water", "spill": "level still, a spill at each well",
         "dome_spill": "level moves with the dome, a spill at each well"}


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


class Forms:
    """Every open well at once: months down, wells across."""

    def __init__(self, P, E, H):
        self.P, self.E, self.H, self.n = P, E, H, H.shape[1]

    def fit(self, H, S, k, z, lo, hi):
        """b1, b2, b3, level, bs at each well"""
        t, F = np.arange(max(lo, 1), hi), np.zeros((self.n, 5))
        for i in range(self.n):
            y, hp = H[t, i] - H[t - 1, i], H[t - 1, i]
            ok = np.isfinite(y)
            X = np.c_[self.P[t], -self.E[t], -(hp - k * S[t, i]), np.ones(len(t))][ok]
            b, bs = np.linalg.lstsq(X, y[ok], rcond=None)[0], 0.0
            if z is not None:
                above = -np.maximum(hp + z, 0)[ok]
                if (above != 0).sum() >= config.DOME_SPILL_MIN_MONTHS:
                    c = np.linalg.lstsq(np.c_[X, above], y[ok], rcond=None)[0]
                    if c[4] > 0:
                        b, bs = c[:4], c[4]
            b3 = max(b[2], 1e-4)
            F[i] = b[0], b[1], b3, b[3] / b3, min(bs, 1 - b3)
        return F

    def run(self, F, S, k, z, start=0, h0=None, stop=None):
        """from the first month in balance with the mean climate, or from h0 at start"""
        stop = stop or len(self.P)
        u = np.outer(self.P, F[:, 0]) - np.outer(self.E, F[:, 1]) + F[:, 2] * (F[:, 3] + k * S)
        h = (F[:, 0] * self.P.mean() - F[:, 1] * self.E.mean()) / F[:, 2] + F[:, 3] if h0 is None else h0
        R = np.full((len(self.P), self.n), np.nan)
        if z is None or not F[:, 4].any():
            for i in range(self.n):
                R[start:stop, i] = lfilter([1.0], [1.0, F[i, 2] - 1.0], np.r_[h[i], u[start + 1:stop, i]])
            return R
        R[start] = h
        for t in range(start + 1, stop):
            h = u[t] + (1 - F[:, 2]) * h - F[:, 4] * np.maximum(h + z, 0)
            R[t] = h
        return R

    def choose(self, H, options, lo, a, b):
        """the option and share with the smallest mean squared error of the free runs over a:b"""
        best = (np.inf,)
        for tag, S, shares, z in options:
            for k in shares:
                e = float(np.nanmean(np.nanmean((self.run(self.fit(H, S, k, z, lo, b), S, k, z) - H)[a:b] ** 2, axis=0)))
                if e < best[0]:
                    best = (e, tag, S, k, z)
        return best


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "Is it the dome that moves the fitted level, and does the ceiling come from flooding? (SQ-34)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48O
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs")
    nw = normalize_well_name
    lev, cols, cl, _master = load_sibling("48e_balance_level.py", "s48e_for_48o").load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Script 48n
    cols, wells = {nw(k): v for k, v in cols.items()}, [nw(w) for w in open_set_wells()]
    own = pd.read_csv(paths.OUT_48M_SHIFTS, index_col="month", parse_dates=True).reindex(index=cl.index, columns=wells)
    if own.isna().any().any():
        raise SystemExit("48o: Script 48m's shift series do not cover the climate record and the open wells; run 48m first")
    P, E, dome = cl["P_m"].to_numpy(), cl["PET"].to_numpy(), own.to_numpy()
    H = np.column_stack([lev[cols[w]].reindex(cl.index).to_numpy(float) for w in wells])
    at, yr = cl.index.get_loc, cl.index.year
    cw, first, stop = at(pd.Timestamp(config.COMPARISON_WINDOW_START)), at(pd.Timestamp(config.RECORD_FIT_START)), at(pd.Timestamp(config.REFERENCE_CUTOFF_DATE)) + 1
    M = Forms(P, E, H)

    phase(2, "The forms")
    F0 = M.fit(H, dome, 0.0, None, cw, stop)
    q = np.median(F0[:, 0]) * P - np.median(F0[:, 1]) * E
    q, mean_shift, store = q - q.mean(), dome.mean(axis=1), {}
    for hl in config.DOME_STORE_HALF_LIVES_MO:
        a = 1 - 0.5 ** (1 / hl)
        x = lfilter([a], [1.0, a - 1.0], np.r_[0.0, q[1:]])
        x = (x - x[cw:stop].mean()) * mean_shift[first:stop].std() / x[first:stop].std()
        store[hl] = np.repeat(x[:, None], M.n, axis=1)
    a, b, s = config.DOME_SHARE_GRID
    grid = np.round(np.arange(a, b + s / 2, s), 6)
    a, b, s = config.DOME_SPILL_SHARES
    few = np.round(np.arange(a, b + s / 2, s), 6)
    cap = np.percentile(mean_shift[first:stop], config.DOME_HIGH_WATER_PCT)
    forms = {"still": [(0, dome, [0.0], None)], "dome": [(0, dome, grid, None)],
             "store": [(hl, S, grid[grid <= config.DOME_STORE_MAX_SHARE + 1e-9], None) for hl, S in store.items()],
             "ceiling": [(c, np.minimum(dome, c), grid, None) for c in config.DOME_CEILINGS_M],
             "high_water": [(float(cap), np.minimum(dome, cap), grid, None)],
             "spill": [(z, dome, [0.0], z) for z in config.DOME_SPILL_DEPTHS_M],
             "dome_spill": [(z, dome, few, z) for z in config.DOME_SPILL_DEPTHS_M]}

    phase(3, "Years left out, and the January 2018 split")
    rows, cut = [], at(pd.Timestamp(config.MODEL_AB_SPLIT_DATE))
    jobs = [("block", y) for y in config.DOME_HOLDOUT_YEARS] + [("fwd", (first, cut, cut, stop)), ("rev", (cut, stop, first, cut))]
    for kind, v in track(jobs, total=len(jobs), label="tests"):
        for form, options in forms.items():
            if kind == "block":
                gone = (yr >= v[0]) & (yr <= v[1])
                kept = np.where(gone[:, None], np.nan, H)
                _e, tag, S, k, z = M.choose(kept, options, first, first, stop)
                D = M.run(M.fit(kept, S, k, z, first, stop), S, k, z) - H
                for i, w in enumerate(wells):
                    if np.isfinite(H[gone, i]).sum() >= config.DOME_HOLDOUT_MIN_MONTHS:
                        rows.append(dict(test=f"{v[0]}-{str(v[1])[2:]}", form=form, option=tag, share=k, well=w, mean_error_m=float(np.nanmean(D[gone, i]))))
                continue
            lo, hi, x, y = v
            t = np.arange(len(P))
            kept = np.where(((t >= lo) & (t < hi))[:, None], H, np.nan)
            _e, tag, S, k, z = M.choose(kept, options, lo, lo, hi)
            F = M.fit(kept, S, k, z, lo, hi)
            for i, w in enumerate(wells):
                t0 = x + int(np.flatnonzero(np.isfinite(H[x:y, i]))[0])
                R = M.run(F, S, k, z, t0, np.where(np.isfinite(H[t0]), H[t0], 0.0), y)[t0 + 1:y, i]          # started at the first reading, not scored on it
                ob = drop_filled(pd.Series(H[:, i], index=cl.index).iloc[x:y].dropna(), cols[w]).reindex(cl.index).to_numpy()[t0 + 1:y]
                ok = np.isfinite(R - ob)
                e, o = (R - ob)[ok], ob[ok]
                rows.append(dict(test=kind, form=form, option=tag, share=k, well=w, mean_error_m=float(e.mean()),
                                 nse=1 - float((e ** 2).sum() / ((o - o.mean()) ** 2).sum()), sum_sq_m2=float((e ** 2).sum()), n=int(ok.sum())))
    T = pd.DataFrame(rows)
    B = T[~T["test"].isin(["fwd", "rev"])]
    err = B.assign(a=B["mean_error_m"].abs()).groupby(["test", "form"])["a"].median().unstack()[list(forms)]
    pool = T[T["test"].isin(["fwd", "rev"])].groupby("form")[["sum_sq_m2", "n"]].sum()
    pool, nse = np.sqrt(pool["sum_sq_m2"] / pool["n"]), T[T["test"].isin(["fwd", "rev"])].groupby(["test", "form"])["nse"].median().unstack()
    print(err.round(3).to_string())

    phase(4, "What each form leaves, and where the still level's error bends")
    full, runs = [], {}
    for form, options in forms.items():
        e, tag, S, k, z = M.choose(H, options, cw, first, stop)
        F = M.fit(H, S, k, z, cw, stop)
        runs[form] = (H - M.run(F, S, k, z))[first:stop]
        left = pd.DataFrame(runs[form])
        full.append(dict(form=form, option=tag, share=k, rmse_m=float(np.sqrt(e)), beta_1=float(np.median(F[:, 0])), beta_2=float(np.median(F[:, 1])),
                         beta_3=float(np.median(F[:, 2])), depth_m=-float(np.median(F[:, 3])),
                         **{f"autocorr_{g}": float(np.nanmedian([left[i].corr(left[i].shift(g)) for i in left])) for g in config.DOME_SHAPE_LAGS_MO}))
    full = pd.DataFrame(full).set_index("form")
    shape = pd.DataFrame(dict(anomaly_m=np.median(dome[first:stop], axis=1), error_m=np.nanmedian(runs["still"], axis=1)), index=cl.index[first:stop])
    # the earlier periods on the same axes, from the still model run from the first month of the climate record
    F = M.fit(H, dome, 0.0, None, cw, stop)
    R0 = pd.DataFrame(M.run(F, dome, 0.0, None), index=cl.index, columns=wells)
    s39, s39b, s39c = (load_sibling(f, a) for f, a in (("39_ccw_hindcast.py", "s39_for_48o"), ("39b_hindcast_2005_09.py", "s39b_for_48o"), ("39c_hindcast_extremes.py", "s39c_for_48o")))
    obs, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    pw, b9 = pd.read_csv(paths.OUT_39_PER_WELL), pd.read_csv(paths.OUT_39B_PER_WELL)
    b9 = b9[b9["scored"].astype(bool) & b9["group"].eq("open ground") & b9["form"].eq("B")]
    old = {"1989-96": [(nw(r.well), obs[obs["code"].eq(r.code)], float(r.datum_offset_m), obs["month"].max()) for r in pw[s39._open(pw)].itertuples()],
           "2005-09": [(nw(w), s39b.well_obs(clean, wc[nw(w)], w), 0.0, s39b.T1) for w in b9["well"]]}
    early = []
    for p, lst in old.items():
        e = pd.concat({w: -s39c.read_errors(ob, off, R0[w].loc[:last]) for w, ob, off, last in lst}, axis=1)
        early.append(pd.DataFrame(dict(period=p, anomaly_m=pd.DataFrame(dome, cl.index, wells)[list(e.columns)].reindex(e.index).where(e.notna()).median(axis=1), error_m=e.median(axis=1), n_wells=e.notna().sum(axis=1))))
    early = pd.concat(early)
    slope = lambda d: np.polyfit(d["anomaly_m"], d["error_m"], 1)[0]
    parts = lambda d: (d[d["anomaly_m"] < 0], d[d["anomaly_m"] >= 0])
    low, high = (slope(d) for d in parts(shape))
    lines = [np.polyfit(d["anomaly_m"], d["error_m"], 1) for d in parts(shape)]
    early["from_the_lines_m"] = np.where(early["anomaly_m"] < 0, np.polyval(lines[0], early["anomaly_m"]), np.polyval(lines[1], early["anomaly_m"]))
    was = early.groupby("period")[["anomaly_m", "error_m", "from_the_lines_m"]].mean()
    print(was.round(3).to_string())
    kd = float(full.at["dome", "share"])
    lvl = M.fit(H, dome, kd, None, cw, stop)[:, 3] + kd * dome[first:stop]
    n_ground, n_high = int((lvl.max(axis=0) >= 0).sum()), int((lvl.max(axis=0) >= np.nanpercentile(H[first:stop], config.DOME_WELL_HIGH_PCT, axis=0)).sum())
    rng, by_year, boot = np.random.default_rng(config.DOME_CHECK_SEED), dict(list(shape.groupby(shape.index.year))), []
    for _ in range(config.DOME_SHAPE_BOOT):
        d = pd.concat([by_year[y] for y in rng.choice(list(by_year), len(by_year))])
        x, y = parts(d)
        if min(len(x), len(y)) > 12:
            boot.append(slope(x) - slope(y))
    lo95, hi95 = np.percentile(boot, [2.5, 97.5])
    groups = shape.groupby(pd.qcut(shape["anomaly_m"], config.DOME_SHAPE_BINS), observed=True).mean()
    wet = config.DOME_CEILING_WET
    w = B[B["test"].eq(wet) & B["form"].eq("dome")].set_index("well")["mean_error_m"]
    top = pd.Series(np.nanmax(H[(yr >= int(wet[:4])) & (yr <= int(wet[:4]) + 1)], axis=0), wells).reindex(w.index)
    flooded = top >= 0
    step(f"slope {low:.2f} below today's mean, {high:.2f} above; wet years, flooded wells {w[flooded].median():.3f} m, others {w[~flooded].median():.3f} m")

    phase(5, "Outputs")
    rn = ReportNumbers()
    add = lambda k, v, u, note: rn.add(f"levelshape_{k}", v, unit=u, note=note)
    dry, mean = "2011-12", err.mean()
    for f in forms:
        add(f"left_mean_{f}_m", float(mean[f]), "m", f"mean over the seven left-out blocks of the median size of the wells' mean error, {NAMES[f]}")
        for b_ in (dry, wet):
            add(f"left_{b_.replace('-', '')}_{f}_m", float(err.at[b_, f]), "m", f"{b_} left out: median size of the wells' mean error, {NAMES[f]}")
        add(f"split_rmse_{f}_m", float(pool[f]), "m", f"January 2018 split, both ways: root mean square error over all wells and months, {NAMES[f]}")
        for d in ("fwd", "rev"):
            add(f"split_{d}_nse_{f}", float(nse.at[d, f]), "", f"January 2018 split, {d}: median NSE, {NAMES[f]}")
        add(f"beta_3_{f}", float(full.at[f, "beta_3"]), "per month", f"median drainage coefficient, {NAMES[f]}")
        add(f"depth_{f}_m", float(full.at[f, "depth_m"]), "m", f"median depth of the fitted level below ground, {NAMES[f]}")
        for g in config.DOME_SHAPE_LAGS_MO:
            add(f"autocorr_{g}_{f}", float(full.at[f, f"autocorr_{g}"]), "", f"median well's correlation of its errors {g} months apart, {NAMES[f]}")
    lives = T[T["form"].eq("store")]["option"]
    add("store_half_life_min_months", int(lives.min()), "months", "shortest half-life the store chose in any test")
    add("store_half_life_max_months", int(lives.max()), "months", "longest half-life the store chose in any test")
    add("store_half_life_months", int(full.at["store", "option"]), "months", "half-life the store chose on the whole record since 2010")
    add("bend_slope_dry", float(low), "m per m", "still level: the wells' median error against the dome's anomaly, months below today's mean")
    add("bend_slope_wet", float(high), "m per m", "the same, months above it")
    add("bend_difference", float(low - high), "m per m", "the first slope less the second")
    add("bend_difference_lo", float(lo95), "m per m", "its 95 % interval, years drawn whole, lower")
    add("bend_difference_hi", float(hi95), "m per m", "its 95 % interval, years drawn whole, upper")
    add("driest_group_error_m", float(groups["error_m"].iloc[0]), "m", f"mean error (observed less model) in the driest of {config.DOME_SHAPE_BINS} equal groups of months")
    add("wettest_group_error_m", float(groups["error_m"].iloc[-1]), "m", "the same in the wettest group")
    add("wet_flooded_n", int(flooded.sum()), "wells", f"{wet}: wells whose highest reading was at or above the ground")
    add("wet_dry_ground_n", int((~flooded).sum()), "wells", f"{wet}: wells that did not flood")
    add("wet_flooded_m", float(w[flooded].median()), "m", f"{wet} left out, level moving with the dome: median error at the wells that flooded")
    add("wet_dry_ground_m", float(w[~flooded].median()), "m", "the same at the wells that did not")
    add("wet_rho", float(spearmanr(w, top).statistic), "", "rank correlation of that error with the well's highest reading")
    tol = config.DOME_STORE_TOL_M
    A = bool(mean["store"] <= mean["dome"] + tol and pool["store"] <= (1 + config.DOME_STORE_TOL_POOLED) * pool["dome"])
    S_ = bool(err.at[wet, "dome_spill"] <= err.at[wet, "still"] + config.DOME_SPILL_TOL_M and err.at[dry, "dome_spill"] <= err.at[dry, "dome"] + config.DOME_SPILL_TOL_M
              and mean["dome_spill"] <= mean["ceiling"] + tol)
    C = bool(mean["high_water"] <= mean["ceiling"] + tol and err.at[wet, "high_water"] <= err.at[wet, "ceiling"] + config.DOME_SPILL_TOL_M)
    add("mark_c", int(C), "flag", "SQ-34 (C): a ceiling at a winter high water does as well as the chosen one")
    add("high_water_m", float(cap), "m", f"that ceiling, metres of the whole shift: the {config.DOME_HIGH_WATER_PCT:.0f}th percentile since 2010")
    add("level_reaches_ground_n", n_ground, "wells", "wells whose fitted level, moving both ways, ever reaches the ground since 2010")
    add("level_reaches_high_n", n_high, "wells", f"wells where it ever reaches the {config.DOME_WELL_HIGH_PCT:.0f}th percentile of the well's own readings")
    for p in was.index:
        for c, k in (("anomaly_m", "anomaly"), ("error_m", "error"), ("from_the_lines_m", "from_lines")):
            add(f"past_{p.replace('-', '')}_{k}_m", float(was.at[p, c]), "m", f"{p}, mean over the months: " + {"anomaly": "the dome's anomaly", "error": "observed less the still model", "from_lines": "what the two lines fitted since 2010 give"}[k])
    add("mark_a", int(A), "flag", "SQ-34 (A): a shared slow store does as well as the dome")
    add("mark_b", int(S_), "flag", "SQ-34 (B): a spill at each well mends the wet years and keeps the dry ones")
    T.to_csv(out / paths.OUT_48O_SCORES.name, index=False, float_format="%.6g")
    pd.concat([shape.assign(period="since 2010", n_wells=np.isfinite(runs["still"]).sum(axis=1)), early]).rename_axis("month").to_csv(out / paths.OUT_48O_SHAPE.name, float_format="%.6g")
    full.to_csv(out / paths.OUT_48O_FORMS.name, float_format="%.6g")
    rn.save(out / paths.OUT_48O_REPORT_NUMBERS.name)
    if not no_fig:
        apply_house_style()
        fig, ax = plt.subplots(figsize=(6.4, 3.9))
        y = shape.index.year
        for sel, col, lab in ((~y.isin([2011, 2012, 2015, 2016]), GREY, "other months since 2010"), (y.isin([2011, 2012]), RED, "2011–12, dry"), (y.isin([2015, 2016]), BLUE, "2015–16, wet")):
            ax.scatter(shape["anomaly_m"][sel], shape["error_m"][sel], s=13, color=col, label=lab, zorder=3 if col != GREY else 2)
        for p, mk in (("1989-96", "^"), ("2005-09", "s")):
            d = early[early["period"].eq(p)]
            ax.scatter(d["anomaly_m"], d["error_m"], s=14, marker=mk, facecolor="none", edgecolor="black", lw=0.6, label=p.replace("-", "–") + f" ({int(d['n_wells'].max())} wells)", zorder=3)
        for d in parts(shape):
            x = np.array([d["anomaly_m"].min(), d["anomaly_m"].max()])
            ax.plot(x, np.polyval(np.polyfit(d["anomaly_m"], d["error_m"], 1), x), color="black", lw=1.4, zorder=4)
        ax.axhline(0, color="black", lw=0.6)
        ax.axvline(0, color="black", lw=0.6)
        ax.set_xlabel("the modelled dome's movement, against its recent mean (m)", fontsize=8.5)
        ax.set_ylabel("observed less model, level held still (m)", fontsize=8.5)
        ax.tick_params(labelsize=8)
        ax.legend(fontsize=7.5, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=3, frameon=False)
        fig.tight_layout()
        render_figure(fig, out / paths.OUT_48O_FIG.name)
        plt.close(fig)
    saved(f"{out.name}: 3 tables, {0 if no_fig else 1} figure")
    result("SQ-34", f"(A) {'passes' if A else 'fails'}: shared store {pool['store']:.3f} m, dome {pool['dome']:.3f} m; (B) {'passes' if S_ else 'fails'}; (C) {'passes' if C else 'fails'}")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    ap.add_argument("--no-fig", action="store_true")
    a = ap.parse_args()
    raise SystemExit(main(a.out, a.no_fig))
