"""
48p_test_period_weather.py - The weather of the periods the forecasts are tested on
===================================================================================

A step of its own (CLAUDE.md section 1). Martin, NRG coordinator thread, 2026-12-31: 14:05 UTC "The results section, shouldn't it really start
with a breakdown of the results found for the weather records?"; 14:09 UTC "Include your breakdown of the weather there and the 2 new graphs."

METHOD
  Forcing: Script 01's climate record (the warren rain record and Thornthwaite PET), the series every model is run on.
  A period's yearly figures are sums of its twelve calendar-month means, so a period that starts or ends inside a year is not weighted
  towards the months it holds more of. Winter is config.WEATHER_WINTER_MONTHS and summer config.WEATHER_SUMMER_MONTHS.
  Single years: complete calendar years only; a year with a month missing is left out of the ranks, the trends and the figure.
  Trends: ordinary least squares of the yearly totals on the year.

LIMITS
  Description, not a test: no model is run and no verdict is drawn. Before July 1991 the rain is RAF Valley's, scaled, so the early periods
  carry one distant gauge's timing. The trends' p-values take the years as independent.

READS   01_climate.csv
OUTPUTS (outputs/48p_test_period_weather/, paths.DIR_48P; --out writes elsewhere, for a trial)
  48p_01_periods.csv, 48p_02_years.csv, 48p_03_weather.png, 48p_report_numbers.csv (weather_*)
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) - 2026-12-31 (changelog 2026-12-31e; Martin, NRG coordinator thread, 14:05 and 14:09 UTC). First issue.

import argparse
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
from scipy.stats import linregress                            # noqa: E402

from utils import config, paths                               # noqa: E402
from utils.console_utils import banner, done, saved, result   # noqa: E402
from utils.render_utils import apply_house_style, render_figure  # noqa: E402
from utils.report_numbers_utils import ReportNumbers          # noqa: E402

SCRIPT_ID = "48p"
WET, DRY = "#2b6cb0", "#a6611a"
COLS = {"rain": "rainfall", "pet": "PET", "balance": "rainfall less PET", "winter_rain": "winter rainfall", "summer_rain": "summer rainfall",
        "summer_pet": "summer PET", "summer_balance": "summer rainfall less PET"}


def load() -> pd.DataFrame:
    c = pd.read_csv(paths.INT_CLIMATE, parse_dates=["Date"]).set_index("Date")
    d = pd.DataFrame({"rain": c["P_m"] * 1000.0, "pet": c["PET"] * 1000.0})
    d["balance"] = d["rain"] - d["pet"]
    return d


def yearly(d: pd.DataFrame) -> dict:
    m = d.groupby(d.index.month).mean()
    if len(m) != 12:
        raise SystemExit("a period without all twelve calendar months")
    w, s = m.loc[list(config.WEATHER_WINTER_MONTHS)], m.loc[list(config.WEATHER_SUMMER_MONTHS)]
    return {"n_months": len(d), **m.sum().to_dict(), "winter_rain": w["rain"].sum(), "summer_rain": s["rain"].sum(),
            "summer_pet": s["pet"].sum(), "summer_balance": s["balance"].sum()}


def figure(y: pd.DataFrame, out: Path) -> None:
    apply_house_style()
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 5.0), sharex=True)
    for ax, col, t in ((axes[0], "balance", "(a) Whole year"), (axes[1], "summer_balance", "(b) May to September")):
        v = y[col]
        m, lo, hi = v.mean(), v.min(), v.max()
        for key, (lab, a, b, colour) in config.WEATHER_PERIODS.items():
            x0, x1 = pd.Period(a, "M"), pd.Period(b, "M")
            f0, f1 = x0.year + (x0.month - 1) / 12 - 0.5, x1.year + x1.month / 12 - 0.5     # a year's bar is centred on the year
            ax.axvspan(f0, f1, color=colour, alpha=0.45, lw=0, zorder=0)
            full = v[(v.index >= x0.year) & (v.index <= x1.year)]
            ax.plot([f0, f1], [full.mean()] * 2, color="black", lw=2.2, zorder=5, solid_capstyle="butt")
            if ax is axes[0]:
                ax.annotate(lab.replace("\u2013", "\u2013\n"), ((f0 + f1) / 2, 1.02), xycoords=("data", "axes fraction"), ha="center", va="bottom", fontsize=8)
        ax.bar(v.index, v - m, bottom=m, width=0.8, color=np.where(v >= m, WET, DRY), zorder=3)
        ax.axhline(m, color="black", lw=0.8, zorder=4)
        pad = 0.06 * (hi - lo)
        ax.set_ylim(lo - pad, hi + 2.2 * pad)
        ax.text(0.01, 0.97, t, transform=ax.transAxes, va="top", fontsize=9)
        ax.set_ylabel("rainfall less PET (mm)", fontsize=8.5)
        ax.yaxis.set_major_formatter(lambda q, _p: f"{q:g}".replace("-", "\u2212"))
        ax.tick_params(labelsize=8)
    axes[0].set_xlim(1930, 2026.7)
    fig.tight_layout()
    render_figure(fig, out / paths.OUT_48P_FIG.name)
    plt.close(fig)


def main(out: str | None = None) -> int:
    banner(SCRIPT_ID, "The weather of the periods the forecasts are tested on", __version__)
    out = Path(out) if out else paths.DIR_48P
    out.mkdir(parents=True, exist_ok=True)
    d = load()
    rows = [{"key": k, "period": lab, "first_month": a, "last_month": b, **yearly(d.loc[a:b])} for k, (lab, a, b, _c) in config.WEATHER_PERIODS.items()]
    rows.append({"key": "record", "period": "whole record", "first_month": f"{d.index[0]:%Y-%m}", "last_month": f"{d.index[-1]:%Y-%m}", **yearly(d)})
    per = pd.DataFrame(rows)
    per.to_csv(out / paths.OUT_48P_PERIODS.name, index=False)

    g = d.groupby(d.index.year)
    y = g.sum()
    ok = (g.count().min(axis=1) == 12)
    summer = d[d.index.month.isin(config.WEATHER_SUMMER_MONTHS)]
    y["summer_balance"] = summer.groupby(summer.index.year)["balance"].sum()
    y = y[ok]
    y["balance_rank_driest"] = y["balance"].rank().astype(int)
    y["summer_balance_rank_driest"] = y["summer_balance"].rank().astype(int)
    y.rename_axis("year").to_csv(out / paths.OUT_48P_YEARS.name)
    figure(y, out)

    rpt = ReportNumbers()
    for r in rows:
        for c, lab in COLS.items():
            rpt.add(f"weather_{r['key']}_{c}_mm", float(r[c]), unit="mm/yr", note=f"{lab}, {r['period']} ({r['first_month']} to {r['last_month']}), sum of the twelve calendar-month means")
    rec = rows[-1]
    for r in rows[:-1]:
        rpt.add(f"weather_{r['key']}_balance_less_record_mm", float(r["balance"] - rec["balance"]), unit="mm/yr", note=f"{r['period']} less the whole record")
    rpt.add("weather_n_years", int(len(y)), unit="years", note=f"complete calendar years, {y.index[0]} to {y.index[-1]}")
    for tag, i in (("driest", y["balance"].idxmin()), ("wettest", y["balance"].idxmax())):
        rpt.add(f"weather_{tag}_year", int(i), note="calendar year, rainfall less PET")
        rpt.add(f"weather_{tag}_year_balance_mm", float(y.loc[i, "balance"]), unit="mm", note="rainfall less PET that year")
    for c in ("rain", "pet", "balance"):
        f = linregress(y.index, y[c])
        rpt.add(f"weather_trend_{c}_mm_decade", float(f.slope * 10), unit="mm/decade", note=f"least squares, {len(y)} complete years")
        rpt.add(f"weather_trend_{c}_p", float(f.pvalue), note="two-sided p, years taken as independent")
    n = config.WEATHER_DRIEST_SUMMERS_N
    lab, a, b, _c = config.WEATHER_PERIODS["ccw"]
    top = sorted(int(i) for i in y.index[y["summer_balance_rank_driest"] <= n])
    hit = [i for i in top if int(a[:4]) <= i <= int(b[:4])]
    rpt.add("weather_ccw_driest_summers_n", len(hit), unit="years", note=f"of the {n} driest summers (rainfall less PET) in the complete years, those in {lab}: {', '.join(map(str, hit))}; all: {', '.join(map(str, top))}")
    rpt.save(out / paths.OUT_48P_REPORT_NUMBERS.name)
    saved(f"{out.name}: 2 tables, 1 figure, report numbers")
    result("weather", "; ".join(f"{r['period']} {r['balance']:.0f} mm/yr" for r in rows))
    done(SCRIPT_ID)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--out", help="write here instead of outputs/ (a trial)")
    raise SystemExit(main(ap.parse_args().out))
