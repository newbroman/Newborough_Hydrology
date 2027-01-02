"""
48m_dome_level.py - A balance level that carries a set share of the groundwater dome's own movement
===================================================================================================

A pipeline step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread and project chat, 2026-12-30: "the balance
level is bound to move with drier and wetter decades as it reflects the shape of the small dome"; "is it a scaling problem,
theres a shift but it is relative"; "can we come up with a water level dome shape curve". The questions and their rules are
SQ-28 (the whole shift: not supported) and SQ-29 (one share of it) in notes/reference/QUESTION_REGISTER.md, each written
before its run. config.DOME_* holds SQ-29's marks. SQ-29's one run was made in scratch; this step repeats it from the
committed inputs and adds nothing to the test.

METHOD
  The dome: dH/dt = D H'' + q on a line from the lake (its mean level) to the shore (mean high water), q = b1 P - b2 PET with
  the open wells' median coefficients, run from the first month of the climate record. D is set on the mean levels at the open
  wells of Script 48e's section. A well's place on the line is its distance to the lake over the sum of its distances to the
  lake and the shore.
  The shift at a well: what the balance-level model, with that well's beta_3, gets wrong on the dome's own series at its place,
  as the movement of its level that would put it right.
  The share k: one number for every well, the one that gives the runs from 1930 the smallest mean squared error over 2010-26.
  "Same everywhere": the mean shift given to every well, with its own k. It says how much the wells' places matter.
  Measured beside it, from the readings alone: level = mean + swing x height(t), one height a month for every open well; the
  section's shape in the wettest, the mean and the driest months; the middle against the edges (hysteresis).
  The sustained UKCP18 change is a consequence, not a test: no dry spell in the record lasts as the projected change would.
  k = 0 must reproduce Script 48's split scores and Script 39's and 39b's errors, and Script 44's scores, or the step stops.

OUTPUTS (outputs/48m_dome_level/, paths.DIR_48M; --out writes elsewhere, for a trial)
  48m_01_share_grid.csv, 48m_02_scores_per_well.csv, 48m_03_measured_dome_wells.csv, 48m_04_measured_dome_height.csv,
  48m_05_measured_dome.png, 48m_06_projection_per_well.csv, 48m_07_errors_and_projection.png, 48m_08_dome_2080s.png,
  48m_09_shift_series.csv (read by Script 48n), 48m_report_numbers.csv (dome_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-30 (changelog 2026-12-30b; SQ-28, SQ-29; Martin, NRG coordinator thread, 21:38: "It needs adding to the pipeline so we can recover it should we need it later"). First issue.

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
from scipy.linalg import solve_banded                         # noqa: E402
from scipy.optimize import minimize_scalar                    # noqa: E402
from scipy.stats import spearmanr                             # noqa: E402

from utils import config, paths                               # noqa: E402
from utils import model_utils as mu                           # noqa: E402
from utils.config import HEADLINE_LAG, MODEL_AB_SPLIT_DATE, SUMMER_DRY_CLIMATE_MONTHS, UKCP18_SCENARIOS  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import load_ccw, compare_offset_censored  # noqa: E402
from utils.model_utils import drop_filled, scenario_scales_12  # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, saved, result  # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48m"
GREEN, GREY, BLUE, RED = "#1f7a4d", "#6e6e6e", "#2b6ca3", "#b2182b"
MATCH_TOL = 1e-4
FORMS = {"still": "level held still", "dome": "share of the dome's shift", "same": "same shift at every well"}
PERIODS = {"5153": "Ranwell's three headline pairings, 1951-53", "8996": "1989-96", "0509": "2005-09", "1112": "2011-12"}


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


class Dome:
    """The line from the lake to the shore: heads held at both ends, recharge q on every cell, one implicit step a month."""

    def __init__(self, h_lake: float, h_shore: float):
        self.L, self.hl, self.hs = float(config.DOME_LINE_M), h_lake, h_shore
        self.s = np.linspace(0.0, self.L, config.DOME_CELLS)
        self.line = h_lake + (h_shore - h_lake) * self.s / self.L

    def _band(self, D: float) -> np.ndarray:
        r = D / (self.s[1] - self.s[0]) ** 2
        ab = np.zeros((3, len(self.s)))
        ab[1] = 1.0
        ab[1, 1:-1] = 1.0 + 2.0 * r
        ab[0, 2:] = ab[2, :-2] = -r
        return ab

    def run(self, q: np.ndarray, D: float) -> np.ndarray:
        ab = self._band(D)
        h = self.line + q.mean() / (2.0 * D) * self.s * (self.L - self.s)      # starts at the record's mean recharge
        out = np.empty((len(q), len(self.s)))
        out[0] = h
        for i in range(1, len(q)):
            rhs = h + q[i]
            rhs[0], rhs[-1] = self.hl, self.hs
            h = solve_banded((1, 1), ab, rhs)
            out[i] = h
        return out

    def sustained(self, dq12: np.ndarray, D: float, years: int) -> np.ndarray:
        """The change of head once a year of monthly recharge changes has repeated for `years`: the last 13 months."""
        ab, h, out = self._band(D), np.zeros(len(self.s)), []
        for i in range(12 * years):
            rhs = h + dq12[i % 12]
            rhs[0] = rhs[-1] = 0.0
            h = solve_banded((1, 1), ab, rhs)
            out.append(h)
        return np.array(out[-13:])


def sustained_well(b1: float, b2: float, b3: float, dP: np.ndarray, dE: np.ndarray, sh: np.ndarray | None = None) -> np.ndarray:
    """The well's own change, January to December, under the same repeated year; sh is the movement of its level."""
    x, out = 0.0, []
    for i in range(12 * int(max(100, 60 / max(b3, 1e-3) / 12))):
        m = i % 12
        x = x * (1.0 - b3) + b1 * dP[m] - b2 * dE[m] + (b3 * sh[m] if sh is not None else 0.0)
        out.append(x)
    return np.array(out[-12:])


def held_fit(y: pd.Series, cl: pd.DataFrame, b3: float, t0, t1) -> tuple[float, float, float, float]:
    """The balance-level model fitted to the dome's series at a place, with beta_3 held at the well's own."""
    fr = pd.DataFrame(dict(P=cl["P_m"], E=cl["PET"], dh=y.diff(), hp=y.shift(1))).loc[t0:t1]
    c = np.linalg.lstsq(np.c_[fr["P"], -fr["E"], np.ones(len(fr))], fr["dh"] + b3 * fr["hp"], rcond=None)[0]
    return float(c[0]), float(c[1]), b3, float(c[2] / b3)


def one_shape(A: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.Series]:
    """level(well, month) = mean + swing x height, by alternating least squares on the months read; height has SD 1."""
    m = A.mean()
    a = (A - m).median(axis=1)
    for _ in range(200):
        a = (a - a.mean()) / a.std()
        c = {w: np.polyfit(a[A[w].notna()], A[w].dropna(), 1) for w in A}
        s, m = pd.Series({w: v[0] for w, v in c.items()}), pd.Series({w: v[1] for w, v in c.items()})
        R = A - m
        a = (R * s).sum(axis=1) / (R.notna() * s ** 2).sum(axis=1)
    return m, s, a


def section_curve(x: np.ndarray, y: np.ndarray, dome: Dome) -> np.ndarray:
    """The line between the two fixed heads plus a parabola that may lean, fitted to the section's wells."""
    L = dome.L

    def base(z):
        return np.c_[z * (L - z), z * (L - z) * (z - L / 2.0)] / 1e6
    co = np.linalg.lstsq(base(x), y - (dome.hl + (dome.hs - dome.hl) * x / L), rcond=None)[0]
    return dome.line + base(dome.s) @ co


def plot_dome(dome, sec_x, prof, height, mon, fig_path) -> None:
    apply_house_style()
    fig, ax = plt.subplots(1, 3, figsize=(10.0, 3.7), gridspec_kw=dict(width_ratios=[1.4, 1.25, 1.0]))
    for lab, (y, curve, col) in prof.items():
        ax[0].plot(dome.s, curve, color=col, lw=1.8, label=lab)
        ax[0].plot(sec_x, y, "o", color=col, ms=3.5)
    ax[0].set_xlabel("distance from the lake towards the shore (m)", fontsize=8.5)
    ax[0].set_ylabel("water table (m OD)", fontsize=8.5)
    ax[0].set_title("(a) Shape", fontsize=9, loc="left")
    ax[0].legend(fontsize=7.5, frameon=False)
    ax[1].plot(height.index, height, color="#9ecae1", lw=0.9, label="each month")
    ax[1].plot(height.index, height.rolling(12, center=True).mean(), color="#08519c", lw=1.8, label="twelve-month mean")
    ax[1].axhline(0, color="#1b1b1b", lw=0.6)
    ax[1].set_ylabel("height at the median well (m)", fontsize=8.5)
    ax[1].set_title("(b) Height", fontsize=9, loc="left")
    ax[1].legend(fontsize=7.5, frameon=False, loc="lower right")
    e, c = list(mon["edge"]), list(mon["middle"])
    ax[2].plot(e + e[:1], c + c[:1], "-o", color=GREEN, ms=3.5)
    for k, x_, y_ in zip(mon.index, e, c):
        rising = k in (9, 10, 11, 12, 1)
        ax[2].annotate("JFMAMJJASOND"[k - 1], (x_, y_), textcoords="offset points", xytext=(6, -8) if rising else (-10, 4), fontsize=7.5)
    lim = [min(e + c) - 0.06, max(e + c) + 0.06]
    ax[2].plot(lim, lim, ":", color=GREY, lw=0.9)
    ax[2].set_xlim(lim)
    ax[2].set_ylim(lim)
    ax[2].set_xlabel("edge wells (m from their mean)", fontsize=8.5)
    ax[2].set_ylabel("middle wells (m from their mean)", fontsize=8.5)
    ax[2].set_title("(c) The average year", fontsize=9, loc="left")
    for x in ax:
        x.tick_params(labelsize=8)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def plot_errors(T: pd.DataFrame, pr: pd.DataFrame, fig_path) -> None:
    apply_house_style()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(10.4, 4.0))
    ps = ["8996", "0509", "1112"]
    for (f, lab), col, mk, off in zip(FORMS.items(), (GREY, GREEN, BLUE), "sod", (-0.2, 0.0, 0.2)):
        for i, p in enumerate(ps):
            v = T.loc[p, f]
            ax.plot(np.full(len(v), i + off), v, mk, color=col, ms=3, alpha=0.35, mew=0)
            ax.plot(i + off, v.median(), mk, color=col, ms=8, mec="white", label=lab if i == 0 else None)
    ax.axhline(0, color="#1b1b1b", lw=0.6)
    ax.set_xticks(range(3), [f"{PERIODS[p].replace('-', '–')}\n({len(T.loc[p])} wells)" for p in ps])
    ax.set_ylabel("mean error, model less observed (m)", fontsize=8.5)
    ax.set_title("(a) Error in past periods", fontsize=9, loc="left")
    ax.set_ylim(1.25 * float(T.loc[ps].min().min()), 1.1 * float(T.loc[ps].max().max()))
    ax.legend(fontsize=7.5, frameon=False, loc="lower right")
    q = pr[pr["scenario"].eq("2080s")]
    for c, lab, col, mk in (("still_summer_m", FORMS["still"], GREY, "s"), ("dome_summer_m", FORMS["dome"], GREEN, "o")):
        bx.plot(q["place_m"], q[c], mk, color=col, ms=4.5, label=f"{lab}, median {q[c].median():.2f} m".replace("-", "\u2212"))
    bx.axhline(0, color="#1b1b1b", lw=0.6)
    bx.set_xlabel("place between the lake and the shore (m)", fontsize=8.5)
    bx.set_ylabel("sustained summer change, 2080s (m)", fontsize=8.5)
    bx.set_title("(b) The projected fall", fontsize=9, loc="left")
    lo = float(q[["still_summer_m", "dome_summer_m"]].min().min())
    bx.set_ylim(1.28 * lo, -0.05 * lo)
    bx.legend(fontsize=7.5, frameon=False, loc="lower left")
    for x in (ax, bx):
        x.tick_params(labelsize=8)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def plot_ahead(late: pd.DataFrame, sec: list, sec_x: np.ndarray, off: np.ndarray, fig_path) -> None:
    """The water table and the balance level today and in the 2080s: along the section, and below ground at every open well.
    A well standing far to one side of the line is drawn but not joined: CEH27 and CEH28, 390 m apart, meet the line at one place."""
    apply_house_style()
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(9.0, 7.6), gridspec_kw=dict(height_ratios=[1.1, 1.0]))
    i, far = np.argsort(sec_x), np.abs(off) > config.DOME_JOIN_MAX_M
    q = late.loc[[sec[k] for k in i]]
    for y, col, ls, mk, lab in ((q["level_now_m_od"], "#6baed6", "-", None, "water table today (yearly mean)"), (q["level_now_m_od"] + q["dome_annual_m"], "#6baed6", "--", None, "water table, 2080s"),
                                (q["balance_dome_m_od"], GREEN, "-", "o", "fitted level today"), (q["balance_dome_m_od"] + q["level_shift_m"], RED, "-", "o", "fitted level, 2080s")):
        ax.plot(sec_x[i][~far[i]], y[~far[i]], color=col, ls=ls, marker=mk, ms=4.5, lw=1.8 if mk else 1.4, label=lab)
        if mk:
            ax.plot(sec_x[i][far[i]], y[far[i]], mk, mfc="white", mec=col, ms=4.5)
    ax.plot([], [], "o", mfc="white", mec="#444444", ms=4.5, label=f"well more than {config.DOME_JOIN_MAX_M:.0f} m to one side (not joined)")
    ax.set_xlabel("distance from the lake towards the shore (m)", fontsize=8.5)
    ax.set_ylabel("m OD", fontsize=8.5)
    ax.set_title("(a) Along the section", fontsize=9, loc="left")
    ax.legend(fontsize=7.5, frameon=False, loc="lower left")
    z = late.sort_values("place_m")
    x, now = np.arange(len(z)), z["balance_dome_m_od"] - z["ground_m_od"]
    bx.vlines(x, now + z["level_shift_m"], now, color="#999999", lw=1.2)
    bx.plot(x, now, "o", color=GREEN, ms=4.5, label="fitted level today")
    bx.plot(x, now + z["level_shift_m"], "o", color=RED, ms=4.5, label="fitted level, 2080s")
    bx.plot(x, z["level_now_m_od"] - z["ground_m_od"], "_", color=BLUE, ms=8, mew=1.6, label="water table today (yearly mean)")
    bx.plot(x, z["balance_still_m_od"] - z["ground_m_od"], "D", mfc="none", mec=GREEN, ms=4.5, label="fitted level today, model with a level held still")
    bx.axhline(0, color="#8c6d31", lw=1.2)
    lo = float((np.minimum(now + z["level_shift_m"], z["balance_still_m_od"] - z["ground_m_od"])).min())
    bx.set_ylim(1.22 * lo, 0.3)
    bx.set_xlim(-0.8, len(z) - 0.2)
    bx.set_xticks(x, [w.upper() for w in z.index], rotation=90)
    bx.set_ylabel("height above ground (m)", fontsize=8.5)
    bx.set_title("(b) At each open well, from the lake to the shore", fontsize=9, loc="left")
    bx.legend(fontsize=7.5, frameon=False, loc="lower left", ncol=2)
    ax.tick_params(labelsize=8)
    bx.tick_params(labelsize=7)
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: Path | None = None, no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "A fitted level that carries a share of the dome's movement (SQ-28, SQ-29)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48M
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs")
    H = load_sibling("48h_moving_level.py", "s48h_for_48m")
    s48 = load_sibling("48e_balance_level.py", "s48e_for_48m")
    s39 = load_sibling("39_ccw_hindcast.py", "s39_for_48m")
    s39b = load_sibling("39b_hindcast_2005_09.py", "s39b_for_48m")
    s39c = load_sibling("39c_hindcast_extremes.py", "s39c_for_48m")
    nw = normalize_well_name
    lev, cols, cl, _master = s48.load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Script 48h
    cols = {nw(k): v for k, v in cols.items()}
    wells = [nw(w) for w in open_set_wells()]
    levels = {w: lev[cols[w]].dropna() for w in cols}
    bounds = {w: mu.dry_bounds(cols[w]) for w in cols}
    rec0, cw0, cw1, split = map(pd.Timestamp, (config.RECORD_FIT_START, config.COMPARISON_WINDOW_START, config.REFERENCE_CUTOFF_DATE, MODEL_AB_SPLIT_DATE))
    loc = pd.read_csv(paths.INT_LOCATIONS)
    loc.index = loc["Name"].map(nw)
    lake = nw(s48.LAKE)
    dl = np.hypot(loc["E"] - loc.at[lake, "E"], loc["N"] - loc.at[lake, "N"])
    place = (config.DOME_LINE_M * dl / (dl + loc["dist_coast_m"])).to_dict()
    ground = loc["ground_elev_m"] if "ground_elev_m" in loc else loc["DEM_Ground_Elev"]
    zero = pd.Series(0.0, index=cl.index)

    def whole_fit(w, sh, k):
        return H.fit_window(levels[w], cl, bounds[w], sh, k, cw0, cw1, None)

    def equilibrium(f):
        return (f[0] * cl["P_m"].mean() - f[1] * cl["PET"].mean()) / f[2] + f[3]

    phase(2, "The model dome (SQ-28)")
    base = {w: whole_fit(w, zero, 0.0) for w in wells}
    b1m, b2m = (float(np.median([base[w][i] for w in wells])) for i in (0, 1))
    q = (b1m * cl["P_m"] - b2m * cl["PET"]).to_numpy()
    dome = Dome(config.DOME_LAKE_M_OD, config.DOME_SHORE_M_OD)
    tw = pd.read_csv(paths.OUT_48E_TRANSECT_WELLS)
    tw.index = tw["well"].map(nw)
    sec = [w for w in tw.index if w in levels]
    inwin = (cl.index >= cw0) & (cl.index <= cw1)
    want = np.array([levels[w].loc[cw0:cw1].mean() + ground[w] for w in sec])
    sx = tw.loc[sec, "along_m"].to_numpy()

    def miss(D):
        return np.interp(sx, dome.s, dome.run(q, D)[inwin].mean(axis=0)) - want
    D = float(np.exp(minimize_scalar(lambda x: float((miss(np.exp(x)) ** 2).sum()), bounds=np.log(config.DOME_D_BOUNDS), method="bounded").x))
    sec_miss = float(np.median(np.abs(miss(D))))
    Z = dome.run(q, D)
    step(f"D {D:,.0f} m2 a month (response time {dome.L ** 2 / np.pi ** 2 / D:.0f} months); {sec_miss:.2f} m from the mean level at the median of {len(sec)} section wells")

    def dome_at(w):
        return pd.Series([np.interp(place[w], dome.s, r) for r in Z], index=cl.index)

    def shift_of(w):
        """what the balance-level model, beta_3 the well's own, gets wrong on the dome's series, as a movement of its level"""
        y = dome_at(w)
        f = held_fit(y, cl, basefit[w][2], cw0, cw1)
        e = (y - H.run(equilibrium(f), cl.index, cl, zero, f, 0.0)).reindex(cl.index).fillna(0.0)
        sh = ((e - (1.0 - f[2]) * e.shift(1)) / f[2]).fillna(0.0)
        return sh - sh.loc[cw0:cw1].mean()

    phase(3, "The past periods")
    obs_ccw, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    pw = pw[s39._open(pw)]
    b9 = pd.read_csv(paths.OUT_39B_PER_WELL)
    b9 = b9[b9["scored"].astype(bool) & b9["group"].eq("open ground") & b9["form"].eq("B")]
    past = {"8996": [(nw(r.well), obs_ccw[obs_ccw["code"].eq(r.code)], float(r.datum_offset_m)) for r in pw.itertuples()],
            "0509": [(nw(w), s39b.well_obs(clean, wc[nw(w)], w), 0.0) for w in b9["well"]]}
    last = {"8996": obs_ccw["month"].max(), "0509": s39b.T1}
    ran = pd.read_csv(paths.OUT_44_SERIES, parse_dates=["month"])
    ran = ran[ran["headline"]]
    met = pd.read_csv(paths.OUT_44_METRICS)
    met = met[met["headline"]].assign(_n=lambda d: d["well"].map(nw)).set_index("_n")
    need = sorted(set(wells) | {w for v in past.values() for w, *_ in v} | set(met.index))
    basefit = {w: base.get(w) or whole_fit(w, zero, 0.0) for w in need}
    baserun = {w: H.run(equilibrium(basefit[w]), cl.index, cl, zero, basefit[w], 0.0) for w in need}
    d0, d1 = map(pd.Timestamp, config.DOME_DROUGHT)
    dw = [w for w in wells if levels[w].loc[d0:d1].notna().sum() >= config.DOME_DROUGHT_MIN_MONTHS]
    own = {w: shift_of(w) for w in need}
    mean = pd.concat([own[w] for w in wells], axis=1).mean(axis=1)
    shifts = {"dome": own, "same": {w: mean for w in need}}

    a_, b_, s_ = config.DOME_SHARE_GRID
    grid = np.round(np.arange(a_, b_ + s_ / 2, s_), 6)
    half = {w: (levels[w][levels[w].index < split], levels[w][levels[w].index >= split]) for w in wells}
    frames = {(w, i): s48.build_ssm_frame(half[w][i], cl, lag=HEADLINE_LAG) for w in wells for i in (0, 1)}

    def free_mse(h, r):
        return float(((r - h.reindex(r.index)) ** 2).mean())

    def share_curves(sh):
        rows = []
        for k in grid:
            v = []
            for w in wells:
                f = whole_fit(w, sh[w], k)
                x = [free_mse(levels[w].loc[rec0:cw1], H.run(equilibrium(f), cl.index, cl, sh[w], f, k).loc[rec0:cw1])]
                for i in (0, 1):
                    h = half[w][i]
                    f = H.fit(frames[w, i], sh[w], k)
                    x.append(free_mse(h, H.run(float(h.iloc[0]), pd.date_range(h.index[0], h.index[-1], freq="MS"), cl, sh[w], f, k)))
                v.append(x)
            rows.append((k, *np.sqrt(np.mean(v, axis=0))))
        return pd.DataFrame(rows, columns=["k", "rmse_2010_26_m", "rmse_2010_17_m", "rmse_2018_26_m"])

    def score(sh, k, ks):
        o = {}
        for i, d in ((0, "fwd"), (1, "rev")):
            for w in wells:
                te = half[w][1 - i]
                f = H.fit(frames[w, i], sh[w], ks[i])
                r = H.run(float(te.iloc[0]), pd.date_range(te.index[0], te.index[-1], freq="MS"), cl, sh[w], f, ks[i])
                o[d, w] = H.nse(drop_filled(te.iloc[1:], cols[w]), r)
        fits = {w: whole_fit(w, sh[w], k) for w in need}
        runs = {w: H.run(equilibrium(fits[w]), cl.index, cl, sh[w], fits[w], k) for w in need}
        for p, lst in past.items():
            for w, ob, off in lst:
                o[p, w] = float(s39c.read_errors(ob, off, runs[w].loc[:last[p]]).mean())
        for w in dw:
            h = levels[w].loc[d0:d1]
            o["1112", w] = float((runs[w].reindex(h.index) - h).mean())
        for wn, g in ran.groupby(ran["well"].map(nw)):
            ix = pd.PeriodIndex(g["month"], freq="M")
            dif = runs[wn] - baserun[wn]
            m = g["model_b_level_m_od"].to_numpy() + ((dif + dif.shift(1)) / 2).reindex(g["month"]).to_numpy()
            o["5153", wn] = compare_offset_censored(pd.Series(g["obs_level_m_od"].to_numpy(), index=ix), pd.Series(m, index=ix),
                                                    float(met.at[wn, "ground_m_od"]))["nse_after_offset"]
        return pd.Series(o), fits

    phase(4, "The share, and the scores (SQ-29)")
    K, tab, curves, fits = {}, {}, [], {}
    tab["still"], _ = score(own, 0.0, (0.0, 0.0))
    ab = pd.read_csv(paths.OUT_48_MODEL_AB)
    ab.index = ab["well"].map(nw)
    ref = {"8996": pd.read_csv(paths.OUT_39_THREE_FORMS).query("form == 'B'").assign(_n=lambda d: d["well"].map(nw)).set_index("_n")["bias_m"],
           "0509": b9.assign(_n=b9["well"].map(nw)).set_index("_n")["bias_m"], "5153": met["nse_after_offset_modelB"],
           "fwd": ab["nse_fwd_B"], "rev": ab["nse_rev_B"]}
    bad = [f"{p} {w}: {v:+.5f} against {ref[p][w]:+.5f}" for (p, w), v in tab["still"].items() if p in ref and abs(v - ref[p][w]) > MATCH_TOL]
    if bad:
        raise SystemExit("48m: k = 0 does not reproduce the fitted-level model:\n  " + "\n  ".join(bad[:12]))
    info("k = 0 reproduces Scripts 48, 39, 39b and 44")
    for name, sh in shifts.items():
        g = share_curves(sh)
        curves.append(g.assign(shift=name))
        K[name] = tuple(float(g["k"][int(g[c].to_numpy().argmin())]) for c in ("rmse_2010_26_m", "rmse_2010_17_m", "rmse_2018_26_m"))
        tab[name], fits[name] = score(sh, K[name][0], K[name][1:])
        step(f"{FORMS[name]}: share {K[name][0]:g} on the record, {K[name][1]:g} on 2010-17, {K[name][2]:g} on 2018-26")
    T = pd.DataFrame(tab)[list(FORMS)]
    T.index.names = ["test", "well"]
    curves = pd.concat(curves, ignore_index=True)

    med = T.groupby("test").median()
    size = T.abs().groupby("test").median()
    closer = {(p, f): int((T.loc[p, f].abs() < T.loc[p, "still"].abs()).sum()) for p in ("8996", "0509", "1112") for f in ("dome", "same")}
    k0, ka, kb = K["dome"]
    marks = {
        1: min(K["dome"]) > 0 and all(k0 / 2 <= x <= 2 * k0 for x in (ka, kb)),
        2: size.at["8996", "dome"] <= config.DOME_8996_MAX_M and closer["8996", "dome"] >= config.DOME_8996_MIN_CLOSER,
        3: size.at["0509", "dome"] < size.at["0509", "still"] and closer["0509", "dome"] >= config.DOME_0509_MIN_CLOSER,
        4: med.at["5153", "dome"] >= config.DOME_RANWELL_NSE_MIN,
        5: all(med.at[d, "dome"] >= med.at[d, "still"] - config.DOME_SPLIT_TOL for d in ("fwd", "rev")),
        6: all(size.at[p, "dome"] < size.at[p, "same"] for p in ("8996", "0509")),
    }
    verdict = ("supported, weakly for 1989-96 and 2005-09" if all(marks.values())
               else "in part" if marks[2] and marks[4] and marks[5] else "not supported")
    for i, ok in marks.items():
        step(f"mark {i}: {'pass' if ok else 'fail'}")

    phase(5, "The dome as the readings show it")
    A = pd.DataFrame({w: levels[w] + ground[w] for w in wells}).loc[rec0:cw1]
    m_, s_w, a = one_shape(A)
    fitted = pd.DataFrame(np.outer(a, s_w), index=A.index, columns=A.columns) + m_
    r2 = 1.0 - float(((A - fitted) ** 2).sum().sum() / ((A - A.mean()) ** 2).sum().sum())
    rm = float(np.sqrt(((A - fitted) ** 2).stack().mean()))
    F = A.where(A.notna(), fitted)
    sw = float(s_w.median())
    height = a * sw
    P = pd.DataFrame(dict(place_m=pd.Series(place).reindex(wells), mean_level_m_od=m_, swing_m=s_w))
    P["third"] = pd.qcut(P["place_m"] * (dome.L - P["place_m"]), 3, labels=["edge", "slope", "middle"]).astype(str)
    an = F - F.mean()
    mid_, edge = (an[P.index[P["third"] == t]].mean(axis=1) for t in ("middle", "edge"))
    b = np.polyfit(edge, mid_, 1)
    gap, move = mid_ - np.polyval(b, edge), edge.diff()
    up, down = (float(gap[c].mean()) for c in (move > config.DOME_MOVE_MIN_M, move < -config.DOME_MOVE_MIN_M))
    mon = pd.DataFrame(dict(edge=edge, middle=mid_)).groupby(edge.index.month).mean()
    net = cl["P_m"] - cl["PET"]
    mem = {h: float(np.corrcoef(net.ewm(halflife=h).mean().reindex(a.index), a)[0, 1]) for h in config.DOME_HALF_LIVES_MO}
    hl = max(mem, key=mem.get)
    s_in = [w for w in sec if w in A.columns]
    x_in, n_ = tw.loc[s_in, "along_m"].to_numpy(), config.DOME_EXTREME_MONTHS
    prof = {}
    for lab, tag, y, col in ((f"{n_} wettest months", "wet", F.loc[a.nlargest(n_).index].mean(), BLUE), ("mean, 2010\u20132026", "mean", F.mean(), "#333333"),
                             (f"{n_} driest months", "dry", F.loc[a.nsmallest(n_).index].mean(), RED)):
        prof[lab] = (y[s_in].to_numpy(), section_curve(x_in, y[s_in].to_numpy(), dome), col, tag)

    phase(6, "What a lasting change of climate would do (a consequence, not a test)")
    c_ = cl.loc[rec0:cw1]
    P12, E12 = (c_.groupby(c_.index.month)[v].mean().to_numpy() for v in ("P_m", "PET"))
    summer = [m - 1 for m in SUMMER_DRY_CLIMATE_MONTHS]
    rows = []
    for scen, sc in UKCP18_SCENARIOS.items():
        sP, sE = scenario_scales_12(sc)
        dP, dE = P12 * (sP - 1.0), E12 * (sE - 1.0)
        dZ = dome.sustained(b1m * dP - b2m * dE, D, config.DOME_SUSTAINED_YEARS)
        for w in wells:
            f = held_fit(dome_at(w), cl, base[w][2], cw0, cw1)
            y = np.array([np.interp(place[w], dome.s, z) for z in dZ])
            x = sustained_well(*f[:3], dP, dE)
            e = np.r_[y[0] - x[-1], y[1:] - x]
            sh = (e[1:] - (1.0 - f[2]) * e[:-1]) / f[2]
            u, v = sustained_well(*base[w][:3], dP, dE), sustained_well(*fits["dome"][w][:3], dP, dE, k0 * sh)
            rows.append([scen, w, place[w], float(u[summer].mean()), float(v[summer].mean()), float(u.mean()), float(v.mean()),
                         float(k0 * sh.mean()), base[w][2], fits["dome"][w][2],
                         float(F[w].mean()), float(ground[w]), float(base[w][3] + ground[w]), float(fits["dome"][w][3] + ground[w])])
    pr = pd.DataFrame(rows, columns=["scenario", "well", "place_m", "still_summer_m", "dome_summer_m", "still_annual_m", "dome_annual_m", "level_shift_m", "beta_3_still", "beta_3_dome",
                                     "level_now_m_od", "ground_m_od", "balance_still_m_od", "balance_dome_m_od"])
    dq = {s_: float((b1m * P12 * (scenario_scales_12(v)[0] - 1.0) - b2m * E12 * (scenario_scales_12(v)[1] - 1.0)).mean()) for s_, v in UKCP18_SCENARIOS.items()}
    ahead = {"mean, 2010\u20132026": (*prof["mean, 2010\u20132026"][:2], "#333333", "now")}
    late = pr[pr["scenario"].eq("2080s")].set_index("well")
    for c, lab, col, tag in (("still_annual_m", "2080s, fitted level held still", BLUE, "2080s_still"), ("dome_annual_m", "2080s, fitted level sinks with the dome", RED, "2080s_dome")):
        y = (F.mean() + late[c])[s_in].to_numpy()
        ahead[lab] = (y, section_curve(x_in, y, dome), col, tag)
    q24 = pd.Series(q, index=cl.index).loc[rec0:cw1].rolling(24).mean().dropna()

    phase(7, "Outputs")
    rn = ReportNumbers()

    def add(key, val, u, note):
        rn.add(f"dome_{key}", val, unit=u, note=note)
    add("n_wells", len(wells), "wells", "open wells the share is set at")
    add("diffusivity_m2_month", D, "m2/month", "the model dome's one number, set on the section wells' mean levels over the comparison window (SQ-28)")
    add("response_months", dome.L ** 2 / np.pi ** 2 / D, "months", "the model dome's slowest response time")
    add("section_miss_m", sec_miss, "m", f"model dome against the mean level, median size at the {len(sec)} section wells")
    for f in ("dome", "same"):
        for x, tag, lab in zip(K[f], ("", "_1017", "_1826"), ("2010-26", "2010-17 alone", "2018-26 alone")):
            add(f"share_{f}{tag}", x, "", f"SQ-29, {FORMS[f]}: the share set on {lab}")
    for f, lab in FORMS.items():
        for d, dl_ in (("fwd", "forward"), ("rev", "backward")):
            add(f"nse_{d}_{f}", med.at[d, f], "", f"{lab}: median NSE, January 2018 split, {dl_}, share set on the fitting half")
        add(f"nse_ranwell_{f}", med.at["5153", f], "", f"{lab}: median NSE, {PERIODS['5153']}")
        for p in ("8996", "0509", "1112"):
            add(f"bias_{p}_{f}_m", med.at[p, f], "m", f"{lab}: median mean error (model less observed), {PERIODS[p]}" + (" (inside the record that set the share)" if p == "1112" else ""))
            add(f"abs_{p}_{f}_m", size.at[p, f], "m", f"{lab}: median size of the mean error, {PERIODS[p]}")
            if f != "still":
                add(f"n_closer_{p}_{f}", closer[p, f], "wells", f"{lab}: wells closer to the readings than with the level held still, {PERIODS[p]}")
    for p in ("8996", "0509", "1112"):
        add(f"n_wells_{p}", len(T.loc[p]), "wells", f"open wells scored in {PERIODS[p]}")
    for i, ok in marks.items():
        add(f"mark_{i}", int(ok), "flag", f"SQ-29 mark {i} passed")
    add("verdict", verdict, "text", "SQ-29 by its rule")
    add("height_r2", r2, "", "share of all movement at the open wells since 2010 held by one height a month")
    add("height_rmse_m", rm, "m", "typical miss of mean + swing x height")
    add("height_min_m", float(height.min()), "m", f"lowest monthly height at the median well, {height.idxmin():%B %Y}")
    add("height_max_m", float(height.max()), "m", f"highest monthly height at the median well, {height.idxmax():%B %Y}")
    y12 = height.rolling(12, center=True).mean()
    add("height_12m_min_m", float(y12.min()), "m", "lowest twelve-month mean height at the median well")
    add("height_12m_max_m", float(y12.max()), "m", "highest twelve-month mean height at the median well")
    add("swing_middle_over_edge", float(b[0]), "", "movement of the middle third of the wells for each metre at the edge third (regression)")
    add("loop_m", down - up, "m", "hysteresis: the middle's level at the same edge level, falling less rising")
    add("memory_half_life_months", hl, "months", "half-life of fading rainfall less PET that follows the height best")
    add("memory_r", mem[hl], "", "its correlation with the height")
    for lab, (y, curve, _c, tag) in prof.items():
        i = int(np.argmax(curve))
        add(f"crest_{tag}_m_od", float(curve[i]), "m OD", f"crest of the section curve, {lab.replace(chr(8211), '-')}")
        add(f"crest_{tag}_at_m", float(dome.s[i]), "m", f"its distance from the lake, {lab.replace(chr(8211), '-')}")
    for scen in UKCP18_SCENARIOS:
        g = pr[pr["scenario"].eq(scen)]
        add(f"summer_{scen}_still_m", float(g["still_summer_m"].median()), "m", f"UKCP18 {scen}, sustained summer change, level held still, comparison-window fits: median open well")
        add(f"summer_{scen}_dome_m", float(g["dome_summer_m"].median()), "m", f"UKCP18 {scen}, the same with the level carrying its share of the dome's change; a consequence, not tested")
        add(f"annual_{scen}_still_m", float(g["still_annual_m"].median()), "m", f"UKCP18 {scen}, sustained change of the yearly mean, level held still: median open well")
        add(f"annual_{scen}_dome_m", float(g["dome_annual_m"].median()), "m", f"UKCP18 {scen}, the same with the level carrying its share; a consequence, not tested")
        for t in ("edge", "middle"):
            add(f"level_shift_{scen}_{t}_m", float(g.loc[g["well"].map(P["third"]).eq(t), "level_shift_m"].median()), "m", f"UKCP18 {scen}: the movement of the fitted level, median of the {t} third of the wells")
        add(f"level_shift_{scen}_m", float(g["level_shift_m"].median()), "m", f"UKCP18 {scen}: the movement of the fitted level itself, median open well")
        add(f"forcing_change_{scen}_mm_month", 1000 * dq[scen], "mm/month", f"UKCP18 {scen}: change of the median open well's mean forcing (b1 P - b2 PET)")
    for c, k, lab in (("balance_still_m_od", "still", "level held still"), ("balance_dome_m_od", "dome", "level carrying its share")):
        add(f"balance_depth_{k}_m", float((late["ground_m_od"] - late[c]).median()), "m", f"today's fitted level below ground, {lab}: median open well (the fit trades it against beta_3)")
        add(f"beta_3_{k}", float(late[f"beta_3_{k}"].median()), "1/month", f"median beta_3, {lab}")
    add("balance_depth_2080s_m", float((late["ground_m_od"] - late["balance_dome_m_od"] - late["level_shift_m"]).median()), "m", "the 2080s fitted level below ground, level carrying its share: median open well")
    for lab, (_y, curve, _c, tag) in ahead.items():
        if tag != "now":
            add(f"crest_{tag}_m_od", float(curve.max()), "m OD", f"crest of the section curve, yearly mean, {lab}; the lake and the shore held at today's levels")
    add("forcing_24m_lowest_mm_month", 1000 * float(q24.min() - q24.mean()), "mm/month", "the driest 24 months since 2010, less the mean of all 24-month spells, in the same units")

    curves.to_csv(out / paths.OUT_48M_GRID.name, index=False, float_format="%.6g")
    T.reset_index().to_csv(out / paths.OUT_48M_SCORES.name, index=False, float_format="%.6g")
    P.rename_axis("well").reset_index().to_csv(out / paths.OUT_48M_WELLS.name, index=False, float_format="%.6g")
    height.rename("height_m").rename_axis("month").reset_index().to_csv(out / paths.OUT_48M_HEIGHT.name, index=False, float_format="%.6g", date_format="%Y-%m-%d")
    pr.to_csv(out / paths.OUT_48M_PROJ.name, index=False, float_format="%.6g")
    pd.DataFrame({w: own[w] for w in wells}).rename_axis("month").reset_index().to_csv(out / paths.OUT_48M_SHIFTS.name, index=False, float_format="%.8g", date_format="%Y-%m-%d")
    if not no_fig:
        plot_dome(dome, x_in, {k: v[:3] for k, v in prof.items()}, height, mon, out / paths.OUT_48M_DOME_FIG.name)
        plot_errors(T, pr, out / paths.OUT_48M_ERR_FIG.name)
        plot_ahead(late, s_in, x_in, tw.loc[s_in, "off_line_m"].to_numpy(), out / paths.OUT_48M_AHEAD_FIG.name)
    rn.save(out / paths.OUT_48M_REPORT_NUMBERS.name)
    saved(f"{paths.DIR_48M.name}: 6 tables, 3 figures, {len(rn.rows)} numbers")
    result("SQ-29", verdict)
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="A fitted level that carries a share of the dome's movement (SQ-28, SQ-29)")
    ap.add_argument("--out", type=Path, default=None, help="write here instead of DIR_48M (a trial)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(out_dir=args.out, no_fig=args.no_fig))
