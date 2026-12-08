#!/usr/bin/env python3
"""
symbol_apply — apply one registered symbol rename across the ODTs.

symbol_check finds and classifies; this applies. They share the register and the
classification code, so what gets renamed is exactly what the audit said would be.

The hard part is not the rename. It is that a glyph carries several senses and
only one of them moves: the same letter D must become z₀ where it is the drainage
datum and stay D where it is the hydraulic diffusivity, sometimes in the same
chapter. A find-and-replace cannot do that; nor can anything that works on the
markdown mirrors, because the mirrors are generated and the ODT is the editing
surface.

So the method is:

  1. Flatten content.xml to plain text, KEEPING a map from each flat character
     back to its position in the XML. Only the gaps between tags are text, so a
     rename can never touch a style name, an attribute or a bookmark id.
  2. Run symbol_check's own occurrence guard and sense classifier over that flat
     text — the same regex, the same register, the same context windows.
  3. Keep only occurrences classified as the requested sense, and only where the
     register marks that sense displaced.
  4. Hand the character ranges to odt_edit.edit_spans(), which applies them under
     the full set of structural guards.

Dry run by default. --apply writes, and always to a bumped filename supplied by
the caller: this tool never edits a versioned document in place.

Usage
    python3 tools/symbol_apply.py --sense D_datum                    # dry run
    python3 tools/symbol_apply.py --sense D_datum --apply
"""
from __future__ import annotations

__version__ = "1.0.1"  # 2026-12-08 (T-16): unreachable() knows the report's sibling odt/ folder, now that its mirrors sit under docs/. Was "1.0.0"  # Hollingham (2026) — 2026-08-22. First issue, built for
#   the D -> z₀ datum rename (M21). The audit had produced a 129-edit proposal
#   with nothing able to apply it except by hand, across seven documents, on a
#   glyph that means three different things.

import argparse
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import symbol_check as sc          # noqa: E402  — occurrence guard + classifier
from odt_edit import edit_spans    # noqa: E402
import odt_edit                                   # noqa: E402
odt_edit.REASON = "symbol_apply"   # mechanical caller, exempt from the D-144 prose freeze

from doc_paths import ODT_GLOB, ODM_GLOB

REPO = Path(__file__).resolve().parents[1]

# Which ODT each mirror in symbol_check.DOC_GLOBS came from. Versioned documents
# name the CURRENT version and the bumped target; unversioned ones are edited in
# place, as the report chapters are.
TARGETS = [
    # (glob for the source ODT, versioned?)
    (ODT_GLOB, False),
    (ODM_GLOB, False),
    ("docs/report/Newborough_Methods_Supplement_v*.odt", True),
    ("docs/report/Supplementary_Material_v*.odt", True),
    ("docs/papers/paper_1/Paper1_v*.odt", True),
    ("docs/papers/paper_1/PAPER1_SI_methods_v*.odt", True),
    ("docs/papers/paper_2/Hollingham_2026_Paper2_amended*.odt", True),
    ("docs/academic_summaries/academic_Summary_v*.odt", True),
    ("docs/academic_summaries/crynodeb_academaidd_v*.odt", True),
    # Added 2026-08-27. symbol_check sweeps `docs/**/text/*.md`, which is every
    # mirror under docs/; this list was written by hand and named six document
    # families. The Web Tools pair and the three public summaries were swept by
    # the audit and unreachable by the apply — so T-01's sixteen λ→m_P, twelve of
    # them in the User Manual, could be counted forever and never applied. Same
    # shape as cite_check and symbol_check keeping separate copies of DOC_GLOBS.
    # `unreachable()` below now says so out loud rather than trusting this list.
    ("docs/web_tools/NRG_Web_Tools_*.odt", False),
    ("docs/public_summaries/public_summary_*.odt", False),
]


def unreachable() -> list[str]:
    """Mirrors the audit sweeps that this tool has no ODT for.

    A hand-maintained list of edit targets beside a glob-driven audit is two
    lists that must agree and cannot check each other. This does not fix that —
    it makes the disagreement visible, which is the difference between a gap and
    a silent gap.
    """
    covered = {q.resolve() for g, v in TARGETS for q in newest(g, v)}
    out = []
    for mirror in sorted(REPO.glob("docs/**/text/*.md")):
        family = mirror.parent.parent / mirror.stem
        # 1.x (T-16, 2026-12-08): the report keeps its ODTs in a sibling odt/ (docs/report/source/{odt,text})
        if any(c.parent in (family.parent, family.parent / "odt") and c.stem.startswith(family.name)
               for c in covered):
            continue
        out.append(mirror.relative_to(REPO).as_posix())
    return out

_VER = re.compile(r"_v(\d+(?:_\d+)*)\.odt$")


def _version_key(p: Path):
    m = _VER.search(p.name)
    return [int(x) for x in m.group(1).split("_")] if m else [-1]


def newest(glob: str, versioned: bool) -> list[Path]:
    paths = sorted(REPO.glob(glob))
    if not paths:
        return []
    if not versioned:
        return paths
    return [max(paths, key=_version_key)]


def bumped_name(p: Path) -> Path:
    """Doc_v1_9_38.odt -> Doc_v1_9_39.odt; unversioned names are returned as-is."""
    m = _VER.search(p.name)
    if not m:
        return p
    parts = m.group(1).split("_")
    parts[-1] = str(int(parts[-1]) + 1)
    return p.with_name(p.name[:m.start()] + "_v" + "_".join(parts) + ".odt")


_BLOCK_END = re.compile(
    r"</(?:text:p|text:h|table:table-cell|text:list-item)>"
    r"|<text:(?:line-break|tab)/>")
# text:span is deliberately NOT in that list. Spans are inline and split words
# mid-character: report8 carries "ground-referenced <text:span>(</text:span>
# Section 3.1.1)". Separating on them would insert a space inside a word — and,
# worse, could separate a glyph from its subscript, so δ<span>_F</span> would
# stop reading as qualified and become eligible for exactly the rename that
# corrupted three published documents this morning.


def flatten_with_map(xml: str):
    """(flat text, [(flat_start, xml_start, length)]) over the text segments.

    Only the gaps between tags become flat text, so nothing this returns can
    point inside markup.
    """
    flat, spans, pos = [], [], 0
    out_len = 0
    for m in re.finditer(r"<[^>]+>", xml):
        seg = xml[pos:m.start()]
        if seg:
            flat.append(seg)
            spans.append((out_len, pos, len(seg)))
            out_len += len(seg)
        # BLOCK BOUNDARY -> a space with NO span behind it.
        #
        # Without this, adjacent table cells concatenate. The Methods
        # Supplement's constants table flattened to
        # "Erosion-decay characteristic lengthLlive (Script 25 fit)", and
        # occurrences()'s Latin word-boundary guard then correctly refused that
        # L as a symbol — it is mid-word in the text it was handed. The audit,
        # reading pandoc's mirror where the cell is its own line, saw a bare L
        # and proposed the rename; this tool found nothing to rename. Two
        # occurrences the two halves could not agree existed.
        #
        # The separator has no XML source, so flat_to_xml returns None for any
        # position inside it and the existing straddles-markup check drops the
        # occurrence. It can only ever separate; it can never be written.
        if _BLOCK_END.match(m.group(0)):
            flat.append(" ")
            out_len += 1
        pos = m.end()
    tail = xml[pos:]
    if tail:
        flat.append(tail)
        spans.append((out_len, pos, len(tail)))
    return "".join(flat), spans


def flat_to_xml(spans, flat_i: int) -> int | None:
    for f0, x0, n in spans:
        if f0 <= flat_i < f0 + n:
            return x0 + (flat_i - f0)
    return None


# The subscript predicate lives in symbol_check (`is_subscripted`) and is
# imported, not copied. Two copies of a rule are two rules, and this repository
# has spent the week paying for exactly that: cite_check and symbol_check each
# holding their own DOC_GLOBS until they diverged, and this tool's TARGETS list
# holding six document families while the audit swept nine.
_qualified = sc.is_qualified


def plan_for(path: Path, senses: list[dict], sense_id: str, glyph: str):
    """[(xml_start, xml_end, replacement)] for one document."""
    import zipfile
    xml = zipfile.ZipFile(path).read("content.xml").decode("utf-8")
    flat, spans = flatten_with_map(xml)
    target = next(s for s in senses if s["sense_id"] == sense_id)
    out = []
    for f_start, f_end in sc.occurrences(flat, glyph):
        hits = sc.classify(flat, (f_start, f_end), senses)
        if hits != [sense_id]:
            continue
        # A QUOTED single letter is a code literal. The regex guard in
        # occurrences() catches the plain form; this catches the entity form,
        # which is the only form that reaches here, because this tool reads
        # content.xml and the audit reads pandoc's mirror.
        if sc.is_code_literal(flat, f_start, f_end):
            continue
        x0 = flat_to_xml(spans, f_start)
        x1 = flat_to_xml(spans, f_end - 1)
        if x0 is None or x1 is None or (x1 + 1 - x0) != (f_end - f_start):
            continue                      # occurrence straddles markup — skip it
        # ALREADY CONVERTED? Skip it. symbol_check.occurrences() guards Latin
        # glyphs against a following _[A-Za-z] but gives Greek glyphs a bare
        # re.escape with no guard at all — deliberately, because for COUNTING
        # "subscripted forms count as occurrences of the base glyph". For
        # APPLYING that is wrong: the alpha inside an already-converted α_B
        # matches, and the write turns it into α_B_B.
        #
        # Measured on 2026-08-27, before this guard existed: the Methods
        # Supplement held 45 α occurrences of which 31 already read α_B, plus one
        # each in report8 and report9. Running --apply would have corrupted
        # thirty-three places in three published documents, silently, and the
        # mirrors would have carried it straight into the corpus.
        repl = target["replacement"]
        if flat[f_start:f_start + len(repl)] == repl:
            continue
        # ALREADY QUALIFIED? Skip it — and this is the one that got through.
        #
        # `occurrences()` counts δ_F and β₃ as occurrences of the base glyph,
        # deliberately and correctly: the collision the audit is looking for is
        # in the glyph. But the span it returns is the BARE glyph, so applying a
        # rename to it inserts the replacement in FRONT of the existing
        # subscript. δ_F became δ_cwb_F. α_W — the van Willegen coefficient, a
        # different registered sense with its own replacement — became α_B_W.
        # δ₀, the coast-edge anomaly of the Script 25 gradient fit, became
        # δ_cwb₀, and the published constants table then read
        # "δ_cwb₀ = −29.03 mm yr⁻¹": the coastal gradient's value under the
        # climate coefficient's name.
        #
        # Eleven such writes reached three published documents on 2026-08-27
        # (5115434) and were verified clean afterwards by a check that looked
        # only for DOUBLED REPLACEMENTS — α_B_B, δ_cwb_cwb. None of the eleven
        # is a doubled replacement, so it passed.
        #
        # The register already settles this: only BARE senses compete for a
        # glyph, because a reader seeing δ_F is in no doubt which quantity is
        # meant. An occurrence carrying a subscript is therefore never the
        # thing a bare sense's rename is for.
        if _qualified(flat, f_end):
            continue
        out.append((x0, x1 + 1, repl,
                    re.sub(r"\s+", " ", flat[max(0, f_start - 60):f_end + 60])))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sense", required=True, help="sense_id from the register")
    ap.add_argument("--apply", action="store_true", help="write the bumped ODTs")
    ap.add_argument("--context", type=int, default=3,
                    help="how many contexts to print per document")
    args = ap.parse_args()

    reg = sc.load_register()
    row = next((r for r in reg if r["sense_id"] == args.sense), None)
    if row is None:
        sys.exit(f"no sense {args.sense!r} in {sc.REGISTER}")
    if row["status"] != "displaced" or not row["replacement"]:
        sys.exit(f"{args.sense} is {row['status']!r} with replacement "
                 f"{row['replacement']!r} — nothing to apply")
    glyph = row["glyph"]
    senses = [r for r in reg if r["glyph"] == glyph and r.get("form", "bare") == "bare"]

    print("=" * 78)
    print(f"SYMBOL APPLY — {glyph} / {args.sense} -> {row['replacement']}")
    print(f"  {row['meaning']}")
    print("=" * 78)
    if not args.apply:
        print("  DRY RUN — nothing is written. Add --apply.\n")

    gap = unreachable()
    if gap:
        print("  WARNING — swept by the audit, unreachable by this tool:")
        for m in gap:
            print(f"    {m}")
        print("  Add the source ODT to TARGETS or these can be counted forever")
        print("  and never applied.\n")

    total, failures = 0, 0
    for glob, versioned in TARGETS:
        for p in newest(glob, versioned):
            plan = plan_for(p, senses, args.sense, glyph)
            if not plan:
                continue
            total += len(plan)
            dst = bumped_name(p) if versioned else p
            print(f"\n  {p.relative_to(REPO)}  ->  {dst.name}   {len(plan)} occurrence(s)")
            for _, _, _, ctx in plan[:args.context]:
                print(f"      ...{ctx}...")
            if len(plan) > args.context:
                print(f"      ... {len(plan) - args.context} more")
            if args.apply:
                spans = [(a, b, r) for a, b, r, _ in plan]
                if not edit_spans(p, dst, spans, len(spans)):
                    failures += 1

    print("\n" + "=" * 78)
    print(f"  {total} occurrence(s) of {glyph} as {args.sense}"
          + ("" if args.apply else "  — dry run, nothing written"))
    if failures:
        print(f"  {failures} document(s) FAILED their guards and were not written")
    if args.apply and not failures:
        print("  Refresh mirrors, then re-run symbol_check to confirm the sense is clear.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
