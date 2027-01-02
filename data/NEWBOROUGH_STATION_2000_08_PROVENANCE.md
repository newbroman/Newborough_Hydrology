# `data/newborough_station_2000_08_daily.csv` — provenance

Martin Hollingham's own weather station in Newborough village, October 2000 to February 2008. It stood on the roof of the house, in the same
place as the later record `wu_ianglese3_daily.csv` (Martin, 2026-12-30). A gauge on a roof stands in more wind than one on the ground and
usually catches less, so this record is read for its timing; its total does not set any model input.

| | |
|---|---|
| **Source** | the station software's yearly files `Daily2000.TXT` to `Daily2006.TXT` (day, temperature, wind, rain) and, from 12 August 2006, the author's sheet `2006-2008.xls`, sheet `Daily2006` |
| **Copied** | 2026-12-30 from the author's own store, read only |
| **Read by** | Script 48j (question register SQ-24): a comparison with RAF Valley and Llanfaglan. No model is driven by it |

- **`precip_mm`:** rain of the calendar day, midnight to midnight. A day with no row was not logged.
- **`flag`:** `counter_reset` marks five days (2000-10-02, 2006-03-20, 2008-02-05, 2008-02-06, 2008-02-08) whose figure is the gauge's running counter, not a day's rain; `ok` is everything else.
- **Gaps:** most of 2001-07, 2002-05, 2003-06 and 2003-07, December 2005 to 19 March 2006, and parts of January and February 2007. Script 48j uses months with nine days in ten logged.
- **Known weak spots:** June 2004 reads 12 mm against 40 mm at Llanfaglan; 2001 reads about a sixth below Llanfaglan.
- The author's sheet `New v valley 2000-05.xls` carries RAF Valley's figures in the Newborough column for most of January to August 2005 and was not used.

**Licence:** the station and its readings are Martin Hollingham's own.
