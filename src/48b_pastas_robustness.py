"""
48b_pastas_robustness.py - Paper M's three out-of-sample tests with Pastas's own coefficients (a robustness check).

A pipeline step of its own (D-387; Martin 2026-12-27: "If a script needs a new number, we should not just bury it
inside an existing script"). It was experiment E20 of Script 50e (1.4.0, utils/pastas_robustness.py 1.0.0, changelog
2026-12-27k); the code moved here whole and the module was removed. It runs after Scripts 39, 48 and 50b, whose
outputs and functions it reads, at the end of Phase 19 (tier X, opt-in, as 50b is).

QUESTION
  Martin, 2026-12-27: does using Pastas's coefficients instead of the fitted-floor model's change the paper's
  out-of-sample results? The exploratory run (scratch/pastas_rerun/, PLAN.md written before any run, REPORT.md) found
  that it changes no ordering or sign; Martin then decided (NRG coordinator chat, 2026-12-27) that the re-run becomes
  a pipeline step, which Paper M and the technical report report as a robustness check. Every number it reports is a
  field in 48b_report_numbers.csv (pastasrob_*).

METHOD (Script 48's Pastas set-up; rule fixed in PLAN.md, config.PASTAS_ROBUST_TOL)
  Pastas = Script 48's fit_pastas with the AR(1) noise model: ps.Model(head), RechargeModel(P, E, rfunc =
  config.PASTAS_RESPONSE, recharge = Linear()), a constant, ArNoiseModel. Heads from Script 48's load_inputs()
  (01_wells_all, dry_inferred months blanked; a month Script 01 filled is read as a level, D-387), stamped at month
  end; the monthly P and Thornthwaite PET spread evenly over each month's days (pastas_utils.spread_daily), the one
  missing climate month (1941-06) filled with its calendar-month mean so the stress runs unbroken from December
  1930. Parameters become the SSM's coefficients as Script 48 converts them. Fitted AFRESH on each window, never the
  full-record coefficients; scored on the deterministic simulation (no noise-model correction), read at each month's
  last day. Identification: Script 48's rule on each window's fit (response time <= PASTAS_IDENT_EFOLD_WINDOW_FRAC x
  heads fitted and SE(a)/a <= PASTAS_IDENT_MAX_REL_SE).
    Test 1  the 2018 split both ways (Script 48's reference wells, record from RECORD_FIT_START, split at
            MODEL_AB_SPLIT_DATE); NSE over the months Script 48's _free_run_nse scores (the test side's read months
            less its first reading, and never a month Script 01 filled - D-387 - at least MODEL_AB_MIN_TEST_MONTHS).
            Fitted floor: 48_04 nse_*_B (and the run from 1930, nse1930_*_B, the like-for-like comparator for a
            stateless model); fixed floor nse_*_A.
    Test 2  the 1989-96 hindcast: Pastas fitted on the comparison window (03_16 fit_start..fit_end), simulated from
            the climate record's first month (December 1930); Script 39's scoring (observed_series, get_metrics),
            Script 39's open ground (_open). Fitted floor 39_01 Model B; fixed floor 39_01 (3.7 m) and 39_10 (A_MHW).
    Test 3  the 2050s / 2080s summer fall: the comparison-window coefficients through Script 50b's method-pass
            arithmetic (_summer_basis, Thornthwaite with the heat index as recorded, forest interception), on the
            pair wells of 50_08 at DRAINAGE_DATUM, over the UKCP18 joint samples; 50th (10th, 90th) percentile of the
            median over wells. Fitted floor: the 03_16 coefficients through the same code (checked against Script
            50b's own values); fixed floor: 50b_report_numbers model_a.
  Every comparison is made twice: on the paper's own well set, and on the common identified set (the paper's set
  less the wells Pastas does not identify on the fitting window), where the verdict is read.
  MATERIALITY: a compared median that moves by more than config.PASTAS_ROBUST_TOL (0.02 in NSE, 0.02 m in level), or
  any ordering or sign the paper claims that reverses, is material. The rule was fixed before any Pastas number was
  seen.

OUTPUTS (outputs/48b_pastas_robustness/; the file names are those it had as E20)
  50_64_pastas_split_per_well.csv       test 1 per well, both directions
  50_65_pastas_hindcast_per_well.csv    test 2 per admitted CCW well
  50_66_pastas_projection.csv           test 3: model x well set x epoch, p10 / p50 / p90 (a fall is negative here)
  50_67_pastas_cw_fits.csv              Pastas on the comparison window, per reference well, beside 03_16's betas
  50_68_pastas_verdicts.csv             every compared median, its delta, and the materiality and ordering verdicts
  48b_report_numbers.csv                the pastasrob_* keys (until 2026-12-27n in 50e_report_numbers.csv)
"""
from __future__ import annotations

__version__ = "1.1.1"  # 2026-12-30 (changelog 2026-12-30b; SQ-27): the fixed floor's depth in every label is read from DRAINAGE_DATUM, to one decimal, so that Script 48l can run this script at 3.0 m. No value moves. Was "1.1.0"  # 2026-12-29 (changelog 2026-12-29b; D-392 (2), (5); Martin 2026-12-29: "I approve"). WHY: Paper M is defined on the open set config.OPEN_SET_NAME (utils/well_sets.open_set_wells(): open dune, first read in 2010 or before; 43 wells). Test 1 gains the open set as a well set (pastasrob_split_*_open43, pastasrob_n_wells_open43) and the common identified set within it (pastasrob_split_{fwd,rev}_{ff,pastas,fixed}_median_common_open43, _n_common_open43, _delta_common_open43); test 3 re-runs the falls over the open-set pair wells (50_66 gains well sets paper_open43 and common_open43; pastasrob_fall_{epoch}_{ff,pastas}_{paper,common}_p{10,50,90}_open43 and their counts). Test 2 is already on open ground (Script 39's). The verdict table, the orderings and every existing key are unchanged: no verdict row is added for the open set. Was "1.0.0"  # Hollingham (2026) - 2026-12-27 (D-387; Martin 2026-12-27: "If a script needs a new number, we should not just bury it inside an existing script"). First issue as its own step: utils/pastas_robustness.py 1.0.0 (Script 50e 1.4.0's E20) moved here whole, with main() and its own 48b_report_numbers.csv; keys and output file names unchanged. Test 1 no longer scores a month Script 01 filled (D-387), as Script 48 1.46.0's _free_run_nse does not. Was, as the module, "1.0.0"  # 2026-12-27. First issue, Script 50e 1.4.0's E20 (changelog 2026-12-27k; Martin, NRG coordinator chat: "the Pastas re-run becomes a pipeline step"). Ports scratch/pastas_rerun/{common,test1_split,test2_hindcast,test3_projection,summarise}.py and reproduces its numbers; the fixed-floor comparators are read from the committed outputs, not typed.

import argparse
import importlib.util
import sys
import warnings
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
if str(REPO / "src") not in sys.path:
    sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.paths import (                                     # noqa: E402
    DIR_48B, OUT_48B_REPORT_NUMBERS, OUT_50_PASTAS_SPLIT, OUT_50_PASTAS_HINDCAST, OUT_50_PASTAS_PROJECTION, OUT_50_PASTAS_CW_FITS,
    OUT_50_PASTAS_VERDICTS, OUT_48_MODEL_AB, OUT_39_PER_WELL, OUT_39_THREE_FORMS, OUT_50_PROJ_DATUM,
    OUT_50B_REPORT_NUMBERS, INT_CLIMATE, INT_LOCATIONS, UKCP18_SAMPLE_FACTORS,
)
from utils.pastas_utils import spread_daily                   # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import load_ccw, observed_series, compare_offset_censored  # noqa: E402
from utils.model_utils import get_metrics, drop_filled        # noqa: E402  (drop_filled: D-387)
from utils.well_sets import well_sets                         # noqa: E402
from utils.well_sets import open_set_wells                     # noqa: E402  (1.1.0, D-392)
from utils.config import OPEN_SET_NAME                        # noqa: E402  (1.1.0, D-392)
from utils.console_utils import banner, phase, done, step, info, warn, saved, result, track  # noqa: E402
from utils.report_numbers_utils import ReportNumbers  # noqa: E402

TOL = config.PASTAS_ROBUST_TOL
METHOD = "thornthwaite_I_baseline"          # Paper M Section 3.7's PET method (Script 50b's method pass)
DIRS = ("fwd", "rev")
SETS = ("open_dune", "forest", "coastal_forest", "main_forest")


# ── plumbing ─────────────────────────────────────────────────────────────────
def load_script(fname: str, alias: str):
    """Import a numbered pipeline script read-only (its functions, never its main)."""
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def filled_climate(cl: pd.DataFrame):
    """The monthly climate with its gap months filled by the calendar-month mean (Pastas needs equidistant
    stresses); returns the frame and the months filled."""
    c = cl[["P_m", "PET"]].apply(pd.to_numeric, errors="coerce")
    full = pd.date_range(c.index.min(), c.index.max(), freq="MS")
    c = c.reindex(full)
    miss = c.index[c.isna().any(axis=1)]
    clim = c.groupby(c.index.month).mean()
    for t in miss:
        c.loc[t] = clim.loc[t.month].values
    return c, list(miss)


def month_end(idx) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(idx) + pd.offsets.MonthEnd(0)


def fit_pastas_model(ps, s48, head: pd.Series, P: pd.Series, E: pd.Series, name: str, tmin=None, tmax=None):
    """Script 48's fit_pastas with the AR(1) noise model, returning the solved Model as well as the parameters in
    per-month units and Script 48's identification flag. Script 48's two named warning filters (D-155), no more."""
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*Covariance of the parameters.*")
        warnings.filterwarnings("ignore", message=".*divide by zero.*", category=RuntimeWarning)
        ml = ps.Model(head, name=name)
        ps.RechargeModel(ml, P, E, rfunc=s48._rfunc(ps), name="rch", recharge=ps.rch.Linear())
        ps.ArNoiseModel(model=ml)
        ml.solve(tmin=tmin, tmax=tmax, report=False)
    p = ml.parameters
    opt, se = p["optimal"], p["stderr"]
    dpm = config.DAYS_PER_MONTH
    gain = float(opt["rch_A"]) / dpm
    efold = float(opt["rch_a"]) / dpm
    f = float(opt["rch_f"])
    b3 = 1.0 - np.exp(-1.0 / efold) if efold > 0 else np.nan
    b1 = gain * b3
    n_obs = int(ml.observations().shape[0])
    efold_se = float(se["rch_a"]) / dpm
    rel_se = efold_se / efold if efold > 0 else np.inf
    ident = bool(efold <= config.PASTAS_IDENT_EFOLD_WINDOW_FRAC * n_obs and rel_se <= config.PASTAS_IDENT_MAX_REL_SE)
    return ml, dict(gain=gain, efold_months=efold, efold_months_se=efold_se, f_evap=f,
                    base_level_m=float(opt["constant_d"]), beta_1=b1, beta_2=-f * b1, beta_3=b3,
                    n_obs=n_obs, R2=float(ml.stats.rsq()), identified=ident)


def simulate_month_end(ml, months_start: pd.DatetimeIndex) -> pd.Series:
    """The deterministic simulation read on the last day of each month, returned on month-start stamps (the level at
    the end of month t, the SSM convention)."""
    me = month_end(months_start)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message=".*divide by zero.*", category=RuntimeWarning)
        sim = ml.simulate(tmin=me.min() - pd.Timedelta(days=31), tmax=me.max())
    return pd.Series(sim.reindex(me).values, index=pd.DatetimeIndex(months_start))


def nse(o, m) -> float:
    o = np.asarray(o, float); m = np.asarray(m, float)
    ok = np.isfinite(o) & np.isfinite(m)
    o, m = o[ok], m[ok]
    den = float(((o - o.mean()) ** 2).sum())
    return 1.0 - float(((o - m) ** 2).sum()) / den if den > 0 else np.nan


def _bool(s: pd.Series) -> pd.Series:
    return s.fillna(False).astype(bool)


def material(delta: float) -> str:
    return "material" if abs(delta) > TOL else "not material"


# ── test 1: the 2018 split ───────────────────────────────────────────────────
def test1(ps, s48, lev, lev_cols, master, P, E) -> pd.DataFrame:
    split = pd.Timestamp(config.MODEL_AB_SPLIT_DATE)
    rows = []
    for _, r in track(list(master.iterrows()), label="test 1 wells"):
        col = lev_cols.get(r["_n"])
        if col is None:
            continue
        h = lev[col].dropna()
        h = h[h.index >= pd.Timestamp(config.RECORD_FIT_START)]
        row = {"well": r["_n"], "Cluster": int(r["Cluster"])}
        for d_, tr, te in (("fwd", h[h.index < split], h[h.index >= split]),
                           ("rev", h[h.index >= split], h[h.index < split])):
            row[f"n_train_{d_}"] = len(tr)
            obs = drop_filled(te.dropna().iloc[1:], col)      # the months _free_run_nse scores (D-387: no filled month)
            if len(tr) < 12 or len(obs) < config.MODEL_AB_MIN_TEST_MONTHS:
                row[f"pastas_nse_{d_}"] = np.nan
                continue
            head = tr.copy()
            head.index = month_end(head.index)
            try:
                ml, o = fit_pastas_model(ps, s48, head, P, E, f"{r['_n']}_{d_}")
            except Exception as exc:                              # noqa: BLE001 - reported, the well left blank
                warn(f"{r['_n']} {d_}: Pastas fit failed ({exc})")
                row[f"pastas_nse_{d_}"] = np.nan
                continue
            sim = simulate_month_end(ml, obs.index)
            row[f"pastas_nse_{d_}"] = nse(obs.values, sim.values)
            row[f"pastas_bias_{d_}_m"] = float(np.nanmean(sim.values - obs.values))
            row[f"n_test_{d_}"] = int(np.isfinite(sim.values).sum())
            for k in ("identified", "efold_months", "efold_months_se", "gain", "f_evap", "base_level_m",
                      "beta_1", "beta_2", "beta_3", "n_obs", "R2"):
                row[f"pastas_{k}_{d_}"] = o[k]
        rows.append(row)
    df = pd.DataFrame(rows)
    ab = pd.read_csv(OUT_48_MODEL_AB)
    keep = ["well", "nse_fwd_B", "nse_rev_B", "nse1930_fwd_B", "nse1930_rev_B", "nse_fwd_A", "nse_rev_A",
            "n_test_fwd", "n_test_rev"]
    return df.merge(ab[keep].rename(columns={"n_test_fwd": "ff_n_test_fwd", "n_test_rev": "ff_n_test_rev"}),
                    on="well", how="left")


# ── test 2: the 1989-96 hindcast ─────────────────────────────────────────────
def cw_fits(ps, s48, lev, lev_cols, master, mb, P, E):
    rows, models = [], {}
    for _, w in track(list(master.sort_values("Name_Original").iterrows()), label="comparison-window fits"):
        n = w["_n"]
        if n not in lev_cols or n not in mb.index:
            continue
        head = lev[lev_cols[n]].dropna().copy()
        head.index = month_end(head.index)
        tmin = pd.Timestamp(str(mb.loc[n, "fit_start"])) + pd.offsets.MonthEnd(0)
        tmax = pd.Timestamp(str(mb.loc[n, "fit_end"])) + pd.offsets.MonthEnd(0)
        try:
            ml, o = fit_pastas_model(ps, s48, head, P, E, f"{n}_cw", tmin, tmax)
        except Exception as exc:                                  # noqa: BLE001 - reported, the well left out
            warn(f"{n} comparison window: Pastas fit failed ({exc})")
            continue
        models[n] = ml
        rows.append({"well": n, "Cluster": int(w["Cluster"]), "fit_start": mb.loc[n, "fit_start"],
                     "fit_end": mb.loc[n, "fit_end"], **o,
                     "ff_beta_1": float(mb.loc[n, "beta_1_B"]), "ff_beta_2": float(mb.loc[n, "beta_2_B"]),
                     "ff_beta_3": float(mb.loc[n, "beta_3_B"])})
    return pd.DataFrame(rows), models


def test2(s39, fits: pd.DataFrame, models: dict, first_climate_month: pd.Timestamp) -> pd.DataFrame:
    obs, _cmap = load_ccw()
    first_month, last_month = obs["month"].min(), obs["month"].max()
    pw39 = pd.read_csv(OUT_39_PER_WELL)
    pw39["open"] = s39._open(pw39)
    pw39["edge"] = s39._edge(pw39)
    months = pd.date_range(first_climate_month, last_month, freq="MS")   # the run starts with the climate record
    fi = fits.set_index("well")
    rows = []
    for r in pw39.itertuples():
        n = normalize_well_name(r.well)
        o, _nc = observed_series(obs, r.code, r.datum_offset_m)
        row = {"well": r.well, "code": r.code, "in_forest": r.in_forest, "open": bool(r.open), "edge": bool(r.edge),
               "ff_nse": r.nse_model_b, "ff_bias_m": r.bias_m_model_b, "ffA37_nse": r.nse, "ffA37_bias_m": r.bias_m,
               "ff_nse_bias_removed": r.nse_bias_removed_model_b}
        ml = models.get(n)
        if ml is not None:
            pred = simulate_month_end(ml, months).loc[first_month:last_month]
            common = o.index.intersection(pred.index)
            nse_, rmse_, bias_ = get_metrics(o.loc[common], pred.loc[common])
            sh = compare_offset_censored(o.loc[common], pred.loc[common], ground_m_od=np.inf)
            f = fi.loc[n]
            row.update(pastas_nse=float(nse_), pastas_bias_m=float(bias_), pastas_rmse_m=float(rmse_), n=len(common),
                       pastas_nse_offset_removed=float(sh["nse_after_offset"]),
                       pastas_identified_cw=bool(f["identified"]), pastas_efold_months=float(f["efold_months"]),
                       pastas_beta_3=float(f["beta_3"]))
        rows.append(row)
    df = pd.DataFrame(rows)
    tf = pd.read_csv(OUT_39_THREE_FORMS)
    mhw = tf[tf["form"] == "A_MHW"][["well", "nse", "bias_m"]].rename(
        columns={"nse": "ffAMHW_nse", "bias_m": "ffAMHW_bias_m"})
    return df.merge(mhw, on="well", how="left")


# ── test 3: summer falls ─────────────────────────────────────────────────────
def falls(coefs: dict, wells: list, interception: dict, P12, PET12, sf, s50b) -> list:
    basis = np.array([s50b._summer_basis(*coefs[w], P12, PET12, interception[w]) for w in wells])
    out = []
    for scen in config.UKCP18_SCENARIOS:
        e = sf[sf["epoch"] == scen]
        X = np.column_stack([e["sP_w"], e["sP_s"], e[f"sPET_w_{METHOD}"], e[f"sPET_s_{METHOD}"]]) - 1.0
        med = np.median(X @ basis.T, axis=1)
        out.append({"epoch": scen, "n_wells": len(wells),
                    **{f"p{pc}": float(np.percentile(med, pc)) for pc in (10, 50, 90)}})
    return out


def test3(s50b, fits: pd.DataFrame) -> pd.DataFrame:
    cl = pd.read_csv(INT_CLIMATE, index_col=0, parse_dates=True)
    clim = cl.loc[config.RECORD_START_DISPLAY:config.REFERENCE_CUTOFF_DATE]
    P12 = clim.groupby(clim.index.month)["P_m"].mean().reindex(range(1, 13)).values
    PET12 = clim.groupby(clim.index.month)["PET"].mean().reindex(range(1, 13)).values
    sf = pd.read_csv(UKCP18_SAMPLE_FACTORS)
    locs = pd.read_csv(INT_LOCATIONS)
    loc_forest = {normalize_well_name(n): bool(f) for n, f in zip(locs["Name"], locs["in_forest"])}
    pd8 = pd.read_csv(OUT_50_PROJ_DATUM)
    pair = sorted(pd8.loc[np.isclose(pd8["datum_m"], config.DRAINAGE_DATUM), "well"].astype(str).unique())
    I_ = {w: (config.FOREST_INTERCEPTION if loc_forest.get(w, False) else 0.0) for w in pair}
    fi = fits.set_index("well")
    ff = {w: (fi.loc[w, "ff_beta_1"], fi.loc[w, "ff_beta_2"], fi.loc[w, "ff_beta_3"]) for w in pair}
    pa = {w: (fi.loc[w, "beta_1"], fi.loc[w, "beta_2"], fi.loc[w, "beta_3"]) for w in pair if w in fi.index}
    ident = [w for w in pair if w in fi.index and bool(fi.loc[w, "identified"])]
    rows = []
    # 1.1.0 (D-392 (2)): the same falls over the open set's pair wells (well sets paper_open43, common_open43)
    _o43 = set(open_set_wells())
    pair43 = [w for w in pair if normalize_well_name(w) in _o43]
    ident43 = [w for w in ident if normalize_well_name(w) in _o43]
    S = OPEN_SET_NAME
    for model, wset, coefs, wells in (("fitted_floor", "paper", ff, pair),
                                      ("pastas", "paper", pa, [w for w in pair if w in pa]),
                                      ("fitted_floor", "common", ff, ident), ("pastas", "common", pa, ident),
                                      ("fitted_floor", f"paper_{S}", ff, pair43),
                                      ("pastas", f"paper_{S}", pa, [w for w in pair43 if w in pa]),
                                      ("fitted_floor", f"common_{S}", ff, ident43),
                                      ("pastas", f"common_{S}", pa, ident43)):
        if not wells:
            continue
        for r in falls(coefs, wells, I_, P12, PET12, sf, s50b):
            rows.append({"model": model, "well_set": wset, **r})
    return pd.DataFrame(rows)


# ── verdicts and report numbers ──────────────────────────────────────────────
def summarise(rr, d1: pd.DataFrame, h: pd.DataFrame, p3: pd.DataFrame, cw: pd.DataFrame, ps_version: str):
    V = []                                                        # verdict rows

    def vrow(test, quantity, well_set, ff, pa, n, kind="delta", holds=None, note=""):
        delta = pa - ff if kind == "delta" else np.nan
        V.append({"test": test, "quantity": quantity, "well_set": well_set, "fitted_floor": ff, "pastas": pa,
                  "n_wells": n, "delta": delta, "threshold": TOL if kind == "delta" else np.nan,
                  "material": (abs(delta) > TOL) if kind == "delta" else np.nan,
                  "ordering_holds": holds, "note": note})
        return delta

    T1 = f"split at {config.MODEL_AB_SPLIT_DATE[:7]}, record from {config.RECORD_FIT_START[:7]}"
    # identification
    for k in DIRS:
        idf = _bool(d1[f"pastas_identified_{k}"])
        rr.add(f"pastasrob_ident_{k}_n", int(idf.sum()), unit="count", note=f"wells Pastas identifies, {k} training side; {T1}")
        rr.add(f"pastasrob_ident_{k}_of", int(d1[f"pastas_identified_{k}"].notna().sum()), unit="count", note=f"wells fitted, {k} training side")
        rr.add(f"pastasrob_not_identified_{k}", " ".join(d1.loc[~idf, "well"].str.upper()) or "none", unit="text", note=f"{k} training side")
    rr.add("pastasrob_ident_cw_n", int(cw["identified"].sum()), unit="count", note="wells Pastas identifies on the comparison window (03_16 fit_start..fit_end)")
    rr.add("pastasrob_ident_cw_of", len(cw), unit="count", note="wells fitted on the comparison window")
    rr.add("pastasrob_not_identified_cw", " ".join(cw.loc[~cw["identified"].astype(bool), "well"].str.upper()) or "none", unit="text", note="comparison window")
    c = cw[cw["identified"].astype(bool)]
    ff_efold = -1.0 / np.log(1.0 - c["ff_beta_3"])
    rr.add("pastasrob_cw_ratio_beta_3_median", (c["beta_3"] / c["ff_beta_3"]).median(), unit="ratio", note=f"Pastas / fitted floor, median over the {len(c)} wells identified on the comparison window")
    rr.add("pastasrob_cw_ratio_efold_median", (c["efold_months"] / ff_efold).median(), unit="ratio", note="response time, Pastas / fitted floor (-1/ln(1 - beta_3)); as above")
    rr.add("pastasrob_cw_ratio_gain_median", ((c["beta_1"] / c["beta_3"]) / (c["ff_beta_1"] / c["ff_beta_3"])).median(), unit="ratio", note="gain beta_1/beta_3, Pastas / fitted floor; as above")
    rr.add("pastasrob_cw_ratio_n", len(c), unit="count", note="wells identified on the comparison window")

    # ---- test 1
    for k in DIRS:
        idf = _bool(d1[f"pastas_identified_{k}"])
        cs = d1[idf]
        ffp, pap = d1[f"nse_{k}_B"].median(), d1[f"pastas_nse_{k}"].median()
        ffc, pac = cs[f"nse_{k}_B"].median(), cs[f"pastas_nse_{k}"].median()
        fixp, fixc = d1[f"nse_{k}_A"].median(), cs[f"nse_{k}_A"].median()
        dc = vrow(1, f"split NSE {k}", "common", ffc, pac, int(idf.sum()))
        dp = vrow(1, f"split NSE {k}", "paper", ffp, pap, len(d1))
        holds = bool(pac > fixp and pac > fixc)
        vrow(1, f"split NSE {k}: Pastas above the fixed floor at {config.DRAINAGE_DATUM:.1f} m", "common", fixc, pac,
             int(idf.sum()), kind="order", holds=holds, note=f"fixed floor paper set {fixp:.3f}")
        W = f"{k}; {T1}; NSE over the test side's read months less its first (Script 48 _free_run_nse)"
        rr.add(f"pastasrob_split_{k}_ff_median_paper", ffp, unit="NSE", note=f"fitted floor (48_04 nse_{k}_B), all {len(d1)} wells; {W}")
        rr.add(f"pastasrob_split_{k}_pastas_median_paper", pap, unit="NSE", note=f"Pastas (AR(1)) deterministic simulation, all {len(d1)} wells; {W}")
        rr.add(f"pastasrob_split_{k}_ff_median_common", ffc, unit="NSE", note=f"fitted floor, the {int(idf.sum())} wells Pastas identifies; {W}")
        rr.add(f"pastasrob_split_{k}_ff1930_median_common", cs[f"nse1930_{k}_B"].median(), unit="NSE", note=f"fitted floor run from 1930 at equilibrium (48_04 nse1930_{k}_B), common set; {W}")
        rr.add(f"pastasrob_split_{k}_pastas_median_common", pac, unit="NSE", note=f"Pastas, common set; {W}")
        rr.add(f"pastasrob_split_{k}_n_common", int(idf.sum()), unit="count", note=f"common identified set; {W}")
        rr.add(f"pastasrob_split_{k}_n_paper", len(d1), unit="count", note=f"paper set; {W}")
        rr.add(f"pastasrob_split_{k}_delta_common", dc, unit="NSE", note=f"Pastas less fitted floor, common set; material beyond {TOL:g}")
        rr.add(f"pastasrob_split_{k}_delta_paper", dp, unit="NSE", note="Pastas less fitted floor, paper set")
        rr.add(f"pastasrob_split_{k}_share_pastas_better_common", float((cs[f"pastas_nse_{k}"] > cs[f"nse_{k}_B"]).mean()), unit="fraction", note="share of common-set wells where Pastas scores above the fitted floor")
        rr.add(f"pastasrob_split_{k}_fixed_median_paper", fixp, unit="NSE", note=f"fixed floor at {config.DRAINAGE_DATUM:.1f} m (48_04 nse_{k}_A), paper set")
        rr.add(f"pastasrob_split_{k}_fixed_median_common", fixc, unit="NSE", note="fixed floor, common set")
        rr.add(f"pastasrob_split_{k}_material", material(dc), unit="text", note=f"common set, |delta| > {TOL:g}")
        rr.add(f"pastasrob_split_{k}_above_fixed", "yes" if holds else "no", unit="text", note="Pastas's common-set median above the fixed floor's, paper and common sets")
    # 1.1.0 (D-392 (2)): the common identified set within the open set, beside the all-wells common set
    _S = OPEN_SET_NAME
    d43 = d1[d1["well"].astype(str).map(normalize_well_name).isin(set(open_set_wells()))]
    for k in DIRS:
        idf = _bool(d43[f"pastas_identified_{k}"])
        cs = d43[idf]
        W = f"{k}; {T1}; the open set (D-392)"
        rr.add(f"pastasrob_split_{k}_ff_median_common_{_S}", cs[f"nse_{k}_B"].median(), unit="NSE",
               note=f"fitted floor, the {int(idf.sum())} open-set wells Pastas identifies; {W}")
        rr.add(f"pastasrob_split_{k}_pastas_median_common_{_S}", cs[f"pastas_nse_{k}"].median(), unit="NSE",
               note=f"Pastas, the same wells; {W}")
        rr.add(f"pastasrob_split_{k}_fixed_median_common_{_S}", cs[f"nse_{k}_A"].median(), unit="NSE",
               note=f"fixed floor at {config.DRAINAGE_DATUM:.1f} m, the same wells; {W}")
        rr.add(f"pastasrob_split_{k}_delta_common_{_S}", cs[f"pastas_nse_{k}"].median() - cs[f"nse_{k}_B"].median(),
               unit="NSE", note=f"Pastas less fitted floor, open-set common set; {W}")
        rr.add(f"pastasrob_split_{k}_n_common_{_S}", int(idf.sum()), unit="count", note=f"open-set common identified set; {W}")
        rr.add(f"pastasrob_split_{k}_n_paper_{_S}", len(d43), unit="count", note=f"open-set wells in the split test; {W}")
    for name, sub in well_sets(d1, name_col="well", with_open_set=True):   # 1.1.0: + the open set
        if name not in SETS and name != OPEN_SET_NAME:
            continue
        rr.add(f"pastasrob_n_wells_{name}", len(sub), unit="count", note="utils/well_sets.py")
        for k in DIRS:
            ffs, pas = sub[f"nse_{k}_B"].median(), sub[f"pastas_nse_{k}"].median()
            rr.add(f"pastasrob_split_{k}_ff_median_{name}", ffs, unit="NSE", note=f"fitted floor (48_04), every well of the set; {k}")
            rr.add(f"pastasrob_split_{k}_pastas_median_{name}", pas, unit="NSE", note=f"Pastas, every well of the set, identified or not; {k}")
            rr.add(f"pastasrob_split_{k}_ident_{name}", int(_bool(sub[f"pastas_identified_{k}"]).sum()), unit="count", note=f"wells of the set Pastas identifies on the {k} training side")
            rr.add(f"pastasrob_split_{k}_ff1930_median_{name}", sub[f"nse1930_{k}_B"].median(), unit="NSE", note=f"fitted floor run from 1930, every well of the set; {k}")
            rr.add(f"pastasrob_split_{k}_pastas_bias_median_{name}", sub[f"pastas_bias_{k}_m"].median(), unit="m", note=f"Pastas simulated less observed over the test side, median over the set; {k}")
            e = sub[f"pastas_efold_months_{k}"]
            rr.add(f"pastasrob_split_{k}_pastas_efold_min_{name}", e.min(), unit="months", note=f"Pastas response time, shortest in the set; {k} training side")
            rr.add(f"pastasrob_split_{k}_pastas_efold_max_{name}", e.max(), unit="months", note=f"Pastas response time, longest in the set; {k} training side")
            if name != OPEN_SET_NAME:                    # 1.1.0: the verdict table is unchanged (D-392)
                vrow(1, f"split NSE {k}, {name}", "paper (set)", ffs, pas, len(sub),
                     note=f"secondary; identified {int(_bool(sub[f'pastas_identified_{k}']).sum())} of {len(sub)}")
        if name == "main_forest":
            idn = {k: int(_bool(sub[f"pastas_identified_{k}"]).sum()) for k in DIRS}
            mat = [abs(sub[f"pastas_nse_{k}"].median() - sub[f"nse_{k}_B"].median()) > TOL for k in DIRS]
            verdict = ("material only through wells Pastas does not identify"
                       if any(mat) and any(idn[k] < len(sub) for k in DIRS) else
                       ("material" if any(mat) else "not material"))
            rr.add("pastasrob_split_main_forest_verdict", verdict, unit="text",
                   note=f"main forest, Pastas against the fitted floor; identified {idn['fwd']} of {len(sub)} forward, {idn['rev']} reverse")

    # ---- test 2
    op = h[h["open"]]
    opc = op[_bool(op["pastas_identified_cw"])]
    T2 = "1989-96 CCW hindcast from 1930, Script 39 scoring (get_metrics), open ground = Script 39 _open"
    rr.add("pastasrob_hind_open_n_paper", len(op), unit="count", note=T2)
    rr.add("pastasrob_hind_open_n_common", len(opc), unit="count", note=f"open-ground wells Pastas identifies on the comparison window; {T2}")
    for q, col_fix, unit in (("nse", "ffA37_nse", "NSE"), ("bias", "ffA37_bias_m", "m")):
        cq = "nse" if q == "nse" else "bias_m"
        ffp, pap = op[f"ff_{cq}"].median(), op[f"pastas_{cq}"].median()
        ffc, pac = opc[f"ff_{cq}"].median(), opc[f"pastas_{cq}"].median()
        dc = vrow(2, f"1989-96 open-ground {q}", "common", ffc, pac, len(opc))
        vrow(2, f"1989-96 open-ground {q}", "paper", ffp, pap, len(op))
        fix = op[col_fix].median()
        rr.add(f"pastasrob_hind_open_{q}_ff_paper", ffp, unit=unit, note=f"fitted floor (39_01 Model B), median; {T2}")
        rr.add(f"pastasrob_hind_open_{q}_pastas_paper", pap, unit=unit, note=f"Pastas fitted on the comparison window, median; {T2}")
        rr.add(f"pastasrob_hind_open_{q}_ff_common", ffc, unit=unit, note=f"fitted floor, common set; {T2}")
        rr.add(f"pastasrob_hind_open_{q}_pastas_common", pac, unit=unit, note=f"Pastas, common set; {T2}")
        rr.add(f"pastasrob_hind_open_{q}_delta_common", dc, unit=unit, note=f"Pastas less fitted floor, common set; material beyond {TOL:g}")
        rr.add(f"pastasrob_hind_open_{q}_material", material(dc), unit="text", note=f"common set, |delta| > {TOL:g}")
        rr.add(f"pastasrob_hind_open_{q}_fixed_paper", fix, unit=unit, note=f"fixed floor at {config.DRAINAGE_DATUM:.1f} m (39_01), median; {T2}")
    pnse, pbias = opc["pastas_nse"].median(), opc["pastas_bias_m"].median()
    fixn = op["ffA37_nse"].median()
    vrow(2, "1989-96 open ground: Pastas bias positive (too high)", "common", np.nan, pbias, len(opc), kind="order", holds=bool(pbias > 0))
    vrow(2, "1989-96 open ground: Pastas NSE positive", "common", np.nan, pnse, len(opc), kind="order", holds=bool(pnse > 0))
    vrow(2, f"1989-96 open ground: Pastas NSE above the fixed floor at {config.DRAINAGE_DATUM:.1f} m", "common", fixn, pnse,
         len(opc), kind="order", holds=bool(pnse > fixn))
    for r in h.itertuples():
        w = normalize_well_name(r.well)
        grp = "open" if r.open else ("forest edge" if r.edge else "forest")
        rr.add(f"pastasrob_hind_{w}_pastas_nse", r.pastas_nse, unit="NSE", note=f"{r.well} ({grp}); {T2}")
        rr.add(f"pastasrob_hind_{w}_pastas_bias", r.pastas_bias_m, unit="m", note=f"{r.well}, Pastas less observed")
        rr.add(f"pastasrob_hind_{w}_pastas_nse_offset_removed", r.pastas_nse_offset_removed, unit="NSE", note=f"{r.well}, NSE after the mean offset is removed")
        rr.add(f"pastasrob_hind_{w}_ff_nse", r.ff_nse, unit="NSE", note=f"{r.well}, fitted floor (39_01 Model B)")
        rr.add(f"pastasrob_hind_{w}_ff_bias", r.ff_bias_m, unit="m", note=f"{r.well}, fitted floor")
        rr.add(f"pastasrob_hind_{w}_pastas_identified", int(bool(r.pastas_identified_cw)), unit="flag", note=f"{r.well}, Pastas identified on the comparison window (1 = yes)")
        if not r.open:
            # the claimed forest reversal and the sign of the forest bias
            if w in ("nw11", "wmc3"):
                vrow(2, f"1989-96 {r.well}: fixed floor at mean high water above Pastas", "single well", r.ffAMHW_nse,
                     r.pastas_nse, 1, kind="order", holds=bool(r.ffAMHW_nse > r.pastas_nse))
            vrow(2, f"1989-96 {r.well}: bias sign unchanged", "single well", r.ff_bias_m, r.pastas_bias_m, 1,
                 kind="order", holds=bool(np.sign(r.ff_bias_m) == np.sign(r.pastas_bias_m)))

    # ---- test 3
    p = p3.set_index(["model", "well_set", "epoch"])
    b50 = pd.read_csv(OUT_50B_REPORT_NUMBERS).set_index("Parameter")["Value"]
    T3 = (f"UKCP18 RCP8.5, {METHOD} PET, the pair wells of 50_08 at {config.DRAINAGE_DATUM:.1f} m; 50th percentile over "
          "the samples of the median over wells; a fall quoted positive")
    falls_p = {}
    for e in config.UKCP18_SCENARIOS:
        g = lambda m, s: p.loc[(m, s, e)]
        for m in ("fitted_floor", "pastas"):
            for s in ("paper", "common"):
                tag = "ff" if m == "fitted_floor" else "pastas"
                for pc in (10, 50, 90):
                    # a fall is negative in the model; quoted positive, so the 10th percentile of the fall is -p90
                    v = -g(m, s)[f"p{100 - pc}"]
                    rr.add(f"pastasrob_fall_{e}_{tag}_{s}_p{pc}", v, unit="m", note=f"{e}, {m.replace('_', ' ')}, {s} set, {pc}th percentile of the fall; {T3}")
        n_c, n_p = int(g("fitted_floor", "common")["n_wells"]), int(g("pastas", "paper")["n_wells"])
        rr.add(f"pastasrob_fall_{e}_n_common", n_c, unit="count", note="pair wells Pastas identifies on the comparison window")
        rr.add(f"pastasrob_fall_{e}_n_paper", n_p, unit="count", note="pair wells")
        ffc, pac = -g("fitted_floor", "common")["p50"], -g("pastas", "common")["p50"]
        ffp, pap = -g("fitted_floor", "paper")["p50"], -g("pastas", "paper")["p50"]
        dc = vrow(3, f"summer fall {e}", "common", ffc, pac, n_c)
        dp = vrow(3, f"summer fall {e}", "paper", ffp, pap, n_p)
        fix = -float(b50[f"projection_{e}_summer_fall_{METHOD}_model_a_p50"])
        rr.add(f"pastasrob_fall_{e}_delta_common", dc, unit="m", note=f"Pastas less fitted floor, common set; material beyond {TOL:g} m")
        rr.add(f"pastasrob_fall_{e}_delta_paper", dp, unit="m", note="Pastas less fitted floor, paper set")
        rr.add(f"pastasrob_fall_{e}_material", material(dc), unit="text", note=f"common set, |delta| > {TOL:g} m")
        rr.add(f"pastasrob_fall_{e}_fixed_paper", fix, unit="m", note=f"fixed floor at {config.DRAINAGE_DATUM:.1f} m (50b_report_numbers model_a p50)")
        vrow(3, f"summer fall {e}: Pastas below the fixed floor", "paper and common", fix, max(pac, pap), n_p,
             kind="order", holds=bool(max(pac, pap) < fix))
        falls_p[e] = (pac, pap)
        # 1.1.0 (D-392 (2)): the falls over the open-set pair wells (no verdict row)
        for m in ("fitted_floor", "pastas"):
            for s in ("paper", "common"):
                key_ = (m, f"{s}_{OPEN_SET_NAME}", e)
                if key_ not in p.index:
                    continue
                tag = "ff" if m == "fitted_floor" else "pastas"
                for pc in (10, 50, 90):
                    rr.add(f"pastasrob_fall_{e}_{tag}_{s}_p{pc}_{OPEN_SET_NAME}", -p.loc[key_][f"p{100 - pc}"], unit="m",
                           note=f"{e}, {m.replace('_', ' ')}, {s} set within the open set (D-392), {pc}th percentile of the fall; {T3}")
                if m == "fitted_floor":
                    rr.add(f"pastasrob_fall_{e}_n_{s}_{OPEN_SET_NAME}", int(p.loc[key_]["n_wells"]), unit="count",
                           note=f"open-set pair wells, {s} set (D-392)")
    eps = list(config.UKCP18_SCENARIOS)
    if len(eps) >= 2:
        holds = all(falls_p[eps[i]][j] < falls_p[eps[i + 1]][j] and falls_p[eps[i]][j] > 0
                    for i in range(len(eps) - 1) for j in (0, 1))
        vrow(3, "summer fall: positive, and growing epoch on epoch", "paper and common", np.nan, np.nan, 0,
             kind="order", holds=bool(holds))

    # ---- overall
    vd = pd.DataFrame(V)
    head = vd[(vd["material"] == True) & (vd["well_set"] == "common")]   # noqa: E712 - NaN-safe on object column
    orders = vd[vd["ordering_holds"].notna()]
    rr.add("pastasrob_n_material_common", len(head), unit="count", note=f"headline medians (common set) differing by more than {TOL:g}")
    rr.add("pastasrob_material_list", "; ".join(head["quantity"]) or "none", unit="text", note="which")
    rr.add("pastasrob_n_orderings_tested", len(orders), unit="count", note="orderings and signs the paper claims, tested")
    rr.add("pastasrob_n_orderings_reversed", int((~orders["ordering_holds"].astype(bool)).sum()), unit="count", note="of them, reversed by Pastas")
    rr.add("pastasrob_tol", TOL, unit="NSE or m", note="config.PASTAS_ROBUST_TOL, the materiality threshold fixed before the run (scratch/pastas_rerun/PLAN.md)")
    rr.add("pastasrob_pastas_version", ps_version, unit="text", note="Pastas used")
    return vd


# ── the step ─────────────────────────────────────────────────────────────────
def run(rr) -> int:
    """Writes 50_64..50_68 and adds the pastasrob_* rows to `rr`.
    Returns 0, or 1 when a required input is missing (the step is then skipped, said so, nothing written)."""
    try:
        import pastas as ps
    except ImportError:
        warn("48b skipped: pastas is not importable - install it in the venv (requirements.txt)")
        return 1
    if not UKCP18_SAMPLE_FACTORS.exists():
        warn(f"48b skipped: {UKCP18_SAMPLE_FACTORS} not found (data/ukcp18/README.md)")
        return 1
    ps.set_log_level("ERROR")
    DIR_48B.mkdir(parents=True, exist_ok=True)
    s48 = load_script("48_pastas_crosscheck.py", "_s48_for_48b")
    s39 = load_script("39_ccw_hindcast.py", "_s39_for_48b")
    s50b = load_script("50b_datum_bases.py", "_s50b_for_48b")
    lev, lev_cols, cl, master, mb, _mb_all, _ws = s48.load_inputs()
    c, miss = filled_climate(cl)
    P, E = spread_daily(c, c.index[0])
    info(f"Pastas {ps.__version__}; {len(master)} reference wells; daily stresses {P.index[0].date()} to "
         f"{P.index[-1].date()}; climate months filled with their calendar-month mean: "
         f"{', '.join(t.strftime('%Y-%m') for t in miss) or 'none'}")

    phase(2, "Test 1: the 2018 split, both ways")
    d1 = test1(ps, s48, lev, lev_cols, master, P, E)
    d1.to_csv(OUT_50_PASTAS_SPLIT, index=False, float_format="%.6g"); saved(OUT_50_PASTAS_SPLIT.name)

    phase(3, "Test 2: the 1989-96 hindcast from the climate record's start")
    cw, models = cw_fits(ps, s48, lev, lev_cols, master, mb, P, E)
    cw.to_csv(OUT_50_PASTAS_CW_FITS, index=False, float_format="%.6g"); saved(OUT_50_PASTAS_CW_FITS.name)
    h = test2(s39, cw, models, c.index[0])
    h.to_csv(OUT_50_PASTAS_HINDCAST, index=False, float_format="%.6g"); saved(OUT_50_PASTAS_HINDCAST.name)

    phase(4, "Test 3: summer falls through Script 50b's method pass")
    p3 = test3(s50b, cw)
    p3.to_csv(OUT_50_PASTAS_PROJECTION, index=False, float_format="%.6g"); saved(OUT_50_PASTAS_PROJECTION.name)
    # recompute check: the fitted floor's paper-set falls must be Script 50b's own
    b50 = pd.read_csv(OUT_50B_REPORT_NUMBERS).set_index("Parameter")["Value"]
    for e in config.UKCP18_SCENARIOS:
        mine = float(p3[(p3.model == "fitted_floor") & (p3.well_set == "paper") & (p3.epoch == e)]["p50"].iloc[0])
        theirs = float(b50[f"projection_{e}_summer_fall_{METHOD}_model_b_p50"])
        rr.add(f"pastasrob_check_fall_{e}_ff_minus_50b", mine - theirs, unit="m",
               note="identity: the fitted floor's paper-set fall here less Script 50b's own (expected 0)")
        (step if abs(mine - theirs) < 1e-9 else warn)(f"recompute check {e}: {mine:.6f} m here, {theirs:.6f} m in 50b")

    vd = summarise(rr, d1, h, p3, cw, ps.__version__)
    vd.to_csv(OUT_50_PASTAS_VERDICTS, index=False, float_format="%.6g"); saved(OUT_50_PASTAS_VERDICTS.name)
    for r in vd[vd["well_set"] == "common"].itertuples():
        if pd.notna(r.delta):
            result(f"{r.quantity} (n={r.n_wells})", f"fitted floor {r.fitted_floor:+.3f}, Pastas {r.pastas:+.3f}, "
                   f"delta {r.delta:+.3f}: {'MATERIAL' if r.material else 'not material'}")
    rev = vd[vd["ordering_holds"].notna() & ~vd["ordering_holds"].fillna(True).astype(bool)]
    result("orderings and signs reversed", ", ".join(rev["quantity"]) or "none")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper M's out-of-sample tests with Pastas's own coefficients (robustness check)")
    ap.parse_args()
    banner("48b", "Paper M's out-of-sample tests with Pastas's own coefficients (robustness check)", version=__version__)
    phase(1, "Inputs: Script 48's record and climate; Scripts 39 and 50b read-only")
    rr = ReportNumbers()
    rc = run(rr)
    if rc:
        return 0                                    # skipped, said so above; nothing written
    phase(5, "Report numbers")
    rr.save(OUT_48B_REPORT_NUMBERS); saved(f"{OUT_48B_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    done("48b")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
