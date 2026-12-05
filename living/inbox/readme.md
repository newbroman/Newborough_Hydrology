Drop this month's files here. Everything in this directory is gitignored: these
are the month's inputs, read in place, not part of either repository.

| file | where it comes from | read by |
|---|---|---|
| `valleydata.txt` | Met Office, RAF Valley station data — `./run_report.sh update` fetches it | `newborough_report.py --valley` |
| `weather-history-<YYYY>-<MM>-01_<STATION>.csv`, `WU_<STATION>_<YYYY>-<MM>.png`, `wu_stations_<YYYY>-<MM>.txt` | `living/wu_stations.py` (since 2026-12-05): the month's two nearest complete WU stations, a screenshot of each, and the chosen pair | `newborough_report.py` finds the CSVs itself (`find_wu_export`); `run_report.sh` reads the pair |
| `well-levels-<date>.csv`, `well-gps-<date>.csv`, `well-track-<date>.gpx` | the Well Logger app, that round | `intake_monthly.py` |

## The Weather Underground exports

**2026-12-05:** the stations are now **IANGLESE8** (Llangristiolus, 8.9 km) and **IGAERW3** (Gaerwen,
9.7 km), and WU's Export CSV is now Premium-only. From December 2026 `living/wu_stations.py` chooses the
month's pair and writes the files here. See MONTHLY_ROUTINE, Job 1. What follows is the route until then.

Two stations were configured — **IBODOR4** (Rhianfa, 6.6 km) and **IHOLYH29**
(Capel Gwyn, 14.2 km). Open each station's table view for the month, click
**Export CSV**, and **add the station to the filename**:

    weather-history-2026-10-01.csv   ->   weather-history-2026-10-01_IBODOR4.csv

That rename is not tidiness. WU's download carries **neither the station nor the
year inside it** — its `Time` column is a bare `10/1` — so both stations' exports
for one month arrive under the same name with nothing in either file to tell them
apart. The report reads `Precip. Accum.`, never `Precip. Rate` (Rate is the day's
peak, and taking it over-reported October 2026 by 64%).

`wu_<STATION>_<YYYY-MM>.csv` works too, and so does any `.csv` whose name carries
both the station and `YYYY-MM`. Two candidates for one station-month are
**refused**, not guessed — name one properly, or pass `--wu_csv`.
