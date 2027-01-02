"""
48q_ranwell_rain.py - Ranwell's seasons of 1951-53 on his own gauge's rain
==========================================================================

A step of its own (CLAUDE.md section 1). SQ-36. Martin, NRG coordinator thread, 2026-12-31: 16:06 UTC "why aren't we using Ranwell's rainfall
records? If not a corrected RAF value from the Llanfaglan rain gauge"; 16:10 UTC "Yes, add the Ranwell rainfall check".

METHOD
  Script 44's pairings, balance-level coefficients (Script 03), start and scoring, with only the rain changed. The fixed floors are fitted
  here as Script 44 fits its mean-high-water form, at config.PAPER_M_FLOOR_M and at each well's depth to mean high water. Rain records:
    warren         the record every model runs on (RAF Valley's months, scaled, before July 1991)
    parcmawr       Ranwell's gauge at Parc Mawr nursery, January 1950 to December 1953, as read off his printed bars; warren elsewhere
    parcmawr_scaled  the same, scaled to the warren record's total over those months
    valley_monthly RAF Valley's months before Llanfaglan's first, each calendar month scaled by its own ratio over the months Llanfaglan holds
  Coefficients are fitted on the modern record and are the same on every rain.

LIMITS
  Added after a trial had shown the result, so it is a check and not a blind test. His rain is 48 months read off a printed chart, and nothing here
  can say whether its drift against RAF Valley's is local weather, the gauge or the chart. The run-up before 1950 is the warren record's.

READS   01_climate.csv, 01_rain_record.csv, 01_wells_clean.csv, 01_locations.csv, 03_16 (balance-level coefficients), 43_01, 43_07, 44_04,
        44_report_numbers.csv, data/ranwell_1951_53_water_levels.csv, data/ranwell_1950_53_parc_mawr_rain.csv
OUTPUTS (outputs/48q_ranwell_rain/, paths.DIR_48Q; --out writes elsewhere, for a trial)
  48q_01_scores_per_pairing.csv, 48q_02_gauges_by_year.csv, 48q_report_numbers.csv (ranwellrain_*)
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-31 (changelog 2026-12-31j; D-400): the text it writes says "fitted level", not "balance level"; earlier: Hollingham (2026) - 2026-12-31 (changelog 2026-12-31g; SQ-36; Martin, NRG coordinator thread, 16:06 and 16:10 UTC). First issue.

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

SCRIPT_ID = "48q"
FORMS = {"B": "fitted-level model", "A": f"fixed-floor model at {config.PAPER_M_FLOOR_M:.1f} m", "MHW": "fixed-floor model at mean high water"}
RAINS = {"warren": "the warren record", "parcmawr": "Ranwell's gauge at Parc Mawr, as read", "parcmawr_scaled": "Ranwell's gauge, scaled to the warren record's total",
         "valley_monthly": "RAF Valley's, each calendar month corrected by Llanfaglan's ratio"}
STILL = 5e-4                                                  # the warren runs must repeat Script 44's to rounding


def script_44():
    spec = importlib.util.spec_from_file_location("_s44_for_48q", REPO / "src" / "44_ranwell_hindcast.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def rains(cl: pd.DataFrame) -> tuple[dict, pd.DataFrame, pd.Series]:
    """The monthly rain (m) of each run, his gauge beside RAF Valley's by year, and the calendar-month ratios."""
    rec = pd.read_csv(paths.INT_RAIN_RECORD, index_col=0, parse_dates=True).reindex(cl.index)
    q = pd.read_csv(paths.RANWELL_PARC_MAWR_RAIN)
    q = pd.Series(q["rain_mm"].values / 1000.0, index=pd.to_datetime(dict(year=q["year"], month=q["month"], day=1)))
    if not q.index.isin(cl.index).all():
        raise SystemExit("48q: a month of Ranwell's rain is outside the climate record")
    P = cl["P_m"]
    out = {"warren": P, "parcmawr": P.copy(), "parcmawr_scaled": P.copy(), "valley_monthly": P.copy()}
    out["parcmawr"].loc[q.index] = q
    out["parcmawr_scaled"].loc[q.index] = q * float(P.loc[q.index].sum() / q.sum())
    held = rec["gauge_m"].notna() & rec["valley_m"].notna()
    by = rec[held].groupby(rec.index[held].month)[["P_m", "valley_m"]].sum()
    k = by["P_m"] / by["valley_m"]
    before = cl.index[(cl.index < rec.index[held][0]) & rec["valley_m"].notna().values]
    out["valley_monthly"].loc[before] = rec.loc[before, "valley_m"].values * k.reindex(before.month).values
    y = pd.DataFrame({"parc_mawr_mm": q * 1000.0, "raf_valley_mm": rec["valley_m"].reindex(q.index) * 1000.0})
    r = float(y.corr().iloc[0, 1])
    y = y.groupby(y.index.year).sum()
    y.loc["all"] = y.sum()
    y["ratio"] = y["parc_mawr_mm"] / y["raf_valley_mm"]
    y["printed_total_mm"] = pd.Series({**config.RANWELL_PRINTED_ANNUAL_MM, "all": sum(config.RANWELL_PRINTED_ANNUAL_MM.values())})
    y["bars_over_printed"] = y["parc_mawr_mm"] / y["printed_total_mm"]
    y.attrs["r"] = r
    return out, y, k


def main(out: str | None = None) -> int:
    banner(SCRIPT_ID, "Ranwell's seasons on his own gauge's rain (SQ-36)", __version__)
    out = Path(out) if out else paths.DIR_48Q
    out.mkdir(parents=True, exist_ok=True)
    s44 = script_44()
    lv, _rg, _pm, sites, wb, _diag, cl, _md, loc, wc = s44.load_inputs()
    ms = s44.modern_surface(wc, loc, wb)
    ms.index = [normalize_well_name(w) for w in ms.index]
    sites = sites.set_index("site_no")
    lv["month"] = lv["date"].dt.to_period("M")
    mets = pd.read_csv(paths.OUT_44_METRICS)
    b = pd.read_csv(paths.OUT_03_MODEL_B_PERSISTENCE)
    b = b[b["level"] == "well"].assign(w=lambda d: d["well"].map(normalize_well_name)).set_index("w")
    mhw = s44.mhw_level()
    open_w = set(open_set_wells()) | {normalize_well_name(w) for w in config.OPEN_SET_RANWELL_KEEP}

    phase(1, "The rain")
    R, Y, k = rains(cl)
    Y.rename_axis("year").to_csv(out / paths.OUT_48Q_YEARS.name, float_format="%.5g")

    phase(2, "The runs")
    obs = lv.groupby(["site_no", "month"])["level_m_od"].mean()             # as Script 44 forms it
    rows = []
    for p in mets.itertuples():
        w, s, c = normalize_well_name(p.well), int(p.site_no), ms.loc[normalize_well_name(p.well)]
        ground, h0, top = float(c["ground_m"]), float(c["level_m_od"] - c["ground_m"]), float(sites.loc[s, "height_m_od"])
        h = pd.to_numeric(wc[s44._norm(p.well)], errors="coerce").dropna()
        r = b.loc[w]
        fits = {"B": ((r["beta_1_B"], r["beta_2_B"], r["beta_3_B"]), float(r["drainage_datum_m"] - r["alpha_B"] / r["beta_3_B"]))}
        for form, d in (("A", config.PAPER_M_FLOOR_M), ("MHW", ground - mhw)):
            f = s44.fixed_floor_fit(h, cl, s44._norm(p.well), d)
            if f is not None and f["beta_3_drainage"] > 0:
                fits[form] = (tuple(float(f[x]) for x in s44.BETA_COLS), float(d))
        for rain, P in R.items():
            forc = cl.assign(P_m=P)
            for form, (betas, d) in fits.items():
                run = s44.hindcast_series(forc, betas, h0, drainage_datum=d)
                mid = (run + run.shift(1)) / 2 + ground
                mid.index = mid.index.to_period("M")
                m = s44.compare(obs.loc[s], mid, top)
                rows.append(dict(rain=rain, site_no=s, well=w, headline=bool(p.headline), open_ground=w in open_w, model=form,
                                 n=m["n"], r=m["r"], nse_after_offset=m["nse_after_offset"], offset_m=m["offset_m"]))
    T = pd.DataFrame(rows)
    q = T[(T["rain"] == "warren")].pivot(index=["site_no", "well"], columns="model", values="nse_after_offset")
    for form, col in (("B", "nse_after_offset_modelB"), ("MHW", "nse_after_offset_mhw")):
        ref = mets.assign(w=mets["well"].map(normalize_well_name)).set_index(["site_no", "w"])[col]
        gap = float((q[form] - ref.reindex(q.index)).abs().max())
        if not gap <= STILL:
            raise SystemExit(f"48q: on the warren record {FORMS[form]} does not repeat Script 44 (largest gap {gap:.4f})")
    T.to_csv(out / paths.OUT_48Q_PAIRS.name, index=False, float_format="%.5g")

    phase(3, "The scores, rain beside rain")
    rr = ReportNumbers()
    for rain, name in RAINS.items():
        for form, lab in FORMS.items():
            t = T[(T["rain"] == rain) & (T["model"] == form)]
            for key, g, what in (("headline", t[t["headline"]], "the nearest pairing at each site"), ("open", t[t["open_ground"]], "the same-basin pairings with open-ground wells")):
                rr.add(f"ranwellrain_{rain}_{key}_{form}_nse", float(g["nse_after_offset"].median()), unit="-", note=f"{lab}, {name}: median NSE after each run's mean offset is removed, {what}, n {len(g)}")
        z = T[(T["rain"] == rain) & T["open_ground"]].pivot(index=["site_no", "well"], columns="model", values="nse_after_offset")
        rr.add(f"ranwellrain_{rain}_open_n_B_leads", int(((z["B"] > z["A"]) & (z["B"] > z["MHW"])).sum()), unit="pairings", note=f"open-ground pairings where the fitted-level model scores above both fixed floors, {name}, of {len(z)}")
        result(name, "; ".join(f"{FORMS[f]} " + " / ".join(f"{T[(T['rain'] == rain) & (T['model'] == f) & T[c]]['nse_after_offset'].median():.2f}" for c in ("headline", "open_ground")) for f in FORMS))
    for y, v in Y.iterrows():
        rr.add(f"ranwellrain_ratio_{y}", float(v["ratio"]), unit="ratio", note=f"Ranwell's gauge over RAF Valley's as published, {'1950 to 1953' if y == 'all' else y}")
        rr.add(f"ranwellrain_bars_over_printed_{y}", float(v["bars_over_printed"]), unit="ratio", note=f"the values read off his bars over his printed total, {'1950 to 1953' if y == 'all' else y}")
    rr.add("ranwellrain_r", Y.attrs["r"], unit="-", note="correlation of the two gauges' months, 1950 to 1953")
    rr.add("ranwellrain_month_ratio_min", float(k.min()), unit="ratio", note=f"smallest calendar-month correction of RAF Valley's rain (month {int(k.idxmin())})")
    rr.add("ranwellrain_month_ratio_max", float(k.max()), unit="ratio", note=f"largest calendar-month correction (month {int(k.idxmax())})")
    rr.save(out / paths.OUT_48Q_REPORT_NUMBERS.name)
    saved(f"{out.name}: 2 tables, report numbers")
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
