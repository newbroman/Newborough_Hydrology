"""
48y_spring_level.py - Can a short record predict a well's mean spring level?
============================================================================

A step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2027-01-01, 17:55 and 17:59 UTC. SQ-45 in notes/reference/QUESTION_REGISTER.md
holds the rule, written before the first run. Not for Paper M.

WHY
  The Sand Dune Managers Handbook (config.HB_SOURCE) judges a slack by its mean spring level: March to May, averaged over nine years (MSL9). A manager
  with a new dipwell would wait nine years for it. This step asks whether the fitted-level model gives it from two.

METHOD
  Free runs across config.MODEL_AB_SPLIT_DATE, as Script 50b runs its split: fitted on one side, started from the first reading of the other, and
  driven by the measured weather. Fits: the 24 monthly changes next to the split (the deciding test; a little
  further from it where a month is missing) and everything on that side since config.RECORD_FIT_START.
  Forms: the fitted level, the fixed floor at config.PAPER_M_FLOOR_M, the TLM. A spring is config.MSL_SPRING_MONTHS, every month read and none filled;
  a well needs config.MSL9_MIN_YEARS_IN_WINDOW springs. Its error is the mean modelled less the mean measured spring level over those springs.
  Yardstick: the mean spring level of the fitted months themselves.
  Beside it: one spring at a time; the lowest level of April to November (at least MIN_LOW_MONTHS months read); and the comparison window's fit run over
  the springs of 1989-96 and 2005-09, where at least MIN_OLD_SPRINGS were read.

LIMITS
  The weather is the measured weather: a real forecast adds the weather's own uncertainty. Seven or eight springs, not nine. The level, not the plants.

READS   01_climate.csv, 01_wells_clean.csv, 01_locations.csv, 03_03 (as the 50 suite loads them), 39_01 and the 1989-96 readings through hindcast_utils
OUTPUTS (outputs/48y_spring_level/, paths.DIR_48Y; --out writes elsewhere, for a trial)
  48y_01_per_well.csv, 48y_02_summary.csv, 48y_03_spring_level.png, 48y_report_numbers.csv (spring_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2027-01-01 (changelog 2027-01-01y; SQ-45; Martin, NRG coordinator thread, 17:55 and 17:59 UTC). First issue.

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
from utils.console_utils import banner, done, phase, result, saved   # noqa: E402
from utils.data_utils import normalize_well_name as nw        # noqa: E402
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils.model_utils import build_ssm_frame, drop_filled, simulate_ssm   # noqa: E402
from utils.reclen_common import fit_frame, load_inputs, run_datum   # noqa: E402
from utils.render_utils import apply_house_style, render_figure   # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48y"
SHORT = config.RECLEN_MIN_FIT_MONTHS                          # 24 months, the shortest record any fit here accepts
SPRING, NEED = tuple(config.MSL_SPRING_MONTHS), config.MSL9_MIN_YEARS_IN_WINDOW
LOW, MIN_LOW_MONTHS, MIN_OLD_SPRINGS = tuple(range(4, 12)), 7, 3
HALF_GAP = (config.HB_SD16_MSL - config.HB_SD15b_MSL) / 2     # SQ-45's first mark
SHARE, BETTER = 0.90, 0.20                                    # SQ-45: the share of wells within it; how much smaller than the yardstick's error
FORMS = {"fitted": "the fitted level", "fixed": f"the floor fixed at {config.PAPER_M_FLOOR_M:.1f} m", "tlm": "the TLM"}
DIRS = {"fwd": "fitted before January 2018, run after", "rev": "fitted after, run before"}


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, Path(__file__).parent / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def yearly(s: pd.Series, months: tuple, need: int, how: str) -> pd.Series:
    """One value a year over `months`, for the years with at least `need` of them."""
    g = s[s.index.month.isin(months)].dropna()
    g = g.groupby(g.index.year).agg([how, "size"])
    return g.loc[g["size"] >= need, how]


def coefficients(h: pd.Series, cl: pd.DataFrame, form: str, rows: slice = slice(None)) -> tuple | None:
    """(beta_1, beta_2, beta_3, datum, alpha) as Script 50b's split fits and runs each form, on `rows` of the monthly changes."""
    d = float(config.PAPER_M_FLOOR_M if form == "fixed" else config.DRAINAGE_DATUM)
    f = fit_frame(build_ssm_frame(h, cl, lag=config.HEADLINE_LAG, drainage_datum=d).iloc[rows], form != "fixed", fixed_beta_3=0.0 if form == "tlm" else None)
    if f is None:
        return None
    b = f["beta_1_recharge"], f["beta_2_atmospheric_draw"], f["beta_3_drainage"]
    return (*b, d, float(f["alpha"])) if form == "tlm" else (*b, run_datum(f, form == "fitted", d), 0.0)


def free_run(h0: float, months: pd.DatetimeIndex, cl: pd.DataFrame, c: tuple) -> pd.Series:
    w = cl.reindex(months)
    return pd.Series(simulate_ssm(h0, w["P_m"].values[1:], w["PET"].values[1:], *c[:3], drainage_datum=c[3], alpha=c[4]), index=months[1:])


def compare(sim: pd.Series, obs: pd.Series, need: int) -> dict:
    """The mean spring level and the mean lowest level over the years that were read, modelled against measured."""
    out = {}
    for k, m, n, how in (("spring", SPRING, config.MSL_MIN_MONTHS_PER_SPRING, "mean"), ("low", LOW, MIN_LOW_MONTHS, "min")):
        o, s = yearly(obs, m, n, how), yearly(sim.reindex(obs.index), m, n, how)
        y = o.index.intersection(s.index)
        if len(y) >= need:
            e = s[y] - o[y]
            out.update({f"{k}_n": len(y), f"{k}_obs_m": o[y].mean(), f"{k}_mod_m": s[y].mean(), f"{k}_err_m": e.mean(), f"{k}_one_year_rmse_m": float((e ** 2).mean() ** 0.5)})
    return out


def figure(T: pd.DataFrame, path: Path) -> None:
    apply_house_style()
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 6.2), sharex=True, sharey=True)
    d = T[T["fit"].eq("short") & T["form"].eq("fitted") & T["spring_n"].ge(NEED)]
    v = -np.r_[d["spring_obs_m"], d["spring_mod_m"], d["yard_spring_m"]]
    lim = (min(v.min(), 0) - 0.1, v.max() + 0.1)
    for ax, (k, t) in zip(axs, DIRS.items()):
        q = d[d["direction"].eq(k)]
        ax.fill_between(lim, np.subtract(lim, HALF_GAP), np.add(lim, HALF_GAP), color="#dfe7ee", lw=0, label=f"within {HALF_GAP:.3f} m, half the gap between the slack communities")
        ax.plot(lim, lim, color="0.4", lw=0.9)
        ax.scatter(-q["spring_obs_m"], -q["yard_spring_m"], s=20, facecolor="none", edgecolor="#b07d2b", label="the mean of the 24 months' own springs")
        ax.scatter(-q["spring_obs_m"], -q["spring_mod_m"], s=22, color="#2b6ca3", label="the fitted-level model, fitted on 24 months")
        ax.set(xlim=lim, ylim=lim)
        ax.set_title(f"({'ab'[k == 'rev']}) {t[0].upper()}{t[1:]} ({len(q)} wells)", fontsize=11)
        ax.set_xlabel("Measured mean spring level (m below ground)", fontsize=10)
        ax.tick_params(labelsize=9)
        ax.invert_xaxis(); ax.invert_yaxis(); ax.set_aspect("equal")
    axs[0].set_ylabel("Predicted mean spring level (m below ground)", fontsize=10)
    h, l = axs[0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=1, frameon=False, fontsize=9.5)
    fig.tight_layout(rect=(0, 0.15, 1, 1))
    render_figure(fig, path)


def main(out_dir: str | None = None) -> int:
    banner(SCRIPT_ID, "Can a short record predict a well's mean spring level? (SQ-45)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48Y
    out.mkdir(parents=True, exist_ok=True)
    lev, cols, cl, _ = load_inputs()
    split, end = pd.Timestamp(config.MODEL_AB_SPLIT_DATE), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    wells = [nw(w) for w in open_set_wells()]

    phase(1, f"Across the split at the {len(wells)} open-dune wells")
    rows = []
    for w in wells:
        h = lev[cols[w]].loc[:end].dropna()
        seen = drop_filled(h, cols[w])
        pre, post = h[h.index < split], h[h.index >= split]
        near = {"fwd": slice(-SHORT, None), "rev": slice(0, SHORT)}
        for k, tr, te in (("fwd", pre, post), ("rev", post, pre)):
            for fit, pick in (("short", near[k]), ("long", slice(None))):
                g = build_ssm_frame(tr, cl, lag=config.HEADLINE_LAG).iloc[pick]
                own = seen.loc[g.index[0]:g.index[-1]]
                yard = {"yard_spring_m": yearly(own, SPRING, config.MSL_MIN_MONTHS_PER_SPRING, "mean").mean(), "yard_low_m": yearly(own, LOW, MIN_LOW_MONTHS, "min").mean()}
                for form in FORMS:
                    c = coefficients(tr, cl, form, pick)
                    if c is None:
                        rows.append(dict(well=w, direction=k, fit=fit, form=form, n_fit=len(g)))
                        continue
                    sim = free_run(float(te.iloc[0]), pd.date_range(te.index[0], te.index[-1], freq="MS"), cl, c)
                    rows.append(dict(well=w, direction=k, fit=fit, form=form, n_fit=len(g), **yard, **compare(sim, seen.reindex(te.index[1:]), NEED)))

    phase(2, "The springs of 1989-96 and 2005-09, on the comparison window's fit")
    s39b, s39c = load_sibling("39b_hindcast_2005_09.py", "s39b_for_48y"), load_sibling("39c_hindcast_extremes.py", "s39c_for_48y")
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    obs, _ = load_ccw()
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    pw.index = pw["well"].map(nw)
    full = cl.fillna(cl.groupby(cl.index.month).transform("mean"))        # June 1941, as Scripts 48m and 48x
    for w in wells:
        h = lev[cols[w]].loc[:end].dropna()
        yard = {"yard_spring_m": yearly(drop_filled(h, cols[w]).loc[split:], SPRING, config.MSL_MIN_MONTHS_PER_SPRING, "mean").mean(),
                "yard_low_m": yearly(drop_filled(h, cols[w]).loc[split:], LOW, MIN_LOW_MONTHS, "min").mean()}
        for form in ("fitted", "fixed"):
            c = coefficients(h.loc[split:], cl, form)
            sim = free_run(float(h.mean()), pd.date_range(full.index[0], end, freq="MS"), full, c)     # decades of run-in: the start does not matter
            old = {}
            if w in pw.index:
                old["1989-96"] = s39c.read_errors(obs[obs["code"].eq(pw.at[w, "code"])], float(pw.at[w, "datum_offset_m"]), sim)
            o = s39b.well_obs(clean, wc[w], w)
            if len(o):
                old["2005-09"] = s39c.read_errors(o, 0.0, sim.loc[:s39b.T1])
            for k, e in old.items():
                d = compare(sim, sim.reindex(e.index) - e, MIN_OLD_SPRINGS)
                if d:
                    rows.append(dict(well=w, direction=k, fit="comparison", form=form, n_fit=len(h.loc[split:]), **yard, **d))

    phase(3, "Medians over the wells, and the rule")
    T = pd.DataFrame(rows)
    T.to_csv(out / paths.OUT_48Y_PER_WELL.name, index=False, float_format="%.5g")
    S, rn = [], ReportNumbers()
    for (k, fit, form), q in T.groupby(["direction", "fit", "form"], sort=False):
        r = dict(direction=k, fit=fit, form=form)
        for m in ("spring", "low"):
            z = q.dropna(subset=[f"{m}_err_m", f"yard_{m}_m"])
            if z.empty:
                continue
            e, y = z[f"{m}_err_m"], z[f"yard_{m}_m"] - z[f"{m}_obs_m"]
            r.update({f"{m}_n_wells": len(z), f"{m}_n_years_median": z[f"{m}_n"].median(), f"{m}_abs_err_median_m": e.abs().median(), f"{m}_abs_err_p90_m": e.abs().quantile(0.9),
                      f"{m}_bias_median_m": e.median(), f"{m}_n_within_half_gap": int((e.abs() <= HALF_GAP).sum()), f"{m}_one_year_rmse_median_m": z[f"{m}_one_year_rmse_m"].median(),
                      f"{m}_yard_abs_err_median_m": y.abs().median(), f"{m}_yard_n_within_half_gap": int((y.abs() <= HALF_GAP).sum()), f"{m}_n_nearer_than_yard": int((e.abs() < y.abs()).sum())})
        S.append(r)
        for a, v in r.items():
            if a not in ("direction", "fit", "form"):
                rn.add(f"spring_{k.replace('-', '_')}_{fit}_{form}_{a}", float(v), unit="m" if a.endswith("_m") else "", note=f"{DIRS.get(k, k)}; {fit} fit; {FORMS[form]}: {a}" + (" (low: the lowest level of April to November)" if a.startswith("low") else ""))
    S = pd.DataFrame(S)
    S.to_csv(out / paths.OUT_48Y_SUMMARY.name, index=False, float_format="%.5g")
    print(S.round(3).set_index(["direction", "fit", "form"]).T.to_string())
    passed = {}
    for k in DIRS:
        r = S[S["direction"].eq(k) & S["fit"].eq("short") & S["form"].eq("fitted")].iloc[0]
        passed[k] = (r["spring_n_within_half_gap"] >= SHARE * r["spring_n_wells"], r["spring_abs_err_median_m"] <= (1 - BETTER) * r["spring_yard_abs_err_median_m"])
        for i, n in enumerate(("within", "better"), 1):
            rn.add(f"spring_sq45_{k}_mark{i}_{n}", str(bool(passed[k][i - 1])), unit="text", note=f"SQ-45, mark {i}, {DIRS[k]}")
    n_ok = sum(all(v) for v in passed.values())
    verdict = ("not predictable", "partly predictable", "predictable")[n_ok]
    rn.add("spring_sq45_verdict", verdict, unit="text", note="SQ-45: the mean spring level from 24 months of readings, both marks in both directions")
    rn.add("spring_half_gap_m", HALF_GAP, unit="m", note="half the gap between the handbook's mean spring levels of SD15b and SD16")
    rn.save(out / paths.OUT_48Y_REPORT_NUMBERS.name)
    figure(T, out / paths.OUT_48Y_FIG.name)
    result("SQ-45", f"{verdict} {passed}")
    saved(f"{out.name}: 2 tables, 1 figure, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
