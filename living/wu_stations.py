#!/usr/bin/env python3
"""wu_stations.py — find the two nearest Weather Underground stations with a complete month, and write
their daily rainfall where newborough_report.py finds it.

    source ~/.newborough_venv/bin/activate
    python living/wu_stations.py 2026-11                 # search, choose, write CSVs + screenshots
    python living/wu_stations.py 2026-11 --dry-run       # search and report only

WHY (Martin, 2026-12-05). WU's "Export CSV" became a Premium download, and the two configured gauges
went bad in November 2026: IBODOR4 had 21 of 30 days and near-zero rain, and IBODOR6 had 9 days. He
asked for "more searching every month, to find the nearest 2 stations with a complete monthly record",
and chose a script that reads the stations' public monthly table pages, accepting WU's terms-of-use
risk (review-2026-12-05-wu-gauges, option 2). WU fills that table in the browser, not in the page's
HTML, so this drives a headless Chromium (Playwright) and reads the rendered table. It uses no API
key, and it opens one page per station at a polite pace.

TERMS OF USE. Weather Underground's terms restrict automated collection from its site. Martin accepted
that risk knowingly (2026-12-05). The script keeps it small: one page at a time, PAUSE_S seconds
apart, at most --max-pages pages a month, and a User-Agent that says what it is and carries no
personal details. If WU objects or the page changes, stop using it: RAF Valley remains the
newsletter's reference, and the report runs without the local gauges (--no_wu).

Where it writes (nothing in either repository, and nothing in ~ itself):
  living/inbox/weather-history-<YYYY>-<MM>-01_<STATION>.csv   the two chosen stations' daily rain (gitignored)
  living/inbox/WU_<STATION>_<YYYY>-<MM>.png                    a screenshot of each one's page (gitignored)
  living/output/wu_stations_<YYYY>-<MM>.md                     every station looked at, and why (gitignored)
  living/inbox/wu_stations_<YYYY>-<MM>.txt                     the chosen two, one per line, for run_report.sh

WHAT THE GAUGES ARE FOR (Martin, 2026-12-05): "the main objective is actually to get the pattern of
rainfall, not so much the rainfall totals ... we rely on RAF Valley for the modelling and the
research". So the nearest two COMPLETE stations are taken even across the Menai (Caernarfon) or a few
km further out, and their distance is reported. The Valley-ratio test below only catches broken
gauges; it does not judge which station is "right".

What it does:
  1. Starts from SEED stations, reads each one's monthly table, and follows the "nearby stations"
     links, keeping every station within --radius km of the warren (at most --max-pages pages).
  2. Per station: position, name, and the daily PRECIP TOTAL column (inches are converted to mm).
     A station QUALIFIES when it has every day of the month, no day above 150 mm (a spike), and a
     month total between 0.5x and 2x RAF Valley's (living/inbox/valleydata.txt), which catches broken
     gauges such as ILLANG24's 7740 in.
  3. Chooses the nearest two that qualify. For each it writes
       living/inbox/weather-history-<YYYY>-<MM>-01_<STATION>.csv   (Time, Precip. Rate, Precip. Accum.; mm)
       living/inbox/WU_<STATION>_<YYYY>-<MM>.png                    (the page, as the record)
     and lists every candidate in living/output/wu_stations_<YYYY>-<MM>.md.
  4. Prints the two --wu_station flags for the report.

Setup, once, inside the report venv:
    pip install playwright && python -m playwright install chromium
"""
import argparse, calendar, csv, datetime as dt, math, os, re, sys, time

__version__ = "0.1.0"  # Hollingham (2026) - 2026-12-05: first version; Martin chose the page reader (option 2)

HERE = os.path.dirname(os.path.abspath(__file__))
INBOX = os.path.join(HERE, 'inbox')
OUTPUT = os.path.join(HERE, 'output')
WARREN = (53.155, -4.365)       # Newborough Warren, middle of the dipwell network
SEED = ['ILLANF34', 'IANGLESE8', 'IGAERW3', 'IBODOR4', 'IHOLYH29']
SPIKE_MM = 150.0
PAUSE_S = 5                     # between pages: one page at a time, never in parallel
UA = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 '
      f'Safari/537.36 NRG-rainfall-check/{__version__} (monthly, one page per station)')


def km(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 2 * R * math.asin(math.sqrt(h))


def valley_total(year, month, path=os.path.join(INBOX, 'valleydata.txt')):
    try:
        for line in open(path, encoding='utf-8', errors='replace'):
            f = line.split()
            if len(f) >= 6 and f[0] == str(year) and f[1] == str(month):
                return float(re.sub(r'[^0-9.]', '', f[5]))
    except OSError:
        pass
    return None


def read_station(page, st, year, month):
    url = f"https://www.wunderground.com/dashboard/pws/{st}/table/{year}-{month}-1/{year}-{month}-1/monthly"
    page.goto(url, wait_until='domcontentloaded', timeout=60000)
    try:
        page.wait_for_selector('table.grouped tr', timeout=20000)
    except Exception:
        pass
    page.wait_for_timeout(2500)
    rows = page.eval_on_selector_all(
        'table.grouped tr', "trs => trs.map(r => Array.from(r.querySelectorAll('th,td')).map(c => c.innerText.trim()))")
    name = (page.query_selector('h1').inner_text().strip() if page.query_selector('h1') else st)
    body = page.inner_text('body')
    m = re.search(r'(\d+\.\d+)\s*°\s*N\s*,?\s*(\d+\.\d+)\s*°\s*([EW])', body)
    pos = (float(m.group(1)), float(m.group(2)) * (-1 if m.group(3) == 'W' else 1)) if m else None
    near = page.eval_on_selector_all(
        'a[href*="/dashboard/pws/"]', "as => as.map(a => a.getAttribute('href').split('/').pop())")
    near = sorted({n for n in near if re.fullmatch(r'I[A-Z0-9]+', n or '') and n != st})
    daily = []
    if len(rows) > 2:
        head = ' '.join(rows[0]).upper()
        sub = rows[1]
        cols = [i for i, h in enumerate(sub) if h.upper().startswith('TOTAL')]
        rcol = [i for i, h in enumerate(sub) if h.upper().startswith('MAX RATE')]
        inch = 'PRESSURE (IN)' in head or any('(IN)' in h.upper() for h in sub)
        f = 25.4 if inch else 1.0
        for r in rows[2:]:
            if not cols or len(r) <= cols[-1] + 1:
                continue
            tot, rate = r[cols[-1] + 1], (r[rcol[-1] + 1] if rcol else '')
            num = lambda v: float(v) * f if re.fullmatch(r'-?\d+(\.\d+)?', v or '') else None
            if re.fullmatch(r'\d{1,2}/\d{1,2}', r[0]) and int(r[0].split('/')[0]) == month:
                daily.append((r[0], num(rate), num(tot)))
    return dict(station=st, name=name, pos=pos, near=near, daily=daily, url=url)


def assess(s, year, month, valley):
    n = calendar.monthrange(year, month)[1]
    have = [d for d in s['daily'] if d[2] is not None]
    total = sum(d[2] for d in have)
    spikes = [d[0] for d in have if d[2] > SPIKE_MM]
    reasons = []
    if len(have) < n:
        reasons.append(f"{n - len(have)} days missing")
    if spikes:
        reasons.append(f"spike {', '.join(spikes)}" if len(spikes) <= 3 else f"{len(spikes)} days above {SPIKE_MM:.0f} mm (broken gauge)")
    if valley and not spikes and not (0.5 * valley <= total <= 2 * valley):
        reasons.append(f"total {total:.1f} mm against Valley {valley:.1f}")
    s.update(days=len(have), days_expected=n, total_mm=total, ok=not reasons, why='; '.join(reasons) or 'complete')
    s['km'] = km(WARREN, s['pos']) if s['pos'] else None
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('month', help='YYYY-MM')
    ap.add_argument('--radius', type=float, default=15.0, help='km from the warren (default %(default)s)')
    ap.add_argument('--max-pages', type=int, default=25)
    ap.add_argument('--pick', type=int, default=2)
    ap.add_argument('--dry-run', action='store_true', help='report only; write no CSV or screenshot')
    ap.add_argument('--inbox', default=INBOX)
    ap.add_argument('--chrome', help='a Chromium executable, if Playwright\'s own is not installed')
    a = ap.parse_args()
    year, month = map(int, a.month.split('-'))
    valley = valley_total(year, month, os.path.join(a.inbox, 'valleydata.txt'))
    print(f"wu_stations {__version__}: {a.month}, radius {a.radius} km, Valley {valley if valley else '?'} mm")

    from playwright.sync_api import sync_playwright
    seen, queue, out = set(), list(SEED), []
    with sync_playwright() as pw:
        b = pw.chromium.launch(**({'executable_path': a.chrome} if a.chrome else {}))
        ctx = b.new_context(viewport={'width': 1400, 'height': 1000}, user_agent=UA)
        page = ctx.new_page()
        while queue and len(seen) < a.max_pages:
            st = queue.pop(0)
            if st in seen:
                continue
            seen.add(st)
            try:
                s = assess(read_station(page, st, year, month), year, month, valley)
            except Exception as e:
                print(f"  {st:10} could not be read: {str(e).splitlines()[0]}")
                continue
            if s['km'] is None or s['km'] > a.radius:
                where = '?' if s['km'] is None else f"{s['km']:.1f}"
                print(f"  {st:10} {where} km - outside the radius")
                continue
            out.append(s)
            print(f"  {st:10} {s['km']:5.1f} km  {s['days']:2}/{s['days_expected']}  {s['total_mm']:7.1f} mm  {s['why']}")
            queue += [n for n in s['near'] if n not in seen]
            time.sleep(PAUSE_S)
        out.sort(key=lambda s: s['km'])
        chosen = [s for s in out if s['ok']][:a.pick]

        if not a.dry_run:
            os.makedirs(a.inbox, exist_ok=True)
            for s in chosen:
                fn = os.path.join(a.inbox, f"weather-history-{year}-{month:02d}-01_{s['station']}.csv")
                with open(fn, 'w', newline='') as f:
                    w = csv.writer(f)
                    w.writerow(['Time', 'Precip. Rate', 'Precip. Accum.'])
                    for t, rate, tot in s['daily']:
                        w.writerow([t, '' if rate is None else f"{rate:.2f} mm/hr", '' if tot is None else f"{tot:.2f} mm"])
                page.goto(s['url'], wait_until='domcontentloaded', timeout=60000)
                page.wait_for_timeout(6000)
                png = os.path.join(a.inbox, f"WU_{s['station']}_{year}-{month:02d}.png")
                page.screenshot(path=png, full_page=True)
                print(f"  wrote {os.path.basename(fn)} and {os.path.basename(png)}")
        b.close()

    os.makedirs(OUTPUT, exist_ok=True)
    md = os.path.join(OUTPUT, f"wu_stations_{year}-{month:02d}.md")
    with open(md, 'w') as f:
        f.write(f"# Weather Underground stations, {a.month}\n\nRAF Valley: {valley if valley else '?'} mm. "
                f"Searched within {a.radius} km of {WARREN} on {dt.date.today().isoformat()}.\n\n"
                "| station | name | km | days | mm | verdict |\n|---|---|---|---|---|---|\n")
        for s in out:
            mark = ' **chosen**' if s in chosen else ''
            f.write(f"| {s['station']} | {s['name']} | {s['km']:.1f} | {s['days']}/{s['days_expected']} | "
                    f"{s['total_mm']:.1f} | {s['why']}{mark} |\n")
    print(f"  -> {md}")
    if len(chosen) < a.pick:
        sys.exit(f"only {len(chosen)} station(s) qualify - widen --radius, or run the report with fewer gauges")
    if not a.dry_run:
        with open(os.path.join(a.inbox, f"wu_stations_{year}-{month:02d}.txt"), 'w') as f:
            f.write(''.join(f"{s['station']}\t{s['km']:.1f} km\t{s['name']}\n" for s in chosen[:2]))
    print("report flags: " + ' '.join(f"--wu_station{'' if i == 0 else '_2'} {s['station']}"
                                       for i, s in enumerate(chosen[:2])))


if __name__ == '__main__':
    main()
