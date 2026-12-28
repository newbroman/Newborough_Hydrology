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

__version__ = "1.0.0"  # 2026-12-28 (changelog 2026-12-28h; D-390; Martin: "the no split rule applies to every document"). First issue.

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


def check_doc(styles_xml: bytes, content_xml: bytes) -> dict:
    st = Styles(styles_xml, content_xml)
    root = ET.fromstring(content_xml)
    breaches, uncaptioned = [], []
    n_tables = n_figs = 0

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
                if not st.exists("table", tst):
                    breaches.append(dict(kind="T1", what=f"table {tname}", style=tst, _el=b, _need="nosplit",
                                         detail="no table style: may break between rows"))
                elif mb != "false" or (kt is not None and kt != "always"):
                    breaches.append(dict(kind="T1", what=f"table {tname}", style=tst, _el=b, _need="nosplit",
                                         detail=f"may-break-between-rows={mb!r}" + (f", keep-together={kt!r}" if kt else "")))
                j = i - 1
                while j >= 0 and is_empty(blocks[j]):
                    j -= 1
                k = i + 1
                while k < len(blocks) and is_empty(blocks[k]):
                    k += 1
                tc = lambda x: bool(caption_text(x)) and bool(TABLE_CAP.match(caption_text(x)))  # noqa: E731
                jj = j if j >= 0 and tc(blocks[j]) else None
                kk = k if k < len(blocks) and tc(blocks[k]) else None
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
    return dict(tables=n_tables, figures=n_figs, breaches=breaches, uncaptioned=uncaptioned, _root=root)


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


def run(paths: list[Path]) -> dict:
    out = {}
    for p in paths:
        with zipfile.ZipFile(p) as z:
            out[p] = check_doc(z.read("styles.xml"), z.read("content.xml"))
    return out


# ------------------------------------------------------------------------------------------------- selftest
_ST = (b'<office:document-styles xmlns:office="%s" xmlns:style="%s" xmlns:fo="%s"><office:styles>'
       b'<style:style style:name="Text_20_body" style:family="paragraph"/>'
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
