#!/usr/bin/env python3
"""
odt_edit — surgical, counted, verified edits to an ODT/ODM content.xml.

Why this exists, and why it is not odfpy.

  **Never write ODT files through odfpy.** Its contentxml() round-trip silently
  drops namespace declarations and other markup, producing a file odfpy itself
  will reload happily and LibreOffice will not open. Reading and flattening with
  odfpy is fine. Writing is not.

  So the write path is: extract content.xml, edit it AS TEXT, and rezip with the
  entry list, entry order and compression preserved and `mimetype` STORED first.
  Everything below is the safety rail around that.

Every guard here was added because something got past its absence:

  counted substitutions   each (old, new, want) must match exactly `want` times,
                          and the batch total must match `expect`. A rename that
                          hits four places when you predicted three is a bug you
                          want before the archive is written, not after.
  tag-sequence identity   the full sequence of tags before and after must be
                          byte-identical unless allow_tag_change is set. Editing
                          text should not move markup.
  declared styles         when markup DOES change, every text:style-name the new
                          markup uses must already be declared in the document.
  span-delta balance      an edit must add as many </text:span> as <text:span>.
                          NOT absolute counts: LibreOffice writes span-like
                          constructs a naive regex miscounts, and a perfectly
                          well-formed document can read as 811 open against 607
                          close. The BEFORE/AFTER DELTA is the invariant; the
                          baseline is whatever it is.
  em-space                U+2003 must not appear. Asserted with chr(0x2003),
                          never a typed literal, because a typed one is
                          invisible in review and in a diff.
  archive shape           entry list and order preserved, mimetype STORED first,
                          testzip() clean, before anything is copied onto the
                          target.

  The temp archive is written to /tmp, never beside the target. On a bridge
  mount Path.unlink() fails with "Operation not permitted", so a temp written
  next to the document cannot be cleaned up and is left behind.

After any edit, open the result in headless LibreOffice and read the changed
passage back. A file that rezips is not a file that opens.

Usage:
    import sys; sys.path.insert(0, "tools")
    from odt_edit import edit
    edit("Doc_v1_2.odt", "Doc_v1_3.odt",
         [("λ ≈ 225 m", "λ ≈ 230 m", 1)], expect=1)
"""
from __future__ import annotations

__version__ = "1.16.0"  # Hollingham (2026) — 2026-12-28 (changelog 2026-12-28a; Martin's coordinator card Q6 on
#   the Gemini review of PaperM_JoH v1_13: "Build subscript support"). subscript(): each text occurrence of a literal
#   (e.g. "α_B") becomes a base character followed by a true subscript, an ODF <text:span> in the automatic text style
#   NRG_Subscript (style:text-position="sub 58%"), declared once. Counted (want per literal, expect in all) and guarded:
#   identifier boundaries (no match inside "TOL_BIAS"), never inside a field or reference element, a conflicting
#   NRG_Subscript refused, attribute values left alone and reported, then edit()'s guards and the archive check.
#   `python3 tools/odt_edit.py --selftest` runs its tests on synthetic ODTs. The __main__ block moved to the end of
#   the module so the selftest is defined when it runs.
# 1.15.0 — 2026-12-26 (D-386, changelog 2026-12-26i). _tier_gate refuses a write
#   to a DERIVED family (one with a recipe in tools/derived/, e.g. PaperM_JoH) unless the caller is tools/derive_doc.py
#   or a mechanical tool of doc_tier.EXEMPT_TOOLS (field_sync, doc_version_sync, ...). A derived ODT is rebuilt from
#   its source on every version; a sentence written into it by hand (a review-page edit applied directly, say) would
#   be overwritten by the next build, so the remedy is the recipe, and the refusal says so.
# 1.14.0 — 2026-12-16 (Martin: "fix the report8 equation previews").
#   replace_formula_previews(): an edited formula's ObjectReplacements metafile is what the PDF shows, and it
#   is only redrawn where LibreOffice Math is installed; bring regenerated previews (and their frames' new
#   sizes) back member by member, everything else byte for byte.
# 1.13.0 — 2026-12-08 (T-174, Martin: "Approve; uncaptioned table of
#   words"). insert_table() gains template_from= (style a table after one in ANOTHER document, copying exactly
#   the automatic styles that template uses, refusing on a name that collides with a different definition) and
#   caption=None (an uncaptioned table: no sequence field, so it is no numbered table and the table-provenance
#   rule, which is about numbers, does not reach it). PaperM_plain had no table of its own to copy.
# 1.12.0  # Hollingham (2026) — 2026-11-24 (R47, D-325). Every write is journalled in
#   working/odt_write_log.csv (path, MD5 before/after, reason, chat) so an in-place edit outside this module shows.
# 1.11.0  # Hollingham (2026) — 2026-11-18 (J-18). add_pictures(): new image entries plus their
#   manifest lines, with counted content.xml substitutions under the same guards as edit(). For a document whose
#   figures are plain frames with typed captions (Paper M), where insert_figure's sequence-numbered markup would
#   misnumber every typed caption. The archive check is edit()'s, with the new entries expected at the end.
# 1.10.0  # Hollingham (2026) — 2026-10-10. Claims (spec NRG_spec_parallel_chats_2026-10-10):
#   a write into a document family that ANOTHER chat has claimed (tools/doc_lock.py) is refused, naming
#   the holder. This chat's name is NRG_CHAT. An unclaimed family is written as before, and a ship
#   (NRG_SHIP set: field_sync and doc_version_sync regenerating numbers and stamps) is not gated.
# 1.9.1  # Hollingham (2026) — 2026-10-08. The span-balance guard counts an
#   opening <text:span> only when it is not self-closing. An empty <text:span .../> has no close,
#   so removing a table that held one (Paper 1 Table 5, D-244) read as "-6 open, -5 close" and a
#   sound edit was refused.
# 1.9.0  # Hollingham (2026) — 2026-10-07. replace_image() accepts a JPEG as
#   well as a PNG, and refuses bytes whose format does not match the member's extension (the
#   manifest media-type and draw:mime-type are not rewritten, so a .jpg member must stay a
#   JPEG). Needed by tools/reembed_paper_figures.py: the papers embed resampled JPEG copies.
# 1.8.0  # Hollingham (2026) — 2026-10-02. Adds replace_image(): new bytes under
#   an existing Pictures/ entry, writing a NEW file (a versioned document is never edited in
#   place), content.xml byte-identical, refused when the new image's aspect does not fit the
#   frame. First use: Supplementary Material Figure S10.1 (tools/s10_schematic.py).
# 1.7.1  # Hollingham (2026) — 2026-09-29. The temp archive goes to
#   tempfile.gettempdir() (TMPDIR when set) instead of a literal /tmp: on the bridge VM /tmp
#   holds a stale report9.odt.building owned by nobody from a killed session, which the mount
#   cannot delete and which blocked every insert_figure on report9 (noted 27e). Behaviour on a
#   machine without TMPDIR is unchanged.
# 1.7.0  # Hollingham (2026) — 2026-09-19. Adds insert_table(),
#   the table counterpart of insert_figure. Written the day Table 1.4b went in
#   BY HAND: the row markup was assembled in a throwaway script, the automatic
#   styles were borrowed from a neighbouring table by eye, the free table:name
#   was found by printing the list of names and looking for a gap, the caption's
#   sequence field was typed out, and the two source registries were edited
#   separately and could as easily have been forgotten — which is exactly what
#   happened to tools/figure_map.csv after the Figure 12 insert the same morning.
#   Each of those is a silent-failure mode. insert_table takes a TEMPLATE TABLE
#   already in the document and copies its column widths, row styles and per-cell
#   automatic styles, so the new table cannot reference an undeclared style and
#   looks like its neighbours by construction.
#
#   The guard that earns its place is _block_boundary(). The Figure 12 insert
#   put a <text:p> inside a <text:span> inside a paragraph because the caller's
#   marker sat mid-sentence; the archive rezipped, LibreOffice opened it, and
#   pandoc dropped the figure without a word. Nothing downstream noticed. The
#   boundary check counts open against closed for every block element in the
#   text preceding the marker and refuses an insertion point inside any of them.
#   A table spliced inside a paragraph is invalid ODF in a way that is invisible
#   until a reader opens the PDF.
#
# v1.6.0  # Hollingham (2026) — 2026-09-08. insert_figure gains
#   layout="nested" | "plain". "nested" is the report9 form (outer text-box
#   frame carrying image and caption); "plain" is the report10 form — a Cap
#   paragraph holding one image frame (fr6, anchor paragraph, rel-width 100%)
#   followed by a Cap paragraph with the sequence-numbered caption. The
#   declared-style guard checks only the frame styles the chosen layout emits,
#   plus the paragraph and run styles (report10's empty trailing span after the
#   frame is not emitted — it carries nothing and would trip the span-balance
#   guard). Manifest entry, sha-named Pictures/
#   entry, marker check, em-space guard and LibreOffice read-back unchanged.
# 1.5.0 — 2026-09-07. The document-phase gate
#   (D-144). Every write path — _write (edit, edit_spans), edit_entries,
#   insert_figure — first calls _tier_gate(dst): a family with no row in
#   tools/doc_tier.csv is refused; a FROZEN family is written only when the
#   module-level REASON names an exempt mechanical tool (table_gen, repoint_refs,
#   symbol_apply, fix_stale_refs, ...) or a record — a D-number or a changelog
#   delta id — and every such write is appended to working/doc_tier_log.csv.
#   REASON can also arrive as the ODT_EDIT_REASON environment variable, for
#   shell callers. The check sits here and not in a wrapper because every tool
#   imports edit_spans directly; a wrapper is a check that can be walked round.
#
# v1.4.1  # Hollingham (2026) — 2026-09-04. edit_spans() gains
#   allow_tag_change (default False, so every existing caller is unchanged),
#   the parameter edit() has always had. table_gen 1.4.0 needs it for ONE
#   tag change — the office:value attribute of a cell LibreOffice typed as a
#   number, which must follow the text the cell shows — and proves before
#   calling that nothing else in the tag sequence moves; the shared guards
#   (declared styles, span delta, em-space) then apply here as in edit().
#
# v1.4.0  # Hollingham (2026) — 2026-08-23. Adds insert_figure(),
#   which embeds a captioned, auto-numbered figure. A figure is three coordinated
#   changes to different parts of the package — a new Pictures/ entry, a
#   META-INF/manifest.xml declaration, and draw:frame markup in content.xml — and
#   getting the manifest wrong yields a document LibreOffice opens with a grey
#   box, a failure invisible to every text-based check this project runs.
#
#   VERIFIED BY BUILDING ONE AND RENDERING IT, not by parsing. The test insert
#   into report9 converts to PDF, and pdftotext finds "Figure 1.66: TEST
#   CAPTION" — which also proves the point of the design: the caption carries a
#   <text:sequence> FIELD, and it numbered ITSELF 1.66 on render, one past the
#   chapter's previous last figure. A typed number would have been correct on
#   the day and wrong after the next insertion.
#
#   Note for anyone verifying this by other means: LibreOffice's Text filter
#   drops text-box content, so a .txt export shows neither this caption nor any
#   of the document's existing ones. Render to PDF and read that instead.
#
# v1.3.0  # Hollingham (2026) — 2026-08-22. The declared-style
#   guard checked EVERY style name in the document, so it aborted a sound edit to
#   the public summary over a "Title" style the document already contained and
#   the edit never touched. It now checks only the styles the edit INTRODUCES.
#   The invariant is "no undeclared markup added", not "every style in the file
#   resolves" — the second is a document-validity question and not this
#   function's job.
#
#   edit() also had its OWN COPY of the whole guard block and never called
#   _guards() — the refactor at v1.1.0 added the shared version without removing
#   the original, so the fix above landed in the copy nothing was using. Both are
#   now one function. Two copies of a guard is how a guard comes to disagree with
#   itself.
#
# v1.2.0  # Hollingham (2026) — 2026-08-22. Adds edit_entries(),
#   which reaches the EMBEDDED FORMULA OBJECTS. An ODF equation is not in
#   content.xml: it is an "Object NN/content.xml" part holding a MathML tree and
#   a StarMath annotation of the same expression. report8 carries 82 of them.
#   A symbol rename that edits only the prose renames the sentence naming the
#   symbol and leaves the equation above it unchanged — strictly worse than not
#   renaming at all. The tag-sequence guard cannot apply to a MathML edit, which
#   is a markup change by construction, so the guard there is XML
#   well-formedness plus the counted substitution.
#
# v1.1.0  # Hollingham (2026) — 2026-08-22. Adds edit_spans(),
#   which applies replacements given as content.xml character ranges rather than
#   as literal strings, so a caller that has located occurrences by position —
#   symbol_apply.py, renaming one SENSE of a glyph and leaving the others — can
#   use the same guards. The guards are factored out and shared: both entry
#   points run the identical tag-sequence, style, span-delta and em-space checks.
#
# v1.0.0  # Hollingham (2026) — 2026-08-22. First issue as a
#   committed tool (M22). Previously rebuilt from scratch in /tmp every session,
#   which cost an hour on 2026-08-21 to a bug in the span-balance guard that a
#   tested, committed version would not have carried: it compared ABSOLUTE
#   <text:span> open and close counts across the whole document and aborted a
#   valid edit twice. The guard now compares the before/after delta.

import os
import pathlib
import re
import shutil
import sys
import tempfile
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import doc_tier                                   # noqa: E402

EM_SPACE = chr(0x2003)

# Why this write is allowed to touch a FROZEN document: an exempt tool name, a
# D-number, or a changelog delta id. Set once by the caller:
#     import odt_edit; odt_edit.REASON = "table_gen"      (mechanical tool)
#     odt_edit.REASON = "D-144"  /  "2026-09-07k"           (a recorded reason)
# or export ODT_EDIT_REASON=... for a shell caller. Unset = a free prose edit,
# which a frozen document refuses (D-144).
REASON: str | None = os.environ.get("ODT_EDIT_REASON") or None


# 1.15.0 (D-386): who may write a derived family - its builder, and the mechanical tools that move numbers,
# versions and references (they change nothing the next build would not change the same way).
DERIVED_WRITERS = frozenset({"derive_doc"}) | doc_tier.EXEMPT_TOOLS


def _claim_gate(dst) -> bool:
    """1.10.0: refuse a write into a family another chat has claimed (tools/doc_lock.py)."""
    if os.environ.get("NRG_SHIP"):
        return True
    try:
        rel = pathlib.Path(dst).resolve().relative_to(pathlib.Path(__file__).resolve().parents[1]).as_posix()
    except ValueError:                    # outside the repository (a temp copy): not a document
        return True
    import doc_lock
    ok, why = doc_lock.check_write(rel)
    if not ok:
        print(f"  REFUSED {pathlib.Path(dst).name}: {why}")
    return ok


def _tier_gate(dst, n_subs: int = 0, tag_change: bool = False) -> bool:
    """Refuse, with the rule and the remedy, unless this write is allowed."""
    fam = doc_tier.family(dst)
    if fam is None:                       # not an ODT/ODM: nothing to gate
        return True
    if not _claim_gate(dst):
        return False
    if (pathlib.Path(__file__).resolve().parent / "derived" / f"{fam}.json").exists() \
            and REASON not in DERIVED_WRITERS:
        print(f"  REFUSED {pathlib.Path(dst).name}: {fam!r} is DERIVED (D-386): it is rebuilt from its source by "
              f"tools/derive_doc.py, so a direct write would be lost at the next build. Put the change in "
              f"tools/derived/{fam}.json (or in the source document) and run derive_doc.py --build {fam}.")
        return False
    st = doc_tier.state(fam)
    if st is None:
        print(f"  REFUSED {pathlib.Path(dst).name}: family {fam!r} has no row in "
              f"tools/doc_tier.csv — add one (with the D-entry that places it) first.")
        return False
    if st == "live":
        return True
    if doc_tier.reason_is_valid(REASON):
        doc_tier.log_write(fam, dst, REASON, n_subs, tag_change)
        return True
    print(f"  REFUSED {pathlib.Path(dst).name}: {fam!r} is FROZEN (numbers-only, D-144). "
          f"A sentence changes only with its reason: set odt_edit.REASON to the D-number or "
          f"changelog id that requires this edit (or ODT_EDIT_REASON in the shell). "
          f"Tables, references, versions and symbols go through their own tools, which are exempt.")
    return False


def _span_balance(xml: str) -> tuple[int, int]:
    return (len(re.findall(r"<text:span\b[^>]*(?<!/)>", xml)),
            len(re.findall(r"</text:span>", xml)))


def _guards(orig_xml: str, xml: str, zin, name: str,
            allow_tag_change: bool) -> bool:
    """Every structural check, shared by both entry points."""
    before_tags = re.findall(r"<[^>]+>", orig_xml)
    after_tags = re.findall(r"<[^>]+>", xml)
    if before_tags != after_tags:
        if not allow_tag_change:
            print(f"  ABORT {name}: tag sequence changed")
            return False
        # Only styles this EDIT introduced. Checking every style in the
        # document flags whatever the document already contained — a Title
        # style declared some other way, an inherited name — and aborts a
        # sound edit for a condition that predates it. The invariant is "no
        # undeclared markup ADDED", not "every style in the file resolves".
        styles = zin.read("styles.xml").decode("utf-8") + xml
        used_before = set(re.findall(r'text:style-name="([^"]+)"', "".join(before_tags)))
        used_after = set(re.findall(r'text:style-name="([^"]+)"', "".join(after_tags)))
        undeclared = [u for u in (used_after - used_before)
                      if f'style:name="{u}"' not in styles]
        if undeclared:
            print(f"  ABORT {name}: edit introduces undeclared style(s) {undeclared}")
            return False
        b_open, b_close = _span_balance(orig_xml)
        a_open, a_close = _span_balance(xml)
        d_open, d_close = a_open - b_open, a_close - b_close
        if d_open != d_close:
            print(f"  ABORT {name}: edit unbalances spans "
                  f"({d_open:+d} open, {d_close:+d} close)")
            return False
        print(f"  note: tag sequence changed by {len(after_tags) - len(before_tags)} "
              f"tag(s); all styles declared; span delta balanced "
              f"({d_open:+d}/{d_close:+d}) against a baseline of {b_open}/{b_close}")
    if EM_SPACE in xml:
        print(f"  ABORT {name}: em-space (U+2003) present")
        return False
    return True


# 2026-11-24 (R47, D-325): every ODT this module writes is journalled - path, MD5 before and after, the reason -
# in working/odt_write_log.csv (private). doc_version_sync --check reads it: an ARCHIVED versioned ODT whose MD5
# moved by a step the journal does not explain was edited in place by something else (LibreOffice by hand, a
# script that bypassed this module), which the versioned-document rule forbids. Never blocks a write.
WRITE_LOG = pathlib.Path(__file__).resolve().parent.parent / "working" / "odt_write_log.csv"


def _md5_of(p) -> str:
    import hashlib
    try:
        return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()
    except OSError:
        return ""


def _journal(dst, before: str) -> None:
    try:
        if not WRITE_LOG.parent.is_dir():
            return                                   # no private store: nothing to journal into
        import csv, datetime, os
        dst = pathlib.Path(dst).resolve()
        root = WRITE_LOG.parent.parent.resolve()
        rel = dst.relative_to(root).as_posix() if dst.is_relative_to(root) else str(dst)
        new = not WRITE_LOG.exists()
        with open(WRITE_LOG, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "path", "md5_before", "md5_after", "reason", "chat"])
            w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), rel, before,
                        _md5_of(dst), REASON or os.environ.get("ODT_EDIT_REASON", ""), os.environ.get("NRG_CHAT", "")])
    except Exception:                                # noqa: BLE001 - the journal must never cost a write
        pass


def _write(src, dst, xml: str, zin, names) -> bool:
    if not _tier_gate(dst, tag_change=False):
        return False
    data = xml.encode("utf-8")
    tmp = pathlib.Path(tempfile.gettempdir()) / (dst.name + ".ziptmp")
    with zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            payload = data if info.filename == "content.xml" else zin.read(info.filename)
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            ni.external_attr = info.external_attr
            ni.compress_type = (zipfile.ZIP_STORED if info.filename == "mimetype"
                                else zipfile.ZIP_DEFLATED)
            zout.writestr(ni, payload)
    zo = zipfile.ZipFile(tmp)
    ok = (zo.namelist() == names
          and zo.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
          and zo.testzip() is None)
    zo.close()
    if not ok:
        print(f"  ABORT {src.name}: archive verification failed")
        tmp.unlink()
        return False
    _jb = _md5_of(dst)
    with open(tmp, "rb") as a, open(dst, "wb") as b:
        shutil.copyfileobj(a, b)
    _journal(dst, _jb)          # 2026-11-24 (R47): the write journal
    tmp.unlink()
    print(f"  OK  {dst.name}  ({dst.stat().st_size} bytes, {len(names)} entries)")
    return True


def edit_spans(src, dst, spans, expect: int,
               allow_tag_change: bool = False) -> bool:
    """Replace content.xml character ranges. spans = [(start, end, new_text)].

    For callers that located occurrences by POSITION rather than by literal
    string — renaming one sense of a glyph while leaving the glyph's other
    senses alone, where the same three characters must change in one place and
    not in the next. Ranges must not overlap; they are applied last-first so
    earlier offsets stay valid. allow_tag_change is as in edit(): off, the tag
    sequence must be byte-identical; on, the style and span-delta guards apply
    instead. A caller that sets it should have proved its own, narrower
    invariant first (table_gen masks office:value and requires identity).
    """
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close(); return False
    xml = orig_xml = zin.read("content.xml").decode("utf-8")
    spans = sorted(spans, key=lambda t: t[0])
    for (a1, b1, _), (a2, _, _) in zip(spans, spans[1:]):
        if b1 > a2:
            print(f"  ABORT {src.name}: overlapping spans at {a1}, {a2}")
            zin.close(); return False
    if len(spans) != expect:
        print(f"  ABORT {src.name}: {len(spans)} span(s), expected {expect}")
        zin.close(); return False
    for start, end, new in reversed(spans):
        xml = xml[:start] + new + xml[end:]
    print(f"  {len(spans)}x  span replacement(s) in {src.name}")
    if not _guards(orig_xml, xml, zin, src.name, allow_tag_change):
        zin.close(); return False
    ok = _write(src, dst, xml, zin, names)
    zin.close()
    return ok


def edit(src, dst, subs, expect, allow_tag_change: bool = False) -> bool:
    """Apply counted substitutions to `src`'s content.xml, writing `dst`.

    subs     [(old, new, want), ...] — literal strings, `want` occurrences each
    expect   total substitutions across the batch, as a second check on subs
    allow_tag_change  permit the tag sequence to change (adding a span, say).
                      The style and span-delta guards then apply instead.

    Returns True on success. On any failed guard, prints why and returns False
    WITHOUT touching `dst`.
    """
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close()
        return False
    xml = zin.read("content.xml").decode("utf-8")
    orig_xml = xml

    total = 0
    for old, new, want in subs:
        n = xml.count(old)
        if n != want:
            print(f"  ABORT {src.name}: {old[:60]!r} found {n}x, expected {want}x")
            zin.close()
            return False
        xml = xml.replace(old, new)
        total += n
        print(f"  {n}x  {old[:56]!r} -> {new[:56]!r}")
    if total != expect:
        print(f"  ABORT {src.name}: {total} substitutions, expected {expect}")
        zin.close()
        return False

    if not _guards(orig_xml, xml, zin, src.name, allow_tag_change):
        zin.close()
        return False
    ok = _write(src, dst, xml, zin, names)
    zin.close()
    return ok


# 1.16.0 (changelog 2026-12-28a; Martin's coordinator card Q6 on the Gemini review of PaperM_JoH v1_13: "Build
# subscript support"). A true subscript is an ODF <text:span> whose automatic text style sets
# style:text-position="sub 58%"; Unicode has no subscript capital letters, so "α_B" could only be typed as ASCII.
SUB_STYLE = "NRG_Subscript"
SUB_STYLE_XML = (f'<style:style style:name="{SUB_STYLE}" style:family="text">'
                 '<style:text-properties style:text-position="sub 58%"/></style:style>')
# an occurrence inside one of these elements is rewritten by another tool (field_sync, the sequence and reference
# fields LibreOffice recalculates), so a subscript there would be lost or would corrupt the value: refused
_SUB_FORBIDDEN_PARENTS = ("text:user-field-get", "text:sequence", "text:sequence-ref", "text:bookmark-ref",
                          "text:reference-ref", "text:variable-get", "text:expression")


def _sub_occurrences(xml: str, literal: str):
    """(text_offsets, attribute_offsets, forbidden_offsets) of `literal` at identifier boundaries: a match must not
    be preceded or followed by a letter, digit or underscore, so "L_B" does not match inside "TOL_BIAS"."""
    pat = re.compile(r"(?<![\w])" + re.escape(literal) + r"(?![\w])")
    text, attr, bad = [], [], []
    for m in pat.finditer(xml):
        lt, gt = xml.rfind("<", 0, m.start()), xml.rfind(">", 0, m.start())
        if lt > gt:
            attr.append(m.start())
            continue
        # the innermost element still open at this offset
        stack = []
        for t in re.finditer(r"<(/?)([\w:.-]+)[^>]*?(/?)>", xml[:m.start()]):
            if t.group(1):
                if stack and stack[-1] == t.group(2):
                    stack.pop()
            elif not t.group(3):
                stack.append(t.group(2))
        (bad if any(e in _SUB_FORBIDDEN_PARENTS for e in stack) else text).append(m.start())
    return text, attr, bad


def subscript(src, dst, items, expect: int) -> bool:
    """Write true subscripts: each text occurrence of `literal` becomes `base` followed by `sub` in a subscript span.

    items   [(literal, base, sub, want), ...]: e.g. ("α_B", "α", "B", 2) turns "α_B" into α with a subscript B, and
            ("L_B", "N", "β3", 6) turns "L_B" into N with a subscript β3. `want` counts TEXT occurrences only.
    expect  total conversions across the batch, a second check.

    Guards, each a refusal that leaves `dst` untouched: a count that differs from `want`; an occurrence inside a
    field or reference element (field_sync and LibreOffice rewrite those); an existing NRG_Subscript style with a
    different definition; then edit()'s structural guards (every style declared, spans balanced, no em-space) and
    the archive check. Occurrences inside attribute values (a field declaration's name or cached value) are left as
    they are and reported. The subscript style is added to the content's automatic styles if absent. No odfpy."""
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close()
        return False
    xml = orig_xml = zin.read("content.xml").decode("utf-8")
    m = re.search(rf'<style:style style:name="{SUB_STYLE}"[^>]*>.*?</style:style>', xml, re.S)
    if m and m.group(0) != SUB_STYLE_XML:
        print(f"  ABORT {src.name}: a {SUB_STYLE} style exists with another definition: {m.group(0)[:120]!r}")
        zin.close()
        return False
    total, spans = 0, []
    for literal, base, sub, want in items:
        if "_" not in literal and not sub:
            print(f"  ABORT {src.name}: {literal!r}: nothing to subscript")
            zin.close()
            return False
        text, attr, bad = _sub_occurrences(xml, literal)
        if bad:
            print(f"  ABORT {src.name}: {literal!r} sits inside a field or reference element {len(bad)}x "
                  f"(e.g. ...{xml[max(0, bad[0] - 60):bad[0] + 20]!r}); change it at its source")
            zin.close()
            return False
        if len(text) != want:
            print(f"  ABORT {src.name}: {literal!r} found {len(text)}x in text, expected {want}x")
            zin.close()
            return False
        if attr:
            print(f"  note: {literal!r} also in {len(attr)} attribute value(s), left as they are")
        new = f'{_xesc(base)}<text:span text:style-name="{SUB_STYLE}">{_xesc(sub)}</text:span>'
        spans += [(o, o + len(literal), new) for o in text]
        total += len(text)
        print(f"  {len(text)}x  {literal!r} -> {base} + subscript {sub!r}")
    if total != expect:
        print(f"  ABORT {src.name}: {total} subscript(s), expected {expect}")
        zin.close()
        return False
    spans.sort()
    for (a1, b1, _), (a2, _, _) in zip(spans, spans[1:]):
        if b1 > a2:
            print(f"  ABORT {src.name}: overlapping occurrences at {a1}, {a2}")
            zin.close()
            return False
    for a, b, new in reversed(spans):
        xml = xml[:a] + new + xml[b:]
    if total and not m:
        if "<office:automatic-styles/>" in xml:
            xml = xml.replace("<office:automatic-styles/>",
                              f"<office:automatic-styles>{SUB_STYLE_XML}</office:automatic-styles>", 1)
        elif "<office:automatic-styles>" in xml:
            xml = xml.replace("<office:automatic-styles>", "<office:automatic-styles>" + SUB_STYLE_XML, 1)
        else:
            print(f"  ABORT {src.name}: no <office:automatic-styles> to declare {SUB_STYLE} in")
            zin.close()
            return False
    if not _guards(orig_xml, xml, zin, src.name, allow_tag_change=True):
        zin.close()
        return False
    ok = _write(src, dst, xml, zin, names)
    zin.close()
    return ok


def _selftest_subscript() -> int:
    """Synthetic ODTs, written to a temp directory; the tier gate and the journal are bypassed for the temp files."""
    import tempfile as _tf
    g = globals()
    saved_gate, saved_journal = g["_tier_gate"], g["_journal"]
    g["_tier_gate"] = lambda *a, **k: True
    g["_journal"] = lambda *a, **k: None
    fails = []

    def mk(path, body, auto="<office:automatic-styles/>"):
        content = ('<?xml version="1.0" encoding="UTF-8"?><office:document-content '
                   'xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0" '
                   'xmlns:style="urn:oasis:names:tc:opendocument:xmlns:style:1.0" '
                   'xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0" office:version="1.3">'
                   f'{auto}<office:body><office:text>{body}</office:text></office:body></office:document-content>')
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.oasis.opendocument.text")
            z.writestr("content.xml", content, zipfile.ZIP_DEFLATED)
            z.writestr("styles.xml", '<office:document-styles xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"/>',
                       zipfile.ZIP_DEFLATED)
            z.writestr("META-INF/manifest.xml", "<manifest/>", zipfile.ZIP_DEFLATED)

    def check(name, cond):
        if not cond:
            fails.append(name)
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    try:
        with _tf.TemporaryDirectory() as d:
            d = pathlib.Path(d)
            body = ('<text:user-field-decls><text:user-field-decl office:value-type="string" office:string-value="x" '
                    'text:name="BASIS_TOL_BIAS_M"/></text:user-field-decls>'
                    '<text:p>The intercept, α_B = β₃·d, and L_B (months); TOL_BIAS and WL_B2 stay.</text:p>'
                    '<text:p>Again α_B.</text:p>')
            mk(d / "a.odt", body)
            check("count mismatch refused", not subscript(d / "a.odt", d / "b.odt", [("α_B", "α", "B", 1)], 1)
                  and not (d / "b.odt").exists())
            check("expect mismatch refused", not subscript(d / "a.odt", d / "b.odt", [("α_B", "α", "B", 2)], 3))
            check("converts two literals", subscript(d / "a.odt", d / "b.odt",
                                                     [("α_B", "α", "B", 2), ("L_B", "N", "β3", 1)], 3))
            x = zipfile.ZipFile(d / "b.odt").read("content.xml").decode("utf-8")
            check("subscript spans written", x.count(f'<text:span text:style-name="{SUB_STYLE}">B</text:span>') == 2
                  and f'N<text:span text:style-name="{SUB_STYLE}">β3</text:span> (months)' in x)
            check("style declared once", x.count(f'style:name="{SUB_STYLE}"') == 1 and SUB_STYLE_XML in x)
            check("boundaries respected (TOL_BIAS, WL_B2, field name)", "TOL_BIAS and WL_B2" in x
                  and 'text:name="BASIS_TOL_BIAS_M"' in x)
            check("readable text", "αB = β₃·d" in read_text(d / "b.odt"))
            check("idempotent: a second pass finds none", subscript(d / "b.odt", d / "c.odt", [("α_B", "α", "B", 0)], 0))
            x2 = zipfile.ZipFile(d / "c.odt").read("content.xml").decode("utf-8")
            check("existing style reused, not duplicated", x2.count(f'style:name="{SUB_STYLE}"') == 1)
            mk(d / "f.odt", '<text:p>v <text:user-field-get text:name="k">α_B</text:user-field-get></text:p>')
            check("inside a field refused", not subscript(d / "f.odt", d / "g.odt", [("α_B", "α", "B", 1)], 1))
            mk(d / "s.odt", "<text:p>α_B</text:p>",
               auto=f'<office:automatic-styles><style:style style:name="{SUB_STYLE}" style:family="text">'
                    '<style:text-properties style:text-position="super 58%"/></style:style></office:automatic-styles>')
            check("conflicting style refused", not subscript(d / "s.odt", d / "t.odt", [("α_B", "α", "B", 1)], 1))
            with zipfile.ZipFile(d / "b.odt") as z:
                check("archive: mimetype first and stored", z.namelist()[0] == "mimetype"
                      and z.getinfo("mimetype").compress_type == zipfile.ZIP_STORED)
    finally:
        g["_tier_gate"], g["_journal"] = saved_gate, saved_journal
    print(f"odt_edit subscript selftest: {'OK' if not fails else 'FAILED ' + ', '.join(fails)}")
    return 1 if fails else 0


def read_text(src) -> str:
    """content.xml with tags stripped — for locating a passage, never for writing."""
    xml = zipfile.ZipFile(src).read("content.xml").decode("utf-8")
    return re.sub(r"<[^>]+>", "", xml)


def edit_entries(src, dst, entry_subs: dict, expect: int) -> bool:
    """Counted substitutions inside NON-content.xml archive entries.

    entry_subs = {"Object 46/content.xml": [(old, new, want), ...], ...}

    For embedded formula objects. Each edited part must still parse as XML —
    the tag-sequence guard is meaningless here because changing <mi>D</mi> to
    <msub><mi>z</mi><mn>0</mn></msub> is precisely a markup change — and the
    substitution counts do the rest of the work.

    An ODF equation stores the expression TWICE: once as MathML, which is what
    renders, and once as a StarMath annotation, which is what you get back when
    you double-click it. Change one and not the other and the formula silently
    reverts the next time anyone edits it. Pass both substitutions for each part.
    """
    import xml.etree.ElementTree as ET
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    if not _tier_gate(dst, tag_change=True):
        return False
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close(); return False
    missing = [k for k in entry_subs if k not in names]
    if missing:
        print(f"  ABORT {src.name}: no such entry {missing}")
        zin.close(); return False

    edited, total = {}, 0
    for entry, subs in entry_subs.items():
        text = zin.read(entry).decode("utf-8")
        for old, new, want in subs:
            n = text.count(old)
            if n != want:
                print(f"  ABORT {src.name} [{entry}]: {old[:44]!r} found {n}x, "
                      f"expected {want}x")
                zin.close(); return False
            text = text.replace(old, new)
            total += n
        try:
            ET.fromstring(text)
        except ET.ParseError as exc:
            print(f"  ABORT {src.name} [{entry}]: not well-formed after edit — {exc}")
            zin.close(); return False
        if EM_SPACE in text:
            print(f"  ABORT {src.name} [{entry}]: em-space (U+2003) present")
            zin.close(); return False
        edited[entry] = text.encode("utf-8")
        print(f"  {sum(w for _, _, w in subs)}x  {entry}")
    if total != expect:
        print(f"  ABORT {src.name}: {total} substitutions, expected {expect}")
        zin.close(); return False

    tmp = pathlib.Path(tempfile.gettempdir()) / (dst.name + ".ziptmp")
    with zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            payload = edited.get(info.filename) or zin.read(info.filename)
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            ni.external_attr = info.external_attr
            ni.compress_type = (zipfile.ZIP_STORED if info.filename == "mimetype"
                                else zipfile.ZIP_DEFLATED)
            zout.writestr(ni, payload)
    zin.close()
    zo = zipfile.ZipFile(tmp)
    ok = (zo.namelist() == names
          and zo.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
          and zo.testzip() is None)
    zo.close()
    if not ok:
        print(f"  ABORT {src.name}: archive verification failed")
        tmp.unlink(); return False
    _jb = _md5_of(dst)
    with open(tmp, "rb") as a, open(dst, "wb") as b:
        shutil.copyfileobj(a, b)
    _journal(dst, _jb)          # 2026-11-24 (R47): the write journal
    tmp.unlink()
    print(f"  OK  {dst.name}  ({dst.stat().st_size} bytes, {len(names)} entries)")
    return True

# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------
def insert_figure(src, dst, image_path, before: str, caption: str,
                  width_cm: float, height_cm: float,
                  outer_style: str = "fr10", inner_style: str = "fr18",
                  para_style: str = "Cap", run_style: str = "T79",
                  frame_prefix: str = "NRGFrame", layout: str = "nested") -> bool:
    """Insert a captioned, auto-numbered figure before the marker `before`.

    WHY THIS IS NOT edit()

      edit() rewrites text inside content.xml and guarantees the archive is
      otherwise untouched. A figure is three coordinated changes to DIFFERENT
      parts of the package:

        1. the image becomes a new zip entry under Pictures/
        2. META-INF/manifest.xml must declare it, with its media type
        3. content.xml gains draw:frame / draw:image markup referring to it

      Get (2) wrong and LibreOffice opens the document with a grey box where the
      picture should be, or refuses to open it at all — and neither failure is
      visible in a text extraction, which is how a broken figure would otherwise
      reach a PDF export unnoticed.

    THE MARKUP MIRRORS THE DOCUMENT'S OWN

      report9 wraps every figure in an outer text-box frame carrying the caption
      and an inner frame carrying the image, and numbers it with a
      <text:sequence text:name="Figure"> field rather than a typed digit. That
      field is why figure numbers renumber themselves when a figure is inserted,
      and it is why this function must emit one: a typed number would be correct
      on the day and wrong after the next insertion. All four style names default
      to the ones report9 already declares, so the declared-style guard passes
      and the new figure looks like its neighbours.

    THE CAPTION TEXT IS THE PART AFTER THE COLON. "Figure N: " is generated.

    layout="nested" (default) emits report9's form above. layout="plain" emits
    report10's: a para_style paragraph holding ONE image frame (inner_style,
    anchor paragraph, style:rel-width="100%"), then a second para_style paragraph
    carrying the run_style spans and the sequence field. outer_style is unused
    and unchecked in that layout; pass inner_style="fr6", run_style="T29" for
    report10.

    Returns True on success; on any failed guard prints why and leaves dst alone.
    """
    import hashlib
    import xml.etree.ElementTree as ET

    src, dst, image_path = pathlib.Path(src), pathlib.Path(dst), pathlib.Path(image_path)
    if not _tier_gate(dst, tag_change=True):
        return False
    if not image_path.exists():
        print(f"  ABORT: no such image {image_path}")
        return False
    blob = image_path.read_bytes()
    ext = image_path.suffix.lower()
    media = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}.get(ext)
    if media is None:
        print(f"  ABORT: unsupported image type {ext}")
        return False

    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close(); return False

    pic = f"Pictures/NRG{hashlib.sha1(blob).hexdigest()[:24].upper()}{ext}"
    if pic in names:
        print(f"  ABORT: {pic} already in the archive — the image is already embedded")
        zin.close(); return False

    xml = orig_xml = zin.read("content.xml").decode("utf-8")
    if xml.count(before) != 1:
        print(f"  ABORT: marker found {xml.count(before)}x, expected exactly 1")
        zin.close(); return False

    if layout not in ("nested", "plain"):
        print(f"  ABORT: unknown layout {layout!r} (nested | plain)")
        zin.close(); return False
    frame_styles = (outer_style, inner_style) if layout == "nested" else (inner_style,)
    for st in frame_styles:
        if f'draw:style-name="{st}"' not in xml:
            print(f"  ABORT: frame style {st} is not used in this document")
            zin.close(); return False
    for st in (para_style, run_style):
        if f'text:style-name="{st}"' not in xml:
            print(f"  ABORT: text style {st} is not used in this document")
            zin.close(); return False

    name = f"{frame_prefix}{hashlib.sha1(blob).hexdigest()[:6]}"
    caption_spans = (
        f'<text:span text:style-name="{run_style}">Figure </text:span>'
        f'<text:span text:style-name="{run_style}">'
        f'<text:sequence text:name="Figure" text:formula="ooow:Figure+1" '
        f'style:num-format="1">0</text:sequence></text:span>'
        f'<text:span text:style-name="{run_style}">: </text:span>{caption}'
    )
    if layout == "plain":
        figure = (
            f'<text:p text:style-name="{para_style}">'
            f'<draw:frame draw:style-name="{inner_style}" draw:name="{name}Img" '
            f'text:anchor-type="paragraph" svg:x="0cm" svg:y="0.217cm" '
            f'svg:width="{width_cm:.3f}cm" style:rel-width="100%" '
            f'svg:height="{height_cm:.3f}cm" style:rel-height="scale" '
            f'draw:z-index="0">'
            f'<draw:image xlink:href="{pic}" xlink:type="simple" xlink:show="embed" '
            f'xlink:actuate="onLoad" draw:mime-type="{media}"/></draw:frame>'
            f'</text:p>'
            f'<text:p text:style-name="{para_style}">{caption_spans}</text:p>'
        )
    else:
        figure = (
            f'<text:p text:style-name="{para_style}">'
            f'<draw:frame draw:style-name="{outer_style}" draw:name="{name}Box" '
            f'text:anchor-type="char" svg:width="{width_cm:.3f}cm" '
            f'svg:height="{height_cm + 2.2:.3f}cm" style:rel-height="scale-min" '
            f'draw:z-index="0"><draw:text-box>'
            f'<text:p text:style-name="{para_style}">'
            f'<draw:frame draw:style-name="{inner_style}" draw:name="{name}Img" '
            f'text:anchor-type="paragraph" svg:width="{width_cm:.3f}cm" '
            f'svg:height="{height_cm:.3f}cm" style:rel-height="scale" '
            f'draw:z-index="1">'
            f'<draw:image xlink:href="{pic}" xlink:type="simple" xlink:show="embed" '
            f'xlink:actuate="onLoad" draw:mime-type="{media}"/></draw:frame>'
            f'{caption_spans}'
            f'</text:p></draw:text-box></draw:frame></text:p>'
        )
    xml = xml.replace(before, figure + before, 1)

    man = zin.read("META-INF/manifest.xml").decode("utf-8")
    entry = (f'<manifest:file-entry manifest:full-path="{pic}" '
             f'manifest:media-type="{media}"/>')
    if "</manifest:manifest>" not in man:
        print("  ABORT: manifest has no closing element")
        zin.close(); return False
    man_new = man.replace("</manifest:manifest>", entry + "</manifest:manifest>", 1)
    try:
        ET.fromstring(man_new)
    except ET.ParseError as exc:
        print(f"  ABORT: manifest would not parse after the edit ({exc})")
        zin.close(); return False

    if EM_SPACE in xml:
        print("  ABORT: em-space (U+2003) present")
        zin.close(); return False
    b_open, b_close = _span_balance(orig_xml)
    a_open, a_close = _span_balance(xml)
    if (a_open - b_open) != (a_close - b_close):
        print("  ABORT: edit unbalances spans")
        zin.close(); return False

    tmp = pathlib.Path(tempfile.gettempdir()) / (dst.name + ".building")
    with zipfile.ZipFile(tmp, "w") as zout:
        for n in names:
            data = zin.read(n)
            if n == "content.xml":
                data = xml.encode("utf-8")
            elif n == "META-INF/manifest.xml":
                data = man_new.encode("utf-8")
            zi = zipfile.ZipInfo(n, date_time=zin.getinfo(n).date_time)
            zi.compress_type = (zipfile.ZIP_STORED if n == "mimetype"
                                else zipfile.ZIP_DEFLATED)
            zout.writestr(zi, data)
        zout.writestr(zipfile.ZipInfo(pic), blob, zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(tmp) as chk:
        if chk.testzip() is not None:
            print("  ABORT: rebuilt archive fails testzip()")
            zin.close(); return False
        if chk.namelist()[0] != "mimetype":
            print("  ABORT: mimetype is no longer first")
            zin.close(); return False
        if pic not in chk.namelist():
            print("  ABORT: the picture did not make it into the archive")
            zin.close(); return False
    _jb = _md5_of(dst)
    shutil.copyfile(tmp, dst)
    _journal(dst, _jb)          # 2026-11-24 (R47): the write journal
    zin.close()
    print(f"  OK  {dst.name}  (+{pic}, {len(blob)} bytes; "
          f"{len(names) + 1} entries)")
    print("      the caption carries a sequence FIELD; open in LibreOffice and "
          "Tools > Update > Fields to render its number")
    return True


def add_pictures(src, dst, images: dict, subs, expect: int) -> bool:
    """1.11.0: add image members and apply counted substitutions that refer to them.

    images   {"Pictures/<name>.png": path_on_disk} — each member must be new to the archive
    subs     [(old, new, want), ...] as in edit(); the caller's markup references the members
    expect   total substitutions, as in edit()
    The tag sequence may change (the markup adds frames); _guards then checks that every style the
    edit introduces is declared and that spans balance. The manifest gains one file-entry per member
    and must still parse. The rebuilt archive keeps every existing entry in order, mimetype STORED
    first, with the new members appended, and must pass testzip(). Returns True on success."""
    import xml.etree.ElementTree as ET
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    if not _tier_gate(dst, tag_change=True):
        return False
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close(); return False
    media_of = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
    blobs = {}
    for member, path in images.items():
        path = pathlib.Path(path)
        media = media_of.get(path.suffix.lower())
        if not member.startswith("Pictures/") or media is None or not path.exists():
            print(f"  ABORT: {member} <- {path}: not a Pictures/ member, an unsupported type or no such file")
            zin.close(); return False
        if member in names:
            print(f"  ABORT: {member} is already in the archive")
            zin.close(); return False
        blobs[member] = (path.read_bytes(), media)
    xml = orig_xml = zin.read("content.xml").decode("utf-8")
    total = 0
    for old, new, want in subs:
        n = xml.count(old)
        if n != want:
            print(f"  ABORT {src.name}: {old[:60]!r} found {n}x, expected {want}x")
            zin.close(); return False
        xml = xml.replace(old, new)
        total += n
    if total != expect:
        print(f"  ABORT {src.name}: {total} substitutions, expected {expect}")
        zin.close(); return False
    for member in blobs:
        if xml.count(f'xlink:href="{member}"') != 1:
            print(f"  ABORT: {member} is referenced {xml.count(member)}x in content.xml, expected once")
            zin.close(); return False
    if not _guards(orig_xml, xml, zin, src.name, True):
        zin.close(); return False
    man = zin.read("META-INF/manifest.xml").decode("utf-8")
    entries = "".join(f'<manifest:file-entry manifest:full-path="{m}" manifest:media-type="{md}"/>'
                      for m, (_, md) in blobs.items())
    if man.count("</manifest:manifest>") != 1:
        print("  ABORT: manifest has no single closing element")
        zin.close(); return False
    man_new = man.replace("</manifest:manifest>", entries + "</manifest:manifest>")
    try:
        ET.fromstring(man_new)
    except ET.ParseError as exc:
        print(f"  ABORT: manifest would not parse after the edit ({exc})")
        zin.close(); return False
    tmp = pathlib.Path(tempfile.gettempdir()) / (dst.name + ".ziptmp")
    with zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            payload = (xml.encode("utf-8") if info.filename == "content.xml"
                       else man_new.encode("utf-8") if info.filename == "META-INF/manifest.xml"
                       else zin.read(info.filename))
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            ni.external_attr = info.external_attr
            ni.compress_type = (zipfile.ZIP_STORED if info.filename == "mimetype"
                                else zipfile.ZIP_DEFLATED)
            zout.writestr(ni, payload)
        for member, (blob, _) in blobs.items():
            zout.writestr(zipfile.ZipInfo(member), blob, zipfile.ZIP_DEFLATED)
    zo = zipfile.ZipFile(tmp)
    ok = (zo.namelist() == names + list(blobs)
          and zo.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
          and zo.testzip() is None)
    zo.close()
    zin.close()
    if not ok:
        print(f"  ABORT {src.name}: archive verification failed")
        tmp.unlink(); return False
    _jb = _md5_of(dst)
    with open(tmp, "rb") as a, open(dst, "wb") as b:
        shutil.copyfileobj(a, b)
    _journal(dst, _jb)          # 2026-11-24 (R47): the write journal
    tmp.unlink()
    print(f"  OK  {dst.name}  (+{len(blobs)} picture(s), {total} substitution(s); {len(names) + len(blobs)} entries)")
    return True


# ═══════════════════════════════════════════════════════════════════════════════
# TABLE INSERTION
# ═══════════════════════════════════════════════════════════════════════════════

# Block elements an insertion point must not be INSIDE. The Figure 12 insert of
# 2026-09-19 landed inside a text:span inside a text:p; the archive rezipped,
# LibreOffice opened the file, pandoc silently dropped the figure and no gate
# noticed. A table spliced into a paragraph is invalid ODF the same way.
_BLOCK_ELEMENTS = (
    "text:p", "text:h", "text:span", "text:a", "text:list", "text:list-item",
    "table:table", "table:table-row", "table:table-cell",
    "table:table-header-rows", "draw:frame", "draw:text-box",
    "office:annotation",
)


def _xesc(t) -> str:
    """XML-escape a cell value or caption. Cells are DATA, never markup."""
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def _block_boundary(prefix: str) -> str | None:
    """Return the name of the first element still OPEN at `prefix`'s end.

    None means every block element opened before the insertion point has been
    closed, i.e. the point sits between two block-level siblings and a
    <table:table> may legally be placed there. The negative lookahead excludes
    self-closing tags (<text:p .../> is an empty paragraph, opened and closed).
    """
    for tag in _BLOCK_ELEMENTS:
        # (?![\w:-]) not \b: "\b" after "table:table" matches before the hyphen
        # of <table:table-row>, so the open count came back 350 against 4 closed
        # on the first live call. The same trap sits under text:list /
        # text:list-item and table:table-cell.
        opens = len(re.findall(rf"<{re.escape(tag)}(?![\w:-])(?![^>]*/>)", prefix))
        closes = len(re.findall(rf"</{re.escape(tag)}>", prefix))
        if opens != closes:
            return f"{tag} ({opens} open, {closes} closed)"
    return None


def _parse_template_table(xml: str, name: str):
    """Pull a table's shape out of content.xml: columns, row styles, cell styles.

    Returns (columns_xml, n_cols, header_wrapped, rows) where rows is a list of
    {"row_style", "cells": [{"cell_style", "para_style"}]} in document order,
    the first being the header row. Everything the new table emits comes from
    here, so every style name it uses is one the document already declares —
    the declared-style guard cannot fail on a style this function chose.
    """
    m = re.search(rf'<table:table table:name="{re.escape(name)}"[^>]*>', xml)
    if m is None:
        return None, f"template table {name!r} is not in this document"
    body = xml[m.end():]
    end = body.find("</table:table>")
    if end < 0:
        return None, f"template table {name!r} has no closing element"
    tpl = body[:end]
    if "<table:table " in tpl:
        return None, f"template table {name!r} contains a nested table"

    cols = re.findall(r"<table:table-column\b[^>]*/>", tpl)
    n_cols = 0
    for c in cols:
        r = re.search(r'table:number-columns-repeated="(\d+)"', c)
        n_cols += int(r.group(1)) if r else 1
    if not cols:
        return None, f"template table {name!r} declares no columns"

    header_wrapped = "<table:table-header-rows>" in tpl
    rows = []
    for row in re.findall(r"<table:table-row\b.*?</table:table-row>", tpl, re.S):
        rs = re.search(r'<table:table-row\b[^>]*table:style-name="([^"]+)"', row)
        cells = []
        for cell in re.findall(r"<table:table-cell\b.*?</table:table-cell>", row, re.S):
            cs = re.search(r'<table:table-cell\b[^>]*table:style-name="([^"]+)"', cell)
            ps = re.search(r'<text:p\b[^>]*text:style-name="([^"]+)"', cell)
            cells.append({"cell_style": cs.group(1) if cs else None,
                          "para_style": ps.group(1) if ps else None})
        rows.append({"row_style": rs.group(1) if rs else None, "cells": cells})
    if len(rows) < 2:
        return None, (f"template table {name!r} has {len(rows)} row(s); a header row "
                      f"and at least one body row are needed to copy both styles")
    return (cols, n_cols, header_wrapped, rows), None


def _image_size(blob: bytes):
    """(format, (width, height)) for PNG or baseline/progressive JPEG bytes; (None, None)
    otherwise. Read from the headers, so odt_edit stays free of an imaging dependency."""
    if blob[:8] == b"\x89PNG\r\n\x1a\n":
        return "png", (int.from_bytes(blob[16:20], "big"), int.from_bytes(blob[20:24], "big"))
    if blob[:2] != b"\xff\xd8":
        return None, None
    i = 2
    while i + 9 < len(blob):
        if blob[i] != 0xFF:
            return "jpeg", None
        marker = blob[i + 1]
        if marker == 0xFF:                       # fill byte
            i += 1
            continue
        if marker in (0x01,) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        seglen = int.from_bytes(blob[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                      0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
            h = int.from_bytes(blob[i + 5:i + 7], "big")
            w = int.from_bytes(blob[i + 7:i + 9], "big")
            return "jpeg", (w, h)
        i += 2 + seglen
    return "jpeg", None


def replace_image(src, dst, member: str, image_path, aspect_tol: float = 0.005) -> bool:
    """Put new bytes under an existing embedded picture, writing dst (never src).

    For a picture that is not a pipeline output, which reembed_figures cannot place (it
    matches by an output's git history and rewrites in place), and for the papers' resampled
    copies (tools/reembed_paper_figures.py). PNG or JPEG; the bytes must be in the format
    the member's extension declares. content.xml, styles and the
    manifest are copied byte for byte: only `member` changes, so the frame, its caption and
    its anchoring are untouched. Refused when the new image's aspect differs from the frame's
    svg:width/svg:height by more than aspect_tol - stretching looks deliberate - and when
    `member` is not referenced by exactly one frame.
    """
    src, dst, image_path = pathlib.Path(src), pathlib.Path(dst), pathlib.Path(image_path)
    if src.resolve() == dst.resolve():
        print(f"  ABORT: dst is src - write a new version"); return False
    blob = image_path.read_bytes()
    fmt, size = _image_size(blob)
    if fmt is None or size is None:
        print(f"  ABORT: {image_path.name} is not a PNG or JPEG whose size can be read"); return False
    want = {".png": "png", ".jpg": "jpeg", ".jpeg": "jpeg"}.get(pathlib.PurePath(member).suffix.lower())
    if want != fmt:
        print(f"  ABORT: {image_path.name} is {fmt.upper()} but {member} is declared "
              f"{(want or 'another type').upper()} - encode it in the member's own format")
        return False
    w_px, h_px = size
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry"); zin.close(); return False
    if member not in names:
        print(f"  ABORT: {member} is not in {src.name}"); zin.close(); return False
    xml = zin.read("content.xml").decode("utf-8")
    frames = re.findall(r'<draw:frame\b([^>]*)>\s*<draw:image\b[^>]*?xlink:href="'
                        + re.escape(member) + '"', xml, re.S)
    if len(frames) != 1:
        print(f"  ABORT: {member} is referenced by {len(frames)} frame(s), expected 1")
        zin.close(); return False
    wm = re.search(r'svg:width="([\d.]+)(cm|in|mm|pt)"', frames[0])
    hm = re.search(r'svg:height="([\d.]+)(cm|in|mm|pt)"', frames[0])
    if not (wm and hm and wm.group(2) == hm.group(2)):
        print("  ABORT: the frame's size could not be read"); zin.close(); return False
    frame_aspect, img_aspect = float(wm.group(1)) / float(hm.group(1)), w_px / h_px
    if abs(img_aspect - frame_aspect) / frame_aspect > aspect_tol:
        print(f"  ABORT: image aspect {img_aspect:.4f} does not fit the frame's "
              f"{frame_aspect:.4f} ({wm.group(0)} {hm.group(0)})"); zin.close(); return False
    if not _tier_gate(dst, tag_change=False):
        zin.close(); return False
    tmp = pathlib.Path(tempfile.gettempdir()) / (dst.name + ".ziptmp")
    with zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            payload = blob if info.filename == member else zin.read(info.filename)
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            ni.external_attr = info.external_attr
            ni.compress_type = info.compress_type
            zout.writestr(ni, payload)
    with zipfile.ZipFile(tmp) as zo:
        ok = (zo.namelist() == names
              and zo.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
              and zo.testzip() is None
              and zo.read("content.xml") == zin.read("content.xml")
              and zo.read(member) == blob)
    zin.close()
    if not ok:
        print(f"  ABORT {src.name}: archive verification failed"); tmp.unlink(); return False
    _jb = _md5_of(dst)
    shutil.copyfile(tmp, dst)
    _journal(dst, _jb)          # 2026-11-24 (R47): the write journal
    tmp.unlink()
    print(f"  OK  {dst.name}  ({member} replaced, {w_px}x{h_px}; content.xml unchanged)")
    return True


def replace_formula_previews(src, dst, previews: dict, frame_sizes: dict | None = None) -> bool:
    """Put regenerated preview metafiles under embedded formulas, writing dst (never src).

    A formula object's `ObjectReplacements/Object N` is the picture LibreOffice prints and
    exports to PDF; it is NOT redrawn from the formula unless LibreOffice Math is installed
    and the object is re-laid out. When a formula's content.xml is edited (edit_entries) on a
    machine without Math, the preview keeps showing the old formula (report8, 2026-12-16:
    `D` in the PDF where the formula says `z`). Regenerate the previews in a scratch copy
    with LibreOffice Math, then bring ONLY those members back with this.

    previews: {"ObjectReplacements/Object N": bytes} - each must be an existing member, a
    StarView metafile (VCLMTF), and referenced by exactly one frame's draw:image beside a
    draw:object "./Object N". frame_sizes: optional {member: (svg_width, svg_height)} taken
    from the regenerated copy, applied to that frame only - a re-laid-out formula can be
    wider, and an unchanged frame would squash it. Nothing else in content.xml may change,
    and every other member is copied byte for byte.
    """
    src, dst = pathlib.Path(src), pathlib.Path(dst)
    frame_sizes = frame_sizes or {}
    if src.resolve() == dst.resolve():
        print("  ABORT: dst is src - write a new version"); return False
    if set(frame_sizes) - set(previews):
        print("  ABORT: frame_sizes names a member that previews does not"); return False
    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry"); zin.close(); return False
    xml0 = zin.read("content.xml").decode("utf-8")
    xml = xml0
    for member, blob in previews.items():
        m = re.fullmatch(r"ObjectReplacements/Object (\d+)", member)
        if not m:
            print(f"  ABORT: {member} is not an ObjectReplacements/Object N member"); zin.close(); return False
        if member not in names:
            print(f"  ABORT: {member} is not in {src.name}"); zin.close(); return False
        if not blob.startswith(b"VCLMTF"):
            print(f"  ABORT: the bytes for {member} are not a StarView metafile"); zin.close(); return False
        pat = (r'(<draw:frame\b[^>]*>)\s*<draw:object\b[^>]*xlink:href="\./Object ' + m.group(1)
               + r'"[^>]*/>\s*<draw:image\b[^>]*xlink:href="\./' + re.escape(member) + '"')
        hits = list(re.finditer(pat, xml))
        if len(hits) != 1:
            print(f"  ABORT: {member} is the preview of {len(hits)} formula frame(s), expected 1")
            zin.close(); return False
        if member in frame_sizes:
            w, h = frame_sizes[member]
            if not all(re.fullmatch(r"[\d.]+(cm|in|mm|pt)", v) for v in (w, h)):
                print(f"  ABORT: frame size {w} x {h} is not a length"); zin.close(); return False
            tag = hits[0].group(1)
            new = re.sub(r'svg:height="[^"]*"', f'svg:height="{h}"',
                         re.sub(r'svg:width="[^"]*"', f'svg:width="{w}"', tag, count=1), count=1)
            if new.count("svg:width=") != 1 or new.count("svg:height=") != 1:
                print(f"  ABORT: the frame of {member} has no single svg:width/svg:height"); zin.close(); return False
            xml = xml[:hits[0].start(1)] + new + xml[hits[0].end(1):]
    # Only svg:width/svg:height on the named frames may differ.
    strip = lambda s: re.sub(r'svg:(width|height)="[^"]*"', "", s)
    if strip(xml) != strip(xml0):
        print("  ABORT: content.xml changed beyond frame sizes"); zin.close(); return False
    if not _tier_gate(dst, tag_change=False):
        zin.close(); return False
    data = xml.encode("utf-8")
    tmp = pathlib.Path(tempfile.gettempdir()) / (dst.name + ".ziptmp")
    with zipfile.ZipFile(tmp, "w") as zout:
        for info in zin.infolist():
            payload = (previews[info.filename] if info.filename in previews
                       else data if info.filename == "content.xml" else zin.read(info.filename))
            ni = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            ni.external_attr = info.external_attr
            ni.compress_type = info.compress_type
            zout.writestr(ni, payload)
    with zipfile.ZipFile(tmp) as zo:
        ok = (zo.namelist() == names
              and zo.getinfo("mimetype").compress_type == zipfile.ZIP_STORED
              and zo.testzip() is None
              and all(zo.read(k) == v for k, v in previews.items())
              and all(zo.read(n) == zin.read(n) for n in names
                      if n not in previews and n != "content.xml"))
    zin.close()
    if not ok:
        print(f"  ABORT {src.name}: archive verification failed"); tmp.unlink(); return False
    _jb = _md5_of(dst)
    shutil.copyfile(tmp, dst)
    _journal(dst, _jb)          # 2026-11-24 (R47): the write journal
    tmp.unlink()
    print(f"  OK  {dst.name}  ({len(previews)} formula preview(s) replaced, "
          f"{len(frame_sizes)} frame size(s) updated)")
    return True


def insert_table(src, dst, before: str, header, rows, template_table: str,
                 caption: str, table_name: str | None = None,
                 caption_para_style: str = "Cap",
                 caption_run_style: str = "T75",
                 caption_letter_style: str | None = None,
                 letter: str = "", seq_ref_name: str | None = None,
                 seq_fallback: str = "0",
                 caption_is_markup: bool = False,
                 trailing_blank: bool = True,
                 template_from=None) -> bool:
    """Insert a captioned table before the marker `before`, styled like a neighbour.

    WHY THIS IS NOT edit()

      A table is not text. Its cells carry per-row, per-column AUTOMATIC styles
      (Table5.C4 and no other name will do), its column widths live in a run of
      <table:table-column> elements that must total the header width, and its
      caption is a numbering FIELD, not a typed digit. Hand-assembling that in a
      one-off script — which is how Table 1.4b went in — gets the document open
      and looking right while leaving four different ways to be quietly wrong.

    HOW THE STYLING IS CHOSEN: IT ISN'T

      `template_table` names a table ALREADY IN THE DOCUMENT with the same
      column count. Its column elements are copied verbatim, its header row
      supplies the header styling and its body rows supply the body styling. A
      new table therefore cannot reference a style the document has not
      declared, and it matches its neighbours without anyone choosing a font.
      If the new table has more rows than the template, the template's LAST body
      row's styles are reused for the overflow — those names are declared, which
      an extrapolated "Table5.C9" would not be.

    THE CAPTION

      Two forms, chosen by `letter`:

        letter=""   a table with its OWN NUMBER. Emits a <text:sequence
                    text:name="Table"> field, so every later table renumbers
                    itself. Use this by default.
        letter="b"  a lettered member of an existing group (1.4a, 1.4b, ...).
                    Emits a <text:sequence-ref> to `seq_ref_name` plus the
                    literal letter. Note what this costs: the letter is PLAIN
                    TEXT, so reference_lint cannot pin it, repoint_refs cannot
                    move it, and tools/reference_index_table.csv will not record
                    the table at all. Only use it to extend a group that already
                    exists.

      `caption` is the text AFTER the number and separator; "Table N: " is
      generated. It is XML-escaped unless caption_is_markup is set.

      caption=None (1.13.0) writes NO caption: no sequence field, no number. Use it
      only for a table of words with no numbers in it (Martin, 2026-12-08, T-174).
      A numbered table must have a caption and a source CSV (R23).

    A TEMPLATE FROM ANOTHER DOCUMENT (1.13.0)

      template_from=<path to an ODT> takes `template_table` from that document
      instead. The automatic styles the template uses (table, column, row, cell)
      are copied into this document's automatic styles under the same names; a
      name this document already declares is reused only if its definition is
      identical, otherwise the insert is refused. Paragraph styles are NOT copied:
      they must already be declared here, which the declared-style guard checks.

    Returns True on success; on any failed guard prints why and leaves dst alone.
    """
    import xml.etree.ElementTree as ET

    src, dst = pathlib.Path(src), pathlib.Path(dst)
    if not _tier_gate(dst, tag_change=True):
        return False

    zin = zipfile.ZipFile(src)
    names = zin.namelist()
    if names[0] != "mimetype":
        print(f"  ABORT {src.name}: mimetype is not the first archive entry")
        zin.close(); return False
    xml = orig_xml = zin.read("content.xml").decode("utf-8")
    tpl_xml = xml
    if template_from is not None:
        with zipfile.ZipFile(template_from) as ztpl:
            tpl_xml = ztpl.read("content.xml").decode("utf-8")

    # ── the marker ────────────────────────────────────────────────────────────
    n = xml.count(before)
    if n != 1:
        print(f"  ABORT: marker found {n}x, expected exactly 1")
        zin.close(); return False
    open_el = _block_boundary(xml[:xml.index(before)])
    if open_el is not None:
        print(f"  ABORT: the marker is inside an open {open_el} — a table cannot be "
              f"placed there. Move the marker to the start of a block-level "
              f"element (a <text:p ...> or <table:table ...> opening tag).")
        zin.close(); return False

    # ── the template ──────────────────────────────────────────────────────────
    shape, err = _parse_template_table(tpl_xml, template_table)
    if shape is None:
        print(f"  ABORT: {err}")
        zin.close(); return False
    cols, n_cols, header_wrapped, tpl_rows = shape
    if n_cols != len(header):
        print(f"  ABORT: template {template_table!r} has {n_cols} column(s), "
              f"header has {len(header)}. Pick a template of the right width — "
              f"this tool copies column widths, it does not invent them.")
        zin.close(); return False
    bad = [i for i, r in enumerate(rows) if len(r) != len(header)]
    if bad:
        print(f"  ABORT: row(s) {bad} do not have {len(header)} cell(s)")
        zin.close(); return False
    if not rows:
        print("  ABORT: no data rows")
        zin.close(); return False

    # ── the name ──────────────────────────────────────────────────────────────
    used = set(re.findall(r'<table:table table:name="([^"]+)"', xml))
    if table_name is None:
        # Both namespaces must be free. report9 had Table3 unused while
        # refTable3 was live (it is the 1.4a-d group's sequence, declared on
        # Table4's caption), so allocating on table:name alone handed back a
        # name whose own-number caption could not be built.
        i = 1
        while f"Table{i}" in used or f'text:ref-name="refTable{i}"' in xml:
            i += 1
        table_name = f"Table{i}"
        print(f"  table:name not given; allocated {table_name}")
    elif table_name in used:
        print(f"  ABORT: table:name {table_name!r} is already used in this document")
        zin.close(); return False

    # ── caption styles must already be in use ─────────────────────────────────
    for st in (() if caption is None else
               (caption_para_style, caption_run_style,
                caption_letter_style or caption_run_style)):
        if f'text:style-name="{st}"' not in xml:
            print(f"  ABORT: text style {st} is not used in this document")
            zin.close(); return False

    # ── the caption ───────────────────────────────────────────────────────────
    lstyle = caption_letter_style or caption_run_style
    body_text = "" if caption is None else (caption if caption_is_markup else _xesc(caption))
    if caption is None:
        number = ""
    elif letter:
        if not seq_ref_name:
            print("  ABORT: letter= needs seq_ref_name= (the group's sequence field)")
            zin.close(); return False
        if f'text:ref-name="{seq_ref_name}"' not in xml:
            print(f"  ABORT: no sequence named {seq_ref_name!r} in this document")
            zin.close(); return False
        number = (f'<text:span text:style-name="{caption_run_style}">'
                  f'<text:sequence-ref text:reference-format="value" '
                  f'text:ref-name="{seq_ref_name}">{seq_fallback}</text:sequence-ref>'
                  f'</text:span>'
                  f'<text:span text:style-name="{lstyle}">{_xesc(letter)}</text:span>')
        print(f"  note: lettered caption ({letter!r}) — the letter is plain text, so "
              f"reference_lint cannot pin it and repoint_refs cannot move it")
    else:
        ref = f"ref{table_name}"
        if f'text:ref-name="{ref}"' in xml:
            print(f"  ABORT: ref-name {ref!r} is already taken — pass a different "
                  f"table_name, or leave table_name unset and let this function "
                  f"allocate one whose ref-name is free too")
            zin.close(); return False
        number = (f'<text:span text:style-name="{caption_run_style}">'
                  f'<text:sequence text:ref-name="{ref}" text:name="Table" '
                  f'text:formula="ooow:Table+1" style:num-format="1">0</text:sequence>'
                  f'</text:span>')
    cap_xml = (f'<text:p text:style-name="{caption_para_style}">'
               f'<text:span text:style-name="{caption_run_style}">Table </text:span>'
               f'{number}'
               f'<text:span text:style-name="{caption_run_style}">: </text:span>'
               f'{body_text}</text:p>')
    if caption is None:
        cap_xml = ""
    elif trailing_blank:
        cap_xml += f'<text:p text:style-name="{caption_para_style}"/>'

    # ── the table ─────────────────────────────────────────────────────────────
    def _row(spec, values):
        cells = spec["cells"]
        out = []
        for i, v in enumerate(values):
            c = cells[i] if i < len(cells) else cells[-1]
            cs = f' table:style-name="{c["cell_style"]}"' if c["cell_style"] else ""
            ps = f' text:style-name="{c["para_style"]}"' if c["para_style"] else ""
            out.append(f'<table:table-cell{cs} office:value-type="string">'
                       f'<text:p{ps}>{_xesc(v)}</text:p></table:table-cell>')
        rs = f' table:style-name="{spec["row_style"]}"' if spec["row_style"] else ""
        return f"<table:table-row{rs}>" + "".join(out) + "</table:table-row>"

    tstyle = re.search(rf'<table:table table:name="{re.escape(template_table)}"'
                       rf'[^>]*table:style-name="([^"]+)"', tpl_xml)
    head = _row(tpl_rows[0], header)
    if header_wrapped:
        head = f"<table:table-header-rows>{head}</table:table-header-rows>"
    body = "".join(_row(tpl_rows[min(i + 1, len(tpl_rows) - 1)], r)
                   for i, r in enumerate(rows))
    if len(rows) > len(tpl_rows) - 1:
        print(f"  note: {len(rows)} data row(s) against the template's "
              f"{len(tpl_rows) - 1}; the overflow reuses the last body row's styles")
    tbl_xml = (f'<table:table table:name="{table_name}"'
               + (f' table:style-name="{tstyle.group(1)}"' if tstyle else "")
               + ">" + "".join(cols) + head + body + "</table:table>")

    xml = xml.replace(before, tbl_xml + cap_xml + before, 1)

    # ── styles copied from another document (template_from) ───────────────────
    if template_from is not None:
        need = set(re.findall(r'table:style-name="([^"]+)"', tbl_xml))
        tpl_auto = re.search(r"<office:automatic-styles>(.*?)</office:automatic-styles>", tpl_xml, re.S)
        dst_styles = zin.read("styles.xml").decode("utf-8")
        add = []
        for nm in sorted(need):
            pat = rf'<style:style style:name="{re.escape(nm)}"[^>]*?(?:/>|>.*?</style:style>)'
            d = re.search(pat, tpl_auto.group(1) if tpl_auto else "", re.S)
            if d is None:
                print(f"  ABORT: template style {nm!r} is not an automatic style of {pathlib.Path(template_from).name}")
                zin.close(); return False
            have = re.search(pat, xml, re.S) or re.search(pat, dst_styles, re.S)
            if have is not None:
                if have.group(0) != d.group(0):
                    print(f"  ABORT: style {nm!r} is already declared here with a different definition")
                    zin.close(); return False
                continue
            add.append(d.group(0))
        if add:
            if "<office:automatic-styles/>" in xml:
                xml = xml.replace("<office:automatic-styles/>",
                                  "<office:automatic-styles>" + "".join(add) + "</office:automatic-styles>", 1)
            else:
                xml = xml.replace("</office:automatic-styles>", "".join(add) + "</office:automatic-styles>", 1)
        print(f"  note: styled from {template_table} in {pathlib.Path(template_from).name}; "
              f"{len(add)} automatic style(s) copied")

    # ── guards ────────────────────────────────────────────────────────────────
    if not _guards(orig_xml, xml, zin, src.name, allow_tag_change=True):
        zin.close(); return False
    try:
        ET.fromstring(xml)
    except ET.ParseError as exc:
        print(f"  ABORT: content.xml would not parse after the insert ({exc})")
        zin.close(); return False

    ok = _write(src, dst, xml, zin, names)
    zin.close()
    if ok:
        print(f"      {table_name}: {len(header)} column(s) x {len(rows)} row(s), "
              f"styled from {template_table}")
        if caption is None:
            print("      uncaptioned: no sequence field, no number; nothing to snapshot")
            return ok
        print("      the caption carries a sequence FIELD; open in LibreOffice and "
              "Tools > Update > Fields to render its number")
        print("      still to do by hand: a tools/table_configs.py entry so "
              "table_gen owns the cells; a row in tools/figure_table_sources.csv "
              "and tools/figure_table_manifest.csv; and, for an own-number "
              "caption, reference_lint --kind table --snapshot")
    return ok


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        sys.exit(_selftest_subscript())
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(read_text(sys.argv[1])[:4000])
