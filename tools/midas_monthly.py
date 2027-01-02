#!/usr/bin/env python3
"""midas_monthly.py - monthly rain of many MIDAS Open gauges, from the daily files as CEDA serves them.

The daily files of the gauges near the warren are about 1,700 (SQ-24), too many to commit, so this reduces them to two
tables that Script 01's rain record and Scripts 48j and 48k read:

  data/midas_rain/gauges_monthly_v202607.csv    src_id, month, rain_mm, days_read, days_in_month
  data/midas_rain/gauges_stations_v202607.csv   src_id, name, place, lat, lon, height, first and last year read

A reading belongs to the day the rain fell (the day before ob_date); a total over several days counts in the month it ends
in; the latest version of a reading wins. Nothing is filled or dropped here: a month is judged whole by its reader, from
days_read. Run once per download:

  python3 tools/midas_monthly.py <folder of the daily files> <station-metadata.csv>
"""
from __future__ import annotations

__version__ = "1.0.0"  # 2026-12-30 (SQ-24). First issue.

import csv
import sys
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from utils.midas_rain import _read_one          # noqa: E402

OUT = REPO / "data" / "midas_rain"


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 2
    meta = {r[0]: r for r in csv.reader(open(sys.argv[2], encoding="utf-8", errors="replace")) if len(r) > 9}
    rows, st = [], []
    for d in sorted(p for p in Path(sys.argv[1]).iterdir() if p.is_dir() and p.name[:5].isdigit()):
        files = [_read_one(p) for p in sorted(d.glob("*_qcv-1_*.csv"))]
        files = [f for f in files if len(f)]
        if not files:
            continue
        x = pd.concat(files)
        x["ob_date"] = pd.to_datetime(x["ob_date"])
        x = x.dropna(subset=["prcp_amt"]).sort_values(["ob_date", "version_num"]).drop_duplicates("ob_date", keep="last")
        m = (x["ob_date"] - pd.Timedelta(days=1)).dt.to_period("M")
        g = x.groupby(m).agg(rain_mm=("prcp_amt", "sum"), days_read=("ob_day_cnt", "sum"))
        s, r = d.name[:5], meta[d.name[:5]]
        for p, v in g.iterrows():
            rows.append((s, str(p), round(v.rain_mm, 1), int(v.days_read), p.days_in_month))
        st.append((s, r[1], r[2], float(r[5]), float(r[6]), int(r[7]), g.index.min().year, g.index.max().year))
    pd.DataFrame(rows, columns=["src_id", "month", "rain_mm", "days_read", "days_in_month"]).to_csv(OUT / "gauges_monthly_v202607.csv", index=False)
    pd.DataFrame(st, columns=["src_id", "station", "folder", "lat", "lon", "height_m", "first_year", "last_year"]).to_csv(OUT / "gauges_stations_v202607.csv", index=False)
    print(f"{len(st)} gauges, {len(rows)} months")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
