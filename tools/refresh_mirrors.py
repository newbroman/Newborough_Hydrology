#!/usr/bin/env python3
"""
refresh_mirrors.py
==================
Regenerate the markdown mirrors that the document lints read.

The ODTs (and the report's master .odm) are the editing surface; the mirrors
under report_edits/text/ and docs/**/ are the machine-readable surface that tools/audit_number_drift.py and
tools/cite_check.py search. A mirror that is not regenerated after an ODT edit
silently turns every lint into a check of yesterday's text — which is exactly
how five stale cluster coefficients survived in report9 and Paper 1 while the
tooling reported clean.

Mirrors are GENERATED. Never hand-edit one; the next run overwrites it.

Versioned documents (Methods Supplement, Supplementary Material, Papers) mirror
their HIGHEST version only, resolved by natural sort of the _v1_9_10-style
suffix, so a bumped filename is picked up without editing this script.

Usage:
    python3 tools/refresh_mirrors.py            # refresh everything
    python3 tools/refresh_mirrors.py --check    # fail if any mirror is stale (content stamp; mtime for legacy)
    python3 tools/refresh_mirrors.py --selftest # the --check classification on synthetic ODTs
    python3 tools/refresh_mirrors.py --only report10
"""
from __future__ import annotations

__version__ = "1.15.0"  # 2026-12-26 (D-386, changelog 2026-12-26i): PaperM_JoH_v*.odt, the Journal of Hydrology version
#   DERIVED from Paper M by tools/derive_doc.py, joins the mirrors (docs/papers/paper_M/text/PaperM_JoH.md), and with them
#   doc_version_sync, docglob_lint, field_sync, form_label_lint, year_field_lint and review_page. "PaperM_v*" does not
#   match it (the glob is anchored at _v). Was "1.14.0"  # 2026-12-20: --check takes the CONTENT STAMP as the authority. A stamped mirror whose
#   source-sha256 matches its live source is current whatever the mtimes say; an older mirror mtime is printed as
#   advisory. Measured 2026-12-20: every fresh drive_pull (or git checkout) left the ODTs newer than their mirrors,
#   so report9 read STALE while `--verify --only report9` gave MATCH byte for byte. mtime still decides for a legacy
#   (unstamped) mirror, which carries no content evidence. The section-4b guard is unchanged: a stamp that disagrees
#   with the ODT on disk is STALE (content) whatever the mtimes, and a touched mirror cannot clear it. --selftest.
# 1.13.0  # 2026-12-19 (D-380, changelog 2026-12-19i): the Paper U family (Hollingham 2026g, the mapping paper) is registered. Was "1.12.1"  # Hollingham (2026) — 2026-12-08 (T-16 Step 0; Martin 2026-12-08: "1. Do Step 0 now (tooling only)"): the report_edits path(s) come from tools/doc_paths.py, no literal. Nothing moved: declared inputs.
# 1.12.0  # 2026-11-30 (D-354): PaperC_SI retired - no longer a mirror source, so field_sync no longer checks it. Was "1.11.0"  # Hollingham (2026) — 2026-11-26 (the Fable gate review; D-327): declares the ODTs as an input - SKIP without them
#   (a session without the Drive secret) instead of a crash or a false "STALE, regenerate"; a WRITE without them is
#   refused, because it rebuilt the committed file from nothing (87 provenance-ledger lines deleted in the review).
# 1.10.0  # Hollingham (2026) - 2026-11-23 (J-32 for J-29). PaperC_SI_v*.odt, the SI of Paper C, joins the mirrors
#   (its mirror is named for the family, beside PaperC's). The resolver keeps PaperC_v* and PaperC_SI_v* apart by the "_v" in the glob.
# 1.9.0  # Hollingham (2026) - 2026-11-23 (J-31 for J-32 item 1). PaperC_v*.odt (Hollingham 2026f, born
#   2026-11-23e) joins the mirrors (docs/papers/paper_C/text/PaperC.md), so field_sync.documents() sees its fields and
#   docglob_lint's drift net covers it.
# 1.8.0  # Hollingham (2026) - 2026-10-17 (D-270). Paper2_plain_v*.odt, the plain-language
#   companion to Paper 2, joins the mirrors (docs/papers/paper_2/text/Paper2_plain.md).
# 1.7.0  # Hollingham (2026) - 2026-10-15 (D-265). Paper1_plain_v*.odt, the plain-language
#   companion to Paper 1, joins the mirrors (docs/papers/paper_1/text/Paper1_plain.md).
# 1.6.0  # Hollingham (2026) - 2026-10-12 (D-258). PaperM_plain_v*.odt, the plain-language
#   companion to Paper M, joins the mirrors (docs/papers/paper_M/text/PaperM_plain.md).
# 1.5.0  # Hollingham (2026) - 2026-10-01 (D-220). Paper M joins the mirrors and the
#   drift net (docs/papers/paper_M/PaperM_v*.odt).
# 1.4.0  # Hollingham (2026) - 2026-10-01 (D-219). Number fields: pandoc 3.1.3 drops
#   the displayed text of an ODF user field (<text:user-field-get>), so "Model B gives 6.5" mirrored as
#   "Model B gives ". A document that carries fields is converted from a temporary copy whose
#   content.xml has each field unwrapped to its displayed text; a document without fields converts
#   exactly as before (same bytes). The source hash in the banner is still the source's own.
# 1.3.0  # Hollingham (2026) - 2026-09-08. --check reads a content
#        stamp (source-sha256 of the source's content.xml, plus the pandoc version) now
#        written into every mirror's header on write. A mirror whose stamped hash no
#        longer matches its live source reports STALE (content); a mirror stamped by a
#        pandoc below MIN_PANDOC reports FOREIGN — both fail --check, closing the gap
#        where mtime-only comparison read a foreign or byte-identical-but-wrong mirror
#        as current. A mirror with no stamp (every mirror before this version) reports
#        OK (legacy, mtime only) and is advisory, not a failure; stamps arrive as
#        mirrors are naturally regenerated. --verify is unchanged.
#   1.2.0 (2026-09-08): Regenerates tools/section_map.csv
#        after mirroring any report chapter or the master, so the section map cannot lag the
#        mirrors (it did, on 09-07 and 09-08). section_map.py 1.2.0 --check gates it in check_all.
#   1.1.0 (2026-08-20): report.odm, the
#        LibreOffice MASTER document, joins the mirror set. The master is not
#        an empty shell of links: it carries the title block and the whole
#        ABSTRACT, text that exists in no chapter file. The source glob was
#        "report*.odt", which cannot match a ".odm", so every number in the
#        abstract - five LCSC values, two beta_2 values, the NSE improvement,
#        the clearfell and scraping steps - sat outside the corpus that
#        cite_check.py and audit_number_drift.py search, and had never once
#        been checked against the pipeline. The mirror lands at
#        report_edits/text/report.md, which cite_check's existing
#        "report_edits/text/report*.md" glob already sweeps, so nothing in
#        cite_check.py changes: the corpus follows the mirror, as designed.
#
# 1.0.0  marks the module's state before this change; it carried no
#        __version__ constant previously.

import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from doc_paths import ODT_GLOB, ODM_GLOB, MIRROR_DIR

REPO = Path(__file__).resolve().parents[1]

# (source glob, mirror directory, versioned?) — versioned sources mirror the
# highest version only and drop the version from the mirror name, so the mirror
# path is stable across bumps.
SOURCES = [
    (ODT_GLOB, str(MIRROR_DIR.relative_to(REPO)), False),
    # The master document, mirrored as its own source. Everything the report
    # says before Chapter 6 - title block, author block and the abstract -
    # lives in report.odm and nowhere else, so mirroring only the chapters
    # left the abstract unchecked. pandoc reads the master's own content.xml;
    # the linked sub-documents are mirrored by the line above, so no chapter
    # text is duplicated in the corpus. Not versioned: the filename is stable.
    (ODM_GLOB, str(MIRROR_DIR.relative_to(REPO)), False),
    ("docs/report/Newborough_Methods_Supplement_v*.odt", "docs/report/text", True),
    ("docs/report/Supplementary_Material_v*.odt", "docs/report/text", True),
    ("docs/papers/paper_1/Paper1_v*.odt", "docs/papers/paper_1/text", True),
    # Paper 1's plain-language companion (D-265): typed numbers, as the paper's own are.
    ("docs/papers/paper_1/Paper1_plain_v*.odt", "docs/papers/paper_1/text", True),
    ("docs/papers/paper_1/PAPER1_SI_methods_v*.odt", "docs/papers/paper_1/text", True),
    # Paper 2's files are named Hollingham_2026_Paper2_amended[_v2].odt, so the
    # old "Paper2_v*.odt" pattern never matched anything and the paper was
    # silently outside the corpus - present in this list, absent from the net.
    ("docs/papers/paper_2/Hollingham_2026_Paper2_amended*.odt",
     "docs/papers/paper_2/text", True),
    # Paper 2's plain-language companion (D-270): typed numbers, as the paper's own are.
    ("docs/papers/paper_2/Paper2_plain_v*.odt", "docs/papers/paper_2/text", True),
    # Paper M (methods paper, D-220): born with number fields (tools/field_md_build.py).
    ("docs/papers/paper_M/PaperM_v*.odt", "docs/papers/paper_M/text", True),
    # Paper M's plain-language companion (D-258): born with number fields, the same fields as the paper.
    ("docs/papers/paper_M/PaperM_plain_v*.odt", "docs/papers/paper_M/text", True),
    # Paper M's Journal of Hydrology version (D-386): BUILT from Paper M by tools/derive_doc.py and its recipe
    # tools/derived/PaperM_JoH.json; its prose is never edited directly (odt_edit 1.15.0 refuses). 1.15.0.
    ("docs/papers/paper_M/PaperM_JoH_v*.odt", "docs/papers/paper_M/text", True),
    ("docs/papers/paper_C/PaperC_v*.odt", "docs/papers/paper_C/text", True),   # 1.9.0
    # Paper U, the mapping paper (D-380, Hollingham 2026g): split from Paper 1 with its fields (1.13.0).
    ("docs/papers/paper_U/PaperU_v*.odt", "docs/papers/paper_U/text", True),
    # 1.10.0 added PaperC_SI_v*.odt here; retired 2026-11-30 (D-354, Martin: "retire the SI"): it backed Paper C v1_1
    # (the coastal-gradient paper), its decomposition does not survive the 2010 headline window, and v1_4 cites none of it.
    # Reader-facing documents. They quote the same pipeline numbers as the
    # report, and until 2026-08-18 nothing would have told us when one drifted.
    ("docs/academic_summaries/academic_Summary_v*.odt",
     "docs/academic_summaries/text", True),
    ("docs/academic_summaries/crynodeb_academaidd_v*.odt",
     "docs/academic_summaries/text", True),
    ("docs/public_summaries/public_summary_*.odt",
     "docs/public_summaries/text", False),
    ("docs/web_tools/NRG_Web_Tools_*.odt", "docs/web_tools/text", False),
]

_VER = re.compile(r"_v(\d+(?:[_.]\d+)*)\.odt$")



# THE MIRRORS ARE NOT PANDOC-VERSION-INDEPENDENT, AND OLD PANDOC LOSES CONTENT.
#
# This project runs on two machines — the bridge VM and the cloud container —
# and their pandoc differs. Regenerating report8 on the bridge's 2.9.2.1 against
# the committed mirror produced 2,300 changed lines, of which:
#
#   cosmetic   setext headings instead of ATX (pandoc changed the default at
#              2.11.2), and underscores escaped where the committed mirrors
#              leave them bare — run\_analysis.py against run_analysis.py.
#   NOT cosmetic
#              DISPLAY EQUATIONS DROPPED ENTIRELY. report8's Thornthwaite heat
#              index, $$I = \sum (T_m/5)^{1.514}$$, is simply absent from the
#              2.9.2.1 output.
#
# The mirrors are the surface cite_check and symbol_check search. A mirror that
# has quietly lost its equations is worse than a stale one, because nothing
# reports it: the lints go on passing over text that is no longer there.
#
# Verified 2026-08-23: pandoc 3.1.3 reproduces ALL 23 committed mirrors byte for
# byte — not one sampled document. `--verify` is that check, and re-running it is
# how the claim stays true rather than becoming a comment nobody tests.
#
# So the generator is pinned, not merely configured. Writing on an unsupported
# pandoc ABORTS. --check WARNS and does not gate, because a "drift" report that
# is really a version difference would train the reader to ignore the gate.
MIN_PANDOC = (3, 0)


def _source_content_hash(src: Path) -> str:
    """First 16 hex of sha256 of content.xml inside src's ODT/ODM zip.

    The zip's own mtimes churn without the content changing, and the zip
    bytes themselves are not stable across LibreOffice saves that touch
    nothing semantic — content.xml is the actual text and markup, so it is
    what the stamp hashes.
    """
    with zipfile.ZipFile(src) as zf:
        data = zf.read("content.xml")
    return hashlib.sha256(data).hexdigest()[:16]


# Header stamp fields, written by convert() and read back by --check. Kept as
# module-level patterns (not inline in the two call sites) so the write side
# and the read side cannot drift out of sync with each other.
_STAMP_SHA_RE = re.compile(r"source-sha256=([0-9a-f]{16})")
_STAMP_PANDOC_RE = re.compile(r"pandoc=(\d+)\.(\d+)\.(\d+)")


def _read_stamp(dst: Path) -> tuple[str | None, tuple[int, ...] | None]:
    """Return (source_sha256, pandoc_version) parsed from a mirror's header.

    Either or both come back None when the mirror predates this stamp (every
    mirror written before 1.3.0) — that is the legacy case, not an error.
    Reads only the first couple of lines: mirrors can be large and the stamp
    always lives in the header.
    """
    with dst.open("r", encoding="utf8", errors="replace") as f:
        head = f.readline() + f.readline()
    sha_m = _STAMP_SHA_RE.search(head)
    pandoc_m = _STAMP_PANDOC_RE.search(head)
    sha = sha_m.group(1) if sha_m else None
    pandoc = tuple(int(g) for g in pandoc_m.groups()) if pandoc_m else None
    return sha, pandoc


def _pandoc_version() -> tuple:
    import subprocess
    out = subprocess.run(["pandoc", "--version"], capture_output=True, text=True).stdout
    m = re.search(r"pandoc\s+(\d+)\.(\d+)(?:\.(\d+))?", out)
    if not m:
        raise SystemExit("cannot determine the pandoc version")
    return tuple(int(g) for g in m.groups(default="0"))


PANDOC_VERSION = _pandoc_version()
PANDOC_OK = PANDOC_VERSION >= MIN_PANDOC


def require_supported_pandoc(writing: bool) -> None:
    if PANDOC_OK:
        return
    v = ".".join(str(n) for n in PANDOC_VERSION)
    msg = (f"pandoc {v} is below the pinned minimum "
           f"{'.'.join(str(n) for n in MIN_PANDOC)}. It drops display equations "
           f"from the mirrors and escapes underscores the committed mirrors "
           f"leave bare.")
    if writing:
        raise SystemExit(
            f"  ABORT  {msg}\n"
            f"         Regenerate on a machine with pandoc >= "
            f"{'.'.join(str(n) for n in MIN_PANDOC)} (the cloud container has "
            f"3.1.3); do not commit mirrors written here.")
    print(f"  WARN   {msg}")
    print("         --check compares the source's content hash with the mirror's stamp; it "
          "does not")
    print("         re-run pandoc, so a mirror written here can read as current while "
          "missing its equations.")


_ATX_FLAG = "--markdown-headings=atx"

def _version_key(p: Path):
    m = _VER.search(p.name)
    return [int(n) for n in re.split(r"[_.]", m.group(1))] if m else [-1]


def _stem_without_version(p: Path) -> str:
    return _VER.sub("", p.name) or p.stem


def resolve() -> list[tuple[Path, Path]]:
    """Return [(source_odt, mirror_md)] after version resolution."""
    jobs: list[tuple[Path, Path]] = []
    for pattern, mirror_dir, versioned in SOURCES:
        matches = sorted(REPO.glob(pattern))
        if not matches:
            continue
        if versioned:
            latest = max(matches, key=_version_key)
            matches = [latest]
        for src in matches:
            name = _stem_without_version(src) if versioned else src.stem
            jobs.append((src, REPO / mirror_dir / f"{name}.md"))
    return jobs


_FIELD_GET = re.compile(r"<text:user-field-get\b[^>]*>(.*?)</text:user-field-get>", re.S)


def _unwrapped_copy(src: Path, tmp: str) -> Path:
    """src itself when it has no number fields; else a copy with each field unwrapped (1.4.0)."""
    import zipfile                                            # noqa: PLC0415
    with zipfile.ZipFile(src) as zin:
        xml = zin.read("content.xml").decode("utf-8")
        if "<text:user-field-get" not in xml:
            return src
        out = Path(tmp) / src.name
        with zipfile.ZipFile(out, "w") as zout:
            for info in zin.infolist():
                data = _FIELD_GET.sub(r"\1", xml).encode("utf-8") if info.filename == "content.xml" \
                    else zin.read(info.filename)
                zout.writestr(info, data)
    return out


def convert(src: Path, dst: Path) -> None:
    require_supported_pandoc(writing=True)
    dst.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(
            ["pandoc", "-f", "odt", "-t", "markdown", "--wrap=none",
             _ATX_FLAG,
             "-o", str(Path(tmp) / "out.md"), str(_unwrapped_copy(src, tmp))],
            check=True, capture_output=True,
        )
        text = (Path(tmp) / "out.md").read_text(encoding="utf8")
    src_hash = _source_content_hash(src)
    pandoc_str = ".".join(str(n) for n in PANDOC_VERSION)
    banner = (f"<!-- GENERATED MIRROR of {src.relative_to(REPO)} — do not edit. "
              f"source-sha256={src_hash} pandoc={pandoc_str} -->\n"
              f"<!--      Regenerate with: python3 tools/refresh_mirrors.py -->\n\n")
    dst.write_text(banner + text, encoding="utf8")


def classify(src: Path, dst: Path) -> tuple[str, list[str]]:
    """--check's verdict on one mirror: (status, advisory notes). 1.14.0.

    status is one of
      OK        stamped, and the stamp's source-sha256 equals the live source's content hash
      LEGACY    unstamped and not older than its source (mtime is all there is to go on)
      STALE     missing; stamp disagrees with the live source; or unstamped and older than its source
      FOREIGN   stamped by a pandoc below MIN_PANDOC (wins over OK: the content may be short)

    The content stamp is the authority. mtime is consulted only for an unstamped mirror, because the
    mtimes carry no content evidence: drive_pull (rclone) and a git checkout each reset them, so a fresh
    tree reads every ODT as newer than its mirror. A stamp that disagrees with the ODT on disk is STALE
    whatever the mtimes say - touching the mirror cannot clear it (CLAUDE.md section 4b). What the stamp
    cannot see is an ODT that is itself stale (an old copy on this disk): that is the Drive comparison's
    job (nrg_git.sh mirror source guard, cloud_ship --verify), not this check's.
    """
    if not dst.exists():
        return "STALE", ["missing"]
    sha, pandoc = _read_stamp(dst)
    older = dst.stat().st_mtime < src.stat().st_mtime
    notes: list[str] = []
    if pandoc is not None and pandoc < MIN_PANDOC:
        return "FOREIGN", [f"pandoc {'.'.join(str(n) for n in pandoc)}"]
    if sha is None:
        return ("STALE", ["legacy, no stamp; mirror older than source"]) if older \
            else ("LEGACY", ["legacy, mtime only"])
    if sha != _source_content_hash(src):
        return "STALE", ["content: stamp " + sha + " != source " + _source_content_hash(src)]
    if older:
        notes.append("mtime older than source; content stamp matches (advisory - a pull or checkout resets mtimes)")
    return "OK", notes


def _selftest() -> int:
    """Synthetic ODTs and mirrors with forced mtimes; no pandoc run, no repository file touched.

    The fixture mirrors are named *.mirror, not *.md: docref_lint reads a quoted *.md as a citation.
    """
    import os                                                 # noqa: PLC0415
    fails = 0

    def odt(path: Path, body: str) -> Path:
        with zipfile.ZipFile(path, "w") as z:
            z.writestr("mimetype", "application/vnd.oasis.opendocument.text")
            z.writestr("content.xml", f"<office:document-content>{body}</office:document-content>")
        return path

    def mirror(path: Path, src: Path | None, pandoc: str = "3.1.3") -> Path:
        stamp = f" source-sha256={_source_content_hash(src)} pandoc={pandoc}" if src else ""
        path.write_text(f"<!-- GENERATED MIRROR of x.odt — do not edit.{stamp} -->\n<!-- r -->\n\nbody\n",
                        encoding="utf8")
        return path

    def age(path: Path, t: float) -> None:
        os.utime(path, (t, t))

    with tempfile.TemporaryDirectory() as tmp:
        d = Path(tmp)
        T = 1_700_000_000.0
        a = odt(d / "a.odt", "<p>the text</p>")
        b = odt(d / "b.odt", "<p>the text, edited</p>")
        cases = []
        # 1. the 2026-12-20 case: a fresh pull leaves the ODT newer; the stamp matches -> current, advisory
        m = mirror(d / "pulled.mirror", a); age(m, T); age(a, T + 3600)
        cases.append(("fresh pull, stamp matches, mirror older", *classify(a, m), "OK", True))
        # 2. section 4b: the ODT was edited after the mirror was written -> STALE although the mirror is newer
        m = mirror(d / "edited.mirror", a); age(b, T); age(m, T + 3600)
        cases.append(("ODT edited, mirror touched newer", *classify(b, m), "STALE", False))
        # 3. the same edit with honest mtimes
        m = mirror(d / "edited2.mirror", a); age(m, T); age(b, T + 3600)
        cases.append(("ODT edited, mirror older", *classify(b, m), "STALE", False))
        # 4. stamp matches and mtimes agree -> plain OK, no note
        m = mirror(d / "plain.mirror", a); age(a, T); age(m, T + 3600)
        cases.append(("stamp matches, mirror newer", *classify(a, m), "OK", False))
        # 5/6. legacy: mtime is all there is
        m = mirror(d / "leg_old.mirror", None); age(m, T); age(a, T + 3600)
        cases.append(("legacy, mirror older", *classify(a, m), "STALE", False))
        m = mirror(d / "leg_new.mirror", None); age(a, T); age(m, T + 3600)
        cases.append(("legacy, mirror newer", *classify(a, m), "LEGACY", False))
        # 7. foreign pandoc, even with a matching stamp and a newer mirror
        m = mirror(d / "foreign.mirror", a, pandoc="2.9.2"); age(a, T); age(m, T + 3600)
        cases.append(("foreign pandoc, stamp matches", *classify(a, m), "FOREIGN", False))
        # 8. missing mirror
        cases.append(("mirror missing", *classify(a, d / "absent.mirror"), "STALE", False))
        for label, got, notes, want, want_note in cases:     # each classified as it was set up: a.odt is re-aged
            noted = any("advisory" in n for n in notes)
            ok = got == want and noted == want_note
            fails += not ok
            print(f"  {'PASS' if ok else 'FAIL'}  {label}: {got}"
                  f"{' (advisory note)' if noted else ''}  (want {want}{' + note' if want_note else ''})")
    print(f"refresh_mirrors selftest: {'OK' if not fails else f'{fails} FAILED'}")
    return 1 if fails else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="report stale mirrors and exit non-zero; write nothing")
    ap.add_argument("--only", default=None, help="substring filter on source name")
    # Ask for the resolved source rather than guessing it. `ls | tail` sorts
    # v1_9 AFTER v1_18, which on 2026-08-23 produced a confident report that
    # Paper 1's Table 9 was stale on four axes — read out of Paper1_v1_9.odt
    # while the live document was Paper1_v1_19.odt and the table was correct.
    # resolve() has always known which file is current; nothing exposed it.
    ap.add_argument("--paths", action="store_true",
                    help="print the resolved source -> mirror pairs and exit")
    # --check reads modification times and nothing else, and says so. That is
    # cheap and it is also how two people can spend an evening arguing about
    # pandoc: on 2026-08-23 a mirror was compared against a regeneration of a
    # source that had been re-saved by LibreOffice in between, the difference
    # was attributed to a version divergence between two pandocs, and the
    # claim survived because nothing could answer "is this mirror actually
    # what its source produces?". --verify answers exactly that, by
    # regenerating into a temporary directory and comparing bytes.
    ap.add_argument("--verify", action="store_true",
                    help="regenerate each mirror in a temp dir and byte-compare; "
                         "reads content, not timestamps")
    ap.add_argument("--selftest", action="store_true",
                    help="run --check's classification on synthetic ODTs and exit")
    args = ap.parse_args()
    if args.selftest:
        return _selftest()
    # 2026-11-26 (the Fable gate review; D-327): the ODTs are an input. Without them (a session without the
    # Drive secret, CLAUDE.md 4g) this gate said STALE or crashed; it now says SKIP and names what is missing.
    sys.path.insert(0, str(REPO / "tools"))
    from gate_inputs import declare_inputs
    _inp = declare_inputs("refresh_mirrors", odts=[ODT_GLOB, ODM_GLOB, "docs/papers/*/*.odt"])
    if _inp.absent and not (args.check or args.paths):
        print("refresh_mirrors: REFUSED - no ODTs here; writing now would rebuild the committed file from nothing")
        return 1
    if _inp.absent:
        return _inp.skip()

    jobs = resolve()
    if args.only:
        jobs = [j for j in jobs if args.only in j[0].name]
    if not jobs:
        print("No sources matched.")
        return 1

    if args.paths:
        for src, dst in jobs:
            print(f"{src.relative_to(REPO)}  ->  {dst.relative_to(REPO)}")
        return 0
    if args.check:
        require_supported_pandoc(writing=False)

    if args.verify:
        require_supported_pandoc(writing=True)
        drift = []
        for src, dst in jobs:
            if not dst.exists():
                print(f"MISSING  {dst.relative_to(REPO)}")
                drift.append(dst)
                continue
            with tempfile.TemporaryDirectory() as tmp:
                probe = Path(tmp) / "probe.md"
                convert(src, probe)
                same = probe.read_bytes() == dst.read_bytes()
            print(f"{'MATCH' if same else 'DRIFT'}    {dst.relative_to(REPO)}"
                  f"   <- {src.relative_to(REPO)}")
            if not same:
                drift.append(dst)
        v = ".".join(str(n) for n in PANDOC_VERSION)
        if drift:
            print(f"\n{len(drift)} mirror(s) are NOT what their source produces "
                  f"under pandoc {v}.\nEither the source changed since the mirror "
                  f"was written, or this pandoc differs from the one that wrote "
                  f"it.\nRegenerate, and if the content then changes, the mirror "
                  f"was stale; if it does not, the two pandocs agree after all.")
            return 1
        print(f"\nAll {len(jobs)} mirrors reproduce byte for byte under "
              f"pandoc {v}.")
        return 0

    stale = []
    foreign = []
    legacy = 0
    advisory = 0
    for src, dst in jobs:
        if args.check:
            status, notes = classify(src, dst)
            label = {"OK": "OK   ", "LEGACY": "OK   "}.get(status, status)
            print(f"{label}  {dst.relative_to(REPO)}   <- {src.relative_to(REPO)}")
            for n in notes:
                print(f"       {n}")
            if status == "STALE":
                stale.append(dst)
            elif status == "FOREIGN":
                foreign.append(dst)
            elif status == "LEGACY":
                legacy += 1
            advisory += any("advisory" in n for n in notes)
            continue
        convert(src, dst)
        print(f"  wrote {dst.relative_to(REPO)}  <- {src.relative_to(REPO)}")

    if args.check and (stale or foreign):
        print(f"\n{len(stale)} mirror(s) stale, {len(foreign)} foreign-pandoc "
              f"— run tools/refresh_mirrors.py")
        print(f"{legacy} mirror(s) still legacy (no content stamp; advisory only).")
        return 1
    if args.check:
        print(f"\nAll mirrors current. {legacy} mirror(s) still legacy "
              f"(no content stamp; advisory only).")
        if advisory:
            print(f"{advisory} mirror(s) older than their source by mtime with a matching content stamp "
                  f"(advisory: a pull or checkout resets mtimes; --verify settles it).")
        return 0
    # The section map is read from the same ODTs the mirrors are: regenerate it
    # whenever a report chapter or the master was mirrored, so map and mirror
    # cannot diverge (section_map.py has promised this since it was written and
    # nothing did it; the map went stale on 09-07 and 09-08). Not for --only on
    # a non-report document: the map covers the report chapters only.
    if any(src.name.startswith("report") for src, _ in jobs):
        import subprocess
        r = subprocess.run([sys.executable, str(REPO / "tools" / "section_map.py")],
                           capture_output=True, text=True)
        print(r.stdout.rstrip().splitlines()[0] if r.stdout.strip() else "  section_map: (no output)")
        if r.returncode:
            print(r.stderr.rstrip()); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
