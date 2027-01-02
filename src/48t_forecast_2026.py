"""
48t_forecast_2026.py - The models, fixed at February 2026, against the readings taken since
==========================================================================================

A step of its own (CLAUDE.md section 1). SQ-39, planned before any reading after March 2026 was read for it. Martin, NRG coordinator thread,
2026-12-31: 19:14 UTC "Do we bring in a year post February 2026 into analysis?"; 19:16 UTC (card) "Yes, on the ten months now".

METHOD
  Each well's coefficients as the paper has them (the comparison window, January 2018 to February 2026), started from the February 2026 reading
  and run freely on the weather since. Rain: RAF Valley's months times the factor the record uses at its end. PET: Thornthwaite, as Script 01.
  Models: the fitted-level model; the fixed floor at config.PAPER_M_FLOOR_M and at mean high water; the TLM.
  Rulers: each well's calendar-month mean over 2018 to 2025, and its reading in the same month of 2025.
  Before scoring: the fitted-level model on coefficients fitted before 2018, started each February of 2018 to 2025 and run over the same calendar
  months, gives the range of mean error an ordinary year brings (mark 2).

LIMITS
  One year of weather, and a dry one. The readings are a test set: no fit in the pipeline uses them (D-166), and every fit ends at February 2026.

READS   01_climate.csv, 01_rain_record.csv, 01_wells_clean.csv, 01_locations.csv, 03_16, data/RAF_Valley_Climate.csv,
        data/forecast_test_2026_weather.csv, data/forecast_test_2026_readings.csv (scoring only)
OUTPUTS (outputs/48t_forecast_2026/, paths.DIR_48T; --out writes elsewhere, for a trial)
  48t_01_forecasts.csv, 48t_02_ordinary_years.csv, 48t_03_scores.csv, 48t_report_numbers.csv (forecast26_*)
"""
from __future__ import annotations

__version__ = "1.1.0"  # 2026-12-31 (changelog 2026-12-31k; Martin, 20:03 UTC, "They were dry."): phase 3, the months a well was found dry against the depth it has gone dry at; added after the scores, no mark. Was "1.0.0"  # Hollingham (2026) - 2026-12-31 (changelog 2026-12-31k; SQ-39; Martin, NRG coordinator thread, 19:14, 19:16 and 19:44 UTC): first issue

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
from utils.console_utils import banner, done, phase, result, saved  # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402

SCRIPT_ID = "48t"
FORMS = {"B": "fitted-level model", "A": f"fixed floor at {config.PAPER_M_FLOOR_M:.1f} m", "MHW": "fixed floor at mean high water", "T": "TLM"}
RULERS = {"calendar": "each well's calendar-month mean, 2018 to 2025", "last_year": "the same month of 2025"}
STILL = 1e-6


def load(fname: str):
    spec = importlib.util.spec_from_file_location("_" + fname[:3] + "_for_48t", REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def weather_to_2026(cl: pd.DataFrame) -> pd.DataFrame:
    """The climate record with the months since February 2026 added, by the record's own rules."""
    s01 = load("01_data_prep.py")
    raw = pd.read_csv(paths.DATA_CLIMATE_RAW)
    raw = raw.set_index(raw["Unnamed: 0"].apply(s01.parse_met_date))
    tmax = pd.to_numeric(raw["Max Temp ©" if "Max Temp ©" in raw.columns else "Max Temp (C)"], errors="coerce")
    new = pd.read_csv(paths.FORECAST_2026_WEATHER, parse_dates=["month"]).set_index("month")
    t = pd.concat([(tmax + pd.to_numeric(raw["Min Temp (C)"], errors="coerce")) / 2, (new["tmax_degc"] + new["tmin_degc"]) / 2])
    pet = s01.thornthwaite_pet_m(t)
    if float((pet.reindex(cl.index) - cl["PET"]).abs().max()) > STILL:
        raise SystemExit("48t: the PET rebuilt here does not repeat Script 01's")
    rec = pd.read_csv(paths.INT_RAIN_RECORD, index_col=0, parse_dates=True).iloc[-1]
    k = float(rec["P_m"] / rec["valley_m"])
    add = pd.DataFrame({"P_m": new["rain_mm"] / 1000.0 * k, "PET": pet.reindex(new.index)})
    out = pd.concat([cl[["P_m", "PET"]], add])
    out.attrs["k"] = k
    return out


def groups() -> dict:
    return {"open_dune": sorted(map(normalize_well_name, open_set_wells())), "main_forest": list(config.WELLSET_MAIN_FOREST_10),
            "coastal_forest": list(config.WELLSET_COASTAL_FOREST), "felled_block": list(config.FELLED_BLOCK_WELLS)}


def readings():
    """The readings since February 2026 (well, month, depth in m), or None before they are opened."""
    p = paths.FORECAST_2026_READINGS
    if not p.exists():
        return None
    r = pd.read_csv(p, parse_dates=["month"])
    r = r[r["flag"].isna()]
    return r.assign(well=r["well"].map(normalize_well_name)).pivot(index="month", columns="well", values="level_m")


def score(pred: pd.Series, o: pd.Series) -> tuple:
    e = (pred.reindex(o.index) - o).dropna()
    return (np.nan, np.nan, np.nan) if e.empty else (float(np.sqrt((e ** 2).mean())), float(e.mean()), float(e.loc[o.loc[e.index].idxmin()]))


def main(out: str | None = None) -> int:
    banner(SCRIPT_ID, "The models fixed at February 2026, against the readings since (SQ-39)", __version__)
    out = Path(out) if out else paths.DIR_48T
    out.mkdir(parents=True, exist_ok=True)
    m, s39 = load("50c_transfer.py"), load("39_ccw_hindcast.py")
    lev, cols, cl, _master = m.load_inputs()
    raw = pd.read_csv(paths.INT_WELLS_CLEAN, index_col=0, parse_dates=True)
    raw.columns = [normalize_well_name(c) for c in raw.columns]
    lev = {**{normalize_well_name(k): lev[c] for k, c in cols.items()}, **{w: raw[w] for w in config.FELLED_BLOCK_WELLS}}
    loc = pd.read_csv(paths.INT_LOCATIONS)
    ground = loc.assign(w=loc["Name"].map(normalize_well_name)).set_index("w")["ground_elev_m"]
    mhw = s39.mhw_level()
    wx = weather_to_2026(cl)
    split, end = pd.Timestamp(config.COMPARISON_WINDOW_START), pd.Timestamp(config.REFERENCE_CUTOFF_DATE).replace(day=1)
    ahead = wx.index[wx.index > end]
    G = groups()

    def run(f, h0, ix, intercept, base):
        c = wx.reindex(ix)
        kw = dict(drainage_datum=base, alpha=f["alpha"]) if f["beta_3_drainage"] == 0 else dict(drainage_datum=m.run_datum(f, intercept, base))
        return pd.Series(m.simulate_ssm(h0, c["P_m"].values[1:], c["PET"].values[1:], f["beta_1_recharge"], f["beta_2_atmospheric_draw"], f["beta_3_drainage"], **kw), index=ix[1:])

    phase(1, "The forecasts, and the ordinary years")
    ref = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
    ref = ref[ref["level"] == "well"].assign(w=lambda d: d["well"].map(normalize_well_name)).set_index("w")["beta_3_B"]
    F, Y = [], []
    for g, wells in G.items():
        for w in wells:
            h = lev[w].dropna()
            fits = {"B": (m._censored_well_fit(h, cl, m.dry_bounds(w), config.LCSC_DATA_LIMIT, True, start=m.RECORD_FIT_START), True, m.DRAINAGE_DATUM),
                    "A": (s39.fixed_floor_fit(h, cl, w, config.PAPER_M_FLOOR_M), False, config.PAPER_M_FLOOR_M),
                    "MHW": (s39.fixed_floor_fit(h, cl, w, float(ground[w] - mhw)), False, float(ground[w] - mhw)),
                    "T": (s39.tlm_fit(h, cl), True, m.DRAINAGE_DATUM)}
            if fits["B"][0] is None or (w in ref.index and abs(fits["B"][0]["beta_3_drainage"] - ref[w]) > STILL):
                raise SystemExit(f"48t: the window fit at {w} does not repeat Script 03's")
            last = h.index[h.index <= end][-1]                                      # February 2026, or the last month read before it
            ix = pd.date_range(last, ahead[-1], freq="MS")
            z = m.drop_filled(h[(h.index >= split) & (h.index < "2026-01-01")], w)
            cal, ly = z.groupby(z.index.month).mean(), z[z.index.year == 2025]
            for form, (f, icpt, d) in fits.items():
                if f is None or (form in ("A", "MHW") and f["beta_3_drainage"] <= 0):
                    continue
                F.append(run(f, float(h[last]), ix, icpt, d).reindex(ahead).rename("forecast_m").rename_axis("month").reset_index().assign(well=w, group=g, model=form, started=f"{last:%Y-%m}"))
            F.append(pd.DataFrame({"month": ahead, "forecast_m": cal.reindex(ahead.month).values, "well": w, "group": g, "model": "calendar"}))
            F.append(pd.DataFrame({"month": ahead, "forecast_m": ly.groupby(ly.index.month).mean().reindex(ahead.month).values, "well": w, "group": g, "model": "last_year"}))
            if g != "open_dune":
                continue
            e = m.fit_frame(m.build_ssm_frame(h[h.index < split], cl, lag=m.HEADLINE_LAG, drainage_datum=m.DRAINAGE_DATUM), True)
            for y in range(split.year, 2026):
                a = pd.Timestamp(y, 2, 1)
                if e is None or a not in h.index:
                    continue
                r = run(e, float(h[a]), pd.date_range(a, pd.Timestamp(y, ahead[-1].month, 1), freq="MS"), True, m.DRAINAGE_DATUM)
                o = m.drop_filled(h[(h.index > a) & (h.index <= r.index[-1])], w)
                if len(o) >= config.FORECAST_2026_MIN_MONTHS:
                    Y.append(dict(well=w, year=y, n=len(o), rmse_m=score(r, o)[0], mean_error_m=score(r, o)[1]))
    F, Y = pd.concat(F, ignore_index=True), pd.DataFrame(Y)
    F[["group", "well", "model", "started", "month", "forecast_m"]].to_csv(out / paths.OUT_48T_FORECASTS.name, index=False, float_format="%.5g", date_format="%Y-%m")
    Y.to_csv(out / paths.OUT_48T_YEARS.name, index=False, float_format="%.5g")
    yr = Y.groupby("year")["mean_error_m"].median()
    lo, hi = float(yr.min()), float(yr.max())
    rr = ReportNumbers()
    rr.add("forecast26_rain_mm", float(wx.loc[ahead, "P_m"].sum() * 1000), unit="mm", note=f"rain on the warren record's scale, {ahead[0]:%B} to {ahead[-1]:%B %Y}")
    same = cl[(cl.index >= split) & cl.index.month.isin(ahead.month) & (cl.index.year < 2026)]
    rr.add("forecast26_rain_normal_mm", float(same["P_m"].groupby(same.index.year).sum().mean() * 1000), unit="mm", note="the same months' mean rain, 2018 to 2025")
    rr.add("forecast26_pet_mm", float(wx.loc[ahead, "PET"].sum() * 1000), unit="mm", note="PET over the same months of 2026")
    rr.add("forecast26_pet_normal_mm", float(same["PET"].groupby(same.index.year).sum().mean() * 1000), unit="mm", note="the same months' mean PET, 2018 to 2025")
    rr.add("forecast26_ordinary_lo_m", lo, unit="m", note=f"smallest median mean error of the fitted-level model, fitted before 2018, over the same months of 2018 to 2025 ({int(yr.idxmin())})")
    rr.add("forecast26_ordinary_hi_m", hi, unit="m", note=f"largest, as above ({int(yr.idxmax())})")
    rr.add("forecast26_ordinary_rmse_m", float(Y.groupby("year")["rmse_m"].median().median()), unit="m", note="the median year's median RMSE, as above")
    result("ordinary years", "; ".join(f"{y} {v:+.3f}" for y, v in yr.items()))

    O = readings()
    if O is None:
        rr.save(out / paths.OUT_48T_REPORT_NUMBERS.name)
        saved("the forecasts; the readings are not open, so nothing is scored")
        done(SCRIPT_ID)
        return 0

    phase(2, "The scores")
    S = []
    for (g, w, k), d in F.groupby(["group", "well", "model"], sort=False):
        o = O[w].dropna().loc[lambda s: s.index.isin(ahead)] if w in O else pd.Series(dtype=float)
        if len(o) >= config.FORECAST_2026_MIN_MONTHS:
            a = score(d.set_index("month")["forecast_m"], o)
            S.append(dict(group=g, well=w, model=k, n=len(o), rmse_m=a[0], mean_error_m=a[1], error_at_lowest_m=a[2]))
    S = pd.DataFrame(S)
    S.to_csv(out / paths.OUT_48T_SCORES.name, index=False, float_format="%.5g")
    for (g, k), d in S.groupby(["group", "model"], sort=False):
        lab = {**FORMS, **RULERS}[k]
        for c in ("rmse_m", "mean_error_m", "error_at_lowest_m"):
            rr.add(f"forecast26_{g}_{k}_{c}", float(d[c].median()), unit="m", note=f"{lab}, {g}: median {c} over {int(d[c].notna().sum())} wells")
        rr.add(f"forecast26_{g}_{k}_n", len(d), unit="wells", note=f"{lab}, {g}: wells scored")
        result(f"{g} {k}", f"n {len(d)}; RMSE {d['rmse_m'].median():.3f}; mean error {d['mean_error_m'].median():+.3f}; at the lowest reading {d['error_at_lowest_m'].median():+.3f}")
    q = S[S["group"] == "open_dune"].groupby("model")[["rmse_m", "mean_error_m"]].median()
    marks = {1: q.loc["B", "rmse_m"] < min(q.loc["calendar", "rmse_m"], q.loc["last_year", "rmse_m"]), 2: lo <= q.loc["B", "mean_error_m"] <= hi,
             3: q.loc["B", "rmse_m"] <= q.loc["A", "rmse_m"] + config.FORECAST_2026_FLOOR_MARGIN_M}
    for i, ok in marks.items():
        rr.add(f"forecast26_mark_{i}", int(ok), unit="flag", note=f"SQ-39 mark {i} met")
    result("marks", ", ".join(f"{i} {'met' if ok else 'NOT met'}" for i, ok in marks.items()))
    phase(3, "The months a well was found dry")
    r = pd.read_csv(paths.FORECAST_2026_READINGS, parse_dates=["month"])
    r = r[r["flag"] == "dry"].assign(well=lambda d: d["well"].map(normalize_well_name))
    bound = {w: m.dry_bounds(w) for w in r["well"].unique()}
    known = r[r["well"].map(lambda w: len(bound[w]) > 0)]                       # a well never found dry before has no depth to judge by
    known = known.assign(at=known["well"].map(lambda w: float(bound[w].iloc[-1])))
    rr.add("forecast26_dry_n", len(known), unit="months", note=f"months found dry in 2026 at {', '.join(w.upper() for w in sorted(known['well'].unique()))}, wells found dry before")
    for k in ("B", "A", "calendar"):
        z = known.merge(F[F["model"] == k], on=["well", "month"])
        hit = z["forecast_m"] <= z["at"]
        rr.add(f"forecast26_dry_{k}_n_below", int(hit.sum()), unit="months", note=f"{({**FORMS, **RULERS})[k]}: of those, the months it puts the level at or below the depth the well was last found dry at")
        result(f"dry months, {k}", f"{int(hit.sum())} of {len(z)}; missed: {', '.join(f'{w.upper()} {t:%b}' for w, t in z.loc[~hit, ['well', 'month']].values) if k == 'B' else ''}")
    rr.save(out / paths.OUT_48T_REPORT_NUMBERS.name)
    saved(f"{out.name}: 3 tables, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
