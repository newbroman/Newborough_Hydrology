"""
48v_forest_level.py - Does a fitted level that moves explain the 1989-96 error under the forest?
================================================================================================

A step of its own (CLAUDE.md section 1). SQ-41, its marks written in notes/reference/QUESTION_REGISTER.md before the run. Martin, NRG coordinator
thread, 2027-01-01: 13:24 UTC, that the floor at mean high water beats the fitted level at the wells under the forest "may be a clue"; 13:28 UTC,
"Yes, please run that test."

METHOD
  At the nine wells read in 1989-96 the fitted-level model is run from 1930 three ways: its level held still, moving with the groundwater dome
  (Script 48m), and sinking with the dome without rising above its recent average (Script 48n). The share and the ceiling are the ones those scripts
  set on the 43 open-dune wells; only a well's own four coefficients are fitted, on the comparison window, and at WMC3 on January 2010 to December
  2017, before it was felled. The build-up is the mean error of the dry years less that of the first years (config.FOREST_LEVEL_*), on read months.
  The step stops unless the dome's shift repeats Script 48m's at the open wells and the still runs repeat Script 39's mean errors.

LIMITS
  Two wells under trees, both often read at the bottom of the dipwell, so their errors are lower limits. A forest well's place on the dome's line
  is set by its distances to the lake and the shore; the line does not know of the bedrock ridge.

READS   Scripts 01 and 03 through 48e; 39_01, 39_08, 48m_09 and the report numbers of 48m and 48n; the 1989-96 readings through hindcast_utils
OUTPUTS (outputs/48v_forest_level/, paths.DIR_48V; --out writes elsewhere, for a trial)
  48v_01_per_well.csv, 48v_02_error_by_year.csv, 48v_03_error_by_year.png, 48v_report_numbers.csv (forestlevel_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2027-01-01 (changelog 2027-01-01c; SQ-41; Martin, NRG coordinator thread, 13:28 UTC). First issue.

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
from utils import model_utils as mu                           # noqa: E402
from utils.console_utils import banner, done, phase, result, saved   # noqa: E402
from utils.data_utils import normalize_well_name as nw        # noqa: E402
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils.render_utils import apply_house_style, render_figure   # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48v"
MATCH_TOL = 1e-3                                              # metres
FORMS = {"still": "level held still", "dome": "level moves with the dome", "ceiling": "level sinks with the dome, does not rise"}
LOOK = {"still": ("#1b1b1b", "-"), "dome": ("#2b6cb0", "-"), "ceiling": ("#b2182b", "--")}


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def key(path, name: str) -> float:
    t = pd.read_csv(path)
    return float(t.loc[t["Parameter"].eq(name), "Value"].iloc[0])


def plot(Y: pd.DataFrame, groups: dict, fig_path) -> None:
    apply_house_style()
    fig, axes = plt.subplots(1, 3, figsize=(8.0, 3.7), sharey=True)
    y = Y[Y["fit"].eq("paper") & Y["period"].eq("1989-96")]
    panels = ((groups["open"], f"(a) Open dune, {len(groups['open'])} wells"), (["nw11"], "(b) NW11, under trees"), (["wmc3"], "(c) WMC3, felled 2017"))
    for ax, (ws, title) in zip(axes, panels):
        for f, lab in FORMS.items():
            m = y[y["well"].isin(ws) & y["form"].eq(f)].groupby("year")["mean_error_m"].median()
            ax.plot(m.index, m, LOOK[f][1], marker="o", ms=4, color=LOOK[f][0], label=lab)
        ax.axhline(0, color="#777777", lw=0.7)
        ax.set_title(title, fontsize=9.5, loc="left")
        ax.tick_params(labelsize=9)
    axes[0].set_ylabel("mean error of the year (m)", fontsize=9)
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0.08, 1, 1))
    render_figure(fig, fig_path)
    plt.close(fig)


def main(out_dir: str | None = None) -> int:
    banner(SCRIPT_ID, "A moving fitted level at the wells with a forest link, 1989-96 (SQ-41)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48V
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Inputs, and the dome's shift at each well")
    H, M = load_sibling("48h_moving_level.py", "s48h_for_48v"), load_sibling("48m_dome_level.py", "s48m_for_48v")
    s48, s39b, s39c = (load_sibling(f, a) for f, a in (("48e_balance_level.py", "s48e_for_48v"), ("39b_hindcast_2005_09.py", "s39b_for_48v"), ("39c_hindcast_extremes.py", "s39c_for_48v")))
    lev, cols, cl, _master = s48.load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Script 48m
    cols = {nw(k): v for k, v in cols.items()}
    levels = {w: lev[c].dropna() for w, c in cols.items()}
    rec0, cw0, cw1, split = map(pd.Timestamp, (config.RECORD_FIT_START, config.COMPARISON_WINDOW_START, config.REFERENCE_CUTOFF_DATE, config.MODEL_AB_SPLIT_DATE))
    zero = pd.Series(0.0, index=cl.index)

    def fit(w, sh, k, early):
        if early:                                             # as Script 39 fits its pre-2018 window: dry months left out
            h = levels[w][levels[w].index < split]
            return H.fit(mu.build_ssm_frame(h, cl, lag=config.HEADLINE_LAG).loc[rec0:], sh, k)
        return H.fit_window(levels[w], cl, mu.dry_bounds(cols[w]), sh, k, cw0, cw1, None)

    def steady(f):
        return (f[0] * cl["P_m"].mean() - f[1] * cl["PET"].mean()) / f[2] + f[3]

    opens = [nw(w) for w in open_set_wells()]
    base = [fit(w, zero, 0.0, False) for w in opens]
    b1, b2 = (float(np.median([b[i] for b in base])) for i in (0, 1))
    dome = M.Dome(config.DOME_LAKE_M_OD, config.DOME_SHORE_M_OD)
    Z = dome.run((b1 * cl["P_m"] - b2 * cl["PET"]).to_numpy(), key(paths.OUT_48M_REPORT_NUMBERS, "dome_diffusivity_m2_month"))
    loc = pd.read_csv(paths.INT_LOCATIONS)
    loc.index = loc["Name"].map(nw)
    lake = nw(s48.LAKE)
    dl = np.hypot(loc["E"] - loc.at[lake, "E"], loc["N"] - loc.at[lake, "N"])
    place = (config.DOME_LINE_M * dl / (dl + loc["dist_coast_m"])).to_dict()

    def shift(w, b3):
        """as Script 48m's shift_of: what a still level, with this beta_3, gets wrong on the dome's own series"""
        y = pd.Series([np.interp(place[w], dome.s, r) for r in Z], index=cl.index)
        f = M.held_fit(y, cl, b3, cw0, cw1)
        e = (y - H.run(steady(f), cl.index, cl, zero, f, 0.0)).reindex(cl.index).fillna(0.0)
        sh = ((e - (1.0 - f[2]) * e.shift(1)) / f[2]).fillna(0.0)
        return sh - sh.loc[cw0:cw1].mean()

    phase(2, "The runs from 1930")
    obs, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    pw.index = pw["well"].map(nw)
    under, beside = list(config.FOREST_LEVEL_UNDER_TREES), list(config.FOREST_LEVEL_BESIDE)
    groups = {"under trees": under, "beside": beside, "open": [w for w in pw.index if w in opens]}
    share = {"still": (0.0, np.inf), "dome": (key(paths.OUT_48M_REPORT_NUMBERS, "dome_share_dome"), np.inf),
             "ceiling": (key(paths.OUT_48N_REPORT_NUMBERS, "levelcheck_ceiling_share"), key(paths.OUT_48N_REPORT_NUMBERS, "levelcheck_ceiling_m"))}
    ref_shift = pd.read_csv(paths.OUT_48M_SHIFTS, index_col="month", parse_dates=True)
    rows, years = [], []
    for g, wells in groups.items():
        for w in wells:
            periods = {"1989-96": (obs[obs["code"].eq(pw.at[w, "code"])], float(pw.at[w, "datum_offset_m"]), obs["month"].max())}
            o59 = s39b.well_obs(clean, wc[w], w)
            if (~o59["censored_at_pipe_base"].astype(bool)).sum() >= config.HC0509_MIN_MONTHS:
                periods["2005-09"] = (o59, 0.0, s39b.T1)
            for early in (False, True):
                label = "paper" if early == (w in config.FOREST_LEVEL_FITTED_EARLY) else "other"
                sh = shift(w, fit(w, zero, 0.0, early)[2])
                if not early and w in ref_shift and (sh - ref_shift[w]).abs().max() > MATCH_TOL:
                    raise SystemExit(f"48v: {w}'s shift does not repeat Script 48m's")
                for form, (k, top) in share.items():
                    s_ = sh.clip(upper=top)
                    f = fit(w, s_, k, early)
                    r = H.run(steady(f), cl.index, cl, s_, f, k)
                    for p, (ob, off, last) in periods.items():
                        e = s39c.read_errors(ob, off, r.loc[:last])
                        q = ob[~ob["censored_at_pipe_base"].astype(bool)].set_index("month")["depth_m_bg"].reindex(e.index)
                        row = dict(well=w, group=g, fit="2010-17" if early else "2018-26", use=label, period=p, form=form, share=k, n=len(e), mean_error_m=float(e.mean()),
                                   nse=float(1 - (e ** 2).sum() / ((q - q.mean()) ** 2).sum()), beta_3=f[2], level_m_bg=float(-f[3]))
                        y = e.groupby(e.index.year).mean()
                        years += [dict(well=w, group=g, fit=label, period=p, form=form, year=int(a), n=int((e.index.year == a).sum()), mean_error_m=float(b)) for a, b in y.items()]
                        if p == "1989-96":
                            a, b = (float(e[(e.index.year >= t[0]) & (e.index.year <= t[1])].mean()) for t in (config.FOREST_LEVEL_START_YEARS, config.FOREST_LEVEL_DRY_YEARS))
                            row.update(first_years_m=a, dry_years_m=b, build_up_m=b - a)
                        rows.append(row)
    T, Y = pd.DataFrame(rows), pd.DataFrame(years)
    fw = pd.read_csv(paths.OUT_39_FIT_WINDOWS)
    fw = fw[fw["scope"].eq("well") & fw["model"].eq("B")].assign(w=lambda d: d["well"].map(nw)).set_index(["w", "fit_window"])["bias_m"]
    for r in T[T["form"].eq("still") & T["period"].eq("1989-96")].itertuples():
        want = fw[r.well, "pre2018" if r.fit == "2010-17" else "comparison"]
        if abs(r.mean_error_m - want) > MATCH_TOL:
            raise SystemExit(f"48v: {r.well} on {r.fit}: {r.mean_error_m:+.4f} m, Script 39 {want:+.4f} m")

    phase(3, "The marks")
    B = T[T["use"].eq("paper") & T["period"].eq("1989-96")].pivot(index="well", columns="form", values="build_up_m")[list(FORMS)]
    print(B.loc[under + beside + groups["open"]].round(3).to_string())
    moving = ["dome", "ceiling"]
    one = {f: all(B.at[w, f] <= config.FOREST_LEVEL_CUT * B.at[w, "still"] for w in under) for f in moving}
    two = {f: all(B.at[w, f] > B.loc[groups["open"], f].max() for w in under) for f in moving}
    m1, m2 = all(one.values()), all(two.values())
    result("mark 1, at least halved at both", f"{one}: {'met' if m1 else 'not met'}")
    result("mark 2, more left than at any open well", f"{two}: {'met' if m2 else 'not met'}")

    T.to_csv(out / paths.OUT_48V_PER_WELL.name, index=False, float_format="%.5g")
    Y.to_csv(out / paths.OUT_48V_YEARS.name, index=False, float_format="%.5g")
    plot(Y, groups, out / paths.OUT_48V_FIG.name)
    rn = ReportNumbers()
    rn.add("forestlevel_mark_1_met", int(m1), unit="", note="SQ-41 mark 1: the build-up at least halved at NW11 and WMC3, in both moving forms (1 = met)")
    rn.add("forestlevel_mark_2_met", int(m2), unit="", note="SQ-41 mark 2: more left at NW11 and WMC3 than at every open well, in both moving forms (1 = met)")
    for r in T[T["use"].eq("paper")].itertuples():
        p = r.period.replace("-", "")[2:]
        for c, u in (("mean_error_m", "m"), ("nse", ""), ("build_up_m", "m")):
            v = getattr(r, c)
            if np.isfinite(v):
                rn.add(f"forestlevel_{r.well}_{p}_{r.form}_{c}", float(v), unit=u, note=f"{r.well.upper()}, {r.period}, fitted on {r.fit}, {FORMS[r.form]}: {c}")
    for f in FORMS:
        rn.add(f"forestlevel_open_build_up_{f}_median_m", float(B.loc[groups["open"], f].median()), unit="m", note=f"1989-96 build-up, {FORMS[f]}: median of the open wells")
        rn.add(f"forestlevel_open_build_up_{f}_max_m", float(B.loc[groups["open"], f].max()), unit="m", note=f"1989-96 build-up, {FORMS[f]}: largest of the open wells")
    rn.save(out / paths.OUT_48V_REPORT_NUMBERS.name)
    saved(f"{out.name}: 2 tables, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
