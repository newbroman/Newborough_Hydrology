#!/usr/bin/env python3
"""
field_meaning_audit.py — is each number field bound to the QUANTITY its sentence talks about?

WHY THIS EXISTS
  Every pipeline number in the documents is an ODF user field (D-219) and `field_sync --check` proves each
  field SHOWS the value its key holds. Nothing proved the key is the quantity the sentence is about. On
  2026-11-30 three fields in one Paper 1 paragraph (§4.4) were found bound to unrelated keys that merely
  held the same value: "6 before 2018" (wells that change cluster) and "keeps 6 of its 7 wells" were both
  bound to `fall_low_n_dry_bound` (Script 26d: fall-map wells found dry in spring 2012), "all 6 from 2018"
  to the cluster's SIZE in the amplitude table, and earlier "407 at C2" (drainage) to the ET of another
  cluster. field_sync was green throughout, and would have stayed green while 26d's dry-well count moved
  and silently changed a sentence about clustering. A field makes a mispointing permanent: the number is
  then "generated", so nobody re-reads it.

WHAT IT REUSES (nothing here is a new matcher)
  The checks were built before, for TYPED numbers; this tool points them at fields.
    cite_check   anchor_groups / _QUANTITY_FORMS / ANCHOR_WINDOW — the subject + quantity anchor test (D-056).
    proof_copy   section_numbers / section_scope / in_scope (document-first, section-scoped reading, D-323 and
                 its docstring); _anchor_sets / anchored_here / _hit; _qty_of / _qty_ok ("p =", "r =", "n =");
                 _symbol_gate (tools/symbol_register.csv senses); _tok_dim / _cand_dim / _dims_clash (the unit
                 after the number against the key's dimension); _accept (the matcher's own verdict on THIS key
                 at THIS place); build_index (the keys that render the same digits); _reading_id +
                 reading_verdicts (tools/proof_reading_verdicts.csv).
    field_sync   documents(), the register, values(), render().
  What is new is only what fields make possible and typed numbers did not:
    company      a paragraph's fields say which scripts it draws on. A field whose script no other field of
                 the paragraph (or section) uses is the 26d key in a Script 02 paragraph. This stands in for
                 section scope wherever proof_scope.csv has no row (it has none for any paper).
    sibling      the keys of a paragraph form a grid (kept_pre_C2, kept_post_C2, kept_pre_C1 …). A field bound
                 OUTSIDE the grid while a grid cell is unused — and that cell renders the shown value, or names
                 the cluster the sentence is about — is the signature of all four known cases.

HOW A DOCUMENT IS READ
  The ODT's content.xml is converted by pandoc exactly as refresh_mirrors does, with each field wrapped in two
  private-use characters, so the audit sees the mirror text (byte-identical to the committed mirror once the
  markers are stripped) AND knows where every field is. Read-only: no ODT is written.

TESTS (column `failed`; the weights are WEIGHTS below, tuned on the evidence — see TUNING)
  scope-file      proof_scope.csv gives the section its sources and the key's file is not among them
  scope-declared  the section declares sources ("Script NN", "(Source: …)", a manifest exhibit) and the key's
                  file is not among them
  company         no other field of the paragraph comes from the key's script, and the paragraph has a clear
                  majority script (+ company-section when no other field of the SECTION does either)
  anchor          none of the key's subject/quantity anchors is within cite_check's ANCHOR_WINDOW
  anchor-sentence the key has quantity anchors and none is in the sentence (they are elsewhere in the window)
  subject         the sentence names clusters / wells and the key names different ones
  subject-near    the cluster named either side of the number is not the key's
  qty             "p = / r = / n = / R² =" introduces the number and the key is not that statistic
  symbol          a registered glyph (β₃, λ, δ₀ …) introduces the number and the key is not that sense
  qty-p           … and the letter is p (a p-value from a key that is no p-value: added weight)
  scale-unit      the field multiplies by 1000 (or 100) and the text nowhere near says mm (or % / cm)
  dim             the unit after the number contradicts the unit the script declared for the row (mm vs %, m vs mm)
  unit-cell       … but the key's own name agrees with the text: the script's Unit cell is wrong (weight 0; listed)
  anchor-nonote   as `anchor`, for a row with no Note to consult (weaker)
  accept0         proof_copy._accept scores this key 0 at this place (information; weight 0 alone)
  sibling=        an unused sibling of a neighbouring field's key renders exactly the shown value
  sibling~        an unused sibling names the cluster the sentence is about (its value differs from the shown one)
  sibling-axis    … and the words after the number say that sibling's direction ("from 2018" for a _post_ key)
  alias           a neighbouring key's sibling holds the SAME value to nine figures: one quantity under two keys
                  (weight 0; listed — bind to the paragraph's own script if the two could ever part)
  verdict-other   a reader's confirm/vetted verdict for this number names a different key
  A confirm/vetted verdict naming THIS key (or a twin of equal value) clears the field.

OUTPUT
  scratch/field_meaning/field_meaning.csv   one row per field USE (flagged or not; column `flag`)
  a SUMMARY markdown file beside it         counts per document, the most confident flags (scratch, regenerated
                                            on every run, so not a committed document)
  Exit 0 always: this is an advisory report, not a gate (see the summary for how it should gate).

Usage:
    python3 tools/field_meaning_audit.py                      # every document field_sync audits
    python3 tools/field_meaning_audit.py --doc Paper1         # one family (substring of the ODT name)
    python3 tools/field_meaning_audit.py --odt docs/papers/paper_1/Paper1_v1_141.odt   # a named version
    python3 tools/field_meaning_audit.py --selftest
"""
from __future__ import annotations

__version__ = "1.0.0"  # Hollingham (2026) — 2026-11-30. First issue: the four Paper 1 mispointings as fixtures;
#   scope, anchors, gates and verdicts reused from cite_check / proof_copy; company and sibling tests added.

import argparse
import csv
import pathlib
import re
import subprocess
import sys
import tempfile
import zipfile
from collections import Counter, defaultdict, namedtuple

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import cite_check as cc          # noqa: E402
import field_sync as fs          # noqa: E402
import proof_copy as pc          # noqa: E402

OUT = REPO / "scratch" / "field_meaning"
Use = namedtuple("Use", "name s e shown")
_M0, _M1, _END = 0xE000, 0xF8FE, ""          # private-use markers pandoc passes through untouched
_MARKS = re.compile("[-]")

# ── TUNING (2026-11-30). Measured, as D-056 was, by reading what each setting flagged; four rounds, ~150 sentences. ──
#   round 1  every test at face value, threshold 3: 336 flags; Paper 1's 26 read, 0 wrong bindings. Causes fixed:
#            proof_copy's name-derived dimension (dim) -> only a DECLARED unit counts; retired C5 = C3f and "the Dune",
#            "the forest" in prose (subject); a key's anchors missing from prose that says the same thing in other
#            words -> the row's Note is consulted (anchor), and anchor alone is worth < 1.
#   round 2  148 flags; Paper 1 (3) and Paper M (10) read, 0 wrong. sibling= on a two-decimal value is a coincidence
#            unless the key is also foreign: sibling= 3 -> 1, sibling~ 2 -> 0.5, the direction word (sibling-axis) 2.5
#            and restricted to pre/post/min/max/season; COMPANY_MAJORITY 0.6 -> 0.75.
#   round 3  112 flags; report9's 34 read. A proof_scope.csv row is too narrow to convict alone (31 of 31 scope-file-only
#            flags were right bindings: network counts, a "(Script 50, E13b)" the row does not list): scope-file 3 -> 1
#            and waived when the section's own prose declares the source; scope-declared 0.5 -> 0.25; qty/symbol 3 -> 1.5.
#   round 4  23 flags, 2 wrong + 3 stand-ins. The UNFLAGGED tier was then read (39 rows with a subject/qty/unit failure)
#            and held 7 wrong bindings the weights had missed: p-values bound to non-p keys (qty-p added, 1.5) and
#            fields scaled x1000 / x-100 where the text gives no mm / % (scale-unit added, 3.0); captions, which
#            proof_copy.mask_markup blanks with their image, are now read.
#   The four known Paper 1 cases were the fixtures throughout, so recall on them is in-sample by construction.
WEIGHTS = {"scope-file": 1.0, "scope-declared": 0.25, "company": 2.0, "company-section": 0.5, "anchor": 0.75,
           "anchor-nonote": 0.5, "anchor-sentence": 0.5, "subject": 2.0, "subject-near": 2.0, "qty": 1.5, "symbol": 1.5,
           "dim": 2.0, "unit-cell": 0.0, "scale-unit": 3.0, "qty-p": 1.5, "alias": 0.0, "accept0": 0.0, "sibling=": 1.0, "sibling~": 0.5, "sibling-axis": 2.5,
           "verdict-other": 2.0}
THRESHOLD = 3.0                 # a field is FLAGGED at or above this score
COMPANY_MIN_OTHERS = 3          # the paragraph must hold this many other number fields before it has a "company"
COMPANY_MAJORITY = 0.75
NOTE_WORDS = 2                  # this many content words of the row's Note in the text anchor the key as its own words would          # … and one script must supply this share of them
# sources cited from every section: constants, the manifest, the document register (as proof_copy.ALWAYS_IN_SCOPE)
EVERYWHERE = set(pc.ALWAYS_IN_SCOPE) | {"src/utils/document_register.py"}

# The clusters as the documents name them NOW (D-348: C3 Western Residual -> C3o / C3f; C5 retired).
# proof_copy._CLUSTER_WORDS still carries "western residual" and "coastal forest" only.
_CL_RE = re.compile(r"(?i)(?<![a-z0-9])c([1-5])([of]?)(?![a-z0-9])")
_CL_WORDS = {"lake edge": "1", "main forest": "4", "western residual": "3", "western dune": "3"}
_WELL_RE = re.compile(r"(?i)(?<![a-z0-9])((?:ceh|nw|wmc|lis|fe)\s?\d{1,2}[a-z]?|d\d{1,2})(?![a-z0-9])")


_DUNE = re.compile(r"(?i)(?<!western )\bdune\b(?!\s+(?:slack|system|aquifer|sand))")
_FOREST = re.compile(r"(?i)\b(forest|forested|plantation|canopy|trees|pines?)\b")


def clusters_in(text: str, prose: bool = False) -> set:
    """{'1', '3o', '3f', '3', …}. 'C3' alone is compatible with both C3o and C3f, and the retired C5 IS C3f
    (D-348: keys such as C5_beta3_pct_mean and `Elevation_m · C5_mean` kept their names). With prose=True the
    words count too: "the Dune" is C2, and "the forest" ('F') is compatible with C4 and C3f."""
    out = {("3f" if m.group(1) == "5" else m.group(1) + m.group(2).lower()) for m in _CL_RE.finditer(text)}
    low = text.lower()
    out |= {k for w, k in _CL_WORDS.items() if w in low}
    if prose:
        if _DUNE.search(text):
            out.add("2")
        if _FOREST.search(text):
            out.add("F")
    return out


def _cl_compatible(a: set, b: set) -> bool:
    def ok(x, y):
        if "F" in (x, y):
            return (y if x == "F" else x) in ("F", "4", "3f", "3")
        return x == y or (x[0] == y[0] == "3" and (len(x) == 1 or len(y) == 1))
    return any(ok(x, y) for x in a for y in b)


def wells_in(text: str) -> set:
    return {m.group(1).replace(" ", "").lower() for m in _WELL_RE.finditer(text)}


# ── reading a document with its fields located ──────────────────────────────
def read_marked(src: pathlib.Path) -> tuple[str, list[Use]]:
    """(mirror text, [Use]) — refresh_mirrors' conversion with each field's extent kept."""
    import refresh_mirrors as rm
    xml = fs.read_xml(src)
    names: list[str] = []

    def wrap(m):
        names.append(m.group(1))
        return m.group(0)[:m.start(2) - m.start()] + chr(_M0 + len(names) - 1) + m.group(2) + _END + "</text:user-field-get>"
    if len(fs.GET_RE.findall(xml)) > _M1 - _M0:
        raise SystemExit(f"{src.name}: more fields than markers")
    new = fs.GET_RE.sub(wrap, xml)
    new = rm._FIELD_GET.sub(r"\1", new)
    with tempfile.TemporaryDirectory() as tmp:
        out = pathlib.Path(tmp) / src.name
        with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w") as zout:
            for info in zin.infolist():
                zout.writestr(info, new.encode("utf-8") if info.filename == "content.xml" else zin.read(info.filename))
        marked = subprocess.run(["pandoc", "-f", "odt", "-t", "markdown", "--wrap=none", rm._ATX_FLAG, str(out)],
                                check=True, capture_output=True, text=True).stdout
    return unmark(marked, names)


def unmark(marked: str, names: list[str]) -> tuple[str, list[Use]]:
    parts, uses, pos, open_ = [], [], 0, None
    last = 0
    for m in _MARKS.finditer(marked):
        parts.append(marked[last:m.start()])
        pos += m.start() - last
        last = m.end()
        if m.group() == _END:
            if open_ is not None:
                uses.append((open_[0], open_[1], pos))
                open_ = None
        else:
            open_ = (names[ord(m.group()) - _M0], pos)
    parts.append(marked[last:])
    text = "".join(parts)
    return text, [Use(n, s, e, text[s:e]) for n, s, e in uses if e > s]


_FIX = re.compile(r"⟦([^|⟧]+)\|([^⟧]*)⟧")


def read_fixture(src: str) -> tuple[str, list[Use]]:
    """A text fixture: fields written ⟦field_name|shown⟧."""
    names = []

    def wrap(m):
        names.append(m.group(1))
        return chr(_M0 + len(names) - 1) + m.group(2) + _END
    return unmark(_FIX.sub(wrap, src), names)


# ── sections and scope (proof_copy's machinery) ─────────────────────────────
_TYPED = re.compile(r"^(?:Appendix\s+)?((?:\d+|[A-Z])(?:\.\d+)*)\.?\s")


def sections(text: str, stem: str):
    """[(line_no, number, heading)]: section_map.csv by position where it has the document (the report
    chapters), else the number typed in the heading (the papers)."""
    with tempfile.TemporaryDirectory() as tmp:
        p = pathlib.Path(tmp) / f"{stem}.md"
        p.write_text(text, encoding="utf8")
        secs = pc.section_numbers(p)
    out = []
    for ln, num, h in secs:
        if not num:
            m = _TYPED.match(h)
            num = m.group(1) if m else ""
        out.append((ln, num, h))
    return out


# ── the register's keys ─────────────────────────────────────────────────────
_NOTES: dict[tuple, str] = {}
_NOTES_READ: set[str] = set()


def note_of(rel: str, key: str) -> str:
    """The Note the script wrote beside the row (report-numbers files), '' otherwise."""
    if rel not in _NOTES_READ:
        _NOTES_READ.add(rel)
        f = REPO / rel
        if f.suffix == ".csv" and f.exists():
            try:
                with f.open(encoding="utf8", newline="") as fh:
                    for r in csv.DictReader(fh):
                        if r.get("Parameter") and r.get("Note"):
                            _NOTES.setdefault((rel, r["Parameter"]), r["Note"])
            except (OSError, UnicodeDecodeError, csv.Error):
                pass
    return _NOTES.get((rel, key)) or _NOTES.get((rel, key.split(" · ")[0]), "")


_NOTE_STOP = pc._DEEP_STOP | {"wells", "well", "group", "record", "over", "that", "their", "which", "with", "from", "onward",
                               "levels", "level", "script", "table", "full", "each", "this", "those", "than", "into"}


def note_hits(note: str, window: str) -> int:
    """How many distinct content words of a row's Note the text carries (first five letters: drain / drainage)."""
    if not note:
        return 0
    words = {x[:5] for x in pc._deep_words(note) if len(x) >= 4 and x not in _NOTE_STOP}
    have = {x[:5] for x in pc._WORD.findall(window) if len(x) >= 4}
    return len(words & have)


_TOK = re.compile(r"[_\s·/(),]+")
_SIBS: dict[str, dict] = {}


_CL_NAME = re.compile(r"(?i)\b(C[1-5][of]?)\s*\([^)]*\)")
# direction words of a key and the prose that says them (proof_copy.LABEL_SYNONYMS, plus "from 2018" for post)
# — only the words that CONTRAST two siblings; "slope", "mean" and "total" are in every sentence of their paragraph
_AXIS = {k: pc.LABEL_SYNONYMS[k] for k in ("pre", "post", "min", "max", "winter", "summer", "spring", "autumn")}
_AXIS.update(post=_AXIS["post"] + ["from"], before=["before"], after=["after", "since", "from"])


def _tokens(label: str) -> tuple:
    """'water_balance_drain_mm_yr · C2 (Dune)' -> (…, 'yr', 'C2'): a cluster's name in brackets is its id again."""
    return tuple(t for t in _TOK.split(_CL_NAME.sub(r"\1", label)) if t)


def _axis_hits(label: str, near: str, bound: str = "") -> int:
    """Direction words the sibling carries, the bound key does not, and the text after the number says."""
    mine = {t.lower() for t in _tokens(bound)}
    return sum(1 for t in _tokens(label) if t.lower() in _AXIS and t.lower() not in mine and any(a in near for a in _AXIS[t.lower()]))


def siblings(rel: str, label: str) -> list[tuple[str, str, str]]:
    """[(sibling label, its differing token, this label's token)] — keys of the same file that differ from
    `label` in exactly one token: kept_pre_C1 -> kept_post_C1 ('post'), kept_pre_C2 ('C2') …"""
    idx = _SIBS.get(rel)
    if idx is None:
        idx = _SIBS[rel] = defaultdict(list)
        for (r, lab) in fs.values():
            if r == rel:
                t = _tokens(lab)
                for i in range(len(t)):
                    idx[(len(t), i, t[:i] + t[i + 1:])].append((lab, t[i]))
    t = _tokens(label)
    out = []
    for i in range(len(t)):
        for lab, tok in idx.get((len(t), i, t[:i] + t[i + 1:]), []):
            if lab != label:
                out.append((lab, tok, t[i]))
    return out


_LOOK = None


def look():
    global _LOOK
    if _LOOK is None:
        _LOOK = pc.build_index(cc.collect_values(), deep=False)
    return _LOOK


def _form(row: dict) -> str:
    return {"1000": "mm", "1000.0": "mm", "100": "%", "100.0": "%", "0.001": "km"}.get(str(row.get("scale") or "1"), "")


_HARD_DIMS = {"m", "mm", "km", "pct", "temp", "area", "duration"}


def declared_dim(rel: str, key: str, row: dict) -> str:
    """The dimension the script DECLARED for the row (its Unit cell), after the field's scale."""
    unit = re.sub(r"\s+", " ", str(cc.VALUE_UNITS.get((rel, key), "") or "")).strip().lower()
    dim = pc._UNIT_DIMS.get(unit) or pc._UNIT_DIMS.get(re.split(r"[/ ]", unit)[0] if unit else "", "")
    scale = str(row.get("scale") or "1")
    if scale in ("1000", "1000.0"):
        dim = {"m": "mm", "km": "m"}.get(dim, "")
    elif scale in ("0.001",):
        dim = {"mm": "m", "m": "km"}.get(dim, "")
    elif scale in ("100", "100.0"):
        dim = "pct" if dim in ("", "pct") else ""
    elif scale not in ("1", "1.0", "-1", "-1.0"):
        dim = ""
    return dim if dim in _HARD_DIMS else ""


# ── one field ───────────────────────────────────────────────────────────────
def judge(key: str, rel: str, row: dict, value, masked: str, u: Use, clause: str, full: str,
          scope: set, how: str) -> tuple[list[str], dict]:
    """The proof_copy / cite_check tests on ONE key at one place: (failed tests, detail)."""
    failed, det = [], {}
    c = pc.Cand(rel, key, "", value if value is not None else 0.0, None, _form(row), "reg")
    s, e = u.s, u.e
    if how in ("file", "declared") and scope and not pc.in_scope(c, scope) and rel not in EVERYWHERE:
        failed.append("scope-" + how)
    w = masked[max(0, s - cc.ANCHOR_WINDOW): e + cc.ANCHOR_WINDOW].lower()
    ws = set(pc._WORD.findall(w))
    subj, quant = pc._anchor_sets(key)
    fws = pc._sent_words(full)
    if key in cc.ANCHOR_PHRASES:
        if not pc.anchored_here(masked, s, e, key):
            failed.append("anchor")
    elif subj or quant:
        # the script's own Note says what the row IS in words the key abbreviates: "moved" is "places outside"
        nh = note_hits(note_of(rel, key), w)
        det["note_hits"] = nh
        if not any(pc._hit(a, w, ws) for a in subj + quant):
            if nh < NOTE_WORDS:
                failed.append("anchor" if note_of(rel, key) else "anchor-nonote")
        elif quant and not any(pc._hit(a, full, fws) for a in quant) and not any(pc._hit(a, full, fws) for a in subj) \
                and note_hits(note_of(rel, key), full) < NOTE_WORDS:
            failed.append("anchor-sentence")
    else:
        det["anchors"] = "none"
    # subject: clusters and wells the key names against those the sentence names
    kc, tc = clusters_in(key), clusters_in(full, prose=True)
    listed = bool(re.search(r"respectively|c1\s*(?:--|–|-|to)\s*c5", full))   # "1.7, 1.9, 2.5, 3.7 and 3.1 m respectively"
    if kc and tc and not _cl_compatible(kc, tc) and not listed:
        failed.append("subject")
    elif kc:
        before = [m for m in _CL_RE.finditer(masked[max(0, s - 30):s]) if not re.search(r"[.;:]\s", masked[max(0, s - 30) + m.end():s])]
        after = [m for m in _CL_RE.finditer(masked[e:e + 30]) if not re.search(r"[.;:]\s", masked[e:e + m.start()])]
        if before and after:
            near = clusters_in(before[-1].group(0)) | clusters_in(after[0].group(0))
            if not _cl_compatible(kc, near):
                failed.append("subject-near")
                det["near"] = "C" + "/C".join(sorted(near))
    kw = {t.lower() for t in subj if _WELL_RE.fullmatch(t)}
    tw = wells_in(full)
    if kw and tw and not (kw & tw) and "subject" not in failed:
        failed.append("subject")
    # the statistic letter, the glyph and the unit (proof_copy's gates)
    qty = pc._qty_of(masked, s)
    if qty and qty in pc._QTY_PAT and not pc._qty_ok(qty, c):
        failed.append("qty")
        det["qty"] = qty
        if qty == "p":
            failed.append("qty-p")                 # "p = 0.040" from a key that is not a p-value: 2 of 2 real (tuning)
    sym = pc._symbol_gate(masked, s, clause)
    if sym and sym[1] is not None and not sym[1].search(key):
        failed.append("symbol")
        det["symbol"] = sym[0]
    after_txt = pc._RANGE_AFTER.sub("", masked[e:e + 64])
    tok = pc._tok_dim(after_txt, qty, clause, masked[masked.rfind("\n", 0, s) + 1:s].lower())
    # the unit: proof_copy reads a key's dimension from its NAME, which misreads composite keys (Recharge_B_m_month is
    # "a coefficient" by its _B_, C5_beta3_pct_mean by its beta) — so only a unit the SCRIPT declared is held against the text
    dd = declared_dim(rel, key, row)
    if dd and tok[0] and tok[0] in _HARD_DIMS and dd != tok[0] and not qty:
        own = {"pct": r"(?i)pct|percent|share", "mm": r"(?i)(^|_)mm(_|$)", "m": r"(?i)(^|_)m(_|$)"}.get(tok[0])
        if own and re.search(own, key):
            failed.append("unit-cell")             # the key's own name agrees with the text: the script's Unit cell is wrong
        else:
            failed.append("dim")
        det["dim"] = f"{tok[0]} in the text, {dd} declared"
    # a field that multiplies by 1000 prints millimetres, one that multiplies by 100 a percentage: where the text
    # gives the number another unit, or none (report9 §4.8.3: "C1 3, C2 3–5" wells, from a level × −1000), it is not that
    sc_ = str(row.get("scale") or "1").lstrip("-")
    want = {"1000": r"(?i)\bmm\b", "1000.0": r"(?i)\bmm\b",
            "100": r"(?i)%|per cent|percent|\bcm\b|centim|centym", "100.0": r"(?i)%|per cent|percent|\bcm\b|centim|centym"}.get(sc_)
    # the unit may follow a list ("−46 ± 63 mm") or lead it ("−11.5 mm/yr at C1, −14.3 at C2"; a table's "(%)" header)
    if want and not re.search(want, masked[max(masked.rfind("\n", 0, s) + 1, s - 90):s] + " | " + masked[e:e + 60].split("\n")[0]):
        failed.append("scale-unit")
        det["scale"] = f"×{row.get('scale')} but the text says {tok[0] or 'no unit'}"
    unit = "mm" if cc._MM_SUFFIX.match(after_txt) else "%" if pc._PCT_AFTER.match(after_txt) else ""
    core = u.shown.lstrip("+-−–")
    short = "." not in core and len(core) <= 3
    try:
        sc = pc._accept(c, masked, s, e, short, w, ws, True, bool(scope), unit, None)
    except Exception:                                          # noqa: BLE001  a matcher fault is not this field's fault
        sc = -1.0
    det["accept"] = sc
    if sc == 0:
        failed.append("accept0")
    return failed, det


def score_of(failed) -> float:
    return sum(WEIGHTS.get(f.split("(")[0], 0.0) for f in failed)


def audit_text(doc: str, stem: str, text: str, uses: list[Use], reg: dict, want_alt: bool = True) -> list[dict]:
    pc._SENT_CACHE.clear()
    pc.TEXT_CACHE = text
    # proof_copy blanks a markdown image WITH its alt text, and in a pandoc mirror the alt text is the figure caption:
    # here the caption is kept and only the target and its attributes are blanked, so a field in a caption is read
    pc_masked = pc.mask_markup(text)                                   # proof_copy's own view: the reading ids hang on it
    blank = lambda m: " " * len(m.group())
    masked = pc.mask_markup(re.sub(r"\]\([^)\n]*\)(?:\{[^}\n]*\})?", blank, re.sub(r"!\[", blank, text)))
    secs = sections(text, stem)
    scope_map = pc.section_scope(text, secs, stem)
    # what each section DECLARES in its own prose ("Script 50", "(Source: …)"), which a proof_scope.csv row overrides:
    # §4.1.1 says "(Script 50, E13b)" and its row lists Scripts 00/01 only. A key the prose names is not out of scope.
    _lsf = pc.load_scope_file
    pc.load_scope_file = lambda _stem: []
    try:
        declared_map = pc.section_scope(text, secs, stem)
    finally:
        pc.load_scope_file = _lsf
    line_starts = [0]
    for m in re.finditer("\n", text):
        line_starts.append(m.end())
    import bisect
    sec_lines = [ln for ln, _n, _h in secs]
    vals = fs.values()
    rv = pc.reading_verdicts()

    def sec_at(pos):
        ln = bisect.bisect_right(line_starts, pos) - 1
        j = bisect.bisect_right(sec_lines, ln) - 1
        return (secs[j][1], secs[j][2]) if j >= 0 else ("", "")

    # the number fields of each paragraph and section: the company a field keeps
    info = []
    for u in uses:
        row = reg.get(u.name)
        para = bisect.bisect_right(line_starts, u.s) - 1
        info.append((u, row, para, sec_at(u.s)))
    by_para, by_sec = defaultdict(list), defaultdict(list)
    for u, row, para, sec in info:
        if row and not fs.is_date(row):
            by_para[para].append((u, row))
            by_sec[sec].append((u, row))

    out = []
    for u, row, para, sec in info:
        rec = {"document": doc, "section": sec[0], "heading": sec[1], "field": u.name, "shown": u.shown,
               "source_csv": "", "key": "", "failed": "", "score": 0.0, "flag": "", "verdict": "", "better": "",
               "better_source": "", "better_why": "", "note": "", "sentence": ""}
        out.append(rec)
        full = pc._sentence(masked, u.s, u.e, full=True)
        ps = line_starts[para]
        sent_plain = " ".join(text[max(ps, u.s - 220):u.s].split()[-28:]) + " ⟦" + u.shown + "⟧ " + \
                     " ".join(text[u.e:u.e + 160].split("\n")[0].split()[:18])
        rec["sentence"] = sent_plain
        if row is None:
            rec["failed"] = "unregistered"
            continue
        rel, key = row["source_csv"], row["key"]
        rec["source_csv"], rec["key"] = rel, key
        if fs.is_date(row):
            rec["failed"] = "(date field: not judged)"
            continue
        value = vals.get((rel, key))
        rec["note"] = note_of(rel, key)[:200]
        clause = pc._sentence(masked, u.s, u.e)
        scope, how = scope_map.get(sec, (set(), ""))
        failed, det = judge(key, rel, row, value, masked, u, clause, full, scope, how)
        if "scope-file" in failed and pc.in_scope(pc.Cand(rel, key, "", 0.0, None, "", "reg"), declared_map.get(sec, (set(), ""))[0]):
            failed.remove("scope-file")

        # company: the scripts of the paragraph's other fields
        script = pc._script_of(rel)
        others = [(o, r) for o, r in by_para[para] if (r["source_csv"], r["key"]) != (rel, key) and r["source_csv"] not in EVERYWHERE]
        if rel not in EVERYWHERE and len(others) >= COMPANY_MIN_OTHERS:
            cnt = Counter(pc._script_of(r["source_csv"]) for _o, r in others)
            top, n = cnt.most_common(1)[0]
            if script not in cnt and n / len(others) >= COMPANY_MAJORITY:
                failed.append("company")
                det["company"] = f"paragraph: {n}/{len(others)} other fields from Script {top}, none from {script}"
                if not any(pc._script_of(r["source_csv"]) == script for o, r in by_sec[sec] if (r["source_csv"], r["key"]) != (rel, key)):
                    failed.append("company-section")

        # sibling: a grid cell of the paragraph's keys left unused while this field sits outside the grid
        used = {(r["source_csv"], r["key"]) for _o, r in by_para[para]}
        mine = {lab for lab, _t, _m in siblings(rel, key)}
        in_grid = any(r["source_csv"] == rel and r["key"] in mine for o, r in by_para[para] if o is not u)
        sib_hits = []
        subj_fail = any(f.startswith("subject") for f in failed)
        if (not in_grid or subj_fail) and rel not in EVERYWHERE:
            sentc = clusters_in(clause)
            nearc = clusters_in(masked[max(0, u.s - 30):u.s].split(". ")[-1] + " | " + re.split(r"[.;]\s", masked[u.e:u.e + 30])[0])
            near_after = re.split(r"[.;]\s", masked[u.e:u.e + 30])[0].lower()
            seen = set()
            for o, r in by_para[para]:
                if o is u or (r["source_csv"], r["key"]) == (rel, key) or r["source_csv"] in EVERYWHERE:
                    continue
                for lab, tok, theirs in siblings(r["source_csv"], r["key"]):
                    if (r["source_csv"], lab) in used or (r["source_csv"], lab) in seen:
                        continue
                    v = vals.get((r["source_csv"], lab))
                    if v is None:
                        continue
                    try:
                        same = fs.render(v, row) == u.shown
                    except (ValueError, TypeError):
                        same = False
                    tcl = clusters_in(tok)
                    names_here = bool(tcl) and ((_cl_compatible(tcl, sentc) and not _cl_compatible(clusters_in(theirs), sentc))
                                                or (subj_fail and _cl_compatible(tcl, nearc)))
                    axis = 2.5 * min(1, _axis_hits(lab, near_after, key))
                    # a one- or two-digit whole number coincides with SOMETHING in every grid: it needs the sentence's
                    # cluster or its direction word as well as the value
                    weak = "." not in u.shown and len(u.shown.lstrip("+-−")) <= 2
                    if same and value is not None and not float(v).is_integer() and abs(v - value) <= 1e-9 * max(abs(v), 1e-12):
                        # the same number to nine figures from two rows (10a's p and the consolidated copy of it):
                        # one quantity under two keys, not a mispointing
                        sib_hits.append((0.25, "alias", r["source_csv"], lab, v))
                        seen.add((r["source_csv"], lab))
                    elif same and (not tcl or _cl_compatible(tcl, sentc)) and (not weak or names_here or axis):
                        sib_hits.append(((3 if names_here else 2) + axis, "sibling=", r["source_csv"], lab, v))
                        seen.add((r["source_csv"], lab))
                    elif names_here:
                        sib_hits.append((1 + axis, "sibling~", r["source_csv"], lab, v))
                        seen.add((r["source_csv"], lab))
        if sib_hits:
            # "353 at C1, ⟦407⟧ at C2": of two siblings that fit, the one whose cluster FOLLOWS the number
            aft = clusters_in(re.split(r"[.;,]\s|\band\b", masked[u.e:u.e + 30])[0])
            sib_hits = [(h[0] + (0.2 if aft and _cl_compatible(clusters_in(_tokens(h[3])[-1]), aft) else 0),) + h[1:] for h in sib_hits]
            sib_hits.sort(key=lambda h: (h[1] != "alias", -h[0]))        # an alias explains the field: it comes first
            failed.append(sib_hits[0][1])
            if (sib_hits[0][0] * 2) % 2 >= 1:
                failed.append("sibling-axis")              # the words after the number say the sibling's direction (pre/post …)

        # the reader's verdict on this number in this sentence
        pc._SENT_CACHE.pop((u.s, u.e, True), None)
        sent_full = " ".join(pc._sentence(pc_masked, u.s, u.e, full=True).split())
        pc._SENT_CACHE.pop((u.s, u.e, True), None)
        off = u.s - pc_masked.rfind("\n", 0, u.s)
        hit = None
        for num, o in ((u.shown, off), (text[u.s - 1:u.e], off - 1)):
            hit = rv.get(f"{stem}:{pc._reading_id(num, sent_full, o)}")
            if hit:
                break
        cleared = False
        if hit:
            verdict, _reason, better, attr = hit
            rec["verdict"] = verdict
            if verdict in ("confirm", "vetted"):
                named = attr + " " + better
                kname = key.split(" · ")[0]
                if kname in named and pathlib.Path(rel).name in named or kname in named and "[" not in named:
                    cleared = True
                elif re.search(r"\[[^\]]+\]", named):
                    failed.append("verdict-other")
                    det["verdict"] = named.strip()[:120]

        sc = score_of(failed)
        if cleared:
            rec["verdict"] += " (same key: cleared)"
            sc = 0.0
        rec["failed"] = ";".join(f + (f"({det[f.split('-')[0]]})" if f.split("-")[0] in det and f in ("qty", "symbol", "dim", "subject-near".split("-")[0]) else "")
                                 for f in failed)
        if "company" in det:
            rec["failed"] += f" [{det['company']}]"
        rec["score"] = sc
        rec["flag"] = "FLAG" if sc >= THRESHOLD else ""

        # a better key: first the unused sibling, then any committed key that renders the shown value and passes
        if sib_hits:
            _r, kind, brel, blab, bv = sib_hits[0]
            rec["better"], rec["better_source"] = blab, brel
            rec["better_why"] = ("unused sibling of a neighbouring field's key; renders the shown value" if kind == "sibling="
                                 else "ALIAS: the same value to nine figures under a key of the paragraph's own script" if kind == "alias"
                                 else f"unused sibling of a neighbouring field's key naming the sentence's cluster; renders "
                                      f"{_try_render(bv, row)!r}, shown {u.shown!r} — read the sentence")
            if len(sib_hits) > 1:
                rec["better_why"] += " | also: " + ", ".join(h[3] for h in sib_hits[1:4])
        elif want_alt and rec["flag"]:
            alt = best_alternative(u, row, rel, key, masked, clause, full, scope, how, by_para[para], by_sec[sec], failed)
            if alt:
                rec["better"], rec["better_source"], rec["better_why"] = alt
    return out


def _try_render(v, row):
    try:
        return fs.render(v, row)
    except (ValueError, TypeError):
        return "?"


def best_alternative(u, row, rel, key, masked, clause, full, scope, how, para_fields, sec_fields, failed):
    """A committed key that renders the shown value, passes every test the bound key failed, and whose script
    the paragraph (or section) already draws on, or that proof_copy scores strictly."""
    core = pc._norm_num(u.shown).lstrip("-")
    form = _form(row)
    para_scripts = {pc._script_of(r["source_csv"]) for o, r in para_fields if o is not u}
    sec_scripts = {pc._script_of(r["source_csv"]) for o, r in sec_fields if o is not u}
    best = None
    seen = set()
    for c in look().get(core, []):
        if c.tier != "reg" or c.form != form or (c.rel, c.label) == (rel, key) or (c.rel, c.label) in seen:
            continue
        seen.add((c.rel, c.label))
        if (pc._norm_num(u.shown).startswith("-")) != (c.value < 0) and str(row.get("abs") or "") not in ("1", "True", "true"):
            continue
        try:
            if fs.render(c.value, row) != u.shown:
                continue
        except (ValueError, TypeError):
            continue
        f2, d2 = judge(c.label, c.rel, row, c.value, masked, u, clause, full, scope, how)
        f2 = [f for f in f2 if f != "accept0"]
        sc = pc._script_of(c.rel)
        if f2 or d2.get("anchors") == "none" or d2.get("accept", 0) < 4:
            continue                                  # strictly anchored: subject and quantity both (D-056)
        rank = (2 if sc in para_scripts else 1 if sc in sec_scripts else 0) + d2["accept"] / 10
        if c.rel in EVERYWHERE:
            rank -= 1
        if best is None or rank > best[0]:
            best = (rank, c, sc in para_scripts, sc in sec_scripts)
    if best is None or best[0] < 1:
        return None
    _rank, c, inp, ins = best
    why = "renders the shown value; subject and quantity anchors both in place (proof_copy._accept >= 4); " + \
          ("script used elsewhere in the paragraph" if inp else "script used elsewhere in the section")
    return c.label, c.rel, why


# ── run ─────────────────────────────────────────────────────────────────────
FIELDS = ["document", "section", "heading", "field", "shown", "source_csv", "key", "note", "failed", "score", "flag",
          "verdict", "better", "better_source", "better_why", "sentence"]


def stem_of(src: pathlib.Path) -> str:
    import refresh_mirrors as rm
    return pathlib.Path(rm._stem_without_version(src)).stem       # "Paper1_v1_155.odt" -> "Paper1", the mirror's stem


def run(docs: list[pathlib.Path], out_dir: pathlib.Path, quiet: bool = False) -> list[dict]:
    reg = fs.load_register()
    rows = []
    for src in docs:
        text, uses = read_marked(src)
        if not uses:
            continue
        got = audit_text(str(src.relative_to(REPO)) if src.is_relative_to(REPO) else str(src), stem_of(src), text, uses, reg)
        rows.extend(got)
        if not quiet:
            n = sum(1 for r in got if r["flag"])
            j = sum(1 for r in got if not r["failed"].startswith(("(date", "unregistered")))
            print(f"  {src.name:<48} {len(uses):>5} field uses  {j:>5} judged  {n:>4} flagged")
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "field_meaning.csv").open("w", encoding="utf8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS)
        w.writeheader()
        for r in sorted(rows, key=lambda r: (-r["score"], r["document"])):
            w.writerow({k: r[k] for k in FIELDS})
    write_summary(rows, out_dir)
    return rows


def write_summary(rows, out_dir):
    per = defaultdict(lambda: [0, 0, 0])
    for r in rows:
        p = per[r["document"]]
        p[0] += 1
        p[1] += not r["failed"].startswith(("(date", "unregistered"))
        p[2] += bool(r["flag"])
    flagged = sorted((r for r in rows if r["flag"]), key=lambda r: (-r["score"], -bool(r["better"]), r["document"]))
    tests = Counter(f.split("(")[0].split(" [")[0] for r in flagged for f in r["failed"].split(" [")[0].split(";") if f)
    L = [f"# Field meaning audit — field_meaning_audit.py {__version__}", "",
         f"Flag threshold {THRESHOLD}; weights {WEIGHTS}.", "",
         "| document | field uses | judged | flagged |", "|---|---:|---:|---:|"]
    for d in sorted(per):
        L.append(f"| {d} | {per[d][0]} | {per[d][1]} | {per[d][2]} |")
    L.append(f"| **all** | {sum(p[0] for p in per.values())} | {sum(p[1] for p in per.values())} | {sum(p[2] for p in per.values())} |")
    L += ["", "Tests failed among the flagged: " + ", ".join(f"{k} {v}" for k, v in tests.most_common()), "",
          "## The 40 most confident", "", "| score | document § | shown | bound key | failed | better key | sentence |", "|---:|---|---|---|---|---|---|"]
    for r in flagged[:40]:
        L.append(f"| {r['score']:.1f} | {pathlib.Path(r['document']).name} §{r['section']} | {r['shown']} | `{r['key']}` "
                 f"[{pathlib.Path(r['source_csv']).name}] | {r['failed'].split(' [')[0]} | "
                 f"{('`' + r['better'] + '` [' + pathlib.Path(r['better_source']).name + ']') if r['better'] else ''} | "
                 f"{r['sentence'].replace('|', '/')[:230]} |")
    units = sorted({(r["source_csv"], r["key"]) for r in rows if "unit-cell" in r["failed"]})
    if units:
        L += ["", f"## Unit cells that contradict their own key ({len(units)} rows) — a script fault, not a binding fault", ""]
        L += [f"- `{k}` [{pathlib.Path(s_).name}]" for s_, k in units[:40]]
    al = [r for r in rows if "alias" in r["failed"].split(" [")[0].split(";")]
    if al:
        L += ["", f"## Aliases ({len(al)} field uses): one value under two keys", ""]
        L += [f"- {pathlib.Path(r['document']).name} §{r['section']}: `{r['key']}` [{pathlib.Path(r['source_csv']).name}] = "
              f"`{r['better']}` [{pathlib.Path(r['better_source']).name}]" for r in al[:40]]
    L += ["", "## How this should gate (proposal, 2026-11-30 — not wired into check_all)", "",
          "- **Advisory, with a frozen inventory** (the docref_lint pattern): the hand-read flags are recorded once as "
          "`wrong` / `stand-in` / `right`; `--check` then fails only on a flag that is NOT in the inventory, so a new "
          "binding is read on the day it is made and the 16 known-right flags never reappear.",
          "- **Two tests are precise enough to gate alone now**: `qty-p` (a p-value from a key that is no p-value) and "
          "`scale-unit` (×1000 / ×100 with no mm / % in the text) — 7 of 7 wrong in the 2026-11-30 reading.",
          "- **The rest is a reading list, not a verdict**: measured precision 9 of 28 wrong (12 of 28 counting stand-ins). "
          "A red gate at that rate would be switched off within a week.",
          "- **Bind-time is the better place**: field_bind / field_convert could call `judge()` on each proposed binding "
          "and refuse `qty-p`, `scale-unit` and a foreign-script key with an unused sibling before the field exists."]
    hand = out_dir / "precision_sample_2026-11-30.csv"
    if hand.exists():
        L += ["", f"Hand-read verdicts for the flags of 2026-11-30: `{hand.name}`."]
    (out_dir / "SUMMARY.md").write_text("\n".join(L) + "\n", encoding="utf8")


# ── selftest: the known cases as text fixtures ──────────────────────────────
FIXTURE = """# 4. Results

## 4.4 Stability of the clusters in time

Formed separately on the two halves, the partitions agree (adjusted Rand index ⟦cluster_period_ari_pre_post_dp2|0.54⟧, p = ⟦cluster_period_ari_pre_post_p_dp3|0.001⟧) over ⟦cluster_period_n_wells_both_dp0|66⟧ wells.

Every well that changes cluster in either half is a boundary well by the rule of Section 3.2: ⟦{moved_pre}|6⟧ before 2018 and ⟦cluster_period_n_moved_post_dp0|5⟧ from 2018. C4 Main Forest is identical in both halves. C1 Lake Edge keeps ⟦{kept_pre}|6⟧ of its ⟦cluster_n_wells_C1_Lake_Edge_dp0|7⟧ wells before 2018 and all ⟦{kept_post}|{kept_post_shown}⟧ from 2018; the well it loses, CEH11, joins C2 Dune. Before 2018, C2 keeps ⟦cluster_period_kept_pre_C2_dp0|21⟧ of its ⟦cluster_n_wells_C2_Dune_dp0|26⟧ wells; CEH10, CEH40, CEH41, D9 and D15 join the Western Dune. From 2018, C2 keeps all ⟦cluster_period_kept_post_C2_dp0|26⟧, and the Western Dune keeps ⟦cluster_period_kept_post_C3_dp0|19⟧ of its 24.

## 4.6 Water balance and apparent specific yield

The volume drained runs the opposite way to the rate: ⟦water_balance_drain_mm_yr_C1_Lake_Edge_dp0|341⟧ mm/yr at C1, ⟦{drain_c2}|{drain_c2_shown}⟧ at C2 and ⟦water_balance_drain_mm_yr_C3o_Western_Dune_open_dp0|480⟧ at C3o (Table 3).

# 5. Discussion

## 5.2 Substrate versus surface control

C4 is the cluster nearest C3 in its hydrograph: the two cluster means correlate at r = ⟦c4_centroid_r_C3_dp2|0.90⟧, and ⟦c4_n_nearest_C3_dp0|9⟧ of the 9 C4 wells have C3 as their nearest other cluster.
"""
WRONG = {"moved_pre": "fall_low_n_dry_bound_dp0", "kept_pre": "fall_low_n_dry_bound_dp0",
         "kept_post": "02_09_cluster_amplitude_summary__C1_Lake_Edge_n_wells_dp0", "kept_post_shown": "6",
         "drain_c2": "water_balance_et_wt_mm_yr_C3o_Western_Dune_open_dp0", "drain_c2_shown": "407"}
RIGHT = {"moved_pre": "cluster_period_n_moved_pre_dp0", "kept_pre": "cluster_period_kept_pre_C1_dp0",
         "kept_post": "cluster_period_kept_post_C1_dp0", "kept_post_shown": "7", "drain_c2": "selftest_drain_C2_dp0", "drain_c2_shown": "406"}
EXPECT_BETTER = {"moved_pre": "cluster_period_n_moved_pre", "kept_pre": "cluster_period_kept_pre_C1",
                 "kept_post": "cluster_period_kept_post_C1"}


def selftest() -> int:
    reg = fs.load_register()
    bad = 0

    def say(ok, what):
        nonlocal bad
        bad += not ok
        print(("  ok    " if ok else "  FAIL  ") + what)
    # the register rows the fixtures rely on (a renamed field must fail here, not pass silently)
    # "407 at C2" is typed in the current Paper 1, so its right key has no register row: one is made here, in memory
    reg = dict(reg)
    reg["selftest_drain_C2_dp0"] = dict(reg["water_balance_drain_mm_yr_C1_Lake_Edge_dp0"], field="selftest_drain_C2_dp0",
                                        key="water_balance_drain_mm_yr · C2 (Dune)")
    right = RIGHT
    need = {n for fx in (WRONG, right) for n, _v in _FIX.findall(FIXTURE.format(**fx))}
    for n in sorted(need):
        if n not in reg:
            say(False, f"fixture field {n} is in tools/number_fields.csv")
    text, uses = read_fixture(FIXTURE.format(**WRONG))
    got = audit_text("fixture(wrong)", "Paper1", text, uses, reg)
    by = defaultdict(list)
    for r in got:
        by[r["field"]].append(r)
    cases = [("moved_pre", "6 before 2018 (wells that change cluster) bound to fall_low_n_dry_bound", 0),
             ("kept_pre", "C1 keeps 6 of its 7 wells bound to fall_low_n_dry_bound", 1),
             ("kept_post", "all 6 from 2018 bound to the amplitude table's C1 n_wells", 0),
             ("drain_c2", "407 at C2 (drainage) bound to the ET of C3o", 0)]
    for slot, what, i in cases:
        r = by[WRONG[slot]][i]
        say(bool(r["flag"]), f"flagged: {what}  [score {r['score']}: {r['failed'].split(' [')[0]}]")
        if slot in EXPECT_BETTER:
            say(r["better"] == EXPECT_BETTER[slot] or EXPECT_BETTER[slot] in r["better_why"],
                f"   suggests {EXPECT_BETTER[slot]}  [got {r['better'] or '-'}]")
        else:
            say("drain" in r["better"] and "C2" in r["better"], f"   suggests the C2 drainage key  [got {r['better'] or '-'}]")
    wrong_flags = sum(1 for r in got if r["flag"])
    for r in got:
        if r["flag"] and r["field"] not in WRONG.values():
            print(f"        also flagged: {r['field']} [{r['failed']}] -> {r['better']}")
    say(wrong_flags == 4, f"exactly the four wrong fields are flagged in the wrong fixture (got {wrong_flags})")
    text, uses = read_fixture(FIXTURE.format(**right))
    got = audit_text("fixture(right)", "Paper1", text, uses, reg)
    for r in got:
        if r["flag"]:
            say(False, f"correct binding flagged: {r['field']} [{r['failed']}]")
    say(not any(r["flag"] for r in got), f"no correct binding is flagged ({len(got)} fields, incl. the four right keys, "
                                         f"c4_centroid_r_C3 and c4_n_nearest_C3)")
    # the marker round trip
    t, us = read_fixture("a ⟦x_dp0|12⟧ b ⟦y_dp1|−3.4⟧.")
    say(t == "a 12 b −3.4." and [(u.name, u.shown) for u in us] == [("x_dp0", "12"), ("y_dp1", "−3.4")], "field markers strip to the plain text and keep each field's extent")
    say(clusters_in("at C3o and the Lake Edge") == {"3o", "1"} and _cl_compatible({"3"}, {"3f"}) and not _cl_compatible({"3o"}, {"3f"}),
        "clusters: C3 is compatible with C3o and C3f; C3o is not C3f")
    sib = {lab for lab, _t, _m in siblings("outputs/02_clustering/02_report_numbers.csv", "cluster_period_kept_pre_C2")}
    say({"cluster_period_kept_pre_C1", "cluster_period_kept_post_C2"} <= sib, "siblings: kept_pre_C2 -> kept_pre_C1, kept_post_C2")
    print(f"field_meaning_audit --selftest: {'OK' if not bad else f'{bad} FAILED'}")
    return 1 if bad else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--doc", action="append", help="only documents whose ODT name contains this (repeatable)")
    ap.add_argument("--odt", action="append", help="audit this ODT (any version), read-only")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--version", action="version", version=__version__)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    docs = [pathlib.Path(p).resolve() for p in a.odt] if a.odt else fs.documents()
    if a.doc:
        docs = [d for d in docs if any(x.lower() in d.name.lower() for x in a.doc)]
    print(f"field_meaning_audit {__version__}: {len(docs)} document(s)")
    rows = run(docs, pathlib.Path(a.out))
    n = sum(1 for r in rows if r["flag"])
    print(f"{len(rows)} field uses, {n} flagged (score >= {THRESHOLD}) -> {pathlib.Path(a.out) / 'field_meaning.csv'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
