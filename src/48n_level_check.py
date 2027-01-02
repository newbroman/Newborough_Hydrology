"""
48n_level_check.py - Can the record tell a balance level that moves from one held still?
========================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-30: "We shouldn't be hiding weaknesses, we should be
exploring them." Script 48m finds that the open wells' balance level carries about a third of the groundwater dome's movement,
and that a model with such a level is fitted about half a metre shallower than one that holds it still. This step asks whether
either result could come from the method, and whether a moving level predicts years left out of the modern record. The questions
and their rules are SQ-30 to SQ-33 in notes/reference/QUESTION_REGISTER.md.

METHOD
  Artificial records at the open wells on the real rainfall and PET, a reading only where the well has one. Each is made by the
  balance-level model with the coefficients of the real fit, plus that model's own one-month errors drawn at random in runs of
  12 or of 36 months, the same months at every well, so that wells err together as they do. Three cases: the level held still;
  the level carrying Script 48m's share of the dome's shift; the same shift at every well with its own share.
  On every record the share is found as Script 48m finds it (smallest mean squared error of the free run over 2010-26, one share
  for all the wells), and the model is fitted with the level still and with it moving.
  Plain least squares on the monthly change: no months are left out for a dry tube, so the real record is fitted the same way
  here and its numbers differ slightly from Script 48m's.

  Years left out: each two-year block from 2011 to 2024 in turn; coefficients and share set on the other months since 2010 (not on the
  comparison window, which is half as long); mean error in the block.
  A ceiling (SQ-32): the same blocks, and 1989-96 and 2005-09, with a level that carries k x min(shift, C). It sinks with the dome
  but stops rising at C, one number for every well, chosen together with k on the months kept.
  Fresh tests (SQ-33): Ranwell's three headline pairings as Script 44 scores them, and the January 2018 split with the
  coefficients, share and ceiling all set on the fitting side.

OUTPUTS (outputs/48n_level_check/, paths.DIR_48N; --out writes elsewhere, for a trial)
  48n_01_artificial_records.csv, 48n_02_share_recovered.png, 48n_03_years_left_out.csv,
  48n_04_past_periods.csv, 48n_05_fresh_tests.csv, 48n_report_numbers.csv (levelcheck_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-30 (changelog 2026-12-30b; SQ-30 to SQ-33; Martin, NRG coordinator thread, 21:48: "We shouldn't be hiding weaknesses, we should be exploring them"). First issue.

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
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import load_ccw, compare_offset_censored  # noqa: E402
from utils.model_utils import drop_filled, scenario_scales_12  # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, saved, result, track  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48n"
GREEN, GREY, RED = "#1f7a4d", "#8a8a8a", "#b2182b"
CASES = {"still": "level held still", "dome": "level moves with the dome", "same": "same movement at every well"}
NAMES = {**CASES, "ceiling": "level sinks with the dome but stops rising at a ceiling"}


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


class Wells:
    """The open wells on one clock: forcing, the readings' months, and the shift each well's level would carry."""

    def __init__(self, P, E, shifts, fit_from, first, stop):
        self.P, self.E, self.shifts = P, E, shifts
        self.lo, self.first, self.stop = max(fit_from, 1), first, stop          # fits start at lo, runs are scored on first:stop
        a, b, s = config.DOME_SHARE_GRID
        self.grid = np.round(np.arange(a, b + s / 2, s), 6)

    def fit(self, h, sh, k):
        t = np.arange(self.lo, self.stop)
        y, hp = h[t] - h[t - 1], h[t - 1] - k * sh[t]
        ok = np.isfinite(y)
        X = np.c_[self.P[t], -self.E[t], -hp, np.ones(len(t))][ok]
        c = np.linalg.lstsq(X, y[ok], rcond=None)[0]
        b3 = max(c[2], 1e-4)
        return (c[0], c[1], b3, c[3] / b3), t[ok], y[ok] - X @ np.r_[c[:2], b3, c[3]]

    def run(self, f, sh, k):
        u = f[0] * self.P - f[1] * self.E + f[2] * (f[3] + k * sh)
        u[0] = (f[0] * self.P.mean() - f[1] * self.E.mean()) / f[2] + f[3]
        return lfilter([1.0], [1.0, f[2] - 1.0], u)

    def best(self, H, kind):
        """the share with the smallest mean squared error of the free runs, that error, and the still level's"""
        m = np.zeros(len(self.grid))
        for h, sh in zip(H, self.shifts[kind]):
            for i, k in enumerate(self.grid):
                f, *_ = self.fit(h, sh, k)
                e = (self.run(f, sh, k) - h)[self.first:self.stop]
                m[i] += np.nanmean(e ** 2) / len(H)
        return float(self.grid[m.argmin()]), float(m.min()), float(m[0])

    def best_ceiling(self, H):
        """the share and the ceiling chosen together, by the same error"""
        m = np.zeros((len(config.DOME_CEILINGS_M), len(self.grid)))
        for a, c in enumerate(config.DOME_CEILINGS_M):
            for h, sh in zip(H, self.shifts["dome"]):
                s = np.minimum(sh, c)
                for i, k in enumerate(self.grid):
                    m[a, i] += np.nanmean((self.run(self.fit(h, s, k)[0], s, k) - h)[self.first:self.stop] ** 2) / len(H)
        a, i = np.unravel_index(m.argmin(), m.shape)
        return float(self.grid[i]), float(config.DOME_CEILINGS_M[a])

    def summary(self, H, share):
        kd, md, m0 = self.best(H, "dome")
        ks, ms, _ = self.best(H, "same")
        fs = [self.fit(h, sh, 0.0)[0] for h, sh in zip(H, self.shifts["dome"])]
        fd = [self.fit(h, sh, share)[0] for h, sh in zip(H, self.shifts["dome"])]
        return dict(share_dome=kd, share_same=ks, gain=1.0 - md / m0, same_less_dome_mm=1000.0 * (np.sqrt(ms) - np.sqrt(md)),
                    depth_still_m=float(np.median([-f[3] for f in fs])), depth_moving_m=float(np.median([-f[3] for f in fd])),
                    beta_3_still=float(np.median([f[2] for f in fs])), beta_3_moving=float(np.median([f[2] for f in fd])))

    def artificial(self, H, kind, k, block, rng, n):
        """n records made in one case, readings only where the real wells have them"""
        sh = self.shifts["same" if kind == "same" else "dome"]
        fits = [self.fit(h, s, k) for h, s in zip(H, sh)]
        R = np.full((len(self.P), len(H)), np.nan)
        for j, (_f, t, e) in enumerate(fits):
            R[t, j] = e
        R = R[self.first + 1:self.stop]
        some = np.isfinite(R).any(axis=1)
        common = np.zeros((len(R), 1))                                          # a month no well can give an error for: none
        common[some, 0] = np.nanmedian(R[some], axis=1)
        R = np.where(np.isfinite(R), R, common)
        need = self.stop - self.first - 1
        for _ in range(n):
            starts = rng.integers(0, len(R) - block + 1, size=need // block + 1)
            e = np.concatenate([R[s:s + block] for s in starts])[:need]
            out = []
            for j, (h0, s, (f, _t, _e)) in enumerate(zip(H, sh, fits)):
                u = (f[0] * self.P - f[1] * self.E + f[2] * (f[3] + k * s))[self.first + 1:self.stop] + e[:, j]
                h = np.full(len(self.P), np.nan)
                h[self.first:self.stop] = lfilter([1.0], [1.0, f[2] - 1.0], np.r_[self.run(f, s, k)[self.first], u])
                h[np.isnan(h0)] = np.nan
                out.append(h)
            yield out


def plot(T: pd.DataFrame, real: dict, fig_path) -> None:
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(9.0, 3.7))
    d = T[T["block_months"].eq(config.DOME_CHECK_BLOCKS_MO[-1])]
    st = config.DOME_SHARE_GRID[2]
    edges = np.arange(-st / 2, max(d["share_dome"].max(), real["share_dome"]) + st, st)
    for c, col in (("still", GREY), ("dome", GREEN)):
        g = d[d["case"].eq(c)]
        ax.hist(g["share_dome"], bins=edges, color=col, alpha=0.6, label={"still": "made with the level held still", "dome": "made with the level moving"}[c])
        bx.hist(g["depth_still_m"] - g["depth_moving_m"], bins=26, color=col, alpha=0.6, label={"still": "made with the level held still", "dome": "made with the level moving"}[c])
    ax.axvline(real["share_dome"], color=RED, lw=1.8, label="the real wells")
    bx.axvline(real["depth_still_m"] - real["depth_moving_m"], color=RED, lw=1.8, label="the real wells")
    ax.set_xlabel("share of the dome's movement found", fontsize=8.5)
    bx.set_xlabel("how much deeper the still level is fitted (m)", fontsize=8.5)
    for a, t in ((ax, "(a) The share"), (bx, "(b) The fitted level")):
        a.set_title(t, fontsize=9, loc="left")
        a.set_ylabel("artificial records", fontsize=8.5)
        a.tick_params(labelsize=8)
        a.set_ylim(0, a.get_ylim()[1] * 1.28)
        a.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False, records: int | None = None) -> int:
    banner(SCRIPT_ID, "Can the record tell a fitted level that moves from one held still? (SQ-30)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48N
    out.mkdir(parents=True, exist_ok=True)
    n = records or config.DOME_CHECK_RECORDS

    phase(1, "Inputs")
    nw = normalize_well_name
    lev, cols, cl, _master = load_sibling("48e_balance_level.py", "s48e_for_48n").load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Scripts 48h and 48m
    cols = {nw(k): v for k, v in cols.items()}
    wells = [nw(w) for w in open_set_wells()]
    own = pd.read_csv(paths.OUT_48M_SHIFTS, index_col="month", parse_dates=True).reindex(index=cl.index, columns=wells)
    if own.isna().any().any():
        raise SystemExit("48n: Script 48m's shift series do not cover the climate record and the open wells; run 48m first")
    num = pd.read_csv(paths.OUT_48M_REPORT_NUMBERS).set_index("Parameter")["Value"]
    share = {"still": 0.0, "dome": float(num["dome_share_dome"]), "same": float(num["dome_share_same"])}
    at = cl.index.get_loc
    W = Wells(cl["P_m"].to_numpy(), cl["PET"].to_numpy(), {"dome": [own[w].to_numpy() for w in wells], "same": [own.mean(axis=1).to_numpy()] * len(wells)},
              at(pd.Timestamp(config.COMPARISON_WINDOW_START)), at(pd.Timestamp(config.RECORD_FIT_START)), at(pd.Timestamp(config.REFERENCE_CUTOFF_DATE)) + 1)
    H = [lev[cols[w]].reindex(cl.index).to_numpy(float) for w in wells]

    phase(2, "The real wells")
    real = W.summary(H, share["dome"])
    step(f"share {real['share_dome']:g}; level {real['depth_still_m']:.2f} m deep held still, {real['depth_moving_m']:.2f} m moving")
    if abs(real["share_dome"] - share["dome"]) > config.DOME_SHARE_GRID[2] + 1e-9:
        raise SystemExit(f"48n: the plain fit gives a share of {real['share_dome']:g}, Script 48m {share['dome']:g}")

    phase(3, f"Artificial records, {n} in each case")
    rng, rows = np.random.default_rng(config.DOME_CHECK_SEED), []
    for block in config.DOME_CHECK_BLOCKS_MO:
        for case in CASES:
            for i, A in enumerate(track(W.artificial(H, case, share[case], block, rng, n), total=n, label=f"{CASES[case]}, {block} months")):
                rows.append(dict(case=case, block_months=block, record=i + 1, **W.summary(A, share["dome"])))
    T = pd.DataFrame(rows)

    phase(4, "Years left out of the modern record (SQ-31)")
    left = []
    V = Wells(W.P, W.E, W.shifts, W.first, W.first, W.stop)                 # coefficients from the whole modern record, not the comparison window
    yr = cl.index.year
    for y0, y1 in config.DOME_HOLDOUT_YEARS:
        gone = (yr >= y0) & (yr <= y1)
        rest = [np.where(gone, np.nan, h) for h in H]
        rest_wells = [i for i, h in enumerate(H) if np.isfinite(h[gone]).sum() >= config.DOME_HOLDOUT_MIN_MONTHS]
        ks = {"still": (0.0, np.inf), "dome": (V.best(rest, "dome")[0], np.inf), "same": (V.best(rest, "same")[0], np.inf), "ceiling": V.best_ceiling(rest)}
        for form, (k, c) in ks.items():
            for i in rest_wells:
                sh = np.minimum(V.shifts["same" if form == "same" else "dome"][i], c)
                e = (V.run(V.fit(rest[i], sh, k)[0], sh, k) - H[i])[gone]
                left.append(dict(block=f"{y0}-{str(y1)[2:]}", form=form, well=wells[i], share=k, ceiling_m=c, mean_error_m=float(np.nanmean(e))))
    left = pd.DataFrame(left)
    err = left.assign(a=left["mean_error_m"].abs()).groupby(["block", "form"])["a"].median().unstack()
    held = left.groupby(["block", "form"])["share"].first().unstack()
    n_better = {f: int((err[f] < err["still"]).sum()) for f in ("dome", "same", "ceiling")}
    over = err.median()
    print(err.round(3).join(held.add_prefix("share_")).to_string())

    phase(5, "A level that stops rising once the slacks flood (SQ-32)")
    kc, cc = W.best_ceiling(H)
    forms = {"still": (0.0, np.inf), "dome": (real["share_dome"], np.inf), "ceiling": (kc, cc)}
    s39, s39b, s39c = (load_sibling(f, a) for f, a in (("39_ccw_hindcast.py", "s39_for_48n"), ("39b_hindcast_2005_09.py", "s39b_for_48n"), ("39c_hindcast_extremes.py", "s39c_for_48n")))
    obs, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    b9 = pd.read_csv(paths.OUT_39B_PER_WELL)
    b9 = b9[b9["scored"].astype(bool) & b9["group"].eq("open ground") & b9["form"].eq("B")]
    past = {"8996": ([(nw(r.well), obs[obs["code"].eq(r.code)], float(r.datum_offset_m)) for r in pw[s39._open(pw)].itertuples()], obs["month"].max()),
            "0509": ([(nw(w), s39b.well_obs(clean, wc[nw(w)], w), 0.0) for w in b9["well"]], s39b.T1)}
    old = []
    for p, (lst, last) in past.items():
        for w, ob, off in lst:
            i = wells.index(w)
            for form, (k, c) in forms.items():
                s = np.minimum(W.shifts["dome"][i], c)
                r = pd.Series(W.run(W.fit(H[i], s, k)[0], s, k), index=cl.index).loc[:last]
                old.append(dict(period=p, form=form, well=w, mean_error_m=float(s39c.read_errors(ob, off, r).mean())))
    old = pd.DataFrame(old)
    size = old.assign(a=old["mean_error_m"].abs()).groupby(["period", "form"])["a"].median().unstack()
    step(f"share {kc:g}, ceiling {cc:g} m; 1989-96 {size.at['8996', 'ceiling']:.3f} m, 2005-09 {size.at['0509', 'ceiling']:.3f} m")
    lv = pd.DataFrame(np.array(H).T, index=cl.index)[W.first:W.stop]
    flood = (lv >= 0).where(lv.notna()).mean(axis=1)
    at_top = (own[W.first:W.stop] > cc).mean(axis=1) > 0.5
    # the sustained UKCP18 summer change in each form, the recorded weather repeated with the scenario's factors
    mo, inrec = cl.index.month.to_numpy(), np.zeros(len(cl), bool)
    inrec[W.first:W.stop] = True
    dry = inrec & np.isin(mo, config.SUMMER_DRY_CLIMATE_MONTHS)
    pr48 = pd.read_csv(paths.OUT_48M_PROJ)
    ahead = {}
    for scen, sc in config.UKCP18_SCENARIOS.items():
        sP, sE = (np.asarray(x)[mo - 1] for x in scenario_scales_12(sc))
        X = Wells(W.P * sP, W.E * sE, W.shifts, W.lo, W.first, W.stop)
        move = pr48[pr48["scenario"].eq(scen)].set_index("well")["level_shift_m"].reindex(wells).to_numpy() / share["dome"]
        for form, (k, c) in forms.items():
            v = []
            for h, sh, dz in zip(H, W.shifts["dome"], move):
                s0, s1 = np.minimum(sh, c), np.minimum(sh + dz, c)
                f = W.fit(h, s0, k)[0]
                v.append(float((X.run(f, s1, k) - W.run(f, s0, k))[dry].mean()))
            ahead[scen, form] = float(np.median(v))

    phase(6, "Data the ceiling has not seen (SQ-33)")
    ran = pd.read_csv(paths.OUT_44_SERIES, parse_dates=["month"])
    ran = ran[ran["headline"]]
    met = pd.read_csv(paths.OUT_44_METRICS)
    met = met[met["headline"]].assign(_n=lambda d: d["well"].map(nw)).set_index("_n")
    fresh = []
    for w, g in ran.groupby(ran["well"].map(nw)):
        h, sh, ix = H[wells.index(w)], W.shifts["dome"][wells.index(w)], pd.PeriodIndex(g["month"], freq="M")
        ref = W.run(W.fit(h, sh, 0.0)[0], sh, 0.0)
        for form, (k, c) in forms.items():
            s = np.minimum(sh, c)
            dif = pd.Series(W.run(W.fit(h, s, k)[0], s, k) - ref, index=cl.index)
            m = g["model_b_level_m_od"].to_numpy() + ((dif + dif.shift(1)) / 2).reindex(g["month"]).to_numpy()
            v = compare_offset_censored(pd.Series(g["obs_level_m_od"].to_numpy(), index=ix), pd.Series(m, index=ix), float(met.at[w, "ground_m_od"]))["nse_after_offset"]
            fresh.append(dict(test="5153", form=form, well=w, share=k, ceiling_m=c, nse=v))
    cut = at(pd.Timestamp(config.MODEL_AB_SPLIT_DATE))
    for test, (a, b, x, y) in {"fwd": (W.first, cut, cut, W.stop), "rev": (cut, W.stop, W.first, cut)}.items():
        side = Wells(W.P, W.E, W.shifts, a, a, b)
        kept = [np.where((np.arange(len(h)) >= a) & (np.arange(len(h)) < b), h, np.nan) for h in H]
        own_ = {"still": (0.0, np.inf), "dome": (side.best(kept, "dome")[0], np.inf), "ceiling": side.best_ceiling(kept)}
        for w, h, hk, sh in zip(wells, H, kept, W.shifts["dome"]):
            ob = drop_filled(pd.Series(h, index=cl.index).iloc[x:y].dropna(), cols[w]).reindex(cl.index).to_numpy()
            t0 = x + int(np.flatnonzero(np.isfinite(h[x:y]))[0])
            for form, (k, c) in own_.items():
                s = np.minimum(sh, c)
                f = side.fit(hk, s, k)[0]
                u = (f[0] * W.P - f[1] * W.E + f[2] * (f[3] + k * s))[t0 + 1:y]
                e = lfilter([1.0], [1.0, f[2] - 1.0], np.r_[h[t0], u])[1:] - ob[t0 + 1:y]          # started at the first reading, not scored on it
                ok = np.isfinite(e)
                o = ob[t0 + 1:y][ok]
                fresh.append(dict(test=test, form=form, well=w, share=k, ceiling_m=c, nse=1 - float((e[ok] ** 2).sum() / ((o - o.mean()) ** 2).sum()),
                                  mean_error_m=float(e[ok].mean()), sum_sq_m2=float((e[ok] ** 2).sum()), n=int(ok.sum())))
    fresh = pd.DataFrame(fresh)
    f_nse = fresh.groupby(["test", "form"])["nse"].median().unstack()
    f_abs = fresh.assign(a=fresh["mean_error_m"].abs()).groupby(["test", "form"])["a"].median().unstack()
    pool = fresh[fresh["test"].ne("5153")].groupby("form")[["sum_sq_m2", "n"]].sum()
    pool = np.sqrt(pool["sum_sq_m2"] / pool["n"])
    print(f_nse.round(3).to_string())

    phase(7, "Outputs")
    rn = ReportNumbers()

    def add(key, val, u, note):
        rn.add(f"levelcheck_{key}", val, unit=u, note=note)
    add("records", n, "records", "artificial records in each case and run length")
    for k, u in (("share_dome", ""), ("share_same", ""), ("gain", ""), ("same_less_dome_mm", "mm"), ("depth_still_m", "m"), ("depth_moving_m", "m"), ("beta_3_still", "1/month"), ("beta_3_moving", "1/month")):
        add(f"real_{k}", real[k], u, f"the real wells, plain fit: {k.replace('_', ' ')}")
    gap = real["depth_still_m"] - real["depth_moving_m"]
    add("real_gap_m", gap, "m", "the real wells: how much deeper the level is fitted when it is held still")
    ok1, ok2 = [], []
    told = []
    for block in config.DOME_CHECK_BLOCKS_MO:
        g = {c: T[T["case"].eq(c) & T["block_months"].eq(block)] for c in CASES}
        big = int((g["still"]["share_dome"] >= real["share_dome"] - 1e-9).sum())
        shallow = int((g["still"]["depth_moving_m"] <= real["depth_moving_m"]).sum())
        add(f"still_n_share_{block}", big, "records", f"still-level records that give a share as large as the real wells', errors in runs of {block} months")
        add(f"still_n_shallow_{block}", shallow, "records", f"still-level records whose moving fit is as shallow as the real wells', runs of {block} months")
        ok1.append(big <= config.DOME_CHECK_MAX_SHARE * n)
        inside = []
        for c in CASES:
            lo, mid, hi = np.percentile(g[c]["same_less_dome_mm"], (5, 50, 95))
            inside.append((c, lo <= real["same_less_dome_mm"] <= hi))
            for k, u in (("share_dome", ""), ("depth_still_m", "m"), ("depth_moving_m", "m"), ("beta_3_still", "1/month"), ("beta_3_moving", "1/month"), ("same_less_dome_mm", "mm")):
                for p, v in zip(("p5", "med", "p95"), np.percentile(g[c][k], (5, 50, 95))):
                    add(f"{c}_{k}_{block}_{p}", float(v), u, f"{CASES[c]}, runs of {block} months: {k.replace('_', ' ')}, {p}")
        in_ = [np.percentile(g["dome"][k], 5) <= real[k] <= np.percentile(g["dome"][k], 95) for k in ("depth_still_m", "beta_3_still")]
        ok2.append(all(in_) and shallow <= config.DOME_CHECK_MAX_SHARE * n)
        i_ = dict(inside)
        told.append("dome" if i_["dome"] and not i_["same"] else "same" if i_["same"] and not i_["dome"] else "no")
        step(f"runs of {block} months: {big} of {n} still records give the real share; dome or same everywhere: {told[-1]}")
    add("mark_1", int(all(ok1)), "flag", "SQ-30 (1): the movement is not made by the method")
    add("mark_2", int(all(ok2)), "flag", "SQ-30 (2): the deeper level is what holding a moving level still does")
    shape = told[0] if len(set(told)) == 1 else "no"
    add("shape", shape, "text", "SQ-30 (3): the shape the record tells apart, 'no' if neither")
    for b in err.index:
        tag = b.replace("-", "")
        for f in NAMES:
            add(f"left_{tag}_{f}_m", float(err.at[b, f]), "m", f"{b} left out: median size of the wells' mean error, {NAMES[f]}")
        add(f"left_{tag}_share", float(held.at[b, "dome"]), "", f"share of the dome's shift set with {b} left out")
        add(f"left_{tag}_n_wells", int((left["block"].eq(b) & left["form"].eq("still")).sum()), "wells", f"wells scored in {b}")
    for f in NAMES:
        add(f"left_median_{f}_m", float(over[f]), "m", f"the median over the blocks, {NAMES[f]}")
        if f != "still":
            add(f"left_n_better_{f}", n_better[f], "blocks", f"blocks, of {len(err)}, predicted better than with the level held still, {NAMES[f]}")
    good = n_better["dome"] >= config.DOME_HOLDOUT_MIN_BLOCKS
    smaller = bool(over["dome"] < over["still"])
    verdict = "supported" if good and smaller else "in part" if smaller or list(err.index[err["dome"] < err["still"]]) == ["2011-12"] else "not supported"
    add("left_verdict", verdict, "text", "SQ-31 by its rule")
    add("ceiling_share", kc, "", "SQ-32: the share chosen with the ceiling, 2010-26")
    add("ceiling_m", cc, "m", "SQ-32: the most the level may rise above its recent mean, in metres of the whole shift")
    for p, lab in (("8996", "1989-96"), ("0509", "2005-09")):
        for f in forms:
            add(f"past_{p}_{f}_m", float(size.at[p, f]), "m", f"{lab}: median size of the mean error, {NAMES[f]}, plain fits")
    add("ceiling_months", int(at_top.sum()), "months", "months since 2010 when more than half the wells' levels are at the ceiling")
    add("ceiling_flooded_pct", 100 * float(flood[at_top].mean()), "%", "wells read at or above the ground in those months")
    add("ceiling_flooded_else_pct", 100 * float(flood[~at_top].mean()), "%", "the same in the other months")
    for (scen, f), v in ahead.items():
        add(f"summer_{scen}_{f}_m", v, "m", f"UKCP18 {scen}: sustained summer change, {NAMES[f]}, plain fits; a consequence, not tested")
    wet, tol = config.DOME_CEILING_WET, config.DOME_CEILING_TOL_M
    m32 = {1: n_better["ceiling"] >= config.DOME_HOLDOUT_MIN_BLOCKS and bool(over["ceiling"] < over["still"]),
           2: bool(err.at[wet, "ceiling"] <= err.at[wet, "still"] + tol and err.at["2011-12", "ceiling"] < err.at["2011-12", "still"]),
           3: bool(size.at["8996", "ceiling"] <= config.DOME_8996_MAX_M and size.at["0509", "ceiling"] <= size.at["0509", "still"] + tol)}
    v32 = "supported" if all(m32.values()) else "in part" if m32[2] and m32[3] else "not supported"
    for i, ok in m32.items():
        add(f"ceiling_mark_{i}", int(ok), "flag", f"SQ-32 ({i})")
    add("ceiling_verdict", v32, "text", "SQ-32 by its rule")
    for f in forms:
        for t, lab in (("5153", "Ranwell's three headline pairings"), ("fwd", "January 2018 split, forward"), ("rev", "January 2018 split, in reverse")):
            add(f"fresh_{t}_nse_{f}", float(f_nse.at[t, f]), "", f"{lab}: median NSE, {NAMES[f]}")
            if t != "5153":
                add(f"fresh_{t}_abs_{f}_m", float(f_abs.at[t, f]), "m", f"{lab}: median size of the mean error, {NAMES[f]}")
                add(f"fresh_{t}_share_{f}", float(fresh.loc[fresh["test"].eq(t) & fresh["form"].eq(f), "share"].iloc[0]), "", f"{lab}: the share set on the fitting side, {NAMES[f]}")
        add(f"fresh_rmse_{f}_m", float(pool[f]), "m", f"January 2018 split, both ways: root mean square error over all wells and months, {NAMES[f]}")
    add("fresh_rmse_cut_pct", 100 * float(1 - pool["ceiling"] / pool["still"]), "%", "how much smaller that error is with the ceiling than with the level held still")
    nt = config.DOME_FRESH_NSE_TOL
    m33 = {1: bool(f_nse.at["5153", "ceiling"] >= f_nse.at["5153", "still"] - nt),
           2: all(f_nse.at[t, "ceiling"] >= f_nse.at[t, "still"] - nt for t in ("fwd", "rev")) and bool(pool["ceiling"] <= (1 - config.DOME_FRESH_RMSE_CUT) * pool["still"]),
           3: all(f_abs.at[t, "ceiling"] <= f_abs.at[t, "still"] + tol for t in ("fwd", "rev"))}
    v33 = "supported on data not seen" if all(m33.values()) else "in part" if m33[1] and (m33[2] or m33[3]) else "not supported"
    for i, ok in m33.items():
        add(f"fresh_mark_{i}", int(ok), "flag", f"SQ-33 ({i})")
    add("fresh_verdict", v33, "text", "SQ-33 by its rule")
    fresh.to_csv(out / paths.OUT_48N_FRESH.name, index=False, float_format="%.6g")
    old.to_csv(out / paths.OUT_48N_PAST.name, index=False, float_format="%.6g")
    T.to_csv(out / paths.OUT_48N_RECORDS.name, index=False, float_format="%.6g")
    left.to_csv(out / paths.OUT_48N_HOLDOUT.name, index=False, float_format="%.6g")
    if not no_fig:
        plot(T, real, out / paths.OUT_48N_FIG.name)
    rn.save(out / paths.OUT_48N_REPORT_NUMBERS.name)
    saved(f"{paths.DIR_48N.name}: 4 tables, 1 figure, {len(rn.rows)} numbers")
    result("SQ-30", f"(1) {'passes' if all(ok1) else 'fails'}, (2) {'passes' if all(ok2) else 'fails'}, (3) {shape}")
    result("SQ-31", f"{verdict}: better in {n_better['dome']} of {len(err)} blocks, median error {over['dome']:.3f} against {over['still']:.3f} m")
    result("SQ-32", f"{v32}: better in {n_better['ceiling']} of {len(err)} blocks, median error {over['ceiling']:.3f} m")
    result("SQ-33", f"{v33}: pooled split error {pool['ceiling']:.3f} against {pool['still']:.3f} m")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Can the record tell a fitted level that moves from one held still? (SQ-30)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_48N (a trial)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    ap.add_argument("--records", type=int, default=None, help="fewer artificial records, for a trial")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig, records=args.records))
