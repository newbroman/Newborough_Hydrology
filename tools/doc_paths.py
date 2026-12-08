#!/usr/bin/env python3
"""
doc_paths.py — where the report's editable sources and mirrors live.

WHY THIS EXISTS

  `report_edits/` was spelled 36 times across 15 files. That is not a tidiness
  complaint: it is the reason moving the report's sources was ranked as the one
  restructuring step too expensive to attempt during a submission. A path in
  fifteen places is a refactor; a path in one place is a line.

  It also matters because of WHAT lives there. `report_edits/text/*.md` is the
  markdown mirror of every report chapter — the diffable surface of the whole
  corpus, and the thing `cite_check`, `symbol_check`, `reference_lint`,
  `refresh_mirrors`, `doc_version_sync`, `export_lag` and `figref_lint` all read
  (and `snapshot_for_cloud` did, until it was retired on 2026-10-02). On 2026-08-27 two directory moves each silently
  narrowed `docref_lint`'s net — 347 references to 287, then 357 to 290 — in the
  tool whose entire job is noticing a reference go missing. Nothing announced it
  either time. A move of the mirrors would put every one of those eight tools in
  the same position at once.

  So this module is the preparation, not the move. When the sources do go under
  `docs/`, the change is here and the tools follow.

WHAT BELONGS HERE

  Only the roots and the patterns derived from them. A tool that needs one
  particular chapter builds it from `ODT_DIR` or `MIRROR_DIR`; a tool that needs
  to glob uses the string forms, which are relative to the repository root
  because that is what `Path.glob` and the DOC_GLOBS machinery expect.

  Not here: `docs/` and its per-document subfolders. Those are the published
  deliverables, they are addressed by glob rather than by name, and
  `tools/doc_globs.py` already owns the list of what gets swept.

THE RULE (T-16 Step 0, Martin 2026-12-08: "1. Do Step 0 now (tooling only)")

  `report_edits` is spelled as a live string in exactly one place: REPORT_EDITS_REL
  below. Every other tool imports a root, a relative form (ODT_REL, MIRROR_REL), a
  glob, or chapter_md()/chapter_odt() (and their _rel forms) from here.

  By 2026-12-06 the August promise had rotted: 76 live spellings in 41 tool files
  (working/updates/T16_plan_2026-12-06.md, J-54), so editing this module would have
  moved 13 importers and left 41 behind - and two of the witnesses (cite_check rows
  reached, table_ref_audit REPORT-SCOPED) would have narrowed silently while green.
  `--check` makes the promise enforced instead of hoped for: it fails on any live
  `report_edits` spelling in public code (*.py, *.sh; tracked, or new and not ignored) outside this file.

  What it does NOT count, and why (the allowlist logic, all of it):
    - a COMMENT (Python `#`, or a shell line whose first non-blank is `#`): it
      describes the path, it does not resolve it;
    - a DOCSTRING or other bare string statement: prose about the path;
    - a line carrying the marker `doc_paths: literal` with its reason beside it:
      a spelling that is DATA rather than a path (docref_lint's placeholder
      "report_edits/text/reportN.md" names prose in recovered documents, and must
      keep naming that prose after a move).
  Out of scope by design: the data registers keyed by the path (citation_index.csv,
  number_fields.csv, ... - Step 1 of the plan), .gitignore and the private
  repository's working/nrg_git.sh (Step 2, by hand in the move commit). `--check`
  prints their counts as an advisory so the Step 1/2 inventory stays visible.

Usage:
    python3 tools/doc_paths.py --check       # the guard (check_all, "document net")
    python3 tools/doc_paths.py --selftest
"""
from __future__ import annotations

__version__ = "1.2.0"  # 2026-12-08 (T-16 Step 2; Martin card 16:05 "1. T-16 Steps 1–4 now", chat "go ahead with T-16"): THE MOVE. REPORT_EDITS_REL is "docs/report/source"; the mirrors were git-mv'd, the ODTs moved, and the data registers rewritten in the same commit (5,929 substitutions, counted).
# Was "1.1.0"  # Hollingham (2026) — 2026-12-08 (T-16 Step 0; Martin 2026-12-08: "1. Do Step 0 now
#   (tooling only)"). REPORT_EDITS_REL is the one live spelling; ODT_REL, MIRROR_REL, ODT_ANY, chapter_*_rel()
#   added and the four globs DERIVED from it (were spelled out); --check, the guard, and --selftest. Nothing moved.
# 1.0.0  # Hollingham (2026) — 2026-08-27.

from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# ── the roots ────────────────────────────────────────────────────────────────
# REPORT_EDITS_REL is THE spelling (1.1.0). A move of the report sources edits this line;
# the relative forms, the Paths and the globs below all follow it.
REPORT_EDITS_REL = "docs/report/source"  # T-16 Step 2, 2026-12-08: was "report_edits"
ODT_REL      = f"{REPORT_EDITS_REL}/odt"  # repo-relative, for globs, prefixes and declared inputs
MIRROR_REL   = f"{REPORT_EDITS_REL}/text"
REPORT_EDITS = REPO / REPORT_EDITS_REL    # the editable report sources
ODT_DIR      = REPO / ODT_REL             # chapters + the master, gitignored
MIRROR_DIR   = REPO / MIRROR_REL          # pandoc mirrors, tracked and diffable

# ── the master document ──────────────────────────────────────────────────────
# report.odm is an ODF *master*: it carries the front matter and links the
# chapter sub-documents. It is the one .odm the .gitignore admits.
MASTER_ODM   = ODT_DIR / "report.odm"
MASTER_MD    = MIRROR_DIR / "report.md"

# ── glob patterns, relative to REPO ──────────────────────────────────────────
# Strings rather than Paths: these are handed to REPO.glob() and to the
# DOC_GLOBS list, both of which want a repo-relative pattern.
# 1.1.0: derived from the relative roots (they were spelled out, so a move was five edits, not one).
ODT_GLOB     = f"{ODT_REL}/report*.odt"
ODM_GLOB     = f"{ODT_REL}/report.odm"
ODT_ANY      = f"{ODT_REL}/*.odt"
MIRROR_GLOB  = f"{MIRROR_REL}/report*.md"
MIRROR_ANY   = f"{MIRROR_REL}/*.md"


def chapter_odt(n: str | int) -> Path:
    """The ODT for chapter n — `chapter_odt(8)` -> report_edits/odt/report8.odt.

    Several tools carried the chapter filenames as literals, which is how
    `fix_stale_refs` came to hold twenty-one hard-coded paths with no existence
    guard behind them.
    """
    return ODT_DIR / f"report{n}.odt"


def chapter_md(n: str | int) -> Path:
    """The mirror for chapter n — `chapter_md(9)` -> report_edits/text/report9.md."""
    return MIRROR_DIR / f"report{n}.md"


def chapter_odt_rel(n: str | int) -> str:
    """`chapter_odt(n)` as the repository spells it, for keys and declared inputs (1.1.0)."""
    return f"{ODT_REL}/report{n}.odt"


def chapter_md_rel(n: str | int) -> str:
    """`chapter_md(n)` as the repository spells it: the form the data registers key rows by (1.1.0)."""
    return f"{MIRROR_REL}/report{n}.md"


def rel(p: Path) -> str:
    """A path as the repository sees it, for printing and for glob comparison."""
    try:
        return str(p.relative_to(REPO))
    except ValueError:
        return str(p)



# ── the guard (1.1.0, T-16 Step 0) ───────────────────────────────────────────
# The literal is assembled, not spelled, so this file's own scan needs no exemption to read itself;
# the file is still skipped, since REPORT_EDITS_REL is the one sanctioned spelling.
_NEEDLE = "report" + "_edits"
_MARKER = "doc_paths: literal"
_SELF = "tools/doc_paths.py"


def _py_live(text: str) -> list[tuple[int, int]]:
    """[(line, occurrences)] of the needle in a Python source's LIVE strings.

    Live = any string constant (f-string parts included) that is not a bare string statement (a docstring is
    one). Comments are never tokens of the AST, so they are excluded by construction. A source that does not
    parse is scanned line by line with `#`-lines dropped, so a syntax error cannot hide a spelling."""
    import ast
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return [(i, ln.count(_NEEDLE)) for i, ln in enumerate(text.splitlines(), 1)
                if _NEEDLE in ln and not ln.lstrip().startswith("#")]
    bare = {id(n.value) for n in ast.walk(tree)
            if isinstance(n, ast.Expr) and isinstance(n.value, (ast.Constant, ast.JoinedStr))}
    # a bare f-string statement's parts are prose too
    for n in ast.walk(tree):
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.JoinedStr):
            bare.update(id(v) for v in ast.walk(n.value))
    lines = text.splitlines()
    hits: dict[int, int] = {}
    for n in ast.walk(tree):
        if (isinstance(n, ast.Constant) and isinstance(n.value, str) and _NEEDLE in n.value
                and id(n) not in bare):
            span = range(n.lineno, (n.end_lineno or n.lineno) + 1)
            if any(_MARKER in lines[k - 1] for k in span if k - 1 < len(lines)):
                continue
            hits[n.lineno] = hits.get(n.lineno, 0) + n.value.count(_NEEDLE)
    return sorted(hits.items())


def _sh_live(text: str) -> list[tuple[int, int]]:
    """[(line, occurrences)] in a shell script: every line but a `#` comment line or a marked one."""
    return [(i, ln.count(_NEEDLE)) for i, ln in enumerate(text.splitlines(), 1)
            if _NEEDLE in ln and not ln.lstrip().startswith("#") and _MARKER not in ln]


def scan(root: Path, paths: list[str]) -> list[tuple[str, int, int]]:
    """[(path, line, occurrences)] of live spellings among `paths` (repo-relative) under `root`."""
    out = []
    for rp in paths:
        if rp == _SELF or not (rp.endswith(".py") or rp.endswith(".sh")):
            continue
        f = root / rp
        try:
            text = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        if _NEEDLE not in text:
            continue
        for ln, k in (_py_live(text) if rp.endswith(".py") else _sh_live(text)):
            out.append((rp, ln, k))
    return out


def _tracked(root: Path, *pathspec: str) -> list[str]:
    import subprocess
    # tracked AND untracked-not-ignored: a new tool is caught before its first commit, not after it
    r = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--cached", "--others", "--exclude-standard",
                        "--", *pathspec],
                       capture_output=True, text=True)
    return [p for p in r.stdout.split("\0") if p] if r.returncode == 0 else []


def _advisory(root: Path) -> str:
    """The out-of-scope inventory (plan Steps 1-2): data files and private code that spell the path."""
    import subprocess
    r = subprocess.run(["git", "-C", str(root), "grep", "-c", "-F", _NEEDLE, "--",
                        ":(exclude)*.py", ":(exclude)*.sh", ":(exclude)*.md", ":(exclude)report_edits/**"],
                       capture_output=True, text=True)
    rows = [ln.rsplit(":", 1) for ln in r.stdout.splitlines() if ":" in ln]
    data = sum(int(k) for _p, k in rows if k.isdigit())
    priv = 0
    nrg = root / "working" / "nrg_git.sh"
    if nrg.exists():
        priv = nrg.read_text(encoding="utf-8", errors="replace").count(_NEEDLE)
    return (f"advisory (out of Step 0's scope): {data} spelling(s) in {len(rows)} tracked non-code file(s) "
            f"(data registers, .gitignore - plan Steps 1-2); working/nrg_git.sh {priv} (private, Step 2 by hand)")


def check(root: Path = REPO) -> int:
    paths = sorted(set(_tracked(root, "*.py", "*.sh")))
    hits = scan(root, paths)
    for rp, ln, k in hits:
        print(f"  LIVE  {rp}:{ln}: {k} spelling(s) of '{_NEEDLE}' - import it from tools/doc_paths.py "
              f"(or mark the line '{_MARKER}' with the reason it is data, not a path)")
    print(f"  {_advisory(root)}")
    if hits:
        print(f"doc_paths --check: FAIL - {sum(k for *_x, k in hits)} live spelling(s) in "
              f"{len({h[0] for h in hits})} file(s) outside tools/doc_paths.py (T-16: the path lives in one place)")
        return 1
    print(f"doc_paths --check: OK - {len(paths)} code file(s) scanned (tracked or new); '{_NEEDLE}' is spelled live only "
          f"in tools/doc_paths.py (REPORT_EDITS_REL)")
    return 0


def selftest() -> int:
    import tempfile
    n = _NEEDLE
    ok = True

    def t(name, cond):
        nonlocal ok
        print(f"  {'PASS' if cond else 'FAIL'}  {name}")
        ok = ok and cond

    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "tools").mkdir()
        files = {
            "tools/a.py": f'"""docstring naming {n}/text is prose."""\n# a comment naming {n}\nX = 1\n',
            "tools/b.py": f'P = "{n}/odt/report9.odt"\n',
            "tools/c.py": f'def f():\n    """{n} in a function docstring."""\n    return f"{n}/text/{{1}}"\n',
            "tools/d.py": f'Q = "{n}/odt/reportN (a placeholder)"  # {_MARKER}: a phrase quoted in documents\n',
            "tools/e.sh": f'# {n} in a comment\nls {n}/odt/*.odt\n',
            "tools/f.py": f'R = "report" + "_x"\n',
            _SELF: f'REPORT_EDITS_REL = "{n}"\n',
            "tools/g.py": f'def broken(:\n    "{n}"\n',
        }
        for rp, body in files.items():
            (root / rp).write_text(body, encoding="utf-8")
        hits = {(p, ln) for p, ln, _k in scan(root, list(files))}
        t("a comment and a module docstring are not live", not any(p == "tools/a.py" for p, _ in hits))
        t("a plain string constant is live", ("tools/b.py", 1) in hits)
        t("an f-string part is live; a function docstring is not", hits & {("tools/c.py", 3)} and
          ("tools/c.py", 2) not in hits)
        t("a marked line is allowlisted", not any(p == "tools/d.py" for p, _ in hits))
        t("a shell command line is live, its comment is not", ("tools/e.sh", 2) in hits
          and ("tools/e.sh", 1) not in hits)
        t("doc_paths.py itself is the one sanctioned spelling", not any(p == _SELF for p, _ in hits))
        t("an unparseable source falls back to a line scan", ("tools/g.py", 2) in hits)
        t("nothing else is reported", hits == {("tools/b.py", 1), ("tools/c.py", 3), ("tools/e.sh", 2),
                                               ("tools/g.py", 2)})
    # the derived forms agree with the Paths, so a one-line move carries everything
    t("ODT_REL/MIRROR_REL agree with ODT_DIR/MIRROR_DIR", rel(ODT_DIR) == ODT_REL and rel(MIRROR_DIR) == MIRROR_REL)
    t("chapter_*_rel agree with chapter_*", rel(chapter_md(9)) == chapter_md_rel(9)
      and rel(chapter_odt(8)) == chapter_odt_rel(8))
    t("the globs derive from the relative roots", ODT_GLOB.startswith(ODT_REL + "/")
      and MIRROR_ANY.startswith(MIRROR_REL + "/") and MIRROR_GLOB.startswith(MIRROR_REL + "/"))
    print(f"doc_paths --selftest: {'OK' if ok else 'FAIL'}")
    return 0 if ok else 1


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    if "--check" in sys.argv[1:]:
        sys.exit(check())
    print(__doc__)
