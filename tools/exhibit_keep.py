#!/usr/bin/env python3
"""
exhibit_keep.py — keep every exhibit on one page, and with its caption (D-390).

Martin, 2026-12-28: "Tables are not allowed to break over pages, nor are figures. Captions are to be kept with the
tables and the figures." and "the no split rule applies to every document" (D-390). tools/exhibit_split_lint.py is
the gate; this is its remedy. It reads the same analysis (exhibit_split_lint.check_doc) and writes, through
tools/odt_edit.py's position-based edit_spans() (counted, guarded, journalled), exactly the properties the gate
found missing - nothing else:

  T1 nosplit  style:may-break-between-rows="false" on the table's style (a fo:keep-together other than "always"
              becomes "always"). EVERY table, whatever its length: 1.0.x left a table of more than 25 rows
              splittable, which D-390 overrides. A table taller than a page still breaks in LibreOffice's layout
              (measured 2026-12-28 on the Methods Supplement: same words, more pages); D-390 has such an exhibit
              listed with its height, never split by design.
  T2 tkwn     fo:keep-with-next="always" on the table's style, when its caption stands below it.
  kwn         fo:keep-with-next="always" on a paragraph: a caption above its exhibit, a figure's frame paragraph
              above its caption, and any empty or frame-only paragraph between.
  ktog        fo:keep-together="always" on a caption paragraph, or on a paragraph holding both frame and caption.

  A style is changed IN PLACE only when it is an automatic style (content.xml) and every paragraph or table that
  uses it needs the same properties; otherwise the exhibits that need them are repointed to a copy - an automatic
  style's copy keeps all its properties (<name>_NRGk, _NRGt, _NRGkt), a common style (styles.xml) gets a derived
  automatic style with it as parent (NRGk_<name>, ...). styles.xml is never written. No text, number or other
  property moves; every exhibit keeps its size.

  1.2.0 (D-390 amended, changelog 2026-12-28i; Martin, rv22-04) the gate's T3-T6:
  font9       a table-cell paragraph above 9 pt gets fo:font-size 9pt (and the asian/complex sizes) - its automatic
              style in place when every paragraph using it is such a cell paragraph, else a copy (<name>_NRG9) or,
              for a common style, a derived automatic style (NRG9_<name>); a text span whose style sets more than
              9 pt likewise (an automatic text style in place or copied; a common one derived, NRG9_<name>).
  split       a table the gate finds taller than the text block even at 9 pt (T4/T5/T6) may split between rows
              (style:may-break-between-rows="true", fo:keep-together auto; its style changed in place only when it is
              that table's alone, else a copy <name>_NRGsplit); its heading row(s) become table:table-header-rows
              when it has none (the first row); and, when it has a caption, a first header row is inserted: one cell
              across every column, no borders, reading "<Table N> (continued)" at 9 pt italic (paragraph style
              NRGcont, cell style NRGcontcell). LibreOffice repeats the header rows at the top of each later page.
              The real caption is not touched.
  --only T3 (or T4,T5,T6, ...) applies the remedy for those kinds alone: the font pass goes first, so the height
  the split rule judges is the 9 pt height.

  The one tool that sets keep properties may not undo them: it only ever adds "always"/"false", and 1.1.0 dropped
  the 25-row limit (MAX_ROWS) that left long tables splittable.

Usage:
    python3 tools/exhibit_keep.py --check                         # = exhibit_split_lint (the gate)
    python3 tools/exhibit_keep.py --apply --doc PaperM [--dry-run] [--out PATH]
        newest ODT of the family -> its next version (_v1_164 -> _v1_165); an unversioned ODT (a report chapter,
        a public summary, a web-tools note) is edited in place. A DERIVED family (tools/derived/<family>.json) is
        refused: fix its source and rebuild it with derive_doc.py. Frozen families need odt_edit.REASON (set here
        to D-390 unless ODT_EDIT_REASON names another).
"""
from __future__ import annotations

__version__ = "1.2.0"  # 2026-12-28 (changelog 2026-12-28i; D-390 amended, Martin rv22-04): remedies for the gate's T3 (table text at most 9 pt) and T4-T6 (a table too tall for the text block even at 9 pt splits, repeats its heading rows and its caption as a first header row "<Table N> (continued)"); --only to apply some kinds alone. Was "1.1.0"  # 2026-12-28 (changelog 2026-12-28h; D-390; Martin: "the no split rule applies to every document"): the remedy for tools/exhibit_split_lint.py on any document family, from the gate's own analysis, through odt_edit.edit_spans; every table unsplittable (MAX_ROWS = 25 retired), captions kept with their exhibits and kept together, styles changed in place only where every user needs the change. Was "1.0.1"  # 2026-12-08 (T-16 Step 0): report_edits path(s) from tools/doc_paths.py. 1.0.0  # Hollingham (2026) — 2026-09-20.

import argparse
import os
import re
import sys
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
REPO = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import exhibit_split_lint as L                                # noqa: E402

PROP = {"kwn": ("fo:keep-with-next", "always"), "ktog": ("fo:keep-together", "always")}
SUFFIX = {frozenset({"kwn"}): "k", frozenset({"ktog"}): "t", frozenset({"kwn", "ktog"}): "kt"}
BODY = re.compile(r"<office:body>")
PARA_TAG = re.compile(r"<text:(?:p|h)(?=[\s/>])[^>]*>")
TABLE_TAG = re.compile(r"<table:table(?=[\s>])[^>]*>")
STYLE_EL = re.compile(r"<style:style\b([^>]*?)(/>|>(.*?)</style:style>)", re.S)


def _attr(tag: str, name: str) -> str | None:
    m = re.search(rf'\s{re.escape(name)}="([^"]*)"', tag)
    return m.group(1) if m else None


def _set_attr(tag: str, name: str, value: str) -> str:
    """tag with attribute name=value (replaced, or added before the closing > or />)."""
    if _attr(tag, name) is not None:
        return re.sub(rf'(\s{re.escape(name)}=)"[^"]*"', rf'\1"{value}"', tag, count=1)
    end = -2 if tag.endswith("/>") else -1
    return tag[:end].rstrip() + f' {name}="{value}"' + tag[end:]


def _with_props(style_el: str, fam_props: str, attrs: dict) -> str:
    """A style element with attrs set on its <style:{fam_props}> child (created when absent)."""
    m = re.search(rf"<style:{fam_props}\b[^>]*?/?>", style_el)
    if m:
        tag = m.group(0)
        for k, v in attrs.items():
            tag = _set_attr(tag, k, v)
        return style_el[:m.start()] + tag + style_el[m.end():]
    new = f"<style:{fam_props} " + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + "/>"
    head = re.match(r"<style:style\b[^>]*?(/?)>", style_el)
    if head.group(1):                                        # self-closing <style:style .../>
        return head.group(0)[:-2] + ">" + new + "</style:style>"
    return style_el[:head.end()] + new + style_el[head.end():]


SPAN_TAG = re.compile(r"<text:span(?=[\s/>])[^>]*>")
F9 = {"fo:font-size": "9pt", "style:font-size-asian": "9pt", "style:font-size-complex": "9pt"}
CONT_STYLES = ('<style:style style:name="NRGcont" style:family="paragraph" style:parent-style-name="{parent}">'
               '<style:paragraph-properties fo:margin-top="0pt" fo:margin-bottom="2pt" fo:text-align="start"/>'
               '<style:text-properties fo:font-size="9pt" style:font-size-asian="9pt" style:font-size-complex="9pt" '
               'fo:font-style="italic" style:font-style-asian="italic" style:font-style-complex="italic"/></style:style>'
               '<style:style style:name="NRGcontcell" style:family="table-cell"><style:table-cell-properties '
               'fo:padding="0.04cm" fo:border="none"/></style:style>')


def _table_extent(raw: str, start: int) -> int:
    """End offset of the <table:table> starting at start (nesting counted)."""
    depth, pos = 0, start
    for m in re.compile(r"<table:table(?=[\s>])[^>]*>|</table:table>").finditer(raw, start):
        depth += -1 if m.group(0).startswith("</") else 1
        if depth == 0:
            return m.end()
    raise ValueError("unbalanced table")


def _ncols(table_xml: str) -> int:
    """Columns of a table (its own table:table-column entries, nested tables left out)."""
    n, depth = 0, 0
    for m in re.compile(r"<table:table(?=[\s>])[^>]*>|</table:table>|<table:table-column\b[^>]*>").finditer(table_xml):
        t = m.group(0)
        if t.startswith("<table:table-column"):
            if depth == 1:
                r = _attr(t, "table:number-columns-repeated")
                n += int(r) if r else 1
        else:
            depth += -1 if t.startswith("</") else 1
    return n


def plan(path: Path, only: set | None = None):
    """(spans, report lines, n_breaches) to remedy every breach of one document (or those of the kinds in only)."""
    z = zipfile.ZipFile(path)
    styles_xml, content = z.read("styles.xml"), z.read("content.xml")
    raw = content.decode("utf-8")
    res = L.check_doc(styles_xml, content, exempt=L.is_exempt(path))
    root = res["_root"]
    if only:
        res["breaches"] = [b for b in res["breaches"] if b["kind"] in only]
    if not res["breaches"]:
        return [], ["no breach"], 0
    body0 = BODY.search(raw).end()
    # map ET elements to their start tags in the raw XML, in document order
    paras = [e for e in root.iter() if e.tag in (L.P, L.H)]
    ptags = [m for m in PARA_TAG.finditer(raw, body0)]
    tables = [e for e in root.iter() if e.tag == L.TABLE]
    ttags = [m for m in TABLE_TAG.finditer(raw, body0)]
    assert len(paras) == len(ptags), f"{path.name}: {len(paras)} paragraphs parsed, {len(ptags)} start tags"
    assert len(tables) == len(ttags), f"{path.name}: {len(tables)} tables parsed, {len(ttags)} start tags"
    pidx = {id(e): i for i, e in enumerate(paras)}
    tidx = {id(e): i for i, e in enumerate(tables)}
    # automatic styles of content.xml: (family, name) -> (start, end, element text)
    auto0, auto1 = raw.index("<office:automatic-styles"), raw.index("</office:automatic-styles>")
    auto = {}
    for m in STYLE_EL.finditer(raw, auto0, auto1):
        auto[(_attr(m.group(0)[:m.group(0).index(">") + 1], "style:family"),
              _attr(m.group(0)[:m.group(0).index(">") + 1], "style:name"))] = (m.start(), m.end(), m.group(0))
    taken = {n for _f, n in auto} | set(re.findall(r'style:name="([^"]+)"', styles_xml.decode("utf-8")))

    # what each paragraph / table needs
    pneed: dict[int, set] = {}
    tneed: dict[int, set] = {}
    spans, new_decls, log = [], [], []
    edited_styles: dict[tuple, str] = {}                     # (family, name) -> new element text (in place)
    f9p: set[int] = set()
    f9s: set[int] = set()
    split: dict[int, str | None] = {}
    spans_el = [e for e in root.iter() if e.tag == L.SPAN]
    stags = [m for m in SPAN_TAG.finditer(raw, body0)]
    assert len(spans_el) == len(stags), f"{path.name}: {len(spans_el)} spans parsed, {len(stags)} start tags"
    sidx = {id(e): i for i, e in enumerate(spans_el)}
    for b in res["breaches"]:
        need, el = b["_need"], b["_el"]
        if need in ("kwn", "ktog"):
            pneed.setdefault(pidx[id(el)], set()).add(need)
        elif need == "font9":
            f9p.add(pidx[id(el)])
        elif need == "font9span":
            f9s.add(sidx[id(el)])
        elif need == "split":
            split[tidx[id(el)]] = b.get("_label")
        else:
            tneed.setdefault(tidx[id(el)], set()).add(need)
    if pneed and f9p & set(pneed):
        raise SystemExit(f"ABORT {path.name}: a paragraph needs both a keep and the 9 pt size; run --only T3 first")

    # ---------------------------------------------------------------- T3: 9 pt table text (paragraphs, then spans)
    def font9(tags, idxset, fam, prefix_attr):
        if not idxset:
            return
        users_: dict[str | None, list[int]] = {}
        for i, m in enumerate(tags):
            users_.setdefault(_attr(m.group(0), prefix_attr), []).append(i)
        groups: dict[str | None, list[int]] = {}
        for i in sorted(idxset):
            groups.setdefault(_attr(tags[i].group(0), prefix_attr), []).append(i)
        for base, idx in sorted(groups.items(), key=lambda kv: str(kv[0])):
            key = (fam, base)
            if key in auto and set(users_.get(base, [])) <= idxset:
                edited_styles[key] = _with_props(edited_styles.get(key, auto[key][2]), "text-properties", F9)
                log.append(f"{fam} style {base} (automatic, all {len(idx)} user(s) table text): 9 pt")
                continue
            if key in auto:
                name = f"{base}_NRG9"
                el = re.sub(r'(style:name=)"[^"]*"', rf'\1"{name}"', auto[key][2], count=1)
                decl = _with_props(el, "text-properties", F9)
            else:
                name = f"NRG9_{base or 'Default'}"
                decl = (f'<style:style style:name="{name}" style:family="{fam}"'
                        + (f' style:parent-style-name="{base}"' if base else "") + "><style:text-properties "
                        + " ".join(f'{k}="{v}"' for k, v in F9.items()) + "/></style:style>")
            if name in taken:
                raise SystemExit(f"ABORT {path.name}: style name {name} already declared")
            taken.add(name)
            new_decls.append(decl)
            for i in idx:
                m = tags[i]
                spans.append((m.start(), m.end(), _set_attr(m.group(0), prefix_attr, name)))
            log.append(f"{fam} style {base} -> {name} ({'copy' if key in auto else 'derived'}), {len(idx)} of "
                       f"{len(users_.get(base, []))} user(s): 9 pt")
    font9(ptags, f9p, "paragraph", "text:style-name")
    font9(stags, f9s, "text", "text:style-name")

    # ---------------------------------------------------------------- T4-T6: a tall table splits, headings + caption repeat
    if split:
        susers: dict[str | None, list[int]] = {}
        for i, m in enumerate(ttags):
            susers.setdefault(_attr(m.group(0), "table:style-name"), []).append(i)
        cont_parent = None
        split_copies: set[str] = set()
        for ti, label in sorted(split.items()):
            m = ttags[ti]
            t0, t1 = m.start(), _table_extent(raw, m.start())
            txml = raw[t0:t1]
            base = _attr(m.group(0), "table:style-name")
            key = ("table", base)
            attrs = {"style:may-break-between-rows": "true", "fo:keep-together": "auto"}
            if key in auto and set(susers.get(base, [])) <= set(split):
                if key not in edited_styles or "may-break-between-rows=\"true\"" not in edited_styles[key]:
                    edited_styles[key] = _with_props(edited_styles.get(key, auto[key][2]), "table-properties", attrs)
                what = f"table style {base} (only split tables use it) split allowed"
            else:
                name = f"{base}_NRGsplit"
                if name not in split_copies:
                    if key in auto:
                        decl = _with_props(re.sub(r'(style:name=)"[^"]*"', rf'\1"{name}"', auto[key][2], count=1),
                                           "table-properties", attrs)
                    else:
                        decl = (f'<style:style style:name="{name}" style:family="table" style:parent-style-name="{base}">'
                                '<style:table-properties ' + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + '/></style:style>')
                    if name in taken:
                        raise SystemExit(f"ABORT {path.name}: style name {name} already declared")
                    taken.add(name)
                    split_copies.add(name)
                    new_decls.append(decl)
                spans.append((m.start(), m.end(), _set_attr(m.group(0), "table:style-name", name)))
                what = f"table style {base} -> {name}, split allowed"
            ncol = _ncols(txml)
            caprow = ""
            if label:
                caprow = ('<table:table-row><table:table-cell table:style-name="NRGcontcell" '
                          f'table:number-columns-spanned="{ncol}" office:value-type="string">'
                          f'<text:p text:style-name="NRGcont">{label} (continued)</text:p></table:table-cell>'
                          + "<table:covered-table-cell/>" * (ncol - 1) + "</table:table-row>")
                if cont_parent is None:
                    cp = [x for x in ("Table_20_Contents", "Table_20_Caption", "Standard")
                          if f'style:name="{x}"' in styles_xml.decode("utf-8")]
                    cont_parent = cp[0] if cp else "Standard"
            # the table's own first header-rows / first row, at depth 1
            depth, hdr, row0 = 0, None, None
            for mm in re.compile(r"<table:table(?=[\s>])[^>]*>|</table:table>|<table:table-header-rows>|"
                                 r"<table:table-row(?=[\s>])[^>]*>").finditer(txml):
                t = mm.group(0)
                if t.startswith("<table:table-header-rows"):
                    if depth == 1 and hdr is None:
                        hdr = mm
                        break
                elif t.startswith("<table:table-row"):
                    if depth == 1 and row0 is None:
                        row0 = mm
                        break
                else:
                    depth += -1 if t.startswith("</") else 1
            if hdr is not None:
                if caprow:
                    at = t0 + hdr.end()
                    spans.append((at, at, caprow))
                    log.append(f"{what}; caption row inserted in its header rows ({label!r}, {ncol} column(s))")
                else:
                    log.append(f"{what}; its header rows already repeat (no caption)")
            else:
                r0 = t0 + row0.start()
                # end of that first row (no nested rows inside a top-level row's cells assumed: checked)
                r1 = raw.index("</table:table-row>", r0) + len("</table:table-row>")
                assert "<table:table " not in raw[r0:r1] and "<table:table>" not in raw[r0:r1], "nested table in first row"
                spans.append((r0, r0, "<table:table-header-rows>" + caprow))
                spans.append((r1, r1, "</table:table-header-rows>"))
                log.append(f"{what}; first row made the repeated header row" + (f", caption row {label!r} above it ({ncol} column(s))" if label else ""))
        if cont_parent is not None:
            if "NRGcont" in taken:
                raise SystemExit(f"ABORT {path.name}: NRGcont already declared")
            new_decls.append(CONT_STYLES.format(parent=cont_parent))

    # ---------------------------------------------------------------- paragraphs
    users: dict[str | None, list[int]] = {}
    for i, m in enumerate(ptags):
        users.setdefault(_attr(m.group(0), "text:style-name"), []).append(i)
    by_style: dict[tuple, list[int]] = {}
    for i, need in pneed.items():
        by_style.setdefault((_attr(ptags[i].group(0), "text:style-name"), frozenset(need)), []).append(i)
    for (base, need), idx in sorted(by_style.items(), key=lambda kv: (str(kv[0][0]), sorted(kv[0][1]))):
        attrs = dict(PROP[n] for n in need)
        in_place = (("paragraph", base) in auto
                    and all(frozenset(pneed.get(u, set())) == need for u in users.get(base, [])))
        if in_place:
            key = ("paragraph", base)
            cur = edited_styles.get(key, auto[key][2])
            edited_styles[key] = _with_props(cur, "paragraph-properties", attrs)
            log.append(f"style {base} (automatic, {len(idx)} paragraph(s), all its users): + {', '.join(sorted(attrs))}")
            continue
        suf = SUFFIX[need]
        if ("paragraph", base) in auto:
            name = f"{base}_NRG{suf}"
            el = auto[("paragraph", base)][2]
            el = re.sub(r'(style:name=)"[^"]*"', rf'\1"{name}"', el, count=1)
            decl = _with_props(el, "paragraph-properties", attrs)
        else:
            name = f"NRG{suf}_{base or 'Default'}"
            decl = (f'<style:style style:name="{name}" style:family="paragraph"'
                    + (f' style:parent-style-name="{base}"' if base else "") + "><style:paragraph-properties "
                    + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + "/></style:style>")
        if name in taken:
            raise SystemExit(f"ABORT {path.name}: style name {name} already declared")
        taken.add(name)
        new_decls.append(decl)
        for i in idx:
            m = ptags[i]
            spans.append((m.start(), m.end(), _set_attr(m.group(0), "text:style-name", name)))
        log.append(f"style {base} -> {name} ({'copy' if ('paragraph', base) in auto else 'derived'}), "
                   f"{len(idx)} of {len(users.get(base, []))} paragraph(s): + {', '.join(sorted(attrs))}")

    # ---------------------------------------------------------------- tables
    tusers: dict[str | None, list[int]] = {}
    for i, m in enumerate(ttags):
        tusers.setdefault(_attr(m.group(0), "table:style-name"), []).append(i)
    tby: dict[tuple, list[int]] = {}
    for i, need in tneed.items():
        tby.setdefault((_attr(ttags[i].group(0), "table:style-name"), frozenset(need)), []).append(i)

    def tattrs(need):
        a = {}
        if "nosplit" in need:
            a["style:may-break-between-rows"] = "false"
        if "tkwn" in need:
            a["fo:keep-with-next"] = "always"
        return a
    for (base, need), idx in sorted(tby.items(), key=lambda kv: (str(kv[0][0]), sorted(kv[0][1]))):
        if base is None:
            raise SystemExit(f"ABORT {path.name}: a table has no style; give it one by hand first")
        attrs = tattrs(need)
        key = ("table", base)
        kt_fix = key in auto and _attr(re.search(r"<style:table-properties\b[^>]*>", auto[key][2]).group(0)
                                       if re.search(r"<style:table-properties\b[^>]*>", auto[key][2]) else "",
                                       "fo:keep-together") not in (None, "always")
        if kt_fix:
            attrs["fo:keep-together"] = "always"
        in_place = key in auto and all(frozenset(tneed.get(u, set())) == need for u in tusers.get(base, []))
        if in_place:
            cur = edited_styles.get(key, auto[key][2])
            edited_styles[key] = _with_props(cur, "table-properties", attrs)
            log.append(f"table style {base} ({len(idx)} table(s), all its users): + {', '.join(sorted(attrs))}")
            continue
        name = f"{base}_NRG{'s' if need == {'nosplit'} else 'k' if need == {'tkwn'} else 'sk'}"
        if key in auto:
            el = re.sub(r'(style:name=)"[^"]*"', rf'\1"{name}"', auto[key][2], count=1)
            decl = _with_props(el, "table-properties", attrs)
        else:
            decl = (f'<style:style style:name="{name}" style:family="table" style:parent-style-name="{base}">'
                    "<style:table-properties " + " ".join(f'{k}="{v}"' for k, v in attrs.items()) + "/></style:style>")
        if name in taken:
            raise SystemExit(f"ABORT {path.name}: style name {name} already declared")
        taken.add(name)
        new_decls.append(decl)
        for i in idx:
            m = ttags[i]
            spans.append((m.start(), m.end(), _set_attr(m.group(0), "table:style-name", name)))
        log.append(f"table style {base} -> {name}, {len(idx)} of {len(tusers.get(base, []))} table(s): + {', '.join(sorted(attrs))}")

    for key, new in edited_styles.items():
        a, b, _old = auto[key]
        spans.append((a, b, new))
    if new_decls:
        spans.append((auto1, auto1 + len("</office:automatic-styles>"), "".join(new_decls) + "</office:automatic-styles>"))
    return spans, log, len(res["breaches"])


def next_version(p: Path) -> Path:
    m = re.search(r"_v(\d+(?:_\d+)*)$", p.stem)
    if not m:
        return p                                             # unversioned: in place
    parts = m.group(1).split("_")
    parts[-1] = str(int(parts[-1]) + 1)
    return p.with_name(p.stem[:m.start()] + "_v" + "_".join(parts) + p.suffix)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--doc", help="family (tools/doc_tier.csv) or a chapter stem (report9)")
    ap.add_argument("--out", help="destination (default: the next version; unversioned: in place)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", help="comma-separated breach kinds to remedy (T3 first, then T4,T5,T6)")
    a = ap.parse_args()
    if a.check or not a.apply:
        sys.argv = [sys.argv[0]] + (["--doc", a.doc] if a.doc else [])
        return L.main()
    if not a.doc:
        ap.error("--apply needs --doc")
    import doc_tier
    docs, _missing = L.documents()
    hits = [d for d in docs if d.stem == a.doc or (doc_tier.family(d) == a.doc and not d.stem.startswith("report"))]
    if len(hits) != 1:
        print(f"ABORT: {a.doc!r} names {len(hits)} current document(s): {[h.name for h in hits]}")
        return 1
    src = hits[0]
    fam = doc_tier.family(src)
    if (TOOLS / "derived" / f"{fam}.json").exists():
        print(f"REFUSED {fam}: DERIVED (D-386) - apply to its source and rebuild with tools/derive_doc.py --build {fam}")
        return 1
    dst = Path(a.out) if a.out else next_version(src)
    if dst != src and dst.exists():
        print(f"ABORT: {dst.name} exists")
        return 1
    spans, log, nb = plan(src, set(a.only.split(",")) if a.only else None)
    print(f"{src.name} -> {dst.name}: {nb} breach(es), {len(spans)} span(s)")
    for x in log:
        print("   " + x)
    if a.dry_run or not spans:
        return 0
    import odt_edit
    if not odt_edit.REASON:
        odt_edit.REASON = os.environ.get("ODT_EDIT_REASON") or "D-390"
    if not odt_edit.edit_spans(src, dst, spans, expect=len(spans), allow_tag_change=True):
        return 1
    with zipfile.ZipFile(dst) as z:
        after = L.check_doc(z.read("styles.xml"), z.read("content.xml"), exempt=L.is_exempt(src))
    if a.only:
        after["breaches"] = [b for b in after["breaches"] if b["kind"] in set(a.only.split(","))]
    left = after["breaches"]
    print(f"   after: {len(left)} breach(es)" + ("" if not left else ": " + "; ".join(f"{b['kind']} {b['what']}" for b in left[:8])))
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
