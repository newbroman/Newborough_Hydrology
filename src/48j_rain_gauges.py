"""
48j_rain_gauges.py - How far does the rain at the warren depart from RAF Valley's?
==================================================================================

A pipeline step of its own, registered first in the question register as SQ-24. Martin, 2026-12-30: "really we should do a
full rain gauge analysis, so including Bangor's gauge as well, and comparing the records with RAF Valley, so even the
Newborough Warren one, so we can see what the variations might have been."

DATA     Every daily gauge of MIDAS Open within 30 km of the middle of the well network with three years of record or more,
         reduced to months by tools/midas_monthly.py (data/midas_rain/gauges_*_v202607.csv), and RAF Valley's monthly
         record (01_rain_record.csv). Newborough Forest (1961-83) is the longest rain record on the warren; Ranwell's nursery gauge
         (1950-53) and the author's weather station, on a roof in Newborough village (2000-08 and 2012-20), are set beside it.
(a)      Each gauge's rain over Valley's, all shared months and by period, with intervals from whole years resampled.
(b)      How closely each gauge, scaled to the same total, repeats the months and years read at Newborough Forest.
(c)      The balance-level model run over 1961-83 on Valley's rain and on Newborough Forest's, at the open-dune wells: the
         difference between the two runs is what the choice of gauge is worth in water level. No reading enters it.

OUTPUTS  (outputs/48j_rain_gauges/)
  48j_01_gauges.csv            one row per gauge: place, distance, years, ratio to Valley and its interval
  48j_02_ratio_by_period.csv   the ratio by period, where the gauge holds two-thirds of it
  48j_03_stand_ins.csv         each gauge as a stand-in for Newborough Forest, beside Valley on the same months
  48j_04_yearly.csv            yearly rain of the four gauges the figure draws, scaled, less Valley's
  48j_05_level_difference.csv  the two runs' difference, month by month, median over the open-dune wells
  48j_06_rain_gauges.png       the gauges and their ratios; the yearly departures
  48j_report_numbers.csv       the raingauge_* keys
"""
from __future__ import annotations

__version__ = "1.1.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: 2026-12-30 (SQ-24; Martin 10:10: the station stood on his roof throughout): the station's own files for
# October 2000 to February 2008 (raingauge_early_*), against RAF Valley and against Llanfaglan, and the year 2005. Was "1.0.0"  # 2026-12-30 (SQ-24). First issue.

import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))

import numpy as np                                            # noqa: E402
import pandas as pd                                           # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.data_utils import normalize_well_name              # noqa: E402
from utils.hindcast_utils import hindcast_well, equilibrium_depth  # noqa: E402
from utils.warren_rain import warren_rain                     # noqa: E402
from utils.well_sets import open_set_wells                    # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.console_utils import banner, phase, done, info, saved, result  # noqa: E402

SCRIPT_ID = "48j"
SITE = config.RAIN_GAUGE_SITE
KEYED = config.RAIN_GAUGE_KEYED                               # src_id -> (key, printed name): the gauges the paper names
VAL = "01145"
N_BOOT = config.RAIN_GAUGE_N_BOOT


def load_script(fname, alias):
    spec = importlib.util.spec_from_file_location(alias, REPO / "src" / fname)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod


def km(lat, lon, lat0, lon0):
    a = np.radians(np.asarray(lat, float) - lat0)
    b = np.radians(np.asarray(lon, float) - lon0) * np.cos(np.radians(lat0))
    return 6371.0 * np.hypot(a, b)


def site_centre() -> tuple[float, float]:
    """Latitude and longitude of the middle (mean easting and northing) of the reference wells."""
    from pyproj import Transformer
    m = pd.read_csv(paths.INT_MASTER_DATA)
    e, n = (pd.to_numeric(m[c], errors="coerce").mean() for c in ("Easting", "Northing"))
    lon, lat = Transformer.from_crs(27700, 4326, always_xy=True).transform(e, n)
    return lat, lon


def year_draws(years, rng):
    u = np.unique(years)
    pos = {y: np.flatnonzero(years == y) for y in u}
    for _ in range(N_BOOT):
        yield np.concatenate([pos[y] for y in rng.choice(u, len(u))])


def loyo_error(target: np.ndarray, x: np.ndarray, years: np.ndarray) -> np.ndarray:
    """x scaled to the target's total with the scored year left out, less the target."""
    out = np.empty(len(x))
    for y in np.unique(years):
        m = years == y
        out[m] = x[m] * target[~m].sum() / x[~m].sum() - target[m]
    return out


def main() -> int:
    banner(SCRIPT_ID, "How far does the rain at the warren depart from RAF Valley's? (SQ-24)", version=__version__)
    rng = np.random.default_rng(config.RAIN_GAUGE_SEED)
    rr = ReportNumbers()
    paths.DIR_48J.mkdir(parents=True, exist_ok=True)

    phase(1, "The gauges, and each one's rain over RAF Valley's")
    s39 = load_script("39_ccw_hindcast.py", "_s39_for_48j")
    cl = s39.load_inputs()[2]
    v = (pd.read_csv(paths.INT_RAIN_RECORD, index_col=0, parse_dates=True)["valley_m"] * 1000.0).rename("valley")
    raw = pd.read_csv(paths.MIDAS_GAUGES_MONTHLY, dtype={"src_id": str}, parse_dates=["month"])
    raw["ok"] = (raw["days_read"] - raw["days_in_month"]).abs() <= 1
    G = raw[raw["ok"]].pivot(index="month", columns="src_id", values="rain_mm").reindex(v.index)
    st = pd.read_csv(paths.MIDAS_GAUGES_STATIONS, dtype={"src_id": str}).set_index("src_id")
    lat0, lon0 = site_centre()
    st["km_warren"] = km(st["lat"], st["lon"], lat0, lon0)
    rows = []
    for s in st.index:
        z = pd.concat([G[s], v], axis=1).dropna() if s in G else pd.DataFrame()
        if s == VAL or len(z) < config.RAIN_GAUGE_MIN_MONTHS:
            continue
        g, x, y = z[s].values, z["valley"].values, z.index.year.values
        b = [g[i].sum() / x[i].sum() for i in year_draws(y, rng)]
        rows.append(dict(src_id=s, station=st.loc[s, "station"], km_warren=st.loc[s, "km_warren"], height_m=st.loc[s, "height_m"], lat=st.loc[s, "lat"], lon=st.loc[s, "lon"],
                         first_year=z.index[0].year, last_year=z.index[-1].year, n_months=len(z), ratio=g.sum() / x.sum(), ratio_lo=np.percentile(b, 2.5), ratio_hi=np.percentile(b, 97.5),
                         r_monthly=np.corrcoef(g, x)[0, 1], mm_per_year=12 * g.mean(), valley_mm_per_year=12 * x.mean()))
    T = pd.DataFrame(rows).sort_values("km_warren").set_index("src_id")
    T.to_csv(paths.OUT_48J_GAUGES, float_format="%.5g"); saved(f"{paths.OUT_48J_GAUGES.name} ({len(T)} gauges)")
    rr.add("raingauge_n_gauges", len(T), unit="gauges", note=f"MIDAS Open daily gauges within 30 km with {config.RAIN_GAUGE_MIN_MONTHS} months or more shared with RAF Valley")
    rr.add("raingauge_valley_km", float(st.loc[VAL, "km_warren"]), unit="km", note="RAF Valley to the middle of the reference wells")
    for s, (k, nm) in KEYED.items():
        r = T.loc[s]
        for c, u in (("ratio", "ratio"), ("ratio_lo", "ratio"), ("ratio_hi", "ratio"), ("km_warren", "km"), ("n_months", "months"), ("r_monthly", "-"), ("first_year", "year"), ("last_year", "year")):
            rr.add(f"raingauge_{k}_{c}", r[c], unit=u, note=f"{nm}: {c}, months shared with RAF Valley (ratio: total over Valley's; interval 95%, whole years resampled)")
    low = T[T["height_m"] <= config.RAIN_GAUGE_LOW_M]
    rr.add("raingauge_n_low", len(low), unit="gauges", note=f"of those, at {config.RAIN_GAUGE_LOW_M:g} m OD or lower")
    rr.add("raingauge_low_ratio_min", float(low["ratio"].min()), unit="ratio", note=f"lowest ratio among them ({low['ratio'].idxmin()} {low.loc[low['ratio'].idxmin(), 'station']})")
    rr.add("raingauge_low_ratio_max", float(low["ratio"].max()), unit="ratio", note=f"highest ratio among them ({low.loc[low['ratio'].idxmax(), 'station']})")
    rr.add("raingauge_ratio_max", float(T["ratio"].max()), unit="ratio", note=f"highest ratio of all ({T.loc[T['ratio'].idxmax(), 'station']}, {T.loc[T['ratio'].idxmax(), 'height_m']} m)")
    P = []
    for s in T.index:
        for lab, (a, b) in config.RAIN_GAUGE_PERIODS.items():
            w = pd.concat([G[s], v], axis=1).loc[a:b]
            z = w.dropna()
            if len(z) >= config.RAIN_GAUGE_PERIOD_SHARE * len(w):
                P.append(dict(src_id=s, station=T.loc[s, "station"], km_warren=T.loc[s, "km_warren"], period=lab, n_months=len(z), ratio=z[s].sum() / z["valley"].sum()))
    P = pd.DataFrame(P)
    P["over_own_ratio"] = P["ratio"].values / T.loc[P["src_id"], "ratio"].values
    P.to_csv(paths.OUT_48J_PERIODS, index=False, float_format="%.5g"); saved(paths.OUT_48J_PERIODS.name)
    for lab, q in P.groupby("period"):
        key = lab.replace("-", "_")
        rr.add(f"raingauge_period_{key}_median", float(q["over_own_ratio"].median()), unit="ratio", note=f"{lab}: median over {len(q)} gauges of the period's ratio to Valley over the gauge's own ratio, all years (above 1: Valley caught less than usual)")
        rr.add(f"raingauge_period_{key}_n", len(q), unit="gauges", note="gauges behind it")
        rr.add(f"raingauge_period_{key}_n_above", int((q["over_own_ratio"] > 1).sum()), unit="gauges", note="of those, above 1")

    # The record that drives the models (utils/warren_rain.py): its two ratios, the interval of the total, and why the total stops in 1976.
    R = warren_rain(v / 1000.0)[1]
    z = pd.concat([G[SITE].loc[:config.WARREN_RAIN_TOTAL_END], v], axis=1).dropna()
    b = [z[SITE].values[i].sum() / z["valley"].values[i].sum() for i in year_draws(z.index.year.values, rng)]
    rr.add("raingauge_total_ratio", R["ratio_total"], unit="ratio", note=f"Newborough Forest's rain over RAF Valley's, {R['n_total']} months to {config.WARREN_RAIN_TOTAL_END[:4]}: the total of the warren's rain record")
    rr.add("raingauge_total_ratio_lo", float(np.percentile(b, 2.5)), unit="ratio", note="its 95% interval, whole years resampled")
    rr.add("raingauge_total_ratio_hi", float(np.percentile(b, 97.5)), unit="ratio", note="its 95% interval, whole years resampled")
    rr.add("raingauge_total_n_months", R["n_total"], unit="months", note="months behind it")
    rr.add("raingauge_timing_n_months", R["n_timing"], unit="months", note=f"months timed by Llanfaglan, {R['timing_first']:%B %Y} to {R['timing_last']:%B %Y}")
    late = {}
    for s in T.index:
        q = pd.concat([G[SITE], G[s]], axis=1).loc[:config.RAIN_GAUGE_SITE_END].dropna() if s != SITE else pd.DataFrame()
        a, c = q.loc[:config.WARREN_RAIN_TOTAL_END], q.loc[config.WARREN_RAIN_TOTAL_END:]
        if T.loc[s, "height_m"] <= config.RAIN_GAUGE_LOW_M and min(len(a), len(c)) >= config.RAIN_GAUGE_MIN_MONTHS:
            late[T.loc[s, "station"]] = (c[SITE].sum() / c[s].sum()) / (a[SITE].sum() / a[s].sum()) - 1
    late = pd.Series(late)
    rr.add("raingauge_site_late_n", len(late), unit="gauges", note=f"gauges at {config.RAIN_GAUGE_LOW_M:g} m OD or lower sharing {config.RAIN_GAUGE_MIN_MONTHS} months or more with Newborough Forest both before and after the end of {config.WARREN_RAIN_TOTAL_END[:4]}")
    rr.add("raingauge_site_late_n_low", int((late < 0).sum()), unit="gauges", note="of those, against which Newborough Forest reads lower after it than before")
    rr.add("raingauge_site_late_median_pct", float(100 * late.median()), unit="%", note="median change of Newborough Forest's rain against them")
    info("Newborough Forest after 1976 against its neighbours: " + ", ".join(f"{n} {100 * q:+.0f}%" for n, q in late.items()))
    # The two other records from Newborough, descriptive: Ranwell's nursery gauge (1950-53) and the author's weather station
    # (IANGLESE3, D-278; 2012-20, months with nine days in ten read).
    d = pd.read_csv(paths.WU_IANGLESE3, parse_dates=["date"])
    d = d[d["flag"] == "ok"].set_index("date")["precip_mm"].resample("MS").agg(["sum", "count"]).loc["2012":"2020"]
    e = pd.read_csv(paths.NEWBOROUGH_STATION_2000_08, parse_dates=["date"])
    e = e[e["flag"] == "ok"].set_index("date")["precip_mm"].resample("MS").agg(["sum", "count"]).loc[:"2007-12"]
    e = e["sum"][e["count"] >= config.RAIN_GAUGE_HOME_SHARE * e.index.days_in_month]
    q = pd.read_csv(paths.RANWELL_PARC_MAWR_RAIN, comment="#")
    q = pd.Series(q["rain_mm"].values, index=pd.to_datetime(dict(year=q["year"], month=q["month"], day=1)))
    for key, nm, g in (("home", "the author's weather station at Newborough village, 2012-20", d["sum"][d["count"] >= config.RAIN_GAUGE_HOME_SHARE * d.index.days_in_month]),
                       ("early", "the same station, on the same roof, October 2000 to December 2007", e),
                       ("ranwell", "Ranwell's gauge at Parc Mawr nursery, 1950-53", q)):
        z = pd.concat([g, v], axis=1, sort=True).dropna()
        g, x = z.iloc[:, 0].values, z["valley"].values
        b = [g[i].sum() / x[i].sum() for i in year_draws(z.index.year.values, rng)]
        for c, w in (("ratio", g.sum() / x.sum()), ("ratio_lo", np.percentile(b, 2.5)), ("ratio_hi", np.percentile(b, 97.5)), ("n_months", len(z)), ("r_monthly", np.corrcoef(g, x)[0, 1])):
            rr.add(f"raingauge_{key}_{c}", float(w), unit="months" if c == "n_months" else "ratio", note=f"{nm}, against RAF Valley (interval 95%, whole years resampled)")

    # The station against the two gauges the models have used, on the same months: whose months does Newborough follow?
    z = pd.concat([e.rename("h"), v, G["11423"].rename("l")], axis=1, sort=True).dropna()
    five = z[z.index.year == 2005]
    for key, col, nm in (("llanfaglan", "l", "Llanfaglan"), ("valley", "valley", "RAF Valley")):
        b = [z["h"].values[i].sum() / z[col].values[i].sum() for i in year_draws(z.index.year.values, rng)]
        for c, w, u in (("ratio", z["h"].sum() / z[col].sum(), "ratio"), ("ratio_lo", np.percentile(b, 2.5), "ratio"), ("ratio_hi", np.percentile(b, 97.5), "ratio"),
                        ("r_monthly", z["h"].corr(z[col]), "-"), ("2005_ratio", five["h"].sum() / five[col].sum(), "ratio")):
            rr.add(f"raingauge_early_v_{key}_{c}", float(w), unit=u, note=f"the station's months to 2007 against {nm}, the {len(z)} months all three hold ({len(five)} in 2005); interval 95%, whole years resampled")
    rr.add("raingauge_early_n_common", len(z), unit="months", note="months to 2007 the station, RAF Valley and Llanfaglan all hold")
    info(f"The station to 2007: {z['h'].sum() / z['l'].sum():.2f} of Llanfaglan and {z['h'].sum() / z['valley'].sum():.2f} of RAF Valley over {len(z)} months; in 2005 {five['h'].sum() / five['l'].sum():.2f} and {five['h'].sum() / five['valley'].sum():.2f}")

    phase(2, "Standing in for the warren: Newborough Forest, 1961-83")
    f = G[SITE].loc[:config.RAIN_GAUGE_SITE_END].dropna()
    X = G.assign(valley=v).loc[f.index]
    rows = []
    for s in ["valley", *[s for s in T.index if s != SITE]]:
        z = pd.DataFrame({"t": f, "x": X[s], "v": X["valley"]}).dropna()
        if len(z) < config.RAIN_GAUGE_STANDIN_MONTHS:
            continue
        y = z.index.year.values
        e, ev = loyo_error(z.t.values, z.x.values, y), loyo_error(z.t.values, z.v.values, y)
        rm, rv = np.sqrt((e ** 2).mean()), np.sqrt((ev ** 2).mean())
        d = [np.sqrt((e[i] ** 2).mean()) - np.sqrt((ev[i] ** 2).mean()) for i in year_draws(y, rng)]
        full = pd.Series(1, z.index).groupby(y).sum() == 12
        ye, yt = pd.Series(e).groupby(y).sum()[full.values], pd.Series(z.t.values).groupby(y).sum()[full.values]
        lo, hi = np.percentile(d, [2.5, 97.5])
        rows.append(dict(src_id=s, station="RAF Valley" if s == "valley" else T.loc[s, "station"], km_warren=st.loc[VAL, "km_warren"] if s == "valley" else T.loc[s, "km_warren"], n_months=len(z),
                         rmse_mm=rm, rmse_valley_same_months_mm=rv, difference_lo=lo, difference_hi=hi, better=bool(s != "valley" and rm <= (1 - config.RAIN_GAUGE_BETTER_BY) * rv and hi < 0),
                         r=np.corrcoef(z.t, z.x)[0, 1], n_full_years=int(full.sum()), year_rms_mm=float(np.sqrt((ye ** 2).mean())) if len(ye) else np.nan,
                         year_rms_pct=float(100 * np.sqrt(((ye / yt) ** 2).mean())) if len(ye) else np.nan, year_max_abs_mm=float(ye.abs().max()) if len(ye) else np.nan,
                         year_of_max=int(ye.abs().idxmax()) if len(ye) else 0))
    S = pd.DataFrame(rows).set_index("src_id")
    S.to_csv(paths.OUT_48J_STAND_INS, float_format="%.5g"); saved(paths.OUT_48J_STAND_INS.name)
    r = S.loc["valley"]
    for c, u, t in (("rmse_mm", "mm", "root-mean-square departure of a month at Newborough Forest from RAF Valley's scaled rain"), ("r", "-", "correlation of the months"), ("year_rms_mm", "mm", "the same of a full year's total"),
                    ("year_rms_pct", "%", "the same as a share of the year's rain"), ("year_max_abs_mm", "mm", "the largest of the full years, either way"), ("year_of_max", "year", "the year it fell in"),
                    ("n_months", "months", "months compared"), ("n_full_years", "years", "full years compared")):
        rr.add(f"raingauge_site_valley_{c}", r[c], unit=u, note=f"{t}, 1961-83, the scored year left out of the scale")
    rr.add("raingauge_site_mean_month_mm", float(f.mean()), unit="mm", note="mean month at Newborough Forest")
    o = S.drop(index="valley")
    rr.add("raingauge_standin_n_tried", len(o), unit="gauges", note=f"gauges sharing {config.RAIN_GAUGE_STANDIN_MONTHS} months or more with Newborough Forest")
    rr.add("raingauge_standin_n_better", int(o["better"].sum()), unit="gauges", note="of those, standing in for the warren better than RAF Valley by SQ-24's rule")
    rr.add("raingauge_standin_names", "; ".join(o[o["better"]].sort_values("rmse_mm")["station"]) or "none", unit="text", note="which")
    for s, (k, nm) in KEYED.items():
        if s in o.index:
            for c, u in (("rmse_mm", "mm"), ("rmse_valley_same_months_mm", "mm"), ("n_months", "months")):
                rr.add(f"raingauge_standin_{k}_{c}", o.loc[s, c], unit=u, note=f"{nm} standing in for Newborough Forest: {c}")

    phase(3, "What the choice of gauge is worth in water level, 1961-83")
    mb = s39.load_model_b()[0]
    ws = [w for w in open_set_wells() if w in mb]
    both = pd.concat([G[SITE], v], axis=1).loc[:config.RAIN_GAUGE_SITE_END].dropna()
    k = both[SITE].sum() / both["valley"].sum()
    # both runs at the total the coefficients were fitted to, so only the timing differs
    R = warren_rain(v / 1000.0)[1]["ratio_total"] / 1000.0
    c1 = cl.assign(P_m=v.reindex(cl.index) * R)
    c2 = cl.assign(P_m=(G[SITE].loc[:config.RAIN_GAUGE_SITE_END] / k).reindex(cl.index).fillna(v) * R)
    span = slice(f.index.min(), f.index.max())
    D = {}
    for w in ws:
        b, d = mb[w]
        h0 = equilibrium_depth(b, float(c1["P_m"].mean()), float(cl["PET"].mean()), drainage_datum=d)
        a, c = (hindcast_well(q, b, h0, cl.index.min(), cl.index.max(), 1.0, drainage_datum=d)[0] for q in (c1, c2))
        D[w] = (c - a).loc[span]
    D = pd.DataFrame(D)
    med = D.median(axis=1)
    yr = med.groupby(med.index.year).mean()
    pd.DataFrame({"month": med.index, "difference_m": med.values, "q25_m": D.quantile(.25, axis=1).values, "q75_m": D.quantile(.75, axis=1).values}).to_csv(paths.OUT_48J_LEVEL, index=False, float_format="%.5g")
    saved(paths.OUT_48J_LEVEL.name)
    rr.add("raingauge_level_rms_m", float(np.sqrt((D ** 2).mean()).median()), unit="m", note=f"median over {len(ws)} open-dune wells of the root-mean-square difference between the fitted-level run on Newborough Forest's rain and on RAF Valley's, both at the warren record's total, {span.start:%Y-%m}..{span.stop:%Y-%m}")
    rr.add("raingauge_level_max_month_m", float(med.abs().max()), unit="m", note=f"largest monthly difference of the median well ({med.abs().idxmax():%Y-%m}, {med[med.abs().idxmax()]:+.3f} m)")
    rr.add("raingauge_level_max_year_m", float(yr.abs().max()), unit="m", note=f"largest yearly mean difference ({yr.abs().idxmax()}, {yr[yr.abs().idxmax()]:+.3f} m)")
    rr.add("raingauge_level_max_year", int(yr.abs().idxmax()), unit="year", note="the year it fell in")
    rr.add("raingauge_level_n_wells", len(ws), unit="wells", note="open-dune wells run")

    phase(4, "Figure and report numbers")
    Y = []
    for s, (key, nm) in KEYED.items():
        z = pd.concat([G[s] / T.loc[s, "ratio"], v], axis=1).dropna()
        for y, q in z.groupby(z.index.year):
            if len(q) >= config.RAIN_GAUGE_YEAR_MONTHS:
                Y.append(dict(gauge=key, station=nm, year=y, n_months=len(q), scaled_mm=q[s].sum(), valley_mm=q["valley"].sum(), departure_mm=q[s].sum() - q["valley"].sum(), departure_pct=100 * (q[s].sum() / q["valley"].sum() - 1)))
    Y = pd.DataFrame(Y)
    Y.to_csv(paths.OUT_48J_YEARLY, index=False, float_format="%.5g"); saved(paths.OUT_48J_YEARLY.name)
    plot(T, st, Y, lat0, lon0)
    saved(paths.OUT_48J_FIG.name)
    rr.save(paths.OUT_48J_REPORT_NUMBERS); saved(f"{paths.OUT_48J_REPORT_NUMBERS.name} ({len(rr.rows)} rows)")
    result("ratio", ", ".join(f"{nm} {T.loc[s, 'ratio']:.2f}" for s, (_k, nm) in KEYED.items()))
    result("Newborough Forest against Valley", f"month {r.rmse_mm:.1f} mm, year {r.year_rms_mm:.0f} mm ({r.year_rms_pct:.1f}%); better stand-ins: {int(o['better'].sum())} of {len(o)}")
    result("in water level", f"rms {np.sqrt((D ** 2).mean()).median():.3f} m, largest year {yr[yr.abs().idxmax()]:+.3f} m in {yr.abs().idxmax()}")
    done(SCRIPT_ID)
    return 0


def plot(T, st, Y, lat0, lon0) -> None:
    import matplotlib.pyplot as plt
    import matplotlib.patheffects as pe
    from matplotlib.ticker import FuncFormatter
    apply_house_style()
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.6, 8.4), gridspec_kw={"height_ratios": [1.25, 1]})
    c = np.cos(np.radians(lat0)) * 111.2
    x, y = (T["lon"] - lon0) * c, (T["lat"] - lat0) * 111.2
    for seg in json.loads(paths.COAST_NW_WALES.read_text())["features"][0]["geometry"]["coordinates"]:
        q = np.array(seg)
        a.plot((q[:, 0] - lon0) * c, (q[:, 1] - lat0) * 111.2, "-", color="#8a9aa5", lw=0.8, zorder=1)
    halo = [pe.withStroke(linewidth=2.2, foreground="white")]
    sc = a.scatter(x, y, c=T["ratio"].clip(upper=2.0), cmap="viridis_r", s=26 + 0.1 * T["n_months"], vmin=1.0, vmax=2.0, edgecolor="#333333", lw=0.4, zorder=3)
    a.plot((st.loc[VAL, "lon"] - lon0) * c, (st.loc[VAL, "lat"] - lat0) * 111.2, "*", ms=13, color="#c23b22", zorder=4)
    a.annotate("RAF Valley (1)", ((st.loc[VAL, "lon"] - lon0) * c, (st.loc[VAL, "lat"] - lat0) * 111.2), xytext=(-8, -3), textcoords="offset points", fontsize=7.5, ha="right", path_effects=halo)
    a.plot(0, 0, "+", ms=11, mew=1.6, color="#c23b22", zorder=4)
    a.annotate("middle of the wells", (0, 0), xytext=(-6, -11), textcoords="offset points", fontsize=7.5, ha="right", path_effects=halo)
    for s, (_k, nm) in KEYED.items():
        if _k == "bangor_town":
            continue                                              # beside Bangor's other gauge; in the table
        left = _k in ("newborough", "llanfaglan")
        a.annotate(f"{nm} ({T.loc[s, 'ratio']:.2f})", (x[s], y[s]), xytext=(-8 if left else 7, {"newborough": -4, "llanfaglan": -9}.get(_k, 5)), textcoords="offset points", fontsize=7.5, ha="right" if left else "left", path_effects=halo, zorder=5)
    for n in (60, 240, 720):                                      # the circle sizes, in years of shared record
        a.scatter([], [], s=26 + 0.1 * n, color="#d5dbe0", edgecolor="#333333", lw=0.4, label=f"{n // 12} years")
    a.legend(title="record shared with Valley", title_fontsize=7.2, fontsize=7.2, loc="upper right", framealpha=0.9)
    a.set_xlim(-33, 33); a.set_ylim(-33, 33)
    a.set_aspect("equal"); a.set_xlabel("km east", fontsize=8.5); a.set_ylabel("km north", fontsize=8.5)
    a.xaxis.set_major_formatter(FuncFormatter(lambda q, _p: f"{q:g}".replace("-", "\u2212"))); a.yaxis.set_major_formatter(a.xaxis.get_major_formatter())
    cb = fig.colorbar(sc, ax=a, shrink=0.85, extend="max"); cb.set_label("rain over RAF Valley's", fontsize=8.5); cb.ax.tick_params(labelsize=7.5)
    a.set_title("(a) Rain gauges within 30 km", fontsize=9.5, loc="left")
    col = {"newborough": "#c23b22", "bangor": "#7a5aa6", "cefni": "#d08a1d", "llanfaglan": "#1f7a4d"}
    for k, co in col.items():
        q = Y[Y["gauge"] == k].set_index("year")["departure_pct"]
        q = q.reindex(range(q.index.min(), q.index.max() + 1))
        b.plot(q.index, q.values, "o-", ms=2.8, lw=1.8 if k == "newborough" else 1.0, color=co, label=Y[Y["gauge"] == k]["station"].iloc[0])
    b.axhline(0, color="#333333", lw=0.8)
    b.set_ylabel("year's rain less RAF Valley's (%)\nafter scaling to the same total", fontsize=8.5)
    b.yaxis.set_major_formatter(a.xaxis.get_major_formatter())
    b.set_title("(b) Years the gauges departed from RAF Valley", fontsize=9.5, loc="left")
    b.legend(fontsize=8, ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1))
    for q in (a, b):
        q.tick_params(labelsize=8)
    fig.tight_layout()
    render_figure(fig, paths.OUT_48J_FIG)
    plt.close(fig)


if __name__ == "__main__":
    raise SystemExit(main())
