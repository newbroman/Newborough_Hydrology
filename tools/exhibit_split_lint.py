#!/usr/bin/env python3
"""
exhibit_split_lint.py — can a table or a figure break across a page, or lose its caption?

WHY THIS EXISTS

  Martin, 2026-12-28: "Tables are not allowed to break over pages, nor are figures. Captions are to be kept with
  the tables and the figures." and "the no split rule applies to every document" (D-390). Paper M v1_164 and
  PaperM_JoH v1_20 were laid out that way by hand that day (changelog 2026-12-28g); nothing held any other document
  to it, and tools/exhibit_keep.py, the one tool that set keep properties, reached only the report chapters and left
  any table longer than 25 rows splittable. This gate reads the layout properties a document carries - not a PDF -
  so it runs wherever the ODTs are.

WHAT IT CHECKS, in the newest ODT of every family tools/doc_tier.csv lists (refresh_mirrors.resolve(); the report's
chapters and report.odm each count; a family with no resolved ODT, such as the retired PaperC_SI, is named and
skipped)

  T1  every table (not nested in another table or in a frame) has a table style, and that style, resolved through
      styles.xml, carries style:may-break-between-rows="false" and no fo:keep-together other than "always". A table
      with no style can break, LibreOffice's default.
  T2  every table caption keeps with its table. The caption is the nearest non-empty paragraph before or after the
      table whose text begins "Table N" (Tabl, Tabela in the Welsh and Polish summaries). Above: the caption and any
      empty paragraph between carry fo:keep-with-next="always". Below: the table style carries
      fo:keep-with-next="always" (and so does any empty paragraph between).
  F1  every figure frame keeps with its caption. A figure is a top-level draw:frame holding a draw:image in a body
      paragraph. Caption inside the frame (a LibreOffice caption frame): nothing more is needed. Caption in the
      frame's own paragraph: the paragraph carries fo:keep-together="always", or its lines can part. Caption in a
      paragraph of its own, after the frame (or after a run of frame-only paragraphs): each paragraph from the frame
      to the caption keeps with the next; before it: each paragraph from the caption to the frame does.
  C1  every caption found by T2 or F1 that stands in its own paragraph carries fo:keep-together="always", so it is
      not split across a page with part of it stranded.

  1.1.0 (D-390 amended, changelog 2026-12-28i; Martin, rv22-04: "if the table font cant be shrunk more than 9pt and
  the table has to be split make sure the table headings are repeated and the caption"):
  T3  every paragraph in a table cell (any table in the body, nested ones too) is at most 9 pt (TABLE_MAX_PT), its
      paragraph style resolved through its parents and the default style (a percentage taken of the parent), and
      every text span in it whose style sets an absolute size is at most 9 pt.
  T4  a table may split ONLY if it cannot fit the text block at 9 pt: its estimated height (est_height_pt below, a
      deliberate LOWER bound) exceeds the text block of the document's Standard page (page height less the top and
      bottom page margins; header and footer are not subtracted, which again errs towards "fits"). A splittable table
      that fits is a breach; so is an unsplittable table whose lower-bound height already exceeds the block (it would
      break anyway, without its headings or caption).
  T5  a table that splits repeats its heading rows: it has table:table-header-rows holding at least the caption row
      and one heading row.
  T6  a captioned table that splits shows its caption again on each later page: the FIRST header row is one cell
      spanning every column whose text is "<label> (continued)", the label being the caption's own "Table N". The
      real caption stays above (or below) the table as it was, one caption, so numbering and references are unchanged.
      LibreOffice repeats header rows at the top of every page the table continues on; the caption row is drawn on
      the table's first page too, directly under the real caption (a limit of the mechanism: Writer cannot repeat a
      row on later pages only).
  THE HEIGHT ESTIMATE (est_height_pt). Each row is as tall as its tallest cell; a cell is the sum over its paragraphs
  of lines x 1.10 x the paragraph's font size (LibreOffice's single spacing for Times New Roman is about 1.15), and a
  paragraph's lines are its characters x 0.40 em (Times New Roman averages about 0.45 em) over the cell's width
  (its spanned columns' share of the table width, padding not taken off), at least one line; the row adds the
  smallest top-plus-bottom cell padding among its cells (borders not counted); a row's own minimum or fixed
  height counts if larger. Every factor is chosen to UNDER-state the height, so a table the gate lets split is
  certainly taller than the block. Calibrated 2026-12-28 against LibreOffice 24.2's layout of every table that
  rendered across pages (changelog 2026-12-28i). A table whose rendered height exceeds the block but whose lower
  bound does not is left unsplittable, and LibreOffice breaks it without repeating anything: listed by --tall.
  PENDING_HANDOVER: families exempt from T3-T6 while another chat holds them (T1, T2, F1 and C1 still apply).
  Empty: Paper1 and PAPER1_SI_methods were exempt for part of 2026-12-28 while a separate Paper 1 chat was
  planned, and came back into scope the same session.

  Every property is resolved through the style's parents (content.xml's automatic styles, then styles.xml's) and
  the family's default style. A frame with no caption next to it (a logo, an icon in a table cell) is listed as
  uncaptioned and does not fail. A row's own fo:keep-together is not checked: with the table unsplittable no row
  can break.

  What it cannot see: whether an exhibit and its caption FIT one page. That is the PDF's to show (D-390 point 3:
  an exhibit too tall even with its caption is listed with its height, never split); artefact_lint CHECK D holds
  frames to the text area.

Usage:
    python3 tools/exhibit_split_lint.py                 # the gate (exit 1 on any breach)
    python3 tools/exhibit_split_lint.py --list          # every breach, document by document
    python3 tools/exhibit_split_lint.py --doc PaperM    # one family
    python3 tools/exhibit_split_lint.py --json scratch/exhibit_split.json
    python3 tools/exhibit_split_lint.py --selftest
"""
from __future__ import annotations

__version__ = "1.1.0"  # 2026-12-28 (changelog 2026-12-28i; D-390 amended; Martin, rv22-04: "if the table font cant be shrunk more than 9pt and the table has to be split make sure the table headings are repeated and the caption"): T3 table text at most 9 pt; T4 a table splits only if its lower-bound height at 9 pt exceeds the text block; T5 a split table repeats its heading rows; T6 and its caption, as a first header row "<Table N> (continued)". PENDING_HANDOVER (empty) can exempt a family held by another chat from T3-T6. --tall lists the estimate per table. Was "1.0.0"  # 2026-12-28 (changelog 2026-12-28h; D-390; Martin: "the no split rule applies to every document"). First issue.

import argparse
import json
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
NS = {
    "office": "urn:oasis:names:tc:opendocument:xmlns:office:1.0",
    "style": "urn:oasis:names:tc:opendocument:xmlns:style:1.0",
    "text": "urn:oasis:names:tc:opendocument:xmlns:text:1.0",
    "table": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
    "draw": "urn:oasis:names:tc:opendocument:xmlns:drawing:1.0",
    "fo": "urn:oasis:names:tc:opendocument:xmlns:xsl-fo-compatible:1.0",
}


def q(tag: str) -> str:
    p, n = tag.split(":")
    return "{%s}%s" % (NS[p], n)


P, H, TABLE, FRAME, IMAGE, TBOX = q("text:p"), q("text:h"), q("table:table"), q("draw:frame"), q("draw:image"), q("draw:text-box")
SECTION, LIST, ITEM, HEADER = q("text:section"), q("text:list"), q("text:list-item"), q("text:list-header")
SNAME = q("text:style-name")
CAPTION = re.compile(r"^(Figure|Fig\.|Ffigur|Rycina|Rysunek|Rys\.|Ryc\.|Plate|Table|Tabl|Tabela)\s*[A-Z]?\d+(?:\.\d+)*[a-z]?"
                     r"\s*(?:[.:\u2014\u2013-]|\(|$)")
TABLE_CAP = re.compile(r"^(Table|Tabl|Tabela)\b")
CAP_LABEL = re.compile(r"^((?:Table|Tabl|Tabela)\s*[A-Z]?\d+(?:\.\d+)*[a-z]?)")
TABLE_MAX_PT = 9.0                     # rv22-04: table text at most 9 pt
EST_LINE = 1.10                        # line height / font size (lower bound; LibreOffice ~1.15 for Times New Roman)
EST_CHAR = 0.40                        # mean character width / font size (lower bound; Times New Roman ~0.45)
PENDING_HANDOVER: dict[str, str] = {}   # family -> the chat holding it; empty since Paper 1 returned (2026-12-28)
UNIT = {"pt": 1.0, "in": 72.0, "cm": 72 / 2.54, "mm": 72 / 25.4}
ROW, CELL, COL, HROWS = q("table:table-row"), q("table:table-cell"), q("table:table-column"), q("table:table-header-rows")
COVERED = q("table:covered-table-cell")
SPAN = q("text:span")


def length_pt(v: str | None) -> float | None:
    m = re.fullmatch(r"\s*(-?[\d.]+)(pt|in|cm|mm)\s*", v or "")
    return float(m.group(1)) * UNIT[m.group(2)] if m else None


# ---------------------------------------------------------------------------------------------- style resolution
class Styles:
    """(family, name) -> (parent, {attr: value}) over styles.xml and content.xml; defaults by family."""

    def __init__(self, styles_xml: bytes, content_xml: bytes):
        self.s: dict[tuple[str, str], tuple[str | None, dict]] = {}
        self.default: dict[str, dict] = {}
        for blob in (styles_xml, content_xml):       # content's automatic styles last: they win
            root = ET.fromstring(blob)
            for st in root.iter(q("style:style")):
                fam, name = st.get(q("style:family")), st.get(q("style:name"))
                self.s[(fam, name)] = (st.get(q("style:parent-style-name")), self._props(st))
            for st in root.iter(q("style:default-style")):
                self.default[st.get(q("style:family"))] = self._props(st)

    @staticmethod
    def _props(st) -> dict:
        out = {}
        for ch in st:
            if ch.tag.endswith("-properties"):
                for k, v in ch.attrib.items():
                    out[k] = v
        return out

    def get(self, fam: str, name: str | None, attr: str):
        seen = set()
        while name and (fam, name) in self.s and name not in seen:
            seen.add(name)
            parent, props = self.s[(fam, name)]
            if q(attr) in props:
                return props[q(attr)]
            name = parent
        return self.default.get(fam, {}).get(q(attr))

    def exists(self, fam: str, name: str | None) -> bool:
        return bool(name) and (fam, name) in self.s

    def font_pt(self, fam: str, name: str | None, base: float = 12.0) -> float:
        """The font size a style resolves to (pt): default style, then parents outward-in; a % of what it inherits."""
        chain, seen, n = [], set(), name
        while n and (fam, n) in self.s and n not in seen:
            seen.add(n)
            chain.append(n)
            n = self.s[(fam, n)][0]
        cur = base
        for v in [self.default.get(fam, {}).get(q("fo:font-size"))] + \
                 [self.s[(fam, c)][1].get(q("fo:font-size")) for c in reversed(chain)]:
            m = re.fullmatch(r"([\d.]+)(pt|in|cm|mm|%)", v or "")
            if m:
                cur = cur * float(m.group(1)) / 100 if m.group(2) == "%" else float(m.group(1)) * UNIT[m.group(2)]
        return cur

    def span_pt(self, name: str | None, para_pt: float) -> float | None:
        """A text span's size when its style chain sets one (absolute, or a % of the paragraph's); else None."""
        seen, n, vals = set(), name, []
        while n and ("text", n) in self.s and n not in seen:
            seen.add(n)
            vals.append(self.s[("text", n)][1].get(q("fo:font-size")))
            n = self.s[("text", n)][0]
        for v in vals:                                        # nearest setting wins
            m = re.fullmatch(r"([\d.]+)(pt|in|cm|mm|%)", v or "")
            if m:
                return para_pt * float(m.group(1)) / 100 if m.group(2) == "%" else float(m.group(1)) * UNIT[m.group(2)]
        return None


def text_block(styles_xml: bytes) -> tuple[float, float]:
    """(height, width) in pt of the Standard master page's text block: page less margins (header/footer kept in)."""
    root = ET.fromstring(styles_xml)
    layout = None
    for mp in root.iter(q("style:master-page")):
        if mp.get(q("style:name")) == "Standard" or layout is None:
            layout = mp.get(q("style:page-layout-name"))
            if mp.get(q("style:name")) == "Standard":
                break
    for pl in root.iter(q("style:page-layout")):
        if pl.get(q("style:name")) == layout:
            pp = pl.find(q("style:page-layout-properties"))
            g = lambda a: length_pt(pp.get(q(a))) or 0.0      # noqa: E731
            return (g("fo:page-height") - g("fo:margin-top") - g("fo:margin-bottom"),
                    g("fo:page-width") - g("fo:margin-left") - g("fo:margin-right"))
    return 648.0, 468.0


# --------------------------------------------------------------------------------------------- body traversal
def text_of(el, skip_frames: bool = True) -> str:
    """Plain text of an element; frames' contents left out when skip_frames."""
    out = [el.text or ""]
    for ch in el:
        if skip_frames and ch.tag == FRAME:
            pass
        elif ch.tag == q("text:s"):
            out.append(" " * int(ch.get(q("text:c"), "1")))
        elif ch.tag in (q("text:tab"), q("text:line-break")):
            out.append(" ")
        else:
            out.append(text_of(ch, skip_frames))
        out.append(ch.tail or "")
    return "".join(out)


def top_frames(par) -> list:
    """draw:frames in a paragraph that hold an image, not inside another frame."""
    out = []

    def walk(el):
        for ch in el:
            if ch.tag == FRAME:
                if ch.find(".//" + IMAGE) is not None:
                    out.append(ch)
            else:
                walk(ch)
    walk(par)
    return out


def sequences(root):
    """Every list of block-level siblings in the body (sections and lists entered; tables and frames not)."""
    body = root.find(q("office:body"))
    for kid in body:                                  # office:text (or office:presentation...)
        yield from _seq(kid)


def _seq(container):
    blocks = [ch for ch in container if ch.tag in (P, H, TABLE, SECTION, LIST)]
    yield blocks
    for ch in container:
        if ch.tag == SECTION:
            yield from _seq(ch)
        elif ch.tag == LIST:
            for it in ch:
                if it.tag in (ITEM, HEADER):
                    yield from _seq(it)


def is_empty(b) -> bool:
    return b.tag in (P, H) and not text_of(b).strip() and not top_frames(b) \
        and b.find(".//" + TABLE) is None and b.find(".//" + q("draw:frame")) is None


def is_frame_only(b) -> bool:
    return b.tag in (P, H) and bool(top_frames(b)) and not text_of(b).strip()


def caption_text(b) -> str | None:
    if b.tag not in (P, H):
        return None
    t = text_of(b).strip()
    return t if CAPTION.match(t) else None


def table_rows(tab) -> list:
    """The table's own rows in order (header rows, row groups and table:table-rows entered; nested tables not)."""
    out = []
    for ch in tab:
        if ch.tag == ROW:
            out.append(ch)
        elif ch.tag in (HROWS, q("table:table-rows"), q("table:table-row-group")):
            out.extend(table_rows(ch))
    return out


def column_widths(tab, st: Styles, block_w: float) -> list[float]:
    """Each column's width (pt): absolute column widths, else relative ones scaled to the table's width."""
    cols = []

    def walk(el):
        for ch in el:
            if ch.tag == COL:
                cols.extend([ch.get(q("table:style-name"))] * int(ch.get(q("table:number-columns-repeated"), "1")))
            elif ch.tag in (q("table:table-columns"), q("table:table-header-columns"), q("table:table-column-group")):
                walk(ch)
    walk(tab)
    tw = length_pt(st.get("table", tab.get(q("table:style-name")), "style:width")) or block_w
    if not cols:
        return []
    absw = [length_pt(st.get("table-column", c, "style:column-width")) for c in cols]
    rel = [st.get("table-column", c, "style:rel-column-width") for c in cols]
    if all(r and r.endswith("*") for r in rel):
        w = [float(r[:-1]) for r in rel]
        return [tw * x / sum(w) for x in w] if sum(w) else [tw / len(cols)] * len(cols)
    if all(a for a in absw):
        return absw
    return [tw / len(cols)] * len(cols)


def est_height_pt(tab, st: Styles, block_w: float) -> float:
    """A LOWER bound on the table's laid-out height (pt); see THE HEIGHT ESTIMATE in the module docstring."""
    import math
    widths = column_widths(tab, st, block_w)
    ncol = max(len(widths), 1)
    total = 0.0
    for row in table_rows(tab):
        best, ci, pads = 0.0, 0, []
        for cell in row:
            if cell.tag == COVERED:
                ci += 1
                continue
            if cell.tag != CELL:
                continue
            span = int(cell.get(q("table:number-columns-spanned"), "1"))
            rspan = int(cell.get(q("table:number-rows-spanned"), "1"))
            w = sum(widths[ci:ci + span]) if widths else block_w / ncol * span
            ci += span
            nested = {id(x) for t in cell.iter(TABLE) for x in t.iter()}
            h = 0.0
            for par in cell.iter():
                if par.tag not in (P, H) or id(par) in nested:
                    continue
                size = st.font_pt("paragraph", par.get(SNAME))
                n = len(text_of(par).strip())
                breaks = sum(1 for x in par.iter(q("text:line-break")))
                lines = max(1, math.ceil(n * EST_CHAR * size / w)) if w > 0 else 1
                h += (lines + breaks) * EST_LINE * size
            cs = cell.get(q("table:style-name"))
            pad = sum((length_pt(st.get("table-cell", cs, f"fo:padding-{side}"))
                       if st.get("table-cell", cs, f"fo:padding-{side}") is not None
                       else length_pt(st.get("table-cell", cs, "fo:padding"))) or 0.0 for side in ("top", "bottom"))
            pads.append(pad)
            best = max(best, h / rspan)
        rs = row.get(q("table:style-name"))
        fixed = max(length_pt(st.get("table-row", rs, "style:min-row-height")) or 0.0,
                    length_pt(st.get("table-row", rs, "style:row-height")) or 0.0)
        total += max(best + (min(pads) if pads else 0.0), fixed)
    return total


def check_doc(styles_xml: bytes, content_xml: bytes, exempt: bool = False) -> dict:
    st = Styles(styles_xml, content_xml)
    root = ET.fromstring(content_xml)
    breaches, uncaptioned = [], []
    n_tables = n_figs = 0
    block_h, block_w = text_block(styles_xml)
    heights = []                                       # (table, estimate pt, splittable, captioned label)
    # T3 (1.1.0): table text at most TABLE_MAX_PT, every table in the body
    if not exempt:
        body = root.find(q("office:body"))
        seen_p = set()
        for tab in body.iter(TABLE):
            tname = tab.get(q("table:name"))
            for cell in tab.iter(CELL):
                for par in cell.iter():
                    if par.tag not in (P, H) or id(par) in seen_p:
                        continue
                    seen_p.add(id(par))
                    pt = st.font_pt("paragraph", par.get(SNAME))
                    if pt > TABLE_MAX_PT + 0.05:
                        breaches.append(dict(kind="T3", what=f"table {tname}", style=par.get(SNAME), _el=par,
                                             _need="font9", detail=f"cell text at {pt:g} pt (at most {TABLE_MAX_PT:g})"))
                    for sp in par.iter(SPAN):
                        spt = st.span_pt(sp.get(SNAME), min(pt, TABLE_MAX_PT))
                        if spt is not None and spt > TABLE_MAX_PT + 0.05:
                            breaches.append(dict(kind="T3", what=f"table {tname}", style=sp.get(SNAME), _el=sp,
                                                 _need="font9span", detail=f"span at {spt:g} pt (at most {TABLE_MAX_PT:g})"))

    def pstyle(b):
        return b.get(SNAME)

    def kwn(b) -> bool:
        return st.get("paragraph", pstyle(b), "fo:keep-with-next") == "always"

    def ktog(b) -> bool:
        return st.get("paragraph", pstyle(b), "fo:keep-together") == "always"

    def short(t: str) -> str:
        return (t[:70] + "…") if len(t) > 70 else t

    def need_caption_together(cap, what):
        if not ktog(cap):
            breaches.append(dict(kind="C1", what=what, style=pstyle(cap), _el=cap, _need="ktog",
                                 detail=f"caption may split across a page (no fo:keep-together): {short(caption_text(cap))!r}"))

    # pass 1: every exhibit with its candidate caption above (j) and below (k), and the blocks between
    items = []                                        # (kind, block, blocks, i, j|None, k|None, label)
    for blocks in sequences(root):
        for i, b in enumerate(blocks):
            if b.tag == TABLE:
                n_tables += 1
                tname, tst = b.get(q("table:name")), b.get(q("table:style-name"))
                mb = st.get("table", tst, "style:may-break-between-rows")
                kt = st.get("table", tst, "fo:keep-together")
                j = i - 1
                while j >= 0 and is_empty(blocks[j]):
                    j -= 1
                k = i + 1
                while k < len(blocks) and is_empty(blocks[k]):
                    k += 1
                tc = lambda x: bool(caption_text(x)) and bool(TABLE_CAP.match(caption_text(x)))  # noqa: E731
                jj = j if j >= 0 and tc(blocks[j]) else None
                kk = k if k < len(blocks) and tc(blocks[k]) else None
                splittable = not st.exists("table", tst) or mb != "false" or (kt is not None and kt != "always")
                est = est_height_pt(b, st, block_w)
                capb = blocks[jj] if jj is not None else blocks[kk] if kk is not None else None
                label = CAP_LABEL.match(caption_text(capb)).group(1) if capb is not None else None
                tall = est > block_h and not exempt
                heights.append(dict(table=tname, est_pt=round(est), block_pt=round(block_h), splittable=splittable,
                                    caption=label))
                if splittable and not tall:
                    breaches.append(dict(kind="T1", what=f"table {tname}", style=tst, _el=b, _need="nosplit",
                                         detail=("no table style: may break between rows" if not st.exists("table", tst)
                                                 else f"may-break-between-rows={mb!r}" + (f", keep-together={kt!r}" if kt else ""))
                                         + ("" if exempt else f"; fits the {block_h:.0f} pt text block at 9 pt (lower bound {est:.0f} pt)")))
                elif tall and not splittable:
                    breaches.append(dict(kind="T4", what=f"table {tname}", style=tst, _el=b, _need="split", _label=label,
                                         detail=f"taller than the {block_h:.0f} pt text block even at 9 pt (lower bound "
                                                f"{est:.0f} pt): it breaks anyway, so it must split with repeated heading "
                                                f"rows{' and its caption' if label else ''}"))
                elif tall:
                    hr = b.find(HROWS)
                    hrows = list(hr.findall(ROW)) if hr is not None else []
                    if len(hrows) < (2 if label else 1):
                        breaches.append(dict(kind="T5", what=f"table {tname}", style=tst, _el=b, _need="split", _label=label,
                                             detail=f"splits but repeats {len(hrows)} header row(s); needs "
                                                    f"{'the caption row and ' if label else ''}its heading row(s)"))
                    elif label:
                        first = [c for c in hrows[0] if c.tag == CELL]
                        ncol = len(column_widths(b, st, block_w)) or 1
                        want = f"{label} (continued)"
                        got = text_of(first[0]).strip() if len(first) == 1 else None
                        if got != want or int(first[0].get(q("table:number-columns-spanned"), "1")) != ncol:
                            breaches.append(dict(kind="T6", what=f"table {tname}", style=tst, _el=b, _need="split",
                                                 _label=label, detail=f"splits but its first header row is not one cell "
                                                 f"across all {ncol} columns reading {want!r} (got {got!r})"))
                if jj is not None or kk is not None:
                    items.append(("table", b, blocks, i, jj, kk, f"table {tname}"))
                continue
            if b.tag not in (P, H):
                continue
            frames = top_frames(b)
            if not frames:
                continue
            if i > 0 and is_frame_only(blocks[i - 1]) and is_frame_only(b):
                continue                                # a later panel of a run already judged from its first
            n_figs += 1
            fname = frames[0].get(q("draw:name")) or "?"
            if any(f.find(".//" + TBOX) is not None and CAPTION.search(text_of(f.find(".//" + TBOX), False).strip())
                   for f in frames):
                continue                                # LibreOffice caption frame: frame and caption are one object
            own = text_of(b).strip()
            if own and CAPTION.match(own):
                if not ktog(b):
                    breaches.append(dict(kind="F1", what=f"frame {fname}", style=pstyle(b), _el=b, _need="ktog",
                                         detail=f"frame and caption share a paragraph without fo:keep-together: {short(own)!r}"))
                continue
            k = i + 1
            while k < len(blocks) and (is_empty(blocks[k]) or is_frame_only(blocks[k])):
                k += 1
            j = i - 1
            while j >= 0 and is_empty(blocks[j]):
                j -= 1
            fc = lambda x: bool(caption_text(x)) and not TABLE_CAP.match(caption_text(x))  # noqa: E731
            jj = j if (j >= 0 and not own and fc(blocks[j])) else None
            kk = k if (k < len(blocks) and fc(blocks[k])) else None
            if jj is None and kk is None:
                uncaptioned.append(fname)
                continue
            items.append(("figure", b, blocks, i, jj, kk, f"frame {fname}"))
    # the document's own convention, per kind: where the caption stands when only one side has one. A caption
    # between two exhibits is read by it (Paper M: tables captioned above, figures below; the report: below).
    conv = {}
    for kind in ("table", "figure"):
        above = sum(1 for it in items if it[0] == kind and it[4] is not None and it[5] is None)
        below = sum(1 for it in items if it[0] == kind and it[5] is not None and it[4] is None)
        conv[kind] = "above" if above > below else "below"
    # pass 2: judge each exhibit against its caption
    for kind, b, blocks, i, j, k, label in items:
        side = ("above" if j is not None else "below") if (j is None) != (k is None) else conv[kind]
        if side == "above":
            cap = blocks[j]
            label = f"{label} ({short(caption_text(cap))[:24]})"
            for x in blocks[j:i]:
                if not kwn(x):
                    breaches.append(dict(kind="T2" if kind == "table" else "F1", what=label, style=pstyle(x),
                                         _el=x, _need="kwn", detail=f"caption above does not keep with its {kind}" if x is cap
                                         else f"paragraph between caption and {kind} does not keep with next"))
        else:
            cap = blocks[k]
            label = f"{label} ({short(caption_text(cap))[:24]})"
            if kind == "table":
                if st.get("table", b.get(q("table:style-name")), "fo:keep-with-next") != "always":
                    breaches.append(dict(kind="T2", what=label, style=b.get(q("table:style-name")), _el=b, _need="tkwn",
                                         detail="table does not keep with its caption below (no fo:keep-with-next on the table style)"))
                chain = blocks[i + 1:k]
            else:
                chain = blocks[i:k]
            for x in chain:
                if not kwn(x):
                    breaches.append(dict(kind="T2" if kind == "table" else "F1", what=label, style=pstyle(x),
                                         _el=x, _need="kwn", detail="frame paragraph does not keep with its caption below" if x is b
                                         else f"paragraph between {kind} and caption does not keep with next"))
        need_caption_together(cap, label)
    return dict(tables=n_tables, figures=n_figs, breaches=breaches, uncaptioned=uncaptioned, heights=heights,
                block_pt=round(block_h, 1), exempt=exempt, _root=root)


# ------------------------------------------------------------------------------------------------ documents
def documents() -> tuple[list[Path], list[str]]:
    """The newest ODT of every family doc_tier.csv lists; and the families listed with none."""
    sys.path.insert(0, str(REPO / "tools"))
    import doc_tier
    import refresh_mirrors as rm
    _meta, rows = doc_tier.read_register()
    docs = [s for s, _d in rm.resolve() if doc_tier.family(s) in rows and s.exists()]
    have = {doc_tier.family(s) for s in docs}
    return docs, sorted(set(rows) - have)


def doc_tier_family(p: Path) -> str:
    import doc_tier
    return doc_tier.family(p)


def is_exempt(p: Path) -> bool:
    import doc_tier
    return doc_tier.family(p) in PENDING_HANDOVER


def run(paths: list[Path]) -> dict:
    out = {}
    for p in paths:
        with zipfile.ZipFile(p) as z:
            out[p] = check_doc(z.read("styles.xml"), z.read("content.xml"), exempt=is_exempt(p))
    return out


# ------------------------------------------------------------------------------------------------- selftest
_ST = (b'<office:document-styles xmlns:office="%s" xmlns:style="%s" xmlns:fo="%s"><office:styles>'
       b'<style:default-style style:family="paragraph"><style:text-properties fo:font-size="9pt"/></style:default-style>'
       b'<style:style style:name="Text_20_body" style:family="paragraph"/>'
       b'<style:style style:name="Big" style:family="paragraph"><style:text-properties fo:font-size="12pt"/></style:style>'
       b'<style:style style:name="Cap" style:family="paragraph" style:parent-style-name="Text_20_body">'
       b'<style:paragraph-properties fo:keep-with-next="always" fo:keep-together="always"/></style:style>'
       b'</office:styles></office:document-styles>') % (NS["office"].encode(), NS["style"].encode(), NS["fo"].encode())


def _doc(auto: str, body: str) -> bytes:
    hdr = " ".join(f'xmlns:{k}="{v}"' for k, v in NS.items())
    hdr += ' xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:svg="urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0"'
    return (f'<office:document-content {hdr}><office:automatic-styles>{auto}</office:automatic-styles>'
            f'<office:body><office:text>{body}</office:text></office:body></office:document-content>').encode()


def selftest() -> int:
    T_OK = ('<style:style style:name="T" style:family="table"><style:table-properties '
            'style:may-break-between-rows="false" fo:keep-with-next="always"/></style:style>')
    T_SPLIT = '<style:style style:name="T" style:family="table"><style:table-properties fo:keep-with-next="always"/></style:style>'
    T_NOKEEP = '<style:style style:name="T" style:family="table"><style:table-properties style:may-break-between-rows="false"/></style:style>'
    KEEP = ('<style:style style:name="K" style:family="paragraph" style:parent-style-name="Text_20_body">'
            '<style:paragraph-properties fo:keep-with-next="always"/></style:style>')
    TOG = ('<style:style style:name="G" style:family="paragraph" style:parent-style-name="Text_20_body">'
           '<style:paragraph-properties fo:keep-together="always"/></style:style>')
    TROW = '<table:table-row><table:table-cell><text:p>a row of the tall table</text:p></table:table-cell></table:table-row>'
    HEAD = '<table:table-row><table:table-cell><text:p>Heading</text:p></table:table-cell></table:table-row>'
    CONT = ('<table:table-row><table:table-cell table:number-columns-spanned="1"><text:p>Table 4 (continued)</text:p>'
            '</table:table-cell></table:table-row>')
    tall = '<table:table table:name="Z" table:style-name="T"><table:table-column/>' + TROW * 80 + '</table:table>'
    T_SPLITK = ('<style:style style:name="T" style:family="table"><style:table-properties fo:keep-with-next="always" '
                'style:may-break-between-rows="true"/></style:style>')
    tab = '<table:table table:name="X" table:style-name="T"><table:table-row><table:table-cell><text:p>1</text:p></table:table-cell></table:table-row></table:table>'
    fr = '<draw:frame draw:name="f1" text:anchor-type="as-char"><draw:image xlink:href="Pictures/a.png"/></draw:frame>'
    cases = [
        ("table, caption below, all kept", T_OK + TOG, tab + '<text:p text:style-name="G">Table 1. Data.</text:p>', []),
        ("table splittable", T_SPLIT + TOG, tab + '<text:p text:style-name="G">Table 1. Data.</text:p>', ["T1"]),
        ("table no style", TOG, tab.replace(' table:style-name="T"', "") + '<text:p text:style-name="G">Table 1. x</text:p>', ["T1", "T2"]),
        ("caption below, table not kept", T_NOKEEP + TOG, tab + '<text:p text:style-name="G">Table 1. Data.</text:p>', ["T2"]),
        ("caption above kept", T_NOKEEP, '<text:p text:style-name="Cap">Table 2: x</text:p>' + tab, []),
        ("caption above not kept", T_NOKEEP + TOG, '<text:p text:style-name="G">Table 2: x</text:p>' + tab, ["T2"]),
        ("caption above, not together", T_NOKEEP + KEEP, '<text:p text:style-name="K">Table 2: x</text:p>' + tab, ["C1"]),
        ("figure, frame kept, caption together", KEEP + TOG, f'<text:p text:style-name="K">{fr}</text:p><text:p text:style-name="G">Figure 3. y</text:p>', []),
        ("figure, frame not kept", TOG, f'<text:p text:style-name="Text_20_body">{fr}</text:p><text:p text:style-name="G">Figure 3. y</text:p>', ["F1"]),
        ("figure, caption above kept", "", f'<text:p text:style-name="Cap">Figure 3. y</text:p><text:p>{fr}</text:p>', []),
        ("figure, same paragraph, no keep-together", "", f'<text:p text:style-name="Text_20_body">{fr}Figure 4. z</text:p>', ["F1"]),
        ("figure, same paragraph, kept together", TOG, f'<text:p text:style-name="G">{fr}Figure 4. z</text:p>', []),
        ("figure uncaptioned", "", f'<text:p>{fr}</text:p><text:p>Body text.</text:p>', []),
        ("figure, two panels then caption", KEEP + TOG, f'<text:p text:style-name="K">{fr}</text:p><text:p text:style-name="Text_20_body">{fr}</text:p>'
         '<text:p text:style-name="G">Figure 5. two</text:p>', ["F1"]),
        ("Paper M order: caption above each of two tables", T_NOKEEP, '<text:p text:style-name="Cap">Table 1. a</text:p>' + tab
         + '<text:p text:style-name="Cap">Table 2. b</text:p>' + tab.replace('"X"', '"Y"'), []),
        ("body sentence after a table is not a caption", T_NOKEEP, tab + '<text:p>Table 3 shows the rest.</text:p>', []),
        # 1.1.0: T3-T6
        ("T3 cell text at 12 pt", T_NOKEEP, tab.replace("<text:p>1", '<text:p text:style-name="Big">1'), ["T3"]),
        ("T3 span at 10 pt", T_NOKEEP + '<style:style style:name="S10" style:family="text"><style:text-properties '
         'fo:font-size="10pt"/></style:style>', tab.replace("<text:p>1", '<text:p><text:span text:style-name="S10">1</text:span>'), ["T3"]),
        ("T4 tall table left unsplittable", T_NOKEEP, '<text:p text:style-name="Cap">Table 4. tall</text:p>' + tall, ["T4"]),
        ("T5/T6 tall table split, no header rows", T_SPLITK, '<text:p text:style-name="Cap">Table 4. tall</text:p>' + tall, ["T5"]),
        ("T6 tall table split, header rows, no caption row", T_SPLITK, '<text:p text:style-name="Cap">Table 4. tall</text:p>'
         + tall.replace(TROW, f"<table:table-header-rows>{HEAD}</table:table-header-rows>" + TROW, 1)
         .replace(HEAD + TROW, HEAD, 0), ["T5"]),
        ("tall table split, caption row and heading repeat", T_SPLITK, '<text:p text:style-name="Cap">Table 4. tall</text:p>'
         + tall.replace("<table:table-column/>", "<table:table-column/><table:table-header-rows>" + CONT + HEAD + "</table:table-header-rows>", 1), []),
        ("tall table split, wrong caption row", T_SPLITK, '<text:p text:style-name="Cap">Table 4. tall</text:p>'
         + tall.replace("<table:table-column/>", "<table:table-column/><table:table-header-rows>" + CONT.replace("4 (c", "5 (c") + HEAD + "</table:table-header-rows>", 1), ["T6"]),
        ("short table split", T_SPLITK, '<text:p text:style-name="Cap">Table 4. short</text:p>' + tab, ["T1"]),
    ]
    miss = 0
    for name, auto, body, want in cases:
        got = sorted(b["kind"] for b in check_doc(_ST, _doc(auto, body))["breaches"])
        if got != sorted(want):
            miss += 1
            print(f"  MISS {name}: want {sorted(want)}, got {got}")
    print(f"exhibit_split_lint selftest: {'OK' if not miss else 'FAIL'} — {len(cases) - miss} of {len(cases)} case(s)")
    return 1 if miss else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[1])
    ap.add_argument("--list", action="store_true", help="print every breach")
    ap.add_argument("--doc", help="one family (doc_tier family name)")
    ap.add_argument("--json", help="write the result as JSON to this path")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--tall", action="store_true", help="list every table's lower-bound height against the block")
    ap.add_argument("--check", action="store_true", help="the gate (the default)")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    docs, missing = documents()
    if a.doc:
        import doc_tier
        docs = [d for d in docs if doc_tier.family(d) == a.doc or d.stem == a.doc]
    if not docs:
        print("exhibit_split_lint: SKIP (inputs absent by design) — no document ODT in this checkout. Nothing was checked.")
        return 0
    res = run(docs)
    n_b = sum(len(r["breaches"]) for r in res.values())
    for p, r in res.items():
        kinds = {}
        for b in r["breaches"]:
            kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
        verdict = "ok    " if not r["breaches"] else "BREACH"
        print(f"  {verdict} {p.name}: {r['tables']} table(s), {r['figures']} figure(s)"
              + (f"; {len(r['breaches'])} breach(es) " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) if r["breaches"] else "")
              + (f"; {len(r['uncaptioned'])} uncaptioned frame(s)" if r["uncaptioned"] else ""))
        if r.get("exempt"):
            print(f"           (T3-T6 exempt: pending handover to {PENDING_HANDOVER[doc_tier_family(p)]})")
        if a.tall:
            for t in r["heights"]:
                if t["est_pt"] > 0.6 * t["block_pt"] or t["splittable"]:
                    print(f"           {t['table']}: lower bound {t['est_pt']} pt of {t['block_pt']} pt"
                          f"{' SPLITTABLE' if t['splittable'] else ''} caption={t['caption']}")
        if a.list:
            for b in r["breaches"]:
                print(f"           {b['kind']} {b['what']} [style {b['style']}]: {b['detail']}")
    for fam in missing:
        print(f"  skip   {fam}: listed in tools/doc_tier.csv, no current ODT resolved (retired or absent)")
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps({str(p.relative_to(REPO)): dict({k: v for k, v in r.items() if not k.startswith("_")},
                                                                      breaches=[{k: v for k, v in b.items() if not k.startswith("_")} for b in r["breaches"]])
                                            for p, r in res.items()}, indent=1), encoding="utf-8")
    if n_b:
        print(f"\nexhibit_split_lint: FAIL - {n_b} breach(es) of D-390 in {sum(1 for r in res.values() if r['breaches'])} "
              f"of {len(res)} document(s) (a table or figure can break across a page or leave its caption); --list names them")
        return 1
    print(f"\nexhibit_split_lint: OK - {sum(r['tables'] for r in res.values())} table(s) and "
          f"{sum(r['figures'] for r in res.values())} figure(s) in {len(res)} document(s): none can split or lose its caption")
    return 0


if __name__ == "__main__":
    sys.exit(main())
