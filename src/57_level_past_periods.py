#!/usr/bin/env python3
"""
57_level_past_periods.py - Did the fitted level stand lower in 1989-96 and higher in 2005-09?
=============================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2027-01-01 21:33 UTC: "the object is to see if we
can detect shifts big enough to predict the falls in the 2080s. So let's look back at the 2005-09 period"; 21:35 UTC: "please
write it up". SQ-47 in notes/reference/QUESTION_REGISTER.md: a description, with no mark.

METHOD
  Wells: the open-ground wells Scripts 39 (1989-96) and 39b (2005-09) score. The fitted-level model is fitted by plain least squares
  on January 2010 to the cutoff, and its coefficients held. In any other stretch, the mean monthly change that rain, PET and
  drainage leave unexplained, divided by beta_3, is how far the level would have to move to explain it. By construction the shift
  over 2010-26 is zero.
  The same with beta_3 set from the readings alone (the lag-one correlation of the departures from the calendar-month mean,
  2010-26) and the rest refitted.
  What a still level can show: invented records from 1988 at the same wells, months read and weather, with the level still and the
  wells' own one-month errors of 2010-26 drawn in runs of 12 or of 36 months, the same months at every well; refitted and measured
  the same way. The band is the 2.5th to 97.5th percentile of the median shift, the wider of the two run lengths at each end.
  The errors of 1989-91 are larger than these, because Llanfaglan was not read before July 1991; the band does not know that.
  Ahead: the 1989-96 shift over its fall in rainfall less PET, times the fall the UKCP18 factors give. A straight line, not a test.

OUTPUTS (outputs/57_level_past_periods/, paths.DIR_57; --out writes elsewhere, for a trial)
  57_01_shift_by_period.csv, 57_02_shift_per_well.csv, 57_03_shift_by_period.png, 57_report_numbers.csv (levelperiod_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # 2027-01-01 (changelog 2027-01-01zf; SQ-47; Martin, NRG coordinator thread, 21:33 and 21:35 UTC). First issue.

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
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils.model_utils import scenario_scales_12              # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, saved  # noqa: E402

SCRIPT_ID = "57"
#            first, last year, fewest monthly changes a well needs
PERIODS = [(1989, 1996, 40), (1989, 1992, 20), (1993, 1996, 20), (2005, 2009, 24), (2005, 2006, 9), (2007, 2007, 9), (2008, 2008, 9), (2009, 2009, 9),
           (2011, 2012, 14), (2013, 2014, 14), (2015, 2016, 14), (2017, 2019, 20), (2020, 2021, 14), (2022, 2023, 14), (2024, 2025, 14)]
SHOWN = ["1989-92", "1993-96", "2005-06", "2007", "2008", "2009", "2011-12", "2013-14", "2015-16", "2017-19", "2020-21", "2022-23", "2024-25"]
RECORDS, RUNS, SEED, FROM = 1000, (12, 36), 57, "1988-01-01"


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


class Clock:
    """The climate record and the fit: one place for the month indices."""

    def __init__(self, cl: pd.DataFrame):
        self.ix, self.P, self.E = cl.index, cl["P_m"].to_numpy(), cl["PET"].to_numpy()
        self.a, self.z = self.at(config.RECORD_FIT_START), self.at(config.REFERENCE_CUTOFF_DATE) + 1
        yr, n = cl.index.year.to_numpy(), np.arange(len(cl))
        self.mo, self.rec = cl.index.month.to_numpy(), (n >= self.a) & (n < self.z)
        self.blocks = [(yr >= y0) & (yr <= y1) & (n < self.z) for y0, y1, _ in PERIODS]

    def at(self, t) -> int:
        return self.ix.get_loc(pd.Timestamp(t))

    def fit(self, h, b3=None):
        t = np.arange(self.a + 1, self.z)
        y, hp = h[t] - h[t - 1], h[t - 1]
        ok = np.isfinite(y)
        X = np.c_[self.P[t], -self.E[t], np.ones(len(t))]
        if b3 is None:
            c = np.linalg.lstsq(np.c_[X, -hp][ok], y[ok], rcond=None)[0]
            b3 = max(c[3], 1e-4)
        else:
            c = np.linalg.lstsq(X[ok], (y + b3 * hp)[ok], rcond=None)[0]
        return c[0], c[1], b3, c[2] / b3

    def left(self, h, f):
        """the monthly change the model leaves unexplained"""
        e = np.full(len(h), np.nan)
        e[1:] = h[1:] - h[:-1] - (f[0] * self.P[1:] - f[1] * self.E[1:] - f[2] * (h[:-1] - f[3]))
        return e

    def shifts(self, h, f):
        e = self.left(h, f)
        return [float(np.nanmean(e[m])) / f[2] if np.isfinite(e[m]).sum() >= n else np.nan for m, (*_, n) in zip(self.blocks, PERIODS)]

    def readings_b3(self, h):
        s = pd.Series(np.where(self.rec, h, np.nan))
        x = s - s.groupby(self.mo).transform("mean")
        return float(1 - x.corr(x.shift(1)))


def figure(S: pd.DataFrame, W: pd.DataFrame, path) -> None:
    apply_house_style()
    q = S.set_index("period").loc[SHOWN]
    x = np.arange(len(q))
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ax.bar(x, q["still_high_m"] - q["still_low_m"], bottom=q["still_low_m"], width=0.8, color="0.88", label="what a level that never moved can show")
    for i, p in enumerate(SHOWN):
        v = W[p].dropna()
        ax.scatter(np.full(len(v), i), v, s=14, color="#8a8a8a", zorder=2, label="each well" if i == 0 else None)
    ax.scatter(x, q["shift_median_m"], marker="_", s=260, lw=3, color="#1f7a4d", zorder=3, label="median well")
    ax.axhline(0, color="k", lw=0.8)
    ax.set_xticks(x, [f"{p[:4]}–\n20{p[5:]}\n({n})".replace("1989–\n20", "1989–\n19").replace("1993–\n20", "1993–\n19") if "-" in p else f"{p}\n\n({n})" for p, n in zip(SHOWN, q["n_wells"])], fontsize=8, rotation=0)
    ax.set_xlabel("Period (wells)")
    ax.set_ylabel("Shift of the fitted level (m)")
    ax.legend(frameon=False, fontsize=8.5, loc="upper right")
    fig.tight_layout()
    render_figure(fig, path)


def main(out_dir: Path | None = None) -> int:
    banner(SCRIPT_ID, "Did the fitted level stand lower in 1989-96 and higher in 2005-09? (SQ-47)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_57
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs")
    nw = normalize_well_name
    lev, cols, cl, _ = load_sibling("48e_balance_level.py", "s48e_for_57").load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Scripts 48h, 48m and 48n
    cols, C = {nw(k): v for k, v in cols.items()}, Clock(cl)
    s39, s39b = load_sibling("39_ccw_hindcast.py", "s39_for_57"), load_sibling("39b_hindcast_2005_09.py", "s39b_for_57")
    obs, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    pw = pw[s39._open(pw)]
    b9 = pd.read_csv(paths.OUT_39B_PER_WELL)
    b9 = b9[b9["scored"].astype(bool) & b9["group"].eq("open ground") & b9["form"].eq("B")]
    early = [(nw(r.well), obs[obs["code"].eq(r.code)], float(r.datum_offset_m)) for r in pw.itertuples()] + [(nw(w), s39b.well_obs(clean, wc[nw(w)], w), 0.0) for w in b9["well"]]
    wells = sorted({w for w, *_ in early})
    L = {w: np.where(C.rec, lev[cols[w]].reindex(cl.index).to_numpy(float), np.nan) for w in wells}
    for w, o, off in early:
        o = o[~o["censored_at_pipe_base"].astype(bool)]
        i = C.ix.get_indexer(pd.DatetimeIndex(o["month"]))
        L[w][i[i >= 0]] = o["depth_m_bg"].to_numpy(float)[i >= 0] + (off if np.isfinite(off) else 0.0)
    step(f"{len(wells)} wells: {len(pw)} read in 1989-96, {len(b9)} in 2005-09")

    phase(2, "The shifts")
    names = [f"{a}" if a == b else f"{a}-{b % 100:02d}" for a, b, _ in PERIODS]
    F = {w: C.fit(L[w]) for w in wells}
    W = pd.DataFrame({w: C.shifts(L[w], F[w]) for w in wells}, index=names).T.rename_axis("well")
    R = pd.DataFrame({w: C.shifts(L[w], C.fit(L[w], C.readings_b3(L[w]))) for w in wells}, index=names).T

    phase(3, f"Invented records whose level is still, {RECORDS} for each length of run")
    t = np.arange(C.a + 1, C.z)
    err = np.nan_to_num(np.array([C.left(L[w], F[w])[t] for w in wells]))
    s0 = C.at(FROM)
    T, rng, band = np.arange(s0 + 1, C.z), np.random.default_rng(SEED), []
    u0 = {w: F[w][0] * C.P - F[w][1] * C.E + F[w][2] * F[w][3] for w in wells}
    start = {w: F[w][3] + (F[w][0] * C.P.mean() - F[w][1] * C.E.mean()) / F[w][2] for w in wells}
    for run in RUNS:
        M = []
        for _ in range(RECORDS):
            j = np.concatenate([np.arange(k, k + run) % len(t) for k in rng.integers(0, len(t), len(T) // run + 2)])[:len(T)]
            q = []
            for i, w in enumerate(wells):
                h = np.full(len(C.P), np.nan)
                h[s0:C.z] = lfilter([1.0], [1.0, F[w][2] - 1.0], np.r_[start[w], u0[w][T] + err[i, j]])
                h[~np.isfinite(L[w])] = np.nan
                q.append(C.shifts(h, C.fit(h)))
            M.append(np.nanmedian(q, axis=0))
        band.append(np.percentile(np.array(M), [2.5, 97.5], axis=0))
    low, high = np.min([b[0] for b in band], axis=0), np.max([b[1] for b in band], axis=0)

    phase(4, "Against the climate")
    mm = lambda m, P=C.P, E=C.E: 12000 * float((P - E)[m].mean())          # noqa: E731
    now = mm(C.rec)
    S = pd.DataFrame(dict(period=names, n_wells=W.notna().sum().to_numpy(), shift_median_m=W.median().to_numpy(), shift_min_m=W.min().to_numpy(), shift_max_m=W.max().to_numpy(),
                          n_wells_up=(W > 0).sum().to_numpy(), shift_readings_b3_m=R.median().to_numpy(), still_low_m=low, still_high_m=high, surplus_mm_yr=[mm(m) for m in C.blocks]))
    S["outside_still"] = (S["shift_median_m"] < S["still_low_m"]) | (S["shift_median_m"] > S["still_high_m"])
    print(S.round(2).to_string(index=False))
    rn = ReportNumbers()
    for r in S.itertuples():
        k = r.period.replace("-", "_")
        rn.add(f"levelperiod_{k}_shift_m", r.shift_median_m, unit="m", note=f"{r.period}: shift of the fitted level from its 2010-26 value, median of {r.n_wells} open wells")
        rn.add(f"levelperiod_{k}_readings_b3_shift_m", r.shift_readings_b3_m, unit="m", note=f"{r.period}: the same with beta_3 set from the readings alone")
        rn.add(f"levelperiod_{k}_n_wells", float(r.n_wells), unit="wells", note=f"{r.period}: wells with enough months")
        rn.add(f"levelperiod_{k}_n_wells_up", float(r.n_wells_up), unit="wells", note=f"{r.period}: wells whose shift is above zero")
        rn.add(f"levelperiod_{k}_still_low_m", r.still_low_m, unit="m", note=f"{r.period}: 2.5th percentile of the median shift in records whose level is still")
        rn.add(f"levelperiod_{k}_still_high_m", r.still_high_m, unit="m", note=f"{r.period}: 97.5th percentile of the same")
        rn.add(f"levelperiod_{k}_surplus_mm_yr", r.surplus_mm_yr, unit="mm/yr", note=f"{r.period}: rainfall less PET")
    for w, v in W["1989-96"].dropna().items():
        rn.add(f"levelperiod_1989_96_{w}_shift_m", float(v), unit="m", note=f"1989-96: shift at {w.upper()}")
    rn.add("levelperiod_now_surplus_mm_yr", now, unit="mm/yr", note="rainfall less PET, January 2010 to the cutoff")
    a = S.set_index("period").loc["1989-96"]
    pr = pd.read_csv(paths.OUT_48M_PROJ).groupby("scenario")[["still_summer_m", "level_shift_m"]].median()
    for scen, sc in config.UKCP18_SCENARIOS.items():
        sP, sE = (np.asarray(v)[C.mo - 1] for v in scenario_scales_12(sc))
        s = mm(C.rec, C.P * sP, C.E * sE)
        d = a["shift_median_m"] * (s - now) / (a["surplus_mm_yr"] - now)
        rn.add(f"levelperiod_{scen}_surplus_mm_yr", s, unit="mm/yr", note=f"rainfall less PET of 2010-26 with the UKCP18 {scen} factors")
        rn.add(f"levelperiod_{scen}_scaled_shift_m", d, unit="m", note=f"UKCP18 {scen}: the 1989-96 shift scaled by the fall in rainfall less PET, a straight line")
        rn.add(f"levelperiod_{scen}_scaled_summer_m", float(d + pr.at[scen, "still_summer_m"]), unit="m", note=f"UKCP18 {scen}: that shift added to the summer change with the level held still (Script 48m)")
        step(f"{scen}: {s:.0f} mm a year; scaled shift {d:.2f} m (moving form {pr.at[scen, 'level_shift_m']:.2f}); with the still fall {d + pr.at[scen, 'still_summer_m']:.2f} m")

    phase(5, "Outputs")
    S.to_csv(out / paths.OUT_57_PERIODS.name, index=False, float_format="%.5g")
    W.to_csv(out / paths.OUT_57_PER_WELL.name, float_format="%.5g")
    rn.save(out / paths.OUT_57_REPORT_NUMBERS.name)
    figure(S, W, out / paths.OUT_57_FIG.name)
    saved(f"{out.name}: 2 tables, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[2])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
