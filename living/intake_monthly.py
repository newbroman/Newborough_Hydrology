#!/usr/bin/env python3
"""
Newborough monthly intake
=========================
Take a month's dipwell readings from EITHER the field logger
(well-levels-YYYY-MM.csv) OR the existing recordsheet (recordsheet.ods) and
write them into the master records workbook, preserving its formulas and charts.

For each well it computes, from the master's own geometry:
    water-table elevation (m AOD)  wte = pipe_top_elev - depth
    depth from surface             dfs = upstand - depth     (negative = below ground)
and writes a new dated column into  measured / Absolute Level / depth from surface
via LibreOffice (UNO).  It works on a COPY, never the original, and writes a
QA summary listing anything that needs review.

Date handling (Option A): the column carries the actual reading date; month
allocation downstream uses the field rule (day > 15 -> that month, else previous).

Usage:
    intake_monthly.py --master MASTER.ods --logger well-levels-2026-06.csv
    intake_monthly.py --master MASTER.ods --recordsheet recordsheet.ods --month 2026-05
"""
# ── Changelog ────────────────────────────────────────────────────────────────
# v1.1.0 (2026-07-04)
#   * Added --hub: upsert the month's computed levels into the living hub
#     (readings_living.csv) so the forecaster feeds grow each month. Idempotent
#     (replaces existing rows for month x wells; never duplicates). dfs is written
#     as the hub's depth_below_ground (= water_mAOD - ground_elev = upstand - depth,
#     verified). Runs independently of the LibreOffice/UNO ODS write.
#   * NOTE ON LINEAGE: historical hub rows came from the pipeline's cleaned mAOD
#     (via seed_living_hub.py); rows written here derive from raw master geometry +
#     field depth. That is the correct operational value for the forecaster's
#     current-state feed, but is a slightly different lineage from the frozen series.
# v1.2.0 (2026-07-04)
#   * Added --metadata well_metadata.csv: resolve reading labels via its aliases
#     and take geometry (Pipe_Top_Elev, Upstand_m) from it instead of the master's
#     measured sheet. This is the canonical geometry basis (matches seed_living_hub)
#     and recovers wells the master lacks/names differently (e.g. ceh40-42, FE1-4,
#     the forest/edge/warren short labels). Depth-below-ground stays upstand-depth.
# v1.3.0 (2026-11-06)  T-150
#   * read_logger accepts the CURRENT logger export. It exports depth_bpt_cm,
#     depth_bpt_m (below pipe top) and depth_bgl_m (below ground); read_logger
#     looked only for depth_m / depth, so col() returned None and the parse died
#     with `KeyError: None` on the first row. Measured 2026-11-06 on the 03 Nov
#     round, whose check had to be run on a shimmed copy. `depth` stays BELOW
#     PIPE TOP throughout, because wte = pipe_top - depth downstream; a missing
#     depth column now raises with the names it looked for instead of KeyError.
#   * depth_bgl_m is carried as dfs_logger and cross-checked against our own
#     upstand - depth, with its own QA section. NOTE THE SIGN: our dfs is negative
#     below ground, the logger's depth_bgl_m positive, so the test is dfs == -bgl.
#     Written the wrong way round first, which reported all 72 wells as failures
#     when every one agreed exactly - a check that cries wolf is worse than none. This is the check that finally
#     uses Martin's TWO independent captures of each reading against each other;
#     it catches a stale upstand or geometry in the logger app (the 03 Nov round
#     had four such wells: CEH42, CEH39, CEH36, 1D) without touching the depth.
# v1.2.1 (2026-07-04)
#   * ODS write is now optional (--no-ods) and best-effort: guarded so a missing
#     LibreOffice/uno module or a headless failure no longer aborts the run with
#     a traceback. QA and the hub append are written first, so they always land.
#     The master normally auto-populates from its recordsheet link, so the ODS
#     copy is incidental for the forecaster/hub workflow.
__version__ = "1.6.1"  # Hollingham (2026) — 2026-12-08 (T-161): TOLERANCE_M and OUTLIER_M are module constants, so tools/round_reconcile.py reuses them
# "1.6.0" — 2026-12-05: the recordsheet's colours mark dry wells and checks (see MARKS)
# "1.5.0" — 2026-12-05: Llyn Rhos Ddu is a GAUGE, not a dipwell (see GAUGES)
# v1.6.0 (2026-12-05)
#   * Dry wells. On the recordsheet a dry well carries its dry depth as an ordinary number (02 Dec: D7 106,
#     NW3 110, NW6 85, CEH22 81, CEH14 194, CEH2 265), and intake wrote those as water levels. Martin's
#     ruling (review-2026-12-05-dry-wells, 16:24): from the next round, a GOLD-filled cell (#FFC000) is dry
#     and RED text (#FF0000) is a reading to check. The recordsheet route now reads each cell's colours
#     from the file's own styles (content.xml + styles.xml; no LibreOffice): a dry cell writes NO hub
#     row and is listed; a red one is written and listed; any other fill or text colour in the round's
#     column is listed as unrecognised, so a slip shows instead of passing. Earlier rounds used four
#     fills without one meaning; only the column being taken in is read.
# "1.4.0" — 2026-11-24 (T-160): uno_write takes `sheets`, and never writes a second column
#   with a date a sheet's last column already carries (the measured sheet arrives through its live link).
# "1.3.0"
# v1.5.0 (2026-12-05)
#   * Llyn Rhos Ddu is read off a staff gauge, not dipped. Its recordsheet entry (9.5, 9.7, 10.4 ...)
#     is a gauge reading, and the master converts it as depth below datum = 0.52 - reading/10 (m),
#     against a datum of 7.34 m AOD (well_metadata pipe top, upstand 0). Intake read it as cm like
#     every dipwell, so 9.7 became 0.097 m and the lake "fell" 0.53 m in October and November
#     (hub 7.243 / 7.236) when it had risen to 7.79 / 7.86. Found by the November Water Watch
#     session against the master's own Absolute Level row (01 Jul 9.3 -> 7.75 ... 03 Nov 9.7 -> 7.79,
#     every month exact). GAUGES now converts the reading on both routes, after alias resolution.
#     The logger route takes the app's gauge_reading column when present (Well Logger with the lake
#     gauge input) and otherwise treats depth_bpt_cm as the raw reading, as older app exports carry.

import argparse, os, re, sys, math, subprocess, time, datetime as dt
import pandas as pd

NORM = lambda s: re.sub(r'[^a-z0-9]', '', str(s).strip().lower().split('/')[0])

# 1.6.1 (T-161): the two thresholds, named once. They were argparse defaults only, which
# tools/round_reconcile.py could not import without restating the numbers.
TOLERANCE_M = 0.005   # two captures of one reading agree within this, m
OUTLIER_M = 0.5       # a month-over-month change beyond this is listed, m

def bucket_month(d):
    """Field rule: day>15 -> that month; day<=15 -> previous month. Returns 'YYYY-MM'."""
    d = pd.to_datetime(d)
    y, m = d.year, d.month
    if d.day <= 15:
        m -= 1
        if m == 0:
            m, y = 12, y - 1
    return f"{y:04d}-{m:02d}"

# 1.5.0: wells read off a staff gauge rather than dipped. reading -> depth below datum (m) =
# zero - reading / per_m. Keyed by normalised name (canonical and the master's long form).
# Source: the master workbook's own conversion for Llyn Rhos Ddu (0.52 - reading/10), checked
# against its Absolute Level row for every 2026 round.
GAUGES = {'llynrhos': dict(zero=0.52, per_m=10.0), 'llynrhosddu': dict(zero=0.52, per_m=10.0)}
# The recordsheet labels the lake "ll" (the master's import is VLOOKUP("ll"; ...)), a label
# no alias in well_metadata carries. It is renamed to whichever lake key the geometry knows.
GAUGE_LABELS = {'ll': ('llynrhos', 'llynrhosddu')}

def apply_gauges(readings, known=()):
    """Replace a gauge well's cm-read depth with depth = zero - reading/per_m (1.5.0)."""
    for lab, targets in GAUGE_LABELS.items():
        if lab in readings:
            to = next((t for t in targets if t in known), targets[0])
            readings.setdefault(to, readings.pop(lab))
    for w, r in readings.items():
        g = GAUGES.get(w)
        if g is None:
            continue
        reading = r.get('gauge_reading')
        if reading is None:
            reading = r['depth'] * 100.0     # read as cm upstream: undo that to get the raw reading
        r['depth'] = round(g['zero'] - reading / g['per_m'], 4)
        r['gauge_reading'] = reading
    return readings

def _num(v):
    try:
        f = float(v); return f if math.isfinite(f) else None
    except (TypeError, ValueError):
        return None

# ───────────────────────── master ─────────────────────────
def load_master(path):
    xl = pd.ExcelFile(path, engine='odf')
    meas = xl.parse('measured', header=None)
    al   = xl.parse('Absolute Level', header=None)
    dfs  = xl.parse('depth from surface', header=None)

    geom = {}
    for ri in range(len(meas)):
        w = NORM(meas.iat[ri, 10])
        if not w or w == 'nan' or w in geom:
            continue
        geom[w] = dict(ground=_num(meas.iat[ri, 4]),
                       upstand=_num(meas.iat[ri, 5]),
                       pipe=_num(meas.iat[ri, 6]))

    def rowmap(df, cols):
        rm = {}
        for ri in range(2, len(df)):
            for c in cols:
                k = NORM(df.iat[ri, c])
                if k and k != 'nan' and k not in rm:
                    rm[k] = ri
        return rm

    rows = dict(measured=rowmap(meas, [10]), al=rowmap(al, [0, 1]), dfs=rowmap(dfs, [0, 1]))

    def last_date_col(df, start):
        last = start - 1
        for c in range(start, df.shape[1]):
            v = df.iat[1, c]
            if pd.notna(v):
                try:
                    pd.to_datetime(v); last = c
                except Exception:
                    pass
        return last

    lastcol = dict(measured=last_date_col(meas, 11),
                   al=last_date_col(al, 2),
                   dfs=last_date_col(dfs, 2))

    prev_wte = {}
    lc = lastcol['al']
    for w, ri in rows['al'].items():
        v = _num(al.iat[ri, lc])
        if v is not None:
            prev_wte[w] = v

    return dict(geom=geom, rows=rows, lastcol=lastcol, prev_wte=prev_wte)

# ───────────────────────── input adapters ─────────────────────────
def read_logger(path):
    df = pd.read_csv(path)
    cols = {c.lower(): c for c in df.columns}
    def col(*names):
        for n in names:
            if n in cols: return cols[n]
        return None
    c_id = col('wellid', 'well', 'id')
    # 1.3.0 (T-150): the logger exports depth_bpt_m (below pipe top) and
    # depth_bgl_m (below ground); older files carried depth_m. `depth` here is
    # ALWAYS below pipe top, because wte = pipe_top - depth downstream.
    c_d = col('depth_m', 'depth', 'depth_bpt_m')
    c_bgl = col('depth_bgl_m')
    c_w = col('wte_maod', 'wte'); c_dt = col('date', 'datedisplay')
    c_g = col('gauge_reading')   # 1.5.0: the app's raw lake-gauge reading, when it records one
    if c_d is None:
        raise ValueError(
            f"no depth-below-pipe-top column in {path}; looked for "
            f"depth_m / depth / depth_bpt_m, found {sorted(cols)}")
    out = {}
    for _, r in df.iterrows():
        w = NORM(r[c_id]); depth = _num(r[c_d])
        if not w or depth is None: continue
        out[w] = dict(depth=depth, wte_logger=_num(r[c_w]) if c_w else None,
                      dfs_logger=_num(r[c_bgl]) if c_bgl else None,
                      gauge_reading=_num(r[c_g]) if c_g else None,
                      date=r[c_dt] if c_dt else None, raw=str(r[c_id]).strip())
    dates = [pd.to_datetime(v['date']) for v in out.values() if v['date']]
    coldate = max(dates) if dates else None
    return out, coldate

# 1.6.0: the recordsheet's colour code (Martin, 2026-12-05). Hex, lower case.
MARK_DRY_FILL = '#ffc000'     # gold fill: the well was dry; the number is its dry depth
MARK_CHECK_TEXT = '#ff0000'   # red text: a reading Martin flags to check
_PLAIN_FILL = {None, 'transparent', '#ffffff'}
_PLAIN_TEXT = {None, '#000000'}

def recordsheet_colours(path, sheet_name='Sheet1', max_row=400, max_col=400):
    """{(row, col): (fill, text)} for every cell of `sheet_name` that is not plain, read from the ODS
    styles without LibreOffice. Rows and columns count from 0, as pandas' header=None grid does."""
    import zipfile, xml.etree.ElementTree as ET
    NS = dict(office='urn:oasis:names:tc:opendocument:xmlns:office:1.0',
              style='urn:oasis:names:tc:opendocument:xmlns:style:1.0',
              table='urn:oasis:names:tc:opendocument:xmlns:table:1.0',
              fo='urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0')
    q = lambda p, n: '{%s}%s' % (NS[p], n)
    with zipfile.ZipFile(path) as z:
        roots = [ET.fromstring(z.read(n)) for n in ('styles.xml', 'content.xml') if n in z.namelist()]
    styles = {}
    for root in roots:
        for st in root.iter(q('style', 'style')):
            if st.get(q('style', 'family')) != 'table-cell':
                continue
            tc = st.find(q('style', 'table-cell-properties')); tx = st.find(q('style', 'text-properties'))
            styles[st.get(q('style', 'name'))] = dict(
                parent=st.get(q('style', 'parent-style-name')),
                fill=(tc.get(q('fo', 'background-color')) if tc is not None else None),
                text=(tx.get(q('fo', 'color')) if tx is not None else None))
    def resolve(name):
        fill = text = None; seen = set()
        while name and name in styles and name not in seen:
            seen.add(name); s_ = styles[name]
            fill = fill or s_['fill']; text = text or s_['text']; name = s_['parent']
        return (fill.lower() if fill else None), (text.lower() if text else None)
    content = roots[-1]
    tbl = next((t for t in content.iter(q('table', 'table')) if t.get(q('table', 'name')) == sheet_name), None)
    if tbl is None:
        return {}
    col_default = []
    for c in tbl.iter(q('table', 'table-column')):
        n = int(c.get(q('table', 'number-columns-repeated'), '1'))
        col_default.extend([c.get(q('table', 'default-cell-style-name'))] * min(n, max_col))
    out, r = {}, 0
    for row in tbl.iter(q('table', 'table-row')):
        nr = int(row.get(q('table', 'number-rows-repeated'), '1'))
        cells, c = [], 0
        for cell in row:
            if cell.tag not in (q('table', 'table-cell'), q('table', 'covered-table-cell')):
                continue
            nc = int(cell.get(q('table', 'number-columns-repeated'), '1'))
            sname = cell.get(q('table', 'style-name'))
            for k in range(min(nc, max_col - c)):
                cc = c + k
                name = sname or (col_default[cc] if cc < len(col_default) else None)
                if name:
                    fill, text = resolve(name)
                    if fill not in _PLAIN_FILL or text not in _PLAIN_TEXT:
                        cells.append((cc, fill if fill not in _PLAIN_FILL else None,
                                      text if text not in _PLAIN_TEXT else None))
            c += nc
            if c >= max_col:
                break
        for k in range(min(nr, max_row - r)):
            for cc, fill, text in cells:
                out[(r + k, cc)] = (fill, text)
        r += nr
        if r >= max_row:
            break
    return out

def read_recordsheet(path, target_month):
    d = pd.read_excel(path, engine='odf', sheet_name='Sheet1', header=None)
    col, coldate = None, None
    for c in range(1, d.shape[1]):
        v = d.iat[0, c]
        if pd.isna(v): continue
        try:
            if bucket_month(v) == target_month:
                col, coldate = c, pd.to_datetime(v); break
        except Exception:
            pass
    if col is None:
        return {}, None
    out = {}
    marks = dict(dry=[], flagged=[], unrecognised=[])
    try:
        colours = recordsheet_colours(path)
    except Exception as e:                       # a colour read must never stop the intake
        colours = {}
        marks['unrecognised'].append(('(colours not read)', None, f"{type(e).__name__}: {e}"))
    for ri in range(1, len(d)):
        w = NORM(d.iat[ri, 0])
        if not w or w == 'nan': continue
        cm = _num(d.iat[ri, col])
        raw = str(d.iat[ri, 0]).strip()
        fill, text = colours.get((ri, col), (None, None))
        if fill == MARK_DRY_FILL:
            marks['dry'].append((raw, cm)); continue          # dry: no reading, no hub row
        if text == MARK_CHECK_TEXT:
            marks['flagged'].append((raw, cm))
        elif fill or text:
            marks['unrecognised'].append((raw, cm, f"fill {fill or '-'}, text {text or '-'}"))
        if cm is None: continue
        out[w] = dict(depth=cm / 100.0, wte_logger=None, dfs_logger=None,
                      date=coldate, raw=raw)
    read_recordsheet.marks = marks
    return out, coldate

def load_metadata(path):
    """
    Load geometry + alias resolution from well_metadata.csv (the canonical source,
    same basis as seed_living_hub.py). Returns (alias_map, geom):
      alias_map: {normalised name-or-alias -> normalised canonical name}
      geom:      {normalised canonical name -> {pipe, upstand, ground}}
    """
    md = pd.read_csv(path)
    md.columns = [c.strip() for c in md.columns]
    need = {"Name", "Pipe_Top_Elev", "Upstand_m"}
    missing = need - set(md.columns)
    if missing:
        raise ValueError(f"{path} missing column(s): {sorted(missing)}")
    alias, geom = {}, {}
    for _, r in md.iterrows():
        nm = NORM(r["Name"])
        if not nm or nm == "nan":
            continue
        alias[nm] = nm
        pipe, up = _num(r["Pipe_Top_Elev"]), _num(r["Upstand_m"])
        geom[nm] = dict(pipe=pipe, upstand=up,
                        ground=(pipe - up) if (pipe is not None and up is not None) else None)
        a = r.get("aliases")
        if pd.notna(a) and str(a) != "nan":
            for x in re.split(r"[;,]", str(a)):
                if NORM(x):
                    alias.setdefault(NORM(x), nm)
    return alias, geom


# ───────────────────────── compute + QA ─────────────────────────
def compute(master, readings, tol, outlier):
    geom, prev = master['geom'], master['prev_wte']
    vals = {}          # well -> dict(depth, wte, dfs)
    qa = dict(unmatched=[], no_geometry=[], crosscheck=[], dfs_crosscheck=[],
              outliers=[])
    for w, r in readings.items():
        g = geom.get(w)
        if g is None:
            qa['unmatched'].append(r['raw']); continue
        if g['pipe'] is None or g['upstand'] is None:
            qa['no_geometry'].append(r['raw']); continue
        depth = r['depth']
        wte = round(g['pipe'] - depth, 3)
        dfs = round(g['upstand'] - depth, 3)
        vals[w] = dict(depth=round(depth, 3), wte=wte, dfs=dfs, raw=r['raw'])
        if r['wte_logger'] is not None and abs(wte - r['wte_logger']) > tol:
            qa['crosscheck'].append((r['raw'], wte, r['wte_logger'], round(wte - r['wte_logger'], 3)))
        # 1.3.0: the logger's own depth-below-ground against ours. This is the
        # one check that uses Martin's two independent captures of the same
        # reading against each other (2026-11-06). It catches a wrong UPSTAND or
        # a stale geometry in the logger app without touching the depth itself.
        # SIGN: our dfs is negative below ground (upstand - depth); the logger's
        # depth_bgl_m is positive below ground. So they agree when dfs == -bgl.
        # Compared the wrong way round on first writing, which made all 72 wells
        # "fail" when every one of them agreed exactly (2026-11-06).
        if r.get('dfs_logger') is not None and abs(dfs + r['dfs_logger']) > tol:
            qa['dfs_crosscheck'].append(
                (r['raw'], dfs, -r['dfs_logger'], round(dfs + r['dfs_logger'], 3)))
        if w in prev and abs(wte - prev[w]) > outlier:
            qa['outliers'].append((r['raw'], prev[w], wte, round(wte - prev[w], 3)))
    read_wells = set(readings)
    qa['missing'] = sorted(w for w in master['rows']['al'] if w not in read_wells)
    return vals, qa

def write_qa(qa, path, month, coldate, n_written):
    L = [f"# Intake QA — {month}", "",
         f"Reading date in column: **{coldate.date() if coldate is not None else 'n/a'}**",
         f"Wells written: **{n_written}**", ""]
    def sec(title, items, fmt):
        L.append(f"## {title} ({len(items)})")
        L.extend(fmt(x) for x in items) if items else L.append("_none_")
        L.append("")
    sec("Unmatched — in input, no master row (add these)", qa['unmatched'], lambda x: f"- {x}")
    sec("No geometry in master (cannot compute)", qa['no_geometry'], lambda x: f"- {x}")
    sec("Cross-check fails (computed wte vs logger wte > tol)", qa['crosscheck'],
        lambda x: f"- {x[0]}: computed {x[1]}  logger {x[2]}  diff {x[3]} m")
    sec("Depth-below-ground cross-check fails (ours vs logger depth_bgl_m > tol)",
        qa.get('dfs_crosscheck', []),
        lambda x: f"- {x[0]}: computed {x[1]}  logger {x[2]}  diff {x[3]} m")
    sec("Outliers (month-over-month change beyond threshold)", qa['outliers'],
        lambda x: f"- {x[0]}: {x[1]} -> {x[2]} m (change {x[3]} m)")
    sec("Dry (gold-filled on the recordsheet) — no hub row written; the number is the dry depth",
        qa.get('dry', []), lambda x: f"- {x[0]}: dry at {x[1]} cm")
    sec("Flagged to check (red text on the recordsheet) — written; please confirm",
        qa.get('flagged', []), lambda x: f"- {x[0]}: {x[1]} cm")
    sec("Unrecognised colour in this round's column (neither gold fill nor red text) — written as a reading",
        qa.get('unrecognised', []), lambda x: f"- {x[0]}: {x[1]} cm ({x[2]})")
    sec("Master wells with no reading this month", qa['missing'], lambda x: f"- {x}")
    open(path, 'w').write("\n".join(L))

# ───────────────────────── LibreOffice (UNO) write ─────────────────────────
def uno_write(master_path, out_path, master, vals, coldate, port=2002, sheets=None):
    """Write this month's column into the master's three sheets.

    2026-11-24 (T-160): `sheets` names which of ('measured', 'Absolute Level', 'depth from surface') to write; None
    means all three. And whatever it names, a sheet whose LAST column already carries this date is SKIPPED and said
    so: MONTHLY_ROUTINE step 0 has the master pick `measured` up from recordsheet.ods through its live link, so in
    the normal month that sheet already has the column, and writing it again appended a second column with the same
    date (measured 2026-11-06: measured at lastcol 296, the derived sheets at 286)."""
    import uno
    from com.sun.star.beans import PropertyValue
    profile = 'file:///tmp/nw_lo_profile'
    proc = subprocess.Popen(
        ['soffice', '--headless', '--norestore', '--nologo', '--invisible',
         '--nofirststartwizard', '-env:UserInstallation=' + profile,
         f'--accept=socket,host=127.0.0.1,port={port};urp;StarOffice.ServiceManager'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local)
    ctx = None
    for _ in range(60):
        try:
            ctx = resolver.resolve(
                f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext"); break
        except Exception:
            time.sleep(0.5)
    if ctx is None:
        raise RuntimeError("Could not connect to LibreOffice")
    smgr = ctx.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    def pv(n, v):
        p = PropertyValue(); p.Name = n; p.Value = v; return p
    doc = desktop.loadComponentFromURL("file://" + os.path.abspath(master_path),
                                        "_blank", 0, (pv("Hidden", True),))
    try:
        iso = coldate.strftime('%Y-%m-%d') if coldate is not None else dt.date.today().isoformat()
        plan = [('measured', 'measured', master['lastcol']['measured'] + 1, 'depth'),
                ('Absolute Level', 'al', master['lastcol']['al'] + 1, 'wte'),
                ('depth from surface', 'dfs', master['lastcol']['dfs'] + 1, 'dfs')]
        book = doc.Sheets
        for sheet_name, key, newcol, field in plan:
            if sheets is not None and sheet_name not in sheets:
                continue
            sh = book.getByName(sheet_name)
            have = sh.getCellByPosition(newcol - 1, 1).getString().strip()
            if have[:10] == iso:
                print(f"  {sheet_name}: its last column is already {iso} - not writing a second one")
                continue
            sh.getCellByPosition(newcol, 1).setString(iso)        # date header in row 1
            rmap = master['rows'][key]
            for w, v in vals.items():
                ri = rmap.get(w)
                if ri is None: continue
                sh.getCellByPosition(newcol, ri).setValue(v[field])
        doc.calculateAll()
        doc.storeToURL("file://" + os.path.abspath(out_path), (pv("FilterName", "calc8"),))
    finally:
        doc.close(False)
        try: desktop.terminate()
        except Exception: pass

# ───────────────────────── living hub upsert ─────────────────────────
def append_to_hub(hub_path, month, vals, dry=()):
    """
    Upsert this month's computed levels into the living hub (readings_living.csv).

    Idempotent: any existing hub rows for (this month x these wells) are replaced,
    so re-running a month overwrites cleanly and never duplicates. Well ids are
    already normalised in `vals` (matching the seed convention). `dfs` is written
    as depth_below_ground (algebraically identical to water_mAOD - ground_elev).

    1.6.0: `dry` names wells marked dry this round; any hub row they have for this month (an
    earlier run's dry depth taken as a level) is removed, so a re-run leaves no false level.

    Returns (n_written, n_updated).
    """
    new = pd.DataFrame([
        {"well": w, "date": month,
         "water_mAOD": v["wte"], "depth_below_ground": v["dfs"]}
        for w, v in vals.items()
    ])
    if new.empty and not dry:
        return 0, 0
    if os.path.exists(hub_path):
        hub = pd.read_csv(hub_path)
        hub["date"] = hub["date"].astype(str).str.slice(0, 7)   # normalise to YYYY-MM
        n_dry = int(((hub["date"] == month) & (hub["well"].isin(set(dry)))).sum())
        hub = hub[~((hub["date"] == month) & (hub["well"].isin(set(dry))))]
        if n_dry:
            print(f"  hub: removed {n_dry} {month} row(s) for wells marked dry: {sorted(set(dry))}")
        if new.empty:
            hub.sort_values(["well", "date"]).reset_index(drop=True).to_csv(hub_path, index=False)
            return 0, 0
        wells = set(new["well"])
        mask = (hub["date"] == month) & (hub["well"].isin(wells))
        n_upd = int(mask.sum())
        hub = hub[~mask]
        out = pd.concat([hub, new], ignore_index=True)
    else:
        out, n_upd = new, 0
    out = out.sort_values(["well", "date"]).reset_index(drop=True)
    out.to_csv(hub_path, index=False)
    return len(new), n_upd


# ───────────────────────── main ─────────────────────────
def main():
    ap = argparse.ArgumentParser(description="Newborough monthly intake")
    ap.add_argument('--master', required=True)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument('--logger', help='well-levels-YYYY-MM.csv from the field logger')
    src.add_argument('--recordsheet', help='recordsheet.ods (cm readings)')
    ap.add_argument('--month', help='YYYY-MM (required for --recordsheet; for --logger, derived if omitted)')
    ap.add_argument('--tolerance', type=float, default=TOLERANCE_M, help='logger cross-check tolerance, m')
    ap.add_argument('--outlier', type=float, default=OUTLIER_M, help='month-over-month outlier flag, m')
    ap.add_argument('--outdir', default='.')
    ap.add_argument('--hub', help='living hub CSV (readings_living.csv); if given, upsert this month into the hub')
    ap.add_argument('--metadata', help='well_metadata.csv; if given, resolve well ids via its aliases and take geometry from it (canonical basis, recovers wells the master lacks)')
    ap.add_argument('--no-ods', dest='no_ods', action='store_true', help='skip the LibreOffice/UNO write of the master ODS copy (incidental for the hub/forecaster workflow)')
    args = ap.parse_args()

    master = load_master(args.master)

    if args.logger:
        readings, coldate = read_logger(args.logger)
        month = args.month or (bucket_month(coldate) if coldate is not None else None)
    else:
        if not args.month:
            ap.error("--month YYYY-MM is required with --recordsheet")
        readings, coldate = read_recordsheet(args.recordsheet, args.month)
        month = args.month
        if not readings:
            print(f"No recordsheet column buckets to {args.month}"); sys.exit(2)

    # Canonical geometry + alias resolution from well_metadata.csv (recommended:
    # matches the seed basis and recovers wells the master's measured sheet lacks).
    if args.metadata:
        alias_map, meta_geom = load_metadata(args.metadata)
        readings = {alias_map.get(k, k): v for k, v in readings.items()}
        master['geom'] = meta_geom
        print(f"  metadata: {len(meta_geom)} wells from {args.metadata} "
              f"({len(alias_map) - len(meta_geom)} aliases)")

    readings = apply_gauges(readings, master['geom'])   # 1.5.0: Llyn Rhos Ddu is a gauge, not a dipwell
    vals, qa = compute(master, readings, args.tolerance, args.outlier)
    qa.update(getattr(read_recordsheet, 'marks', {}) if not args.logger else {})   # 1.6.0
    dry_keys = [NORM(x[0]) for x in qa.get('dry', [])]
    if args.metadata:
        dry_keys = [alias_map.get(k, k) for k in dry_keys]
    dry_keys += [t for k in list(dry_keys) for t in GAUGE_LABELS.get(k, ())]

    # Upsert into the living hub first, so it updates even if the ODS write fails.
    if args.hub and month:
        n_new, n_upd = append_to_hub(args.hub, month, vals, dry=dry_keys)
        print(f"  hub: {n_new} wells written for {month} ({n_upd} updated, {n_new - n_upd} new) -> {args.hub}")
        if qa['outliers'] or qa['crosscheck']:
            print("  ! flagged wells were still written; review the QA and re-run to overwrite after any fix.")

    os.makedirs(args.outdir, exist_ok=True)
    base = os.path.splitext(os.path.basename(args.master))[0]
    out_ods = os.path.join(args.outdir, f"{base}_{month}_intake.ods")
    out_qa  = os.path.join(args.outdir, f"intake_QA_{month}.md")

    # QA is written first so it always lands, independent of the optional ODS write.
    write_qa(qa, out_qa, month, coldate, len(vals))

    # ODS write is optional and best-effort. The master normally auto-populates
    # from its recordsheet link, and LibreOffice/uno may be unavailable.
    if args.no_ods:
        print("  ODS write skipped (--no-ods)")
    else:
        try:
            uno_write(args.master, out_ods, master, vals, coldate)
            print(f"  -> {out_ods}")
        except Exception as e:  # noqa: BLE001 — uno missing / LibreOffice not running
            print(f"  ! ODS write skipped ({type(e).__name__}); hub and QA are written. "
                  f"Master carries {month} via its recordsheet link.", file=sys.stderr)

    print(f"  wrote {len(vals)} wells for {month} (column date {coldate.date() if coldate is not None else 'n/a'})")
    print(f"  -> {out_qa}")
    for k in ('unmatched', 'no_geometry', 'crosscheck', 'outliers'):
        if qa[k]:
            print(f"  ! {len(qa[k])} {k} — see QA")

if __name__ == '__main__':
    main()
