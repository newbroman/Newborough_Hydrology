#!/usr/bin/env python3
"""master_add_round.py — add a reading round to the master workbook, and extend its derived sheets.

Run with the system Python (LibreOffice's `uno` lives there, not in the venv):

    /usr/bin/python3 living/master_add_round.py "<master.ods>"            # dry run: says what it would do
    /usr/bin/python3 living/master_add_round.py "<master.ods>" --write    # backs up, then writes in place

What it does, in order:
  1. Reads ~/Downloads/recordsheet.ods itself (Sheet1: labels in A, the newest round in B, its date
     in B1). LibreOffice does not refresh the master's link to it when run headless, so each row's
     import VLOOKUP is evaluated here with the row's own key ("l1", K72 …) against A2:B130, and the
     result is passed through the row's own `m values` formula (/100 for a dipwell, 0.52 - g/10 for
     the lake gauge). The link cells themselves are left as they are.
  2. `measured`: if the round's date is not yet a column, inserts one after the last date column and
     fills it. The recordsheet's colours (Martin, 2026-12-05: "gold fill = dry, red text = check"):
     a reading with a GOLD fill (#FFC000) is dry - the cell is left empty with the comment
     "Dry at N", N the recordsheet number as written (cm). RED text (#FF0000) is written and listed
     to check. Any other fill or text colour is written and listed as unrecognised. A well that
     was dry last round but is not gold now is written and listed (a fallback, not an automatic
     dry). A key that matches no recordsheet label is left blank and listed. If the column is already there (made by hand), only
     its error and blank cells are filled - a gold one as dry, never over an existing "Dry" - and
     each is listed.
     It refuses to save if the new column has fewer than 60% of last round's cells.
  3. `Absolute Level`, `depth from surface`, `Relative leve`: copies each sheet's last formula column
     right until it reaches `measured`'s last date, exactly as dragging the fill handle would, and
     points each new header at measured's date cell.
  4. --write: copies the master to "<name>_<YYYY-MM-DD>.ods" (the date it was last saved) beside it,
     then saves the master in place. Without --write it only reports.

It never edits a formula in an existing column and never touches any other sheet. Charts whose
ranges end at a fixed column do not grow; it says so.
"""
import argparse, datetime as dt, os, re, shutil, subprocess, sys, time, zipfile

__version__ = "0.1.2"  # 2026-12-05: the recordsheet's colours decide dry (gold fill) and check (red text)
# 0.1.1  2026-12-05: keeps the workbook's view settings (freeze panes) across a headless save

MEAS = 'measured'
DERIVED = ('Absolute Level', 'depth from surface', 'Relative leve')
MEAS_NAME_COL = 10          # K: the well label in `measured`
MEAS_FIRST_DATE_COL = 11    # L
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}')
GOLD = 0xFFC000          # recordsheet fill: dry
RED = 0xFF0000           # recordsheet text: check
PLAIN_FILL = (-1, 0xFFFFFF)
PLAIN_TEXT = (-1, 0x000000)


def col_letters(i):
    s, n = '', i + 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def letters_to_col(s):
    n = 0
    for ch in s:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def connect(port):
    import uno
    profile = 'file:///tmp/nrg_master_lo_profile'
    proc = subprocess.Popen(
        ['soffice', '--headless', '--norestore', '--nologo', '--invisible', '--nofirststartwizard',
         '-env:UserInstallation=' + profile,
         f'--accept=socket,host=127.0.0.1,port={port};urp;StarOffice.ServiceManager'],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    local = uno.getComponentContext()
    resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
    for _ in range(80):
        try:
            ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext")
            return proc, ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx), ctx
        except Exception:
            time.sleep(0.5)
    proc.terminate()
    raise RuntimeError("could not connect to LibreOffice (is another soffice holding the port? try --port)")


def pv(name, value):
    from com.sun.star.beans import PropertyValue
    p = PropertyValue(); p.Name = name; p.Value = value
    return p


def cell_date(cell):
    """ISO date of a header cell, whether it holds a date value or a date string; else None."""
    s = cell.getString().strip()
    if DATE_RE.match(s):
        return s[:10]
    # a date value (typed or a formula result), whatever the display locale makes of it
    if s and cell.getError() == 0 and cell.getValue() > 30000 and not s.isalpha():
        try:
            float(s.replace(',', ''))
            is_plain_number = True
        except ValueError:
            is_plain_number = False
        if not is_plain_number or cell.getValue() == int(cell.getValue()):
            return (dt.date(1899, 12, 30) + dt.timedelta(days=int(cell.getValue()))).isoformat()
    for fmt in ('%d/%m/%Y', '%d/%m/%y', '%d.%m.%Y', '%d-%m-%Y'):
        try:
            return dt.datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def used_extent(sheet):
    cur = sheet.createCursor(); cur.gotoEndOfUsedArea(False)
    a = cur.getRangeAddress()
    return a.EndRow, a.EndColumn


def find_header(sheet, row, text, upto):
    for c in range(upto + 1):
        if sheet.getCellByPosition(c, row).getString().strip().lower() == text:
            return c
    return None


def last_date_col(sheet, row, start, upto):
    last = None
    for c in range(start, upto + 1):
        if cell_date(sheet.getCellByPosition(c, row)):
            last = c
    return last


def is_error(cell):
    return cell.getError() != 0


def restore_view_settings(path, settings_xml):
    """A headless store() writes settings.xml without the per-sheet view (freeze panes, zoom, active
    sheet), so Martin's frozen headers vanished (2026-12-05). Put the original settings.xml back.
    Safe: the script only inserts columns to the right of every freeze position."""
    tmp = path + '.tmp'
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, 'w') as zo:
        zo.writestr(zipfile.ZipInfo('mimetype'), zin.read('mimetype'), compress_type=zipfile.ZIP_STORED)
        for n in zin.namelist():
            if n != 'mimetype':
                zo.writestr(n, settings_xml if n == 'settings.xml' else zin.read(n),
                            compress_type=zipfile.ZIP_DEFLATED)
    os.replace(tmp, path)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('master')
    ap.add_argument('--date', help='round date YYYY-MM-DD (default: the recordsheet\'s newest date)')
    ap.add_argument('--recordsheet', default='~/Downloads/recordsheet.ods',
                    help='the round: labels in Sheet1 A2:A130, readings in B, date in B1; default %(default)s')
    ap.add_argument('--write', action='store_true', help='back up, then save the master in place')
    ap.add_argument('--port', type=int, default=2003)
    a = ap.parse_args()

    path = os.path.abspath(os.path.expanduser(a.master))
    if not os.path.exists(path):
        sys.exit(f"no such file: {path}")
    lock = os.path.join(os.path.dirname(path), f".~lock.{os.path.basename(path)}#")
    if os.path.exists(lock):
        sys.exit(f"the master is open in LibreOffice ({lock}); close it first")

    import uno  # noqa: F401  (fails here, clearly, under a Python without LibreOffice)
    proc, desktop, rctx = connect(a.port)
    # UpdateDocMode 0 = NO_UPDATE: keep the link caches as saved; the recordsheet is read directly below.
    doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(path), "_blank", 0,
                                       (pv("Hidden", True), pv("UpdateDocMode", 0)))
    try:
        doc.calculateAll()
        sheets = doc.Sheets
        report, changed = [], False

        # ── the recordsheet, read directly. LibreOffice will not refresh the master's link to it when run
        #    headless, so the import column's VLOOKUP is evaluated here instead: same key, same table. ──
        rs_path = os.path.abspath(os.path.expanduser(a.recordsheet))
        if not os.path.exists(rs_path):
            sys.exit(f"no recordsheet at {rs_path} (pass --recordsheet)")
        rs = desktop.loadComponentFromURL(uno.systemPathToFileUrl(rs_path), "_blank", 0,
                                          (pv("Hidden", True), pv("ReadOnly", True)))
        try:
            rsh = rs.Sheets.getByName('Sheet1') if rs.Sheets.hasByName('Sheet1') else rs.Sheets.getByIndex(0)
            rs_date = a.date or cell_date(rsh.getCellByPosition(1, 0))
            table, colours = {}, {}
            for r in range(1, 130):                       # $A$2:$B$130, as the master's VLOOKUP reads it
                k = rsh.getCellByPosition(0, r).getString().strip().lower()
                if k and k not in table:
                    c = rsh.getCellByPosition(1, r)
                    table[k] = None if c.getType().value == 'EMPTY' else (
                        c.getValue() if c.getType().value == 'VALUE' else c.getString().strip())
                    colours[k] = (c.CellBackColor, c.CharColor, c.getString().strip())
        finally:
            rs.close(False)

        m = sheets.getByName(MEAS)
        last_row, last_col = used_extent(m)
        imp = find_header(m, 1, 'import', last_col)
        mval = find_header(m, 1, 'm values', last_col)
        if imp is None or mval is None:
            sys.exit("measured: no 'import' / 'm values' header in row 2")
        ld = last_date_col(m, 1, MEAS_FIRST_DATE_COL, imp - 1)
        ld_date = cell_date(m.getCellByPosition(ld, 1))
        print(f"measured: last date column {col_letters(ld)} = {ld_date}; import {col_letters(imp)}, "
              f"m values {col_letters(mval)}; recordsheet {rs_path}: newest {rs_date or '?'}, {len(table)} labels")
        if not rs_date:
            sys.exit("could not read the recordsheet's newest date (Sheet1 B1); pass --date YYYY-MM-DD")
        scratch = m.getCellByPosition(last_col + 20, 0)

        def reading(r):
            """(value, note) for row r: the recordsheet value through the row's own import key and its
            own m-values formula (/100 for a dipwell, 0.52 - g/10 for the lake gauge)."""
            f_imp = m.getCellByPosition(imp, r).getFormula()
            k = re.search(r'VLOOKUP\(\s*(?:"([^"]*)"|\$?([A-Z]{1,3})\$?(\d+))', f_imp)
            if not k:
                return None, None, None
            key = k.group(1) if k.group(1) is not None else \
                m.getCellByPosition(letters_to_col(k.group(2)), int(k.group(3)) - 1).getString()
            key = key.strip().lower()
            if key not in table:
                return None, f"its import key '{key}' ({col_letters(imp)}{r+1}) is not a label in the recordsheet", None
            v = table[key]
            if v is None or v == '':
                return None, None, key
            if isinstance(v, str):
                return v, f"the recordsheet has text '{v}'", key
            f_m = m.getCellByPosition(mval, r).getFormula()
            ref = re.compile(r'\$?' + col_letters(imp) + r'\$?' + str(r + 1) + r'(?!\d)')
            if not f_m.startswith('=') or not ref.search(f_m):
                return None, f"its m-values cell ({col_letters(mval)}{r+1}) is not a formula on the import", key
            scratch.setFormula(ref.sub(f"({v!r})", f_m))
            out = None if scratch.getError() else round(scratch.getValue(), 4)
            scratch.setString('')
            return out, None, key

        def dry_note(cell):
            """A dry well is recorded as an empty cell carrying a comment 'Dry …' (or, older, the text itself)."""
            if cell is None:
                return None
            t = cell.getString().strip()
            if t.lower().startswith('dry'):
                return t
            try:
                n = cell.getAnnotation().getString().strip()
            except Exception:
                n = ''
            return n if n.lower().startswith('dry') else None

        def put(col, r, name, prev):
            v, note, key = reading(r)
            cell = m.getCellByPosition(col, r)
            fill, text, raw = colours.get(key, (-1, -1, '')) if key else (-1, -1, '')
            if fill == GOLD:
                cell.clearContents(1 | 2 | 4 | 16)
                m.getAnnotations().insertNew(cell.getCellAddress(), f"Dry at {raw}")
                report.append(f"  d {name} (row {r+1}): gold on the recordsheet ({raw}) - left empty, comment 'Dry at {raw}'")
                return 1
            if note:
                report.append(f"  ! {name} (row {r+1}): {note} - left blank")
            if text == RED:
                report.append(f"  ? {name} (row {r+1}): red on the recordsheet ({raw}) - written as {v}; check it")
            elif fill not in PLAIN_FILL or text not in PLAIN_TEXT:
                report.append(f"  ? {name} (row {r+1}): unrecognised colour on the recordsheet (fill "
                              f"{'none' if fill in PLAIN_FILL else '#%06X' % fill}, text "
                              f"{'plain' if text in PLAIN_TEXT else '#%06X' % text}) - written as {v}")
            dry = dry_note(prev)
            if dry:
                report.append(f"  ? {name} (row {r+1}): dry last round ('{dry}') but not gold now - "
                              + (f"written as {v}" if v is not None else "nothing to write, left blank"))
            if isinstance(v, float):
                cell.setValue(v); return 1
            if isinstance(v, str):
                cell.setString(v); return 1
            return 0

        names = {r: m.getCellByPosition(MEAS_NAME_COL, r).getString().strip() for r in range(2, last_row + 1)}
        if rs_date <= ld_date:
            print(f"measured: {rs_date} is already there (last column {ld_date}); repairing only error/blank cells")
            fixed = 0
            for r, name in names.items():
                c = m.getCellByPosition(ld, r)
                if not name or dry_note(c):
                    continue
                if is_error(c) or c.getType().value == 'EMPTY':
                    before = c.getString()
                    if put(ld, r, name, None):
                        fixed += 1
                        report.append(f"  + {name} (row {r+1}): {col_letters(ld)}{r+1} was '{before}', now "
                                      f"{c.getString() or repr(dry_note(c) or '')}")
                else:
                    _, _, key = reading(r)
                    if key and colours.get(key, (-1,))[0] == GOLD:
                        report.append(f"  ? {name} (row {r+1}): gold (dry) on the recordsheet, but "
                                      f"{col_letters(ld)}{r+1} holds {c.getString()} - not changed; blank it if dry")
            print(f"measured: {fixed} cells repaired in {col_letters(ld)}")
            changed = fixed > 0
        else:
            new = ld + 1
            m.getColumns().insertByIndex(new, 1)          # import / m values shift right; their refs follow
            imp, mval = imp + 1, mval + 1
            scratch = m.getCellByPosition(last_col + 21, 0)
            src = m.getCellRangeByPosition(ld, 0, ld, last_row).getRangeAddress()
            m.copyRange(m.getCellByPosition(new, 0).getCellAddress(), src)   # formats
            m.getCellRangeByPosition(new, 2, new, last_row).clearContents(1 | 2 | 4 | 16)
            y, mo, d = map(int, rs_date.split('-'))
            hdr = m.getCellByPosition(new, 1)
            hdr.setFormula(f"=DATE({y};{mo};{d})"); hdr.setValue(hdr.getValue())   # a date value, not a formula
            n_written = sum(put(new, r, name, m.getCellByPosition(ld, r)) for r, name in names.items() if name)
            n_prev = sum(1 for r, nm in names.items() if nm and (m.getCellByPosition(ld, r).getType().value == 'VALUE'
                                                                  or dry_note(m.getCellByPosition(ld, r))))
            print(f"measured: added {col_letters(new)} = {rs_date}, {n_written} cells (last round had {n_prev})")
            if n_written < 0.6 * n_prev:
                sys.exit(f"REFUSED: only {n_written} cells against {n_prev} last round - is {rs_path} this "
                         f"round's sheet? Nothing saved.")
            ld, changed = new, True

        # ── derived sheets ──
        meas_last = ld
        for name in DERIVED:
            if not sheets.hasByName(name):
                report.append(f"  - {name}: no such sheet"); continue
            s = sheets.getByName(name)
            srow, scol = used_extent(s)
            # template: the right-most column whose cells reference $measured.<COL><row>
            tmpl, offset, hdr_row = None, None, None
            for c in range(scol, 1, -1):
                for r in range(0, min(srow, 12) + 1):
                    f = s.getCellByPosition(c, r).getFormula()
                    mm = re.search(r'\$measured\.\$?([A-Z]{1,3})\$?(\d+)', f)
                    if mm and int(mm.group(2)) > 2:
                        tmpl, offset = c, letters_to_col(mm.group(1)) - c
                        break
                if tmpl is not None:
                    break
            if tmpl is None:
                report.append(f"  - {name}: no formula column found; left alone"); continue
            hdr_row = 0 if name == 'Relative leve' else 1
            want_last = meas_last - offset
            if want_last <= tmpl:
                print(f"{name}: up to date (last formula column {col_letters(tmpl)} -> measured {col_letters(tmpl+offset)})")
                continue
            src = s.getCellRangeByPosition(tmpl, 0, tmpl, srow).getRangeAddress()
            for nc in range(tmpl + 1, want_last + 1):
                s.copyRange(s.getCellByPosition(nc, 0).getCellAddress(), src)
                s.getCellByPosition(nc, hdr_row).setFormula(f"=$measured.{col_letters(nc + offset)}2")
            dates = [cell_date(m.getCellByPosition(c + offset, 1)) for c in range(tmpl + 1, want_last + 1)]
            print(f"{name}: extended {col_letters(tmpl+1)}..{col_letters(want_last)} "
                  f"(measured {col_letters(tmpl+1+offset)}..{col_letters(want_last+offset)}: {', '.join(map(str, dates))})")
            changed = True

        doc.calculateAll()
        # ── what the new columns say for three check wells ──
        for name in ('Absolute Level',):
            s = sheets.getByName(name); srow, _ = used_extent(s)
            c = last_date_col(s, 1, 2, used_extent(s)[1])
            vals = {}
            for r in range(2, srow + 1):
                w = s.getCellByPosition(1, r).getString().strip()
                if w in ('PE', 'PW', 'L7', 'llyn Rhos Ddu'):
                    cell = s.getCellByPosition(c, r)
                    vals[w] = 'ERR' if is_error(cell) else round(cell.getValue(), 3)
            print(f"{name} {cell_date(s.getCellByPosition(c, 1))}: {vals}")
        if report:
            print("to check:"); print("\n".join(report))
        print("charts: series ranges are not extended by this script; check any chart you rely on.")

        if a.write and changed:
            stamp = dt.date.fromtimestamp(os.path.getmtime(path)).isoformat()
            base, ext = os.path.splitext(path)
            backup = f"{base}_{stamp}{ext}"
            if os.path.exists(backup):
                backup = f"{base}_{stamp}_{dt.datetime.now():%H%M}{ext}"
            shutil.copy2(path, backup)
            with zipfile.ZipFile(backup) as z:
                settings_xml = z.read('settings.xml') if 'settings.xml' in z.namelist() else None
            doc.store()
            doc.close(False); doc = None
            if settings_xml:
                restore_view_settings(path, settings_xml)
            print(f"backup: {backup}\nsaved:  {path} (view settings, e.g. freeze panes, kept)")
        elif a.write:
            print("nothing changed; not saved")
        else:
            print("dry run: nothing saved (add --write)")
    finally:
        if doc is not None:
            doc.close(False)
        try:
            desktop.terminate()
        except Exception:
            pass
        proc.wait(timeout=30)


if __name__ == '__main__':
    main()
