#!/usr/bin/env python3
"""round_reconcile — has this month's round been BOOKED, not just read?

THE RULE (spec working/updates/NRG_spec_monthly_intake_redesign_2026-11-06.md §4, T-161).
The 03 Nov 2026 round made 218 comparisons across three routes without one disagreement, and still
carried four bookkeeping faults nobody saw: D7's 2026-11-03 cell left empty with its `Dry 106` note on
the October column, the `KO` change check naming last month's columns, NW3's 2026-09-02 dry note copied
onto two later columns, and derived sheets a column behind. The readings were never the risk; the
bookkeeping was. So this tool checks that each round's bookkeeping COMPLETED, in five parts:

  1. AGREEMENT   logger CSV vs recordsheet vs the newest dated column of `measured`, per well, at
                 intake_monthly's TOLERANCE_M; every disagreement, and every well present in one source
                 and missing from another (a dry account in that source is not "missing").
  2. COMPLETION  every row with a numeric staging value (the `m values` column, KN on 03 Nov) has, in
                 the NEWEST dated column, a value or a coverage note (dry, flooded, not found,
                 inaccessible). The check that would have caught D7.
  3. DRY NOTES   every note on the newest column parsed through utils.comment_states, printed with ITS
                 OWN DATE (the annotation's dc:date). A note dated before its column, beyond
                 NOTE_DATE_GRACE_DAYS, was carried across by a column copy and is a fault.
  4. CHANGE      newest - previous per well, from the two newest dated columns FOUND AT RUN TIME
                 (never a named column, so it cannot lag as KO did), rounded to 0.01 m; changes beyond
                 intake_monthly's OUTLIER_M are LISTED for Martin (1.1.0), each beside the median change of
                 its NEIGHBOURS nearest wells: a jump the neighbours share is weather, one they do not is a
                 reading to confirm. Not a fault.
  5. VERDICT     one line: `ROUND YYYY-MM-DD: OK`, or the count of faults by part.

READ-ONLY. It opens the workbook and the recordsheet as zip/XML and through pandas; it writes no cell and
no workbook. The only file it can write is the --out report.

Usage:
    python3 tools/round_reconcile.py --workbook MASTER.ods [--recordsheet recordsheet.ods]
                                     [--logger well-levels-YYYY-MM-DD.csv] [--metadata data/well_metadata.csv]
                                     [--out scratch/round_YYYY-MM-DD.txt]
    python3 tools/round_reconcile.py --selftest     # builds the 03 Nov case in a temp dir and asserts on it

Exit status: 0 the round is OK, 1 faults were found, 2 the inputs could not be read.

Layout it assumes (spec §1, measured on the real workbook 2026-11-06; intake_monthly / comment_states agree):
`measured` row 2 (index 1) holds the dated column headers from column L; column K (index 10) holds the
well label each row's import VLOOKUP keys on; the staging block's converted value sits under the row-2
text label STAGING_LABEL wherever insertion has moved it. The parts it could not confirm without the
workbook are the named constants below, and are listed as open questions in the T-161 changelog draft.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "living"))

import intake_monthly as im                                     # noqa: E402  (readers, NORM, tolerances)
from utils import comment_states as cs                          # noqa: E402  (note vocabulary, dry depth)

__version__ = "1.1.0"  # Hollingham (2026) — 2026-12-08 (T-161; Martin's answers on the coordinator page, 12:57-13:01Z):
#   Q7 "list for me to look at - it depends on how much neighbouring wells have risen too": a change beyond OUTLIER_M
#   is LISTED, not a fault, beside the median change of its NEIGHBOURS (nearest wells by E/N in well_metadata.csv;
#   the network median when no positions are given). Q3 "Llyn Rhos Ddu": the lake's label in column K; NORM gives
#   "llynrhosddu", already the lake's canonical key, so no mapping is needed (the selftest now uses that label).
#   Q6 "these well exist so is it a capitalisation error": NORM is case-blind, so not here; a value with no staging
#   value is reported as a label the workbook's own import did not match. Q1, Q2, Q4, Q5 confirmed as set.
# 1.0.0  # Hollingham (2026) — 2026-12-08 (T-161): new; the read-only monthly round check (spec §4)

# ── layout (the open questions are these constants) ──────────────────────────────────────────────────
MEAS_SHEET = "measured"
DATE_ROW = cs._DATE_HEADER_ROW        # row 2 of `measured`: the dated headers (0-indexed 1)
WELL_COL = cs._WELL_ID_COL            # column K: the label the import VLOOKUP keys on (0-indexed 10)
FIRST_DATE_COL = 11                   # column L: the first dated column (spec §1; master_add_round agrees)
FIRST_DATA_ROW = 2                    # wells start on row 3
STAGING_LABEL = "m values"            # row-2 text over the converted staging value (KN on 03 Nov, spec note 2)
NOTE_DATE_GRACE_DAYS = 1              # a note may be typed up to a day BEFORE its column's date (clock/zone)
NEIGHBOURS = 5                        # 1.1.0: nearest wells (by E/N) a listed change is set beside
# Wells a source is known never to carry. Empty until Martin says otherwise: with nothing listed, every
# one-source well is reported, which is what the spec asks for.
EXPECTED_ABSENT = {"logger": set(), "recordsheet": set(), "measured": set()}

TOL = im.TOLERANCE_M
OUTLIER = im.OUTLIER_M

_NS = dict(office="urn:oasis:names:tc:opendocument:xmlns:office:1.0",
           table="urn:oasis:names:tc:opendocument:xmlns:table:1.0",
           text="urn:oasis:names:tc:opendocument:xmlns:text:1.0",
           dc="http://purl.org/dc/elements/1.1/")


def _q(p, n):
    return "{%s}%s" % (_NS[p], n)


def _status(msg):
    """Progress to stderr, so stdout stays the report alone."""
    print(f"  · {msg}", file=sys.stderr, flush=True)


def col_letters(i):
    s, n = "", i + 1
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


# ── readers ──────────────────────────────────────────────────────────────────────────────────────────
def read_annotations(ods_path, sheet=MEAS_SHEET):
    """{(row, col): (text, note_date)} for every cell annotation on `sheet`, 0-indexed as pandas' grid.
    note_date is the annotation's own dc:date (a date), or None when the note carries none. Read as XML
    from the zip, never through a writer."""
    with zipfile.ZipFile(ods_path) as z:
        root = ET.fromstring(z.read("content.xml"))
    tbl = next((t for t in root.iter(_q("table", "table")) if t.get(_q("table", "name")) == sheet), None)
    if tbl is None:
        raise ValueError(f"no sheet {sheet!r} in {ods_path}")
    out, r = {}, 0
    cell_tags = (_q("table", "table-cell"), _q("table", "covered-table-cell"))
    for row in tbl.iter(_q("table", "table-row")):
        nr = int(row.get(_q("table", "number-rows-repeated"), "1"))
        c = 0
        for cell in row:
            if cell.tag not in cell_tags:
                continue
            nc = int(cell.get(_q("table", "number-columns-repeated"), "1"))
            ann = cell.find(_q("office", "annotation"))
            if ann is not None:
                txt = " ".join("".join(p.itertext()).strip() for p in ann.iter(_q("text", "p"))).strip()
                d = ann.find(_q("dc", "date"))
                nd = None
                if d is not None and (d.text or "").strip():
                    try:
                        nd = dt.date.fromisoformat(d.text.strip()[:10])
                    except ValueError:
                        nd = None
                if txt:
                    for k in range(nc):
                        out[(r, c + k)] = (txt, nd)
            c += nc
        r += nr
    return out


def _as_date(v):
    if isinstance(v, (pd.Timestamp, dt.datetime)):
        return pd.Timestamp(v).date()
    if isinstance(v, dt.date):
        return v
    return None


def read_measured(ods_path, alias):
    """The `measured` sheet as this tool needs it: the dated columns (by DATE, found now), the staging
    column, and per well the newest / previous / staging values and the row it sits on."""
    grid = pd.read_excel(ods_path, sheet_name=MEAS_SHEET, engine="odf", header=None)
    dated, staging = [], None
    for c in range(FIRST_DATE_COL, grid.shape[1]):
        v = grid.iat[DATE_ROW, c]
        d = _as_date(v)
        if d is not None:
            dated.append((d, c))
        elif isinstance(v, str) and v.strip().lower() == STAGING_LABEL and staging is None:
            staging = c
    if len(dated) < 2:
        raise ValueError(f"{MEAS_SHEET}: fewer than two dated columns in row {DATE_ROW + 1}")
    by_date = sorted(dated)
    (prev_d, prev_c), (new_d, new_c) = by_date[-2], by_date[-1]
    rightmost = max(dated, key=lambda x: x[1])
    wells, dupes = {}, []
    for ri in range(FIRST_DATA_ROW, grid.shape[0]):
        raw = grid.iat[ri, WELL_COL]
        k = im.NORM(raw)
        if not k or k == "nan":
            continue
        k = alias.get(k, k)
        if k in wells:
            dupes.append((str(raw).strip(), ri))
            continue
        wells[k] = dict(row=ri, raw=str(raw).strip(),
                        new=im._num(grid.iat[ri, new_c]), prev=im._num(grid.iat[ri, prev_c]),
                        staged=im._num(grid.iat[ri, staging]) if staging is not None else None)
    return dict(wells=wells, dupes=dupes, new=(new_d, new_c), prev=(prev_d, prev_c),
                staging=staging, rightmost=rightmost, n_dated=len(dated))


def _gauge_target(known):
    """The lake's canonical key, as intake_monthly.apply_gauges chooses it."""
    out = {}
    for lab, targets in im.GAUGE_LABELS.items():
        out[lab] = next((t for t in targets if t in known), targets[0])
    return out


# ── the check ────────────────────────────────────────────────────────────────────────────────────────
def reconcile(workbook, recordsheet=None, logger=None, metadata=None):
    """Run the five parts; return (lines, faults, round_date). Reads only."""
    alias, pos = {}, {}
    if metadata:
        alias, _geom = im.load_metadata(metadata)
        _md = pd.read_csv(metadata)                               # 1.1.0: E/N for the neighbours of a listed change
        if {"Name", "E", "N"} <= set(_md.columns):
            for _, r in _md.iterrows():
                e, n = im._num(r["E"]), im._num(r["N"])
                if e is not None and n is not None and im.NORM(r["Name"]) not in ("", "nan"):
                    pos[im.NORM(r["Name"])] = (e, n)
    _status(f"reading {MEAS_SHEET} from {os.path.basename(workbook)}")
    M = read_measured(workbook, alias)
    known = set(M["wells"]) | set(alias.values())
    lake = _gauge_target(known)
    if any(k in M["wells"] for k in lake):                   # measured's lake row keyed "ll" -> canonical
        for lab, to in lake.items():
            if lab in M["wells"]:
                M["wells"].setdefault(to, M["wells"].pop(lab))
    _status("reading cell notes")
    notes = read_annotations(workbook)
    round_d, new_c = M["new"]
    prev_d, prev_c = M["prev"]
    month = im.bucket_month(pd.Timestamp(round_d))

    L, faults = [], []

    def fault(part, msg):
        faults.append((part, msg))
        L.append(f"  FAULT  {msg}")

    def row_note(w, col):
        info = M["wells"].get(w)
        if info is None:
            return None
        n = notes.get((info["row"], col))
        if n is None:
            return None
        text = cs._strip_author(n[0])
        state = cs.classify_comment(text)
        return dict(text=text, date=n[1], state=state,
                    depth=cs.parse_dry_depth(text) if state == "dry" else None)

    L.append(f"round_reconcile {__version__}   workbook {os.path.basename(workbook)}")
    L.append(f"newest dated column {col_letters(new_c)} = {round_d}   previous {col_letters(prev_c)} = {prev_d}"
             f"   ({M['n_dated']} dated columns; field-rule month {month})")
    if M["rightmost"][1] != new_c:
        L.append(f"  note: the rightmost dated column is {col_letters(M['rightmost'][1])} = {M['rightmost'][0]},"
                 f" not the newest date; the newest by DATE is used")
    L.append(f"staging column ({STAGING_LABEL!r}): "
             + (col_letters(M["staging"]) if M["staging"] is not None else "NOT FOUND"))
    if M["dupes"]:
        L.append("  note: duplicate well labels in column K (first row used): "
                 + ", ".join(f"{r} (row {i + 1})" for r, i in M["dupes"]))

    # ── 1. three-way agreement ──
    L.append("")
    L.append(f"1. AGREEMENT  logger vs recordsheet vs measured {round_d}, tolerance {TOL} m")
    src = {}
    dry = {"measured": set(), "recordsheet": set(), "logger": set()}
    meas_vals = {w: v["new"] for w, v in M["wells"].items() if v["new"] is not None}
    src["measured"] = meas_vals
    for w in M["wells"]:
        n = row_note(w, new_c)
        if n and n["state"] in cs.COMMENT_STATES and w not in meas_vals:   # dry, flooded, not found ...
            dry["measured"].add(w)

    def resolve(d):
        return {alias.get(k, k): v for k, v in d.items()}

    if logger:
        _status(f"reading logger {os.path.basename(logger)}")
        lg, lg_date = im.read_logger(logger)
        lg = im.apply_gauges(resolve(lg), known)
        src["logger"] = {w: r["depth"] for w, r in lg.items()}
        if lg_date is not None and im.bucket_month(lg_date) != month:
            fault("agreement", f"logger file is dated {pd.Timestamp(lg_date).date()} (month "
                  f"{im.bucket_month(lg_date)}), the newest column {round_d} (month {month})")
        else:
            L.append(f"  logger      {len(lg)} wells, dated {pd.Timestamp(lg_date).date() if lg_date is not None else 'n/a'}")
    else:
        L.append("  logger      not given: its legs are skipped")
    if recordsheet:
        _status(f"reading recordsheet {os.path.basename(recordsheet)}")
        rs, rs_date = im.read_recordsheet(recordsheet, month)
        marks = getattr(im.read_recordsheet, "marks", {}) or {}
        if rs_date is None and not marks.get("dry"):
            fault("agreement", f"recordsheet has no column for month {month}")
        rs = im.apply_gauges(resolve(rs), known)
        src["recordsheet"] = {w: r["depth"] for w, r in rs.items()}
        for raw, _cm in marks.get("dry", []):
            k = alias.get(im.NORM(raw), im.NORM(raw))
            dry["recordsheet"].add(lake.get(k, k))
        L.append(f"  recordsheet {len(rs)} wells + {len(dry['recordsheet'])} gold (dry), "
                 f"column dated {pd.Timestamp(rs_date).date() if rs_date is not None else 'n/a'}")
    else:
        L.append("  recordsheet not given: its legs are skipped")
    L.append(f"  measured    {len(meas_vals)} values + {len(dry['measured'])} dry notes in {col_letters(new_c)}")

    names = [s for s in ("logger", "recordsheet", "measured") if s in src]
    n_cmp, disagree = 0, []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for w in sorted(set(src[a]) & set(src[b])):
                n_cmp += 1
                d = round(src[a][w] - src[b][w], 4)
                if abs(d) > TOL:
                    disagree.append((w, a, src[a][w], b, src[b][w], d))
    L.append(f"  {n_cmp} comparisons, {len(disagree)} disagreement(s)")
    for w, a, va, b, vb, d in disagree:
        fault("agreement", f"{w}: {a} {va:.3f} vs {b} {vb:.3f} (diff {d:+.3f} m)")
    universe = set().union(*(set(src[s]) for s in names), *(dry[s] for s in names))
    deferred = []
    for w in sorted(universe):
        have = [s for s in names if w in src[s]]
        if not have:
            continue                                    # dry everywhere it appears: nothing to compare
        for s in names:
            if w in src[s] or w in dry[s] or w in EXPECTED_ABSENT.get(s, ()):
                continue
            if s == "measured" and w in M["wells"] and M["wells"][w]["staged"] is not None:
                deferred.append(w)                      # an empty newest cell with a staging value: part 2's
                continue
            fault("agreement", f"{w}: in {', '.join(have)}, missing from {s}")
    for w in sorted(universe):
        dry_in = [s for s in names if w in dry[s]]
        val_in = [s for s in names if w in src[s]]
        if dry_in and val_in:
            L.append(f"  info   {w}: dry in {', '.join(dry_in)}; a number in "
                     + ", ".join(f"{s} {src[s][w]:.3f}" for s in val_in))
    if deferred:
        L.append(f"  (empty in measured but staged, reported under COMPLETION: {', '.join(deferred)})")

    # ── 2. completion ──
    L.append("")
    L.append(f"2. COMPLETION  every staged row has a value or a note in {col_letters(new_c)} ({round_d})")
    if M["staging"] is None:
        fault("completion", f"no {STAGING_LABEL!r} label in row {DATE_ROW + 1} of {MEAS_SHEET}: "
              "the staging column cannot be found, so completion cannot be checked")
    else:
        staged = {w: v for w, v in M["wells"].items() if v["staged"] is not None}
        n_val = n_note = 0
        for w, v in sorted(staged.items()):
            n = row_note(w, new_c)
            if v["new"] is not None:
                n_val += 1
                if abs(v["new"] - v["staged"]) > TOL:
                    fault("completion", f"{w}: {col_letters(new_c)} holds {v['new']:.3f} but the staging "
                          f"value is {v['staged']:.3f}")
                continue
            if n and n["state"] in cs.COMMENT_STATES:
                n_note += 1
                continue
            # where IS the account? the nearest note to the left, with its own date
            hint = ""
            earlier = [(c_, notes[(v["row"], c_)]) for (r_, c_) in notes
                       if r_ == v["row"] and c_ < new_c and c_ >= FIRST_DATE_COL]
            if earlier:
                c_, (t_, nd_) = max(earlier, key=lambda x: x[0])
                hint = f"; the nearest note is on {col_letters(c_)}: {cs._strip_author(t_)!r} dated {nd_ or 'undated'}"
            fault("completion", f"{w}: staged {v['staged']:.3f} but {col_letters(new_c)} ({round_d}) is EMPTY "
                  f"and carries no note{hint}")
        L.append(f"  {len(staged)} staged rows: {n_val} values, {n_note} notes")
        unstaged = sorted(w for w, v in M["wells"].items() if v["staged"] is None and v["new"] is not None)
        if unstaged:
            L.append(f"  info   a value in {col_letters(new_c)} with no staging value: {', '.join(unstaged)}"
                     " (this tool matches names case-blind, so the workbook's own import did not find these"
                     " labels: compare column K with the import sheet's spelling and spacing)")

    # ── 3. dry notes, each with its own date ──
    L.append("")
    L.append(f"3. NOTES  on {col_letters(new_c)} ({round_d}), each with its own date "
             f"(carried if dated more than {NOTE_DATE_GRACE_DAYS} day(s) before the column)")
    rows_by = {v["row"]: w for w, v in M["wells"].items()}
    on_col = sorted(((rows_by[r], t, nd) for (r, c), (t, nd) in notes.items()
                     if c == new_c and r in rows_by), key=lambda x: x[0])
    if not on_col:
        L.append("  none")
    for w, t, nd in on_col:
        text = cs._strip_author(t)
        state = cs.classify_comment(text)
        depth = cs.parse_dry_depth(text) if state == "dry" else None
        prev_n = notes.get((M["wells"][w]["row"], prev_c))
        same_prev = prev_n is not None and cs._strip_author(prev_n[0]) == text
        desc = (f"{w:10} {state or 'other':12} "
                + (f"{depth:.2f} m  " if depth is not None else "")
                + f"note dated {nd or 'UNDATED'}  {text!r}"
                + (f"  (same text on {col_letters(prev_c)}, dated {prev_n[1] or 'undated'})" if same_prev else ""))
        if nd is not None and nd < round_d - dt.timedelta(days=NOTE_DATE_GRACE_DAYS):
            fault("notes", f"CARRIED  {desc}")
        else:
            L.append(f"  ok     {desc}")

    # ── 4. month-on-month change ──
    L.append("")
    L.append(f"4. CHANGE  {col_letters(new_c)} - {col_letters(prev_c)} ({round_d} - {prev_d}), "
             f"rounded to 0.01 m; beyond {OUTLIER} m LISTED beside its neighbours (not a fault)")
    ch = {w: round(v["new"] - v["prev"], 2) for w, v in M["wells"].items()
          if v["new"] is not None and v["prev"] is not None}
    L.append(f"  {len(ch)} wells with both readings")
    listed = []
    for w in sorted(ch):
        if abs(ch[w]) > OUTLIER:
            v = M["wells"][w]
            others = [o for o in ch if o != w]
            if w in pos and sum(o in pos for o in others) >= 1:
                ex, ny = pos[w]
                near = sorted((o for o in others if o in pos),
                              key=lambda o: (pos[o][0] - ex) ** 2 + (pos[o][1] - ny) ** 2)[:NEIGHBOURS]
                basis = f"{len(near)} nearest: {', '.join(near)}"
            else:
                near, basis = others, f"network median, {len(others)} wells (no positions)"
            med = float(pd.Series([ch[o] for o in near]).median()) if near else None
            ctx = (f"; neighbours' median {med:+.2f} m ({basis}), so {ch[w] - med:+.2f} m beyond them"
                   if med is not None else "; no neighbour has both readings")
            listed.append(w)
            L.append(f"  LIST   {w}: {v['prev']:.2f} -> {v['new']:.2f} (change {ch[w]:+.2f} m){ctx}")
    if ch:
        body = "  ".join(f"{w} {ch[w]:+.2f}" for w in sorted(ch))
        L.append(f"  {body}")

    # ── 5. verdict ──
    L.append("")
    if not faults:
        verdict = f"ROUND {round_d}: OK"
    else:
        by = {}
        for p, _ in faults:
            by[p] = by.get(p, 0) + 1
        parts = ", ".join(f"{p} {by.get(p, 0)}" for p in ("agreement", "completion", "notes"))
        verdict = f"ROUND {round_d}: {len(faults)} fault{'s' if len(faults) != 1 else ''} ({parts})"
    if listed:
        L.append(f"  ({len(listed)} change(s) beyond {OUTLIER} m listed for you under 4: {', '.join(listed)})")
    L.append(verdict)
    return L, faults, round_d


# ── selftest: the 03 Nov 2026 case, synthetic ─────────────────────────────────────────────────────────
_CONTENT_HEAD = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<office:document-content xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
    'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
    'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" '
    'xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0" '
    'xmlns:fo="urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0" '
    'xmlns:dc="http://purl.org/dc/elements/1.1/" office:version="1.2">'
    '<office:automatic-styles><style:style style:name="gold" style:family="table-cell">'
    '<style:table-cell-properties fo:background-color="#ffc000"/></style:style></office:automatic-styles>'
    '<office:body><office:spreadsheet>')
_CONTENT_TAIL = '</office:spreadsheet></office:body></office:document-content>'


def _xml_escape(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def _cell(v=None, note=None, style=None):
    """One ODS cell: a float, a date (dt.date), a string, or empty; optionally an annotation
    (text, dc:date) and a cell style."""
    a = f' table:style-name="{style}"' if style else ""
    ann = ""
    if note is not None:
        ann = (f'<office:annotation><dc:date>{note[1]}T09:00:00</dc:date>'
               f'<text:p>{_xml_escape(note[0])}</text:p></office:annotation>')
    if v is None:
        return f"<table:table-cell{a}>{ann}</table:table-cell>"
    if isinstance(v, dt.date):
        return (f'<table:table-cell{a} office:value-type="date" office:date-value="{v.isoformat()}">'
                f"{ann}<text:p>{v.isoformat()}</text:p></table:table-cell>")
    if isinstance(v, (int, float)):
        return (f'<table:table-cell{a} office:value-type="float" office:value="{v}">'
                f"{ann}<text:p>{v}</text:p></table:table-cell>")
    return (f'<table:table-cell{a} office:value-type="string">{ann}<text:p>{_xml_escape(v)}</text:p>'
            "</table:table-cell>")


def _write_ods(path, sheets):
    """sheets: {name: [[cell_xml, ...], ...]}. A minimal ODS written by hand for the selftest only."""
    body = "".join(f'<table:table table:name="{n}">'
                   + "".join("<table:table-row>" + "".join(r) + "</table:table-row>" for r in rows)
                   + "</table:table>" for n, rows in sheets.items())
    manifest = ('<?xml version="1.0" encoding="UTF-8"?>'
                '<manifest:manifest xmlns:manifest="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0" '
                'manifest:version="1.2"><manifest:file-entry manifest:full-path="/" manifest:version="1.2" '
                'manifest:media-type="application/vnd.oasis.opendocument.spreadsheet"/>'
                '<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/>'
                '</manifest:manifest>')
    with zipfile.ZipFile(path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.spreadsheet",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/manifest.xml", manifest, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("content.xml", _CONTENT_HEAD + body + _CONTENT_TAIL, compress_type=zipfile.ZIP_DEFLATED)


def _build_case(d, variant="nov03"):
    """The 03 Nov 2026 round in miniature (spec §2, §3, note 3). Columns: A-J filler, K label, L..N the
    dated block (08-30, 10-04, 11-03), O blank, then the staging block import / m values / monthly change.
    The KO-style change is a literal of LAST month's change, as the real sheet held it."""
    d8, d10, d11 = dt.date(2026, 8, 30), dt.date(2026, 10, 4), dt.date(2026, 11, 3)
    # well: (08-30, 10-04, 11-03, staged m, notes {date_col: (text, note_date)})
    W = {
        "nw1": (2.50, 2.54, 2.39, 2.39, {}),
        "nw2": (2.03, 2.02, 1.89, 1.89, {}),
        "nw4": (0.93, 1.04, 0.93, 0.93, {}),
        "nw3": (None, None, None, 1.10, {d8: ("Dry at 1.10m", "2026-09-02"), d10: ("Dry at 1.10m", "2026-09-02"),
                                         d11: ("Dry at 1.10m", "2026-09-02")}),
        "nw6": (0.80, None, None, 0.85, {d11: ("Dry 85", "2026-11-03")}),
        "d7": (0.98, None, None, 1.06, {d10: ("Dry 106", "2026-10-04")}),
        "l7": (1.40, 1.45, 1.47, None, {}),
        "ll": (-0.41, -0.45, -0.45, -0.45, {}),
    }
    if variant == "clean":
        W["nw3"] = (None, None, None, 1.10, {d11: ("Dry at 1.10m", "2026-11-03")})
        W["d7"] = (0.98, None, None, 1.06, {d11: ("Dry 106", "2026-11-03")})
    if variant == "faulty":
        W["nw2"] = (2.03, 2.02, 2.70, 2.70, {})          # an outlier, +0.68
    filler = [_cell()] * 10
    head1 = filler + [_cell("well")] + [_cell()] * 3 + [_cell()] * 4
    head2 = filler + [_cell("label"), _cell(d8), _cell(d10), _cell(d11), _cell(),
                      _cell("import"), _cell(STAGING_LABEL), _cell("monthly change")]
    rows = [head1, head2]
    for w, (a, b, c, kn, nt) in W.items():
        vals = [a, b, c]
        cells = [_cell(v, note=nt.get(dd)) for v, dd in zip(vals, (d8, d10, d11))]
        ko = round(b - a, 2) if (a is not None and b is not None) else None     # names KI/KJ: lags a month
        label = "Llyn Rhos Ddu" if w == "ll" else w           # 1.1.0: the lake's real label (Martin, Q3)
        rows.append(filler + [_cell(label)] + cells + [_cell(), _cell(None if kn is None else kn * 100),
                                                   _cell(kn), _cell(ko)])
    wb = os.path.join(d, f"master_{variant}.ods")
    _write_ods(wb, {"measured": rows, "Absolute Level": [[_cell("stub")]]})

    # recordsheet: Sheet1, labels in A, the round in B with its date in B1 (cm; the lake a gauge reading)
    rs_rows = [[_cell("well"), _cell(d11)]]
    rec = {"nw1": 239, "nw2": 189, "nw4": 93, "nw3": 110, "nw6": 85, "d7": 106, "l7": 147, "ll": 9.7}
    if variant == "faulty":
        rec["nw2"] = 270
        del rec["nw4"]                                    # missing from the recordsheet
    for w, v in rec.items():
        style = "gold" if (w == "nw6") else None          # NW6 gold-filled: dry at 85 cm
        rs_rows.append([_cell(w), _cell(v, style=style)])
    rsp = os.path.join(d, f"recordsheet_{variant}.ods")
    _write_ods(rsp, {"Sheet1": rs_rows})

    # logger: the current export's columns (intake_monthly 1.3.0, 1.5.0); dry wells carry their dry depth
    lg = {"nw1": 2.39, "nw2": 1.89, "nw4": 0.93, "nw3": 1.10, "d7": 1.06, "l7": 1.47, "ll": 0.097}
    if variant == "faulty":
        lg["nw1"] = 2.41                                  # 0.02 m off: a disagreement
        lg["nw2"] = 2.70
    lines = ["wellid,date,depth_bpt_cm,depth_bpt_m,depth_bgl_m,wte_maod,gauge_reading"]
    for w, v in lg.items():
        gr = "9.7" if w == "ll" else ""
        lines.append(f"{w},2026-11-03,{v * 100:.1f},{v},,,{gr}")
    lgp = os.path.join(d, f"well-levels-2026-11-03_{variant}.csv")
    Path(lgp).write_text("\n".join(lines) + "\n")
    return wb, rsp, lgp


def selftest():
    ok = True

    def check(cond, msg):
        nonlocal ok
        print(f"  {'ok  ' if cond else 'FAIL'} {msg}")
        ok = ok and bool(cond)

    with tempfile.TemporaryDirectory() as d:
        # A. the 03 Nov regression: every reading agrees; the bookkeeping does not
        wb, rs, lg = _build_case(d, "nov03")
        before = {p: Path(p).read_bytes() for p in (wb, rs, lg)}
        L, faults, rd = reconcile(wb, rs, lg)
        text = "\n".join(L)
        print("--- case A: 03 Nov 2026 as it was booked ---")
        print(text)
        fa = [m for p, m in faults if p == "agreement"]
        fc = [m for p, m in faults if p == "completion"]
        fn = [m for p, m in faults if p == "notes"]
        check(rd == dt.date(2026, 11, 3), "the newest column is found by date at run time: 2026-11-03")
        check(not fa, "agreement: no disagreement and no unexplained absence (the 218-comparison result)")
        check(any(m.startswith("d7:") and "EMPTY" in m and "Dry 106" in m and "2026-10-04" in m for m in fc),
              "completion: D7's empty 2026-11-03 cell, with its note found on the October column")
        check(len(fc) == 1, "completion: D7 is the only incomplete row (NW3 and NW6 carry notes)")
        check(any("nw3" in m and "2026-09-02" in m for m in fn), "notes: NW3's note dated 2026-09-02 is CARRIED")
        check(not any("nw6" in m for m in fn), "notes: NW6's note dated 2026-11-03 is fresh")
        check("nw1 -0.15" in text and "nw4 -0.11" in text and "nw2 -0.13" in text,
              "change: KK-KJ (nw1 -0.15, nw2 -0.13, nw4 -0.11), not the lagging KJ-KI")
        check("ROUND 2026-11-03: 2 faults (agreement 0, completion 1, notes 1)" in text,
              "verdict line counts the two bookkeeping faults")
        check(all(Path(p).read_bytes() == b for p, b in before.items()), "read-only: no input file changed")

        # B. the same round with real disagreements
        wb, rs, lg = _build_case(d, "faulty")
        L, faults, rd = reconcile(wb, rs, lg)
        text = "\n".join(L)
        print("--- case B: a disagreement, a missing well, an outlier ---")
        print(text)
        fa = [m for p, m in faults if p == "agreement"]
        check(any(m.startswith("nw1:") and "logger 2.410" in m for m in fa), "agreement: nw1 logger 2.41 vs 2.39")
        check(any(m.startswith("nw4:") and "missing from recordsheet" in m for m in fa),
              "agreement: nw4 present elsewhere, missing from the recordsheet")
        check(not any(p == "change" for p, _ in faults), "change: an outlier is never a fault (Martin, Q7)")
        check(any(l.startswith("  LIST   nw2:") and "+0.68" in l and "neighbours' median" in l for l in L),
              "change: nw2 +0.68 LISTED beside its neighbours' median")

        # C. the round booked correctly
        wb, rs, lg = _build_case(d, "clean")
        L, faults, rd = reconcile(wb, rs, lg)
        print("--- case C: booked correctly ---")
        print("\n".join(L[-1:]))
        check(L[-1] == "ROUND 2026-11-03: OK" and not faults, "a correctly booked round reads OK")

    print("round_reconcile selftest: " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workbook", help="the master records workbook (.ods), read only")
    ap.add_argument("--recordsheet", help="recordsheet.ods (cm readings), read only")
    ap.add_argument("--logger", help="the logger export, well-levels-*.csv")
    default_md = REPO / "data" / "well_metadata.csv"
    ap.add_argument("--metadata", default=str(default_md) if default_md.exists() else None,
                    help="well_metadata.csv for alias resolution (default data/well_metadata.csv; 'none' to skip)")
    ap.add_argument("--out", help="also write the report to this file")
    ap.add_argument("--selftest", action="store_true", help="build the 03 Nov case synthetically and assert")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.workbook:
        ap.error("--workbook is required (or --selftest)")
    md = None if (a.metadata in (None, "none")) else a.metadata
    try:
        L, faults, _ = reconcile(a.workbook, a.recordsheet, a.logger, md)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as e:
        print(f"round_reconcile: cannot read the inputs: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    text = "\n".join(L) + "\n"
    sys.stdout.write(text)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(text)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main())
