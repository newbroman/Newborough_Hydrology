#!/usr/bin/env python3
"""Check every typed pipeline count in the corpus against the committed manifest.

WHY THIS EXISTS. CLAUDE.md's first non-negotiable is that the pipeline step
count is derived and never hard-typed, and that documents quote
`outputs/pipeline_manifest.json`. On 2026-09-09 a sweep found the count typed in
NINE places across the corpus at FOUR different vintages:

    43   the Welsh academic summary
    52   the English academic summary, PIPELINE_README.md
    53   report8 §3.1, report12, report15, and the report.odm abstract
    54   the Methods Supplement, index.html   <- the manifest's actual value

Every one of those sentences ALSO told the reader that the canonical count lives
in the manifest. Knowing where the truth is has never been the problem; nothing
compared the two.

`sync_index_counts.py` already stamps the files that are plain text in the
repository (index.html, PIPELINE_README.md), so those cannot drift. This gate is
for the rest: the counts that live inside ODTs, which no script can rewrite
safely and which therefore have to be CHECKED instead.

HOW IT WORKS. `tools/pipeline_count_claims.csv` binds one occurrence to one
manifest field:

    claim_id   short name
    doc        mirror path the count appears in
    context    literal text that must appear EXACTLY ONCE in that doc, and must
               contain the number, so a reworded sentence fails loudly rather
               than silently checking nothing
    field      manifest key: total_registered | total_phases |
               by_tier.analytical_toplevel | by_tier.display_utility |
               by_tier.optin_diagnostic | by_exec.default | by_exec.optin |
               by_exec.ondemand
    members    (optional, 1.1.0) tier=A|D|X or exec=default|optin|ondemand: the
               context carries the script LIST too, which must equal the
               manifest's steps of that tier/exec as a set; the count is the one
               number before the list

The number is read out of the context by position, so the register never repeats
it — there is no second copy of the count to go stale.

WHAT IT CANNOT CHECK. A count expressed as a RANGE of identifiers rather than a
number — "sub-scripts 10a-10n", which implies fourteen without writing it — has
no single number to read, and the exactly-one-number guard refuses it rather
than checking the wrong digits. The manifest carries `clearfell_substeps` and
`scraping_substeps`, so those two claims are real and unwatched; expressing them
would need a range mode, which is more machinery than two rows justify. They are
named here so the gap is recorded rather than assumed away.

The same guard refuses two further shapes, found 2026-09-09 when `by_exec.ondemand`
was added. A count written as a WORD - "and one (Script 27, greyscale conversion)"
in report8 - carries no digit to read; and a count sitting beside an identifier -
"and 1 - Script 27, ..." in the Methods Supplement - puts two numbers in the
context, so the exactly-one-number guard cannot tell the count from the script
number. Narrowing the context to isolate the digit would pin the row to a fragment
too short to stay unique. Both were tried, both refused, and neither is registered:
`by_exec.ondemand` is 1 and moves only if a second on-demand step is ever added, so
the cost of the machinery exceeds the risk. Recorded, not assumed away.

1.1.0 (2026-12-23) closed both: a word-form count is read ("twelve" -> 12), and a
row with a `members` selector reads the script list out of the context, checks it
as a set against the manifest, and takes the count from the text before the list.
The first rows registered that way found "twelve diagnostic" / "eight (Scripts
24b, 31, 31b, 50, ...)" in report8 and the Supplement against a manifest of 17 and
13 - the Script 50 split and Script 56 had moved both, and nothing looked.

Usage:
    python3 tools/pipeline_count_lint.py            # check, exit 1 on drift
    python3 tools/pipeline_count_lint.py --backlog  # unregistered count-like text
    python3 tools/pipeline_count_lint.py --selftest # prove it detects drift
"""
from __future__ import annotations

__version__ = "1.4.0"  # 2026-12-31 (changelog 2026-12-31k): "forty" to "forty-nine" are read too (41 opt-in diagnostics since Scripts 48t, 48u). Was "1.3.0"  # 2026-12-30: "thirty" to "thirty-nine" are read too (30 opt-in diagnostics since Scripts 48j, 48k). Was "1.2.0"  # 2026-12-28 (changelog 2026-12-28m; SQ-11): number words twenty-one to twenty-nine read as one number, longest alternative first, so report8's "twenty-one diagnostic" (Script 48d) checks as 21, not 20 and 1. Was "1.1.0"  # 2026-12-23 (D-383; Martin 2026-12-23: "add gate checks to the step counts in report 8
#   and the method supplement and the readme phase table"). report8 said "twelve diagnostic" and "eight (Scripts
#   24b, 31, 31b, 50, 51, 53, 54 and 55)" opt-in, the Methods Supplement "12 diagnostic" and "8 --- Scripts ...",
#   while the manifest said 17 and 13: the two shapes 1.0.1 recorded as unregisterable. Now (a) a count may be
#   a WORD ("twelve") as well as digits, and (b) a row may name a `members` selector (tier=X, exec=optin, ...):
#   the script list in the context ("Scripts 24b, 31 and 31b (...), 50a-50e, 51") is read out, parentheticals
#   that are not script lists dropped, lettered ranges and suites expanded, and compared as a SET with the
#   manifest's steps of that tier/exec; the count is then the one number BEFORE the list, so a script number no
#   longer collides with the count. Selftest extended.
# 1.0.2  # Hollingham (2026) — 2026-12-08 (T-16 Step 0; Martin 2026-12-08: "1. Do Step 0 now (tooling only)"): the report_edits path(s) come from tools/doc_paths.py, no literal. Nothing moved: DOC_GLOBS.
# 1.0.1  # Hollingham (2026) — 2026-09-10. Two further unregisterable
#   shapes documented (word-form counts; a count adjacent to a script number),
#   found when by_exec.ondemand was added. No behaviour change.
#
# v1.0.0 (2026-09-09): First version.

import csv
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))  # tools/: doc_paths spells report_edits once (T-16)
from doc_paths import MIRROR_ANY  # noqa: E402
MANIFEST = REPO / "outputs" / "pipeline_manifest.json"
REGISTER = REPO / "tools" / "pipeline_count_claims.csv"

# Documents that state a count in prose and cannot be stamped. index.html and
# PIPELINE_README.md are deliberately absent: sync_index_counts.py owns them.
DOC_GLOBS = [MIRROR_ANY, "docs/*/text/*.md", "docs/*/*/text/*.md"]

_WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen twenty".split())}
# 1.2.0: "twenty-one" .. "twenty-nine" are one number (the opt-in diagnostic count reached 21 with Script 48d).
_UNITS = "one two three four five six seven eight nine".split()
for _k, _u in enumerate(_UNITS, start=1):
    _WORDS[f"twenty-{_u}"] = 20 + _k
    _WORDS[f"thirty-{_u}"] = 30 + _k
    _WORDS[f"forty-{_u}"] = 40 + _k
_WORDS["thirty"] = 30
_WORDS["forty"] = 40
NUM = re.compile(r"\d+|\b(?:" + "|".join(sorted(_WORDS, key=len, reverse=True)) + r")\b", re.I)
SCRIPT_ID = r"\d{1,2}[a-z]?"
LIST_RE = re.compile(r"\bScripts?\s+(" + SCRIPT_ID + r"(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s*(?:--|\u2013)\s*)"
                     + SCRIPT_ID + r")*)")


def _norm(k: str) -> str:
    m = re.match(r"(\d+)([a-z]?)", k)
    return f"{int(m.group(1))}{m.group(2)}"


def manifest_members(selector: str, m: dict) -> set[str] | None:
    """Script keys of the manifest steps a selector picks: tier=A|D|X or exec=default|optin|ondemand."""
    fld, _, val = selector.partition("=")
    if fld not in ("tier", "exec") or not val:
        return None
    out = set()
    for st in m.get("steps", []):
        if str(st.get(fld)) == val:
            k = re.match(r"(?:run_)?(\d{1,2}[a-z]?)_", st["script"])
            if k:
                out.add(_norm(k.group(1)))
    return out


def split_members(ctx: str) -> tuple[str, list[str]] | None:
    """(text before the list, script keys listed). The list starts at the first "Script(s)";
    parentheticals inside it that do not themselves open with "Script" are dropped, so
    "Scripts 24b, 31 and 31b (the Phase 16 remainder), 50" reads as one list."""
    i = re.search(r"\bScripts?\s+\d", ctx)
    if not i:
        return None
    head, body = ctx[:i.start()], ctx[i.start():]
    prev = None
    while prev != body:
        prev = body
        body = re.sub(r"\((?!\s*Scripts?\b)[^()]*\)", " ", body)
    keys: list[str] = []
    for mo in LIST_RE.finditer(body):
        toks = re.split(r"(\s*(?:--|\u2013)\s*|\s*,\s*(?:and\s+)?|\s+and\s+)", mo.group(1))
        ids, seps = toks[0::2], toks[1::2]
        j = 0
        while j < len(ids):
            a = _norm(ids[j])
            if j < len(seps) and re.search(r"--|\u2013", seps[j]) and j + 1 < len(ids):
                b = _norm(ids[j + 1])
                (na, la), (nb, lb) = re.match(r"(\d+)([a-z]?)", a).groups(), re.match(r"(\d+)([a-z]?)", b).groups()
                if na == nb and la and lb:
                    keys += [f"{na}{chr(c)}" for c in range(ord(la), ord(lb) + 1)]
                else:
                    keys += [a, b]          # a numeric range is not expanded: list them
                j += 2
                continue
            keys.append(a)
            j += 1
    return head, keys


def manifest_value(field: str, m: dict):
    node = m
    for part in field.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def docs() -> dict[str, str]:
    out = {}
    for g in DOC_GLOBS:
        for p in sorted(REPO.glob(g)):
            out[str(p.relative_to(REPO))] = p.read_text(encoding="utf-8")
    return out


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        m = {"total_registered": 54, "by_tier": {"analytical_toplevel": 43}}
        ok = (manifest_value("total_registered", m) == 54
              and manifest_value("by_tier.analytical_toplevel", m) == 43
              and manifest_value("by_tier.missing", m) is None
              and manifest_value("nope", m) is None
              and _numbers_in("a 54-step pipeline") == [54]
              and _numbers_in("53 steps across 17 phases") == [53, 17]
              and _numbers_in("twelve diagnostic") == [12]
              and _numbers_in("By tier: 45 analytical") == [45])
        mm = {"steps": [{"script": "24b_x.py", "exec": "optin", "tier": "X"},
                        {"script": "50a_x.py", "exec": "optin", "tier": "X"},
                        {"script": "50b_x.py", "exec": "optin", "tier": "X"},
                        {"script": "09f_x.py", "exec": "default", "tier": "D"},
                        {"script": "run_10_x.py", "exec": "default", "tier": "A"}]}
        h, ks = split_members("eight (Scripts 24b, 50a\u201350b) only behind")
        ok = ok and _numbers_in(h) == [8] and set(ks) == manifest_members("exec=optin", mm)
        h, ks = split_members("2 --- Scripts 24b (the Phase 16 remainder; --step 24b), 50a and 50b --- run")
        ok = ok and _numbers_in(h) == [2] and ks == ["24b", "50a", "50b"]
        h, ks = split_members("one --- Script 09f (the synthesis figure, 1959), and")
        ok = ok and _numbers_in(h) == [1] and set(ks) == manifest_members("tier=D", mm)
        _, ks = split_members("eight (Scripts 24b, 50) only")    # the suite named bare: drift
        ok = ok and set(ks) != manifest_members("exec=optin", mm)
        print("  selftest:", "OK" if ok else "FAILED")
        return 0 if ok else 1

    if not MANIFEST.is_file():
        print(f"  FAULT  {MANIFEST.relative_to(REPO)} missing — run the pipeline")
        return 1
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    corpus = docs()

    if not REGISTER.is_file():
        print(f"  FAULT  {REGISTER.relative_to(REPO)} missing")
        return 1
    rows = list(csv.DictReader(REGISTER.open(encoding="utf-8")))
    if not rows:
        print("  0 registered count(s) — THIS GATE IS CHECKING NOTHING")
        return 1

    bad = 0
    for row in rows:
        cid, doc, ctx, field = row["claim_id"], row["doc"], row["context"], row["field"]
        text = corpus.get(doc)
        if text is None:
            print(f"  FAULT  {cid}: {doc} is not in the corpus — NOT CHECKED")
            bad += 1
            continue
        n = text.count(ctx)
        if n != 1:
            print(f"  FAULT  {cid}: context found {n}x in {doc}, needs exactly 1 "
                  f"— the sentence changed; re-point the register")
            bad += 1
            continue
        sel = (row.get("members") or "").strip()
        members_note = ""
        if sel:
            split = split_members(ctx)
            want_set = manifest_members(sel, man)
            if split is None or want_set is None:
                print(f"  FAULT  {cid}: members={sel!r} but "
                      f"{'no script list in the context' if split is None else 'not a tier=/exec= selector'}")
                bad += 1
                continue
            head, listed = split
            got_set = set(listed)
            if got_set != want_set:
                miss = sorted(want_set - got_set, key=_skey)
                extra = sorted(got_set - want_set, key=_skey)
                print(f"  DRIFT  {cid}: {doc} lists the wrong scripts for {sel}"
                      + (f"; missing {', '.join(miss)}" if miss else "")
                      + (f"; not {sel}: {', '.join(extra)}" if extra else ""))
                print(f"          ...{ctx.strip()[:110]}...")
                bad += 1
            else:
                members_note = f"; scripts == manifest {sel} ({len(want_set)})"
            stated = _numbers_in(head)
        else:
            stated = _numbers_in(ctx)
        if len(stated) != 1:
            print(f"  FAULT  {cid}: the registered context carries {len(stated)} numbers, "
                  f"needs exactly 1 — narrow it to the count being checked")
            bad += 1
            continue
        want = manifest_value(field, man)
        if want is None:
            print(f"  FAULT  {cid}: no manifest field {field!r}")
            bad += 1
            continue
        if stated[0] != want:
            print(f"  DRIFT  {cid}: {doc} says {stated[0]}, the manifest says {want} ({field})")
            print(f"          ...{ctx.strip()[:100]}...")
            bad += 1
        else:
            print(f"  ok     {cid}: {stated[0]} == manifest {field}{members_note}")

    if "--backlog" in argv:
        print("\n  count-like statements not in the register:")
        pat = re.compile(r"[^.]{0,70}\b\d{1,3}[- ](?:registered )?(?:step|steps|cam|phase|phases)\b[^.]{0,40}")
        known = {(r["doc"], r["context"]) for r in rows}
        for doc, text in sorted(corpus.items()):
            for m in pat.finditer(text):
                frag = " ".join(m.group(0).split())
                if not any(c in frag for d, c in known if d == doc):
                    print(f"    {doc}: ...{frag}")

    print(f"\npipeline_count_lint: {'OK' if bad == 0 else 'FAIL'}")
    return 1 if bad else 0


def _numbers_in(s: str) -> list[int]:
    return [int(x) if x.isdigit() else _WORDS[x.lower()] for x in NUM.findall(s)]


def _skey(k: str):
    m = re.match(r"(\d+)([a-z]?)", k)
    return (int(m.group(1)), m.group(2))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
