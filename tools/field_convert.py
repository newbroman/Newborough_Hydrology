#!/usr/bin/env python3
"""
field_convert.py — turn a document's confirmed citations into number fields (D-219).

Each CONFIRMED row of tools/citation_index.csv names a number a document quotes and the committed
value it cites. This tool wraps that number, in the document's content.xml, in an ODF user field named
for the value (see field_sync.py), adds the declaration, and adds the field to
tools/number_fields.csv with the rendering that reproduces the quoted text exactly.

Conservative by construction — a number is converted only when ALL hold:
  - the citation is confirmed and its value is committed now (cite_check.collect_values);
  - some rendering of the committed value (scale 1, 100, 1000 or 0.001, optionally absolute) gives
    EXACTLY the quoted string, sign and separators included — so conversion never changes the text;
  - the quoted string occurs in the document as one text run (not split across spans), outside any
    table (generated tables belong to table_gen) and not already inside a field;
  - the index row's context picks out exactly one such occurrence.
Everything else is listed with its reason and left as it is.

--bindings FILE (1.1.0) takes the numbers from FILE instead of the citation index: one row per number
with quoted, before, after (plain text either side; after may be empty), source_csv, key, and
optionally the rendering (scale, abs, dp, plus, minus, thousands, below; dp may be negative, field_sync 1.1.0; below is
field_sync 1.8.0's threshold, rendering "< 0.001" under it)
and a field name. The emit-first pass (spec NRG_spec_emit_first_report9_2026-10-09) binds each number
to the key a script emits for it; the same guards apply, and a given rendering must reproduce the
quoted text exactly.

A binding row may instead carry `date` (1.5.0, J-31): a format such as %B %Y, for a source row whose Value is an
ISO date (field_sync 1.3.0). The rendering must reproduce the quoted text exactly, as for a number; the number
columns are left empty. A row with `all` = 1 binds every occurrence its whole context matches, for a sentence the
document carries twice; without it an ambiguous context is skipped, as before. A year range is two rows, "1989" (%Y) and "96" (%y), the en dash between them typed.

Usage:
    python3 tools/field_convert.py report8 --dry-run
    python3 tools/field_convert.py report8
    python3 tools/field_convert.py report9 --bindings scratch/emit/report9_demo_bind.csv --dry-run
"""
from __future__ import annotations

__version__ = "1.7.2"  # 2026-12-08 (T-16, 2026-12-08: the report chapters now live under docs/, so the docs/** sweep also finds them - each once). Was "1.7.1"  # Hollingham (2026) — 2026-12-08 (T-16 Step 0; Martin 2026-12-08: "1. Do Step 0 now (tooling only)"): the report_edits path(s) come from tools/doc_paths.py, no literal. Nothing moved: --content's mirror lookup.
# 1.7.0  # 2026-12-06 (J-51; Martin 2026-12-05 23:38: "Add the 'below' threshold to the field tooling"): a binding row may carry `below` (field_sync 1.8.0), read with the other rendering columns, compared on re-registration and tagged in the field name (_below0p001). Was "1.6.0"  # 2026-11-30 (Martin: "add the audit to field_convert, so a wrong key is refused at binding time"). Before a
#   conversion replaces the document, the candidate result is read by tools/field_meaning_audit.py and every field THIS
#   run creates is judged in its sentence (section scope, subject/quantity anchors, the paragraph's other fields, scale
#   and p-value form). A flagged field refuses the whole run - nothing written, nothing registered - and the refusal
#   names the sentence, the failed tests and, where one exists, a better key. The audit is 32 % precise at its
#   threshold (changelog 2026-11-30a), so a binding row may carry `meaning_ok` (a reason): that field is let through
#   and the reason is kept in its register note. --dry-run reports what would be refused. Was "1.5.2"  # 2026-11-29: a %y date field is named _date_yy, never _date_y: LibreOffice reads user-field names case-insensitively, so _date_y and _date_Y were one field (report8 printed "1989 to 96"). Was "1.5.1"  # Hollingham (2026) — 2026-11-23 (J-31). Never binds inside <svg:desc> or <svg:title>: an image's
#   alt text is plain text in ODF, and the 1.5.0 pass put eight fields there (Paper 1 v1_108, Paper 2 v52), which
#   paper_refs then read as duplicate captions. The `all=1` rows that reached them now find the caption alone. Nor
#   inside a <text:index-body> (a table of contents or figure list): LibreOffice rebuilds it from the headings.
# 1.5.0  # Hollingham (2026) — 2026-11-23 (J-31). A binding row may carry `date` (a format, field_sync 1.3.0):
#   the value is the source row's ISO date and the field renders it as a date. Fields are declared with
#   field_sync.rendered(), which serves both kinds. Number bindings are unchanged. A row whose 25-character context
#   matches more than one occurrence is retried on the whole context it gives before it is skipped; a row with all=1
#   binds every occurrence its whole context matches (a sentence a document carries twice, e.g. a figure caption).
# 1.4.0  # Hollingham (2026) — 2026-11-22 (D-337). --tables: a number in a HAND-BUILT table cell may be
#   bound; its identity is tested on the whole table row (the stored context comes from the mirror, where a row is one line),
#   and a table that table_gen owns is never touched. An already-registered field keeps its own note (it used to be
#   overwritten with "bound by …", losing the field's provenance three times on 2026-11-22).
# 1.3.0  # Hollingham (2026) — 2026-10-28 (after the D-281 rerun). --stale: a confirmed citation whose
#   committed value has moved is converted in the quoted text's own rendering (dp, sign, separators; the scale that
#   puts the new value within a factor of two of the old), logged old -> new for review; field_sync --write then
#   prints the new value. Without --stale nothing changes.
# 1.2.1  # Hollingham (2026) — 2026-10-17. The context test's conditional sat inside endswith(),
#   so a number at the start of a paragraph (empty text before it) raised TypeError; an empty side now fails the
#   match explicitly when the binding names context for it.
# 1.2.0  # Hollingham (2026) — 2026-10-10: --content FILE converts a content.xml taken out of
#   the document (written to FILE.new, applied on the publishing machine by a whole-content odt_edit swap), so a
#   chapter-sized binding file runs where there is no time limit; occurrences are cached per quoted string.
# 1.1.0  # Hollingham (2026) — 2026-10-09 (spec NRG_spec_emit_first_report9_2026-10-09): --bindings
#   FILE binds numbers to named keys from a file rather than the citation index; a negative dp is tagged _dpmN.
# 1.0.0  # Hollingham (2026) — 2026-10-01 (D-219). First issue.

import argparse
import csv
import html
import pathlib
import re
import shutil
import sys
import math
import tempfile
import zipfile

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))  # tools/: doc_paths spells report_edits once (T-16)
from doc_paths import MIRROR_ANY  # noqa: E402
sys.path.insert(0, str(REPO / "tools"))
import field_sync as fs  # noqa: E402

SCALES = (1, 100, 1000, 0.001)


def _norm(t: str) -> str:
    t = html.unescape(t).replace("\\", "").replace("*", "")
    t = t.replace("---", "—").replace("--", "–")
    return re.sub(r"\s+", " ", t).strip().lower()


def _spec_for(v: float, quoted: str):
    """A register row (without field/source/key) whose rendering of v is exactly `quoted`."""
    q = quoted.strip()
    m = re.fullmatch(r"([+−\-]?)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?", q)
    if not m:
        return None
    sign, whole, frac = m.groups()
    dp = len(frac or "")
    thousands = "," if "," in whole else ""
    minus = sign if sign in ("−", "-") else "−"
    for scale in SCALES:
        for absf in ("", "1"):
            row = {"scale": str(scale), "abs": absf, "dp": str(dp), "plus": "1" if sign == "+" else "",
                   "minus": minus, "thousands": thousands}
            if fs.render(v, row) == q:
                return row
    return None


def _stale_spec_for(v: float, quoted: str):
    """1.3.0: the rendering the quoted text was written in, applied to the value now committed: the quoted
    string's decimals, sign style and separators, at the scale (and abs) that puts the committed value nearest
    the quoted number. None when no scale lands within a factor of two of it (a wrong binding, not a moved
    value). The field then carries the old text until field_sync --write renders the new value."""
    q = quoted.strip()
    m = re.fullmatch(r"([+−\-]?)(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?", q)
    if not m:
        return None
    sign, whole, frac = m.groups()
    qv = float(whole.replace(",", "") + ("." + frac if frac else "")) * (-1 if sign in ("−", "-") else 1)
    best = None
    for scale in SCALES:
        for absf in ("", "1"):
            x = v * scale
            x = abs(x) if absf else x
            if qv == 0 and x == 0:
                d = 0.0
            elif qv == 0 or x == 0 or (x > 0) != (qv > 0):
                continue
            else:
                d = abs(math.log(abs(x) / abs(qv)))
            if d <= math.log(2) and (best is None or d < best[0]):
                best = (d, {"scale": str(scale), "abs": absf, "dp": str(len(frac or "")),
                            "plus": "1" if sign == "+" else "", "minus": sign if sign in ("−", "-") else "−",
                            "thousands": "," if "," in whole else ""})
    return best[1] if best else None


def field_name(key: str, spec: dict) -> str:
    base = re.sub(r"[^A-Za-z0-9]+", "_", key).strip("_")
    if (spec.get("date") or "").strip():         # 1.5.0: "%B %Y" -> _date_B_Y
        return base + "_date_" + "_".join("yy" if c == "y" else c for c in re.findall(r"%([A-Za-z])", spec["date"]))
    tag = ""
    if spec["scale"] != "1":
        tag += "_x" + spec["scale"].replace(".", "p")
    if spec["abs"]:
        tag += "_abs"
    tag += f"_dp{spec['dp']}".replace("-", "m")
    if spec["plus"]:
        tag += "_plus"
    if spec["minus"] == "-":
        tag += "_hy"
    if spec["thousands"]:
        tag += "_th"
    if (spec.get("below") or "").strip():         # 1.7.0 (J-51): field_sync 1.8.0's threshold, "< 0.001"
        tag += "_below" + spec["below"].strip().replace(".", "p")
    return base + tag


def doc_for(stem: str):
    import refresh_mirrors as rm
    for src, dst in rm.resolve():
        if pathlib.Path(dst).stem == stem or src.stem == stem:
            return src, pathlib.Path(dst)
    raise SystemExit(f"no document with mirror stem {stem!r}")


def _table_name_at(xml: str, a: int):
    """Name of the table enclosing position a, or None outside tables."""
    t0 = xml.rfind("<table:table ", 0, a)
    if t0 < 0 or t0 < xml.rfind("</table:table>", 0, a):
        return None
    m = re.match(r'<table:table [^>]*table:name="([^"]*)"', xml[t0:t0 + 400])
    return m.group(1) if m else ""


def _occurrences(xml: str, quoted_x: str, tables: bool = False, skip_tables=frozenset()):
    """Positions of quoted_x as a whole number in a text run, outside fields; outside tables unless `tables`
    (1.4.0), and never in a table named in `skip_tables` (the tables table_gen owns)."""
    out = []
    for m in re.finditer(re.escape(quoted_x), xml):
        a, b = m.start(), m.end()
        pre, post = xml[a - 1:a], xml[b:b + 1]
        if re.match(r"[\d.,]", pre) or re.match(r"\d", post) or (post == "." and re.match(r"\d", xml[b + 1:b + 2])):
            continue
        if pre in ("+", "-", "−") and not quoted_x[:1] in ("+", "-", "−"):
            continue
        last_lt, last_gt = xml.rfind("<", 0, a), xml.rfind(">", 0, a)
        if last_lt > last_gt:
            continue                                   # inside a tag
        _tn = _table_name_at(xml, a)
        if _tn is not None and (not tables or _tn in skip_tables):
            continue                                   # inside a table (or a generated one)
        if xml.rfind("<text:user-field-get", 0, a) > xml.rfind("</text:user-field-get>", 0, a):
            continue                                   # already a field
        if any(xml.rfind(f"<svg:{t}>", 0, a) > xml.rfind(f"</svg:{t}>", 0, a) for t in ("desc", "title")):
            continue                                   # 1.5.1: an image's alt text is plain text, never a field
        if xml.rfind("<text:index-body>", 0, a) > xml.rfind("</text:index-body>", 0, a):
            continue                                   # 1.5.1: a generated index; its heading carries the field
        out.append((a, b))
    return out


def _plain_around(xml: str, a: int, b: int, width: int = 60):
    if _table_name_at(xml, a) is not None:          # 1.4.0: a cell is identified by its whole row
        r0 = xml.rfind("<table:table-row", 0, a)
        r1 = xml.find("</table:table-row>", b)
        _cells = lambda t: re.sub(r"<[^>]+>", "", t.replace("</table:table-cell>", " "))
        return _norm(_cells(xml[r0:a]))[-width:], _norm(_cells(xml[b:r1]))[:width]
    p0 = xml.rfind("<text:p", 0, a)
    p0 = max(p0, xml.rfind("<text:h", 0, a))
    p1 = xml.find("</text:p>", b)
    before = re.sub(r"<[^>]+>", "", xml[p0:a])
    after = re.sub(r"<[^>]+>", "", xml[b:p1])
    return _norm(before)[-width:], _norm(after)[:width]


def _meaning_refusals(src, xml, spans, reg, new_fields, ok_why):
    """1.6.0: the audit's flags on the fields this run creates, read from the candidate document (never written)."""
    import zipfile
    import field_meaning_audit as fma
    out = xml
    for x0, x1, rep_ in sorted(spans, key=lambda t: (t[0], t[1]), reverse=True):
        out = out[:x0] + rep_ + out[x1:]
    with tempfile.TemporaryDirectory() as tmp:
        cand = pathlib.Path(tmp) / pathlib.Path(src).name
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(cand, "w") as zout:
            for info in zin.infolist():
                zout.writestr(info, out.encode("utf-8") if info.filename == "content.xml" else zin.read(info.filename))
        text, uses = fma.read_marked(cand)
        merged = dict(reg); merged.update(new_fields)
        rows = fma.audit_text(str(pathlib.Path(src).resolve().relative_to(REPO)), fma.stem_of(pathlib.Path(src)), text, uses, merged)
    return [r for r in rows if r.get("flag") and r["field"] in new_fields and r["field"] not in ok_why]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("stem", help="mirror stem, e.g. report8, Paper1, Newborough_Methods_Supplement")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--content", help="a content.xml to convert instead of the ODT; the result goes to CONTENT.new")
    ap.add_argument("--bindings", help="CSV of numbers to bind (quoted, before, after, source_csv, key[, rendering][, field])")
    ap.add_argument("--stale", action="store_true",
                    help="1.3.0: also convert confirmed citations whose committed value has MOVED since the text was "
                         "written, in the quoted text's own rendering; each is listed old -> new in "
                         "scratch/stale_rebinds_<stem>.csv, and field_sync --write then prints the new value")
    ap.add_argument("--tables", action="store_true",
                    help="1.4.0: also bind numbers in hand-built table cells, identified on their whole row; "
                         "tables that table_gen owns are never touched")
    a = ap.parse_args()
    if a.content:      # 1.2.0: the ODT may not be on this machine; the mirror names the document
        src = None
        hits = [p for p in dict.fromkeys(list(REPO.glob(MIRROR_ANY)) + list(REPO.glob("docs/**/text/*.md"))) if p.stem == a.stem]
        if len(hits) != 1:
            raise SystemExit(f"--content: {len(hits)} mirrors with stem {a.stem!r}")
        mirror = hits[0]
    else:
        src, mirror = doc_for(a.stem)
    rel_mirror = str(mirror.relative_to(REPO)) if mirror.is_absolute() else str(mirror)
    if a.bindings:
        rows = list(csv.DictReader(open(a.bindings, encoding="utf-8")))
        origin = f"bound by {pathlib.Path(a.bindings).name} ({rel_mirror})"
    else:
        rows = [r for r in csv.DictReader(open(REPO / "tools/citation_index.csv", encoding="utf-8"))
                if r["status"] == "confirmed" and r["document"] == rel_mirror]
        origin = f"converted from citation_index ({rel_mirror})"
    xml = pathlib.Path(a.content).read_text(encoding="utf-8") if a.content else fs.read_xml(src)
    _occ_cache: dict = {}
    _gen_tables = frozenset()
    if a.tables and src is not None:                 # 1.4.0: the tables table_gen owns in THIS document
        import table_configs as _tc, table_gen as _tg
        _gen = set()
        for _c in _tc.TABLES:
            try:
                if _tg.resolve_doc(_c["doc"])[0].resolve() == pathlib.Path(src).resolve():
                    _gen.add(_c["table_name"])
            except LookupError:
                pass
        _gen_tables = frozenset(_gen)
    reg = fs.load_register()
    vals = fs.values()
    spans, new_fields, skipped = [], {}, []
    ok_why: dict = {}                                # 1.6.0: field -> the binder's reason for overruling the meaning check
    stale_log = []
    taken = set()
    for r in rows:
        fmt = (r.get("date") or "").strip()
        if fmt:                                       # 1.5.0: a date binding
            v = fs.dates().get((r["source_csv"], r["key"]))
            if v is None:
                skipped.append((r, "no committed ISO date at that key")); continue
            spec = {k: "" for k in ("scale", "abs", "dp", "plus", "minus", "thousands")}
            spec["date"] = fmt
            try:
                ok_ = fs.render_date(v, fmt) == r["quoted"].strip()
            except ValueError as e:
                skipped.append((r, str(e))); continue
            if not ok_:
                skipped.append((r, f"{fmt!r} renders {v!r} as {fs.render_date(v, fmt)!r}, not {r['quoted']!r}")); continue
        else:
            v = vals.get((r["source_csv"], r["key"]))
        if v is None:
            skipped.append((r, "value no longer committed")); continue
        given = {k: (r.get(k) or "") for k in ("scale", "abs", "dp", "plus", "minus", "thousands", "below")}
        if fmt:
            pass
        elif given["dp"] != "":
            given["scale"] = given["scale"] or "1"
            given["minus"] = given["minus"] or "−"
            spec = given if fs.render(v, given) == r["quoted"].strip() else None
        else:
            spec = _spec_for(v, r["quoted"])
        if spec is None and a.stale and given["dp"] == "":
            spec = _stale_spec_for(v, r["quoted"])
            if spec is not None:
                stale_log.append({"key": r["key"], "source_csv": r["source_csv"], "quoted": r["quoted"].strip(),
                                  "now": fs.render(v, spec), "value": v,
                                  "rel_change": (abs(v * float(spec["scale"])) / abs(float(re.sub(r"[^0-9.]", "", r["quoted"]) or "nan")) - 1)
                                  if re.sub(r"[^0-9.]", "", r["quoted"]).strip(".") not in ("", "0") else float("nan"),
                                  "context": (r.get("before") or "")[-40:] + " [#] " + (r.get("after") or "")[:40]})
        if spec is None:
            skipped.append((r, f"no rendering of {v!r} gives {r['quoted']!r} exactly")); continue
        _qx = html.escape(r["quoted"].strip(), quote=False)
        if _qx not in _occ_cache:
            _occ_cache[_qx] = _occurrences(xml, _qx, tables=a.tables, skip_tables=_gen_tables)
        occ = _occ_cache[_qx]
        if not occ:
            skipped.append((r, "not found as one text run outside tables and fields")); continue
        nb, na = _norm(r.get("before") or "")[-25:], _norm(r.get("after") or "")[:25]
        hits = []
        for (x0, x1) in occ:
            pb, pa = _plain_around(xml, x0, x1)
            if (not nb or (pb.endswith(nb[-min(len(nb), len(pb)):]) if pb else False)) and (not na or (pa.startswith(na[:min(len(na), len(pa))]) if pa else False)):
                hits.append((x0, x1))
        if len(hits) > 1:
            # 1.5.0: identical for 25 characters either side - retry on the whole context the row gives. Only a row
            # that was going to be skipped reaches this, so no binding made before 1.5.0 can change.
            fb, fa = _norm(r.get("before") or ""), _norm(r.get("after") or "")
            if len(fb) > 25 or len(fa) > 25:
                long_ = []
                for (x0, x1) in hits:
                    pb, pa = _plain_around(xml, x0, x1, width=max(len(fb), len(fa), 60))
                    if pb.endswith(fb) and pa.startswith(fa):
                        long_.append((x0, x1))
                if len(long_) == 1 or (long_ and str(r.get("all") or "").strip() == "1"):
                    hits = long_
        if len(hits) > 1 and str(r.get("all") or "").strip() == "1" and (len(_norm(r.get("before") or "")) > 25
                                                                         or len(_norm(r.get("after") or "")) > 25):
            pass                                      # 1.5.0: the row asks for every identical occurrence
        elif len(hits) != 1:
            skipped.append((r, f"context matches {len(hits)} occurrence(s) of {len(occ)}")); continue
        hits = [h for h in hits if h not in taken]
        if not hits:
            continue
        taken.update(hits)
        x0, x1 = hits[0]
        name = (r.get("field") or "").strip() or field_name(r["key"], spec)
        # 1.2.0: two keys from different files can sanitise to one name (C3 · p_value in 14_ and 21_);
        # the second takes its file's stem as a prefix rather than overwriting the first.
        _same = lambda d: d.get("source_csv") == r["source_csv"] and d.get("key") == r["key"]
        if (name in new_fields and not _same(new_fields[name])) or (name in reg and not _same(reg[name])):
            name = re.sub(r"[^A-Za-z0-9]+", "_", pathlib.Path(r["source_csv"]).stem).strip("_") + "__" + name
        row = dict(spec, field=name, source_csv=r["source_csv"], key=r["key"], note=origin)
        row.setdefault("date", "")
        if (r.get("meaning_ok") or "").strip():          # 1.6.0: a flag the binder has read and overruled, with why
            ok_why[name] = r["meaning_ok"].strip()
            row["note"] = f"{origin}; meaning_ok: {ok_why[name]}"
        if name in reg and any((reg[name].get(k) or "") != (row.get(k) or "") for k in ("source_csv", "key", "scale", "abs", "dp", "plus", "minus", "thousands", "date", "below")):
            skipped.append((r, f"field {name} already registered with a different spec")); continue
        if name in reg and reg[name].get("note"):    # 1.4.0: a registered field keeps its provenance note
            row["note"] = reg[name]["note"]
        new_fields[name] = row
        for (x0, x1) in hits:
            spans.append((x0, x1, f'<text:user-field-get text:name="{name}">{xml[x0:x1]}</text:user-field-get>'))
    # declarations
    decls, _ = fs.fields_in(xml)
    add = [n for n in new_fields if n not in decls]
    if add:
        dx = "".join(f'<text:user-field-decl office:value-type="string" office:string-value="{html.escape(fs.rendered(new_fields[n]), quote=True)}" text:name="{n}"/>' for n in add)
        if "<text:user-field-decls>" in xml:
            i = xml.index("<text:user-field-decls>") + len("<text:user-field-decls>")
            spans.append((i, i, dx))
        else:
            ot = xml.index("<office:text")
            i = xml.index(">", ot) + 1
            first_block = min(k for k in (xml.find("<text:p", i), xml.find("<text:h", i), len(xml)) if k != -1)
            for anchor in ("</text:sequence-decls>", "</text:variable-decls>"):
                k = xml.find(anchor, i, first_block)
                if k != -1:
                    i = k + len(anchor)
                    break
            spans.append((i, i, "<text:user-field-decls>" + dx + "</text:user-field-decls>"))
    print(f"field_convert {a.stem}: {len(rows)} {'binding(s)' if a.bindings else 'confirmed citation(s)'}; {len(taken)} to convert, "
          f"{len(new_fields)} field(s), {len(skipped)} left as text")
    for r, why in skipped:
        print(f"   skip  {r['key'][:60]:60s} {r['quoted']!r:>12s}  {why}")
    if stale_log:
        _sp = REPO / "scratch" / f"stale_rebinds_{a.stem}.csv"
        _sp.parent.mkdir(exist_ok=True)
        with open(_sp, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(stale_log[0]))
            w.writeheader(); w.writerows(stale_log)
        print(f"  {len(stale_log)} moved value(s) bound in their quoted rendering -> {_sp.relative_to(REPO)}")
    if not taken:
        return 0
    if src is not None and new_fields:
        bad = _meaning_refusals(src, xml, spans, reg, new_fields, ok_why)
        if bad:
            print(f"  MEANING: {len(bad)} new field(s) bound to a key their sentence does not name "
                  f"(tools/field_meaning_audit.py; add meaning_ok=<reason> to the binding row to overrule)")
            for b in bad:
                alt = f"; better: {b['better']} [{b['better_source']}]" if b.get("better") else ""
                print(f"   refuse  {b['field']} = {b['shown']!r}  ({b['key']})  failed: {b['failed']}{alt}")
                print(f"           …{b['sentence'][:200]}…")
            if not a.dry_run:
                print("  REFUSED - nothing written, nothing registered")
                return 2
    if a.dry_run:
        return 0
    if a.content:
        out = xml
        for x0, x1, rep_ in sorted(spans, key=lambda t: (t[0], t[1]), reverse=True):
            out = out[:x0] + rep_ + out[x1:]
        pathlib.Path(a.content + ".new").write_text(out, encoding="utf-8")
        reg.update(new_fields)
        fs.save_register(reg)
        print(f"  wrote {a.content}.new; registered {len(new_fields)} field(s) in tools/number_fields.csv")
        return 0
    import odt_edit
    odt_edit.REASON = "field_convert"
    tmp = pathlib.Path(tempfile.gettempdir()) / ("fc_" + src.name)
    shutil.copyfile(src, tmp)
    ok = odt_edit.edit_spans(tmp, src, spans, expect=len(spans), allow_tag_change=True)
    tmp.unlink(missing_ok=True)
    if ok:
        reg.update(new_fields)
        fs.save_register(reg)
        print(f"  registered {len(new_fields)} field(s) in tools/number_fields.csv")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
