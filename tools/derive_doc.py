#!/usr/bin/env python3
"""
derive_doc.py — a document DERIVED from another by a recipe, rebuilt from it, and checked against it.

WHY THIS EXISTS

  D-386 (2026-12-26): Paper M goes to the Journal of Hydrology, and a JHRS version is held ready. Martin: "prepare both
  a jhrs and a joh version". Two hand-edited families would drift apart the first time a number or a sentence was
  corrected in one of them. The corpus has been here before: the Paper 1 -> Paper U split (D-380) was a raw splice by
  block INDEX, run once, and nothing re-ran it. A version that must carry every later fix needs the same splice keyed
  by CONTENT and re-run on every source version, with a gate that says when the source has moved under it.

  So the full line (Paper M) stays the only place prose is written, and the derived family (PaperM_JoH) is BUILT:
  its ODT is the source's content.xml with an ordered list of operations applied. Only the operations are its own.

  * A fix in a paragraph the recipe does not touch flows into the next build by itself.
  * A number flows by itself: the build copies the source's whole content.xml, field declarations included, and recipe
    text names fields as {name}, whose XML the build copies from the source. No derived family declares a field of its
    own, so no number_fields row is ever needed for one. A name the source does not declare is refused.
  * A fix in a paragraph the recipe REPLACES cannot flow: the replacement was approved against the old wording. That is
    the one place a fix could be lost silently, so --check FAILS there and names the card to re-approve.

THE RECIPE  tools/derived/<family>.json

  {"family": "PaperM_JoH", "source": "docs/papers/paper_M/PaperM_v*.odt", "out_dir": "docs/papers/paper_M",
   "decision": "D-386", "styles": {"italic": "T2"},
   "ops": [ {"id": "front-title", "op": "front", "anchor": "Forecasting a dune", "sha": "1a2b3c4d5e6f",
             "text": "New title", "approved": "Martin 2026-12-26"}, ... ]}

  Every op names a source block (a top-level paragraph, heading, list or table) by `anchor`, the opening words of its
  plain text, and pins it by `sha`, the first 12 hex digits of SHA-1 over that plain text with each field written
  {name} and whitespace collapsed. A field's VALUE is not in the hash, so a number moving in Paper M never trips it;
  a word moving does. The anchor must match exactly one block of the current source.

    op        what it does                                          keys
    replace   the block's content becomes `text` (its element and    anchor, sha, text
              style are kept)
    front     a replace that must lie before the first level-1       anchor, sha, text
              heading: title, abstract, keywords, highlights
    drop      removes the block                                      anchor, sha
    move      moves the block (with `take_before` / `take_after`     anchor, sha, after: {anchor, sha}
              neighbours: a figure frame and its caption) to after
              another block
    insert    a new block after an anchor: style, text, and          after: {anchor, sha}, style, text
              optionally "heading": <outline level>
    a list    replace on a bulleted list takes "items" (one markup    replace: anchor, sha, items
              string per item) instead of "text": the list's style    insert: after, list_style, style, items
              and its first item's paragraph style are kept; insert
              with "items" makes a new list (list_style; style is
              the items' paragraph style)
    picture   a figure's image swapped for another file (1.2.0;     anchor, sha (the CAPTION), image,
              1.3.0): the source picture is the one image of the    source_output, member_sha
              frame in the block straight before the caption,       (member: information only)
              found by STRUCTURE, never by member name; its bytes
              must equal the pipeline output Paper M's figure is
              drawn from (source_output, read now) or the pinned
              state (member_sha); the image is read fresh from
              its output at build time and becomes a new member,
              the frame's height follows its aspect
    renumber  typed "Figure N" / "Table N" (singular and plural      kind, map {"13": "C1", "14": "13"}
              lists), applied once, simultaneously, after the
              structural ops
    entry     (1.4.0) a counted literal substitution in styles.xml   entry, old, new, count (default 1)
              or meta.xml, which a build otherwise copies from the
              source: the footer's short title, dc:title. `old`
              must occur exactly `count` times in the source's
              entry, or the op refuses; the derive_doc stamp is
              never a target

  `text` is markup: plain text, {name} for a source field, *x* for italic and **x** for bold when the recipe names
  an italic or a bold style.
  Anchors are resolved against the SOURCE, all of them before any op is applied, so ops never depend on each other's
  order except where two insert after one anchor (they keep recipe order).

THE DERIVED ODT

  <out_dir>/<family>_v1_N.odt, its own version sequence (field_sync and doc_version_sync may bump it like any versioned
  document). meta.xml carries a meta:user-defined "derive_doc" stamp: the base ODT's name, the recipe's SHA-1, and
  the SHA-1 of the content.xml as built with every field value masked. A field_sync write therefore never reads as a
  hand edit; a changed word does.

WHAT --check DOES  (a check_all section, "derived documents")

  1. every op's anchor is found exactly once in the CURRENT source and its sha still matches     FAILS, naming the op
  2. every {name} in recipe text is declared by the source; front ops lie before section 1        FAILS
  3. the derived ODT on disk carries the stamp, and its masked content.xml equals the stamp       FAILS (a hand edit:
                                                                                                  put it in the recipe)
  4. staleness: base older than the current source, or the recipe changed since the build        NOTE; FAILS with
     (1.3.0) or a picture op's image redrawn since the build, or the source's figure on its         --strict (the
     pinned state while its source_output has been redrawn (re-embed it in the source)              submission step)
  5. (1.2.0) a picture in the derived ODT that is not the one built                               FAILS (a hand edit)
  6. (1.4.0) an entry op's part (styles.xml, meta.xml less the stamp) in the derived ODT is not    FAILS (a hand edit)
     the source's part with the recipe's entry ops applied, when built from the current source
  A checkout with neither the source nor the derived ODT (the public clone) SKIPs.

  Not here, on purpose: the trim's word count. The Journal of Hydrology sets no length for a research article
  (D-386 plan, Addendum), so the count is a planning number, not a gate.

WRITING  --build writes the next version through odt_edit (REASON "derive_doc", the four guards, the write journal),
  then stamps meta.xml through odt_edit.edit_entries, then reads every replaced or inserted text back from headless
  LibreOffice (CLAUDE.md §3). odt_edit refuses a prose write to a family that has a recipe from any other caller
  (odt_edit 1.15.0): an edit made by hand would be overwritten by the next build.

Usage:
    python3 tools/derive_doc.py --check [--strict]          # every recipe in tools/derived/
    python3 tools/derive_doc.py --build PaperM_JoH          # write the next version from the current source
    python3 tools/derive_doc.py --build PaperM_JoH --base <odt> --out <odt>   # scratch builds (demonstrations)
    python3 tools/derive_doc.py --check --source <odt> --derived <odt>        # check a scratch pair
    python3 tools/derive_doc.py --show PaperM_JoH "Forecasting a dune"        # a block's anchor and sha, for a card
    python3 tools/derive_doc.py --pin PaperM_JoH front-title                  # re-pin an op's sha after re-approval
    python3 tools/derive_doc.py --selftest
"""
from __future__ import annotations

__version__ = "1.4.0"  # 2026-12-28 (changelog 2026-12-28j, item 12; Martin 2026-12-28: "yes, change the footer and title to Paper M's own"): op "entry" - a counted literal substitution in styles.xml or meta.xml, the parts a build copies whole from the source. WHY: Paper M v1_174 took its own title in its footer (styles.xml) and dc:title (meta.xml), and every JoH build copied both, so the JoH could not keep its own title. The op refuses unless `old` occurs exactly `count` times in the source's part (resolve, so --check fails on it as on a moved anchor) and never touches the derive_doc stamp; --build applies the entry ops through odt_edit.edit_entries before stamping; --check fails when a derived part, built from the current source, is not the source's part with the ops applied (the stamp masked). Self-test cases added. Was "1.3.0"  # 2026-12-27 (changelog 2026-12-27f; Martin 2026-12-27: "build the tool so that the JoH figure is updated with changes in paper M"): the picture op no longer pins the source picture's member NAME or, alone, its bytes. WHY: the member name changes with every Paper M version (NRG_v1_144_... -> NRG_v1_145_...) and the bytes with every legitimate redraw, so each re-embed in Paper M needed a hand edit of the recipe and a --pin (2026-12-27e did both). Now (1) the source picture is found by STRUCTURE, the one image of the frame in the block straight before the anchored, sha-pinned caption; `member` is information only and never compared. (2) The op names `source_output`, the pipeline file Paper M's figure is drawn from: the op ACCEPTS when Paper M's embedded picture is byte-identical to that file as it is now (Paper M is current with the pipeline, and the replacement drawn by the same run is used), or to the pinned state (member_sha; --check notes that Paper M is behind its output, failing with --strict); it REFUSES, saying so, when it matches neither - a hand-swapped or stale picture in Paper M. The caption anchor/sha check is unchanged, and the replacement image is read fresh from its output path at build time. (3) --check: the derived ODT's picture not the one built FAILS (a hand edit, as 1.2.0); the replacement redrawn since the build is stale (a note, FAIL with --strict), as a text op's moved source is. --pin re-pins member_sha from the picture found by structure. Self-test cases added: a pipeline redraw with a Paper M re-embed passes with no re-pin, a hand-swapped Paper M picture is refused, the pinned state is accepted and noted, a hand-swapped derived picture fails, a redrawn replacement is stale. Was "1.2.0"  # 2026-12-27 (changelog 2026-12-27c; Martin 2026-12-27: Figure 15 site-free in the JoH version): op "picture" - a figure's image swapped for another pipeline output. Pinned three ways, so a change in the source underneath refuses as the text ops do: the caption block by anchor and sha, the frame in the block straight before it, and the source picture's own bytes (member_sha, SHA-1 over the member). The derived ODT gets the image as a NEW member (Pictures/<family>_<id><ext>), the frame's href pointed at it and its height set to the image's aspect at the frame's width; the stamp records each picture's SHA-1, --check fails when the derived member no longer matches it and notes staleness when the image on disk has been redrawn since the build. Self-test cases added. Was "1.1.0"  # 2026-12-26 (changelog 2026-12-26j): lists - replace a bulleted list item by item, insert a new one
#   ("items"); the Highlights of PaperM_JoH are a list. **bold** markup (styles.bold), for a run-in label such as Keywords:.
# 1.0.0  # Hollingham (2026) — 2026-12-26 (D-386; changelog 2026-12-26i; Martin: "Build the tool now").
#   First issue: recipe ops replace / front / drop / move / insert / renumber, content-anchored and sha-pinned;
#   fields copied from the source at build time; --check (drift, hand edit, staleness, --strict); --show, --pin;
#   the meta.xml stamp; LibreOffice read-back after --build; --selftest on fixed text.

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RECIPES = REPO / "tools" / "derived"
STAMP_NAME = "derive_doc"
OPS = ("replace", "front", "drop", "move", "insert", "renumber", "picture", "entry")
ENTRIES = ("styles.xml", "meta.xml")   # 1.4.0: the parts an entry op may change
ANCHORED = ("replace", "front", "drop", "move", "picture")
BLOCK_TAGS = ("text:p", "text:h", "text:list", "table:table", "text:section")

TAG = re.compile(r"<[^>]+>")
FIELD_GET = re.compile(r'<text:user-field-get\b[^>]*\btext:name="([^"]+)"[^>]*>(.*?)</text:user-field-get>', re.S)
FIELD_DECL = re.compile(r'<text:user-field-decl\b[^>]*\btext:name="([^"]+)"[^>]*/>')
MARKUP = re.compile(r"(\{[A-Za-z0-9_]+\}|\*\*[^*\n]+\*\*|\*[^*\n]+\*)")


class Refusal(Exception):
    """A recipe that cannot be applied to this source, with the reason a person can act on."""


# ── the source, as blocks ─────────────────────────────────────────────────────────────────────────────────────────────
def split_body(content: str) -> tuple[str, list[str], str]:
    """(head, top-level blocks of office:text, tail). ''.join of the three is the content.xml, byte for byte."""
    m = re.search(r"<office:text\b[^>]*>", content)
    b0, b1 = m.end(), content.index("</office:text>")
    body, blocks, depth, start = content[b0:b1], [], 0, 0
    for t in TAG.finditer(body):
        tok = t.group(0)
        if tok.startswith("</"):
            depth -= 1
            if depth == 0:
                blocks.append(body[start:t.end()]); start = t.end()
        elif tok.endswith("/>") or tok.startswith("<?") or tok.startswith("<!"):
            if depth == 0:
                blocks.append(body[start:t.end()]); start = t.end()
        else:
            depth += 1
    if start < len(body):
        blocks.append(body[start:])
    assert "".join(blocks) == body, "block split does not round-trip"
    return content[:b0], blocks, content[b1:]


def block_tag(xml: str) -> str:
    m = re.match(r"\s*<([a-z]+:[a-z-]+)", xml)
    return m.group(1) if m else ""


def plain(xml: str) -> str:
    """A block's text as an anchor sees it: fields as {name}, values left out, whitespace collapsed."""
    t = FIELD_GET.sub(lambda m: "{" + m.group(1) + "}", xml)
    t = re.sub(r'<text:s\b[^>]*text:c="(\d+)"[^>]*/>', lambda m: " " * int(m.group(1)), t)
    t = re.sub(r"<text:(s|tab|line-break)\b[^>]*/>", " ", t)
    t = re.sub(r"</text:(p|h)>", " ", t)
    t = html.unescape(TAG.sub("", t))
    return re.sub(r"\s+", " ", t).strip()


def sha12(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:12]


def find(blocks: list[str], anchor: str, where: str) -> int:
    """The one block whose plain text starts with `anchor`; a Refusal naming the op otherwise."""
    if not anchor or not anchor.strip():
        raise Refusal(f"{where}: empty anchor")
    hits = [i for i, b in enumerate(blocks) if block_tag(b) in BLOCK_TAGS and plain(b).startswith(anchor)]
    if len(hits) != 1:
        raise Refusal(f"{where}: anchor {anchor[:60]!r} matches {len(hits)} block(s) of the source, not 1"
                      + (" - the paragraph has gone or been reworded; find it and re-approve the card" if not hits
                         else " - lengthen the anchor"))
    return hits[0]


def pinned(blocks: list[str], anchor: str, sha: str, where: str) -> int:
    i = find(blocks, anchor, where)
    now = sha12(plain(blocks[i]))
    if sha != now:
        fam, _, op_id = where.partition(" op ")
        raise Refusal(f"{where}: the source changed this paragraph since the card was approved (sha {sha}, now {now});"
                      f" re-approve the card, then `derive_doc.py --pin {fam} {op_id.split(' ')[0]}`")
    return i


# ── pictures (1.2.0) ──────────────────────────────────────────────────────────────────────────────────────────────────
FRAME_IMG = re.compile(r'(<draw:frame\b[^>]*>)\s*<draw:image\b[^>]*?xlink:href="([^"]+)"', re.S)


def sha12_bytes(b: bytes) -> str:
    return hashlib.sha1(b).hexdigest()[:12]


def picture_member(op: dict) -> str:
    return f"Pictures/{op['_family']}_{op['id']}{Path(op['image']).suffix.lower()}"


def _png_jpeg_size(blob: bytes):
    if blob[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(blob[16:20], "big"), int.from_bytes(blob[20:24], "big")
    if blob[:2] == b"\xff\xd8":
        i = 2
        while i < len(blob) - 9:
            if blob[i] != 0xFF:
                i += 1; continue
            m = blob[i + 1]
            if m in (0xC0, 0xC1, 0xC2):
                return int.from_bytes(blob[i + 7:i + 9], "big"), int.from_bytes(blob[i + 5:i + 7], "big")
            i += 2 + int.from_bytes(blob[i + 2:i + 4], "big")
    return None


def source_member(blocks: list[str], i: int, where: str) -> str:
    """1.3.0: the source picture found by STRUCTURE - the one image of the frame in the block straight before caption
    block i. Its member name (it changes with every source version) is never pinned."""
    if i == 0:
        raise Refusal(f"{where}: no block before the caption to hold the frame")
    hits = [h for _f, h in FRAME_IMG.findall(blocks[i - 1])]
    if len(hits) != 1:
        raise Refusal(f"{where}: the block before the caption shows {hits or 'no picture'}, not one picture - the "
                      f"source figure has moved; re-approve the card")
    return hits[0]


def picture_check(blocks: list[str], i: int, op: dict, pictures: dict, where: str) -> str:
    """The source picture (found by structure, source_member) must be byte-identical to the op's source_output as it
    is NOW - the source is current with the pipeline - or to the pinned state, member_sha. Returns "current" or
    "pinned"; raises Refusal otherwise (a hand-swapped or stale picture in the source), and when op['image'] is not a
    readable PNG or JPEG. 1.3.0; 1.2.0 pinned the member's name and its sha alone."""
    for k in ("image", "source_output"):
        if not op.get(k):
            raise Refusal(f"{where}: a picture op needs {k}")
    member = source_member(blocks, i, where)
    blob = pictures.get(member)
    if blob is None:
        raise Refusal(f"{where}: {member} is not in the source archive")
    have = sha12_bytes(blob)
    out = REPO / op["source_output"]
    cur = sha12_bytes(out.read_bytes()) if out.exists() else None
    if have == cur:
        state = "current"
    elif have == op.get("member_sha"):
        state = "pinned"
    else:
        raise Refusal(f"{where}: the source's picture {member} (sha {have}) is neither the current "
                      f"{op['source_output']} ({cur or 'missing'}) nor the pinned state ({op.get('member_sha') or 'none'})"
                      f" - a hand-swapped or stale picture in the source; re-embed {op['source_output']} there, or "
                      f"re-approve the card and `derive_doc.py --pin`")
    img = REPO / op["image"]
    if not img.exists():
        raise Refusal(f"{where}: no image {op['image']}")
    if _png_jpeg_size(img.read_bytes()) is None:
        raise Refusal(f"{where}: {op['image']} is not a PNG or JPEG whose size can be read")
    return state


def reframe(block: str, new_member: str, size: tuple[int, int], where: str) -> str:
    """The frame's href pointed at new_member, its height set to the image's aspect at the frame's own width.
    1.3.0: the member replaced is the frame's own image (found by structure), not a name from the recipe."""
    m = FRAME_IMG.search(block)
    member = m.group(2)
    frame = m.group(1)
    wm = re.search(r'svg:width="([\d.]+)(cm|in|mm|pt)"', frame)
    hm = re.search(r'svg:height="([\d.]+)(cm|in|mm|pt)"', frame)
    if not (wm and hm and wm.group(2) == hm.group(2)):
        raise Refusal(f"{where}: the frame's size could not be read")
    h_new = float(wm.group(1)) * size[1] / size[0]
    frame_new = frame.replace(hm.group(0), f'svg:height="{h_new:.2f}{hm.group(2)}"')
    out = block.replace(frame, frame_new, 1)
    if out.count(f'xlink:href="{member}"') != 1:
        raise Refusal(f"{where}: {member} is not referenced once in its block")
    return out.replace(f'xlink:href="{member}"', f'xlink:href="{new_member}"')


# ── markup ────────────────────────────────────────────────────────────────────────────────────────────────────────────
def field_xml(content: str) -> dict[str, str]:
    """name -> the XML a recipe's {name} becomes: the source's own first instance, or one built from its declaration."""
    out = {}
    for m in FIELD_DECL.finditer(content):
        v = re.search(r'office:string-value="([^"]*)"', m.group(0))
        out[m.group(1)] = f'<text:user-field-get text:name="{m.group(1)}">{v.group(1) if v else ""}</text:user-field-get>'
    for m in FIELD_GET.finditer(content):
        if m.group(1) in out and not out[m.group(1)].startswith("@"):
            out[m.group(1)] = "@" + m.group(0)          # an instance in use beats one built from the declaration
    return {k: v.lstrip("@") for k, v in out.items()}


def render(text: str, fields: dict[str, str], styles: dict, where: str) -> str:
    out = []
    for tok in MARKUP.split(text):
        if not tok:
            continue
        if tok.startswith("{") and tok.endswith("}"):
            name = tok[1:-1]
            if name not in fields:
                raise Refusal(f"{where}: field {{{name}}} is not declared in the source; a derived document declares "
                              f"no field of its own - add it to the source first")
            out.append(fields[name])
        elif tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            if not styles.get("bold"):
                raise Refusal(f"{where}: **bold** markup, but the recipe names no bold style")
            out.append(f'<text:span text:style-name="{styles["bold"]}">{html.escape(tok[2:-2], quote=False)}'
                       f'</text:span>')
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            if not styles.get("italic"):
                raise Refusal(f"{where}: *italic* markup, but the recipe names no italic style")
            out.append(f'<text:span text:style-name="{styles["italic"]}">{html.escape(tok[1:-1], quote=False)}'
                       f'</text:span>')
        else:
            out.append(html.escape(tok, quote=False))
    return "".join(out)


INLINE_OK = re.compile(r"</?(text:span|text:user-field-get|text:s|text:soft-page-break|text:tab|text:line-break)\b")


def texts_of(op: dict) -> list[str]:
    """The markup strings an op writes: its items (a list) or its text."""
    if "items" in op:
        if not op["items"] or not all(isinstance(t, str) and t.strip() for t in op["items"]):
            raise Refusal(f"op {op.get('id')}: items must be a non-empty list of non-empty strings")
        return list(op["items"])
    return [op["text"]]


def list_xml(list_style: str, item_style: str, inners: list[str]) -> str:
    st, ist = html.escape(list_style, quote=True), html.escape(item_style, quote=True)
    return (f'<text:list text:style-name="{st}">'
            + "".join(f'<text:list-item><text:p text:style-name="{ist}">{x}</text:p></text:list-item>' for x in inners)
            + "</text:list>")


def replace_list(xml: str, inners: list[str], where: str) -> str:
    """A bulleted list rewritten item by item: its own list style and its first item's paragraph style are kept."""
    if block_tag(xml) != "text:list":
        raise Refusal(f"{where}: items replace a list, not {block_tag(xml)}")
    ls = re.match(r'\s*<text:list\b[^>]*text:style-name="([^"]+)"', xml)
    ps = re.search(r'<text:list-item>\s*<text:p\b[^>]*text:style-name="([^"]+)"', xml)
    if not ls or not ps:
        raise Refusal(f"{where}: the list has no style or no paragraph items")
    inner = re.sub(r"</?text:(list|list-item|p)\b[^>]*>", "", xml)
    for t in TAG.finditer(inner):
        if not INLINE_OK.match(t.group(0)):
            raise Refusal(f"{where}: the list holds {t.group(0)[:40]!r}; replace would lose it")
    return list_xml(html.unescape(ls.group(1)), html.unescape(ps.group(1)), inners)


def replace_content(xml: str, inner: str, where: str) -> str:
    """Keep the block's own element and style; refuse a block whose content is more than text, fields and spans."""
    tag = block_tag(xml)
    if tag not in ("text:p", "text:h"):
        raise Refusal(f"{where}: replace works on a paragraph or heading, not {tag}")
    m = re.match(r"(\s*<%s\b[^>]*>)(.*)(</%s>)\s*$" % (tag, tag), xml, re.S)
    if not m:
        raise Refusal(f"{where}: an empty paragraph cannot be anchored")
    for t in TAG.finditer(m.group(2)):
        if not INLINE_OK.match(t.group(0)):
            raise Refusal(f"{where}: the block holds {t.group(0)[:40]!r} (a frame, note or bookmark); "
                          f"replace would lose it - drop and insert instead")
    return m.group(1) + inner + m.group(3)


# ── renumbering ───────────────────────────────────────────────────────────────────────────────────────────────────────
def renumber_text(body: str, kind: str, mapping: dict[str, str]) -> tuple[str, int]:
    """Typed references and captions, outside tags only; plural lists ('Figures 4, 5 and 10', '13–14') item by item."""
    word = {"figure": r"Fig(?:ure)?s?\.?", "table": r"Tables?"}[kind]
    rx = re.compile(r"\b(%s)([ \u00a0])((?:\d+[a-z]?)(?:(?:,\s*|\s+and\s+|\s*[–-]\s*)\d+[a-z]?)*)(?![0-9])" % word)
    n = 0

    def nums(m):
        nonlocal n
        def one(x):
            nonlocal n
            d, suf = re.match(r"(\d+)([a-z]?)", x.group(0)).groups()
            if d in mapping:
                n += 1
                return mapping[d] + suf
            return x.group(0)
        return m.group(1) + m.group(2) + re.sub(r"\d+[a-z]?", one, m.group(3))

    parts = re.split(r"(<[^>]+>)", body)
    for k in range(0, len(parts), 2):
        parts[k] = rx.sub(nums, parts[k])
    return "".join(parts), n


# ── the build ─────────────────────────────────────────────────────────────────────────────────────────────────────────
def first_section(blocks: list[str]) -> int:
    for i, b in enumerate(blocks):
        if block_tag(b) == "text:h" and re.search(r'text:outline-level="1"', b) and re.match(r"\d", plain(b)):
            return i
    return len(blocks)


def entry_subs(op: dict, where: str) -> tuple[str, str, int]:
    """1.4.0: an entry op as (old, new, count), refused when malformed."""
    if op.get("entry") not in ENTRIES:
        raise Refusal(f"{where}: entry must be one of {', '.join(ENTRIES)}, not {op.get('entry')!r}")
    old, new, n = op.get("old"), op.get("new"), op.get("count", 1)
    if not isinstance(old, str) or not old or not isinstance(new, str) or old == new:
        raise Refusal(f"{where}: an entry op needs a non-empty `old` and a different `new`")
    if not isinstance(n, int) or n < 1:
        raise Refusal(f"{where}: count must be a positive integer")
    if f'meta:name="{STAMP_NAME}"' in old + new:
        raise Refusal(f"{where}: the derive_doc stamp is not an entry op's target")
    return old, new, n


def entry_check(op: dict, entries: dict, where: str) -> None:
    old, _new, n = entry_subs(op, where)
    got = entries.get(op["entry"], "").count(old)
    if got != n:
        raise Refusal(f"{where}: the source's {op['entry']} holds {old[:60]!r} {got}x, the op expects {n}x "
                      f"- the source changed under the card; re-approve it")


def apply_entries(recipe: dict, entries: dict) -> dict:
    """The source's parts with every entry op applied (only the parts an op names)."""
    out = {}
    for op in recipe["ops"]:
        if op.get("op") == "entry":
            old, new, _n = entry_subs(op, op.get("id", "entry"))
            out[op["entry"]] = out.get(op["entry"], entries[op["entry"]]).replace(old, new)
    return out


def unstamped(meta: str) -> str:
    return re.sub(r'<meta:user-defined meta:name="%s"[^>]*>[^<]*</meta:user-defined>' % STAMP_NAME, "", meta)


def read_entries(odt: Path) -> dict:
    with zipfile.ZipFile(odt) as z:
        return {n: z.read(n).decode("utf-8") for n in ENTRIES if n in z.namelist()}


def resolve(recipe: dict, content: str, pictures: dict | None = None, notes: list | None = None,
            entries: dict | None = None) -> list[str]:
    """Every check that needs only the source and the recipe. Returns the faults, one per op, naming it.
    pictures: the source archive's Pictures/ members (name -> bytes), needed by picture ops (1.2.0).
    notes (1.3.0): if given, collects what is not a fault - a source picture accepted on its pinned state only."""
    _, blocks, _ = split_body(content)
    fields, styles, faults = field_xml(content), recipe.get("styles", {}), []
    fam, top = recipe["family"], first_section(blocks)
    seen = set()
    for k, op in enumerate(recipe["ops"]):
        where = f"{fam} op {op.get('id') or k}"
        try:
            if op.get("id") in seen or not op.get("id"):
                raise Refusal(f"{where}: every op needs a unique id (it names the card)")
            seen.add(op["id"])
            kind = op.get("op")
            if kind not in OPS:
                raise Refusal(f"{where}: unknown op {kind!r}")
            if kind in ANCHORED:
                i = pinned(blocks, op["anchor"], op["sha"], where)
                if kind == "front" and i >= top:
                    raise Refusal(f"{where}: a front op must lie before the first numbered section")
                if kind == "picture":
                    if picture_check(blocks, i, op, pictures or {}, where) == "pinned" and notes is not None:
                        notes.append(f"{where}: the source's picture is the pinned state, not the current "
                                     f"{op['source_output']} - re-embed it in the source")
            if kind in ("move", "insert"):
                pinned(blocks, op["after"]["anchor"], op["after"]["sha"], where + " (after)")
            if kind in ("replace", "front", "insert"):
                for t in texts_of(op):
                    render(t, fields, styles, where)
                if kind == "insert" and "items" in op and not op.get("list_style"):
                    raise Refusal(f"{where}: an inserted list needs list_style")
            if kind == "entry":                          # 1.4.0: counted against the source's part when given
                if entries is None:
                    entry_subs(op, where)
                else:
                    entry_check(op, entries, where)
            if kind == "renumber" and op.get("kind") not in ("figure", "table"):
                raise Refusal(f"{where}: renumber kind must be figure or table")
        except KeyError as e:
            faults.append(f"{where}: missing key {e}")
        except Refusal as e:
            faults.append(str(e))
    return faults


def build_content(recipe: dict, content: str, pictures: dict | None = None,
                  entries: dict | None = None) -> tuple[str, list[str]]:
    """(the derived content.xml, the plain texts the read-back must find). Raises Refusal on the first fault.
    1.2.0: a picture op repoints its frame here; the caller adds the image under picture_member(op)."""
    faults = resolve(recipe, content, pictures, entries=entries)
    if faults:
        raise Refusal("\n  ".join(faults))
    head, blocks, tail = split_body(content)
    fields, styles = field_xml(content), recipe.get("styles", {})
    slots = [[b] for b in blocks]                    # slot i: source block i (or None) and what attaches after it
    expect, renumbers = [], []
    for k, op in enumerate(recipe["ops"]):
        where = f"{recipe['family']} op {op['id']}"
        kind = op["op"]
        if kind == "renumber":
            renumbers.append(op); continue
        if kind == "entry":                              # 1.4.0: applied to styles.xml / meta.xml by cmd_build
            continue
        if kind in ANCHORED:
            i = find(blocks, op["anchor"], where)
        if kind in ("replace", "front"):
            if slots[i][0] is None:
                raise Refusal(f"{where}: the block was already dropped or moved")
            if "items" in op:
                slots[i][0] = replace_list(slots[i][0], [render(t, fields, styles, where) for t in op["items"]], where)
            else:
                slots[i][0] = replace_content(slots[i][0], render(op["text"], fields, styles, where), where)
            expect += texts_of(op)
        elif kind == "drop":
            slots[i][0] = None
        elif kind == "picture":
            if slots[i - 1][0] is None:
                raise Refusal(f"{where}: the frame's block was already dropped or moved")
            size = _png_jpeg_size((REPO / op["image"]).read_bytes())
            slots[i - 1][0] = reframe(slots[i - 1][0], picture_member(dict(op, _family=recipe["family"])), size, where)
        elif kind == "move":
            j = find(blocks, op["after"]["anchor"], where)
            lo, hi = i - int(op.get("take_before", 0)), i + int(op.get("take_after", 0))
            if not (0 <= lo <= hi < len(slots)) or lo <= j <= hi:
                raise Refusal(f"{where}: the moved run would include its own target")
            moved = []
            for s in range(lo, hi + 1):
                moved += [x for x in slots[s] if x is not None]
                slots[s] = [None]
            slots[j] += moved
        elif kind == "insert":
            j = find(blocks, op["after"]["anchor"], where)
            if "items" in op:
                xml = list_xml(op["list_style"], op["style"], [render(t, fields, styles, where) for t in op["items"]])
            else:
                inner = render(op["text"], fields, styles, where)
                st = html.escape(op["style"], quote=True)
                lvl = op.get("heading")
                xml = (f'<text:h text:style-name="{st}" text:outline-level="{int(lvl)}">{inner}</text:h>' if lvl
                       else f'<text:p text:style-name="{st}">{inner}</text:p>')
            slots[j].append(xml)
            expect += texts_of(op)
    body = "".join(x for slot in slots for x in slot if x is not None)
    for op in renumbers:
        body, _n = renumber_text(body, op["kind"], {str(a): str(b) for a, b in op["map"].items()})
    return head + body + tail, expect


def masked(content: str) -> str:
    """content.xml with every field VALUE masked: what the stamp hashes, so a field_sync write is not a hand edit."""
    t = re.sub(r'(<text:user-field-decl\b[^>]*?)\s+office:(?:string-)?value="[^"]*"', r"\1", content)
    t = re.sub(r'(<text:user-field-decl\b[^>]*?)\s+office:value-type="[^"]*"', r"\1", t)
    return FIELD_GET.sub(lambda m: f'<text:user-field-get text:name="{m.group(1)}"/>', t)


def recipe_sha(recipe: dict) -> str:
    return hashlib.sha1(json.dumps(recipe["ops"], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:12]


# ── files ─────────────────────────────────────────────────────────────────────────────────────────────────────────────
def load_recipe(family: str) -> dict:
    p = RECIPES / f"{family}.json"
    if not p.exists():
        raise SystemExit(f"derive_doc: no recipe {p.relative_to(REPO)}")
    r = json.loads(p.read_text(encoding="utf-8"))
    if r.get("family") != family:
        raise SystemExit(f"derive_doc: {p.name} names family {r.get('family')!r}")
    return r


def _vkey(p: Path):
    m = re.search(r"_v(\d+(?:_\d+)*)\.odt$", p.name)
    return [int(x) for x in m.group(1).split("_")] if m else [-1]


def newest(glob: str) -> Path | None:
    hits = [p for p in REPO.glob(glob) if re.search(r"_v\d+(?:_\d+)*\.odt$", p.name)]
    return max(hits, key=_vkey) if hits else None


def derived_glob(recipe: dict) -> str:
    return f"{recipe['out_dir']}/{recipe['family']}_v*.odt"


def read_content(odt: Path) -> str:
    with zipfile.ZipFile(odt) as z:
        return z.read("content.xml").decode("utf-8")


def read_pictures(odt: Path) -> dict:
    with zipfile.ZipFile(odt) as z:
        return {n: z.read(n) for n in z.namelist() if n.startswith("Pictures/")}


def picture_ops(recipe: dict) -> list[dict]:
    return [dict(op, _family=recipe["family"]) for op in recipe["ops"] if op.get("op") == "picture"]


def read_stamp(odt: Path) -> dict | None:
    with zipfile.ZipFile(odt) as z:
        meta = z.read("meta.xml").decode("utf-8")
    m = re.search(r'<meta:user-defined meta:name="%s"[^>]*>([^<]*)</meta:user-defined>' % STAMP_NAME, meta)
    return json.loads(html.unescape(m.group(1))) if m else None


def stamp_subs(odt: Path, stamp: dict) -> list[tuple[str, str, int]]:
    with zipfile.ZipFile(odt) as z:
        meta = z.read("meta.xml").decode("utf-8")
    el = (f'<meta:user-defined meta:name="{STAMP_NAME}" meta:value-type="string">'
          f'{html.escape(json.dumps(stamp, sort_keys=True), quote=False)}</meta:user-defined>')
    old = re.search(r'<meta:user-defined meta:name="%s"[^>]*>[^<]*</meta:user-defined>' % STAMP_NAME, meta)
    if old:
        return [(old.group(0), el, 1)]
    return [("</office:meta>", el + "</office:meta>", 1)]


# ── the read-back (CLAUDE.md §3: after any edit, open the result in headless LibreOffice and read it back) ───────────
def readback(odt: Path, texts: list[str], content: str) -> list[str]:
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return ["read-back NOT DONE: no soffice on this machine"]
    vals = {m.group(1): html.unescape(m.group(2)) for m in FIELD_GET.finditer(content)}
    norm = lambda s: re.sub(r"\s+", " ", s.replace("’", "'").replace("‘", "'")).strip()
    with tempfile.TemporaryDirectory() as td:
        cmd = [exe, f"-env:UserInstallation=file://{td}/profile", "--headless", "--convert-to", "txt:Text",
               "--outdir", td, str(odt)]
        p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        try:
            p.wait(timeout=300)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, 9)
            return ["read-back FAILED: LibreOffice did not finish in 300 s (killed)"]
        out = Path(td) / (odt.stem + ".txt")
        if not out.exists():
            return ["read-back FAILED: LibreOffice wrote no text"]
        got = norm(out.read_text(encoding="utf-8", errors="replace"))
    missing = []
    for t in texts:
        want = norm(re.sub(r"\{([A-Za-z0-9_]+)\}", lambda m: vals.get(m.group(1), m.group(0)), t).replace("*", ""))
        if want not in got:
            missing.append(f"read-back: not found in LibreOffice's text: {want[:80]!r}")
    return missing


# ── commands ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def cmd_build(family: str, base: str | None, out: str | None, do_readback: bool) -> int:
    sys.path.insert(0, str(REPO / "tools"))
    import odt_edit                                                    # noqa: PLC0415
    recipe = load_recipe(family)
    src = Path(base) if base else newest(recipe["source"])
    if src is None or not src.exists():
        print(f"derive_doc --build: no source ODT for {recipe['source']}"); return 1
    content = read_content(src)
    try:
        src_entries = read_entries(src)
        new, expect = build_content(recipe, content, read_pictures(src), src_entries)
    except Refusal as e:
        print(f"derive_doc --build: REFUSED\n  {e}"); return 1
    pics = {picture_member(op): (REPO / op["image"]) for op in picture_ops(recipe)}   # 1.2.0
    stamp = {"base": src.name, "recipe_sha": recipe_sha(recipe), "built_sha": sha12(masked(new)),
             "decision": recipe.get("decision", ""), "tool": f"derive_doc {__version__}"}
    if pics:
        stamp["pictures"] = {m: sha12_bytes(p.read_bytes()) for m, p in pics.items()}
    cur = newest(derived_glob(recipe))
    if out is None and cur is not None:
        st = read_stamp(cur)
        if st and st.get("base") == stamp["base"] and st.get("recipe_sha") == stamp["recipe_sha"] \
                and sha12(masked(read_content(cur))) == stamp["built_sha"] \
                and st.get("pictures") == stamp.get("pictures"):
            print(f"derive_doc --build: {cur.name} is already the build of {src.name} with this recipe; nothing written")
            return 0
    if out:
        dst = Path(out)
    else:
        v = _vkey(cur) if cur else [1, 0]
        dst = REPO / recipe["out_dir"] / f"{family}_v{'_'.join(map(str, v[:-1] + [v[-1] + 1]))}.odt"
    odt_edit.REASON = "derive_doc"
    old = content[content.index("<office:text"):content.index("</office:text>")]
    nb = new[new.index("<office:text"):new.index("</office:text>")]
    mid = (Path(tempfile.mkdtemp(prefix="derive_doc_")) / dst.name) if pics else dst   # 1.2.0: content, then pictures
    ok = (odt_edit.edit(src, mid, [(old, nb, 1)], expect=1, allow_tag_change=True) if old != nb
          else _copy_through_odt_edit(odt_edit, src, mid))
    if ok and pics:
        ok = odt_edit.add_pictures(mid, dst, {m: p for m, p in pics.items()}, [], expect=0)
        shutil.rmtree(mid.parent, ignore_errors=True)
        if ok:
            got = read_pictures(dst)
            ok = all(sha12_bytes(got.get(m, b"")) == stamp["pictures"][m] for m in pics)
            if not ok:
                print("derive_doc --build: a picture in the written ODT does not match its image")
    if not ok:
        print("derive_doc --build: odt_edit refused the write (above)"); return 1
    eops = [op for op in recipe["ops"] if op["op"] == "entry"]          # 1.4.0
    if eops:
        esubs: dict = {}
        for op in eops:
            esubs.setdefault(op["entry"], []).append(entry_subs(op, op["id"]))
        if not odt_edit.edit_entries(dst, dst, esubs, expect=sum(n for v in esubs.values() for _o, _n2, n in v)):
            print("derive_doc --build: an entry op could not be applied (above)"); return 1
    if not odt_edit.edit_entries(dst, dst, {"meta.xml": stamp_subs(dst, stamp)}, expect=1):
        print("derive_doc --build: the stamp could not be written"); return 1
    print(f"derive_doc --build: {dst.name} from {src.name} ({len(recipe['ops'])} op(s); recipe {stamp['recipe_sha']})")
    for m, p in pics.items():
        print(f"  picture: {m} <- {p.relative_to(REPO)} (sha {stamp['pictures'][m]})")
    if do_readback:
        miss = readback(dst, expect, new)
        for m in miss:
            print("  " + m)
        if any(m.startswith("read-back: ") or "FAILED" in m for m in miss):
            return 1
        print(f"  read-back: {len(expect)} replaced or inserted text(s) found in LibreOffice's rendering")
    return 0


def _copy_through_odt_edit(odt_edit, src, dst) -> bool:
    """A recipe whose ops change nothing (all renumbers no-ops): still a write through odt_edit, never a bare copy."""
    xml = read_content(Path(src))
    probe = re.search(r"<office:text\b[^>]*>", xml).group(0)
    return odt_edit.edit(src, dst, [(probe, probe, 1)], expect=1)


def picture_state(recipe: dict, st: dict, got: dict, name: str) -> tuple[list[str], list[str]]:
    """(faults, stale) of a derived ODT's pictures (1.3.0, factored from 1.2.0's check_one). got: its Pictures/.
    A picture that is not the one built is a hand edit (fault); a replacement image redrawn on disk since the build is
    staleness - the next build takes it - as a text op's moved source is."""
    faults, stale = [], []
    for m, h in (st.get("pictures") or {}).items():
        if sha12_bytes(got.get(m, b"")) != h:
            faults.append(f"{name}'s picture {m} is not the one built (sha {h}) - a hand edit")
    for op in picture_ops(recipe):
        img = REPO / op["image"]
        if img.exists() and (st.get("pictures") or {}).get(picture_member(op)) != sha12_bytes(img.read_bytes()):
            stale.append(f"{op['image']} was redrawn since the build (op {op['id']})")
    return faults, stale


def check_one(recipe: dict, strict: bool, src: Path | None = None, der: Path | None = None) -> tuple[int, list[str]]:
    fam, lines = recipe["family"], []
    src = src or newest(recipe["source"])
    der = der or newest(derived_glob(recipe))
    if src is None and der is None:
        return 0, [f"  SKIP  {fam}: neither the source nor the derived ODT is in this checkout"]
    if src is None:
        return 1, [f"  FAIL  {fam}: {der.name} is here but no source ODT matches {recipe['source']}"]
    content = read_content(src)
    notes: list[str] = []
    src_entries = read_entries(src)
    faults = resolve(recipe, content, read_pictures(src), notes, entries=src_entries)
    lines += [f"  FAIL  {f}" for f in faults]
    if der is None:
        lines.append(f"  FAIL  {fam}: never built from {src.name} - run `derive_doc.py --build {fam}`")
        return 1, lines
    st = read_stamp(der)
    if st is None:
        lines.append(f"  FAIL  {fam}: {der.name} carries no derive_doc stamp - it was not written by derive_doc")
        return 1, lines
    now = sha12(masked(read_content(der)))
    if now != st.get("built_sha"):
        lines.append(f"  FAIL  {fam}: {der.name} was edited after its build (content {now}, built {st['built_sha']})"
                     f" - a hand edit is lost at the next build; put it in tools/derived/{fam}.json")
        faults.append("hand edit")
    stale = []
    for n_ in notes:                                    # 1.3.0: a source picture on its pinned state only
        lines.append(f"  {'FAIL' if strict else 'note'}  {n_}")
    if picture_ops(recipe) or st.get("pictures"):      # 1.2.0
        pf, ps = picture_state(recipe, st, read_pictures(der), der.name)
        lines += [f"  FAIL  {fam}: {x}" for x in pf]
        faults += ["picture edit"] * len(pf)
        stale += ps
    if st.get("base") == src.name and not faults:      # 1.4.0: an entry op's part, against the current source
        want, got = apply_entries(recipe, src_entries), read_entries(der)
        for part in sorted(want):
            w, g = want[part], got.get(part, "")
            if part == "meta.xml":
                w, g = unstamped(w), unstamped(g)
            if w != g:
                lines.append(f"  FAIL  {fam}: {der.name}'s {part} is not the source's with the entry ops applied - "
                             f"a hand edit is lost at the next build; put it in tools/derived/{fam}.json")
                faults.append("entry edit")
    if st.get("base") != src.name:
        stale.append(f"built from {st.get('base')}, the source is now {src.name}")
    if st.get("recipe_sha") != recipe_sha(recipe):
        stale.append("the recipe changed since the build")
    for s in stale:
        lines.append(f"  {'FAIL' if strict else 'note'}  {fam}: {der.name} is stale: {s} - `derive_doc.py --build {fam}`")
    bad = bool(faults) or (strict and bool(stale or notes))
    if not bad:
        lines.append(f"  ok    {fam}: {der.name} = build({st.get('base')}, recipe {st.get('recipe_sha')});"
                     f" {len(recipe['ops'])} op(s) resolve in {src.name}")
    return int(bad), lines


def cmd_check(strict: bool, source: str | None, derived: str | None) -> int:
    recipes = sorted(RECIPES.glob("*.json"))
    rc = 0
    for p in recipes:
        r = json.loads(p.read_text(encoding="utf-8"))
        bad, lines = check_one(r, strict, Path(source) if source else None, Path(derived) if derived else None)
        rc |= bad
        print("\n".join(lines))
    print(f"derive_doc --check{' --strict' if strict else ''}: {'FAIL' if rc else 'OK'} ({len(recipes)} recipe(s))")
    return rc


def cmd_show(family: str, anchor: str) -> int:
    r = load_recipe(family)
    src = newest(r["source"])
    _, blocks, _ = split_body(read_content(src))
    try:
        i = find(blocks, anchor, "--show")
    except Refusal as e:
        print(e); return 1
    t = plain(blocks[i])
    print(json.dumps({"anchor": t[:60], "sha": sha12(t)}, ensure_ascii=False))
    print(f"  ({src.name}, block {i}, {block_tag(blocks[i])}): {t[:300]}")
    return 0


def cmd_pin(family: str, op_id: str) -> int:
    p = RECIPES / f"{family}.json"
    r = load_recipe(family)
    _, blocks, _ = split_body(read_content(newest(r["source"])))
    for op in r["ops"]:
        if op.get("id") == op_id:
            for o in [op] + ([op["after"]] if isinstance(op.get("after"), dict) else []):
                if "anchor" in o:
                    i = find(blocks, o["anchor"], f"{family} op {op_id}")
                    old, o["sha"] = o.get("sha"), sha12(plain(blocks[i]))
                    print(f"  {op_id}: sha {old} -> {o['sha']}")
            if op.get("op") == "picture":                   # 1.2.0: the source picture's bytes too
                i = find(blocks, op["anchor"], f"{family} op {op_id}")           # 1.3.0: found by structure
                member = source_member(blocks, i, f"{family} op {op_id}")
                blob = read_pictures(newest(r["source"])).get(member)
                if blob is not None:
                    old, op["member_sha"] = op.get("member_sha"), sha12_bytes(blob)
                    op["member"] = member                   # information only
                    print(f"  {op_id}: member_sha {old} -> {op['member_sha']} ({member})")
            p.write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
            return 0
    print(f"derive_doc --pin: no op {op_id!r} in {p.name}"); return 1


# ── selftest ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def selftest() -> int:
    F = lambda n, v: f'<text:user-field-get text:name="{n}">{v}</text:user-field-get>'
    def doc(n_val="16", t1="A title about dunes", p2="The site lies {f} km away."):
        return ('<office:document-content><office:body><office:text><text:user-field-decls>'
                f'<text:user-field-decl office:value-type="string" office:string-value="{n_val}" text:name="dist_dp0"/>'
                '<text:user-field-decl office:value-type="string" office:string-value="9" text:name="spare_dp0"/>'
                f'</text:user-field-decls><text:p text:style-name="Title">{t1}</text:p>'
                '<text:h text:style-name="H1" text:outline-level="1">1. Introduction</text:h>'
                f'<text:p text:style-name="Body">{p2.replace("{f}", F("dist_dp0", n_val))}</text:p>'
                '<text:p text:style-name="Body">See Figure 13 and Figures 13–14, and Table 2.</text:p>'
                '<text:p text:style-name="Body"><draw:frame draw:name="x"/></text:p>'
                '<text:p text:style-name="Cap">Figure 13. A filled record.</text:p>'
                '<text:p text:style-name="Body">Figure 14. The projection.</text:p>'
                '<text:list text:style-name="LB"><text:list-item><text:p text:style-name="PB">One</text:p>'
                '</text:list-item><text:list-item><text:p text:style-name="PB">Two</text:p></text:list-item></text:list>'
                '</office:text></office:body></office:document-content>')
    fails = []
    def ok(cond, what):
        if not cond:
            fails.append(what)
    src = doc()
    h, blocks, t = split_body(src)
    ok(h + "".join(blocks) + t == src, "split round-trip")
    p2 = [b for b in blocks if "km away" in b][0]
    ok(plain(p2) == "The site lies {dist_dp0} km away.", f"plain: {plain(p2)!r}")
    ok(sha12(plain(p2)) == sha12(plain(split_body(doc(n_val="17"))[1][3])), "a field value must not move the sha")
    title_sha = sha12("A title about dunes")
    base = {"family": "T", "styles": {"italic": "T2"}}
    R = lambda *ops: dict(base, ops=list(ops))
    front = {"id": "front-title", "op": "front", "anchor": "A title", "sha": title_sha, "text": "A *new* title, {spare_dp0}"}
    # replace / front, field copied from the source, italic
    out, exp = build_content(R(front), src)
    ok('<text:p text:style-name="Title">A <text:span text:style-name="T2">new</text:span> title, '
       '<text:user-field-get text:name="spare_dp0">9</text:user-field-get></text:p>' in out, "front + field + italic")
    ok(exp == [front["text"]], "read-back list")
    # numbers flow: the same recipe on a source whose value moved
    out17, _ = build_content(R(front), doc(n_val="17"))
    ok(F("dist_dp0", "17") in out17 and 'office:string-value="17"' in out17, "a source value must flow")
    # refusals
    def refused(recipe, src_, needle, what):
        try:
            build_content(recipe, src_)
            fails.append(f"{what}: not refused")
        except Refusal as e:
            ok(needle in str(e), f"{what}: wrong reason {e}")
    refused(R(dict(front, sha="000000000000")), src, "changed this paragraph", "sha drift")
    refused(R(front), doc(t1="A title about dune slacks"), "changed this paragraph", "a reworded source paragraph")
    refused(R(dict(front, anchor="Nothing like it")), src, "matches 0 block", "anchor gone")
    refused(R(dict(front, id="x", op="replace", anchor="Figure 1", sha="0")), src, "matches 2 block", "ambiguous")
    refused(R(dict(front, text="{nope_dp0}")), src, "not declared", "undeclared field")
    p2sha = sha12(plain(p2))
    refused(R(dict(front, anchor="The site", sha=p2sha)), src, "before the first numbered section", "front guard")
    refused(R(front, dict(front)), src, "unique id", "duplicate id")
    refused(dict(base, styles={}, ops=[front]), src, "no italic style", "italic without a style")
    frame_cap = [b for b in blocks if "A filled record" in b][0]
    refused(R({"id": "r", "op": "replace", "anchor": "", "sha": ""}), src, "empty anchor", "empty anchor")
    # drop, insert, move (a frame with its caption), renumber
    seesha = sha12(plain([b for b in blocks if "See Figure" in b][0]))
    capsha = sha12(plain(frame_cap))
    f14 = sha12("Figure 14. The projection.")
    rec = R({"id": "d", "op": "drop", "anchor": "The site", "sha": p2sha},
            {"id": "i", "op": "insert", "after": {"anchor": "1. Intro", "sha": sha12("1. Introduction")},
             "style": "Body", "text": "Inserted, {dist_dp0} km."},
            {"id": "m", "op": "move", "anchor": "Figure 13. A filled", "sha": capsha, "take_before": 1,
             "after": {"anchor": "Figure 14.", "sha": f14}},
            {"id": "n", "op": "renumber", "kind": "figure", "map": {"13": "C1", "14": "13"}})
    out, _ = build_content(rec, src)
    txt = TAG.sub("|", out)
    ok("km away" not in out, "drop")
    ok(out.index("Inserted, ") > out.index("1. Introduction") and F("dist_dp0", "16") in out, "insert after, with field")
    ok(out.index("Figure C1. A filled record.") > out.index("Figure 13. The projection.")
       and out.index('<draw:frame draw:name="x"/>') > out.index("Figure 13. The projection."), "move with its frame")
    ok("See Figure C1 and Figures C1–13, and Table 2." in out, f"renumber singular and plural: {txt[-400:]}")
    ok(renumber_text('<a x="Figure 13">Figure 13</a>', "figure", {"13": "9"})[0] == '<a x="Figure 13">Figure 9</a>',
       "renumber must not touch attributes")
    refused(R({"id": "r", "op": "replace", "anchor": "Figure 13. A", "sha": capsha, "text": "x"},
              {"id": "r2", "op": "replace", "anchor": "", "sha": "", "text": "y"}), src, "empty anchor", "fault list")
    # replace refuses a block holding a frame (its anchor text is empty, so it is reached via a crafted doc)
    fsrc = src.replace('<draw:frame draw:name="x"/>', 'Pic <draw:frame draw:name="x"/>')
    refused(R({"id": "r", "op": "replace", "anchor": "Pic", "sha": sha12("Pic"), "text": "y"}), fsrc,
            "would lose it", "replace over a frame")
    bo, _ = build_content(dict(base, styles={"italic": "T2", "bold": "T1"}, ops=[dict(front, text="**Key:** *x*")]), src)
    ok('<text:span text:style-name="T1">Key:</text:span> <text:span text:style-name="T2">x</text:span>' in bo, "bold")
    refused(R(dict(front, text="**Key:** x")), src, "no bold style", "bold without a style")
    # lists: replace item by item (styles kept), insert a new list
    lsha = sha12(plain([b for b in blocks if block_tag(b) == "text:list"][0]))
    out, exp = build_content(R({"id": "l", "op": "replace", "anchor": "One", "sha": lsha, "items": ["Uno", "{dist_dp0} dos", "Tres"]},
                               {"id": "li", "op": "insert", "after": {"anchor": "1. Intro", "sha": sha12("1. Introduction")},
                                "list_style": "LB", "style": "PB", "items": ["New a", "New b"]}), src)
    ok('<text:list text:style-name="LB"><text:list-item><text:p text:style-name="PB">Uno</text:p>' in out
       and "Tres</text:p></text:list-item></text:list>" in out and ">Two<" not in out, "list replace")
    ok(out.index("New a") < out.index("Uno") and exp[-2:] == ["New a", "New b"], "list insert")
    refused(R({"id": "li", "op": "insert", "after": {"anchor": "1. Intro", "sha": sha12("1. Introduction")},
               "style": "PB", "items": ["x"]}), src, "list_style", "inserted list without a list style")
    refused(R({"id": "l", "op": "replace", "anchor": "A title", "sha": title_sha, "items": ["x"]}), src,
            "items replace a list", "items on a paragraph")
    # 1.2.0: picture - the frame before a pinned caption repointed, height to the image's aspect; refusals
    psrc = src.replace('<draw:frame draw:name="x"/>',
                       '<draw:frame draw:name="x" svg:width="400.00pt" svg:height="300.00pt"><draw:image '
                       'xlink:href="Pictures/old.png" xlink:type="simple"/></draw:frame>')
    _, pblocks, _ = split_body(psrc)
    pcap = sha12(plain([b for b in pblocks if "A filled record" in b][0]))
    oldpng = b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + (100).to_bytes(4, "big") + (75).to_bytes(4, "big") + b"tail"
    newpng = b"\x89PNG\r\n\x1a\n" + b"\0\0\0\rIHDR" + (200).to_bytes(4, "big") + (100).to_bytes(4, "big") + b"tail"
    with tempfile.TemporaryDirectory(dir=REPO / "scratch" if (REPO / "scratch").is_dir() else None) as td:
        img = Path(td) / "new.png"
        img.write_bytes(newpng)
        srcout = Path(td) / "src_output.png"            # 1.3.0: the pipeline output the source's figure is drawn from
        srcout.write_bytes(oldpng)
        rel = str(img.relative_to(REPO)) if img.is_relative_to(REPO) else str(img)
        srel = str(srcout.relative_to(REPO)) if srcout.is_relative_to(REPO) else str(srcout)
        pop = {"id": "pic", "op": "picture", "anchor": "Figure 13. A filled", "sha": pcap, "source_output": srel,
               "member_sha": sha12_bytes(oldpng), "image": rel}
        pics = {"Pictures/old.png": oldpng}
        if img.is_relative_to(REPO):
            out, _ = build_content(R(pop), psrc, pics)
            ok('xlink:href="Pictures/T_pic.png"' in out and 'svg:height="200.00pt"' in out
               and "Pictures/old.png" not in out, "picture: href repointed, height to the new aspect")
            def prefused(recipe, src_, pics_, needle, what):
                try:
                    build_content(recipe, src_, pics_)
                    fails.append(f"{what}: not refused")
                except Refusal as e:
                    ok(needle in str(e), f"{what}: wrong reason {e}")
            # 1.3.0: a pipeline redraw, re-embedded in the source under a NEW member name, passes with no re-pin
            redrawn = oldpng + b"redrawn"
            srcout.write_bytes(redrawn)
            v2 = psrc.replace("Pictures/old.png", "Pictures/NRG_v2_fig.png")
            nts: list = []
            ok(resolve(R(pop), v2, {"Pictures/NRG_v2_fig.png": redrawn}, nts) == [] and nts == [],
               "picture: a pipeline redraw re-embedded under a new member name passes with no re-pin")
            out2, _ = build_content(R(pop), v2, {"Pictures/NRG_v2_fig.png": redrawn})
            ok('xlink:href="Pictures/T_pic.png"' in out2 and "NRG_v2_fig" not in out2, "picture: found by structure")
            # the source still on the pinned state while the output was redrawn: accepted, and noted
            nts = []
            ok(resolve(R(pop), psrc, pics, nts) == [] and len(nts) == 1 and "pinned state" in nts[0],
               "picture: the pinned state is accepted and noted")
            # a hand-swapped picture in the source: neither the current output nor the pinned state
            prefused(R(pop), v2, {"Pictures/NRG_v2_fig.png": b"\x89PNG hand-made"}, "hand-swapped or stale",
                     "picture: a hand-swapped source picture")
            prefused(R(pop), psrc, {"Pictures/old.png": oldpng + b"x"}, "neither the current", "picture: source bytes moved")
            prefused(R(pop), psrc.replace('xlink:type="simple"/></draw:frame>', 'xlink:type="simple"/></draw:frame>'
                     '<draw:frame svg:width="1pt" svg:height="1pt"><draw:image xlink:href="Pictures/b.png"/></draw:frame>'),
                     pics, "not one picture", "picture: two pictures in the frame's block")
            prefused(R(dict(pop, sha="000000000000")), psrc, pics, "changed this paragraph", "picture: caption drift")
            prefused(R(dict(pop, image=rel + ".missing")), v2, {"Pictures/NRG_v2_fig.png": redrawn}, "no image",
                     "picture: image missing")
            prefused(R({k: x for k, x in pop.items() if k != "source_output"}), psrc, pics, "needs source_output",
                     "picture: no source_output")
            # --check on the derived ODT's pictures: a hand-swapped picture fails, a redrawn replacement is stale
            st = {"pictures": {"Pictures/T_pic.png": sha12_bytes(newpng)}}
            pf, ps = picture_state(R(pop), st, {"Pictures/T_pic.png": newpng}, "T_v1.odt")
            ok(pf == [] and ps == [], "picture: the built picture is clean")
            pf, ps = picture_state(R(pop), st, {"Pictures/T_pic.png": b"\x89PNG swapped"}, "T_v1.odt")
            ok(len(pf) == 1 and "a hand edit" in pf[0], "picture: a hand-swapped derived picture fails --check")
            img.write_bytes(newpng + b"redrawn")
            pf, ps = picture_state(R(pop), st, {"Pictures/T_pic.png": newpng}, "T_v1.odt")
            ok(pf == [] and len(ps) == 1 and "redrawn since the build" in ps[0], "picture: a redrawn replacement is stale")
    # the stamp: a value change is not a hand edit; a word change is
    built, _ = build_content(R(front), src)
    s0 = sha12(masked(built))
    ok(sha12(masked(built.replace(F("dist_dp0", "16"), F("dist_dp0", "18"))
                    .replace('office:string-value="16"', 'office:string-value="18"'))) == s0,
       "a field_sync write must not read as a hand edit")
    ok(sha12(masked(built.replace("km away", "miles away"))) != s0, "a hand edit must change the masked sha")
    ok(recipe_sha(R(front)) != recipe_sha(R(dict(front, text="Other"))), "recipe sha must follow the ops")
    # 1.4.0: entry ops (styles.xml / meta.xml)
    ents = {"styles.xml": '<style:footer><text:p>Old title · x</text:p></style:footer>',
            "meta.xml": '<office:meta><dc:title>Old title</dc:title></office:meta>'}
    eop = {"id": "e1", "op": "entry", "entry": "styles.xml", "old": "Old title · ", "new": "New title · "}
    out_e, _ = build_content(R(front, eop), src, entries=ents)
    ok(out_e == build_content(R(front), src)[0], "entry: content.xml untouched by an entry op")
    ok(apply_entries(R(eop), ents)["styles.xml"].count("New title · ") == 1, "entry: applied to its part")
    def erefused(recipe, needle, what):
        faults_ = resolve(recipe, src, entries=ents)
        ok(any(needle in f for f in faults_), f"{what}: not refused ({faults_})")
    erefused(R(dict(eop, old="Absent title")), "holds", "entry: old missing")
    erefused(R(dict(eop, count=2)), "the op expects 2x", "entry: wrong count")
    erefused(R(dict(eop, entry="content.xml")), "entry must be one of", "entry: content.xml is not an entry")
    erefused(R(dict(eop, new=eop["old"])), "different `new`", "entry: old == new")
    erefused(R(dict(eop, entry="meta.xml", old='<meta:user-defined meta:name="derive_doc"')), "stamp", "entry: the stamp")
    ok(unstamped('<a/><meta:user-defined meta:name="derive_doc" meta:value-type="string">{}</meta:user-defined>')
       == "<a/>", "entry: the stamp is masked")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"derive_doc --selftest: {'FAIL' if fails else 'OK'} ({len(fails)} fault(s))")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--build", metavar="FAMILY")
    g.add_argument("--show", nargs=2, metavar=("FAMILY", "ANCHOR"))
    g.add_argument("--pin", nargs=2, metavar=("FAMILY", "OP_ID"))
    g.add_argument("--selftest", action="store_true")
    ap.add_argument("--strict", action="store_true", help="--check: staleness fails (the submission step)")
    ap.add_argument("--base", help="--build: this source ODT instead of the newest")
    ap.add_argument("--out", help="--build: write here instead of the next version (scratch demonstrations)")
    ap.add_argument("--source", help="--check: this source ODT instead of the newest")
    ap.add_argument("--derived", help="--check: this derived ODT instead of the newest")
    ap.add_argument("--no-readback", action="store_true", help="--build: skip the LibreOffice read-back")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if a.check:
        return cmd_check(a.strict, a.source, a.derived)
    if a.build:
        return cmd_build(a.build, a.base, a.out, not a.no_readback)
    if a.show:
        return cmd_show(*a.show)
    return cmd_pin(*a.pin)


if __name__ == "__main__":
    sys.exit(main())
