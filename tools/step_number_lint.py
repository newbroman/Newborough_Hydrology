#!/usr/bin/env python3
# =============================================================================
# step_number_lint.py — a per-step locator in the corpus must agree with the
#                       script it names, as the manifest numbers it.
#
# WHY
#   run_analysis.py is the source of truth for pipeline step numbering;
#   outputs/pipeline_manifest.json is the committed snapshot it emits (per-step
#   index, total, and phase — the phase field added at orchestrator v2.9.0). The
#   Methods Supplement locates scripts inline: "Script 27 ... step 49/50, Phase
#   17". D-023 already put the HEADLINE counts under the manifest guard
#   (_DOCUMENTED_COUNTS), but nothing watched these prose LOCATORS, so they
#   drifted silently: Script 27 read "step 44" and "step 49" in different places
#   while the manifest said 52; 09f/09g/27 kept their pre-insertion numbers after
#   Scripts 39/40/41 were registered ahead of them. This is that missing watch.
#
# THE INVARIANT — keyed on script identity, deliberately narrow
#   A locator of the form  step N[/T][, Phase P]  that names a script beside it
#   (either "<n><letter?>_name.py" or "Script <n><letter?>") must satisfy, for
#   THAT script's manifest record:
#       N == index      T (if written) == total_registered      P (if written) == phase
#   Since 2.1.0 the DENOMINATOR is checked on every locator, paired or not (any
#   /T >= 20 that is not total_registered is stale), ranges are checked against
#   their script list, and a locator with no script beside it takes the script
#   of its list item or heading (see __version__).
#   Only locators paired with a resolvable script are checked. A "step" with no
#   script beside it is not validated — which is what keeps this off the
#   supplement's own "Step 1 / 27" chapter walk (a deliberate, separate scheme
#   that annotates the run_analysis phase in parentheses and denominates by the
#   count of analytical chapters, not the pipeline total). Denominator 27 is also
#   skipped explicitly as belt-and-braces against the walk.
#
# WHY CHECK-ONLY
#   The corpus files are pandoc mirrors of ODT sources; a fix belongs in the ODT
#   (tools/odt_edit.py) with a version bump and a mirror rebuild — a document
#   edit made deliberately. This reports drift and prints the exact old->new the
#   ODT needs.
#
# EXIT CODES
#   0 clean   1 a script-tied locator disagrees with the manifest   2 usage
# =============================================================================
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from doc_globs import DOC_GLOBS

__version__ = "2.1.0"  # 2026-12-23 (D-383; Martin 2026-12-23: "add gate checks to the step counts in report 8 and
#   the method supplement and the readme phase table"). "/68" survived three registrations in the Methods
#   Supplement because the denominator was checked ONLY when a script sat within 60 characters on the same line:
#   chapter-header locators ("Step 51/68" under "S.15c Script 09f"), the Pipeline-at-a-glance bullets (script
#   named >60 chars earlier), table rows and every RANGE ("steps 27--29/68") escaped, and so did plurals
#   ("Steps 46 (Script 34)") and readme.md's hard-wrapped "(Script\n38, step 47". Now: (1) any denominator >= 20
#   that is not total_registered (or the 27-chapter walk) is a fault, paired or not; (2) a located locator (one
#   carrying /total or ", Phase P") resolves its script from the list-item subject, the nearest script before it
#   on the line, or the heading above; (3) ranges are checked against the script list of their clause or
#   heading (min..max index); (4) "Script 50" resolves to its suite 50a-50e, and a suite written as one step is
#   a fault; (5) hard-wrapped prose lines are joined; (6) "Steps 46 (Script 34), 47 (Script 38)" lists are
#   checked item by item. 19 new selftest cases. Was "2.0.2"  # 2026-12-08 (T-82): NUMBER_LEDGER.md leaves HISTORY_DOCS (retired). Was "2.0.1"  # Hollingham (2026) — 2026-09-03. Excludes HISTORY_DOCS
#   (decision log, public decisions, ledgers) which quote superseded/example
#   locators. v2.0.0 keyed on script identity;
#   excludes the supplement's 27-chapter walk. (v1 keyed on numerator alone and
#   false-flagged the walk.)

REPO = Path(__file__).resolve().parents[1]
MANIFEST = REPO / "outputs" / "pipeline_manifest.json"

WALK_DENOMINATOR = 27  # the supplement's analytical-chapter walk; never a step total

# History documents quote superseded and example locators by design (the decision
# log describes drift like Script 27 "step 44"; the ledgers record past states).
# cite_check excludes the same set from its spread/citation checks — this is the
# same idea, not a coincidence. DECISIONS_PUBLIC.md is built from the decision log.
HISTORY_DOCS = {"DECISION_LOG.md", "DECISIONS_PUBLIC.md",  # NUMBER_LEDGER.md retired 2026-12-08 (T-82)
                "SCRIPT_LEDGER.md", "FIGURE_LEDGER.md", "TABLE_LEDGER.md",
                "DOC_LEDGER.md", "PARTITION_HISTORY.md"}

# a script named in prose: a filename prefix, or "Script NN[x]"
SCRIPT_RE = re.compile(
    r"(?:\brun_)?(?P<fkey>\d{1,2}[a-z]?)_[A-Za-z0-9_]+\.py"
    r"|\bScript\s+(?P<skey>\d{1,2}[a-z]?)\b"
)
# a LIST of scripts: "Scripts 22, 23, and 24", "Scripts 45--47", "Script 50 suite"
SCRIPTS_LIST_RE = re.compile(
    r"\bScripts?\s+(?P<list>\d{1,2}[a-z]?(?:(?:\s*,\s*(?:and\s+)?|\s+and\s+|\s*(?:--|\u2013)\s*)"
    r"\d{1,2}[a-z]?)*)(?P<suite>\s+suite)?")
# "step 49", "Step 52/71", "steps 27--29/68" (a range; the mirror writes an en dash as --)
STEP_RE = re.compile(
    r"(?i)\bsteps?\s+(?:number\s*\(\s*)?(?P<num>\d+)(?:\s*(?:--|\u2013|to)\s*(?P<num2>\d+))?"
    r"(?:\s*/\s*(?P<den>\d+))?")
PHASE_NEAR_RE = re.compile(r"(?i)\bphase\s+(?P<p>\d+)")
HEADING_RE = re.compile(r"^#{1,6}\s")
# a list item whose subject is a script: "-   **Script 28** (*28_c3_...py*) --- ... Step 34/68"
BULLET_SUBJECT_RE = re.compile(r"^\s*(?:[-*+]|\d+\.)\s+\**\s*Script\s+(?P<key>\d{1,2}[a-z]?)\b")
# "Steps 46 (Script 34), 47 (Script 38), ... and 50 (Script 41)"
_ITEM = r"\d+(?:\s*(?:--|\u2013)\s*\d+)?\s*\(Scripts?\s+[^)]*\)"
STEPS_LIST_RE = re.compile(r"(?i)\bsteps\s+" + _ITEM + r"(?:\s*(?:,\s*(?:and\s+)?|and\s+)" + _ITEM + r")+")
LIST_ITEM_RE = re.compile(r"(?P<n1>\d+)(?:\s*(?:--|\u2013)\s*(?P<n2>\d+))?\s*\((?P<list>Scripts?\s+[^)]*)\)")
# A denominator this small is a procedure's own "step 2/3", not a pipeline total.
MIN_PIPELINE_DENOMINATOR = 20


def norm_key(k: str) -> str:
    # "09" and "9" name the same script; keep any trailing letter (09f, 37b).
    m = re.match(r"(\d+)([a-z]?)", k)
    return f"{int(m.group(1))}{m.group(2)}"


def build_keys(steps):
    """(by_key, suites): by_key maps a script key to (index, phase); suites maps a bare
    number that is NOT itself a script ("50") to the keys of its lettered scripts
    (50a..50e), so "Script 50 suite" and "Script 50, step 60" can be resolved."""
    by_key = {}
    for s in steps:
        fk = re.match(r"(?:run_)?(\d{1,2}[a-z]?)_", s["script"])
        if fk:
            by_key[norm_key(fk.group(1))] = (int(s["index"]), int(s["phase"]))
    suites = {}
    for k in by_key:
        m = re.match(r"(\d+)([a-z])$", k)
        if m and m.group(1) not in by_key:
            suites.setdefault(m.group(1), []).append(k)
    return by_key, suites


def load_manifest():
    if not MANIFEST.exists():
        print(f"  step_number_lint: no manifest at {MANIFEST.relative_to(REPO)} "
              f"— run `python run_analysis.py --manifest-only`", file=sys.stderr)
        raise SystemExit(2)
    m = json.loads(MANIFEST.read_text(encoding="utf-8"))
    total = int(m["total_registered"])
    steps = m.get("steps", [])
    if not steps or "phase" not in steps[0]:
        print("  step_number_lint: manifest carries no per-step 'phase' — rebuild "
              "with orchestrator >= v2.9.0 (`python run_analysis.py --manifest-only`)",
              file=sys.stderr)
        raise SystemExit(2)
    by_key, suites = build_keys(steps)
    return total, by_key, suites


def scripts_on_line(line: str):
    out = []
    for mo in SCRIPT_RE.finditer(line):
        key = mo.group("fkey") or mo.group("skey")
        out.append((mo.start(), norm_key(key)))
    return out


def expand_list(text: str, by_key, suites):
    """The script keys a "Scripts 22, 23, and 24" / "Scripts 50a--50e" / "Script 50 suite"
    list names, expanded through suites and lettered ranges. None if any key is unknown."""
    keys = []
    for mo in SCRIPTS_LIST_RE.finditer(text):
        toks = re.split(r"(\s*(?:--|\u2013)\s*|\s*,\s*(?:and\s+)?|\s+and\s+)", mo.group("list"))
        ids = [t for i, t in enumerate(toks) if i % 2 == 0]
        seps = [t for i, t in enumerate(toks) if i % 2 == 1]
        out, i = [], 0
        while i < len(ids):
            a = norm_key(ids[i])
            if i < len(seps) and re.search(r"--|\u2013", seps[i]) and i + 1 < len(ids):
                b = norm_key(ids[i + 1])
                na, la = re.match(r"(\d+)([a-z]?)", a).groups()
                nb, lb = re.match(r"(\d+)([a-z]?)", b).groups()
                if na == nb and la and lb:          # 50a--50e
                    out += [f"{na}{chr(c)}" for c in range(ord(la), ord(lb) + 1)]
                else:                                # 22--24 (numbers, any letter)
                    out += [k for k in by_key
                            if int(re.match(r"\d+", k).group(0)) in range(int(na), int(nb) + 1)]
                i += 2
                continue
            out.append(a)
            i += 1
        keys += out
    res = []
    for k in keys:
        if k in by_key:
            res.append(k)
        elif k in suites:
            res += suites[k]
        else:
            return None
    return res or None


def heading_subject(lines, lineno):
    """The scripts named by the nearest heading above line `lineno` (1-based)."""
    for j in range(lineno - 1, 0, -1):
        if HEADING_RE.match(lines[j - 1]):
            return lines[j - 1]
    return ""


# Cross-reference words: "as Step 43", "see Step 29", "than Step 37" etc. name
# ANOTHER step, not the adjacent script's own position — never a locator.
_XREF_BEFORE = re.compile(r"(?i)\b(?:see|as|than|to|unlike|like|versus|vs)\s*$")


def pair_script(scripts, sm, line):
    """The script a step locator belongs to, or None if it is a cross-reference.

    Prefers a script named immediately AFTER the step ("Step 48 — 09g_...");
    otherwise the nearest script named just BEFORE it ("Script 09f ... step 47"),
    within a tight window. Returns None for possessive cross-refs ("Step 37's")
    and for prepositional cross-refs ("companion to Step 43")."""
    start, end = sm.start(), sm.end()
    # possessive: "Step 37's surface" -> a reference to step 37, not a locator
    if line[end:end + 1] in ("'", "\u2019"):
        return None
    lead = line[max(0, start - 14):start]
    if _XREF_BEFORE.search(re.sub(r"(?i)\bsteps?\s*$", "", lead)):
        return None
    # "Step 10 (run_10_clearfell.py)" / "Step 48 — 09g_...": a step that
    # INTRODUCES its script — the gap to the following script is only an opening
    # paren or a dash — owns that script. But "at step 32/52), Script 09f" closes
    # 26c's own parenthetical first (a ")" in the gap), so the following script is
    # a new clause, not this step's subject.
    tight = [(pp, k) for pp, k in scripts if end < pp <= end + 8]
    if tight:
        gap = line[end:tight[0][0]]
        if re.match(r"^\s*[(\u2014-]", gap) and ")" not in gap:
            return tight[0][1]
    # Otherwise a script's own locator reads "Script XX (..., step N, ...)": the
    # nearest script named just BEFORE the step, inside its clause.
    # (not across a sentence end: "Script 14b (..., Phase 4). Steps 10 and 11 each invoke")
    before_s = [(pp, k) for pp, k in scripts if pp < start and start - pp <= 60
                and not re.search(r"[.;]\s+[A-Z(*]", line[pp:start + 1])]
    if before_s:
        return before_s[-1][1]
    # Last, a step labelling a slightly-further following script.
    after = [(pp, k) for pp, k in scripts if end <= pp <= end + 18]
    return after[0][1] if after else None


def _is_prose(line: str) -> bool:
    """A wrapped prose line that continues its paragraph (readme.md is hard-wrapped:
    "(Script\\n38, step 47" split a script from its step across two lines)."""
    return bool(line.strip()) and not re.match(r"^(?:\s|#|\||[-*+]\s|\d+\.\s|```|<)", line)


def paragraphs(lines):
    """(first_lineno, joined_text, [(offset, lineno)...]) — hard-wrapped prose lines are
    joined into one paragraph; every other line stands alone."""
    i = 0
    while i < len(lines):
        start = i
        chunks = [lines[i]]
        offs = [(0, i + 1)]
        if _is_prose(lines[i]):
            while i + 1 < len(lines) and _is_prose(lines[i + 1]):
                i += 1
                offs.append((sum(len(c) + 1 for c in chunks), i + 1))
                chunks.append(lines[i])
        yield start + 1, " ".join(chunks), offs
        i += 1


def _lineno_at(offs, pos):
    ln = offs[0][1]
    for o, n in offs:
        if o <= pos:
            ln = n
    return ln


def check_text(text: str, total: int, by_key, suites, walk=WALK_DENOMINATOR):
    """Findings for one document: (lineno, reason, ctx, old, new)."""
    lines = text.splitlines()
    findings = []
    for first, para, offs in paragraphs(lines):
        for sm in STEP_RE.finditer(para):
            num = int(sm.group("num"))
            num2 = int(sm.group("num2")) if sm.group("num2") else None
            den = int(sm.group("den")) if sm.group("den") else None
            if den == walk:
                continue
            ln = _lineno_at(offs, sm.start())
            ctx = para[max(0, sm.start() - 30): sm.end() + 22].strip()
            # 1. THE DENOMINATOR. "/68" is a pipeline total; it is wrong the moment the
            #    total moves, whatever the locator is paired with. Until 2.1.0 this was
            #    checked only when a script sat within 60 characters on the same line,
            #    so every chapter-header locator ("Step 51/68" under "S.15c Script
            #    09f"), every Pipeline-at-a-glance bullet and every range escaped.
            if den is not None and den != total and den >= MIN_PIPELINE_DENOMINATOR:
                findings.append((ln, f"denominator /{den} != total_registered /{total}",
                                 ctx, f"/{den}", f"/{total}"))
            # 2. THE NUMERATOR: which script(s) is this locator about?
            scripts = scripts_on_line(para)
            located = den is not None or re.match(r"[\s,)*]*Phase\s+\d", para[sm.end():sm.end() + 14])
            keys = None
            if num2 is not None:
                # a range: the script list of its own clause, else its heading's list
                follow = re.match(r"\s*\((Scripts?\s+[^)]*)\)", para[sm.end():])
                clause = re.split(r"(?<=\.)\s", para[:sm.start()])[-1]
                keys = expand_list(follow.group(1), by_key, suites) if follow else None
                if keys is None:
                    lists = list(SCRIPTS_LIST_RE.finditer(clause[-200:]))
                    # the list nearest the range: "(Script 48, step 61) ... (Scripts 50a--50e, steps 62--66)"
                    keys = expand_list(lists[-1].group(0), by_key, suites) if lists else None
                # "Script 03 performs steps 1--4 and 7": one script's OWN steps, not
                # pipeline positions -- checked only when it carries /total or Phase
                if keys is not None and len(keys) == 1 and not located:
                    keys = None
                if keys is None and located and not SCRIPTS_LIST_RE.search(clause):
                    keys = expand_list(heading_subject(lines, first), by_key, suites)
            else:
                key = None
                bullet = BULLET_SUBJECT_RE.match(para)
                if located and bullet:
                    key = norm_key(bullet.group("key"))
                if key is None and scripts:
                    key = pair_script(scripts, sm, para)
                    if key is None and located and not (
                            para[sm.end():sm.end() + 1] in ("'", "\u2019")
                            or _XREF_BEFORE.search(re.sub(r"(?i)\bsteps?\s*$", "",
                                                          para[max(0, sm.start() - 14):sm.start()]))):
                        before = [k for pp, k in scripts if pp < sm.start()]
                        key = before[-1] if before else None
                if key is None and located and not [pp for pp, _ in scripts if pp < sm.start()]:
                    hs = heading_subject(lines, first)
                    hk = {norm_key(mo.group("fkey") or mo.group("skey"))
                          for mo in SCRIPT_RE.finditer(hs)}
                    if len(hk) == 1:
                        key = hk.pop()
                if key is not None:
                    keys = [key] if key in by_key else suites.get(key)
            if not keys:
                continue
            idxs = sorted(by_key[k][0] for k in keys)
            phases = {by_key[k][1] for k in keys}
            lo, hi = idxs[0], idxs[-1]
            label = ("Script " + keys[0]) if len(keys) == 1 else \
                    f"Scripts {', '.join(sorted(keys, key=lambda k: by_key[k][0]))}"
            if num2 is None and lo == hi and num != lo:
                old = sm.group(0)
                new = re.sub(r"(?i)(steps?\s+(?:number\s*\(\s*)?)\d+", rf"\g<1>{lo}", old, count=1)
                findings.append((ln, f"{label}: step {num} but manifest index is {lo}",
                                 ctx, old, new))
            elif num2 is None and lo != hi:
                findings.append((ln, f"{label}: a suite at steps {lo}-{hi}, written as step {num}",
                                 ctx, sm.group(0), f"steps {lo}\u2013{hi}"))
            elif num2 is not None and (num, num2) != (lo, hi):
                findings.append((ln, f"{label}: steps {num}-{num2} but manifest indices "
                                 f"run {lo}-{hi}", ctx, f"{num}--{num2}", f"{lo}--{hi}"))
            pm = re.match(r"[\s,)*]*Phase\s+(\d+)", para[sm.end():sm.end() + 16])
            if pm and len(phases) == 1 and int(pm.group(1)) != next(iter(phases)):
                ph = next(iter(phases))
                findings.append((ln, f"{label}: Phase {pm.group(1)} but manifest phase is {ph}",
                                 ctx, f"Phase {pm.group(1)}", f"Phase {ph}"))
    # 3. A LIST of locators: "Steps 46 (Script 34), 47 (Script 38) and 50 (Script 41)".
    #    The first element is checked above; the bare numbers after it are not, by
    #    STEP_RE, so each "N (Script X)" / "N--M (Scripts a, b, c)" is checked here.
    for first, para, offs in paragraphs(lines):
        for lm in STEPS_LIST_RE.finditer(para):
            items = list(LIST_ITEM_RE.finditer(lm.group(0)))
            for it in items[1:]:
                n1 = int(it.group("n1")); n2 = int(it.group("n2")) if it.group("n2") else n1
                keys = expand_list(it.group("list"), by_key, suites)
                if not keys:
                    continue
                idxs = sorted(by_key[k][0] for k in keys)
                if (n1, n2) != (idxs[0], idxs[-1]):
                    pos = lm.start() + it.start()
                    want = f"{idxs[0]}" if idxs[0] == idxs[-1] else f"{idxs[0]}--{idxs[-1]}"
                    findings.append((_lineno_at(offs, pos),
                                     f"list item {it.group(0).strip()!r}: manifest says {want}",
                                     para[max(0, pos - 30):pos + 40].strip(),
                                     it.group(0).strip().split(" (")[0], want))
    return findings


def check() -> int:
    total, by_key, suites = load_manifest()
    findings = []
    seen = set()
    for g in DOC_GLOBS:
        for p in sorted(REPO.glob(g)):
            if not p.is_file() or p in seen:
                continue
            seen.add(p)
            rel = str(p.relative_to(REPO))
            if p.name in HISTORY_DOCS:
                continue
            for f in check_text(p.read_text(encoding="utf-8", errors="replace"),
                                total, by_key, suites):
                findings.append((rel,) + f)
    if findings:
        print(f"\n  step_number_lint: {len(findings)} step locator fault(s) against the "
              f"manifest (total_registered = {total}):\n")
        cur = None
        for rel, ln, reason, ctx, old, new in findings:
            if rel != cur:
                print(f"  {rel}"); cur = rel
            print(f"      line {ln}: {reason}")
            print(f"          …{ctx}…")
            print(f"          fix: {old!r} -> {new!r}")
        print("\n  Corpus files are pandoc mirrors; apply fixes to the ODT source "
              "via tools/odt_edit.py and rebuild the mirror.")
        return 1
    print(f"  step_number_lint: OK — every step locator agrees with the manifest "
          f"(total_registered = {total}).")
    return 0


# (text, expected number of findings) — run against _ST_KEYS / _ST_TOTAL
SELFTEST = [
    ("Script 27 (greyscale, step 49/50, Phase 17).", 2),      # num + den wrong; Phase 17 ok
    ("Script 27 renders figures, step 52/52, Phase 17.", 0),  # all correct
    ("the 27_greyscale_figures.py utility is step 44 of the pipeline", 1),  # num wrong
    ("Step 1 / 27. Phase 1.", 0),                              # chapter walk, no script
    ("Script 09g runs at the end of Phase 17 (step 51)", 0),   # correct
    ("Script 09g runs at the end of Phase 16 (step 48)", 1),   # num wrong (phase not in same clause)
    ("Script 36 (36_absolute_climate_trend.py) — Step 39/52, Phase 15", 0),  # correct
    ("discrete companion to Step 37's surface (Script 35)", 0),  # possessive cross-ref
    ("Unlike Step 36's differential anomaly, Script 35", 0),   # possessive cross-ref
    ("Script 26b writes per-well CSV (see Step 29 below)", 0),  # 'see Step' cross-ref
    ("standalone companion to Step 43 (Script 31b)", 0),       # 'to Step' cross-ref
    ("Step 48 — 09g_mechanism_diagrams.py runs late", 1),      # script labelled by step: 48!=51
    ("(Script 26c, step 32). Phase 14 runs the cluster work", 0),  # phase is a new sentence
    # 2.1.0 — the shapes that let "/68" through
    ("**Step 49/50, Phase 17. Display/utility tier.**", 1),   # stale denominator, no script
    ("## S.15d Script 09g --- Mechanism diagrams\n\n**Step 49/52, Phase 17.**", 1),  # heading subject
    ("## S.15d Script 09g --- Mechanism diagrams\n\n**Step 51/52, Phase 17.**", 0),  # heading subject ok
    ("-   **Script 27** (*27_greyscale_figures.py*) --- Post-pipeline greyscale figure-rendering "
     "utility, a long description of what it does. Step 52/52, Phase 17.", 0),        # bullet subject ok
    ("-   **Script 27** (*27_greyscale_figures.py*) --- Post-pipeline greyscale figure-rendering "
     "utility, a long description of what it does. Step 50/50, Phase 17.", 2),        # bullet: num + den
    ("S.16 covers Scripts 22, 23, and 24 (residual diagnostics, steps 27--29/52, Phase 12)", 0),
    ("S.16 covers Scripts 22, 23, and 24 (residual diagnostics, steps 26--28/50, Phase 12)", 2),
    ("## S.23f Script 50 suite (a--e) --- record length\n\n**Steps 53--57/52, Phase 19.**", 0),
    ("## S.23f Script 50 suite (a--e) --- record length\n\n**Steps 52--56/50, Phase 19.**", 2),
    ("with the opt-in record-length experiment (Script 50, step 52).", 1),  # a suite as one step
    ("the coast-to-inland transect (Script\n38, step 47, §4.10.4)", 1),     # wrapped across lines
    ("the coast-to-inland transect (Script\n38, step 48, §4.10.4)", 0),
    ("Table row  §S.15c / *09f_management_effects.py*                    Phase 17 in "
     "*run_analysis.py* (step 48/52); display/utility", 1),    # far-preceding script on the row
    ("Script 27 (greyscale, Phase 17). Steps 10 and 11 each invoke suites", 0),  # new sentence
    ("## S.15c Script 09f --- reach\n\nStep 48/52, Phase 17. A companion to S.15 (Script 22).", 1),
    ("S.20 covers Scripts 22, 23 and 24 (residual work; steps 26--28/52, Phase 12).", 1),
    ("Script 22 performs steps 1--4 and 7 and writes them", 0),               # a script's own steps
    ("Script 27's filename prefix (*27\\_*) and orchestrator step number (50/50) do not match", 2),
    ("Phase 19 (Script 38, step 48) with the record-length experiment (Scripts 50a--50e, steps 53--57).", 0),
    ("Steps 51 (Script 9g), 52 (Script 27) run late; Steps 26--28 (Scripts 22, 23, 24) do not", 1),
    ("Steps 51 (Script 9g), 50 (Script 27) and 48 (Script 38) run", 1),       # list item 2 wrong
]
_ST_KEYS = {"27": (52, 17), "9g": (51, 17), "36": (39, 15), "35": (38, 15),
            "26b": (31, 13), "31b": (44, 16), "26c": (32, 13), "9f": (49, 17),
            "22": (27, 12), "23": (28, 12), "24": (29, 12), "38": (48, 16),
            "50a": (53, 19), "50b": (54, 19), "50c": (55, 19), "50d": (56, 19), "50e": (57, 19)}
_ST_TOTAL = 52


def selftest() -> int:
    failed = 0
    suites = {"50": ["50a", "50b", "50c", "50d", "50e"]}
    for text, want in SELFTEST:
        got = len(check_text(text, _ST_TOTAL, _ST_KEYS, suites))
        ok = got == want
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'}  want {want} got {got}: {text[:90]!r}")
    if failed:
        print(f"\n  step_number_lint --selftest: {failed} case(s) wrong")
        return 1
    print(f"\n  step_number_lint --selftest: {len(SELFTEST)} case(s), all correct")
    return 0


def main() -> int:
    if "--selftest" in sys.argv[1:]:
        return selftest()
    return check()


if __name__ == "__main__":
    sys.exit(main())
