"""
warren_rain.py - the rain record the models are driven by: Llanfaglan's months, Newborough's total, RAF Valley elsewhere.

Decided by Martin Hollingham, 2026-12-30 (NRG coordinator thread): Llanfaglan's rainfall throughout the corpus, and the RAF Valley
record corrected where Llanfaglan has none, so that the hindcasts keep a forcing. Three records enter:

  RAF Valley (16 km)         monthly, December 1930 on: every month
  Llanfaglan (6 km)          MIDAS Open 11423, whole months July 1991 on: the months the site's rain is timed by
  Newborough Forest (3 km)   MIDAS Open 11446, 1961-76, the longest record on the warren: the total. It was read to
                             1983, but from 1977 it reads 5 to 16% lower against every neighbour, so the later years are left out

A gauge's ratio to Valley is its rain over Valley's, summed over the months both hold. A month Llanfaglan holds is its rain times
Newborough's ratio over Llanfaglan's; any other month is Valley's rain times Newborough's ratio. One ratio for all months does as well as
one for each month or season (scored with the year left out: question register, SQ-24). Before July 1991 the correction sets how much it
rained, not which months were wet. Evapotranspiration is RAF Valley's throughout and is not touched here.
"""
from __future__ import annotations

__version__ = "1.0.0"  # 2026-12-30 (SQ-25). First issue.

import pandas as pd

from utils import config, paths


def gauge_months(src_id: str, index: pd.DatetimeIndex) -> pd.Series:
    """A MIDAS gauge's whole months (m), on the given month-start index; a month not read to within a day is missing."""
    g = pd.read_csv(paths.MIDAS_GAUGES_MONTHLY, dtype={"src_id": str}, parse_dates=["month"])
    g = g[(g["src_id"] == src_id) & ((g["days_read"] - g["days_in_month"]).abs() <= 1)]
    return g.set_index("month")["rain_mm"].reindex(index) / 1000.0


def ratio(gauge: pd.Series, valley: pd.Series) -> float:
    z = pd.concat([gauge, valley], axis=1).dropna()
    return float(z.iloc[:, 0].sum() / z.iloc[:, 1].sum())


def warren_rain(valley: pd.Series) -> tuple[pd.DataFrame, dict]:
    """valley: RAF Valley's monthly rain (m). Returns the table (valley_m, gauge_m, P_m, source) and the ratios behind it."""
    if not valley.index.equals(valley.index.to_period("M").to_timestamp()):
        raise ValueError("warren_rain: the climate index is not month starts")
    timing, total = (gauge_months(s, valley.index) for s in (config.WARREN_RAIN_TIMING, config.WARREN_RAIN_TOTAL))
    total = total.loc[:config.WARREN_RAIN_TOTAL_END].reindex(valley.index)
    kt, ks = ratio(timing, valley), ratio(total, valley)
    p = (timing * ks / kt).fillna(valley * ks)
    src = pd.Series("RAF Valley, corrected", index=valley.index).where(timing.isna(), "Llanfaglan").where(p.notna(), "missing")
    own = timing.dropna().index
    return (pd.DataFrame({"valley_m": valley, "gauge_m": timing, "P_m": p, "source": src}),
            {"ratio_timing": kt, "ratio_total": ks, "n_timing": len(own), "timing_first": own.min(), "timing_last": own.max(),
             "n_total": int(pd.concat([total, valley], axis=1).dropna().shape[0])})
