"""
39b_hindcast_2005_09.py - Does the fitted-floor model reproduce 2005-09 at the wells read then?
==============================================================================================

A pipeline step of its own (CLAUDE.md section 1: a new number gets its own pipeline step). Registered first in the
question register as SQ-10. Martin, NRG coordinator chat, 2026-12-28: "register the 2005-09 hindcast and build it.
hold the sentence until the results are in, but we have looked at this unusually wet period from 2006-5 and tried to
find the cause previously, and we've done quite a few tests on it, and we know what it's not. That fall is actually
going to be part of paper 1." It runs after Script 39, whose functions and report numbers it reads, at the end of
Phase 19 (tier X, opt-in, as Scripts 48b and 48c are).

QUESTION
  Paper M fits every model on January 2010 - February 2026 (D-347) and tests it on years it was not fitted on. The
  network was first read in March 2005, and the 2005-09 levels are the highest in any record. Run from 1930 at
  equilibrium on the coefficients Script 39 uses for 1989-96, does the fitted-floor model reproduce 2005-01..2009-12
  at the modern wells read then, and how does its error there compare with the modern 84-month spans and with
  1989-96?

SCOPE
  A test of the MODEL over 2005-09. It does not look for the cause of the high stand or of the 2009 fall: that is
  Paper 1's (Script 55 Stage L, Script 25's fall decomposition and source fit, Script 26d; SQ-01, SQ-02), and nothing
  here repeats or extends it. The result says how far the model falls short in those years, not why.

METHOD (Script 39's machinery, imported from it; the rule in config.HC0509_*, fixed before the step was first run)
  * Coefficients, as Script 39's 1989-96 headline: the fitted floor (Model B) from 03_16, run at the floor its
    intercept implies (Script 39 load_model_b); the fixed floor at DRAINAGE_DATUM from the master store's *_model_a
    columns (Script 39 load_inputs, model_a_ok); the fixed floor at mean high water refitted by Script 39's
    fixed_floor_fit. All three are fitted on the comparison window (the last LCSC_DATA_LIMIT months to
    REFERENCE_CUTOFF_DATE), which lies inside D-347's 2010-26, so 2005-09 is out of sample: it ends before the
    record any fit may use begins.
  * Runs: from the climate record's first month at each form's equilibrium under the mean forcing (hindcast_utils
    hindcast_well, equilibrium_depth), exactly as Script 39 runs 1989-96; and, reported beside it, from each well's
    first reading in the window (Script 39 from_first_reading).
  * Observations: each well's own readings in HC0509_START..HC0509_END from 01_wells_clean, less the months Script 01
    filled (D-387, model_utils.drop_filled). Dry months enter as their dry bound (model_utils.dry_bounds) and are
    scored as Script 39 scores a reading at the pipe base (three_form_scores): never in NSE or bias, and only the part
    of a run above the bound counts against it.
  * Wells: at least HC0509_MIN_MONTHS read months in the window and a defined fitted-floor model. The headline is
    open ground (Script 39's _open: in_forest False and not beside the forest edge); forest wells are reported
    separately and never pooled.
  * VERDICT, on the open-ground median bias B and median NSE of the fitted floor run from 1930, against the modern
    84-month spans' bias range (Script 39, ccw_modern_window_bias_min_m..max_m): B inside and NSE > HC0509_NSE_MIN,
    "reproduces 2005-09"; B inside and NSE <= HC0509_NSE_MIN, "reproduces the level, not the swings"; B outside,
    "does not reproduce 2005-09" (and on which side); fewer than HC0509_MIN_OPEN_WELLS open-ground wells, "not
    decided". The spans starting 2005-09 contain some of these months, which widens the range toward 2005-09's own
    error and leans the test toward "reproduces"; the spans that do not overlap 2005-09 are reported beside it.

LIMITS
  58 months of record against 84-month spans; the comparison window's coefficients are applied unchanged twenty years
  of climate later; the cover at some forest wells has changed since 2005.

OUTPUTS (outputs/39b_hindcast_2005_09/)
  39b_01_hindcast_per_well.csv   one row per scored or excluded well x form: n read, n dry, NSE, bias, RMSE, from 1930
                                 and from the first reading; the coefficients and floor used
  39b_02_hindcast_bias.png       each scored well's 2005-09 mean error, three forms, over the modern spans' range
  39b_03_hindcast_bias_open.png  39b_02 at the open-ground wells alone
  39b_04_hindcast_open.csv/.png  the readings and the three runs month by month, open ground, one panel a well (as 39_04)
  39b_05_long_record.csv/.png    (a) Script 48's four models at one well from 1930 (48_13) and (b) HC0509_BOTH_WELL, read
                                 in 1989-96 and since 2005, against its fitted-floor run from 1930, twelve-month means;
                                 the periods the paper uses are shaded on both
  39b_report_numbers.csv         the hc0509_* keys
"""
from __future__ import annotations

__version__ = "1.3.4"  # 2027-01-02 (changelog 2027-01-02e): hc0509_both_well, the well 39b_05 (b) draws; earlier: 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30b; D-393, D-397): chart labels say "balance-level model" (was "fitted-floor model"). Labels only; no value moves. Was "1.3.1"  # 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.3.0"  # 2026-12-30 (changelog 2026-12-30a; Martin 2026-12-30: "We need to treat it the same as the 89 to 96 dry spell, and present the evidence the same way, only we've got slightly more wells"): 39b_04, every open-ground well's readings against its three runs, laid out as Script 39's 39_04 is for 1989-96, with the same beta_1 range; 39b_05, the long record with its periods marked and one well read in both past periods; the hc0509_beta1_*, _anom_*, _net36_*, forest per-well and _open_n_closest_* keys. Additive; no score moves. Was "1.2.1"  # 2026-12-30 (changelog 2026-12-30a; the third outside review of the Paper M redraft, Martin 2026-12-30): 39b_03's axis ends at +0.12 m. Figure only; no value moves. Was "1.2.0"  # 2026-12-30 (changelog 2026-12-29e; the outside review of the Paper M redraft: 2005-09 is not a wet period): hc0509_net_mm_yr. Additive; no score moves. Was "1.1.0"  # 2026-12-28 (changelog 2026-12-28l; Martin 2026-12-28: "And the unequal records length is also a reason why we started from 2010"): hc0509_ref_* keys, how many reference wells (03_16) were read before 2010, by year and by first reading. Additive counts; no score moves. Was "1.0.0"  # Hollingham (2026) - 2026-12-28 (changelog 2026-12-28l; SQ-10; Martin, NRG coordinator chat: "register the 2005-09 hindcast and build it"). First issue.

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
from utils.paths import DIR_39B, OUT_39B_REPORT_NUMBERS, OUT_39B_PER_WELL, OUT_39B_FIG  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import hindcast_well, equilibrium_depth, BETA_COLS  # noqa: E402
from utils.model_utils import drop_filled, dry_bounds         # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.console_utils import banner, phase, done, step, info, warn, note, saved, result  # noqa: E402

SCRIPT_ID = "39b"
T0 = pd.Timestamp(config.HC0509_START)
T1 = pd.Timestamp(config.HC0509_END)
FORMS = ("B", "A_3.7", "A_MHW")
SLUG = {"B": "B", "A_3.7": "A37", "A_MHW": "AMHW"}
LABEL = {"B": "the fitted-level model (Model B)", "A_3.7": f"the fixed-floor model at {config.DRAINAGE_DATUM:.1f} m",
         "A_MHW": "the fixed-floor model at mean high water"}
GREEN = "#1f7a4d"
GREY = "#6e6e6e"
BOTH_WELL = "nw3"      # 39b_05 (b): the well read in both past periods whose two mean errors lie nearest the two medians
XLIM_M = 1.0          # the figure's x range, +-1 m: a form whose run is off it is drawn at the edge with its value


def load_script(fname: str, alias: str):
    """Import a numbered pipeline script read-only (its functions, never its main), as Script 48b does."""
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def _month_start(s: pd.Series) -> pd.Series:
    s = s.copy()
    s.index = pd.DatetimeIndex(s.index).to_period("M").to_timestamp()
    return s


def well_obs(wells_clean: pd.DataFrame, col: str, k: str) -> pd.DataFrame:
    """One well's 2005-09 record in the frame Script 39's scorers read (code, month, depth_m_bg,
    censored_at_pipe_base): its readings less the months Script 01 filled (D-387), and its dry months at their dry
    bound, flagged as censored, so a dry month is scored as a reading at the pipe base is."""
    o = _month_start(pd.to_numeric(wells_clean[col], errors="coerce").dropna())
    o = drop_filled(o.rename(col), col).loc[T0:T1]
    db = dry_bounds(col)
    db = _month_start(db).loc[T0:T1] if (db is not None and len(db)) else pd.Series(dtype=float)
    db = db[~db.index.isin(o.index)]
    rows = ([dict(code=k, month=t, depth_m_bg=float(v), censored_at_pipe_base=False) for t, v in o.items()]
            + [dict(code=k, month=t, depth_m_bg=float(v), censored_at_pipe_base=True) for t, v in db.items()])
    return pd.DataFrame(rows, columns=["code", "month", "depth_m_bg", "censored_at_pipe_base"])


def read_39_numbers() -> pd.Series | None:
    """Script 39's report numbers (the modern spans and 1989-96's open-ground medians); None if absent."""
    p = paths.OUT_39_REPORT_NUMBERS
    if not p.exists():
        return None
    rn = pd.read_csv(p)
    return rn.set_index("Parameter")["Value"]


def _num(s: pd.Series, k: str) -> float:
    return float(pd.to_numeric(s.get(k), errors="coerce")) if k in s.index else np.nan


def verdict(b: float, nse: float, lo: float, hi: float, n_open: int) -> tuple[str, str]:
    """config.HC0509_* rule, fixed before the first run. Returns (verdict, side of the range)."""
    if n_open < config.HC0509_MIN_OPEN_WELLS or not all(np.isfinite([b, nse, lo, hi])):
        return "not decided", ""
    side = "below the range" if b < lo else ("above the range" if b > hi else "inside the range")
    if side != "inside the range":
        return "does not reproduce 2005-09", side
    return ("reproduces 2005-09" if nse > config.HC0509_NSE_MIN else "reproduces the level, not the swings"), side


def plot(tab: pd.DataFrame, band: tuple, fig_path, open_only: bool = False) -> None:
    """Each scored well's mean 2005-09 error for the three forms, open ground above the line, over the grey band of
    the modern spans' range. Values come in; nothing is computed here."""
    apply_house_style()
    sc = tab[tab["scored"]]
    if open_only:                                        # 1.2.0: Paper M's copy
        sc = sc[sc["group"] == "open ground"]
    order = (sc.drop_duplicates("well").sort_values(["group_rank", "well"])["well"].tolist())
    piv = sc.pivot_table(index="well", columns="form", values="bias_m", aggfunc="first")
    grp = sc.drop_duplicates("well").set_index("well")["group"]
    y = np.arange(len(order))[::-1].astype(float)
    fig, ax = plt.subplots(figsize=(7.4, max(4.0, 0.24 * len(order) + 1.9)))
    if all(np.isfinite(band)):
        ax.axvspan(band[0], band[1], color="#bdbdbd", alpha=0.45, lw=0,
                   label="mean error over the modern seven-year spans (open-ground median), range")
    ax.axvline(0.0, color="#1b1b1b", lw=0.7)
    for form, mk, off, col, fill, lab in (
            ("B", "o", 0.0, GREEN, True, "fitted-level model"),
            ("A_3.7", "s", 0.22, GREY, False, f"fixed-floor model at {config.DRAINAGE_DATUM:.1f} m"),
            ("A_MHW", "^", -0.22, GREY, False, "fixed-floor model at mean high water")):
        if form in piv.columns:
            x = piv.reindex(order)[form].astype(float).values
            xs = np.clip(x, -XLIM_M, XLIM_M)
            ax.plot(xs, y + off, mk, ls="none", ms=4.5, color=col,
                    mfc=(col if fill else "white"), mew=1.0, label=lab)
            for xi, xc, yi in zip(x, xs, y + off):      # a run off the scale is drawn at the edge with its value
                if np.isfinite(xi) and xi != xc:
                    ax.annotate(f"{xi:+.1f} m", (xc, yi), xytext=(-4 if xc > 0 else 4, 0), textcoords="offset points",
                                ha=("right" if xc > 0 else "left"), va="center", fontsize=7, color=col)
    n_open = int((grp.reindex(order) == "open ground").sum())
    if 0 < n_open < len(order):
        ax.axhline(len(order) - n_open - 0.5, color="#9a9a9a", lw=0.6, ls=":")
    ax.set_xlim(-XLIM_M * 1.04, XLIM_M * 1.04)
    ax.set_yticks(y)
    ax.set_yticklabels([w.upper() for w in order], fontsize=8)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlabel("mean error 2005\u201309 (m), model less observed: positive = model too high", fontsize=8.5)
    ax.set_title("Each open-ground well's mean error, 2005\u201309, run from 1930" if open_only else
                 "Each well's mean error, 2005\u201309, run from 1930 (open ground above the line, forest below)",
                 fontsize=9.5, loc="left")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.11), ncol=2, fontsize=8, frameon=False)
    if open_only:
        from utils.render_utils import balance_level_names
        ax.set_xlim(-0.8, 0.12)   # 1.2.1: every error is negative; the band ends at +0.07 m
        balance_level_names(fig)
        for t_ in ax.get_legend().get_texts():
            t_.set_text(t_.get_text().replace("mean error over the modern seven-year spans (open-ground median), range", "range of the median open-ground error over the 14 modern seven-year spans"))
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def beta1_runs(cl, b, d, p_mean, pet_mean) -> dict:
    """The fitted floor's 2005-09 run at each beta_1 scaling of config.CCW_BETA1_SCALINGS, started at the unscaled
    equilibrium, exactly as Script 39 draws its 1989-96 band."""
    h0 = equilibrium_depth(b, p_mean, pet_mean, drainage_datum=d)
    return {s: hindcast_well(cl, b, h0, T0, T1, s, drainage_datum=d)[0] for s in config.CCW_BETA1_SCALINGS} if np.isfinite(h0) else {}


def plot_panels(ser: pd.DataFrame, tab: pd.DataFrame, band: tuple, fig_path) -> None:
    """39_04's layout for 2005-09: one panel an open-ground well, then each well's mean error. Values come in."""
    from matplotlib.dates import YearLocator, DateFormatter
    from matplotlib.ticker import FuncFormatter
    from utils.render_utils import balance_level_names
    apply_house_style()
    minus = FuncFormatter(lambda v, _p: f"{v:g}".replace("-", "\u2212"))
    wells = list(dict.fromkeys(ser["well"]))
    ncol = 3
    nrow = int(np.ceil((len(wells) + 2) / ncol))              # the error panel takes the last two slots
    fig, axes = plt.subplots(nrow, ncol, figsize=(9.0, 1.62 * nrow + 1.5), sharex=True, sharey=True)
    ax_ = axes.ravel()
    for i, w in enumerate(wells):
        ax, g = ax_[i], ser[ser["well"] == w]
        ax.fill_between(g["month"], g["pred_B_lo"], g["pred_B_hi"], color=GREEN, alpha=0.20, lw=0,
                        label=r"fitted-level model, $\beta_1$ range")
        ax.plot(g["month"], g["pred_B"], "-", lw=1.4, color=GREEN, label="fitted-level model")
        ax.plot(g["month"], g["pred_A_3.7"], "--", lw=0.8, color="#8a8a8a", label=f"fixed-floor model at {config.DRAINAGE_DATUM:.1f} m")
        ax.plot(g["month"], g["pred_A_MHW"], "-.", lw=0.8, color="#8a8a8a", label="fixed-floor model at mean high water")
        ax.plot(g["month"], g["observed_m"], "o-", ms=2.2, lw=0.9, color="#1b1b1b", label="readings")
        ax.axhline(0.0, color="#777777", lw=0.6, ls=":", label="ground surface")
        ax.set_title(w.upper(), fontsize=9.5, loc="left", pad=2)
        ax.tick_params(labelsize=8)
        ax.xaxis.set_major_locator(YearLocator())
        ax.xaxis.set_major_formatter(DateFormatter("%Y"))
        ax.yaxis.set_major_formatter(minus)
    ax_[0].set_xlim(pd.Timestamp("2005-01-01"), pd.Timestamp("2010-01-15"))
    for ax in ax_[len(wells) - ncol + 1: len(wells)]:         # the panels with nothing drawn beneath keep their dates
        ax.tick_params(labelbottom=True)
    gs = axes[-1, 0].get_gridspec()
    r0, c0 = divmod(len(wells), ncol)
    for ax in ax_[len(wells):]:
        ax.remove()
    axd = fig.add_subplot(gs[r0, c0:])
    sc = tab[tab["scored"] & tab["group"].eq("open ground")]
    piv = sc.pivot_table(index="well", columns="form", values="bias_m", aggfunc="first").reindex(wells)
    x = np.arange(len(wells)).astype(float)
    if all(np.isfinite(band)):
        axd.axhspan(band[0], band[1], color="#bdbdbd", alpha=0.45, lw=0,
                    label="range of the median open-ground error over the 14 modern seven-year spans")
    axd.axhline(0.0, color="#1b1b1b", lw=0.7)
    for form, mk, off, col, fill, lab in (("B", "o", 0.0, GREEN, True, "fitted-level model: each well's mean error"),
                                          ("A_3.7", "s", 0.2, GREY, False, f"fixed-floor model at {config.DRAINAGE_DATUM:.1f} m: each well's mean error"),
                                          ("A_MHW", "^", -0.2, GREY, False, "fixed-floor model at mean high water: each well's mean error")):
        axd.plot(x + off, piv[form].astype(float), mk, ls="none", ms=4, color=col, mfc=(col if fill else "white"), mew=0.9, label=lab)
    axd.set_xticks(x)
    axd.set_xticklabels([w.upper() for w in wells], fontsize=7, rotation=60)
    axd.tick_params(axis="y", labelsize=8)
    axd.yaxis.set_major_formatter(minus)
    axd.set_title("Each well's mean error (m), model less readings: negative = model too low", fontsize=9, loc="left", pad=2)
    h, l = ax_[0].get_legend_handles_labels()
    h2, l2 = axd.get_legend_handles_labels()
    fig.legend(h + h2, l + l2, loc="lower center", ncol=2, fontsize=8.5, frameon=False, bbox_to_anchor=(0.5, 0.0))
    fig.supylabel("water table (m; 0 = ground, negative below)", fontsize=9)
    fig.suptitle("The 2005\u201309 readings and the hindcast. Coefficients fitted on the comparison window, January 2018 to February 2026", fontsize=9)
    balance_level_names(fig)
    fig.tight_layout(rect=(0, 1.2 / fig.get_size_inches()[1], 1, 1), h_pad=0.5)
    render_figure(fig, fig_path)
    plt.close(fig)


def long_record(s39, cl, mb, wells_clean, p_mean, pet_mean) -> pd.DataFrame | None:
    """39b_05: Script 48's four runs at one well (48_13), and BOTH_WELL's readings, old and new, against its
    fitted-floor run from 1930. Twelve-month means: the run needs 11 of the 12 months, the readings 9."""
    from utils.hindcast_utils import load_ccw, observed_series
    if not paths.OUT_48_OPEN_DUNE_MEAN_1930.exists() or BOTH_WELL not in mb:
        warn("48_13 is absent, or 39b_05's well has no fitted floor; 39b_05 is not drawn")
        return None
    a = pd.read_csv(paths.OUT_48_OPEN_DUNE_MEAN_1930, parse_dates=["month"]).set_index("month")
    p39 = pd.read_csv(paths.OUT_39_PER_WELL)
    p39 = p39[p39["well"].map(normalize_well_name) == BOTH_WELL].iloc[0]
    old, _n = observed_series(load_ccw()[0], p39["code"], p39["datum_offset_m"])
    col = {normalize_well_name(c): c for c in wells_clean.columns}[BOTH_WELL]
    new = drop_filled(_month_start(pd.to_numeric(wells_clean[col], errors="coerce").dropna()).rename(col), col)
    ob = pd.concat([old, new]); ob = ob.groupby(ob.index).mean()
    b, d = mb[BOTH_WELL]
    run, _s = hindcast_well(cl, b, equilibrium_depth(b, p_mean, pet_mean, drainage_datum=d), cl.index.min(),
                            cl.index.max(), 1.0, drainage_datum=d)
    idx = pd.date_range(cl.index.min(), pd.Timestamp(config.REFERENCE_CUTOFF_DATE), freq="MS")
    out = a.reindex(idx).rename(columns={"observed_m": "a_observed_m"})
    out["b_observed_m"], out["b_fitted_floor_m"] = ob.reindex(idx), run.reindex(idx)
    out["b_observed_12m"] = out["b_observed_m"].rolling(12, min_periods=9).mean()
    out["b_fitted_floor_12m"] = out["b_fitted_floor_m"].rolling(12, min_periods=11).mean()
    out.index.name = "month"
    return out


def plot_long_record(lr: pd.DataFrame, well_a: str, fig_path) -> None:
    from matplotlib.ticker import FuncFormatter
    from matplotlib.dates import YearLocator, DateFormatter
    from utils.hindcast_utils import load_ccw
    apply_house_style()
    minus = FuncFormatter(lambda v, _p: f"{v:g}".replace("-", "\u2212"))
    T, end = pd.Timestamp, pd.offsets.MonthEnd(0)
    ccw = load_ccw()[0]["month"]
    r0, r1 = (pd.Period(x, "M").to_timestamp() for x in config.RANWELL_HINDCAST_SPAN)
    spans = [("Ranwell\n1951\u201353", r0, r1 + end, "#9ecae1"), ("CCW\n1989\u201396", ccw.min(), ccw.max() + end, "#fdd0a2"),
             ("wet\n1998\u2013\n2000", T("1998-01-01"), T("2000-12-31"), "#6baed6"),
             ("network\nstarts\n2005\u201309", T("2005-03-01"), T1 + end, "#b2dfa8"),
             ("models\nfitted\n2018\u201326", T(config.COMPARISON_WINDOW_START), T(config.REFERENCE_CUTOFF_DATE), "0.85")]
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(7.2, 5.8), sharex=True)
    for ax in (a1, a2):
        for _t, s_, e_, c_ in spans:
            ax.axvspan(s_, e_, color=c_, alpha=0.5, lw=0, zorder=0)
        ax.grid(True, ls="--", alpha=0.35, lw=0.5)
        ax.tick_params(labelsize=8)
        ax.yaxis.set_major_formatter(minus)
    for t_, s_, e_, _c in spans:
        a1.annotate(t_, (s_ + (e_ - s_) / 2, 1), xycoords=("data", "axes fraction"), xytext=(0, 3), textcoords="offset points",
                    ha="center", va="bottom", fontsize=7.5, linespacing=1.05)
    for c_, lab, col, ls in (("water_budget_m", "water budget", "#7b3294", "-."), ("tlm_m", "TLM", "#d95f02", ":"),
                             ("fixed_floor_m", f"fixed-floor model, {config.DRAINAGE_DATUM:.1f} m", "0.5", "--"),
                             ("fitted_floor_m", "fitted-level model", GREEN, "-"), ("a_observed_m", "readings", "black", "-")):
        a1.plot(lr.index, lr[c_], color=col, ls=ls, lw=1.0, label=lab)
    a1.set_ylim(bottom=-14.5)
    a1.legend(loc="upper left", fontsize=7.5, frameon=False)
    a1.set_title(f"(a) The four models at {well_a.upper()}, month by month", fontsize=8.5, loc="left", y=0.02, x=0.008)
    a2.plot(lr.index, lr["b_fitted_floor_12m"], color=GREEN, lw=1.6, label="fitted-level model")
    a2.plot(lr.index, lr["b_observed_12m"], color="black", lw=1.8, label="readings")
    a2.set_ylim(-1.45, 0.15)
    a2.legend(loc="upper left", fontsize=7.5, frameon=False, ncol=2)
    a2.set_title(f"(b) {BOTH_WELL.upper()}, mean of the last twelve months", fontsize=8.5, loc="left", y=0.02, x=0.008)
    fig.supylabel("water table (m; 0 = ground, negative below)", fontsize=8.5)
    a2.set_xlim(T("1930-01-01"), T("2027-06-01"))
    a2.xaxis.set_major_locator(YearLocator(10))
    a2.xaxis.set_major_formatter(DateFormatter("%Y"))
    fig.tight_layout()
    render_figure(fig, fig_path)
    plt.close(fig)


def main(no_fig: bool = False) -> int:
    banner(SCRIPT_ID, "The 2005-09 hindcast: the fitted-floor model before its fit window", __version__)
    DIR_39B.mkdir(parents=True, exist_ok=True)

    phase(1, "Load Script 39's machinery, coefficients and its report numbers")
    n39 = read_39_numbers()
    if n39 is None:
        warn("Script 39's report numbers are absent; Script 39 skipped or has not run, so 39b skips too")
        return 0
    s39 = load_script("39_ccw_hindcast.py", "_s39_for_39b")
    _obs, _cmap, cl, md, loc, _ch = s39.load_inputs()
    wells_clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    p_mean, pet_mean = float(cl["P_m"].mean()), float(cl["PET"].mean())
    mb, mb_undef, mb_binds = s39.load_model_b()
    mhw = s39.mhw_level()
    m16 = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
    m16 = m16[m16["level"] == "well"].assign(k=lambda d: d["well"].map(normalize_well_name)).set_index("k")
    lo, hi = _num(n39, "ccw_modern_window_bias_min_m"), _num(n39, "ccw_modern_window_bias_max_m")
    info(f"window {T0:%Y-%m}..{T1:%Y-%m}; climate from {cl.index.min():%Y-%m}; modern spans' bias range "
         f"{lo:+.3f}..{hi:+.3f} m; mean high water {mhw:.3f} m")

    phase(2, "Each well read in 2005-09: admit, run from 1930 and from its first reading, score")
    rows, n_read_any = [], 0
    series, b1_bias = [], []
    for col in wells_clean.columns:
        k = normalize_well_name(col)
        ob = well_obs(wells_clean, col, k)
        n_read = int((~ob["censored_at_pipe_base"]).sum()) if len(ob) else 0
        n_dry = int(ob["censored_at_pipe_base"].sum()) if len(ob) else 0
        if n_read == 0 and n_dry == 0:
            continue
        n_read_any += 1
        in_forest = bool(loc.loc[k, "in_forest"]) if (k in loc.index and pd.notna(loc.loc[k, "in_forest"])) else None
        edge = k in config.FOREST_EDGE_OPEN_WELLS
        group = ("forest" if in_forest else "open ground beside the forest edge" if edge else "open ground")
        why = ""
        if k in mb_undef:
            why = f"fitted floor not defined (implied floor {mb_undef[k]:+.2f} m, not below ground)"
        elif k not in mb:
            why = "no comparison-window coefficients (not a reference well)"
        elif n_read < config.HC0509_MIN_MONTHS:
            why = f"{n_read} read months, below {config.HC0509_MIN_MONTHS}"
        base = dict(well=k, group=group, group_rank={"open ground": 0, "open ground beside the forest edge": 1,
                                                     "forest": 2}[group],
                    in_forest=in_forest, n_read=n_read, n_dry=n_dry,
                    first_read=(ob.loc[~ob["censored_at_pipe_base"], "month"].min() if n_read else pd.NaT),
                    scored=(why == ""), excluded_because=why)
        if why:
            note(f"{k}: excluded - {why}")
            rows.append(dict(base, form=""))
            continue
        # the three forms' coefficients and floors, exactly as Script 39 takes them for 1989-96
        bb, db = mb[k]
        coefs = {"B": (bb, db)}
        if s39.model_a_ok(md, k):
            coefs["A_3.7"] = (tuple(float(md.loc[k, c]) for c in BETA_COLS), float(config.DRAINAGE_DATUM))
        g = float(loc.loc[k, "ground_elev_m"]) if k in loc.index else np.nan
        if np.isfinite(mhw) and np.isfinite(g):
            hh = pd.to_numeric(wells_clean[col], errors="coerce").dropna()
            fm = s39.fixed_floor_fit(hh, cl, col, g - mhw)
            if fm is not None and fm["beta_3_drainage"] > 0:
                coefs["A_MHW"] = ((fm["beta_1_recharge"], fm["beta_2_atmospheric_draw"], fm["beta_3_drainage"]),
                                  float(g - mhw))
        preds, spin = {}, np.nan
        for f in FORMS:
            if f not in coefs:
                preds[f] = None
                continue
            b, d = coefs[f]
            h0 = equilibrium_depth(b, p_mean, pet_mean, drainage_datum=d)
            if not np.isfinite(h0):
                preds[f] = None
                continue
            preds[f], spin = hindcast_well(cl, b, h0, T0, T1, 1.0, drainage_datum=d)
        sc1930 = {r["form"]: r for r in s39.three_form_scores(ob, k, 0.0, preds)}
        by_b1 = beta1_runs(cl, bb, db, p_mean, pet_mean)                 # 1.3.0: 39_04's green band
        for s_, p_ in by_b1.items():
            b1_bias.append(dict(well=k, group=group, scaling=s_, bias_m=next(
                r["bias_m"] for r in s39.three_form_scores(ob, k, 0.0, {"B": p_}))))
        if group == "open ground":
            t_ = pd.date_range(T0, T1, freq="MS")
            rd = ob.loc[~ob["censored_at_pipe_base"]].set_index("month")["depth_m_bg"]
            band_ = pd.concat(list(by_b1.values()), axis=1)
            series.append(pd.DataFrame({"well": k, "month": t_, "observed_m": rd.reindex(t_).values,
                                        "pred_B": preds["B"].reindex(t_).values, "pred_B_lo": band_.min(axis=1).reindex(t_).values,
                                        "pred_B_hi": band_.max(axis=1).reindex(t_).values,
                                        **{f"pred_{f}": (preds[f].reindex(t_).values if preds.get(f) is not None else np.nan)
                                           for f in ("A_3.7", "A_MHW")}}))
        first = s39.from_first_reading(ob, k, 0.0, cl, T1, {f: ((*coefs[f][0], coefs[f][1], 0.0) if f in coefs
                                                                else None) for f in FORMS})
        scf = {r["form"]: r for r in s39.three_form_scores(ob, k, 0.0, first)}
        for f in FORMS:
            a, z = sc1930.get(f, {}), scf.get(f, {})
            b, d = coefs.get(f, ((np.nan,) * 3, np.nan))
            rows.append(dict(base, form=f, nse=a.get("nse", np.nan), bias_m=a.get("bias_m", np.nan),
                             rmse_read_m=a.get("rmse_read_m", np.nan),
                             n_dry_run_above_bound=a.get("n_dry_run_above_pipe_base", np.nan),
                             nse_first_reading=z.get("nse", np.nan), bias_m_first_reading=z.get("bias_m", np.nan),
                             beta_1=b[0], beta_2=b[1], beta_3=b[2], floor_m=d,
                             beta_3_at_bound=(f == "B" and k in mb_binds), spinup_months=spin,
                             fit_start=(str(m16.loc[k, "fit_start"]) if k in m16.index else ""),
                             fit_end=(str(m16.loc[k, "fit_end"]) if k in m16.index else "")))
        b_ = sc1930.get("B", {})
        step(f"{k.upper():6s} {group:12s} n {n_read:2d}  B: bias {b_.get('bias_m', np.nan):+.3f} m, "
             f"NSE {b_.get('nse', np.nan):+.2f}")
    tab = pd.DataFrame(rows)
    tab.to_csv(OUT_39B_PER_WELL, index=False, float_format="%.6g")
    saved(f"{OUT_39B_PER_WELL.name} ({len(tab)} rows)")
    ser = pd.concat(series, ignore_index=True)
    ser.to_csv(paths.OUT_39B_OPEN_SERIES, index=False, float_format="%.5g")
    saved(f"{paths.OUT_39B_OPEN_SERIES.name} ({ser['well'].nunique()} wells)")
    lr = long_record(s39, cl, mb, wells_clean, p_mean, pet_mean)
    if lr is not None:
        lr.to_csv(paths.OUT_39B_LONG_RECORD, float_format="%.5g")
        saved(paths.OUT_39B_LONG_RECORD.name)
    if not no_fig:
        plot_panels(ser, tab, (lo, hi), paths.OUT_39B_OPEN_SERIES_FIG)
        if lr is not None:
            plot_long_record(lr, config.FIGURE_WELL_FIXED["open_dune"], paths.OUT_39B_LONG_RECORD_FIG)
        plot(tab, (lo, hi), OUT_39B_FIG)
        plot(tab, (lo, hi), paths.OUT_39B_FIG_OPEN, open_only=True)
        saved(OUT_39B_FIG.name)

    phase(3, "Report numbers and the verdict")
    rr = ReportNumbers()
    sc = tab[tab["scored"]]
    wl = sc.drop_duplicates("well")
    sel = {"open": sc["group"].eq("open ground"), "forest": sc["group"].eq("forest")}
    n_open = int(wl["group"].eq("open ground").sum())
    rr.add("hc0509_window_first_month", f"{T0:%Y-%m}", unit="month", note="first month of the hindcast window (config.HC0509_START)")
    rr.add("hc0509_window_last_month", f"{T1:%Y-%m}", unit="month", note="last month of the hindcast window (config.HC0509_END)")
    rr.add("hc0509_record_first_month", f"{wl['first_read'].min():%Y-%m}", unit="month",
           note="first month a scored well was read in the window (the network's first reading)")
    _net = (cl["P_m"] - cl["PET"]) * 1000.0
    rr.add("hc0509_net_mm_yr", float(_net.loc[T0:T1].mean() * 12), unit="mm/yr", note="rainfall less PET over the window, mm a year")
    rr.add("hc0509_min_months", config.HC0509_MIN_MONTHS, unit="months",
           note="config.HC0509_MIN_MONTHS: read months a well needs in the window to be scored (RECLEN_MIN_FIT_MONTHS)")
    rr.add("hc0509_min_open_wells", config.HC0509_MIN_OPEN_WELLS, unit="wells",
           note="config.HC0509_MIN_OPEN_WELLS: fewer open-ground wells and the verdict is 'not decided'")
    rr.add("hc0509_nse_min", config.HC0509_NSE_MIN, unit="", note="config.HC0509_NSE_MIN: the NSE the open-ground median must exceed")
    rr.add("hc0509_both_well", BOTH_WELL.upper(), unit="well", note="39b_05 (b): the well drawn, read in both 1989-96 and 2005-09")
    rr.add("hc0509_n_wells_read", n_read_any, unit="wells", note="wells with any reading or dry month in the window")
    rr.add("hc0509_n_wells_scored", len(wl), unit="wells", note="wells scored: enough read months and a defined fitted floor")
    rr.add("hc0509_n_open", n_open, unit="wells", note="scored open-ground wells (in_forest False, not beside the forest edge): the headline")
    rr.add("hc0509_n_forest", int(wl["group"].eq("forest").sum()), unit="wells", note="scored wells under forest (in_forest True), reported separately")
    ex = tab[~tab["scored"]]
    rr.add("hc0509_n_excluded_short", int(ex["excluded_because"].str.contains("read months").sum()), unit="wells",
           note=f"wells read in the window but with fewer than {config.HC0509_MIN_MONTHS} read months")
    rr.add("hc0509_n_excluded_no_model", int((~ex["excluded_because"].str.contains("read months")).sum()), unit="wells",
           note="wells read in the window with no defined fitted floor (not a reference well, or its floor not below ground)")
    rr.add("hc0509_n_read_months_median_open", float(wl.loc[wl["group"].eq("open ground"), "n_read"].median()),
           unit="months", note="median read months in the window over the scored open-ground wells")
    rr.add("hc0509_n_dry_months", int(wl["n_dry"].sum()), unit="months", note="dry months at the scored wells in the window (scored as Script 39 scores a reading at the pipe base)")
    rr.add("hc0509_fit_start_first", str(min(sc.loc[sc["form"].eq("B"), "fit_start"])), unit="month",
           note="earliest first month of a scored well's comparison-window fit (03_16 fit_start)")
    rr.add("hc0509_fit_end", str(max(sc.loc[sc["form"].eq("B"), "fit_end"])), unit="month", note="last month of the comparison-window fits (03_16 fit_end)")
    rr.add("hc0509_spinup_months", int(sc["spinup_months"].dropna().iloc[0]), unit="months",
           note="months of the run from the climate record's first month before the window opens")
    for run, cn, cb, how in (("1930", "nse", "bias_m", "run from 1930 at its equilibrium"),
                             ("first", "nse_first_reading", "bias_m_first_reading",
                              "run from the well's first reading in the window")):
        for grp, m in sel.items():
            gw = "open-ground wells (in_forest False, not beside the forest edge)" if grp == "open" else "wells under forest (in_forest True)"
            for f in FORMS:
                s = sc[m & sc["form"].eq(f)]
                rr.add(f"hc0509_{run}_{grp}_nse_median_{SLUG[f]}", float(pd.to_numeric(s[cn], errors="coerce").median()),
                       unit="", note=f"median per-well NSE over 2005-09, {LABEL[f]}, {how}; {gw}, n = {s[cn].notna().sum()}")
                rr.add(f"hc0509_{run}_{grp}_bias_m_median_{SLUG[f]}", float(pd.to_numeric(s[cb], errors="coerce").median()),
                       unit="m", note=f"median per-well bias, predicted less observed, over 2005-09, {LABEL[f]}, {how}; {gw}, n = {s[cb].notna().sum()}")
    ob_ = sc[sel["open"] & sc["form"].eq("B")]
    rr.add("hc0509_1930_open_bias_m_min_B", float(ob_["bias_m"].min()), unit="m", note="smallest open-ground fitted-floor bias over 2005-09, run from 1930")
    rr.add("hc0509_1930_open_bias_m_max_B", float(ob_["bias_m"].max()), unit="m", note="largest open-ground fitted-floor bias over 2005-09, run from 1930")
    rr.add("hc0509_1930_open_n_bias_negative_B", int((ob_["bias_m"] < 0).sum()), unit="wells",
           note="open-ground wells where the fitted floor, run from 1930, runs below the 2005-09 readings on average")
    rr.add("hc0509_1930_open_n_nse_positive_B", int((ob_["nse"] > 0).sum()), unit="wells",
           note="open-ground wells where the fitted floor's 2005-09 NSE, run from 1930, is above 0")
    rr.add("hc0509_1930_open_rmse_m_median_B", float(ob_["rmse_read_m"].median()), unit="m",
           note="median per-well RMSE over the read months, open ground, fitted floor, run from 1930")
    for r in sc[sc["form"].eq("B")].itertuples():
        for q, u in (("bias_m", "m"), ("nse", "")):
            rr.add(f"hc0509_1930_well_{r.well}_{q}_B", float(getattr(r, q)), unit=u, well=r.well.upper(),
                   note=f"{r.well.upper()} ({r.group}): {q} over 2005-09, the fitted floor run from 1930")
    # 1.3.0 (Martin 2026-12-30: "treat it the same as the 89 to 96 dry spell"): the beta_1 range, which form comes nearest,
    # the weather of the three years before, and how high the wells stood.
    b1 = pd.DataFrame(b1_bias)
    b1 = b1[b1["group"].eq("open ground")].groupby("scaling")["bias_m"].median()
    s_max = max(config.CCW_BETA1_SCALINGS)
    rr.add("hc0509_beta1_max_pct", (s_max - 1.0) * 100.0, unit="%", note="largest beta_1 scaling run (config.CCW_BETA1_SCALINGS), percent above the fitted value")
    rr.add("hc0509_beta1_max_open_bias_m_median_B", float(b1.loc[s_max]), unit="m",
           note="median open-ground bias over 2005-09, the fitted floor run from 1930 with beta_1 at that scaling")
    ye = ser.assign(e=ser["pred_B"] - ser["observed_m"], y=ser["month"].dt.year).pivot_table(index="well", columns="y", values="e")
    full_ = ye[ye[T0.year].notna()]
    for y in range(T0.year, T1.year + 1):
        rr.add(f"hc0509_1930_open_bias_m_{y}_B", float(ye[y].median()), unit="m", note=f"median over the {int(ye[y].notna().sum())} open-ground wells read in {y} of each well's mean error that year, fitted floor run from 1930")
        rr.add(f"hc0509_1930_open_bias_m_{y}_firstwells_B", float(full_[y].median()), unit="m", note=f"the same at the {len(full_)} wells read from {T0.year}")
    bw_ = sc[sel["open"] & sc["form"].eq("B")]["bias_m"]
    rr.add("hc0509_1930_open_n_bias_within_10cm_B", int((bw_.abs() < 0.1).sum()), unit="wells", note="open-ground wells whose mean error over 2005-09 is under 0.1 m in size, fitted floor run from 1930")
    rr.add("hc0509_1930_open_bias_m_median_less2_B", float(bw_.sort_values().iloc[2:].median()), unit="m", note="the open-ground median error with the two wells of largest error left out")
    for grp, m in sel.items():
        q_ = sc[m].pivot_table(index="well", columns="form", values="bias_m", aggfunc="first").abs()
        for f in FORMS:
            rr.add(f"hc0509_1930_{grp}_n_closest_{SLUG[f]}", int((q_.idxmin(axis=1) == f).sum()), unit="wells",
                   note=f"{grp} wells where {LABEL[f]}, run from 1930, has the smallest mean error of the three over 2005-09")
    for r in sc[sel["forest"] & sc["form"].ne("B")].itertuples():
        rr.add(f"hc0509_1930_well_{r.well}_nse_{SLUG[r.form]}", float(r.nse), unit="", well=r.well.upper(),
               note=f"{r.well.upper()} (forest): NSE over 2005-09, {LABEL[r.form]}, run from 1930")
        rr.add(f"hc0509_1930_well_{r.well}_bias_m_{SLUG[r.form]}", float(r.bias_m), unit="m", well=r.well.upper(),
               note=f"{r.well.upper()} (forest): mean error over 2005-09, {LABEL[r.form]}, run from 1930")
    n36 = _net.reindex(pd.date_range(cl.index.min(), cl.index.max(), freq="MS")).rolling(36, min_periods=35).mean() * 12
    for y in range(T0.year, T1.year + 1):
        rr.add(f"hc0509_net36_to_{y}_mm_yr", float(n36.loc[f"{y}-12-01"]), unit="mm/yr", note=f"rainfall less PET over the three years {y - 2}-{y}, mm a year")
    ow = {normalize_well_name(c): c for c in wells_clean.columns}
    lv = pd.DataFrame({k: drop_filled(_month_start(pd.to_numeric(wells_clean[ow[k]], errors="coerce").dropna()).rename(ow[k]), ow[k])
                       for k in wl.loc[wl["group"].eq("open ground"), "well"]})
    ref_ = lv.loc[pd.Timestamp(config.RECORD_FIT_START):pd.Timestamp(config.REFERENCE_CUTOFF_DATE)]
    clim = ref_.groupby(ref_.index.month).mean()
    an = lv - clim.reindex(lv.index.month).set_index(lv.index)
    amed = an.median(axis=1)
    for y in range(T0.year, T1.year + 2):
        rr.add(f"hc0509_anom_m_{y}", float(amed.loc[str(y)].mean()), unit="m",
               note=f"{y}: median over the scored open-ground wells read each month of the level less that well's own mean for the calendar month since {config.RECORD_FIT_START}, averaged over the year")
    rr.add("hc0509_anom_m_max_year_since_2010", float(amed.loc[pd.Timestamp(config.RECORD_FIT_START):].groupby(lambda t: t.year).mean().max()), unit="m",
           note="the same, the highest calendar year since the fit record begins")
    # 1.1.0 (Martin 2026-12-28: "And the unequal records length is also a reason why we started from 2010"): how many
    # of the reference network (the wells with a comparison-window fit, 03_16) were read before 2010. A read month is a
    # reading Script 01 did not fill (D-387), as above. Additive; counts only, no score.
    ref = sorted(m16.index)
    cols = {normalize_well_name(c): c for c in wells_clean.columns}
    first_year = {}
    for k in ref:
        c = cols.get(k)
        if c is None:
            continue
        o = _month_start(pd.to_numeric(wells_clean[c], errors="coerce").dropna())
        o = drop_filled(o.rename(c), c)
        if len(o):
            first_year[k] = int(o.index.min().year)
        yrs_read = set(o.index.year)
        for y in range(T0.year, T1.year + 2):
            first_year.setdefault(f"_{y}", 0)
            if y in yrs_read:
                first_year[f"_{y}"] += 1
    fy = {k: v for k, v in first_year.items() if not k.startswith("_")}
    n_pre = int(sum(1 for k in ref if cols.get(k) is not None and len(
        drop_filled(_month_start(pd.to_numeric(wells_clean[cols[k]], errors="coerce").dropna()).rename(cols[k]),
                    cols[k]).loc[T0:T1])))
    rr.add("hc0509_ref_n_wells", len(ref), unit="wells", note="wells in the reference network (a comparison-window fit in 03_16)")
    rr.add("hc0509_ref_n_read_pre2010", n_pre, unit="wells",
           note=f"reference wells read at any time in {T0:%Y-%m}..{T1:%Y-%m} (a month Script 01 filled not counted)")
    rr.add("hc0509_ref_n_first_read_2010_on", int(sum(1 for v in fy.values() if v > T1.year)), unit="wells",
           note=f"reference wells first read in {T1.year + 1} or later")
    for y in range(T0.year, T1.year + 2):
        rr.add(f"hc0509_ref_n_read_in_{y}", int(first_year.get(f"_{y}", 0)), unit="wells",
               note=f"reference wells read in at least one month of {y}")
        rr.add(f"hc0509_ref_n_first_read_{y}", int(sum(1 for v in fy.values() if v == y)), unit="wells",
               note=f"reference wells whose first reading falls in {y}")
    # the verdict (config.HC0509_*, fixed before the first run)
    B = float(ob_["bias_m"].median())
    N = float(ob_["nse"].median())
    v, side = verdict(B, N, lo, hi, n_open)
    rr.add("hc0509_verdict", v, unit="text", note="config.HC0509_* rule on the open-ground median bias and NSE of the fitted floor run from 1930, against Script 39's ccw_modern_window_bias_min_m..max_m; fixed before the first run")
    rr.add("hc0509_bias_position", side, unit="text", note="where the open-ground median bias lies against the 14 modern spans' range")
    rr.add("hc0509_bias_beyond_range_m", float(max(lo - B, B - hi, 0.0)), unit="m",
           note="how far the open-ground median bias lies outside the modern spans' range (0 inside)")
    # beside it, not deciding: the spans that do not overlap 2005-09, and 1989-96
    yrs = {int(p.rsplit("_", 1)[1]): _num(n39, p) for p in n39.index
           if p.startswith("ccw_modern_window_bias_m_") and p.rsplit("_", 1)[1].isdigit()}
    nov = {y: b for y, b in yrs.items() if pd.Timestamp(year=y, month=5, day=1) > T1 and np.isfinite(b)}
    if nov:
        lo2, hi2 = min(nov.values()), max(nov.values())
        rr.add("hc0509_modern_nooverlap_n", len(nov), unit="windows", note="modern 84-month spans that start after the window ends (none of their months in 2005-09)")
        rr.add("hc0509_modern_nooverlap_first_year", str(min(nov)), unit="year", note="first such span's start")
        rr.add("hc0509_modern_nooverlap_bias_min_m", lo2, unit="m", note="lowest such span's open-ground median bias (Script 39)")
        rr.add("hc0509_modern_nooverlap_bias_max_m", hi2, unit="m", note="highest such span's open-ground median bias (Script 39)")
        rr.add("hc0509_bias_position_nooverlap", ("below the range" if B < lo2 else "above the range" if B > hi2
                                                  else "inside the range"), unit="text",
               note="where the open-ground median bias lies against the spans that do not overlap 2005-09 (reported, not deciding)")
    cb_, cn_ = _num(n39, "ccw_1930_open_bias_m_median_B"), _num(n39, "ccw_1930_open_nse_median_B")
    rr.add("hc0509_abs_bias_exceeds_1989_96", str(bool(np.isfinite(cb_) and abs(B) > abs(cb_))), unit="text",
           note="is the 2005-09 open-ground median bias larger in size than 1989-96's (ccw_1930_open_bias_m_median_B)")
    rr.add("hc0509_abs_bias_minus_1989_96_m", float(abs(B) - abs(cb_)), unit="m",
           note="size of the 2005-09 open-ground median bias less 1989-96's")
    rr.add("hc0509_nse_minus_1989_96", float(N - cn_), unit="", note="2005-09 open-ground median NSE less 1989-96's (ccw_1930_open_nse_median_B)")
    rr.save(OUT_39B_REPORT_NUMBERS)
    saved(f"{OUT_39B_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    result("open ground, fitted floor from 1930", f"n {n_open}; median bias {B:+.3f} m, median NSE {N:+.2f}; "
           f"modern spans {lo:+.3f}..{hi:+.3f} m; 1989-96 {cb_:+.3f} m, NSE {cn_:+.2f}")
    result("verdict (config.HC0509_*)", f"{v}" + (f" ({side})" if side else ""))
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="The 2005-09 hindcast (SQ-10)")
    ap.add_argument("--no-fig", action="store_true", help="write the CSVs only, no figure")
    args = ap.parse_args()
    raise SystemExit(main(no_fig=args.no_fig))
