"""
48i_pastas_past_climates.py - The 2005-09 and 1951-53 hindcasts with Pastas's own coefficients (SQ-22).

QUESTION
  Martin, 2026-12-30: "the obvious thing that we haven't done is test the predictions with pastas". Script 48b had done
  so for the 2018 split, 1989-96 and the projections; this step adds the two periods it left out ("Yes, please add
  them"). If Pastas misses 2005-09 on the same side and by a like amount, the miss belongs to this form of model (one
  store draining to a level held still), not to the way Paper M fits it. The rule was registered before the first run
  (notes/reference/QUESTION_REGISTER.md, SQ-22).

METHOD
  Pastas is Script 48b's: fitted on the comparison window (03_16 fit_start..fit_end) with the AR(1) noise model,
  simulated without it from the climate record's first month (December 1930), read at each month's end; a well is
  identified by Script 48's rule. Nothing is fitted to either past period.
    2005-09   Script 39b's readings (well_obs: its own window, filled months out, dry months at their dry bound) and
              Script 39's scorer (three_form_scores), at the wells 39b_01 scores. Headline: open ground.
    1951-53   Script 44's monthly levels (44_03) and pairings (44_04), its mid-month level (the mean of the two month
              ends) and its scorer (compare_offset_censored: mean offset removed, the run capped at the surface).
              Headline: the pairings of Script 44's open set (OPEN_SET_NAME plus OPEN_SET_RANWELL_KEEP); WMC4 is left
              out, NW13 standing for the place.
  The other models' scores are read from 39b_01 and 44_04, never computed again here.
  Verdicts (SQ-22): 2005-09, "belongs to the form" if Pastas's median open-ground bias is below the lowest modern span
  (ccw_modern_window_bias_min_m), "belongs to the fitting" if inside the modern range; 1951-53, "followed" if its median
  NSE is above both fixed floors' over all the open pairings and over the headline ones. Each is read again on the wells
  Pastas identifies; a change of verdict there is "not resolved". A median more than PASTAS_ROBUST_TOL from the
  balance-level model's is material.

OUTPUTS (outputs/48i_pastas_past_climates/)
  48i_01_2005_09_per_well.csv    per scored well: Pastas's NSE and bias beside the three SSM forms'
  48i_02_ranwell_per_pairing.csv per site and well: Pastas's offset-removed NSE and r beside the three forms'
  48i_report_numbers.csv         the pastaspast_* keys
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (changelog 2026-12-30a; SQ-22; Martin 2026-12-30): first issue.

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
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import compare_offset_censored      # noqa: E402
from utils.pastas_utils import spread_daily                   # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402
from utils.console_utils import banner, phase, done, step, info, warn, saved, result  # noqa: E402

SCRIPT_ID = "48i"
TOL = config.PASTAS_ROBUST_TOL
SLUG = {"B": "B", "A_3.7": "A37", "A_MHW": "AMHW"}


def load_script(fname: str, alias: str):
    """Import a numbered pipeline script read-only (its functions, never its main), as Script 48b does."""
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def past_2005_09(s48b, s39, s39b, models: dict, ident: dict, months: pd.DatetimeIndex) -> pd.DataFrame:
    tab = pd.read_csv(paths.OUT_39B_PER_WELL)
    tab = tab[tab["scored"].astype(bool)]
    wide = tab.pivot(index="well", columns="form", values=["nse", "bias_m"])
    grp = tab.drop_duplicates("well").set_index("well")["group"]
    clean = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    cols = {normalize_well_name(c): c for c in clean.columns}
    rows = []
    for w in wide.index:
        k = normalize_well_name(w)
        row = {"well": w, "group": grp[w]}
        row.update({f"{q.replace('_m', '')}_{SLUG[f]}": wide.loc[w, (q, f)] for q in ("nse", "bias_m") for f in SLUG if (q, f) in wide.columns})
        if k in models:
            pred = s48b.simulate_month_end(models[k], months).loc[s39b.T0:s39b.T1]
            sc = s39.three_form_scores(s39b.well_obs(clean, cols[k], k), k, 0.0, {"B": pred, "A_3.7": None, "A_MHW": None})
            r = {x["form"]: x for x in sc}["B"]
            row.update(nse_pastas=float(r["nse"]), bias_pastas=float(r["bias_m"]), identified=bool(ident[k]))
        else:
            row.update(nse_pastas=np.nan, bias_pastas=np.nan, identified=False)
        rows.append(row)
    return pd.DataFrame(rows)


def past_1951_53(s48b, models: dict, ident: dict, months: pd.DatetimeIndex) -> pd.DataFrame:
    met = pd.read_csv(paths.OUT_44_METRICS)
    ser = pd.read_csv(paths.OUT_44_SERIES)
    keep = {normalize_well_name(w) for w in open_set_wells()} | {normalize_well_name(w) for w in config.OPEN_SET_RANWELL_KEEP}
    rows = []
    for m in met.itertuples():
        k = normalize_well_name(m.well)
        s = ser[(ser["site_no"] == m.site_no) & (ser["well"] == m.well)]
        obs = pd.Series(s["obs_level_m_od"].values, index=pd.PeriodIndex(s["month"], freq="M"))
        row = {"site_no": m.site_no, "well": m.well, "headline": bool(m.headline), "open": k in keep and k != "wmc4",
               "nse_B": m.nse_after_offset_modelB, "nse_A37": m.nse_after_offset, "nse_AMHW": m.nse_after_offset_mhw,
               "r_B": m.r_modelB}
        # identity: Model B's own series through this scorer must return 44_04's score
        own = pd.Series(s["model_b_level_m_od"].values, index=obs.index)
        row["check_nse_B"] = compare_offset_censored(obs, own, float(m.ground_m_od))["nse_after_offset"]
        if k in models:
            h = s48b.simulate_month_end(models[k], months)
            mid = (h + h.shift(1)) / 2          # relative to the ground; its level is removed by the scorer
            mid.index = mid.index.to_period("M")
            c = compare_offset_censored(obs, mid + float(m.ground_m_od), float(m.ground_m_od))
            row.update(nse_pastas=float(c["nse_after_offset"]), r_pastas=float(c["r"]), identified=bool(ident[k]))
        else:
            row.update(nse_pastas=np.nan, r_pastas=np.nan, identified=False)
        rows.append(row)
    return pd.DataFrame(rows)


def summarise(rr, a: pd.DataFrame, b: pd.DataFrame, lo: float, hi: float) -> None:
    def form_verdict(d):
        x = d["bias_pastas"].median()
        return "belongs to the form" if x < lo else ("belongs to the fitting" if x <= hi else "too high instead")
    op = a[(a["group"] == "open ground") & a["nse_pastas"].notna()]
    for tag, d in (("open", op), ("open_identified", op[op["identified"]])):
        rr.add(f"pastaspast_0509_{tag}_n", len(d), unit="wells", note=f"2005-09, {tag.replace('_', ' ')} wells scored with Pastas")
        for f in ("pastas", "B", "A37", "AMHW"):
            rr.add(f"pastaspast_0509_{tag}_nse_median_{f}", d[f"nse_{f}"].median(), unit="-", note=f"median NSE over 2005-09, run from December 1930, {f}, the same wells")
            rr.add(f"pastaspast_0509_{tag}_bias_m_median_{f}", d[f"bias_{f}"].median(), unit="m", note=f"median bias, model less observed, over 2005-09, {f}, the same wells")
        rr.add(f"pastaspast_0509_{tag}_n_bias_negative", int((d["bias_pastas"] < 0).sum()), unit="wells", note="wells where Pastas runs below the readings on average")
        rr.add(f"pastaspast_0509_{tag}_bias_m_min", d["bias_pastas"].min(), unit="m", note="Pastas's lowest well bias")
        rr.add(f"pastaspast_0509_{tag}_bias_m_max", d["bias_pastas"].max(), unit="m", note="Pastas's highest well bias")
    v, vi = form_verdict(op), form_verdict(op[op["identified"]])
    va = v if v == vi else "not resolved"
    rr.add("pastaspast_0509_verdict", va, unit="text", note=f"SQ-22 (a), against the modern spans' bias range {lo:+.3f}..{hi:+.3f} m")
    d_ = op["bias_pastas"].median() - op["bias_B"].median()
    rr.add("pastaspast_0509_delta_bias_m", d_, unit="m", note="Pastas's median bias less the fitted-level model's")
    rr.add("pastaspast_0509_material", "yes" if abs(d_) > TOL else "no", unit="text", note="is that difference beyond PASTAS_ROBUST_TOL")
    ob = b[b["open"] & b["nse_pastas"].notna()]
    ok = {}
    for tag, d in (("open", ob), ("headline", ob[ob["headline"]]), ("open_identified", ob[ob["identified"]]), ("headline_identified", ob[ob["headline"] & ob["identified"]])):
        rr.add(f"pastaspast_ranwell_{tag}_n", len(d), unit="pairings", note=f"1951-53 pairings, {tag.replace('_', ' ')}")
        for f in ("pastas", "B", "A37", "AMHW"):
            rr.add(f"pastaspast_ranwell_{tag}_nse_median_{f}", d[f"nse_{f}"].median(), unit="-", note=f"median NSE after offset, 1951-53, {f}, the same pairings")
        ok[tag] = bool(d["nse_pastas"].median() > max(d["nse_A37"].median(), d["nse_AMHW"].median()))
    v, vi = ok["open"] and ok["headline"], ok["open_identified"] and ok["headline_identified"]
    vb = ("followed" if v else "not followed") if v == vi else "not resolved"
    rr.add("pastaspast_ranwell_verdict", vb, unit="text", note="SQ-22 (b): median NSE above both fixed floors', all open pairings and the headline ones")
    d_ = ob["nse_pastas"].median() - ob["nse_B"].median()
    rr.add("pastaspast_ranwell_delta_nse", d_, unit="-", note="Pastas's median NSE less the fitted-level model's, open pairings")
    rr.add("pastaspast_ranwell_material", "yes" if abs(d_) > TOL else "no", unit="text", note="is that difference beyond PASTAS_ROBUST_TOL")
    rr.add("pastaspast_ranwell_check_max_abs", float((b["check_nse_B"] - b["nse_B"]).abs().max()), unit="-", note="identity: the fitted-level model's score through this scorer less 44_04's (expected 0)")
    result("2005-09", f"median bias Pastas {op['bias_pastas'].median():+.3f} m, fitted level {op['bias_B'].median():+.3f} m (n {len(op)}); {va}")
    result("1951-53", f"median NSE Pastas {ob['nse_pastas'].median():.3f}, fitted level {ob['nse_B'].median():.3f} (n {len(ob)}); {vb}")


def main() -> int:
    argparse.ArgumentParser(description="The 2005-09 and 1951-53 hindcasts with Pastas's own coefficients").parse_args()
    banner(SCRIPT_ID, "The 2005-09 and 1951-53 hindcasts with Pastas's own coefficients", version=__version__)
    phase(1, "Inputs: Script 48's record; Scripts 39, 39b, 44 and 48b read-only")
    try:
        import pastas as ps
    except ImportError:
        warn("48i skipped: pastas is not importable - install it in the venv (requirements.txt)")
        return 0
    ps.set_log_level("ERROR")
    s48 = load_script("48_pastas_crosscheck.py", "_s48_for_48i")
    s48b = load_script("48b_pastas_robustness.py", "_s48b_for_48i")
    s39 = load_script("39_ccw_hindcast.py", "_s39_for_48i")
    s39b = load_script("39b_hindcast_2005_09.py", "_s39b_for_48i")
    lev, lev_cols, cl, master, mb, _all, _ws = s48.load_inputs()
    c, _miss = s48b.filled_climate(cl)
    P, E = spread_daily(c, c.index[0])
    need = set(pd.read_csv(paths.OUT_39B_PER_WELL).query("scored")["well"].map(normalize_well_name)) \
        | set(pd.read_csv(paths.OUT_44_METRICS)["well"].map(normalize_well_name))
    ms = master[master["_n"].isin(need)]
    info(f"Pastas {ps.__version__}; {len(ms)} wells of the {len(need)} the two periods use are reference wells")

    phase(2, "Pastas on the comparison window")
    fits, models = s48b.cw_fits(ps, s48, lev, lev_cols, ms, mb, P, E)
    ident = dict(zip(fits["well"], fits["identified"].astype(bool)))
    months = pd.date_range(c.index[0], s39b.T1, freq="MS")

    phase(3, "2005-09, by Script 39b's readings and scoring")
    a = past_2005_09(s48b, s39, s39b, models, ident, months)
    phase(4, "1951-53, by Script 44's readings, pairings and scoring")
    b = past_1951_53(s48b, models, ident, months)
    if (b["check_nse_B"] - b["nse_B"]).abs().max() > 1e-6:
        raise SystemExit("48i: the fitted-level model's 1951-53 score is not reproduced; the scorer or the inputs differ from Script 44's")
    step(f"{int(a['nse_pastas'].notna().sum())} of {len(a)} wells and {int(b['nse_pastas'].notna().sum())} of {len(b)} pairings scored")

    phase(5, "Write")
    paths.DIR_48I.mkdir(parents=True, exist_ok=True)
    a.to_csv(paths.OUT_48I_2005_09, index=False, float_format="%.6g"); saved(paths.OUT_48I_2005_09.name)
    b.to_csv(paths.OUT_48I_RANWELL, index=False, float_format="%.6g"); saved(paths.OUT_48I_RANWELL.name)
    rn39 = pd.read_csv(paths.OUT_39_REPORT_NUMBERS).set_index("Parameter")["Value"]
    rr = ReportNumbers()
    summarise(rr, a, b, float(rn39["ccw_modern_window_bias_min_m"]), float(rn39["ccw_modern_window_bias_max_m"]))
    rr.save(paths.OUT_48I_REPORT_NUMBERS); saved(f"{paths.OUT_48I_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
