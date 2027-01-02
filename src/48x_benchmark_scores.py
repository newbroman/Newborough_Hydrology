"""
48x_benchmark_scores.py - The drainage models scored against a levelled TLM and against the usual level
=======================================================================================================

A step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2027-01-01: 14:02 UTC, would a better score be "comparing the errors of both
models to the TLM, but the TLM set so that it's constant is level across from 1930 through to February 2026"; 14:06 UTC, agreed, the NSE staying the
main score. SQ-43 in notes/reference/QUESTION_REGISTER.md: a description beside the NSE, no mark.

METHOD
  Score = 1 - (mean square error of the model) / (mean square error of the yardstick) on the same readings: 1 perfect, 0 no better, below 0 worse.
  The NSE is the same score with the test period's own mean as the yardstick. Two others are used here, neither of which sees the test period:
    levelled TLM  the TLM with its fitted rain and evaporation coefficients, and its constant set so that the run ends where it begins over the whole
                  climate record; its height is set by the readings of the comparison window
    usual level   the well's mean level for the calendar month over the comparison window
  Both drainage models are fitted on the comparison window and run from December 1930 at their steady levels. Tests: 1989-96 and 2005-09 on the
  open-dune wells Scripts 39 and 39b score, and January 2010 to December 2017 on all 43. Dry months and months Script 01 filled are not scored.
  The fixed floor's coefficients are Script 48's and the TLM's are Script 08's, read from their outputs; the fitted level is fitted here with its level
  in metres, and the step stops unless beta_3 repeats Script 48's.

LIMITS
  A levelled TLM still adds up every wet and dry spell and never loses the excess, so it wanders and is easily beaten: a score near 1 against it is
  weak praise. The usual level is the harder yardstick. 1989-96 has five wells.

READS   Scripts 01, 03 and 08 through 48e; Script 48's per-well fits; 39_01; the 1989-96 readings through hindcast_utils
OUTPUTS (outputs/48x_benchmark_scores/, paths.DIR_48X; --out writes elsewhere, for a trial)
  48x_01_per_well.csv, 48x_02_summary.csv, 48x_report_numbers.csv (benchmark_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2027-01-01 (changelog 2027-01-01f; SQ-43; Martin, NRG coordinator thread, 14:02 and 14:06 UTC). First issue.

import argparse
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config, paths                               # noqa: E402
from utils import model_utils as mu                           # noqa: E402
from utils.console_utils import banner, done, phase, result, saved   # noqa: E402
from utils.data_utils import normalize_well_name as nw        # noqa: E402
from utils.hindcast_utils import load_ccw                     # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48x"
MATCH_TOL = 1e-4                                              # per month, on beta_3


def load_sibling(fname: str, alias: str):
    spec = importlib.util.spec_from_file_location(alias, Path(__file__).parent / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def main(out_dir: str | None = None) -> int:
    banner(SCRIPT_ID, "The drainage models against a levelled TLM and the usual level (SQ-43)", __version__)
    out = Path(out_dir) if out_dir else paths.DIR_48X
    out.mkdir(parents=True, exist_ok=True)

    phase(1, "Fits and runs at the 43 open-dune wells")
    H, s48 = load_sibling("48h_moving_level.py", "s48h_for_48x"), load_sibling("48e_balance_level.py", "s48e_for_48x")
    s39b, s39c = load_sibling("39b_hindcast_2005_09.py", "s39b_for_48x"), load_sibling("39c_hindcast_extremes.py", "s39c_for_48x")
    lev, cols, cl, _ = s48.load_inputs()
    cl = cl.asfreq("MS")
    cl = cl.fillna(cl.groupby(cl.index.month).transform("mean"))          # June 1941, as Script 48m
    cols = {nw(k): v for k, v in cols.items()}
    P, E, zero = cl["P_m"], cl["PET"], pd.Series(0.0, index=cl.index)
    cw0, cw1 = pd.Timestamp(config.COMPARISON_WINDOW_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE)
    rec0, split = pd.Timestamp(config.RECORD_FIT_START), pd.Timestamp(config.MODEL_AB_SPLIT_DATE)
    floor = -float(config.DRAINAGE_DATUM)
    ref = pd.read_csv(paths.OUT_48_PER_WELL)
    ref = ref[ref["basis"].eq("comparison_window")]
    ref = ref.set_index(ref["well"].map(nw))
    tlm = pd.read_csv(paths.OUT_08_PERWELL_NSE)
    tlm.index = tlm["Well"].map(nw)
    obs, _ = load_ccw()
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    wc = {nw(c): c for c in clean.columns}
    pw = pd.read_csv(paths.OUT_39_PER_WELL)
    pw.index = pw["well"].map(nw)
    rows = []
    for w in (nw(x) for x in open_set_wells()):
        h = lev[cols[w]].dropna()
        f = H.fit_window(h, cl, mu.dry_bounds(cols[w]), zero, 0.0, cw0, cw1, None)
        mid = h.asfreq("MS")
        r48 = ref.loc[w]
        if abs(f[2] - float(r48["ssmB_beta_3_drainage"])) > MATCH_TOL:
            raise SystemExit(f"48x: {w}'s beta_3 {f[2]:.5f} does not repeat Script 48's {float(r48['ssmB_beta_3_drainage']):.5f}")
        a = [float(r48[f"ssmA_{c}"]) for c in ("beta_1_recharge", "beta_2_atmospheric_draw", "beta_3_drainage")]
        if w in tlm.index:
            t = [float(tlm.at[w, f"TLM_{c}"]) for c in ("beta_1_recharge", "beta_2_atmospheric_draw")]
        else:                                                             # CEH28: Script 08 does not benchmark it; as Script 48 fits its TLM
            g = mu.fit_ssm(h.loc[cw0:cw1], cl, intercept=True, fixed_beta_3=0.0, start=None)
            t = [float(g["beta_1_recharge"]), float(g["beta_2_atmospheric_draw"])]
        steady = lambda b, z: (b[0] * P.mean() - b[1] * E.mean()) / b[2] + z
        runs = {"fitted": H.run(steady(f, f[3]), cl.index, cl, zero, f, 0.0)}
        fa = (*a, floor)
        runs["fixed"] = H.run(steady(fa, floor), cl.index, cl, zero, fa, 0.0)
        h = mu.drop_filled(h, cols[w])
        on = h.loc[cw0:cw1]
        lvl = (t[0] * (P - P.mean()) - t[1] * (E - E.mean())).cumsum()
        bench = {"tlm": lvl + on.mean() - lvl.reindex(on.index).mean(),
                 "usual": pd.Series(cl.index.month, index=cl.index).map(on.groupby(on.index.month).mean())}
        drop = mu.dry_bounds(cols[w])
        tests = {"2010-17": h.loc[rec0:split - pd.Timedelta(days=1)]}
        if drop is not None and len(drop):
            tests["2010-17"] = tests["2010-17"][~tests["2010-17"].index.isin(pd.DatetimeIndex(drop.index if hasattr(drop, "index") else drop))]
        if w in pw.index:
            e = s39c.read_errors(obs[obs["code"].eq(pw.at[w, "code"])], float(pw.at[w, "datum_offset_m"]), runs["fitted"])
            tests["1989-96"] = runs["fitted"].reindex(e.index) - e
        o = s39b.well_obs(clean, wc[w], w)
        if (~o["censored_at_pipe_base"].astype(bool)).sum() >= config.HC0509_MIN_MONTHS:
            e = s39c.read_errors(o, 0.0, runs["fitted"].loc[:s39b.T1])
            tests["2005-09"] = runs["fitted"].reindex(e.index) - e
        for k, q in tests.items():
            ms = lambda r: float(((r.reindex(q.index) - q) ** 2).mean())
            d = dict(test=k, well=w, n=len(q), rmse_tlm_m=ms(bench["tlm"]) ** 0.5, rmse_usual_m=ms(bench["usual"]) ** 0.5)
            for n, r in runs.items():
                d.update({f"rmse_{n}_m": ms(r) ** 0.5, f"nse_{n}": 1 - ms(r) / float(((q - q.mean()) ** 2).mean()),
                          f"vs_tlm_{n}": 1 - ms(r) / ms(bench["tlm"]), f"vs_usual_{n}": 1 - ms(r) / ms(bench["usual"])})
            rows.append(d)

    phase(2, "Medians over the wells")
    T = pd.DataFrame(rows).sort_values(["test", "well"])
    S = T.drop(columns="well").groupby("test").median()
    S.insert(0, "wells", T.groupby("test").size())
    for n in ("fitted", "fixed"):
        for b in ("tlm", "usual"):
            S[f"n_{n}_nearer_than_{b}"] = T[f"vs_{b}_{n}"].gt(0).groupby(T["test"]).sum()
    S = S.reset_index()
    print(S.round(3).T.to_string())
    T.to_csv(out / paths.OUT_48X_PER_WELL.name, index=False, float_format="%.5g")
    S.to_csv(out / paths.OUT_48X_SUMMARY.name, index=False, float_format="%.5g")
    rn = ReportNumbers()
    for r in S.to_dict("records"):
        p = r["test"].replace("-", "")[2:]
        for k, v in r.items():
            if k != "test":
                rn.add(f"benchmark_{p}_{k}", float(v), unit="m" if k.endswith("_m") else "", note=f"{r['test']}: {k}, " + ("count of wells" if k == "wells" or k.startswith("n_") else "median over the open-dune wells"))
    rn.save(out / paths.OUT_48X_REPORT_NUMBERS.name)
    result("drainage models nearer than the levelled TLM", "; ".join(f"{r.test}: fitted {r.n_fitted_nearer_than_tlm}, fixed {r.n_fixed_nearer_than_tlm} of {r.wells}" for r in S.itertuples()))
    saved(f"{out.name}: 2 tables, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
