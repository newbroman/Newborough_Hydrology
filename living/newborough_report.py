#!/usr/bin/env python3
"""
Newborough Water Level Monthly Report Generator
================================================
Automates:
1. Reading well records from the ODS spreadsheet (Absolute Level sheet)
2. Computing water level differences (month-on-month, year-on-year, since summer low)
3. Generating interpolated difference maps with DEM hillshade base
4. Writing a Met summary from RAF Valley data + Weather Underground local station
5. Producing a full monthly report (Markdown)

Usage (simplest — just the month):
    python newborough_report.py 2026-02

Full options:
    python newborough_report.py 2026-02 \\
        --wells Newborough_well_recordsA.ods \\
        --valley valleydata.txt \\
        --dem newborough_dem.tif \\
        --kml_dir ./kml \\
        --wu_station IBODOR6 \\
        --wu_station_2 ILLANF24 \\
        --output_dir ./output
"""

# ── Changelog ────────────────────────────────────────────────────────────────
# v1.1.0 (2026-07-04)
#   * Map titles, filenames and captions now label each column by the REPORT
#     MONTH it represents (field-rule bucketed), not the raw reading date. A
#     column read on 1 Jul is June's level; it was mislabelled "Jul 2026".
#     Month-on-month, year-on-year and summer-low maps/CSVs all corrected.
#   * The physical round date is retained only in the "latest well round on …"
#     narrative sentence (new round_date argument to generate_pdf_report).
#   * Well Measurement Summary (and month-on-month / year-on-year change figures)
#     now shown to 2 dp (cm precision) instead of 3 dp.
#   * Added a rainfall-pattern paragraph to the PDF Weather Summary, built from
#     the ILLANF24 daily record (rain/dry days, wettest day, first- vs
#     second-half split, longest dry spell) — previously computed but only
#     written to a .txt and never shown in the newsletter.
# v1.1.1 (2026-07-04)
#   * Markdown difference tables and their Mean/Range summaries now 2 dp
#     (cm precision) — they are direct differences of cm field readings.
#     MSL science values left unchanged (separate metric).
# v1.2.0 (2026-07-04)
#   * Difference-map interpolation switched from cubic to LINEAR griddata.
#     Cubic overshoots in sparse areas and the global-range clamp pinned
#     those overshoots to far-field extremes, painting phantom highs/lows
#     (e.g. a deep-red trough and blue peak in the centre-east where every
#     nearby well read +0.08..+0.14 m). Linear is bounded by surrounding
#     wells and matches the pipeline add_idw_surface / MSL map method.
# v1.2.1 (2026-08-08)
#   * Markdown difference-table headings now label each comparison by REPORT
#     MONTH ("Jun 2026 -> Jul 2026") instead of rendering the bucketed month
#     timestamp as a day-level date ("01 Jun 2026 -> 01 Jul 2026"). Bucketed
#     months are stored as YYYY-MM-01 by pandas convention; printing the -01
#     implied the round was driven on the 1st, and contradicted the map
#     filenames and captions, which already used %b%y / %b %Y correctly.
#     Console output and the PDF "latest well round on ..." sentence are
#     deliberately unchanged - they carry the real physical reading date.
# v1.2.2 (2026-08-08)
#   * PDF weather table no longer hardcodes "ILLANF24" as the local gauge name.
#     The column header now reports the station actually queried (--wu_station),
#     so a run against IBODOR6 is labelled IBODOR6. Previously a Bodorgan total
#     was published under the ILLANF24 name - a provenance error in a
#     public-facing newsletter, not merely cosmetic.
# v1.3.0 (2026-09-02)
#   * The newsletter now reports BOTH private gauges alongside RAF Valley.
#     A second station is fetched via the new --wu_station_2 argument
#     (defaults: primary ILLANF24 unchanged, secondary IBODOR6; the August
#     2026 run inverted them on the command line so Bodorgan is primary,
#     per the standing MONTHLY_ROUTINE note), and the PDF weather
#     table gains a column for it: Local (primary) / Local (secondary) /
#     RAF Valley / Typical. Rainfall row only - the temperature rows stay
#     Valley-only and are blank in both local columns, as before.
#     Rationale: for August 2026 the three sources read 84.1, 73.7 and
#     39.2 mm. Publishing one local figure hides a spread that large, and
#     which of the two PWS gauges is the more trustworthy is not fixed -
#     the standing MONTHLY_ROUTINE note warns ILLANF24 OVER-reads on
#     intense-rain days, but in August 2026 it read 12% LOW against
#     Bodorgan. Showing both lets the reader see the local uncertainty.
#   * The markdown Met summary likewise emits one "Local station" block per
#     gauge instead of one.
#   * The rainfall-pattern paragraph and the structured
#     rainfall_summary_*.txt remain on the PRIMARY gauge only - they need a
#     single daily series, and mixing two would misdescribe both. The
#     paragraph now names that gauge instead of saying "the local gauge",
#     so the daily pattern cannot be read as belonging to the other column.
#   * Secondary-gauge failure is non-fatal: if the fetch fails, or no second
#     station is configured, or it duplicates the primary, the table falls
#     back to the v1.2.2 four-column layout.
# v1.4.0 (2026-09-02)
#   * Difference maps can outline the five SSM cluster regions, from a new
#     data/geo/cluster_regions.kml. add_kml_features() gains cluster_regions=,
#     and create_difference_map() passes it (default True). The MSL map is
#     deliberately NOT changed. Absent the KML the map is byte-comparable to
#     v1.3.0, so a clone without the layer loses nothing.
#   * Outlines only, never filled: the difference surface underneath is the
#     month's signal and a colour wash over it would corrupt the reader's
#     judgement of it. Regions are tagged C1..C5 at their representative points
#     so the legend needs one entry rather than five.
#   * Region colours are READ FROM THE KML's own <Style> blocks
#     (_cluster_region_colours), not restated here. The KML is generated from
#     config.py CLUSTER_COLOURS and carries them with it, so this script
#     mirrors no constant and the two cannot drift.
__version__ = "1.8.3"  # Hollingham (2026) - 2026-12-30. The flood outlook counts the warren's rain, on which the
# pipeline's flood equations are now fitted (D-394): RAF Valley's live month times 1.16. Was 1.8.2, 2026-12-05. The flood outlook starts on a fresh page and its table
#   is kept whole with its caption (Martin: "flood outlook for coming winter needs to start on a fresh
#   page. The table shouldnt be split"); it says how much rain is still to fall and in how many years of
#   the RAF Valley record the remaining months brought that much (Martin: "how does it compare to the
#   previous rainfall record, will it flood in jan?") - a count, not a probability; the year-on-year
#   description sits above its map so the section stays on one page.
# __version__ = "1.8.1"  # Hollingham (2026) - 2026-12-05. Polish from the first real-data run (Water Watch Nov
#   session): area names without nested brackets; "All N wells rose/fell"; the gradient sentence no
#   longer says "from X to Y", which read backwards for a fall; the count of wells that went the other
#   way is given; the "This year's lowest round" sentence is no longer orphaned between sections; the
#   dry-wells note points to the tables BELOW it.
# __version__ = "1.8.0"  # Hollingham (2026) - 2026-12-05. Martin's review of the November 2026 issue:
#   the "Against the last N years" paragraph sits under "Annual Minima of Previous Years"; "Every
#   <month> So Far" follows the minima straight away; every difference map is described spatially
#   (spatial_pattern_prose: rose/fell counts, a fitted compass gradient reported only when it
#   explains >= 25% of the well-to-well variation, the three largest and smallest by well and area),
#   and the August and recovery maps say how closely they follow the month-on-month one (Pearson r).
#   "Every <month>" says plainly when this month is the lowest (or highest) of the period, and its
#   chart darkens a bar only when that earlier year was lower than now.
# __version__ = "1.7.10"  # Hollingham (2026) - 2026-12-05. A well's coordinates are found whatever the case of
#                         its name (align_coords_to_names). The master writes PE, PW, P1, P2, PDFS and D29b
#                         one way and data/well_metadata.csv the other, so those six wells were dropped from
#                         every table and map (found by the Water Watch Nov session; November lost PE, PW, P2).
# __version__ = "1.7.9"  # Hollingham (2026) - 2026-12-05. Local gauges IANGLESE8 + IGAERW3 (see DEFAULT_WU_STATION).
# __version__ = "1.7.8"  # Hollingham (2026) - 2026-11-07. The flood outlook says BY WHAT DATE, and the
#   rain-so-far window was anchored to the wrong year outside Oct-Dec. Martin: "Flood Outlook for the
#   Coming Winter.. it doesnt say what the window is c1 495mm by what date?" - and it never did,
#   though the window was computed all along and simply not printed. There is no single date to give:
#   C1's water table peaks in JANUARY over a four-month window (10,11,12,1; typical 399.6 mm), C2-C5 in
#   FEBRUARY over five (10,11,12,1,2; 460.6 mm), so the sentence carries the nearest area's window and
#   the table gains a `By` column. The caption now also says the 'typical' total is the climatology for
#   that SAME window, which is what makes the ratio like for like.
#   THE BUG UNDER THE QUESTION: `so_far` anchored the window to the REPORT's year, which is only the
#   same thing from October to December. Measured - for a January report (year=2027, month=1) the old
#   expression placed October in 2027, eight months in the FUTURE, and summed January and February
#   while omitting October, November and December; February had not fallen so it contributed 0, and the
#   error showed only as a silent undercount of three autumn months. Every issue published so far is
#   October-December and correct. Now anchored to the window's own October and compared on that clock.
#   Also: the sentence's elapsed count took flood[0] while the window took _near, which disagree in any
#   month where the nearest area is not the first row of the equations CSV.
# __version__ = "1.7.7"  # Hollingham (2026) - 2026-11-07. The WU exports live in living/inbox/ and
#   are found there by name - no --wu_csv needed (Martin: "the wu exports should go in living/inbox").
#   Same place as valleydata.txt and the round's well files: the month's inputs, dropped in and read
#   in place, and the directory is gitignored, so the exports stay local while the newsletter remains
#   the public record of what the gauges said. THE STATION HAS TO BE IN THE FILENAME: WU's download
#   is `weather-history-<YYYY>-<MM>-01.csv` and carries neither the station nor the year inside it -
#   its Time column is a bare `10/1` - so two stations' exports for one month arrive under the SAME
#   name with nothing in either file to tell them apart. The convention is WU's own stem with the
#   station appended (`weather-history-2026-10-01_IBODOR4.csv`); `wu_<STATION>_<YYYY-MM>.csv` and a
#   loose name carrying both are accepted too. TWO loose matches are REFUSED rather than guessed:
#   choosing one would put an unannounced gauge-month into a published newsletter.
# __version__ = "1.7.6"  # Hollingham (2026) - 2026-11-07. A figure keeps ALL its captions, not just
#   the first, and the October 2026 issue is REISSUED on the August baseline (Martin: "lets do the
#   august 2026 comparison in october 2026 news letter, what I meant by in the future was starting
#   from now"). The grouping pass of 1.6.0 put heading..figure..ONE caption in a KeepTogether, but
#   three figures carry a SECOND caption - the by-area cluster prose under the month-on-month and
#   year-on-year maps, and 1.7.5\'s baseline note under the August map. Measured on the 1.7.5
#   rebuild: the two lines D-315 added pushed the last two lines of the year-on-year area prose
#   onto a SEVENTH page that held nothing else at all, in an issue that had been six. The reissue
#   is seven pages because the section D-315 adds is a section, but every page now opens with a
#   heading and carries a figure or a table, and the published text diff against the October issue
#   is confined to D-315 with every number identical.
# __version__ = "1.7.5"  # Hollingham (2026) - 2026-11-07. D-315: AUGUST is the baseline for the
#   "Difference from the Lowest Minimum" map, by convention and every year, so that each year's
#   comparison runs from the same month - Martin's ruling: "I want the map keyed to August as a
#   state of convention... in the future we're going to run and compare August to the month that's
#   currently being monitored". It replaces a baseline that was the LOWEST annual minimum of the
#   previous ten years, which was Aug 2019 for the October 2026 issue and would be a different
#   year every time: that answers "how does now compare with the worst we have seen", not "how far
#   has it come back since this summer". August is NOT always the lowest round, and where it is not
#   the caption says which was and by how much - summer 2026's low was SEPTEMBER, 0.02 m below
#   August over the 72 wells read in every round from April (6.5225 against 6.5394 m), and it holds
#   on every well set tried, including the raw per-round set (median -0.035 m, 23 of 36 wells
#   lower in September). Also: the report now ALWAYS says where this year\'s low was and how far it
#   has recovered. Until now that sentence sat in an `elif` needing no past minima - never true
#   with 21 years of record - and a section guarded by `low_d1 != mom_d1`, which drops it exactly
#   when the low IS last month, the usual case in autumn. The October 2026 issue said neither.
# __version__ = "1.7.4"  # Hollingham (2026) - 2026-11-07. read_wu_export_csv() and --wu_csv /
#   --wu_csv_2: the local-gauge data comes from WU's own "Export CSV" button on the table view
#   instead of scraping a page that no longer carries the observations (T-163). One click a month,
#   no credential, nothing to rotate, and it backfills months already gone - which the API route
#   could not do legitimately and the daily-poll route could not do at all. THE COLUMN IS
#   `Precip. Accum.`, NOT `Precip. Rate`: Rate is the day's PEAK rate, and on the October 2026
#   IHOLYH29 export it sums to 166.8 mm against Accum's 115.1, so taking it would over-report the
#   month by 64 %. The second gauge moves to IHOLYH29 "Capel Gwyn" (14.2 km), the other live
#   station, restoring the two-gauge cross-check that died with IBODOR6. October 2026 measured:
#   Rhianfa 87.4 mm over 29/31 days (0.86 of RAF Valley), Capel Gwyn 115.1 over 31/31 (1.13), with
#   RAF Valley's 101.8 sitting between them and the two gauges agreeing day to day to a mean
#   absolute difference of 1.05 mm.
# __version__ = "1.7.3"  # Hollingham (2026) - 2026-11-07. The local gauges were not merely unreadable,
#   they are DEAD: ILLANF24's dashboard says OFFLINE outright and IBODOR6 renders no readings,
#   measured on the rendered page. DEFAULT_WU_STATION moves to IBODOR4 "Rhianfa", the only live
#   one and 6.6 km from the study-area centroid against IBODOR6's 7.2 km. This does NOT by itself
#   restore the local-gauge block: T-163's parser fault is independent and still blocks every
#   station. Note the routine's caution - Bodorgan was the published figure precisely because
#   ILLANF24 over-reads, and Rhianfa now does both jobs unmeasured.
# __version__ = "1.7.2"  # Hollingham (2026) - 2026-11-06. Three things Martin asked for on the
#   October issue. (a) A gauge that cannot be read is now SAID so: before this the block was
#   skipped and the newsletter simply had no local gauge and no rainfall-pattern paragraph, so a
#   broken feed looked like a quiet month (T-163: WU no longer serves app-root-state, and that
#   fails on any machine). (b) cluster_changes() and cluster_pattern_prose() describe each
#   difference map BY AREA, using the project's own cluster names from the equations file and
#   membership from the committed per-well flood table - "C2 (Dune) rose most (+0.13 m), and C4
#   (Main Forest) was the only area to fall (-0.08 m)" - and say what the outlines on the map are.
#   The prose is sign-aware: "moved most/least" ranks magnitude and reads as nonsense when one
#   area went the other way, which is exactly the interesting case here. (c) The October issue was
#   built with --no_wu, which is why the gauges were "unavailable" in the first place; that was a
#   flag, not a fact, and it also removed the pattern paragraph.
# __version__ = "1.7.1"  # Hollingham (2026) - 2026-11-06. _flat_jpeg(): every image embedded in the
#   PDF is flattened onto white and JPEGed at quality 80 before it goes in. reportlab 5.1.0 was
#   embedding the map and chart PNGs LOSSLESSLY and keeping their alpha as a soft mask - about
#   2,632 K per map against 427 K for the same map in the September issue, which is JPEG at the
#   same 271 ppi - and that alone took the October issue to 7.79 MB against 0.90-2.53 MB for every
#   previous one. 7.79 -> 1.62 MB, 6 pages either way. Quality 80 is the project's own choice for
#   embedded images (CLAUDE.md on export_master_pdf.py). Same class as W126: a size jump that is
#   the image filter, not the toolchain it would be easy to blame - and it would have put a 6x
#   outlier into a corpus under D-257 size management.
# __version__ = "1.7.0"  # Hollingham (2026) - 2026-11-06. FOUR newsletter faults Martin named, all
#   measured before they were changed. (a) The "hydrological year" cumulative compared UNEQUAL
#   WINDOWS in October and November: it summed this year's months >= 10 - one month in October -
#   against each historical year's months >= 10, always Oct+Nov+Dec, so October 2026 read 102 mm
#   against an "average" of 299 mm, 34%, when the October average alone is 101.6 mm. Replaced by
#   rolling_year_rain(): the 12 months ENDING at the report month against the 1991-2020 average of
#   the same window - 864 mm against 857, 101%. Right in every month, not just from December.
#   (b) dry_wells_for_column() reads the master's ANNOTATIONS, which pandas cannot see, so the
#   newsletter can say which wells were visited and found dry (4 this round) instead of leaving
#   them as an unexplained gap between 73 visited and 68 tabulated. (c) create_month_history_chart()
#   and month_history() put every previous October beside the annual minima, which is the
#   like-for-like comparison a reader actually makes. (d) flood_outlook() reads each cluster's
#   PUBLISHED threshold equation P_flood = A*d + B and substitutes THIS year's observed summer
#   minimum depth, so the newsletter can say how much rain would bring the water table to the
#   surface - a required rainfall against climatology, never a probability, because the equations
#   give a threshold (Martin ruled "live", 2026-11-06). Two defects of my own were caught in test
#   and are worth the warning: the October comparison first counted the sign BACKWARDS (diff =
#   later - earlier, so positive means this month is higher) and would have published "higher than
#   9 of 10" for its exact inverse; and the dry lookup was passed mom_d2, the BUCKETED MONTH, where
#   the annotations hang on the column date, while a bare `except` turned the miss into a silent
#   "no dry wells". The except now reports.
# __version__ = "1.6.0"  # Hollingham (2026) - 2026-10-07. Two newsletter wording faults found on the
#   September 2026 run: (1) rainfall at 70-90 % of average was called "close to the average"
#   (73 % in Sep 2026) - it now reads "below the average"; (2) the "Rebound from Summer Low"
#   section said levels "have risen by an average of -0.02 m". The section is now skipped when
#   the summer-low month is the previous month (it repeated the month-on-month map), and its
#   sentence says "fallen" when the mean change is negative. (3) fetch_wu_monthly retries:
#   the WU page intermittently omits its embedded JSON, which printed "N/A" for a reporting gauge.
#   (4) The recovery comparison starts from the ANNUAL MINIMUM, found each year, not a fixed
#   August (Martin, 2026-10-07: "I used the annual recovery from the annual minima, last year it
#   was August"). find_annual_minimum() takes the round, from April of the summer year up to the
#   report month, with the lowest network mean over the wells read in every one of those rounds.
#   When the report month IS the minimum (September 2026), the newsletter says so and compares it
#   with the previous year's minimum instead of drawing a recovery map.
#   (5) The newsletter is also written as an editable ODT (living/newsletter_odt.py, from the
#   same story as the PDF), and in both a section heading stays on the page of its figure
#   (Martin: "a header for a section followed by a picture on another page"): the PDF wraps
#   heading .. figure .. caption in KeepTogether; the ODT uses keep-with-next.
#   (6) The report month is also set against the annual minima of the previous ten summers
#   (Martin: "can we compare to the lowest month in the last 10yrs?"): each minimum found as in
#   (4), each comparison paired well by well; the newsletter names the lowest of the ten and
#   says how many of them this month is below. (7) Two figures for it (Martin: "a graph of
#   previous years minima, and a surface map showing the difference between sept26 and aug 2019"):
#   annual_minima_chart_*.png (each earlier minimum relative to the report month, paired well by
#   well) and map_vs_lowest_min_*.png (report month minus the lowest of those minima).
# __version__ = "1.5.0"  # Hollingham (2026) - 2026-09-21. The spring months are the readings dated
#   March-May, i.e. the end-of-month labels 2-4 (SPRING_MONTHS_BY_LABEL; D-189).
# __version__ = "1.4.0"

# The readings dated March, April and May carry the end-of-month labels February,
# March and April in this tool's `_find_spring_reading` (nearest the month end):
# mirrors config.MSL_SPRING_MONTHS (D-189).
SPRING_MONTHS_BY_LABEL = (2, 3, 4)
import argparse
import sys
import os
import warnings
import re
import json
import calendar
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from xml.etree import ElementTree as ET

import numpy as np
import pandas as pd

warnings.filterwarnings('ignore')


# ─── Configuration / Defaults ────────────────────────────────────────────────

# Met Office data URL — stable public endpoint
VALLEY_DATA_URL = "https://www.metoffice.gov.uk/pub/data/weather/uk/climate/stationdata/valleydata.txt"

# Paths — override with CLI args. Set these to match your local file layout.
DEFAULT_WELLS = 'data/Newborough_well_recordsA.ods'
DEFAULT_VALLEY = 'data/valleydata.txt'
DEFAULT_DEM = 'data/newborough_dem.tif'
DEFAULT_COORDS_CSV = 'data/Well_locations_height.csv'
DEFAULT_KML_DIR = 'kml'
# Local gauges, 2026-11-07. ILLANF24 and IBODOR6 are BOTH DEAD: ILLANF24's
# dashboard says OFFLINE in as many words, and IBODOR6 renders no readings at all
# (only its lat/long). IBODOR4 "Rhianfa" is live and is 6.6 km from the study-area
# centroid against IBODOR6's 7.2 km, so the substitute is no further away.
# IBODOR6 is kept as the second gauge so the two-gauge cross-check resumes by
# itself if Trefdraeth comes back.
# CAUTION, and it is the routine's own: MONTHLY_ROUTINE.md makes Bodorgan/IBODOR6
# the PUBLISHED figure and ILLANF24 pattern-only because ILLANF24 over-reads on
# intense-rain days. Rhianfa now does both jobs and its behaviour is unmeasured,
# so sanity-check its monthly total against RAF Valley before publishing it.
# 2026-12-05 (Martin, November round): "Llangristiolus - IANGLESE8 .. this gauge is better. I think we need
# to do more searching every month, to find the nearest 2 stations with a complete monthly record".
# November 2026 across 11 nearby stations: IBODOR4 21/30 days and 10 mm (faulty); ILLANF34 Niwbwrch 2
# (1.3 km) 30/30 but 298 mm on 30 Nov alone; IANGLESE8 Llangristiolus (8.9 km) 30/30, 92.2 mm;
# IGAERW3 Gaerwen (9.7 km) 30/30, 103.4 mm; Valley 86.2 mm. The defaults follow; run_report.sh takes
# WU_STATION / WU_STATION_2 for a month whose nearest complete pair differs.
DEFAULT_WU_STATION = 'IANGLESE8'   # Llangristiolus, 8.9 km - complete Nov 2026 (2026-12-05)
DEFAULT_WU_STATION_2 = 'IGAERW3'   # Gaerwen (Accur8), 9.7 km - complete Nov 2026; the two-gauge cross-check
# IBODOR4 Rhianfa (6.6 km) and IHOLYH29 Capel Gwyn (14.2 km) were the pair 2026-11-07 .. 2026-12-05;
# IBODOR4 lost 9 days of November and read 10 mm against Valley's 86.
# IBODOR6 Trefdraeth (7.2 km) and ILLANF24 were the pair until 2026-11-07 and are both DEAD:
# ILLANF24's dashboard says OFFLINE outright, IBODOR6 renders no readings at all.
DEFAULT_OUTPUT_DIR = 'output'

# Map extent for interpolation (Newborough Warren area, OSGB)
MAP_EXTENT = {
    'e_min': 240300, 'e_max': 243700,
    'n_min': 362500, 'n_max': 364900,
    'resolution': 50  # metres per pixel for interpolation grid
}

MONTH_NAMES = ['', 'January', 'February', 'March', 'April', 'May', 'June',
               'July', 'August', 'September', 'October', 'November', 'December']

# KML layer styling
KML_STYLES = {
    'site_boundary':     {'color': '#333333', 'linewidth': 1.5, 'linestyle': '-',  'fill': False},
    'streams':           {'color': '#1E90FF', 'linewidth': 1.0, 'linestyle': '-',  'fill': False},
    'clearfell':         {'color': '#8B4513', 'linewidth': 0.8, 'linestyle': '--', 'fill': True, 'facecolor': '#8B451320'},
    'broadleaf_restock': {'color': '#228B22', 'linewidth': 0.8, 'linestyle': '--', 'fill': True, 'facecolor': '#228B2220'},
    'Features':          {'color': '#FF6600', 'linewidth': 0.8, 'linestyle': '-',  'fill': False},
}

# Cluster-region overlay: a detached part is tagged only if its area is at least
# this fraction of the cluster's largest part. Keeps genuine outlier cells (C1's
# detached CEH11 cell is 61% of C1's main part) labelled while suppressing
# slivers left by clipping.
CLUSTER_TAG_MIN_AREA_FRAC = 0.05

# WU reliability thresholds
WU_MAX_MISSING_DAYS = 5          # flag if more than 5 days missing
WU_VALLEY_RATIO_THRESHOLD = 3.0  # flag if WU/Valley ratio > 3 or < 1/3


# ─── Data Loading ────────────────────────────────────────────────────────────

def download_valley_data(filepath):
    """
    Download the latest RAF Valley climate data from the Met Office.
    Overwrites the local file if successful.
    """
    print(f"   Downloading RAF Valley data from Met Office...")
    try:
        os.makedirs(os.path.dirname(filepath) or '.', exist_ok=True)
        req = urllib.request.Request(VALLEY_DATA_URL, headers={
            'User-Agent': 'Mozilla/5.0'
        })
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
        with open(filepath, 'wb') as f:
            f.write(data)
        lines = data.decode('utf-8', errors='replace').splitlines()
        data_lines = [l for l in lines if re.match(r'^\s*\d{4}\s+\d+', l)]
        last = data_lines[-1].strip().split() if data_lines else []
        last_date = f"{last[0]}-{int(last[1]):02d}" if len(last) >= 2 else "?"
        print(f"   Downloaded OK — {len(data_lines)} months, latest: {last_date}")
        return True
    except Exception as e:
        print(f"   Warning: Could not download Valley data: {e}")
        return False


def load_valley_data(filepath):
    """Parse the RAF Valley Met Office data file."""
    records = []
    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()
            match = re.match(
                r'^\s*(\d{4})\s+(\d+)\s+([\d.+-]+)\*?\s+([\d.+-]+)\*?\s+([\d.+-]+)\*?\s+'
                r'([\d.\-]+|---)\*?\s+([\d.\-]+|---)',
                line
            )
            if match:
                yyyy = int(match.group(1))
                mm = int(match.group(2))
                tmax = float(match.group(3))
                tmin = float(match.group(4))
                af = float(match.group(5))
                rain_str = match.group(6).replace('---', '')
                sun_str = match.group(7).replace('#', '').replace('---', '').strip()
                rain = float(rain_str) if rain_str else None
                sun = float(sun_str) if sun_str else None
                records.append({
                    'year': yyyy, 'month': mm,
                    'tmax': tmax, 'tmin': tmin,
                    'af': af, 'rain': rain, 'sun': sun
                })
    df = pd.DataFrame(records)
    df['date'] = pd.to_datetime(df[['year', 'month']].assign(day=1))
    return df


def load_well_records(filepath):
    """
    Load well records from the Newborough ODS file.
    Uses the 'Absolute Level' sheet (water table elevation in metres AOD).
    Returns:
        wells: list of dicts with well_id, well_name, levels
        dates: list of measurement dates
        df_meas: measured sheet DataFrame
    """
    xls = pd.ExcelFile(filepath, engine='odf')

    df = pd.read_excel(xls, sheet_name='Absolute Level', header=None)

    # Row 1 has dates (columns 2 onwards)
    dates_row = df.iloc[1, 2:]
    dates = []
    for d in dates_row:
        if pd.notna(d):
            try:
                dates.append(pd.to_datetime(d))
            except Exception:
                dates.append(None)
        else:
            dates.append(None)

    # Wells start at row 2
    wells = []
    for i in range(2, len(df)):
        well_id = df.iloc[i, 0]
        well_name = df.iloc[i, 1]
        if pd.isna(well_name):
            continue
        well_name = str(well_name).strip()
        if not well_name:
            continue
        levels = df.iloc[i, 2:].values
        wells.append({
            'well_id': str(well_id).strip() if pd.notna(well_id) else '',
            'well_name': well_name,
            'levels': levels
        })

    df_meas = pd.read_excel(xls, sheet_name='measured', header=None)
    return wells, dates, df_meas


def load_well_coordinates(diff_creator_path=None, csv_path=None):
    """
    Load well coordinates.
    Tries: 1) difference creator ODS, 2) Well_locations_height.csv
    Returns dict: well_name -> (E, N)
    """
    coords = {}

    # Try ODS first
    if diff_creator_path and os.path.exists(diff_creator_path):
        df = pd.read_excel(diff_creator_path, engine='odf', header=None)
        for i in range(2, len(df)):
            name = df.iloc[i, 0]
            e = df.iloc[i, 1]
            n = df.iloc[i, 2]
            if pd.notna(name) and pd.notna(e) and pd.notna(n):
                try:
                    coords[str(name).strip()] = (float(e), float(n))
                except (ValueError, TypeError):
                    pass

    # Fallback/supplement from CSV
    if csv_path and os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        for _, row in df.iterrows():
            name = str(row['Name']).strip()
            if name and name not in coords:
                try:
                    coords[name] = (float(row['E']), float(row['N']))
                except (ValueError, TypeError):
                    pass
    
    # Auto-discover CSV in same directory as wells ODS
    if not coords:
        for candidate in ['Well_locations_height.csv', 'Well__info.csv']:
            for search_dir in ['.', 'data', os.path.dirname(diff_creator_path or '')]:
                p = os.path.join(search_dir, candidate)
                if os.path.exists(p):
                    df = pd.read_csv(p)
                    name_col = 'Name' if 'Name' in df.columns else 'Nane' if 'Nane' in df.columns else None
                    if name_col:
                        for _, row in df.iterrows():
                            name = str(row[name_col]).strip()
                            if name and pd.notna(row.get('E')) and pd.notna(row.get('N')):
                                try:
                                    coords[name] = (float(row['E']), float(row['N']))
                                except (ValueError, TypeError):
                                    pass
                    if coords:
                        break
            if coords:
                break

    return coords


# ─── KML Features (geopandas, matching map_utils.py) ─────────────────────────

def _safe_read_kml(path_obj):
    """Read a KML file, returning None and printing a warning on failure."""
    try:
        import geopandas as gpd
        import fiona
        fiona.drvsupport.supported_drivers['KML'] = 'rw'
        return gpd.read_file(str(path_obj))
    except Exception as exc:
        print(f"    [WARNING] Skipping {Path(path_obj).name}: KML unavailable ({exc})")
        return None


def _cluster_region_colours(path_obj):
    """
    {placemark name: '#rrggbb'} read from cluster_regions.kml's own <Style>
    blocks. The colours are read from the FILE rather than restated here, so
    this script mirrors no constant: the KML is generated with config.py's
    CLUSTER_COLOURS and carries them with it. KML colour order is aabbggrr.
    """
    try:
        raw = Path(path_obj).read_text(encoding='utf-8')
    except OSError:
        return {}
    styles = {}
    for sid, colour in re.findall(
            r'<Style id="([^"]+)">.*?<LineStyle>.*?<color>([0-9a-fA-F]{8})</color>',
            raw, re.S):
        styles[sid] = f'#{colour[6:8]}{colour[4:6]}{colour[2:4]}'
    out = {}
    for name, sid in re.findall(
            r'<Placemark>\s*<name>(.*?)</name>.*?<styleUrl>#([^<]+)</styleUrl>',
            raw, re.S):
        if sid in styles:
            out[name.strip()] = styles[sid]
    return out


def add_kml_features(ax, kml_dir, include_streams=True, cluster_regions=False):
    """
    Overlay site feature KML layers onto ax using geopandas.
    Matches the styling from map_utils.py exactly.
    Returns list of Line2D legend handles.

    cluster_regions=True additionally outlines the five SSM cluster regions from
    cluster_regions.kml, if that file is present in kml_dir.
    """
    from matplotlib.lines import Line2D

    site_feature_handles = []
    kml_dir = Path(kml_dir)

    # ── Features.kml ──
    features_path = kml_dir / 'Features.kml'
    if features_path.exists():
        gdf_features = _safe_read_kml(features_path)
        if gdf_features is not None:
            gdf_features.set_crs(epsg=4326, inplace=True, allow_override=True)
            gdf_features = gdf_features.to_crs('EPSG:27700')
            feature_text = (
                gdf_features.get('Name', pd.Series('', index=gdf_features.index))
                .fillna('').astype(str)
            )
            lake_mask = feature_text.str.contains('lake|llyn|rhos', case=False, na=False)
            forest_mask = feature_text.str.contains(
                'forest|plantation|wood|boundary', case=False, na=False)
            broadleaf_mask = (
                feature_text.str.contains('broadleaf|restock', case=False, na=False) |
                gdf_features.get('description', pd.Series('', index=gdf_features.index))
                    .fillna('').astype(str)
                    .str.contains('broadleaf|restock', case=False, na=False)
            )

            # Other features first — dashed black
            gdf_features[~(lake_mask | forest_mask | broadleaf_mask)].plot(
                ax=ax, facecolor='none', edgecolor='black',
                linewidth=1.3, linestyle='--', zorder=2)
            # Forest boundary — solid purple
            gdf_features[forest_mask].plot(
                ax=ax, facecolor='none', edgecolor='purple',
                linewidth=2.2, zorder=2)
            # Lakes — filled dodgerblue
            gdf_features[lake_mask].plot(
                ax=ax, facecolor='dodgerblue', edgecolor='dodgerblue',
                linewidth=1.8, alpha=0.25, zorder=2)
            # Broadleaf restocking — dashed green
            if broadleaf_mask.any():
                gdf_features[broadleaf_mask].plot(
                    ax=ax, facecolor='none', edgecolor='#228B22',
                    linewidth=2.0, linestyle='--', zorder=2)
                site_feature_handles.append(
                    Line2D([0], [0], color='#228B22', linestyle='--',
                           linewidth=2.0, label='Broadleaf restocking block'))

            site_feature_handles.append(
                Line2D([0], [0], color='black', linestyle='--',
                       linewidth=1.6, label='Other Site Features'))
            site_feature_handles.append(
                Line2D([0], [0], color='purple', linestyle='-',
                       linewidth=2.2, label='Forest Boundary'))

    # ── broadleaf_restock.kml (separate file) ──
    bl_path = kml_dir / 'broadleaf_restock.kml'
    if bl_path.exists():
        gdf_bl = _safe_read_kml(bl_path)
        if gdf_bl is not None:
            gdf_bl.set_crs(epsg=4326, inplace=True, allow_override=True)
            gdf_bl = gdf_bl.to_crs('EPSG:27700')
            gdf_bl.plot(ax=ax, facecolor='none', edgecolor='#228B22',
                        linewidth=2.0, linestyle='--', zorder=2)

    # ── Streams ──
    if include_streams:
        streams_path = kml_dir / 'streams.kml'
        if streams_path.exists():
            gdf_streams = _safe_read_kml(streams_path)
            if gdf_streams is not None and not gdf_streams.empty:
                if gdf_streams.crs is None:
                    gdf_streams.set_crs(epsg=4326, inplace=True)
                gdf_streams.to_crs('EPSG:27700').plot(
                    ax=ax, facecolor='none', edgecolor='dodgerblue',
                    linewidth=1.8, zorder=2)
                site_feature_handles.append(
                    Line2D([0], [0], color='dodgerblue', linestyle='-',
                           linewidth=1.8, label='DEM-derived flow network and boundary'))

    # ── Clearfell ──
    cf_path = kml_dir / 'clearfell.kml'
    if cf_path.exists():
        gdf_cf = _safe_read_kml(cf_path)
        if gdf_cf is not None:
            if gdf_cf.crs is None:
                gdf_cf.set_crs(epsg=4326, inplace=True)
            gdf_cf.to_crs('EPSG:27700').plot(
                ax=ax, facecolor='none', edgecolor='darkorange',
                linewidth=2.2, linestyle='-.', zorder=2)
            site_feature_handles.append(
                Line2D([0], [0], color='darkorange', linestyle='-.',
                       linewidth=2.2, label='Felling Area'))

    # ── SSM cluster regions ──
    # Outlines only, never filled: the difference surface underneath carries the
    # month's signal and a wash over it would corrupt the reader's colour
    # judgement. Each region is tagged at its representative point, so the
    # legend needs one entry rather than five.
    if cluster_regions:
        cr_path = kml_dir / 'cluster_regions.kml'
        if cr_path.exists():
            gdf_cr = _safe_read_kml(cr_path)
            if gdf_cr is not None and not gdf_cr.empty:
                if gdf_cr.crs is None:
                    gdf_cr.set_crs(epsg=4326, inplace=True)
                gdf_cr = gdf_cr.to_crs('EPSG:27700')
                colours = _cluster_region_colours(cr_path)
                names = (gdf_cr.get('Name', pd.Series('', index=gdf_cr.index))
                         .fillna('').astype(str))
                for idx, geom in gdf_cr.geometry.items():
                    if geom is None or geom.is_empty:
                        continue
                    name = names.loc[idx].strip()
                    colour = colours.get(name, '#444444')
                    gdf_cr.loc[[idx]].plot(
                        ax=ax, facecolor='none', edgecolor=colour,
                        linewidth=1.4, linestyle=(0, (6, 2)), zorder=3)
                    tag = name.split(' ')[0] if name else ''
                    if tag:
                        # Tag every PART, not every region. A cluster can be
                        # spatially detached — C1 is, because CEH11 sits 2.1 km
                        # from the rest of it — and a single label on the main
                        # body leaves the outlier's cell unexplained on the map.
                        parts = (list(geom.geoms)
                                 if geom.geom_type == 'MultiPolygon' else [geom])
                        biggest = max(p.area for p in parts)
                        for part in parts:
                            if part.area < biggest * CLUSTER_TAG_MIN_AREA_FRAC:
                                continue          # sliver: would only clutter
                            pt = part.representative_point()
                            ax.annotate(
                                tag, (pt.x, pt.y), fontsize=8, fontweight='bold',
                                color=colour, ha='center', va='center', zorder=6,
                                bbox=dict(boxstyle='round,pad=0.18', fc='white',
                                          ec=colour, lw=0.6, alpha=0.75))
                site_feature_handles.append(
                    Line2D([0], [0], color='#444444', linestyle=(0, (6, 2)),
                           linewidth=1.4, label='Cluster regions (C1–C5)'))

    # Deduplicate by label
    dedup = {}
    for handle in site_feature_handles:
        dedup[handle.get_label()] = handle
    return list(dedup.values())


# ─── DEM / Hillshade ─────────────────────────────────────────────────────────

def load_hillshade(dem_path, extent=MAP_EXTENT):
    """
    Load DEM and generate hillshade clipped to the map extent.
    Returns: hillshade array, plot extent [e_min, e_max, n_min, n_max]
    """
    try:
        import rasterio
        from matplotlib.colors import LightSource
    except ImportError:
        print("    Warning: rasterio not available, skipping hillshade")
        return None, None

    if not dem_path or not os.path.exists(dem_path):
        return None, None

    with rasterio.open(dem_path) as src:
        dem = src.read(1)
        bounds = src.bounds
        res = src.res[0]

    ls = LightSource(azdeg=315, altdeg=35)
    hillshade = ls.hillshade(dem, dx=res, dy=res, vert_exag=3.0)

    # Clip to map extent
    col_min = max(0, int((extent['e_min'] - bounds.left) / res))
    col_max = min(hillshade.shape[1], int((extent['e_max'] - bounds.left) / res))
    row_min = max(0, int((bounds.top - extent['n_max']) / res))
    row_max = min(hillshade.shape[0], int((bounds.top - extent['n_min']) / res))

    hs_clip = hillshade[row_min:row_max, col_min:col_max]
    dem_clip = dem[row_min:row_max, col_min:col_max]
    plot_extent = [extent['e_min'], extent['e_max'], extent['n_min'], extent['n_max']]

    # Coordinate arrays for the clipped DEM (for ridge masking)
    dem_e_arr = np.arange(bounds.left + col_min * res, bounds.left + col_max * res, res)
    dem_n_arr = np.arange(bounds.top - row_min * res, bounds.top - row_max * res, -res)

    return hs_clip, plot_extent, dem_clip, dem_e_arr, dem_n_arr


# ─── Weather Underground Scraping ────────────────────────────────────────────

def fetch_wu_monthly(station_id, year, month, attempts=4):
    """Retry wrapper (1.6.0): the WU page intermittently arrives without its embedded
    JSON (seen on the September 2026 run: one success in three for a station that was
    reporting), so a single miss is not evidence the station has no data."""
    import time
    err = None
    for i in range(attempts):
        res, err = _fetch_wu_monthly_once(station_id, year, month)
        if res is not None:
            return res, None
        time.sleep(3 * (i + 1))
    return None, f"{err} (after {attempts} attempts)"


def _fetch_wu_monthly_once(station_id, year, month):
    """
    Fetch monthly daily summary from Weather Underground PWS page.
    Parses the JSON embedded in <script id="app-root-state">.
    Returns: (result_dict, error_string)
    """
    days_in_month = calendar.monthrange(year, month)[1]
    url = (f"https://www.wunderground.com/dashboard/pws/{station_id}"
           f"/table/{year}-{month}-1/{year}-{month}-{days_in_month}/monthly")

    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=30) as resp:
            html = resp.read().decode('utf-8')
    except Exception as e:
        return None, f"Failed to fetch WU page: {e}"

    # Extract embedded JSON
    m = re.search(
        r'<script id="app-root-state" type="application/json">(.*?)</script>', html
    )
    if not m:
        return None, "Could not find embedded JSON in WU page"

    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return None, f"Failed to parse WU JSON: {e}"

    # Find the key containing observations with imperial data
    observations = []
    for k, v in data.items():
        if not isinstance(v, dict):
            continue
        b = v.get('b')
        if not isinstance(b, dict):
            continue
        obs = b.get('observations', [])
        if (obs and isinstance(obs, list) and len(obs) > 0
                and isinstance(obs[0], dict) and 'imperial' in obs[0]):
            observations = obs
            break

    if not observations:
        return None, "No observations found in WU data"

    # Parse daily precipitation
    daily = []
    for obs in observations:
        precip_in = obs.get('imperial', {}).get('precipTotal')
        date_str = obs.get('obsTimeLocal', '')[:10]
        if precip_in is not None:
            daily.append({'date': date_str, 'precip_mm': precip_in * 25.4})
        else:
            daily.append({'date': date_str, 'precip_mm': None})

    days_with_data = len([d for d in daily if d['precip_mm'] is not None])
    total_mm = sum(d['precip_mm'] for d in daily if d['precip_mm'] is not None)

    # Check for suspicious single-day spikes (sensor malfunction)
    # A single day > 150mm in Anglesey is extremely unlikely
    spike_days = [d for d in daily if d['precip_mm'] is not None and d['precip_mm'] > 150]
    if spike_days:
        total_excl_spikes = sum(
            d['precip_mm'] for d in daily
            if d['precip_mm'] is not None and d['precip_mm'] <= 150
        )
        spike_dates = ', '.join(d['date'] for d in spike_days)
        spike_vals = ', '.join(str(round(d['precip_mm'])) + 'mm' for d in spike_days)
        spike_warning = (f"Suspect spike on {spike_dates} ({spike_vals}). "
                        f"Total excluding spikes: {total_excl_spikes:.1f} mm.")
    else:
        total_excl_spikes = total_mm
        spike_warning = None

    return {
        'station': station_id,
        'year': year, 'month': month,
        'total_mm': total_mm,
        'total_excl_spikes_mm': total_excl_spikes,
        'days_with_data': days_with_data,
        'days_expected': days_in_month,
        'missing_days': days_in_month - days_with_data,
        'spike_warning': spike_warning,
        'daily': daily,
    }, None


def read_wu_export_csv(path, station_id=None, year=None, month=None):
    """Read a Weather Underground 'Export CSV' file into the same shape
    fetch_wu_monthly returns, so everything downstream works unchanged.

    WHY THIS EXISTS (T-163, 2026-11-07). WU stopped serving the embedded
    observations the scraper read, and the only key on offer is WU's own, which
    is their credential and not ours to use. The table view, however, carries an
    `Export CSV` button that any visitor can click, and it yields exactly what
    the newsletter needs: one row per day with the month's precipitation. One
    click a month, no credential, nothing to rotate.

    THE COLUMN IS `Precip. Accum.`, NOT `Precip. Rate`. Rate is the PEAK rate
    observed that day, not a total: on the October 2026 export of IHOLYH29 the
    Accum column sums to 115.1 mm against RAF Valley's 101.8 (ratio 1.13, sane
    for a gauge 14 km away) while Rate sums to 166.8 mm, which would over-report
    the month by 64 %. Taking the wrong one is the easy mistake here.

    The file has no year in it - `Time` reads `10/1` - so the year is taken from
    the argument or the filename (`weather-history-2026-10-01.csv`).
    """
    import csv as _csv, calendar as _cal
    num = lambda v: (float(re.sub(r'[^0-9.\-]', '', v or '')) if re.search(r'\d', v or '') else None)
    try:
        with open(path, newline='', encoding='utf-8-sig') as f:
            rows = list(_csv.DictReader(f))
    except Exception as e:
        return None, f"could not read {os.path.basename(path)}: {e}"
    if not rows:
        return None, f"{os.path.basename(path)} is empty"
    col = next((c for c in rows[0] if c and c.strip().lower().startswith('precip. accum')), None)
    if col is None:
        return None, (f"{os.path.basename(path)} has no 'Precip. Accum.' column "
                      f"(found {sorted(k for k in rows[0] if k)})")
    if year is None:
        m = re.search(r'(20\d{2})-(\d{2})', os.path.basename(path))
        if m:
            year, month = int(m.group(1)), month or int(m.group(2))
    daily = []
    for r in rows:
        t = (r.get('Time') or '').strip()
        mm = re.match(r'(\d{1,2})/(\d{1,2})', t)
        if not mm:
            continue
        mo, da = int(mm.group(1)), int(mm.group(2))
        if month and mo != month:
            continue
        daily.append({'date': f"{year:04d}-{mo:02d}-{da:02d}" if year else t,
                      'precip_mm': num(r.get(col))})
    if not daily:
        return None, f"{os.path.basename(path)} has no rows for month {month}"
    have = [d for d in daily if d['precip_mm'] is not None]
    total = sum(d['precip_mm'] for d in have)
    days_in_month = _cal.monthrange(year, month)[1] if (year and month) else len(daily)
    spikes = [d for d in have if d['precip_mm'] > 150]
    if spikes:
        excl = sum(d['precip_mm'] for d in have if d['precip_mm'] <= 150)
        warn = (f"Suspect spike on {', '.join(d['date'] for d in spikes)} "
                f"({', '.join(str(round(d['precip_mm'])) + 'mm' for d in spikes)}). "
                f"Total excluding spikes: {excl:.1f} mm.")
    else:
        excl, warn = total, None
    return {
        'station': station_id or 'CSV export',
        'year': year, 'month': month,
        'total_mm': total, 'total_excl_spikes_mm': excl,
        'days_with_data': len(have), 'days_expected': days_in_month,
        'missing_days': days_in_month - len(have),
        'spike_warning': warn, 'daily': daily,
        'source': f"Export CSV ({os.path.basename(path)})",
    }, None


WU_INBOX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inbox")


def find_wu_export(station_id, year, month, inbox=WU_INBOX):
    """The month's Export CSV for `station_id` in living/inbox/, or None.

    WHERE THE EXPORTS LIVE (Martin, 2026-11-07: "the wu exports should go in
    living/inbox"). That is the same place as `valleydata.txt` and the round's
    well files - the month's inputs, dropped in and read in place. The directory
    is in `.gitignore`, so the exports stay local: the newsletter itself is the
    public record of what the gauges said, and it quotes the station ids and the
    monthly totals in its own text.

    WU's download is named `weather-history-<YYYY>-<MM>-01.csv` and carries
    NEITHER the station nor the year inside it - its Time column is bare `10/1`
    - so two stations' exports for one month arrive with the SAME name and
    nothing in the file tells them apart. The station therefore has to be in the
    filename, and the convention is WU's own stem with the station appended:

        weather-history-2026-10-01_IBODOR4.csv

    `wu_<STATION>_<YYYY-MM>.csv` is accepted too, and failing both, any .csv in
    the inbox whose name carries the station and the month in any order. The
    match is case-insensitive on the station.
    """
    if not station_id or not os.path.isdir(inbox):
        return None
    sid = str(station_id).strip().lower()
    ym = f"{year}-{month:02d}"
    for name in (f"weather-history-{ym}-01_{station_id}.csv",
                 f"wu_{station_id}_{ym}.csv"):
        cand = os.path.join(inbox, name)
        if os.path.isfile(cand):
            return cand
        # the preferred names again, case-insensitively
        for f in os.listdir(inbox):
            if f.lower() == name.lower() and os.path.isfile(os.path.join(inbox, f)):
                return os.path.join(inbox, f)
    loose = sorted(f for f in os.listdir(inbox)
                   if f.lower().endswith(".csv")
                   and sid in f.lower() and ym in f
                   and os.path.isfile(os.path.join(inbox, f)))
    # Deliberately refuse to choose between two loose matches: picking one would
    # put an unannounced gauge-month into a published newsletter.
    if len(loose) == 1:
        return os.path.join(inbox, loose[0])
    if len(loose) > 1:
        print(f"   note: {len(loose)} possible {station_id} exports for {ym} in "
              f"living/inbox/ ({', '.join(loose)}) - name one "
              f"weather-history-{ym}-01_{station_id}.csv, or pass --wu_csv")
    return None


def assess_wu_reliability(wu_result, valley_rain_mm=None):
    """
    Assess whether WU station data is reliable for this month.
    Returns: (is_reliable: bool, warnings: list[str])
    """
    warnings_list = []

    if wu_result is None:
        return False, ["WU data unavailable"]

    # Check missing days
    if wu_result['missing_days'] > WU_MAX_MISSING_DAYS:
        warnings_list.append(
            f"Station offline for {wu_result['missing_days']} days "
            f"(threshold: {WU_MAX_MISSING_DAYS})"
        )

    # Check for spike anomalies
    if wu_result['spike_warning']:
        warnings_list.append(wu_result['spike_warning'])

    # Cross-check against Valley if available
    wu_total = wu_result['total_excl_spikes_mm']
    if valley_rain_mm is not None and valley_rain_mm > 0 and wu_total > 0:
        ratio = wu_total / valley_rain_mm
        if ratio > WU_VALLEY_RATIO_THRESHOLD or ratio < (1 / WU_VALLEY_RATIO_THRESHOLD):
            warnings_list.append(
                f"WU total ({wu_total:.0f} mm) differs from Valley ({valley_rain_mm:.0f} mm) "
                f"by factor {ratio:.1f}x"
            )

    is_reliable = len(warnings_list) == 0
    return is_reliable, warnings_list


def rainfall_pattern_prose(wu_result):
    """
    One newsletter-ready sentence-paragraph describing HOW the month's rain fell,
    from the PRIMARY gauge's daily record: rain days vs dry days, the wettest day,
    the first- vs second-half split, and the longest dry spell. Returns '' if there
    is no usable daily data. (This is the reader-facing counterpart to the
    structured generate_rainfall_summary .txt, which is kept for reference.)

    The paragraph names the station it describes. Since v1.3.0 the weather table
    can carry two local gauges, and an unattributed "the local gauge" would leave
    the reader unable to tell which column the daily pattern belongs to.
    """
    if not wu_result:
        return ""
    daily = wu_result.get('daily') or []
    valid = [d for d in daily if d.get('precip_mm') is not None]
    if not valid:
        return ""

    n = len(valid)
    rain_days = [d for d in valid if d['precip_mm'] >= 1.0]
    dry_days = [d for d in valid if d['precip_mm'] < 1.0]

    # longest run of consecutive dry days (< 1 mm), reset by wet/missing days
    longest = cur = 0
    for d in daily:
        p = d.get('precip_mm')
        if p is not None and p < 1.0:
            cur += 1
            longest = max(longest, cur)
        else:
            cur = 0

    # first half vs second half of the month
    mid = len(daily) // 2
    first = sum(d['precip_mm'] for d in daily[:mid] if d.get('precip_mm') is not None)
    second = sum(d['precip_mm'] for d in daily[mid:] if d.get('precip_mm') is not None)

    wettest = max(valid, key=lambda d: d['precip_mm'])

    def _day(ds):
        try:
            return pd.to_datetime(ds).strftime('%-d %B')
        except Exception:
            return str(ds)

    gauge = wu_result.get('station')
    where = f"At the {gauge} gauge" if gauge else "At the local gauge"
    parts = [
        f"{where}, rain fell on {len(rain_days)} of {n} days "
        f"({len(dry_days)} dry days under 1 mm)."
    ]
    if wettest['precip_mm'] and wettest['precip_mm'] >= 1.0:
        parts.append(f" The wettest day was {_day(wettest['date'])} "
                     f"({wettest['precip_mm']:.1f} mm).")
    if first or second:
        parts.append(f" The first half of the month brought {first:.0f} mm and "
                     f"the second half {second:.0f} mm.")
    if longest >= 3:
        parts.append(f" The longest dry spell ran {longest} days.")
    return "".join(parts)


def generate_rainfall_summary(wu_result, valley_rain_mm=None, valley_avg_mm=None):
    """
    Generate a structured text description of the monthly rainfall pattern
    from WU daily data, suitable for passing to an AI to write the narrative.
    """
    if wu_result is None:
        return None

    daily = wu_result['daily']
    month = wu_result['month']
    year = wu_result['year']
    station = wu_result['station']

    # Basic stats
    valid = [d for d in daily if d['precip_mm'] is not None]
    precip_vals = [d['precip_mm'] for d in valid]
    rain_days = [d for d in valid if d['precip_mm'] >= 1.0]
    dry_days = [d for d in valid if d['precip_mm'] < 1.0]
    total = sum(precip_vals)
    missing = wu_result['missing_days']

    # Find dry spells (consecutive days < 1mm)
    dry_spells = []
    wet_spells = []
    current_dry = []
    current_wet = []
    for d in daily:
        p = d['precip_mm']
        if p is not None and p < 1.0:
            current_dry.append(d['date'])
            if current_wet:
                wet_spells.append(current_wet)
                current_wet = []
        elif p is not None and p >= 1.0:
            current_wet.append((d['date'], p))
            if current_dry:
                dry_spells.append(current_dry)
                current_dry = []
        else:
            # Missing day — close both
            if current_dry:
                dry_spells.append(current_dry)
                current_dry = []
            if current_wet:
                wet_spells.append(current_wet)
                current_wet = []
    if current_dry:
        dry_spells.append(current_dry)
    if current_wet:
        wet_spells.append(current_wet)

    # Longest dry spell
    longest_dry = max(dry_spells, key=len) if dry_spells else []

    # Distribution: first half vs second half
    mid = len(daily) // 2
    first_half = sum(d['precip_mm'] for d in daily[:mid]
                     if d['precip_mm'] is not None)
    second_half = sum(d['precip_mm'] for d in daily[mid:]
                      if d['precip_mm'] is not None)

    # Wettest days
    top3 = sorted(valid, key=lambda d: d['precip_mm'], reverse=True)[:3]

    # Spike check
    spike_note = wu_result.get('spike_warning', '')

    # ── Build summary text ──
    lines = []
    lines.append(f"RAINFALL PATTERN SUMMARY: {MONTH_NAMES[month]} {year}")
    lines.append(f"Station: {station} (Weather Underground)")
    lines.append(f"{'='*60}")
    lines.append("")

    lines.append(f"Total rainfall: {total:.1f} mm from {len(valid)} days of data"
                 f" ({missing} days missing)")
    lines.append(f"Rain days (≥1mm): {len(rain_days)}")
    lines.append(f"Dry days (<1mm):  {len(dry_days)}")
    lines.append("")

    if valley_rain_mm is not None:
        lines.append(f"RAF Valley official total: {valley_rain_mm:.1f} mm")
    if valley_avg_mm is not None:
        lines.append(f"Valley long-term average for {MONTH_NAMES[month]}: "
                     f"{valley_avg_mm:.1f} mm")
    lines.append("")

    # Distribution
    lines.append(f"Distribution through the month:")
    lines.append(f"  1st–{mid}th: {first_half:.1f} mm")
    lines.append(f"  {mid+1}th–{len(daily)}th: {second_half:.1f} mm")
    if first_half > 0 and second_half > 0:
        ratio = first_half / second_half if second_half > 0 else float('inf')
        if ratio > 3:
            lines.append(f"  → Rainfall heavily concentrated in the first half")
        elif ratio > 1.5:
            lines.append(f"  → First half was wetter")
        elif 1/ratio > 3:
            lines.append(f"  → Rainfall heavily concentrated in the second half")
        elif 1/ratio > 1.5:
            lines.append(f"  → Second half was wetter")
        else:
            lines.append(f"  → Fairly evenly distributed")
    elif second_half < 0.5:
        lines.append(f"  → Almost all rain fell in the first half; "
                     f"second half essentially dry")
    lines.append("")

    # Wettest days
    lines.append(f"Wettest days:")
    for d in top3:
        lines.append(f"  {d['date']}: {d['precip_mm']:.1f} mm")
    lines.append("")

    # Dry spells
    if longest_dry and len(longest_dry) >= 3:
        lines.append(f"Longest dry spell: {len(longest_dry)} days "
                     f"({longest_dry[0]} to {longest_dry[-1]})")
    lines.append("")

    # Wet spells
    notable_wet = [s for s in wet_spells if len(s) >= 3]
    if notable_wet:
        lines.append(f"Notable wet spells (3+ consecutive rain days):")
        for spell in notable_wet:
            spell_total = sum(p for _, p in spell)
            lines.append(f"  {spell[0][0]} to {spell[-1][0]}: "
                         f"{len(spell)} days, {spell_total:.1f} mm")
    lines.append("")

    # Daily log
    lines.append(f"Daily rainfall log:")
    for d in daily:
        p = d['precip_mm']
        if p is not None:
            bar = '█' * max(1, int(p / 2)) if p >= 0.5 else '·'
            lines.append(f"  {d['date']}: {p:5.1f} mm {bar}")
        else:
            lines.append(f"  {d['date']}:   n/a  (missing)")
    lines.append("")

    if spike_note:
        lines.append(f"DATA QUALITY WARNING: {spike_note}")
        lines.append("")

    lines.append(f"{'='*60}")
    lines.append("Use the above to write a monthly weather narrative for the")
    lines.append("Newborough Warren Water Watch newsletter.")

    return '\n'.join(lines)


def prompt_alternative_station(station_id, warnings_list):
    """
    Interactive prompt when WU data is unreliable.
    Returns: (action, alt_station_id)
        action: 'use' (use anyway), 'skip' (Valley only), 'alt' (try another station)
    """
    print(f"\n  ⚠  Weather Underground station {station_id} flagged as unreliable:")
    for w in warnings_list:
        print(f"     • {w}")

    print(f"\n  Options:")
    print(f"    1) Use {station_id} data anyway (with warning in report)")
    print(f"    2) Skip local station — use RAF Valley data only")
    print(f"    3) Try a different WU station (enter ID)")

    while True:
        choice = input("\n  Enter choice [1/2/3]: ").strip()
        if choice == '1':
            return 'use', station_id
        elif choice == '2':
            return 'skip', None
        elif choice == '3':
            alt = input("  Enter alternative station ID: ").strip().upper()
            if alt:
                return 'alt', alt
            else:
                print("  No station ID entered, try again.")
        else:
            print("  Invalid choice, try again.")


# ─── Difference Calculations ────────────────────────────────────────────────

def find_closest_date(dates, target_date, max_days=45):
    """Find the closest measurement date to a target date."""
    target = pd.to_datetime(target_date)
    best = None
    best_diff = timedelta(days=max_days + 1)
    for i, d in enumerate(dates):
        if d is None or pd.isna(d):
            continue
        diff = abs(d - target)
        if diff < best_diff:
            best_diff = diff
            best = i
    if best is not None and best_diff <= timedelta(days=max_days):
        return best, dates[best]
    return None, None


def bucket_month(d):
    """Field-convention monthly bucket for a reading date.

    A dipwell reading is taken at the end of a month or the first ~15 days
    of the following month, and represents the month just ended:
        reading day  > 15  -> that calendar month
        reading day <= 15  -> the previous calendar month
    e.g. a reading dated 4 June is May's level; 31 May is also May.

    Returns a (year, month) tuple, or None if the date is missing.
    """
    if d is None or pd.isna(d):
        return None
    d = pd.Timestamp(d)
    if d.day > 15:
        return (d.year, d.month)
    if d.month == 1:
        return (d.year - 1, 12)
    return (d.year, d.month - 1)


def find_month_column(dates, year, month):
    """Deterministically find the Absolute-Level column for a calendar month.

    Returns (column_index, date) of the reading that buckets to (year, month)
    by the field rule, independent of any later months already in the sheet —
    so re-running an earlier month's report is reproducible. If more than one
    reading buckets to the same month, the latest-dated one is used. Returns
    (None, None) if no reading buckets to that month.
    """
    candidates = [(i, d) for i, d in enumerate(dates)
                  if bucket_month(d) == (year, month)]
    if not candidates:
        return None, None
    return max(candidates, key=lambda x: x[1])


def find_annual_minimum(wells, dates, summer_year, end_year, end_month):
    """The annual-minimum round of a summer: among the rounds bucketing to April of
    `summer_year` up to (end_year, end_month) - never beyond the following March - the one
    with the lowest mean level over the wells read in EVERY one of those rounds (so the
    comparison is like for like). Returns dict(idx, ym, mean, n_wells, means) or None."""
    months = []
    y, m = summer_year, 4
    while (y, m) <= (end_year, end_month) and (y, m) <= (summer_year + 1, 3):
        months.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    cols = [(ym,) + find_month_column(dates, *ym) for ym in months]
    cols = [(ym, i) for ym, i, _ in cols if i is not None]
    if not cols:
        return None
    common = []
    for well in wells:
        lv = well['levels']
        vals = []
        for _, i in cols:
            v = lv[i] if i < len(lv) else None
            try:
                v = float(v)
            except (TypeError, ValueError):
                v = float('nan')
            vals.append(v)
        if all(np.isfinite(vals)):
            common.append(vals)
    if not common:
        return None
    arr = np.array(common)
    means = arr.mean(axis=0)
    k = int(np.argmin(means))
    return dict(idx=cols[k][1], ym=cols[k][0], mean=float(means[k]), n_wells=len(common),
                means={f"{ym[0]}-{ym[1]:02d}": round(float(mu), 3) for (ym, _), mu in zip(cols, means)})


def align_coords_to_names(coords, names):
    """Re-key `coords` to the master's spelling of each well name, matching without regard to case.

    data/well_metadata.csv and the master workbook write some names differently in case only
    (PE/pe, PW/pw, P1/p1, P2/p2, PDFS/pdfs, D29b/d29b). Every later lookup is `name in coords`
    with the master's name, so an unmatched case silently dropped the well. Returns the names
    re-keyed, for the log.
    """
    lower = {}
    for k in coords:
        lower.setdefault(k.lower(), k)
    moved = []
    for name in names:
        if not name or name in coords:
            continue
        k = lower.get(str(name).lower())
        if k is not None and k in coords:
            coords[name] = coords.pop(k)
            lower[str(name).lower()] = name
            moved.append(f"{k}->{name}")
    return moved


def compute_differences_by_index(wells, coords, idx1, idx2):
    """
    Compute water level differences using column indices into the Absolute Level sheet.
    diff = level_at_idx2 - level_at_idx1.  Positive = water level rose.
    """
    results = []
    for well in wells:
        name = well['well_name']
        if name not in coords:
            continue
        e, n = coords[name]
        levels = well['levels']
        if idx1 < len(levels) and idx2 < len(levels):
            v1 = levels[idx1]
            v2 = levels[idx2]
            if pd.notna(v1) and pd.notna(v2):
                try:
                    diff = round(float(v2) - float(v1), 3)
                    results.append((e, n, diff))
                except (ValueError, TypeError):
                    pass
    return results


def write_difference_csv(results, filepath):
    """Write difference results to CSV in E,N,Z format."""
    with open(filepath, 'w') as f:
        f.write('E,N,Z\n')
        for e, n, z in results:
            if z != 0 and not np.isnan(z):
                f.write(f'{e},{n},{z:.2f}\n')
            else:
                f.write(f'{e},{n},\n')
    print(f"    Written {len(results)} wells to {os.path.basename(filepath)}")


# ─── Interpolation Map with Hillshade ────────────────────────────────────────

# ───────────────────────── rolling year, dry wells (2026-11-06) ─────────────
def _month_back(y, m, k):
    """The (year, month) k months before (y, m)."""
    t = (y * 12 + (m - 1)) - k
    return t // 12, t % 12 + 1


def rolling_year_rain(valley_df, year, month):
    """Rainfall over the 12 months ENDING at (year, month), with the 1991-2020
    average of the SAME 12-month window. Returns (total_mm, avg_mm, n_months).

    Replaces the old Oct->month 'hydrological year' cumulative, which compared
    UNEQUAL WINDOWS in October and November. For month >= 10 it summed this
    year's months >= 10 - one month in October - against each historical year's
    months >= 10, which is always Oct+Nov+Dec. So October 2026 read 102 mm
    against an "average" of 299 mm, 34%, when the October average alone is
    101.6 mm; 299/3 = 99.7 gives the game away. It was wrong in October and
    November and right from December. A rolling 12-month window is the same
    length in every month, so actual and average always cover the same span.
    """
    rain = {}
    for _, r in valley_df.iterrows():
        try:
            if pd.notna(r.get('rain')):
                rain[(int(r['year']), int(r['month']))] = float(r['rain'])
        except (TypeError, ValueError):
            continue

    def total(y, m):
        vals = [rain.get(_month_back(y, m, k)) for k in range(12)]
        have = [v for v in vals if v is not None]
        return sum(have), len(have)

    cur, n_cur = total(year, month)
    avgs = [t for yy in range(1991, 2021)
            for t, n in [total(yy, month)] if n == 12]
    return cur, (float(np.mean(avgs)) if avgs else 0.0), n_cur


def dry_wells_for_column(wells_path, coldate):
    """Wells the master ANNOTATES as dry in the `measured` column for this
    reading date: {well: (note, depth_m_below_ground)}.

    A dry well has no value - the dipper reached the bottom - and the record of
    it is a LibreOffice annotation on the empty cell, which pandas cannot see.
    The cm/m rule mirrors utils.comment_states.DRY_DEPTH_CM_THRESHOLD (10.0);
    this lane does not import from src/ (D-063), so the rule is restated here
    and must be changed in both places if it ever moves.
    """
    import re as _re, zipfile as _zip, xml.etree.ElementTree as _ET
    TNS = 'urn:oasis:names:tc:opendocument:xmlns:table:1.0'
    ONS = 'urn:oasis:names:tc:opendocument:xmlns:office:1.0'
    T = lambda a: '{%s}%s' % (TNS, a)
    O = lambda a: '{%s}%s' % (ONS, a)
    want = pd.Timestamp(coldate).strftime('%Y-%m-%d')
    try:
        root = _ET.fromstring(_zip.ZipFile(wells_path).read('content.xml'))
    except Exception:
        return {}
    table = next((t for t in root.iter(T('table'))
                  if t.get(T('name')) == 'measured'), None)
    if table is None:
        return {}
    rows = []
    for r in table:
        if r.tag != T('table-row'):
            continue
        rows.extend([r] * int(r.get(T('number-rows-repeated'), 1)))
    if len(rows) < 2:
        return {}

    def cells(row, upto):
        out = []
        for c in row:
            if c.tag not in (T('table-cell'), T('covered-table-cell')):
                continue
            rep = int(c.get(T('number-columns-repeated'), 1))
            ann = c.find(O('annotation'))
            own = ''.join(t for e in c for t in ([] if e is ann else e.itertext())).strip()
            item = (c.get(O('date-value')), c.get(O('value')), own,
                    ''.join(ann.itertext()).strip() if ann is not None else None)
            if rep > 1 and len(out) + rep > upto + 1:
                rep = upto + 1 - len(out)
            out.extend([item] * max(rep, 0))
            if len(out) > upto:
                break
        return out

    hdr = cells(rows[1], 400)
    col = next((i for i, c in enumerate(hdr)
                if c[0] and c[0][:10] == want), None)
    if col is None:
        return {}
    strip = lambda t: _re.sub(r'^Unknown Author\d{4}-\d{2}-\d{2}T[\d:]+', '', t).strip()
    out = {}
    for row in rows[2:]:
        cs = cells(row, col)
        if len(cs) <= max(10, col):
            continue
        name = cs[10][2]
        _d, val, _own, ann = cs[col]
        if not name or val is not None or not ann:
            continue
        txt = strip(ann)
        if 'dry' not in txt.lower():
            continue
        m = _re.search(r'(\d+\.?\d*)', txt)
        depth = None
        if m:
            v = float(m.group(1))
            depth = round(v / 100.0, 3) if v > 10.0 else v
        out[name.strip()] = (txt, depth)
    return out


def create_annual_minima_chart(decade, year, month, filepath):
    """Bar per earlier summer: that summer's annual minimum relative to the report month (m),
    paired well by well (so each bar is -1 x the mean of report-month minus that minimum).
    Below zero = that minimum was lower than the level now. One hue; the lowest bar darker."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = sorted(decade, key=lambda d: d['ym'])
    vals = [-d['diff'] for d in rows]
    lo = int(np.argmin(vals))
    labels = [f"{pd.Timestamp(*d['ym'], 1).strftime('%b')}\n{d['ym'][0]}" for d in rows]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    colours = ['#1a5276' if i == lo else '#7fb3d5' for i in range(len(rows))]
    bars = ax.bar(range(len(rows)), vals, width=0.62, color=colours, zorder=3)
    ax.axhline(0, color='#333333', lw=1.2, zorder=4)
    ax.text(len(rows) - 0.5, 0, f"  {MONTH_NAMES[month]} {year}", va='center', ha='left',
            fontsize=9, color='#333333')
    for b, v, d in zip(bars, vals, rows):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.012 if v >= 0 else -0.012), f"{v:+.2f}",
                ha='center', va='bottom' if v >= 0 else 'top', fontsize=8, color='#333333')
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel(f"Annual minimum relative to\n{MONTH_NAMES[month]} {year} (m)", fontsize=9)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    pad = 0.06
    ax.set_ylim(min(vals) - pad, max(max(vals), 0) + pad)
    ax.grid(axis='y', color='#e5e5e5', lw=0.6, zorder=0)
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.set_title("Annual minimum water level of each summer, against this month", fontsize=10.5)
    fig.text(0.01, 0.01, "Each bar compares only wells read in both rounds (well by well); "
             "below the line = that year's low was lower than now.", fontsize=7, color='#666666')
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(filepath)
    plt.close(fig)
    return filepath


# ───────────────────────── flood outlook (Martin, 2026-11-06) ───────────────
FLOOD_EQ_CSV = 'outputs/11_forecasting_thresholds/11_forecast_pflood_threshold_equations.csv'
FLOOD_WELLS_CSV = 'outputs/11b_spatial_thresholds/11b_03_pflood_per_well.csv'
RAIN_RECORD_CSV = 'outputs/01_rain_record.csv'      # the rain the flood equations were fitted on (D-394)


def cluster_changes(results, coords,
                    eq_csv=FLOOD_EQ_CSV, wells_csv=FLOOD_WELLS_CSV):
    """Mean change per SSM cluster for a difference set, with the cluster's name.

    The difference maps already outline the five clusters (D-118), but nothing
    said what the reader was looking at or what each area did - Martin, 2026-11-06:
    "theres no description of the pattens in the maps, no mention of the cluster
    names". Membership comes from the committed per-well flood table and the
    labels from the cluster equations, so the newsletter uses the project's own
    names rather than inventing any.
    """
    try:
        lab = {str(r['Cluster']).strip(): str(r['Label']).strip()
               for _, r in pd.read_csv(eq_csv).iterrows()}
        mem = pd.read_csv(wells_csv)
    except Exception:
        return []
    cl = {}
    for _, r in mem.iterrows():
        try:
            cl[str(r['well']).strip().lower()] = f"C{int(r['cluster'])}"
        except (TypeError, ValueError):
            continue
    name_at = {(e, n): nm for nm, (e, n) in coords.items()}
    buckets = {}
    for e, n, z in results:
        if np.isnan(z):
            continue
        nm = name_at.get((e, n))
        c = cl.get(str(nm).strip().lower()) if nm else None
        if c:
            buckets.setdefault(c, []).append(z)
    out = []
    for c in sorted(buckets):
        v = buckets[c]
        out.append({'cluster': c, 'label': lab.get(c, c), 'n': len(v),
                    'mean': float(np.mean(v)),
                    'lo': float(np.min(v)), 'hi': float(np.max(v))})
    return out


def cluster_pattern_prose(rows, what="changed"):
    """One sentence naming which parts of the warren moved most and least."""
    if len(rows) < 2:
        return ""
    hi = max(rows, key=lambda r: r['mean'])
    lo = min(rows, key=lambda r: r['mean'])
    bits = "; ".join(f"{r['label']} {r['mean']:+.2f} m ({r['n']})" for r in rows)
    # Sign-aware: "moved most/least" reads as a ranking of magnitude and is wrong
    # when an area went the other way, which is exactly the interesting case -
    # in October 2026 the forest FELL while every other area rose.
    fell = [r for r in rows if r['mean'] < 0]
    risen = [r for r in rows if r['mean'] > 0]
    if fell and risen:
        if len(fell) == 1:
            tail = (f"{hi['label']} rose most ({hi['mean']:+.2f} m), and "
                    f"{fell[0]['label']} was the only area to fall "
                    f"({fell[0]['mean']:+.2f} m)")
        else:
            tail = (f"{hi['label']} rose most ({hi['mean']:+.2f} m) while "
                    f"{len(fell)} areas fell, {lo['label']} furthest "
                    f"({lo['mean']:+.2f} m)")
    elif risen:
        tail = (f"{hi['label']} rose most ({hi['mean']:+.2f} m) and "
                f"{lo['label']} least ({lo['mean']:+.2f} m); every area rose")
    else:
        tail = (f"{lo['label']} fell furthest ({lo['mean']:+.2f} m) and "
                f"{hi['label']} least ({hi['mean']:+.2f} m); every area fell")
    return (f"By area — {bits}. {tail}; the figures in brackets are the wells "
            f"compared in each. The outlines on the map are these five areas "
            f"(nearest-well partitions of the cluster membership, a rendering of "
            f"membership rather than a surveyed boundary).")


_COMPASS = ['east', 'north-east', 'north', 'north-west', 'west', 'south-west', 'south', 'south-east']


def _well_cluster_labels(eq_csv=None, wells_csv=None):
    """well name (lower case) -> the project's cluster label, from the same tables cluster_changes reads."""
    try:
        lab = {str(r['Cluster']).strip(): str(r['Label']).strip()
               for _, r in pd.read_csv(eq_csv or FLOOD_EQ_CSV).iterrows()}
        mem = pd.read_csv(wells_csv or FLOOD_WELLS_CSV)
    except Exception:
        return {}
    out = {}
    for _, r in mem.iterrows():
        try:
            c = f"C{int(r['cluster'])}"
        except (TypeError, ValueError):
            continue
        out[str(r['well']).strip().lower()] = lab.get(c, c)
    return out


def pattern_similarity(results, ref_results):
    """Pearson r between two difference sets, well by well (matched on position). None if < 8 pairs."""
    a = {(e, n): z for e, n, z in results if not np.isnan(z)}
    b = {(e, n): z for e, n, z in ref_results if not np.isnan(z)}
    k = sorted(set(a) & set(b))
    if len(k) < 8:
        return None, len(k)
    x, y = np.array([a[i] for i in k]), np.array([b[i] for i in k])
    if x.std() == 0 or y.std() == 0:
        return None, len(k)
    return float(np.corrcoef(x, y)[0, 1]), len(k)


def spatial_pattern_prose(results, coords, ref=None, ref_name=None, labels=None):
    """Describe WHERE on a difference map the water table rose or fell (Martin, 2026-12-05:
    "the spatial pattern in the month on month change needs describing", "we need to describe
    the map").

    Three things, each measured rather than asserted:
      * how many wells rose and fell (a change within +/-0.01 m counts as neither);
      * the compass direction of any gradient across the warren - a plane fitted to the change
        against easting and northing, reported only when it explains at least a quarter of the
        well-to-well variation, and otherwise called patchy;
      * the three largest and three smallest changes, by well and by the project's own area name.
    With `ref` (another difference set) it adds how closely this map follows that one (Pearson r
    across the wells in both), so a reader is told when two maps say the same thing.
    """
    pts = [(e, n, z) for e, n, z in results if not np.isnan(z)]
    if len(pts) < 6:
        return ""
    E = np.array([p[0] for p in pts], float); N = np.array([p[1] for p in pts], float)
    Z = np.array([p[2] for p in pts], float)
    name_at = {(e, n): nm for nm, (e, n) in coords.items()}
    labels = _well_cluster_labels() if labels is None else labels
    up, down = int((Z > 0.01).sum()), int((Z < -0.01).sum())
    if up == len(Z):
        s1 = f"All {len(Z)} wells rose."
    elif down == len(Z):
        s1 = f"All {len(Z)} wells fell."
    elif down == 0:
        s1 = f"None of the {len(Z)} wells fell: {up} rose and the rest held within 0.01 m."
    elif up == 0:
        s1 = f"None of the {len(Z)} wells rose: {down} fell and the rest held within 0.01 m."
    else:
        s1 = f"Of {len(Z)} wells, {up} rose and {down} fell; the rest held within 0.01 m."
    A = np.column_stack([np.ones_like(E), (E - E.mean()) / 1000.0, (N - N.mean()) / 1000.0])
    coef, *_ = np.linalg.lstsq(A, Z, rcond=None)
    fitted = A @ coef
    ss_tot = float(((Z - Z.mean()) ** 2).sum())
    r2 = 1 - float(((Z - fitted) ** 2).sum()) / ss_tot if ss_tot > 0 else 0.0
    if r2 >= 0.25:
        ang = np.degrees(np.arctan2(coef[2], coef[1])) % 360
        hi_dir = _COMPASS[int(((ang + 22.5) % 360) // 45)]
        lo_dir = _COMPASS[(_COMPASS.index(hi_dir) + 4) % 8]
        span = float(fitted.max() - fitted.min())
        # 1.8.1: no "runs from X to Y" - for a fall, low-to-high of the change reads backwards.
        if Z.min() >= -0.01:
            how = f"The rise was largest in the {hi_dir} and smallest in the {lo_dir}"
        elif Z.max() <= 0.01:
            how = f"The fall was largest in the {lo_dir} and smallest in the {hi_dir}"
        elif down <= up / 3:
            how = (f"The rise was largest in the {hi_dir} and smallest in the {lo_dir}, "
                   f"where the {down} well{'s' if down != 1 else ''} that fell lie{'s' if down == 1 else ''}")
        elif up <= down / 3:
            how = (f"The fall was largest in the {lo_dir} and smallest in the {hi_dir}, "
                   f"where the {up} well{'s' if up != 1 else ''} that rose lie{'s' if up == 1 else ''}")
        else:
            how = f"Levels rose in the {hi_dir} and fell in the {lo_dir}"
        s2 = (f"{how}, about {span:.2f} m apart from one side of the network to the other "
              f"(a gradient across the warren that accounts for {r2:.0%} of the differences between wells).")
    else:
        s2 = (f"There is no clear direction across the warren - an east-west or north-south "
              f"gradient accounts for only {max(r2, 0):.0%} of the differences between wells - so the "
              f"pattern is patchy rather than graded.")
    def _nm(i):
        nm = name_at.get((pts[i][0], pts[i][1]), '?')
        lab = labels.get(str(nm).strip().lower())
        if lab:   # "C1 (Lake Edge)" -> "Lake Edge": no brackets inside brackets (1.8.1)
            m = re.match(r'^C\w+\s*\((.+)\)\s*$', lab)
            lab = m.group(1) if m else lab
        return f"{nm} {Z[i]:+.2f} m" + (f" ({lab})" if lab else "")
    order = np.argsort(Z)
    top = ', '.join(_nm(i) for i in order[::-1][:3])
    bot = ', '.join(_nm(i) for i in order[:3])
    if Z.min() >= -0.01:
        s3 = f"Rose most: {top}. Rose least: {bot}."
    elif Z.max() <= 0.01:
        s3 = f"Fell most: {bot}. Fell least: {top}."
    else:
        bot = ', '.join(_nm(i) for i in order[:3] if Z[i] < -0.01)
        s3 = f"Rose most: {top}. Fell: {bot}." if down <= 3 else f"Rose most: {top}. Fell most: {bot}."
    out = f"{s1} {s2} {s3}"
    if ref is not None:
        r, n = pattern_similarity(results, ref)
        if r is not None:
            if r >= 0.7:
                out += (f" This map closely follows the {ref_name} map (r = {r:.2f} across {n} wells): "
                        f"the same wells moved most in both.")
            elif r >= 0.4:
                out += f" It partly resembles the {ref_name} map (r = {r:.2f} across {n} wells)."
            else:
                out += (f" Its pattern differs from the {ref_name} map (r = {r:.2f} across {n} wells), "
                        f"so the wells that moved most this month are not the ones that moved most here.")
    return out


def create_month_history_chart(rows, year, month, filepath):
    """Bar per earlier year's SAME month: that month's level relative to this one,
    paired well by well. Beside the annual-minima chart (Martin, 2026-11-06), it
    answers the like-for-like question a reader actually asks - how does this
    October compare with previous Octobers - which a chart of summer minima
    cannot. Below zero = that year's same month was lower than now."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    rows = sorted(rows, key=lambda d: d['year'])
    if not rows:
        return None
    vals = [-d['diff'] for d in rows]
    lo = int(np.argmin(vals))
    labels = [str(d['year']) for d in rows]
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    # 1.8.0: the darker bar marked the lowest EARLIER year even when every earlier year was
    # above the line, so the closest year (2018 for November 2026) read as the extreme
    # (Martin: "Every Nov so far is wrong"). It is dark now only when that year was lower
    # than this one; when none was, the line itself carries the label.
    dark = lo if vals[lo] < 0 else None
    colours = ['#1a5276' if i == dark else '#a2c8b0' for i in range(len(rows))]
    bars = ax.bar(range(len(rows)), vals, width=0.62, color=colours, zorder=3)
    ax.axhline(0, color='#333333', lw=1.2, zorder=4)
    _lbl = f"  {MONTH_NAMES[month]} {year}" + ("\n  (lowest)" if min(vals) > 0 else
                                                ("\n  (highest)" if max(vals) < 0 else ""))
    ax.text(len(rows) - 0.5, 0, _lbl, va='center', ha='left', fontsize=9, color='#333333',
            fontweight='bold' if (min(vals) > 0 or max(vals) < 0) else 'normal')
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + (0.012 if v >= 0 else -0.012), f"{v:+.2f}",
                ha='center', va='bottom' if v >= 0 else 'top', fontsize=8, color='#333333')
    ax.set_xticks(range(len(rows)))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_ylabel(f"Each {MONTH_NAMES[month]} relative to\n{MONTH_NAMES[month]} {year} (m)", fontsize=9)
    ax.set_xlim(-0.6, len(rows) - 0.4)
    pad = 0.06
    ax.set_ylim(min(vals + [0]) - pad, max(vals + [0]) + pad)
    ax.grid(axis='y', color='#e5e5e5', lw=0.6, zorder=0)
    for sp in ('top', 'right'):
        ax.spines[sp].set_visible(False)
    ax.set_title(f"Water level each {MONTH_NAMES[month]}, against this one", fontsize=10.5)
    fig.text(0.01, 0.01, "Each bar compares only wells read in both rounds (well by well); "
             "below the line = that year was lower than now.", fontsize=7, color='#666666')
    fig.tight_layout(rect=[0, 0.04, 1, 1])
    fig.savefig(filepath)
    plt.close(fig)
    return filepath


def month_series_prose(month_series, year, month):
    """Say plainly where this month stands among the same month of earlier years (Martin,
    2026-12-05: "Every Nov so far is wrong . Nov 26 is lowest than the others in the last 10
    years"). Until 1.8.0 this was "higher than 0 of the 10 compared and lower than 10", which is
    right but hides the headline. diff = this month minus that year's (compute_differences_by_index),
    so diff < 0 means that earlier year was HIGHER than now."""
    mn = MONTH_NAMES[month]
    n = len(month_series)
    higher = [h for h in month_series if h['diff'] < 0]     # earlier year higher than now
    lower = [h for h in month_series if h['diff'] > 0]
    span = f"the last {n} years" if n == len({h['year'] for h in month_series}) else f"the {n} compared"
    y0, y1 = min(h['year'] for h in month_series), max(h['year'] for h in month_series)
    if not lower:
        m = sorted(-h['diff'] for h in month_series)
        return (f"<b>{mn} {year} is the lowest {mn} of {span}</b> ({y0}–{y1}): every earlier "
                f"{mn} was higher, by between {m[0]:.2f} and {m[-1]:.2f} m, compared well by well. "
                f"The closest was {mn} {min(month_series, key=lambda h: -h['diff'])['year']}.")
    if not higher:
        m = sorted(h['diff'] for h in month_series)
        return (f"<b>{mn} {year} is the highest {mn} of {span}</b> ({y0}–{y1}): every earlier "
                f"{mn} was lower, by between {m[0]:.2f} and {m[-1]:.2f} m, compared well by well.")
    rank = len(lower) + 1   # 1 = lowest
    lo_y = max(month_series, key=lambda h: h['diff'])   # the lowest earlier one
    return (f"{mn} {year} is higher than {len(lower)} of the {n} earlier {mn}s ({y0}–{y1}) and "
            f"lower than {len(higher)}. The lowest was {mn} {lo_y['year']}, "
            f"{lo_y['diff']:.2f} m below now.")


def month_history(wells, coords, dates, year, month, latest_idx, back=10):
    """For each of the previous `back` years, this month's level relative to the
    report month, paired well by well."""
    out = []
    for y in range(year - back, year):
        idx, _d = find_month_column(dates, y, month)   # returns (index, date)
        if idx is None or idx == latest_idx:
            continue
        res = compute_differences_by_index(wells, coords, idx, latest_idx)
        vals = [z for _, _, z in res if not np.isnan(z)]
        if len(vals) >= 5:
            out.append({'year': y, 'diff': float(np.mean(vals)), 'n': len(vals)})
    return out


def _flood_record_prose(near, flood):
    """One or two sentences on how often the record has delivered the rain still needed
    (1.8.2, Martin: "will it flood in jan?"). Empty if there is no count."""
    if not near.get('hist_n') or not near.get('todo_months'):
        return ""
    if near.get('rest_mm', 0) <= 0:   # the rain so far already meets the need: nothing left to count
        return ""
    mn = [calendar.month_name[m] for m in near['todo_months']]
    span = mn[0] if len(mn) == 1 else (" and ".join(mn) if len(mn) == 2 else ", ".join(mn[:-1]) + " and " + mn[-1])
    h, n = near['hist_hits'], near['hist_n']
    last = [y for y in near['hist_years']][-2:]
    _last = ""
    if last:
        _yrs = [f"{y}–{str(y + 1)[-2:]}" if near['todo_months'][-1] < 10 else str(y) for y in last]
        _last = f" (most recently {' and '.join(_yrs)})"
    verdict = ("so flooding there this winter looks unlikely" if h <= 0.2 * n else
               "so it would take a wetter than usual winter" if h <= 0.5 * n else
               "so an ordinary winter would be enough")
    out = (f" That leaves {near['rest_mm']:.0f} mm to fall in {span}. In the rainfall record, "
           f"{span} brought that much in {h} of {n} years{_last}, {verdict}.")
    others = [f for f in flood if f is not near and f.get('hist_n')]
    if others and all(f['hist_hits'] <= f['hist_n'] * 0.05 for f in others):
        _mx = max(f['hist_hits'] for f in others)
        out += (" Elsewhere on the warren it is less likely still: no other area's remaining need has "
                + ("ever been met in the record." if _mx == 0 else
                   f"been met in more than {_mx} of {others[0]['hist_n']} years."))
    return out


def flood_outlook(wells_path, valley_df, year, month,
                  eq_csv=FLOOD_EQ_CSV, wells_csv=FLOOD_WELLS_CSV):
    """How much rain this winter would bring the water table to the surface.

    LIVE, not climatological (Martin's ruling, 2026-11-06): the published
    per-well pflood values use the FITTED climatological summer minimum h_0,
    whereas this substitutes THIS year's observed summer-minimum depth into the
    cluster's own published equation P_flood = A*d + B, where d is the summer
    minimum as a POSITIVE depth below ground.

    It reports a REQUIRED RAINFALL against climatology, never a probability:
    the equations give a threshold, and a percentage would claim more than they
    support. Returns [] if the pipeline outputs are not beside the report.
    """
    try:
        eq = pd.read_csv(eq_csv)
        mem = pd.read_csv(wells_csv)
    except Exception:
        return []
    try:
        dfs = load_depth_from_surface(wells_path)
    except Exception:
        return []

    # this year's summer minimum per well: the deepest (most negative) reading
    # from April to the report month
    dmin = {}
    for name, series in dfs.items():
        vals = [v for d, v in series
                if d is not None and pd.notna(v)
                and pd.Timestamp(d).year == year and 4 <= pd.Timestamp(d).month <= month]
        if vals:
            dmin[str(name).strip().lower()] = -min(vals)      # positive = below ground

    cl = {}
    for _, r in mem.iterrows():
        try:
            cl[str(r['well']).strip().lower()] = f"C{int(r['cluster'])}"
        except (TypeError, ValueError):
            continue

    rain = {}
    for _, r in valley_df.iterrows():
        try:
            if pd.notna(r.get('rain')):
                rain[(int(r['year']), int(r['month']))] = float(r['rain'])
        except (TypeError, ValueError):
            continue

    # The flood equations are fitted on the warren's rain, not RAF Valley's (D-394): a month the pipeline's record holds takes its
    # value, and a later month is RAF Valley's times the same factor. Without the file the equations predate the change.
    try:
        rr = pd.read_csv(RAIN_RECORD_CSV, parse_dates=['Date']).dropna(subset=['P_m', 'valley_m'])
        v = rr[rr['source'].str.startswith('RAF Valley')]
        factor = v['P_m'].sum() / v['valley_m'].sum()
        rain = {k: x * factor for k, x in rain.items()}
        rain.update({(d.year, d.month): p * 1000.0 for d, p in zip(rr['Date'], rr['P_m'])})
    except FileNotFoundError:
        pass

    out = []
    for _, e in eq.iterrows():
        cname = str(e['Cluster']).strip()
        ds = [d for w, d in dmin.items() if cl.get(w) == cname]
        if not ds:
            continue
        d = float(np.mean(ds))
        need = float(e['slope_A']) * d + float(e['intercept_B'])
        months = [int(x) for x in str(e['months_in_horizon']).split(',')]
        # THE WINDOW IS ANCHORED TO OCTOBER, and before 1.7.8 it was anchored to the
        # report's own year, which is only the same thing from October to December.
        # Measured 2026-11-07: for a JANUARY report (year=2027, month=1) the old
        # expression put October in 2027 - eight months in the FUTURE - and summed
        # January and February while omitting October, November and December
        # entirely; February's rain had not fallen, so it contributed 0 and the
        # error showed as a silent undercount of three autumn months. October to
        # December was correct, which is every issue published so far.
        wsy = year if month >= 10 else year - 1          # the window's October
        ym_of = lambda m: (wsy if m >= 10 else wsy + 1, m)
        elapsed = [ym_of(m) for m in months if ym_of(m) <= (year, month)]
        so_far = sum(rain.get(ym, 0.0) for ym in elapsed)
        _end_y, _end_m = ym_of(months[-1])
        # 1.8.2 (Martin, 2026-12-05: "flooding looks unlikely this year, how does it compare to
        # the previous rainfall record, will it flood in jan?"). The RAINFALL still needed over
        # the window's remaining months, and in how many complete years of the RAF Valley record
        # those same months brought at least that much. A count from the record, stated as such:
        # it is not a flood probability (the 2026-11-06 ruling stands - the equations give a
        # threshold, and the record says how often rain has met it).
        rest = max(need - so_far, 0.0)
        todo = [m for m in months if ym_of(m) > (year, month)]
        hits, n_yr, hit_years = 0, 0, []
        if todo:
            for y0 in sorted({y for (y, _m) in rain}):
                yms = [(y0 if m >= 10 else y0 + 1, m) for m in todo]
                if all(ym in rain for ym in yms) and y0 != wsy:
                    n_yr += 1
                    if sum(rain[ym] for ym in yms) >= rest:
                        hits += 1
                        hit_years.append(y0)
        out.append({
            'cluster': cname, 'label': str(e['Label']), 'n_wells': len(ds),
            'd_m': d, 'need_mm': need, 'clim_mm': float(e['P_clim_total_mm']),
            'horizon': str(e['horizon_months']), 'months': months,
            'so_far_mm': so_far,
            # The window, so the page can say BY WHAT DATE (Martin, 2026-11-07:
            # "it doesnt say what the window is c1 495mm by what date?"). It was
            # computed all along and never printed: C1 peaks in January over four
            # months, C2-C5 in February over five, so there is no single date and
            # the table has to carry it per cluster.
            'window_from': pd.Timestamp(wsy, 10, 1),
            'window_to': pd.Timestamp(_end_y, _end_m, 1),
            'n_months': len(months), 'n_elapsed': len(elapsed),
            'rest_mm': rest, 'todo_months': todo,
            'hist_hits': hits, 'hist_n': n_yr, 'hist_years': hit_years,
            'ratio': need / float(e['P_clim_total_mm']) if float(e['P_clim_total_mm']) else None,
        })
    return out


def create_difference_map(results, title, filepath, extent=MAP_EXTENT,
                          hillshade=None, hs_extent=None, kml_dir=None,
                          cluster_regions=True):
    """
    Create an interpolated difference map as a PNG.
    Overlays interpolation on DEM hillshade with KML feature layers.

    cluster_regions (default True) outlines the five SSM cluster regions from
    cluster_regions.kml when that file is present; it is silently skipped when
    it is not, so a clone without the layer produces the pre-v1.4.0 map.
    """
    try:
        from scipy.interpolate import griddata
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.colors import BoundaryNorm
        from matplotlib.patches import Polygon as MplPolygon
    except ImportError:
        print("    Warning: scipy/matplotlib not available, skipping map")
        return

    valid = [(e, n, z) for e, n, z in results if not np.isnan(z) and z != 0]
    if len(valid) < 4:
        print(f"    Warning: Only {len(valid)} valid points, need >=4 for interpolation")
        return

    es = np.array([v[0] for v in valid])
    ns = np.array([v[1] for v in valid])
    zs = np.array([v[2] for v in valid])

    # Interpolation grid
    grid_e = np.arange(extent['e_min'], extent['e_max'], extent['resolution'])
    grid_n = np.arange(extent['n_min'], extent['n_max'], extent['resolution'])
    grid_e, grid_n = np.meshgrid(grid_e, grid_n)
    # Linear (Delaunay) interpolation — mathematically bounded by the surrounding
    # well values, so it cannot overshoot into phantom highs/lows across sparse
    # patches. Matches the pipeline's add_idw_surface (griddata method='linear')
    # and the MSL map below. (Cubic previously overshot; the global-range clamp
    # could not fix it because it pinned overshoots to the far-field extremes.)
    grid_z = griddata((es, ns), zs, (grid_e, grid_n), method='linear')

    # Safety net only (linear is already bounded): guard against any stray NaN edge.
    grid_z = np.clip(grid_z, np.nanmin(zs), np.nanmax(zs))

    # ── Figure ──
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))

    # 1. Hillshade base
    if hillshade is not None and hs_extent is not None:
        ax.imshow(hillshade, cmap='gray', extent=hs_extent, origin='upper',
                  aspect='equal', alpha=1.0, vmin=0.2, vmax=1.0)

    # 2. Colour scale
    if np.nanmin(zs) >= -0.01:
        # All rising — sequential blue
        z_max = np.nanmax(zs) + 0.05
        boundaries = np.linspace(0, z_max, 11)
        cmap = plt.cm.Blues
    elif np.nanmax(zs) <= 0.01:
        # All falling — sequential red reversed
        z_min = np.nanmin(zs) - 0.05
        boundaries = np.linspace(z_min, 0, 11)
        cmap = plt.cm.Reds_r
    else:
        # Mixed — diverging
        neg_bounds = np.linspace(np.nanmin(zs) - 0.02, 0, 6)
        pos_bounds = np.linspace(0, np.nanmax(zs) + 0.02, 6)[1:]
        boundaries = np.concatenate([neg_bounds, pos_bounds])
        cmap = plt.cm.RdYlBu

    norm = BoundaryNorm(boundaries, cmap.N)

    # 3. Interpolated surface
    alpha = 0.55 if hillshade is not None else 0.8
    im = ax.pcolormesh(grid_e, grid_n, grid_z, cmap=cmap, norm=norm, alpha=alpha)

    # 4. KML overlays
    kml_handles = []
    if kml_dir:
        kml_handles = add_kml_features(ax, kml_dir, include_streams=False,
                                       cluster_regions=cluster_regions)

    # 5. Well points
    ax.scatter(es, ns, c=zs, cmap=cmap, norm=norm,
               edgecolors='black', linewidth=0.5, s=30, zorder=5)

    # 6. Colorbar
    cbar = plt.colorbar(im, ax=ax, label='Water level change (m)',
                        boundaries=boundaries, ticks=boundaries)
    cbar.ax.tick_params(labelsize=7)

    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_xlabel('Easting (m)')
    ax.set_ylabel('Northing (m)')
    ax.set_aspect('equal')
    ax.set_xlim(extent['e_min'], extent['e_max'])
    ax.set_ylim(extent['n_min'], extent['n_max'])

    if hillshade is None:
        ax.grid(True, alpha=0.3)

    if kml_handles:
        ax.legend(handles=kml_handles, loc='lower left', fontsize=7, framealpha=0.8)

    plt.tight_layout()
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"    Map saved to {os.path.basename(filepath)}")


# ─── Met Report ──────────────────────────────────────────────────────────────

def generate_met_summary(valley_df, year, month, wu_result=None, wu_warnings=None,
                         wu_result_2=None, wu_warnings_2=None,
                         wu_station=None, wu_station_2=None):
    """Generate a meteorological summary for a given month."""
    row = valley_df[(valley_df['year'] == year) & (valley_df['month'] == month)]

    lines = []
    lines.append(f"## Meteorological Summary — {MONTH_NAMES[month]} {year}")

    # ── Valley data ──
    if row.empty:
        lines.append(f"\n*RAF Valley data not yet available for {MONTH_NAMES[month]} {year}.*")
        rain = None
    else:
        row = row.iloc[0]
        rain = row['rain']
        tmax = row['tmax']
        tmin = row['tmin']
        sun = row['sun']
        af = row['af']

        # Historical context (1991-2020 normals)
        month_data = valley_df[valley_df['month'] == month].dropna(subset=['rain'])
        recent = month_data[(month_data['year'] >= 1991) & (month_data['year'] <= 2020)]
        avg_data = recent if len(recent) > 10 else month_data

        avg_rain = avg_data['rain'].mean()
        avg_tmax = avg_data['tmax'].mean()
        avg_tmin = avg_data['tmin'].mean()
        avg_sun = avg_data['sun'].dropna().mean()

        rank = (month_data['rain'] < rain).sum() / len(month_data) * 100 if rain is not None else None

        yr_min = valley_df['year'].min()
        lines.append(f"### RAF Valley ({yr_min}–{year} record)")
        lines.append("")

        if rain is not None:
            pct_of_avg = (rain / avg_rain * 100) if avg_rain > 0 else 0
            rain_desc = "above" if rain > avg_rain else "below"
            well_prefix = 'well ' if abs(pct_of_avg - 100) > 30 else ''
            lines.append(
                f"**Rainfall**: {rain:.1f} mm — {pct_of_avg:.0f}% of the 1991–2020 average "
                f"({avg_rain:.1f} mm), {well_prefix}{rain_desc} normal."
            )
            if rank is not None:
                if rank > 90:
                    lines.append(f"This ranks as an exceptionally wet {MONTH_NAMES[month]} (top {100-rank:.0f}% of record).")
                elif rank > 75:
                    lines.append(f"This was a wetter than typical {MONTH_NAMES[month]} (top {100-rank:.0f}%).")
                elif rank < 10:
                    lines.append(f"This was an unusually dry {MONTH_NAMES[month]} (bottom {rank:.0f}% of record).")
                elif rank < 25:
                    lines.append(f"This was a drier than typical {MONTH_NAMES[month]}.")

        lines.append("")
        lines.append(
            f"**Temperature**: Max {tmax:.1f}°C (avg {avg_tmax:.1f}°C), "
            f"Min {tmin:.1f}°C (avg {avg_tmin:.1f}°C). "
            f"{'Milder' if tmin > avg_tmin else 'Cooler'} than average."
        )
        if af > 0:
            lines.append(f"There {'was' if int(af) == 1 else 'were'} {int(af)} day{'s' if int(af) != 1 else ''} of air frost.")
        else:
            lines.append("No air frost recorded.")

        if sun is not None and avg_sun is not None:
            lines.append(
                f"**Sunshine**: {sun:.1f} hours "
                f"({'above' if sun > avg_sun else 'below'} average of {avg_sun:.1f} hours)."
            )

        # Previous month comparison
        prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
        prev_row = valley_df[(valley_df['year'] == prev_year) & (valley_df['month'] == prev_month)]
        if not prev_row.empty and rain is not None:
            prev_rain = prev_row.iloc[0]['rain']
            if prev_rain is not None:
                lines.append("")
                lines.append(
                    f"Compared to {MONTH_NAMES[prev_month]}, rainfall "
                    f"{'increased' if rain > prev_rain else 'decreased'} "
                    f"from {prev_rain:.1f} mm to {rain:.1f} mm."
                )

        # Rolling 12 months (2026-11-06). The old Oct->month cumulative compared
        # unequal windows in October and November - see rolling_year_rain().
        cum_rain, avg_cum, n_cur = rolling_year_rain(valley_df, year, month)
        if avg_cum > 0:
            lines.append("")
            start_y, start_m = _month_back(year, month, 11)
            lines.append(
                f"**Rolling year** ({MONTH_NAMES[start_m]} {start_y}–{MONTH_NAMES[month]} {year}): "
                f"rainfall {cum_rain:.0f} mm "
                f"({'above' if cum_rain > avg_cum else 'below'} the 1991–2020 average of "
                f"{avg_cum:.0f} mm, {cum_rain/avg_cum*100:.0f}%)."
                + ("" if n_cur == 12 else
                   f" _Only {n_cur} of the 12 months are published._")
            )

    # ── Weather Underground local stations ──
    # One block per gauge. Since v1.3.0 a second local gauge may be reported
    # alongside the first; the loop skips a missing or duplicate secondary.
    seen_stations = set()
    # A gauge that could not be read is SAID so, not silently omitted. Before
    # 1.7.2 the block was skipped and the newsletter simply had no local gauge
    # and no rainfall-pattern paragraph, which is what Martin noticed on the
    # October issue - the absence looked like a quiet month rather than a
    # broken feed (T-163).
    _missing = []
    for _st, _res, _warns in ((wu_station, wu_result, wu_warnings),
                              (wu_station_2, wu_result_2, wu_warnings_2)):
        if _st and _res is None:
            _why = (_warns[0].split(": ", 1)[-1] if _warns else "no data returned")
            _missing.append(f"{_st} ({_why})")
    if _missing:
        lines.append("")
        lines.append(f"**Local gauges unavailable this month**: "
                     f"{'; '.join(_missing)}. The rainfall figures above are RAF "
                     f"Valley, the regional reference, which is unaffected; the "
                     f"within-month rainfall pattern is normally read from the "
                     f"local gauges and is therefore not reported this issue.")
    for res, warns in ((wu_result, wu_warnings), (wu_result_2, wu_warnings_2)):
        if res is None or res['station'] in seen_stations:
            continue
        seen_stations.add(res['station'])
        lines.append("")
        lines.append(f"### Local station: {res['station']} (Weather Underground)")
        lines.append("")
        lines.append(
            f"Monthly precipitation: {res['total_mm']:.1f} mm "
            f"({res['days_with_data']}/{res['days_expected']} days recorded)."
        )
        if res['spike_warning']:
            lines.append(f"*Note: {res['spike_warning']}*")
            lines.append(
                f"Adjusted total (excluding spikes): {res['total_excl_spikes_mm']:.1f} mm."
            )

        if warns:
            lines.append("")
            lines.append("**⚠ Data quality warnings:**")
            for w in warns:
                lines.append(f"- {w}")

    return '\n'.join(lines)


# ─── Difference Summary Table ────────────────────────────────────────────────

def generate_difference_table(results, coords, label, dry=None):
    """Generate a markdown table of water level differences."""
    lines = []
    lines.append(f"\n## Water Level Changes: {label}")
    lines.append("")
    lines.append("| Well | E | N | Change (m) |")
    lines.append("|------|---|---|-----------|")

    name_lookup = {(e, n): name for name, (e, n) in coords.items()}

    for e, n, z in sorted(results, key=lambda x: x[2], reverse=True):
        name = name_lookup.get((e, n), '?')
        if not np.isnan(z):
            lines.append(f"| {name} | {e:.0f} | {n:.0f} | {z:+.2f} |")

    valid_z = [z for _, _, z in results if not np.isnan(z)]
    if valid_z:
        lines.append("")
        if dry:
            # A dry well has no level to difference, so it cannot appear above;
            # naming it is the difference between "not read" and "read, and dry".
            bits = ", ".join(f"{w} ({d:.2f} m)" if d is not None else w
                             for w, (_n, d) in sorted(dry.items()))
            lines.append(f"**Dry this round** ({len(dry)}): {bits}. "
                         f"Depth below ground at which the well was found dry.")
            lines.append("")
        lines.append(
            f"**Summary**: {len(valid_z)} wells measured. "
            f"Mean change: {np.mean(valid_z):+.2f} m, "
            f"Range: {min(valid_z):+.2f} to {max(valid_z):+.2f} m."
        )
        rising = sum(1 for z in valid_z if z > 0.01)
        falling = sum(1 for z in valid_z if z < -0.01)
        stable = len(valid_z) - rising - falling
        lines.append(f"Rising: {rising}, Falling: {falling}, Stable (±0.01m): {stable}")

    return '\n'.join(lines)


# ─── PDF Report Generation ───────────────────────────────────────────────────

def _flat_jpeg(path, quality=80):
    """A JPEG copy of a chart/map PNG, flattened onto white, for embedding.

    Measured 2026-11-06: reportlab 5.1.0 embeds these PNGs LOSSLESSLY and keeps
    their alpha as a soft mask - about 2,632 K per map against 427 K for the
    same map in the September issue, which is JPEG at the same 271 ppi. That
    alone took the October issue to 7.79 MB against 0.90-2.53 MB for every
    previous one, with no visual gain. Quality 80 is the project's own choice
    for embedded images (CLAUDE.md on export_master_pdf.py: "exports JPEG at
    quality 80 because that is what Martin does by hand"), and this is the same
    class of fault as W126 - a size jump that is the image filter, not the
    toolchain it would be easy to blame.

    Falls back to the original path if anything goes wrong: a bigger PDF is a
    far smaller problem than no PDF.
    """
    try:
        from PIL import Image as _PILImage
        im = _PILImage.open(path)
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA')
            bg = _PILImage.new('RGB', im.size, (255, 255, 255))
            bg.paste(im, mask=im.split()[-1])
            im = bg
        else:
            im = im.convert('RGB')
        out = os.path.splitext(path)[0] + '_embed.jpg'
        im.save(out, 'JPEG', quality=quality, optimize=True)
        return out
    except Exception as _e:
        print(f"    ! could not JPEG {os.path.basename(path)} for embedding "
              f"({type(_e).__name__}); using it as is")
        return path


def generate_pdf_report(output_dir, year, month, met_text,
                        mom_results, mom_d1, mom_d2,
                        yoy_results, yoy_d1, yoy_d2,
                        low_results, low_d1, low_d2,
                        coords, wu_result=None, wu_warnings=None,
                        valley_df=None, wells=None, dates=None, latest_idx=None,
                        round_date=None, wu_station=None,
                        wu_result_2=None, wu_station_2=None, annual_min=None,
                        month_series=None, month_series_path=None, flood=None,
                        dry=None):
    """
    Generate a PDF report in the style of the Newborough Warren
    Weather & Water Watch newsletter.
    """
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm, cm
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.colors import HexColor
        from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
        from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                        Image, Table, TableStyle, PageBreak,
                                        KeepTogether)
    except ImportError:
        print("    Warning: reportlab not available, skipping PDF generation")
        return None

    pdf_path = os.path.join(output_dir, f"Newborough_Water_Watch_{year}_{month:02d}.pdf")

    doc = SimpleDocTemplate(
        pdf_path, pagesize=A4,
        leftMargin=20*mm, rightMargin=20*mm,
        topMargin=20*mm, bottomMargin=20*mm
    )

    # ── Styles ──
    styles = getSampleStyleSheet()

    style_title = ParagraphStyle(
        'ReportTitle', parent=styles['Title'],
        fontSize=20, spaceAfter=6*mm, textColor=HexColor('#1a5276'),
        fontName='Helvetica-Bold'
    )
    style_h2 = ParagraphStyle(
        'ReportH2', parent=styles['Heading2'],
        fontSize=14, spaceBefore=6*mm, spaceAfter=3*mm,
        textColor=HexColor('#2e86c1'), fontName='Helvetica-Bold'
    )
    style_h3 = ParagraphStyle(
        'ReportH3', parent=styles['Heading3'],
        fontSize=11, spaceBefore=4*mm, spaceAfter=2*mm,
        textColor=HexColor('#2874a6'), fontName='Helvetica-Bold'
    )
    style_body = ParagraphStyle(
        'ReportBody', parent=styles['Normal'],
        fontSize=10, leading=14, spaceAfter=3*mm,
        alignment=TA_JUSTIFY, fontName='Helvetica'
    )
    style_caption = ParagraphStyle(
        'Caption', parent=styles['Normal'],
        fontSize=9, leading=12, spaceAfter=4*mm,
        alignment=TA_CENTER, fontName='Helvetica-Oblique',
        textColor=HexColor('#666666')
    )
    style_warning = ParagraphStyle(
        'Warning', parent=styles['Normal'],
        fontSize=10, leading=13, spaceAfter=3*mm,
        fontName='Helvetica-Oblique', textColor=HexColor('#c0392b')
    )

    story = []

    # ── Title ──
    story.append(Paragraph(
        f"Newborough Warren Weather &amp; Water Watch: {MONTH_NAMES[month]} {year}",
        style_title
    ))
    story.append(Spacer(1, 4*mm))

    # ── Weather summary section ──
    story.append(Paragraph("Weather Summary", style_h2))

    # Build weather stats table
    valley_row = None
    if valley_df is not None:
        vr = valley_df[(valley_df['year'] == year) & (valley_df['month'] == month)]
        if not vr.empty:
            valley_row = vr.iloc[0]

    # Valley historical averages
    avg_rain = avg_tmax = avg_tmin = None
    if valley_df is not None:
        month_data = valley_df[valley_df['month'] == month].dropna(subset=['rain'])
        recent = month_data[(month_data['year'] >= 1991) & (month_data['year'] <= 2020)]
        avg_data = recent if len(recent) > 10 else month_data
        avg_rain = avg_data['rain'].mean()
        avg_tmax = avg_data['tmax'].mean()
        avg_tmin = avg_data['tmin'].mean()

    def _wu_rain_str(res):
        """Published total for a gauge: spike-adjusted where a spike was flagged."""
        if not res:
            return 'N/A'
        total = res['total_excl_spikes_mm'] if res['spike_warning'] else res['total_mm']
        return f"{total:.1f} mm"

    # A second local gauge earns a column only if it exists and is a DIFFERENT
    # station; otherwise the table keeps its original four-column shape.
    show_second = (
        wu_result_2 is not None
        and wu_result is not None
        and wu_result_2['station'] != wu_result['station']
    )

    local_headers = [f'Local Gauge\n({wu_station or "local"})']
    local_rain = [_wu_rain_str(wu_result) if wu_result else 'N/A']
    if show_second:
        local_headers.append(f'Local Gauge\n({wu_station_2 or wu_result_2["station"]})')
        local_rain.append(_wu_rain_str(wu_result_2))

    table_data = [
        ['Metric'] + local_headers + ['RAF Valley', f'Typical {MONTH_NAMES[month]}*']
    ]

    valley_rain_str = f"{valley_row['rain']:.1f} mm" if valley_row is not None and valley_row['rain'] is not None else 'N/A'
    avg_rain_str = f"~{avg_rain:.1f} mm" if avg_rain else 'N/A'
    table_data.append(['Total Rainfall'] + local_rain + [valley_rain_str, avg_rain_str])

    # Temperature is RAF Valley only - the PWS gauges are read for rainfall.
    blanks = [''] * len(local_headers)

    valley_tmax_str = f"{valley_row['tmax']:.1f} C" if valley_row is not None else 'N/A'
    avg_tmax_str = f"{avg_tmax:.1f} C" if avg_tmax else 'N/A'
    table_data.append(['Average Highs'] + blanks + [valley_tmax_str, avg_tmax_str])

    valley_tmin_str = f"{valley_row['tmin']:.1f} C" if valley_row is not None else 'N/A'
    avg_tmin_str = f"{avg_tmin:.1f} C" if avg_tmin else 'N/A'
    table_data.append(['Average Lows'] + blanks + [valley_tmin_str, avg_tmin_str])

    # Widths must stay inside the 170 mm text block (A4 less 20 mm margins).
    col_widths = ([32*mm] + [34*mm] * len(local_headers) + [32*mm, 36*mm]
                  if show_second else [35*mm, 40*mm, 35*mm, 40*mm])
    tbl = Table(table_data, colWidths=col_widths)
    tbl.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), HexColor('#2e86c1')),
        ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#ffffff')),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.5, HexColor('#cccccc')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#f8f9fa'), HexColor('#ffffff')]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(tbl)
    story.append(Paragraph("*Based on 1991-2020 Met Office climate averages (RAF Valley).", style_caption))

    # Rainfall narrative
    if valley_row is not None and valley_row['rain'] is not None and avg_rain:
        rain = valley_row['rain']
        pct = rain / avg_rain * 100
        if pct > 130:
            rain_narrative = (
                f"{MONTH_NAMES[month]} was exceptionally wet, with {rain:.1f} mm recorded at "
                f"RAF Valley - that is {pct:.0f}% of the long-term average ({avg_rain:.1f} mm). "
            )
        elif pct > 110:
            rain_narrative = (
                f"{MONTH_NAMES[month]} was wetter than average, with {rain:.1f} mm recorded at "
                f"RAF Valley ({pct:.0f}% of the {avg_rain:.1f} mm average). "
            )
        elif pct < 70:
            rain_narrative = (
                f"{MONTH_NAMES[month]} was notably dry, with just {rain:.1f} mm at "
                f"RAF Valley - only {pct:.0f}% of the average ({avg_rain:.1f} mm). "
            )
        elif pct < 90:
            rain_narrative = (
                f"{MONTH_NAMES[month]} was drier than average, with {rain:.1f} mm at "
                f"RAF Valley ({pct:.0f}% of the {avg_rain:.1f} mm average). "
            )
        else:
            rain_narrative = (
                f"{MONTH_NAMES[month]} saw {rain:.1f} mm at RAF Valley, "
                f"close to the {avg_rain:.1f} mm average ({pct:.0f}%). "
            )

        if valley_row['tmin'] > avg_tmin:
            rain_narrative += (
                f"Temperatures were milder than usual with lows of {valley_row['tmin']:.1f} C "
                f"(average {avg_tmin:.1f} C)."
            )
        else:
            rain_narrative += (
                f"Temperatures were cooler than average with lows of {valley_row['tmin']:.1f} C "
                f"(average {avg_tmin:.1f} C)."
            )
        story.append(Paragraph(rain_narrative, style_body))

    # Rainfall pattern through the month (primary gauge's daily record only)
    pattern_text = rainfall_pattern_prose(wu_result)
    if pattern_text:
        story.append(Paragraph(pattern_text, style_body))

    # Hydrological year context
    if valley_df is not None and valley_row is not None:
        cum, avg_cum, n_cur = rolling_year_rain(valley_df, year, month)
        if avg_cum > 0:
            start_y, start_m = _month_back(year, month, 11)
            story.append(Paragraph(
                f"Rainfall over the twelve months to {MONTH_NAMES[month]} {year} "
                f"(from {MONTH_NAMES[start_m]} {start_y}) stands at {cum:.0f} mm, "
                f"which is {cum/avg_cum*100:.0f}% of the 1991–2020 average for the same "
                f"twelve-month window ({avg_cum:.0f} mm)."
                + ("" if n_cur == 12 else
                   f" Only {n_cur} of the twelve months are published so far."),
                style_body
            ))

    # WU warnings
    if wu_warnings:
        for w in wu_warnings:
            story.append(Paragraph(f"Data quality note: {w}", style_warning))

    # ── Water levels section ──
    story.append(Paragraph("Local Water Levels", style_h2))

    # Count brimming wells (water within 5cm of surface)
    brimming = 0
    if wells and dates and latest_idx is not None:
        for well in wells:
            levels = well['levels']
            if latest_idx < len(levels):
                v = levels[latest_idx]
                if pd.notna(v):
                    try:
                        # In the measured sheet, low depth = high water
                        # But we're using Absolute Level — can't determine depth from surface
                        pass
                    except (ValueError, TypeError):
                        pass

    n_wells = len(mom_results) if mom_results else 0
    valid_z = [z for _, _, z in mom_results] if mom_results else []
    rising = sum(1 for z in valid_z if z > 0.01)
    falling = sum(1 for z in valid_z if z < -0.01)
    stable = n_wells - rising - falling
    mean_change = np.mean(valid_z) if valid_z else 0

    summary_text = (
        f"The latest well round on {round_date.strftime('%d/%m/%Y') if round_date is not None else 'N/A'} "
        f"covered {n_wells} monitoring dipwells across the reserve. "
    )
    if rising > falling:
        summary_text += (
            f"Water levels are predominantly rising: {rising} wells showed increases, "
            f"{falling} showed decreases, and {stable} were stable. "
            f"The mean change was {mean_change:+.2f} m."
        )
    elif falling > rising:
        summary_text += (
            f"Water levels are predominantly falling: {falling} wells showed decreases, "
            f"{rising} showed increases, and {stable} were stable. "
            f"The mean change was {mean_change:+.2f} m."
        )
    else:
        summary_text += f"The mean change was {mean_change:+.2f} m."
    story.append(Paragraph(summary_text, style_body))

    # Dry wells: read, but with no level to difference (Martin, 2026-11-06)
    if dry:
        _bits = ", ".join(f"{w} ({d:.2f} m)" if d is not None else w
                          for w, (_n, d) in sorted(dry.items()))
        story.append(Paragraph(
            f"<b>Dry this round ({len(dry)}):</b> {_bits}. These wells were visited and "
            f"found dry, the figure being the depth below ground at which the dipper "
            f"reached the bottom; they have no water level to compare, which is why they "
            f"do not appear in the tables below.", style_body))

    # ── Month-on-month map ──
    if mom_results and mom_d1 and mom_d2:
        mom_label = f"{mom_d1.strftime('%b%y')}-{mom_d2.strftime('%b%y')}"
        map_path = os.path.join(output_dir, f"map_month_{mom_label}.png")
        if os.path.exists(map_path):
            story.append(Paragraph(
                f"Month-on-Month Change: {mom_d1.strftime('%b %Y')} to {mom_d2.strftime('%b %Y')}",
                style_h3
            ))
            img = Image(_flat_jpeg(map_path), width=160*mm, height=130*mm)
            story.append(img)
            story.append(Paragraph(
                f"Water level change (m) from {mom_d1.strftime('%b %Y')} to "
                f"{mom_d2.strftime('%b %Y')}. "
                f"Blue = rising, red = falling.",
                style_caption
            ))
            _sp = spatial_pattern_prose(mom_results, coords)
            if _sp:
                story.append(Paragraph(_sp, style_body))
            _cc = cluster_changes(mom_results, coords)
            if _cc:
                story.append(Paragraph(cluster_pattern_prose(_cc), style_caption))

    # ── Annual minimum and recovery since it (1.6.0) ──
    if annual_min is not None and annual_min.get('at_minimum'):
        story.append(Paragraph("Annual Minimum", style_h3))
        _txt = (f"This round is the lowest of the year so far: averaged over the "
                f"{annual_min['n_wells']} wells read in every round since April, "
                f"{MONTH_NAMES[month]}'s level is below every earlier month, so water levels "
                f"have not yet begun their annual recovery.")
        _p, _v = annual_min.get('prev'), annual_min.get('vs_prev_min')
        if _p and _v:
            _pm = pd.Timestamp(*_p['ym'], 1).strftime('%B %Y')
            _dir = "lower" if _v[0] < 0 else "higher"
            _txt += (f" Last year's minimum came in {_pm}; across {_v[1]} wells this "
                     f"month's level is {abs(_v[0]):.2f} m {_dir} than it.")
        story.append(Paragraph(_txt, style_body))
    # 1.8.0 (Martin, 2026-12-05): the comparison with past minima sits UNDER its heading, and
    # "Every <month> So Far" follows the minima straight away - both answer "how does now compare
    # with earlier years"; the maps of this year's recovery come after them.
    if annual_min is not None and annual_min.get('decade'):
        _d = annual_min['decade']
        _lo = max(_d, key=lambda d: d['diff'])
        _below = sum(d['diff'] < 0 for d in _d)
        _lom = pd.Timestamp(*_lo['ym'], 1).strftime('%B %Y')
        _rel = "below" if _lo['diff'] < 0 else "above"
        story.append(Paragraph("Annual Minima of Previous Years", style_h3))
        story.append(Paragraph(
            f"Against the last {len(_d)} years: the deepest annual minimum of those years was {_lom}. "
            f"{MONTH_NAMES[month]}'s level is {abs(_lo['diff']):.2f} m {_rel} it (across {_lo['n']} wells "
            f"read on both occasions), and lower than {_below} of the {len(_d)} annual minima.",
            style_body))
        _cp = annual_min.get('chart_path')
        if _cp and os.path.exists(_cp):
            story.append(Image(_flat_jpeg(_cp), width=150*mm, height=150*mm*4.2/8))
            story.append(Paragraph(
                f"Each summer's annual minimum relative to {MONTH_NAMES[month]} {year}, compared well "
                f"by well. Below the line, that year's low was lower than this month; the darker bar is "
                f"the lowest of the period.", style_caption))

    # ── Each same month, against this one (straight after the minima) ──
    if month_series and month_series_path and os.path.exists(month_series_path):
        story.append(Paragraph(f"Every {MONTH_NAMES[month]} So Far", style_h3))
        story.append(Paragraph(month_series_prose(month_series, year, month), style_body))
        story.append(Image(_flat_jpeg(month_series_path), width=150*mm, height=150*mm*4.2/8))
        story.append(Paragraph(
            f"Each earlier {MONTH_NAMES[month]} relative to {MONTH_NAMES[month]} {year}, "
            f"compared well by well. Above the line, that year was higher than now; below it, lower.",
            style_caption))

    if annual_min is not None and annual_min.get('decade'):
        # Where this year's low was, and how far it has come back - unconditionally.
        # Until 1.7.5 this was an `elif` on the block above and a section guarded by
        # `low_d1 != mom_d1`, so it printed in neither of the two cases that matter:
        # the elif needs NO past minima (never, with 21 years of record), and the
        # guard drops the sentence precisely when the low IS last month, which is the
        # usual case in autumn. The October 2026 issue therefore never said that the
        # low was September or that the warren had risen 0.07 m since it.
        if not annual_min.get('at_minimum'):
            _yl = pd.Timestamp(*annual_min['ym'], 1)
            _lr = [z for _, _, z in low_results if not np.isnan(z)] if low_results else []
            _s = f"This year's lowest round was {_yl.strftime('%B %Y')}"
            if _lr:
                _m = float(np.mean(_lr))
                _s += (f"; since it the water table has {'risen' if _m > 0 else 'fallen'} "
                       f"{abs(_m):.2f} m across {len(_lr)} wells")
        else:
            _s = None
        # 1.8.1: the sentence sat between "Every <month>" and the next heading, belonging to
        # neither (Water Watch Nov session, 2026-12-05). When the Recovery section follows it
        # says the same thing with the largest rise, so the sentence is dropped; otherwise it
        # goes under the Difference heading.
        _rec_map = (os.path.join(output_dir, f"map_cumulative_{low_d1.strftime('%b%y')}-{low_d2.strftime('%b%y')}.png")
                    if (low_results and low_d1 and low_d2 and low_d1 != mom_d1) else None)
        if _rec_map and os.path.exists(_rec_map):
            _s = None
        _mp = annual_min.get('map_path')
        if _s and not (_mp and os.path.exists(_mp)):
            story.append(Paragraph(_s + ".", style_body))
        if _mp and os.path.exists(_mp):
            _lt = annual_min['lowest_ts'].strftime('%b %Y')
            story.append(Paragraph(
                f"Difference from the Lowest Minimum: {_lt} to {MONTH_NAMES[month][:3]} {year}", style_h3))
            if _s:
                story.append(Paragraph(_s + ".", style_body))
            story.append(Image(_flat_jpeg(_mp), width=160*mm, height=130*mm))
            # No apposition in the August case: "from Aug 2026, the August baseline"
            # says it twice, and the note below already says what the baseline is.
            _base_desc = ("" if annual_min.get('baseline_is_august')
                          else ", this summer's lowest round, there being no August round that year")
            _cap = (f"Water level change (m) from {_lt}{_base_desc} to "
                    f"{MONTH_NAMES[month]} {year}. Blue = higher now, red = lower now.")
            if annual_min.get('baseline_note'):
                _cap += " " + annual_min['baseline_note']
            story.append(Paragraph(_cap, style_caption))
            if annual_min.get('baseline_res'):
                _sp = spatial_pattern_prose(annual_min['baseline_res'], coords,
                                            ref=mom_results, ref_name="month-on-month")
                if _sp:
                    story.append(Paragraph(_sp, style_body))
    if low_results and low_d1 and low_d2 and low_d1 != mom_d1:
        low_label = f"{low_d1.strftime('%b%y')}-{low_d2.strftime('%b%y')}"
        map_path = os.path.join(output_dir, f"map_cumulative_{low_label}.png")
        if os.path.exists(map_path):
            story.append(Paragraph(
                f"Recovery since the Annual Minimum: {low_d1.strftime('%b %Y')} to {low_d2.strftime('%b %Y')}",
                style_h3
            ))
            low_valid = [z for _, _, z in low_results if not np.isnan(z)]
            if low_valid:
                _m = float(np.mean(low_valid))
                _verb = "risen" if _m > 0 else "fallen"
                story.append(Paragraph(
                    f"Since the annual minimum in {low_d1.strftime('%B %Y')}, water levels have {_verb} "
                    f"by an average of {abs(_m):.2f} m across {len(low_valid)} wells; "
                    f"the largest rise was {max(low_valid):+.2f} m.",
                    style_body
                ))
            img = Image(_flat_jpeg(map_path), width=160*mm, height=130*mm)
            story.append(img)
            story.append(Paragraph(
                f"Cumulative water level change since {low_d1.strftime('%b %Y')}.",
                style_caption
            ))
            _sp = spatial_pattern_prose(low_results, coords, ref=mom_results, ref_name="month-on-month")
            if _sp:
                story.append(Paragraph(_sp, style_body))

    # ── Flood outlook from the published cluster equations ──
    if flood:
        # 1.8.2 (Martin, 2026-12-05): "flood outlook for coming winter needs to start on a fresh
        # page. The table shouldnt be split" - a page break before the heading, and the table kept
        # with its caption (the grouping pass below only keeps a heading with a FIGURE, and this
        # section has none, so reportlab was free to split the table across two pages).
        story.append(PageBreak())
        story.append(Paragraph("Flood Outlook for the Coming Winter", style_h3))
        _near = min(flood, key=lambda f: f['ratio'])
        # Every threshold is "by" a date, and until 1.7.8 the page named none of them
        # (Martin: "it doesnt say what the window is c1 495mm by what date?"). There is
        # no single date to give: C1's water table peaks in JANUARY over a four-month
        # window, C2-C5 in FEBRUARY over five, so the window goes in the sentence for
        # the nearest area and in a column of its own for the rest.
        _wf = _near['window_from'].strftime('%B %Y')
        _wt = _near['window_to'].strftime('%B %Y')
        # _near, not flood[0]: the sentence names the nearest area's window, so the
        # elapsed count has to be that same area's or the two disagree in any month
        # where the nearest area is not the first row of the equations CSV.
        _el = _near
        story.append(Paragraph(
            f"Each part of the warren has a measured rainfall threshold: the amount that "
            f"would have to fall <b>between {_wf} and the end of {_wt}</b> to bring the "
            f"water table up to the ground surface, given how deep it fell this summer. "
            f"The window ends when that area's water table peaks, which is why it differs "
            f"between areas. "
            f"<b>{_near['label']} is closest</b>, needing {_near['need_mm']:.0f} mm by the end "
            f"of {_wt} against a typical {_near['clim_mm']:.0f} mm — about "
            f"{_near['ratio']:.0%} of an average season. "
            f"So far {_el['so_far_mm']:.0f} mm has fallen, with "
            f"{_el['n_elapsed']} of those {_el['n_months']} months elapsed."
            + _flood_record_prose(_near, flood), style_body))
        _rows = [["Area", "Summer\nlow (m)", "Rain\nneeded", "By", "Typical", "Needed /\ntypical",
                  "Still to\nfall", "Years wet\nenough"]]
        for f in flood:
            _rows.append([f['label'], f"{f['d_m']:.2f}", f"{f['need_mm']:.0f} mm",
                          f"end {f['window_to'].strftime('%b %Y')}",
                          f"{f['clim_mm']:.0f} mm", f"{f['ratio']:.2f}",
                          f"{f['rest_mm']:.0f} mm",
                          (f"{f['hist_hits']} of {f['hist_n']}" if f.get('hist_n') else "—")])
        # 1.8.2: eight columns now - fixed widths (170 mm, the text width) so it cannot run off the page.
        _t = Table(_rows, hAlign='LEFT',
                   colWidths=[42*mm, 16*mm, 17*mm, 22*mm, 16*mm, 18*mm, 17*mm, 22*mm])
        _t.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 5),
            ('GRID', (0, 0), (-1, -1), 0.4, HexColor('#cccccc')),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ]))
        story.append(KeepTogether([_t, Paragraph(
            "A ratio above 1 means a wetter-than-average season would be needed for the "
            "water table to reach the surface there; below 1, an average season would do "
            "it. The \u2018typical\u2019 figure is the climatological total for that same "
            "window, so the two are like for like. \u2018Still to fall\u2019 is what the rest of the "
            "window must bring; \u2018years wet enough\u2019 counts the years in the rainfall record "
            "whose same remaining months brought at least that much. These are rainfall thresholds "
            "and a count from the record, not probabilities.", style_caption)]))

    # ── Year-on-year comparison ──
    if yoy_results and yoy_d1 and yoy_d2:
        story.append(Paragraph(
            f"Year-on-Year Comparison: {yoy_d1.strftime('%b %Y')} vs {yoy_d2.strftime('%b %Y')}",
            style_h3
        ))
        yoy_valid = [z for _, _, z in yoy_results if not np.isnan(z)]
        if yoy_valid:
            yoy_rising = sum(1 for z in yoy_valid if z > 0.01)
            story.append(Paragraph(
                f"Compared to this time last year, {yoy_rising} out of {len(yoy_valid)} wells "
                f"are showing higher water levels, with a mean change of "
                f"{np.mean(yoy_valid):+.2f} m (range {min(yoy_valid):+.2f} to "
                f"{max(yoy_valid):+.2f} m).",
                style_body
            ))

            # 1.8.2: the map's description goes ABOVE it, so heading .. text .. map .. caption are
            # kept together; below the map it fell onto a page of its own once the flood outlook
            # started on a fresh page (test run, 2026-12-05).
            _sp = spatial_pattern_prose(yoy_results, coords)
            if _sp:
                story.append(Paragraph(_sp, style_body))

        yoy_label = f"{yoy_d1.strftime('%b%y')}-{yoy_d2.strftime('%b%y')}"
        yoy_map_path = os.path.join(output_dir, f"map_yoy_{yoy_label}.png")
        if os.path.exists(yoy_map_path):
            img = Image(_flat_jpeg(yoy_map_path), width=160*mm, height=130*mm)
            story.append(img)
            story.append(Paragraph(
                f"Year-on-year water level change from {yoy_d1.strftime('%b %Y')} to "
                f"{yoy_d2.strftime('%b %Y')}.",
                style_caption
            ))
            _cc = cluster_changes(yoy_results, coords)
            if _cc:
                story.append(Paragraph(cluster_pattern_prose(_cc), style_caption))

    # ── Well summary table (top & bottom 5) ──
    story.append(PageBreak())
    story.append(Paragraph("Well Measurement Summary", style_h2))

    if mom_results:
        name_lookup = {(e, n): name for name, (e, n) in coords.items()}
        sorted_wells = sorted(
            [(name_lookup.get((e, n), '?'), z) for e, n, z in mom_results if not np.isnan(z)],
            key=lambda x: x[1], reverse=True
        )

        # Top 5 risers and top 5 fallers
        table_rows = [['Well', 'Change (m)', '', 'Well', 'Change (m)']]
        top5 = sorted_wells[:5]
        bottom5 = sorted_wells[-5:]
        for i in range(5):
            t_name, t_z = top5[i] if i < len(top5) else ('', '')
            b_name, b_z = bottom5[i] if i < len(bottom5) else ('', '')
            t_z_str = f"{t_z:+.2f}" if isinstance(t_z, float) else ''
            b_z_str = f"{b_z:+.2f}" if isinstance(b_z, float) else ''
            table_rows.append([t_name, t_z_str, '', b_name, b_z_str])

        well_tbl = Table(table_rows, colWidths=[30*mm, 25*mm, 10*mm, 30*mm, 25*mm])
        well_tbl.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), HexColor('#27ae60')),
            ('BACKGROUND', (3, 0), (4, 0), HexColor('#c0392b')),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#ffffff')),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (1, 0), (1, -1), 'CENTER'),
            ('ALIGN', (4, 0), (4, -1), 'CENTER'),
            ('GRID', (0, 0), (1, -1), 0.5, HexColor('#cccccc')),
            ('GRID', (3, 0), (4, -1), 0.5, HexColor('#cccccc')),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))

        story.append(Paragraph("Largest Risers and Fallers (month-on-month)", style_h3))
        story.append(well_tbl)
        story.append(Spacer(1, 4*mm))
        story.append(Paragraph(
            f"Full data: {n_wells} wells. "
            f"Mean: {mean_change:+.2f} m. "
            f"Range: {min(valid_z):+.2f} to {max(valid_z):+.2f} m.",
            style_caption
        ))

    # ── Keep each heading on the page of its figure (1.6.0) ──
    def _is_heading(f):
        return isinstance(f, Paragraph) and f.style.name in ("ReportH2", "ReportH3")
    grouped, i = [], 0
    while i < len(story):
        f = story[i]
        if _is_heading(f):
            j = i + 1
            while j < len(story) and not _is_heading(story[j]) and not isinstance(story[j], (Image, PageBreak)):
                j += 1
            if j < len(story) and isinstance(story[j], Image):
                # ALL the captions that follow the figure, not just the first
                # (1.7.5). A figure may carry a second caption - the by-area
                # cluster prose under the month-on-month and year-on-year maps,
                # and the baseline note under the August map - and keeping only
                # the first in the group lets the rest break away on their own.
                # Measured: the two extra lines D-315 added pushed the last two
                # lines of the year-on-year area prose onto a SEVENTH page that
                # held nothing else, in an issue that had been six.
                end = j + 1
                while end < len(story) and isinstance(story[end], Paragraph) \
                        and story[end].style.name == "Caption":
                    end += 1
                grouped.append(KeepTogether(story[i:end]))
                i = end
                continue
        grouped.append(f)
        i += 1
    story = grouped

    # ── Editable ODT from the same story (1.6.0) ──
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from newsletter_odt import write_odt
        odt_path = write_odt(story, pdf_path[:-4] + ".odt")
        if odt_path:
            print(f"    ODT report saved to {os.path.basename(odt_path)}")
    except Exception as e:
        print(f"    Warning: ODT generation failed: {e}")

    # ── Build PDF ──
    try:
        doc.build(story)
        print(f"    PDF report saved to {os.path.basename(pdf_path)}")
        return pdf_path
    except Exception as e:
        print(f"    Warning: PDF generation failed: {e}")
        return None


# ─── Mean Spring Water Level (MSL) ───────────────────────────────────────────

def create_msl_map(results, title, filepath, extent=MAP_EXTENT,
                   hillshade=None, hs_extent=None, kml_dir=None,
                   dem_data=None, dem_e_arr=None, dem_n_arr=None,
                   well_ground_elevs=None, ridge_mask_threshold=1.0):
    """
    Create an interpolated map of MSL depth below ground.
    Applies ridge masking: cells where the DEM is >threshold above the
    interpolated well ground surface are masked out (dune ridges).
    """
    try:
        from scipy.interpolate import griddata
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return

    valid = [(e, n, z) for e, n, z in results if not np.isnan(z)]
    if len(valid) < 4:
        return

    es = np.array([v[0] for v in valid])
    ns = np.array([v[1] for v in valid])
    zs = np.array([v[2] for v in valid])

    grid_e = np.arange(extent['e_min'], extent['e_max'], extent['resolution'])
    grid_n = np.arange(extent['n_min'], extent['n_max'], extent['resolution'])
    grid_e, grid_n = np.meshgrid(grid_e, grid_n)
    grid_z = griddata((es, ns), zs, (grid_e, grid_n), method='linear')

    # Ridge masking — hide dune ridges where MSL is meaningless
    if (dem_data is not None and dem_e_arr is not None and dem_n_arr is not None
            and well_ground_elevs is not None and ridge_mask_threshold is not None):
        from scipy.interpolate import RegularGridInterpolator

        # Build arrays of well positions and their ground elevations
        well_pts = []
        well_gls = []
        for wname, (we, wn, wgl) in well_ground_elevs.items():
            well_pts.append([we, wn])
            well_gls.append(wgl)

        if len(well_pts) >= 4:
            well_pts = np.array(well_pts)
            well_gls = np.array(well_gls)
            surf_dem = griddata(well_pts, well_gls, (grid_e, grid_n), method='linear')

            # Resample actual DEM to the grid
            dem_interp = RegularGridInterpolator(
                (dem_n_arr[::-1], dem_e_arr),
                dem_data[::-1, :],
                method='linear', bounds_error=False, fill_value=np.nan
            )
            dem_at_grid = dem_interp(
                np.column_stack([grid_n.ravel(), grid_e.ravel()])
            ).reshape(grid_e.shape)

            ridge_mask = (dem_at_grid - surf_dem) > ridge_mask_threshold
            grid_z = np.where(ridge_mask, np.nan, grid_z)

    fig, ax = plt.subplots(1, 1, figsize=(12, 10))

    if hillshade is not None and hs_extent is not None:
        ax.imshow(hillshade, cmap='gray', extent=hs_extent, origin='upper',
                  aspect='equal', alpha=1.0, vmin=0.2, vmax=1.0)

    cmap = plt.cm.YlGnBu_r  # reversed: blue = shallow/wet, yellow = deep/dry
    alpha = 0.6 if hillshade is not None else 0.85
    im = ax.pcolormesh(grid_e, grid_n, grid_z, cmap=cmap, alpha=alpha)
    ax.scatter(es, ns, c=zs, cmap=cmap, edgecolors='black', linewidth=0.5,
               s=30, zorder=5)

    kml_handles = []
    if kml_dir:
        kml_handles = add_kml_features(ax, kml_dir, include_streams=False)

    cbar = plt.colorbar(im, ax=ax, label='Depth to water table (m below ground)')
    cbar.ax.tick_params(labelsize=7)

    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_xlabel('Easting (m)')
    ax.set_ylabel('Northing (m)')
    ax.set_aspect('equal')
    ax.set_xlim(extent['e_min'], extent['e_max'])
    ax.set_ylim(extent['n_min'], extent['n_max'])

    if kml_handles:
        ax.legend(handles=kml_handles, loc='lower left', fontsize=7, framealpha=0.8)

    plt.tight_layout()
    plt.savefig(filepath, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"    Map saved to {os.path.basename(filepath)}")


def load_depth_from_surface(filepath):
    """
    Load the 'depth from surface' sheet from the ODS.
    Returns: dict of well_name -> list of (date, depth_value) tuples.
    
    Convention in the sheet:
      negative = water below ground surface
      positive = water above ground surface (flooding)
    """
    df = pd.read_excel(filepath, sheet_name='depth from surface',
                       header=None, engine='odf')
    dates_row = df.iloc[1, 2:]
    well_data = {}
    for row_idx in range(2, len(df)):
        name = df.iloc[row_idx, 1]
        if pd.isna(name):
            continue
        name = str(name).strip()
        readings = []
        for col_idx in range(2, len(df.columns)):
            date_val = dates_row.iloc[col_idx - 2]
            cell_val = df.iloc[row_idx, col_idx]
            if pd.notna(date_val) and pd.notna(cell_val):
                try:
                    dt = pd.to_datetime(date_val)
                    readings.append((dt, float(cell_val)))
                except (ValueError, TypeError):
                    pass
        if readings:
            well_data[name] = readings
    return well_data


def compute_msl_summary(wells, dates, coords, current_year,
                        depth_data=None, n_ref_years=5, **kwargs):
    """
    Compute Mean Spring Water Level (March/April/May average) expressed as
    depth below ground surface (m, positive downward).
    
    Reads directly from the 'depth from surface' sheet — no DEM or ground
    elevation conversion needed.
    
    Sheet convention: negative = below ground, positive = above ground.
    MSL convention: positive = below ground (depth), negative = above ground.
    Curreli et al. (2013) thresholds: SD15b=0.61m, SD16=0.98m.
    """
    if not depth_data:
        return None
    
    def _find_spring_reading(well_readings, year, month):
        last_day = calendar.monthrange(year, month)[1]
        target = datetime(year, month, last_day)
        early = datetime(year, month, 15)
        late = (datetime(year, month + 1, 15) if month < 12
                else datetime(year + 1, 1, 15))
        candidates = [(dt, val, abs((dt - target).days))
                      for dt, val in well_readings
                      if early <= dt <= late]
        return min(candidates, key=lambda x: x[2])[:2] if candidates else (None, None)

    ref_start = current_year - n_ref_years
    ref_end = current_year - 1

    results = {}
    for name, readings in depth_data.items():
        if name not in coords:
            continue

        ref_msls = []
        for year in range(ref_start, ref_end + 1):
            year_depths = []
            for month in SPRING_MONTHS_BY_LABEL:
                dt, val = _find_spring_reading(readings, year, month)
                if dt is not None:
                    year_depths.append(-val)  # negate: positive = below ground
            if len(year_depths) >= 2:
                ref_msls.append(np.mean(year_depths))

        cur_depths = []
        cur_months = 0
        for month in SPRING_MONTHS_BY_LABEL:
            dt, val = _find_spring_reading(readings, current_year, month)
            if dt is not None:
                cur_depths.append(-val)
                cur_months += 1

        if len(ref_msls) >= 3 and len(cur_depths) >= 2:
            ref_msl = np.mean(ref_msls)
            cur_msl = np.mean(cur_depths)
            if ref_msl > 4.0 or cur_msl > 4.0:
                continue
            results[name] = {
                'ref_msl': ref_msl,
                'cur_msl': cur_msl,
                'diff': cur_msl - ref_msl,
                'n_ref_years': len(ref_msls),
                'n_cur_months': cur_months
            }

    if not results:
        return None

    diffs = [v['diff'] for v in results.values()]
    deeper = sum(1 for d in diffs if d > 0.01)
    shallower = sum(1 for d in diffs if d < -0.01)
    n_cur = results[list(results.keys())[0]]['n_cur_months']
    sorted_r = sorted(results.items(), key=lambda x: x[1]['diff'])

    return {
        'n_wells': len(results),
        'mean_diff': np.mean(diffs),
        'median_diff': np.median(diffs),
        'shallower': shallower,
        'deeper': deeper,
        'similar': len(diffs) - deeper - shallower,
        'ref_period': f"{ref_start}–{ref_end}",
        'n_cur_months': n_cur,
        'top5_wetter': sorted_r[:5],
        'top5_drier': sorted_r[-5:],
        'all_results': results,
    }


# ─── Main Report Generator ──────────────────────────────────────────────────

def generate_monthly_report(wells_path, valley_path, diff_creator_path,
                            target_month, output_dir, dem_path=None,
                            kml_dir=None, wu_station=None, coords_csv_path=None,
                            update_valley=False, wu_station_2=None, wu_csv=None, wu_csv_2=None):
    """Generate the complete monthly report."""

    os.makedirs(output_dir, exist_ok=True)
    year = target_month.year
    month = target_month.month

    print(f"\n{'═'*60}")
    print(f"  Newborough Water Level Report: {MONTH_NAMES[month]} {year}")
    print(f"{'═'*60}\n")

    # ── 1. Load core data ──
    print("1. Loading data...")

    # Auto-download Valley data unless told not to
    if update_valley:
        download_valley_data(valley_path)

    valley_df = load_valley_data(valley_path)
    print(f"   Valley: {len(valley_df)} months ({valley_df['year'].min()}–{valley_df['year'].max()})")

    wells, dates, df_meas = load_well_records(wells_path)
    n_dates = sum(1 for d in dates if d is not None)
    print(f"   Wells: {len(wells)} wells, {n_dates} measurement dates")

    coords = load_well_coordinates(diff_creator_path, coords_csv_path)
    print(f"   Coordinates: {len(coords)} wells")
    moved = align_coords_to_names(coords, [w['well_name'] for w in wells])
    if moved:
        print(f"   Coordinates matched by name without case: {', '.join(moved)}")

    # ── 2. Load DEM + KML layers ──
    print("\n2. Loading spatial data...")
    result = load_hillshade(dem_path)
    if result[0] is not None:
        hillshade, hs_extent, dem_clip, dem_e_arr, dem_n_arr = result
    else:
        hillshade, hs_extent, dem_clip, dem_e_arr, dem_n_arr = None, None, None, None, None
    if hillshade is not None:
        print(f"   Hillshade: {hillshade.shape[1]}x{hillshade.shape[0]} pixels")
    else:
        print("   Hillshade: not available (maps will use plain background)")

    kml_available = kml_dir and os.path.isdir(kml_dir)
    if kml_available:
        kml_files = [f for f in os.listdir(kml_dir) if f.lower().endswith('.kml')]
        print(f"   KML layers: {len(kml_files)} files found")
    else:
        print("   KML layers: none found")

    # ── 3. Weather Underground ──
    wu_result = None
    wu_warnings = []

    if wu_station:
        # Where it came from goes ON the Reading line, not in a note of its own:
        # a note printed here lands ABOVE the "3." heading it belongs under.
        _wu_found = False
        if not wu_csv:
            wu_csv = find_wu_export(wu_station, year, month)
            _wu_found = bool(wu_csv)
        if wu_csv:
            print(f"\n3. Reading the {wu_station} Export CSV ({os.path.basename(wu_csv)}"
                  f"{' from living/inbox/' if _wu_found else ''})...")
            wu_result, wu_err = read_wu_export_csv(wu_csv, wu_station, year, month)
        else:
            print(f"\n3. Fetching Weather Underground data ({wu_station})...")
            wu_result, wu_err = fetch_wu_monthly(wu_station, year, month)

        if wu_err:
            print(f"   Error: {wu_err}")
            wu_result = None
            # Keep the REASON: it is a data-quality fact the newsletter should
            # carry, and without it the gauge note can only say "no data".
            wu_warnings.append(f"{wu_station}: {wu_err}")
        else:
            print(f"   Total: {wu_result['total_mm']:.1f} mm "
                  f"({wu_result['days_with_data']}/{wu_result['days_expected']} days)")

            # Cross-check with Valley
            valley_row = valley_df[
                (valley_df['year'] == year) & (valley_df['month'] == month)
            ]
            valley_rain = valley_row.iloc[0]['rain'] if not valley_row.empty else None

            is_reliable, wu_warnings = assess_wu_reliability(wu_result, valley_rain)

            if not is_reliable:
                action, alt_id = prompt_alternative_station(wu_station, wu_warnings)
                if action == 'skip':
                    wu_result = None
                    print("   → Using Valley data only.")
                elif action == 'alt':
                    print(f"   → Trying alternative station {alt_id}...")
                    wu_result, wu_err = fetch_wu_monthly(alt_id, year, month)
                    if wu_err:
                        print(f"   Error: {wu_err}")
                        wu_result = None
                    else:
                        print(f"   {alt_id} total: {wu_result['total_mm']:.1f} mm")
                        _, wu_warnings = assess_wu_reliability(wu_result, valley_rain)
                else:
                    print("   → Using data with warnings in report.")
    else:
        print("\n3. WU station: skipped (no station specified)")

    # ── 3b. Second local gauge (reported alongside the first) ──
    # Reported, not adjudicated: no reliability prompt and no substitution, so a
    # bad secondary can never displace the primary. Any warnings are recorded in
    # the markdown summary and the console; a failure just drops the column.
    wu_result_2 = None
    wu_warnings_2 = []

    if wu_station and wu_station_2 and wu_station_2 != wu_station:
        print(f"\n3b. Fetching second local gauge ({wu_station_2})...")
        _wu2_found = False
        if not wu_csv_2:
            wu_csv_2 = find_wu_export(wu_station_2, year, month)
            _wu2_found = bool(wu_csv_2)
        if wu_csv_2:
            print(f"   reading the {wu_station_2} Export CSV "
                  f"({os.path.basename(wu_csv_2)}"
                  f"{' from living/inbox/' if _wu2_found else ''})...")
            wu_result_2, wu_err_2 = read_wu_export_csv(wu_csv_2, wu_station_2, year, month)
        else:
            wu_result_2, wu_err_2 = fetch_wu_monthly(wu_station_2, year, month)
        if wu_err_2:
            print(f"   Error: {wu_err_2}")
            print("   → Continuing with the primary gauge only.")
            wu_result_2 = None
            wu_warnings_2.append(f"{wu_station_2}: {wu_err_2}")
        else:
            print(f"   Total: {wu_result_2['total_mm']:.1f} mm "
                  f"({wu_result_2['days_with_data']}/{wu_result_2['days_expected']} days)")
            valley_row_2 = valley_df[
                (valley_df['year'] == year) & (valley_df['month'] == month)
            ]
            valley_rain_2 = valley_row_2.iloc[0]['rain'] if not valley_row_2.empty else None
            _, wu_warnings_2 = assess_wu_reliability(wu_result_2, valley_rain_2)
            for w in wu_warnings_2:
                print(f"   Note: {w}")

    # ── 4. Met summary ──
    print("\n4. Generating Met summary...")
    met_text = generate_met_summary(valley_df, year, month, wu_result, wu_warnings,
                                    wu_result_2, wu_warnings_2,
                                    wu_station=wu_station, wu_station_2=wu_station_2)
    print("   Done.")

    # ── 4b. Rainfall pattern summary for AI ──
    if wu_result is not None:
        valley_row = valley_df[(valley_df['year'] == year) & (valley_df['month'] == month)]
        v_rain = valley_row.iloc[0]['rain'] if not valley_row.empty else None
        month_hist = valley_df[valley_df['month'] == month].dropna(subset=['rain'])
        recent_hist = month_hist[(month_hist['year'] >= 1991) & (month_hist['year'] <= 2020)]
        v_avg = recent_hist['rain'].mean() if len(recent_hist) > 10 else month_hist['rain'].mean()

        rain_summary = generate_rainfall_summary(wu_result, v_rain, v_avg)
        if rain_summary:
            summary_path = os.path.join(output_dir, f"rainfall_summary_{year}_{month:02d}.txt")
            with open(summary_path, 'w') as f:
                f.write(rain_summary)
            print(f"   Rainfall summary saved to {os.path.basename(summary_path)}")

    # ── 5. Compute differences ──
    print("\n5. Computing water level differences...")
    print(f"   Report month: {MONTH_NAMES[month]} {year}")
    print(f"   (Well readings are taken end-of-month or early next month)")

    # ── Field-rule month → column selection (deterministic) ──
    # Each reading is bucketed to a calendar month by the field rule
    # (see bucket_month): day > 15 -> that month, day <= 15 -> previous
    # month. The report for month M uses the column that buckets to M,
    # regardless of any later months already present in the sheet, so
    # re-running an earlier month's report gives identical results.

    target_idx, target_date = find_month_column(dates, year, month)
    if target_idx is None:
        print(f"   Error: no reading buckets to {MONTH_NAMES[month]} {year}.")
        print(f"   Add the {MONTH_NAMES[month]} {year} column to the Absolute")
        print(f"   Level sheet (dated end-of-month or up to the 15th of the")
        print(f"   following month) and re-run.")
        return ""
    latest_idx, latest_date = target_idx, target_date
    # Physical measurement date of the target round (for the "latest round on …"
    # narrative only). All month LABELS below use the bucketed report month.
    round_date = latest_date

    prev_year, prev_month = (year - 1, 12) if month == 1 else (year, month - 1)
    prev_idx, prev_date = find_month_column(dates, prev_year, prev_month)

    print(f"   Report month {MONTH_NAMES[month]} {year}: "
          f"{latest_date.strftime('%d %b %Y')} (col {latest_idx})")
    if prev_idx is not None:
        print(f"   Previous month {MONTH_NAMES[prev_month]} {prev_year}: "
              f"{prev_date.strftime('%d %b %Y')} (col {prev_idx})")
    else:
        print(f"   Previous month {MONTH_NAMES[prev_month]} {prev_year}: not present")

    # a) Month-on-month
    if prev_idx is not None:
        print(f"\n   a) Month-on-month: {prev_date.strftime('%d %b %Y')} → "
              f"{latest_date.strftime('%d %b %Y')}")
        mom_results = compute_differences_by_index(wells, coords, prev_idx, latest_idx)
        mom_d1, mom_d2 = pd.Timestamp(prev_year, prev_month, 1), pd.Timestamp(year, month, 1)
    else:
        print(f"\n   a) Month-on-month: previous month not present — skipped")
        mom_results = []
        mom_d1 = mom_d2 = None

    # b) Year-on-year (same calendar month, previous year)
    yoy_col_idx, yoy_date = find_month_column(dates, year - 1, month)
    if yoy_col_idx is not None:
        print(f"   b) Year-on-year:  {yoy_date.strftime('%d %b %Y')} → "
              f"{latest_date.strftime('%d %b %Y')}")
        yoy_results = compute_differences_by_index(wells, coords, yoy_col_idx, latest_idx)
        yoy_d1, yoy_d2 = pd.Timestamp(year - 1, month, 1), pd.Timestamp(year, month, 1)
    else:
        yoy_results = []
        yoy_d1 = yoy_d2 = None

    # c) Since the annual minimum (1.6.0: found each year, not a fixed August)
    summer_year = year if month >= 4 else year - 1
    amin = find_annual_minimum(wells, dates, summer_year, year, month)
    amin_prev = find_annual_minimum(wells, dates, summer_year - 1, summer_year, 3)
    annual_min = None
    low_results = []
    low_d1 = low_d2 = None
    if amin is not None:
        annual_min = dict(amin)
        annual_min['at_minimum'] = amin['idx'] == latest_idx
        annual_min['prev'] = amin_prev
        if amin_prev is not None:
            pair = compute_differences_by_index(wells, coords, amin_prev['idx'], latest_idx)
            annual_min['vs_prev_min'] = (float(np.mean([z for _, _, z in pair])), len(pair)) if pair else None
        decade = []
        for sy in range(summer_year - 10, summer_year):
            m10 = find_annual_minimum(wells, dates, sy, sy + 1, 3)
            if m10 is None:
                continue
            pr = compute_differences_by_index(wells, coords, m10['idx'], latest_idx)
            if len(pr) >= 10:
                decade.append(dict(ym=m10['ym'], diff=float(np.mean([z for _, _, z in pr])), n=len(pr),
                                   idx=m10['idx']))
        annual_min['decade'] = decade
        if decade:
            _lo = max(decade, key=lambda d: d['diff'])   # the lowest past minimum = the one this month stands highest above
            print(f"      ten-year annual minima: {len(decade)}; lowest {_lo['ym'][0]}-{_lo['ym'][1]:02d} "
                  f"(this month {_lo['diff']:+.2f} m vs it, {_lo['n']} wells); "
                  f"below {sum(d['diff'] < 0 for d in decade)} of {len(decade)}")
        print(f"   c) Annual minimum so far: {amin['ym'][0]}-{amin['ym'][1]:02d} "
              f"(network mean over {amin['n_wells']} wells: {amin['means']})")
        if not annual_min['at_minimum']:
            low_results = compute_differences_by_index(wells, coords, amin['idx'], latest_idx)
            low_d1, low_d2 = pd.Timestamp(*amin['ym'], 1), pd.Timestamp(year, month, 1)
        else:
            print("      the report month is the annual minimum so far - no recovery yet")

    # ── 6. Write CSVs ──
    print("\n6. Writing difference CSVs...")
    if mom_results:
        mom_label = f"{mom_d1.strftime('%b%y')}-{mom_d2.strftime('%b%y')}"
        write_difference_csv(mom_results, os.path.join(output_dir, f"{mom_label}.csv"))
    if yoy_results:
        yoy_label = f"{yoy_d1.strftime('%b%y')}-{yoy_d2.strftime('%b%y')}"
        write_difference_csv(yoy_results, os.path.join(output_dir, f"{yoy_label}.csv"))
    if low_results:
        low_label = f"{low_d1.strftime('%b%y')}-{low_d2.strftime('%b%y')}"
        write_difference_csv(low_results, os.path.join(output_dir, f"{low_label}.csv"))

    # ── 7. Generate maps ──
    print("\n7. Generating difference maps...")
    if mom_results:
        mom_title = f"Water level change (m): {mom_d1.strftime('%b %y')} – {mom_d2.strftime('%b %y')}"
        create_difference_map(mom_results, mom_title,
                              os.path.join(output_dir, f"map_month_{mom_label}.png"),
                              hillshade=hillshade, hs_extent=hs_extent,
                              kml_dir=kml_dir)

    if low_results:
        low_title = f"Water level change (m): {low_d1.strftime('%b %y')} – {low_d2.strftime('%b %y')}"
        create_difference_map(low_results, low_title,
                              os.path.join(output_dir, f"map_cumulative_{low_label}.png"),
                              hillshade=hillshade, hs_extent=hs_extent,
                              kml_dir=kml_dir)

    # Same-month history, BESIDE the annual minima (Martin, 2026-11-06)
    month_series = month_history(wells, coords, dates, year, month, latest_idx)
    month_series_path = None
    if month_series:
        month_series_path = os.path.join(
            output_dir, f"month_history_chart_{year}_{month:02d}.png")
        create_month_history_chart(month_series, year, month, month_series_path)
        print(f"    Chart saved to {os.path.basename(month_series_path)}")

    # Live flood outlook from the published cluster equations (Martin, 2026-11-06)
    flood = flood_outlook(wells_path, valley_df, year, month)
    if flood:
        print(f"    Flood outlook: {len(flood)} cluster(s) from {FLOOD_EQ_CSV}")

    if annual_min is not None and annual_min.get('decade'):
        _d = annual_min['decade']
        annual_min['chart_path'] = os.path.join(output_dir, f"annual_minima_chart_{year}_{month:02d}.png")
        create_annual_minima_chart(_d, year, month, annual_min['chart_path'])
        # D-315 (Martin, 2026-11-07): AUGUST is the baseline, by convention, so that
        # every year's comparison runs from the same month. It is NOT necessarily the
        # lowest round of the summer - in 2026 September was 0.02 m lower - and where
        # it is not, the caption says so rather than letting "lowest" stand unqualified.
        # This replaced a baseline that was the lowest annual minimum of the previous
        # ten years (Aug 2019 for the October 2026 issue): a different year every time,
        # which answered "how does now compare with the worst we have seen" and not
        # Martin's question, "how far has it come back since this summer".
        _aug_idx, _aug_read = find_month_column(dates, summer_year, 8)
        _base_idx, _base_ts, _base_is_aug = _aug_idx, pd.Timestamp(summer_year, 8, 1), True
        if _base_idx is None:
            # No August round that summer: fall back to the lowest round there was,
            # and say which it is. A missing baseline is not a reason to show nothing.
            _base_idx, _base_ts, _base_is_aug = amin['idx'], pd.Timestamp(*amin['ym'], 1), False
        annual_min['baseline_ts'] = _base_ts
        annual_min['baseline_is_august'] = _base_is_aug
        # The note that outlives this issue: when the lowest round was not August,
        # every future report of that summer carries the fact, with the margin.
        annual_min['baseline_note'] = None
        _amin_ts = pd.Timestamp(*amin['ym'], 1)
        if _base_is_aug and amin['ym'] != (summer_year, 8):
            _mu = amin.get('means') or {}
            _ga = _mu.get(f"{summer_year}-08")
            _gl = _mu.get(f"{amin['ym'][0]}-{amin['ym'][1]:02d}")
            _gap = f", {abs(_ga - _gl):.2f} m below August" if (_ga is not None and _gl is not None) else ""
            annual_min['baseline_note'] = (
                f"August is the baseline every year, so each year's comparison runs from the same "
                f"month; the lowest round of summer {summer_year} was in fact "
                f"{_amin_ts.strftime('%B %Y')}{_gap}.")
        _lo_res = compute_differences_by_index(wells, coords, _base_idx, latest_idx)
        annual_min['baseline_res'] = _lo_res
        _lod = _base_ts
        annual_min['lowest_ts'] = _lod
        annual_min['map_path'] = os.path.join(
            output_dir, f"map_vs_lowest_min_{_lod.strftime('%b%y')}-{pd.Timestamp(year, month, 1).strftime('%b%y')}.png")
        create_difference_map(_lo_res,
                              f"Water level change (m): {_lod.strftime('%b %y')} – "
                              f"{pd.Timestamp(year, month, 1).strftime('%b %y')}",
                              annual_min['map_path'], hillshade=hillshade, hs_extent=hs_extent,
                              kml_dir=kml_dir)
        write_difference_csv(_lo_res, os.path.join(
            output_dir, f"{_lod.strftime('%b%y')}-{pd.Timestamp(year, month, 1).strftime('%b%y')}.csv"))
        print(f"      baseline (D-315): {_lod.strftime('%b %Y')}"
              f"{'' if _base_is_aug else ' (no August round that summer)'}"
              f" -> {pd.Timestamp(year, month, 1).strftime('%b %Y')}, {len(_lo_res)} wells"
              + (f"; lowest round was {_amin_ts.strftime('%b %Y')}" if annual_min['baseline_note'] else ""))

    if yoy_results:
        yoy_title = f"Water level change (m): {yoy_d1.strftime('%b %y')} – {yoy_d2.strftime('%b %y')}"
        create_difference_map(yoy_results, yoy_title,
                              os.path.join(output_dir, f"map_yoy_{yoy_label}.png"),
                              hillshade=hillshade, hs_extent=hs_extent,
                              kml_dir=kml_dir)

    # ── 8. Compile report ──
    # ── 8. Mean Spring Water Level ──
    msl_summary = None
    if month in SPRING_MONTHS_BY_LABEL:
        print("\n8. Computing Mean Spring Water Level (MSL)...")

        # Load depth-from-surface data directly from ODS
        depth_data = {}
        try:
            depth_data = load_depth_from_surface(wells_path)
            print(f"   Loaded depth-from-surface sheet: {len(depth_data)} wells")
            by_lower = {k.lower(): k for k in coords}
            for k in [k for k in depth_data if k not in coords and k.lower() in by_lower]:
                depth_data[by_lower[k.lower()]] = depth_data.pop(k)    # same names, case aside
        except Exception as e:
            print(f"   Could not load depth-from-surface sheet: {e}")

        if depth_data:
            msl_summary = compute_msl_summary(wells, dates, coords, year,
                                              depth_data=depth_data)
        if msl_summary:
            print(f"   {msl_summary['n_wells']} wells, {msl_summary['n_cur_months']}/3 spring months")
            print(f"   Mean MSL depth: {msl_summary['mean_diff']:+.3f} m vs "
                  f"{msl_summary['ref_period']} reference")
            print(f"   (positive = deeper/drier, negative = shallower/wetter)")
            print(f"   Shallower (wetter): {msl_summary['shallower']}, "
                  f"Deeper (drier): {msl_summary['deeper']}, "
                  f"Similar: {msl_summary['similar']}")

            msl_path = os.path.join(output_dir, f"msl_summary_{year}.txt")
            with open(msl_path, 'w') as f:
                f.write(f"MEAN SPRING WATER LEVEL (MSL) — {year}\n")
                f.write(f"Depth below ground surface (m, positive downward)\n")
                f.write(f"Reference period: {msl_summary['ref_period']}\n")
                f.write(f"{'='*60}\n\n")
                f.write(f"Wells: {msl_summary['n_wells']}\n")
                f.write(f"Spring months available: {msl_summary['n_cur_months']}/3\n")
                status = "PROVISIONAL" if msl_summary['n_cur_months'] < 3 else "FINAL"
                f.write(f"Status: {status}\n\n")
                f.write(f"Mean MSL diff vs reference: {msl_summary['mean_diff']:+.3f} m\n")
                f.write(f"  (positive = deeper/drier than benchmark)\n")
                f.write(f"  (negative = shallower/wetter than benchmark)\n\n")
                f.write(f"Shallower (wetter) than benchmark: {msl_summary['shallower']}\n")
                f.write(f"Deeper (drier) than benchmark: {msl_summary['deeper']}\n")
                f.write(f"Similar (±0.01m): {msl_summary['similar']}\n\n")
                f.write(f"Ecological thresholds (Curreli et al., 2013):\n")
                f.write(f"  Wet slack viability:  0.61 m\n")
                f.write(f"  Dry slack threshold:  0.98 m\n\n")
                f.write(f"{'Well':<12} {f'{year} MSL':>10} {'5yr ref':>10} {'Diff':>8}\n")
                f.write(f"{'-'*42}\n")
                for name, v in sorted(msl_summary['all_results'].items(),
                                      key=lambda x: x[1]['diff']):
                    f.write(f"{name:<12} {v['cur_msl']:10.3f} {v['ref_msl']:10.3f} "
                            f"{v['diff']:+8.3f}\n")
            print(f"   Saved to {os.path.basename(msl_path)}")

            # ── MSL maps (May only) ──
            if month == 5:
                print("\n   Generating MSL maps...")
                r = msl_summary['all_results']

                # Build well ground elevation lookup for ridge masking
                well_gl = {}
                if coords_csv_path and os.path.exists(coords_csv_path):
                    gl_df = pd.read_csv(coords_csv_path)
                    for _, row in gl_df.iterrows():
                        name = str(row['Name']).strip()
                        dem_elev = row.get('DEM_Ground_Elev')
                        if name in coords and pd.notna(dem_elev):
                            well_gl[name] = (coords[name][0], coords[name][1],
                                             float(dem_elev))

                # Map 1: MSL difference — negate so blue = wetter (better)
                msl_diff_data = [(coords[n][0], coords[n][1], -v['diff'])
                                 for n, v in r.items()]
                ref_label = msl_summary['ref_period']
                create_difference_map(
                    msl_diff_data,
                    f"MSL {year} vs {ref_label} (m, blue=wetter)",
                    os.path.join(output_dir, f"map_msl_diff_{year}.png"),
                    hillshade=hillshade, hs_extent=hs_extent, kml_dir=kml_dir)

                # Map 2: 5-year reference MSL (depth below ground, ridge-masked)
                msl_ref_data = [(coords[n][0], coords[n][1], v['ref_msl'])
                                for n, v in r.items()]
                create_msl_map(
                    msl_ref_data,
                    f"5-year MSL depth below ground (m): {ref_label}",
                    os.path.join(output_dir, f"map_msl_5yr_{ref_label.replace(chr(8211), '-')}.png"),
                    hillshade=hillshade, hs_extent=hs_extent, kml_dir=kml_dir,
                    dem_data=dem_clip, dem_e_arr=dem_e_arr, dem_n_arr=dem_n_arr,
                    well_ground_elevs=well_gl)

                # Map 3: Drift in 5-year benchmark
                prev_msl = compute_msl_summary(wells, dates, coords, year - 1,
                                               depth_data=depth_data)
                if prev_msl:
                    drift_data = []
                    for n, v in r.items():
                        if n in prev_msl['all_results']:
                            # Negate: blue = benchmark getting shallower (wetter)
                            cur_ref = v['ref_msl']
                            prev_ref = prev_msl['all_results'][n]['ref_msl']
                            drift_data.append((coords[n][0], coords[n][1],
                                               -(cur_ref - prev_ref)))
                    if len(drift_data) >= 4:
                        create_difference_map(
                            drift_data,
                            f"5yr MSL drift: {prev_msl['ref_period']} \u2192 {ref_label} (blue=wetter)",
                            os.path.join(output_dir, f"map_msl_drift_{year}.png"),
                            hillshade=hillshade, hs_extent=hs_extent, kml_dir=kml_dir)

    # ── 9. Compiling report ──
    print("\n9. Compiling report...")

    report = []
    report.append(f"# Newborough Water Levels — {MONTH_NAMES[month]} {year}")
    report.append("")
    report.append(met_text)

    # The dry annotations hang on the reading COLUMN, so this needs target_date
    # (e.g. 2026-11-03), not mom_d2, which is the bucketed month (Oct 2026) and
    # matches no column. A silent `except` hid that on first writing: it is now
    # reported, because a check that quietly answers "none" is worse than one
    # that fails.
    dry_now = {}
    if target_date is not None:
        try:
            dry_now = dry_wells_for_column(wells_path, target_date)
        except Exception as _e:
            print(f"    ! dry-well annotations unreadable ({type(_e).__name__}: {_e})")
    if mom_results:
        label = f"{mom_d1.strftime('%b %Y')} → {mom_d2.strftime('%b %Y')}"
        report.append(generate_difference_table(
            mom_results, coords, f"Month-on-month ({label})", dry=dry_now))
        _sp = spatial_pattern_prose(mom_results, coords)
        if _sp:
            report.append("")
            report.append(_sp)
        _cc = cluster_changes(mom_results, coords)
        if _cc:
            report.append("")
            report.append(cluster_pattern_prose(_cc))

    if yoy_results:
        label = f"{yoy_d1.strftime('%b %Y')} → {yoy_d2.strftime('%b %Y')}"
        report.append(generate_difference_table(
            yoy_results, coords, f"Year-on-year ({label})"))
        _sp = spatial_pattern_prose(yoy_results, coords)
        if _sp:
            report.append("")
            report.append(_sp)
        _cc = cluster_changes(yoy_results, coords)
        if _cc:
            report.append("")
            report.append(cluster_pattern_prose(_cc))

    if annual_min is not None:
        _ym = f"{annual_min['ym'][0]}-{annual_min['ym'][1]:02d}"
        report.append("\n## Annual minimum")
        report.append("")
        report.append(f"Network mean over the {annual_min['n_wells']} wells read in every round since April "
                      f"(m, as in the Absolute Level sheet): {annual_min['means']}. Minimum so far: {_ym}"
                      + (" — the report month, so no recovery yet." if annual_min['at_minimum'] else "."))
        _p, _v = annual_min.get('prev'), annual_min.get('vs_prev_min')
        if _p and _v:
            report.append(f"Previous year's minimum: {_p['ym'][0]}-{_p['ym'][1]:02d}; this month vs it: "
                          f"{_v[0]:+.2f} m over {_v[1]} wells.")
        for _d in annual_min.get('decade', []):
            report.append(f"- annual minimum {_d['ym'][0]}-{_d['ym'][1]:02d}: this month {_d['diff']:+.2f} m "
                          f"({_d['n']} wells)")
        report.append("")
    if month_series:
        report.append(f"\n## Each {MONTH_NAMES[month]}, against this one")
        report.append("")
        for _h in month_series:
            report.append(f"- {MONTH_NAMES[month]} {_h['year']}: this month "
                          f"{_h['diff']:+.2f} m ({_h['n']} wells)")
        # compute_differences_by_index: diff = level_at_idx2 - level_at_idx1,
        # idx2 being this month - so diff > 0 means THIS month is the higher one.
        report.append("")
        report.append(month_series_prose(month_series, year, month).replace("<b>", "**").replace("</b>", "**"))

    if flood:
        report.append("\n## Flood outlook for the coming winter")
        report.append("")
        report.append(
            "How much rain would have to fall for the water table to reach the ground "
            "surface, from each cluster's own published threshold equation "
            "(`P_flood = A·d + B`), using THIS year's observed summer minimum depth `d`. "
            "A required rainfall, not a probability.")
        report.append("")
        report.append("| Cluster | wells | summer min (m below ground) | rain needed | over | "
                      "climatology | needed / climatology |")
        report.append("|---|---|---|---|---|---|---|")
        for f in flood:
            report.append(
                f"| {f['label']} | {f['n_wells']} | {f['d_m']:.2f} | {f['need_mm']:.0f} mm | "
                f"{f['horizon']} months | {f['clim_mm']:.0f} mm | {f['ratio']:.2f} |")
        report.append("")
        _near = min(flood, key=lambda f: f['ratio'])
        report.append(
            f"**{_near['label']} is closest to flooding**: it needs {_near['need_mm']:.0f} mm "
            f"against a climatological {_near['clim_mm']:.0f} mm, so about "
            f"{_near['ratio']:.0%} of an average season. "
            f"{flood[0]['so_far_mm']:.0f} mm has fallen so far this horizon.")
        report.append("")
        report.append("_Ratios above 1 mean the warren needs a wetter-than-average season to "
                      "flood; below 1, an average season would do it._")

    if low_results and low_d1 != mom_d1:
        label = f"{low_d1.strftime('%b %Y')} → {low_d2.strftime('%b %Y')}"
        report.append(generate_difference_table(
            low_results, coords, f"Since annual minimum ({label})"))

    if msl_summary:
        status = "provisional" if msl_summary['n_cur_months'] < 3 else "final"
        report.append(f"\n## Mean Spring Water Level (MSL) — {year} ({status})")
        report.append("")
        report.append(
            f"MSL is the average depth to water table (below ground surface) across "
            f"March, April, and May — a standard ecohydrological index for dune slack "
            f"habitat assessment. Lower values = wetter conditions. "
            f"This year's MSL is based on {msl_summary['n_cur_months']} of 3 spring months "
            f"and is compared to the {msl_summary['ref_period']} five-year reference."
        )
        report.append("")
        report.append(
            f"**Mean MSL difference vs reference: {msl_summary['mean_diff']:+.3f} m** "
            f"(positive = deeper/drier) — "
            f"{msl_summary['shallower']} wells wetter than benchmark, "
            f"{msl_summary['deeper']} drier, "
            f"{msl_summary['similar']} similar."
        )

    report_text = '\n'.join(report)
    report_path = os.path.join(output_dir, f"report_{year}_{month:02d}.md")
    with open(report_path, 'w') as f:
        f.write(report_text)

    print(f"\n   Report saved to {report_path}")

    # ── 9. Generate PDF report ──
    print("\n9. Generating PDF report...")
    pdf_path = generate_pdf_report(
        output_dir, year, month, met_text,
        mom_results, mom_d1, mom_d2,
        yoy_results, yoy_d1, yoy_d2,
        low_results, low_d1, low_d2,
        coords, wu_result=wu_result, wu_warnings=wu_warnings,
        valley_df=valley_df, wells=wells, dates=dates, latest_idx=latest_idx,
        round_date=latest_date, wu_station=wu_station,
        wu_result_2=wu_result_2, wu_station_2=wu_station_2, annual_min=annual_min,
        month_series=month_series, month_series_path=month_series_path,
        flood=flood, dry=dry_now
    )

    print(f"\n{'═'*60}")
    print(f"  Complete! Output files in {output_dir}/")
    print(f"{'═'*60}")

    return report_text


# ─── CLI Entry Point ─────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description='Newborough Water Level Monthly Report Generator',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s 2026-02
  %(prog)s 2026-03 --wu_station IBODOR6 --wu_station_2 ILLANF24
  %(prog)s 2026-03 --wu_station ILLANF24 --wu_station_2 ''   # one gauge only
  %(prog)s 2026-02 --wells path/to/records.ods --valley path/to/valleydata.txt
  %(prog)s 2026-02 --dem newborough_dem.tif --kml_dir ./kml
        """
    )

    parser.add_argument('month', help='Target month (YYYY-MM)')
    parser.add_argument('--wells', default=DEFAULT_WELLS,
                        help=f'Path to well records ODS (default: {DEFAULT_WELLS})')
    parser.add_argument('--valley', default=DEFAULT_VALLEY,
                        help=f'Path to RAF Valley data (default: {DEFAULT_VALLEY})')
    parser.add_argument('--diff_creator', default=None,
                        help='Path to difference creator ODS (for well coordinates)')
    parser.add_argument('--coords_csv', default=DEFAULT_COORDS_CSV,
                        help=f'Path to Well_locations_height.csv (default: {DEFAULT_COORDS_CSV})')
    parser.add_argument('--dem', default=DEFAULT_DEM,
                        help=f'Path to DEM GeoTIFF (default: {DEFAULT_DEM})')
    parser.add_argument('--kml_dir', default=DEFAULT_KML_DIR,
                        help=f'Directory containing KML overlay files (default: {DEFAULT_KML_DIR})')
    # Normally unnecessary since 1.7.7: the month's exports are found in
    # living/inbox/ by name (find_wu_export). These stay for a file kept elsewhere.
    parser.add_argument('--wu_csv',
                        help="Weather Underground 'Export CSV' for the month, used INSTEAD of "
                             "scraping the dashboard (T-163). One click on the table view.")
    parser.add_argument('--wu_csv_2', help="the same, for the second gauge")
    parser.add_argument('--wu_station', default=DEFAULT_WU_STATION,
                        help=f'Weather Underground station ID (default: {DEFAULT_WU_STATION})')
    parser.add_argument('--wu_station_2', default=DEFAULT_WU_STATION_2,
                        help=f'Second local gauge, reported alongside the first '
                             f'(default: {DEFAULT_WU_STATION_2}). Pass an empty '
                             f'string to report one gauge only.')
    parser.add_argument('--no_wu', action='store_true',
                        help='Skip Weather Underground data')
    parser.add_argument('--no_valley_update', action='store_true',
                        help='Skip auto-downloading latest Valley data from Met Office')
    parser.add_argument('--output_dir', default=DEFAULT_OUTPUT_DIR,
                        help=f'Output directory (default: {DEFAULT_OUTPUT_DIR})')

    args = parser.parse_args()
    target = datetime.strptime(args.month, '%Y-%m')
    wu = None if args.no_wu else args.wu_station
    wu_2 = None if args.no_wu else (args.wu_station_2 or None)

    generate_monthly_report(
        wells_path=args.wells,
        valley_path=args.valley,
        diff_creator_path=args.diff_creator,
        coords_csv_path=args.coords_csv,
        target_month=target,
        output_dir=args.output_dir,
        dem_path=args.dem,
        kml_dir=args.kml_dir,
        wu_station=wu,
        wu_station_2=wu_2,
        wu_csv=args.wu_csv,
        wu_csv_2=args.wu_csv_2,
        update_valley=not args.no_valley_update,
    )


if __name__ == '__main__':
    main()
