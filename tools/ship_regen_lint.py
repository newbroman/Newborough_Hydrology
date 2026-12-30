#!/usr/bin/env python3
"""
ship_regen_lint.py
==================
Does the ship rebuild every derived artefact that check_all gates?

Why this exists.

  On 2026-09-30 three ships in a row failed on red gates that were not
  defects: a mirror stamped after it was cut, a register nobody regenerated,
  a published PDF the ship rebuilt one step AFTER the gate that fails on it.
  Each gate was right; each was checking something the ship could have rebuilt
  itself. D-213 makes that the ship's contract: `working/nrg_git.sh`
  `ship_regenerate()` rebuilds every derived artefact in dependency order
  before `check_all`, so a red gate afterwards is a person's defect.

  A contract nobody measures is a wish (D-080's lesson). This lint reads both
  sides - the `--check` / `--gate` gates in tools/check_all.sh and the calls in
  ship_regenerate() (and the shell functions it names) - and fails when a gate
  on derived state has no regenerate call, or a regenerate call has no gate.

What counts.

  A gate is a `python3 tools/<x>.py ... --check` or `--gate` line in
  check_all.sh, plus export_lag (the published-PDF gate, which has no --check
  flag). Gates that check something a person writes, the environment, or the
  pipeline's own consistency are declared in EXEMPT with the reason, and the
  lint refuses an exemption that names a tool check_all no longer runs.

  Regeneration is a `tools/<x>.py` or `tools/<x>.sh` call inside
  ship_regenerate() or inside a bash function it calls (refresh_mirror,
  build_docs_pdfs, sync_index_counts, build_master_pdf ...), resolved one level.

Usage:
    python3 tools/ship_regen_lint.py            # report; exit 1 on a mismatch
    python3 tools/ship_regen_lint.py --quiet    # verdict line only
    python3 tools/ship_regen_lint.py --selftest

  The private store (working/) is absent from a public clone; the lint then
  reports SKIPPED and exits 0 - it cannot judge a ship it cannot see (the T-27 /
  T-30 lesson: a check that errors in a public clone gates nothing).
"""
from __future__ import annotations

__version__ = "1.0.16"  # 2026-12-30 (changelog 2026-12-30a): make_lake_outlet exempt. Was "1.0.15"  # Hollingham (2026) — 2026-12-26 (D-386, changelog 2026-12-26i). derive_doc exempt: its --check judges a derived ODT (PaperM_JoH) against its source and recipe, and the fix for red is a NEW ODT VERSION built by derive_doc --build, which goes to Drive under the doc lock - a person's act, as table_gen's --force write is. Was "1.0.14"  # Hollingham (2026) — 2026-12-08 (T-82): build_value_register and build_number_ledger exempt (retired, as build_table_ledger). Was "1.0.13"  # Hollingham (2026) — 2026-12-08 (T-16 Step 0; Martin 2026-12-08). doc_paths exempt: its --check
#   lints the code tree for a live report_edits spelling; there is no artefact for a ship to rebuild.
# 1.0.12  # Hollingham (2026) — 2026-11-24 (D-341 draft). year_field_lint exempt: a frozen inventory.
# 1.0.11  # Hollingham (2026) — 2026-11-24 (T-187). decision_register exempt: a record compared
#   against origin, nothing to rebuild.
# "1.0.10"  # Hollingham (2026) — 2026-11-05 (D-301 phase 3, T-137). rule_audit exempt:
#   its findings are READ from the tree's own history and this script's gate summary, so a ship has no
#   artefact to rebuild, and the watermark it keeps moves with the HQ pass rather than with a ship.
# 1.0.9  # Hollingham (2026) — 2026-11-21. EXEMPT gains chat_links, whose gate landed with
#   check_all 1.42.0: it reads the register column chats write for themselves, which no ship can rebuild.
# 1.0.8  # Hollingham (2026) — 2026-11-05. EXEMPT gains the four NRG HQ modules
#   (D-301): two registers chats write themselves, and two renderers whose publishing is a session's act.
# 1.0.7  # Hollingham (2026) - 2026-11-04 (D-300). board_artifact exempt: it renders into gitignored
#   scratch/ and publishing is a session's act, so no ship can regenerate it; the gate says a republish is owed.
# 1.0.6  # Hollingham (2026) - 2026-10-10. work_board exempt: an advisory read of the tree.
# 1.0.5  # Hollingham (2026) - 2026-10-08. build_chat_corpus no longer exempt: the
#   public chatbot (chat/, published to gh-pages) is rebuilt by ship_regenerate (nrg_git.sh 1.28.0).
# 1.0.4  # Hollingham (2026) - 2026-10-08. build_chat_corpus exempt: its fix is
#   republishing the chatbot artifact, which a ship cannot do (spec 2026-10-08 chatbot).
# 1.0.3  # Hollingham (2026) - 2026-10-02. s10_schematic exempt: its fix is an image swap in an
#   ODT (odt_edit.replace_image), which a ship must not do.
# 1.0.2  # Hollingham (2026) - 2026-10-02. starmath_log is no longer exempt: the ship regenerates it (nrg_git.sh 1.25.0).
# 1.0.1  # Hollingham (2026) - 2026-09-30. D-213. 1.0.1: build_table_ledger exempt (retired ledger).

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
CHECK_ALL = REPO / "tools" / "check_all.sh"
NRG_GIT = REPO / "working" / "nrg_git.sh"

# gate tool -> why the ship does not regenerate what it checks
EXEMPT = {
    "make_lake_outlet":      "a line cut once from data/geo/streams.kml, an input: it moves only if that survey does, and then a person redraws and reads it",
    "env_audit":             "checks the machine, not an artefact",
    "freeze_requirements":   "the recorded environment; refreshed deliberately, never by a ship",
    "pipeline_lint":         "the pipeline's own consistency (defaults, deps, run id, literals)",
    "table_gen":             "document tables are regenerated by a person with --force, then read",
    "output_lag":            "a script newer than its outputs needs a pipeline RUN, not a rebuild",
    "input_provenance_lint": "outputs against committed inputs: a pipeline run, not a rebuild",
    "s10_schematic":         "a redraw is not the fix: the image inside the Supplementary Material must be swapped (odt_edit.replace_image), a document edit",
    "work_board":            "advisory board of claims and uncommitted work (2026-10-10f); it reads the tree and writes nothing",
    "board_artifact":        "the board page Martin reads (D-300 R6a): it renders into gitignored scratch/board/, and PUBLISHING is a session's act that no ship can perform - the gate is advisory and says a republish is owed",
    "chat_register":         "a REGISTER chats write themselves (D-301), not a generated artefact: a ship has nothing to rebuild, and rebuilding it would mean inventing rows",
    "job_queue":             "a REGISTER of queued work (D-301): rows are added by chats and fired by a release or the HQ pass, so a ship has nothing to regenerate",
    "chat_links":            "it checks a REGISTER column chats fill in for themselves (their conversation URL, 2026-11-21): a ship cannot regenerate it, because the only source is each chat's own Claude-Session trailer, and tools/chat_links.py --write is run when a chat that never recorded one has committed",
    "task_register":         "a REGISTER of tasks, minted from ORIGIN and published by the row that takes the id (2026-11-08): --check compares this clone against origin, so there is no artefact to rebuild and a ship inventing rows would defeat the point",
    "decision_register":     "the private DECISION_LOG's ids against origin's (T-187, 2026-11-24): like task_register it compares two records written by people, so there is nothing to rebuild and a ship must not mint decisions",
    "hq_snapshot":           "the HQ panels' payload (D-301; the coordinator page's store since J-45): it renders into gitignored scratch/hq/ and the db is written by a SESSION, which no ship can do - the gate only says whether the pieces are there",
    "hq_page":               "HQ's pointer page and the coordinator page's publish state (D-301, J-45): gitignored scratch/hq/index.html, and PUBLISHING is a session's act - the gate is advisory and says a republish is owed",
    "build_table_ledger":    "TABLE_LEDGER.md is retired (2026-09-19); the builder refuses to regenerate it and --check passes on the banner",
    "build_value_register":  "retired by T-82 (2026-12-08): its rows are PROVENANCE_LEDGER's, rebuilt by build_provenance_ledger; the builder refuses a plain run and --check asserts the retirement",
    "build_number_ledger":   "retired by T-82 (2026-12-08): its collision gate is build_value_ledger's, rebuilt by the ship; the builder refuses a plain run and --check asserts the retirement",
    "doc_paths":             "a lint of the CODE (T-16 Step 0, 2026-12-08): it fails on a live spelling of the report sources path outside tools/doc_paths.py; a ship has no artefact to rebuild - the fix is an import, made by a person",
    "year_field_lint":       "a FROZEN INVENTORY of bare self-citation years (D-341 draft): lowered by hand with --freeze when a held document is bound, never regenerated by a ship, because a ship that refroze it would legitimise every new typed year",
    "derive_doc":            "a derived ODT (D-386, tools/derived/) is rebuilt by derive_doc --build into a NEW ODT VERSION, which goes to Drive under the doc lock (a person's act, as table_gen's --force write is); a stale build is only a note, and red means a re-approval (a replaced paragraph changed in the source) or a hand edit - neither has a mechanical remedy",
    "rule_audit":            "the conduct checks (D-301 phase 3, D-302): findings READ from the commits, the registers, the lock's history and this script's own gate summary. There is no artefact to rebuild - the evidence is the tree's history - and the watermark it keeps moves with the HQ pass, never with a ship. --check reports and never fails",
}
# gates written without --check
EXTRA_GATES = {"export_lag": "the published PDFs (build_pdfs.sh inside build_docs_pdfs)"}
# what a regenerate call must be named, when the tool's writer is not tools/<gate>.py
REGEN_ALIAS = {
    "export_lag":       {"build_pdfs", "build_docs_pdfs"},
    "refresh_mirrors":  {"refresh_mirrors", "refresh_mirror"},
    "session_handover": {"session_handover"},
}


def gates(text: str) -> dict[str, str]:
    """tool name -> the check_all line that gates it."""
    out: dict[str, str] = {}
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#"):
            continue
        m = re.search(r"tools/([a-z_0-9]+)\.(?:py|sh)\b([^|&]*)", s)
        if not m:
            continue
        tool, args = m.group(1), m.group(2)
        if re.search(r"--(check|gate)\b", args) and "--selftest" not in args:
            out.setdefault(tool, s)
        if tool in EXTRA_GATES:
            out.setdefault(tool, s)
    return out


def _function_body(text: str, name: str) -> str:
    m = re.search(rf"^{re.escape(name)}\(\)\s*\{{\n(.*?)^\}}", text, re.S | re.M)
    return m.group(1) if m else ""


def regenerates(text: str) -> set[str]:
    """Tool names (tools/<x>.py|.sh) and bash function names reachable from ship_regenerate()."""
    body = _function_body(text, "ship_regenerate")
    if not body:
        return set()
    seen: set[str] = set()
    funcs = set(re.findall(r"^\s*([a-z_]+)\s*(?:\|\||$|>|;)", body, re.M))
    funcs |= set(re.findall(r"^\s*([a-z_]+)\s*$", body, re.M))
    for f in sorted(funcs):
        fb = _function_body(text, f)
        if fb:
            seen.add(f)
            body += "\n" + fb
            # one more level (build_docs_pdfs -> build_master_pdf)
            for g in set(re.findall(r"^\s*([a-z_]+)\s*(?:\|\||$|;)", fb, re.M)):
                gb = _function_body(text, g)
                if gb:
                    seen.add(g)
                    body += "\n" + gb
    for line in body.splitlines():
        s = line.strip()
        if s.startswith("#"):
            continue
        for m in re.finditer(r"tools/([a-z_0-9]+)\.(?:py|sh)\b", s):
            seen.add(m.group(1))
        m = re.search(r"for\s+t\s+in\s+(.+?);\s*do", s)
        if m:
            seen |= set(m.group(1).replace("\\", " ").split())
    # a for-loop over names split across lines
    m = re.search(r"for\s+t\s+in\s+(.*?)\s*;\s*do", body, re.S)
    if m:
        seen |= set(m.group(1).replace("\\", " ").split())
    return seen


def evaluate(check_text: str, git_text: str, exempt: dict[str, str] | None = None) -> tuple[list[str], list[str]]:
    exempt = EXEMPT if exempt is None else exempt
    g = gates(check_text)
    r = regenerates(git_text)
    faults, notes = [], []
    for tool in sorted(g):
        if tool in exempt:
            notes.append(f"  exempt  {tool:24s} {exempt[tool]}")
            continue
        names = REGEN_ALIAS.get(tool, {tool})
        if names & r:
            notes.append(f"  ok      {tool:24s} regenerated by the ship")
        else:
            faults.append(f"gate without a regenerate: {tool} ({g[tool][:70]}) - add it to ship_regenerate() or to EXEMPT with the reason")
    for tool in sorted(exempt):
        if tool not in g:
            faults.append(f"EXEMPT names {tool}, which check_all.sh no longer gates - remove the row")
    if not _function_body(git_text, "ship_regenerate"):
        faults.append("working/nrg_git.sh has no ship_regenerate() function")
    return faults, notes


def selftest() -> int:
    ca = "python3 tools/build_x_ledger.py --check || rc=1\npython3 tools/env_audit.py --gate || rc=1\n"
    ng = "ship_regenerate(){\n  python3 tools/build_x_ledger.py\n}\n"
    ex = {"env_audit": "test"}
    f, _ = evaluate(ca, ng, ex)
    assert not f, f
    f, _ = evaluate(ca + "python3 tools/build_y_ledger.py --check || rc=1\n", ng, ex)
    assert any("build_y_ledger" in x for x in f), f
    f, _ = evaluate(ca, "do_ship(){\n:\n}\n", ex)
    assert any("no ship_regenerate" in x for x in f), f
    print("ship_regen_lint --selftest: OK")
    return 0


def main(argv: list[str]) -> int:
    if "--selftest" in argv:
        return selftest()
    quiet = "--quiet" in argv
    if not NRG_GIT.is_file():
        print("ship_regen_lint: SKIPPED - working/nrg_git.sh is not in this checkout (public clone)")
        return 0
    faults, notes = evaluate(CHECK_ALL.read_text(encoding="utf-8"), NRG_GIT.read_text(encoding="utf-8"))
    if not quiet:
        for n in notes:
            print(n)
    for f in faults:
        print(f"  FAULT   {f}")
    n_ok = sum(1 for n in notes if n.strip().startswith("ok"))
    n_ex = sum(1 for n in notes if n.strip().startswith("exempt"))
    print(f"ship_regen_lint: {'FAIL' if faults else 'OK'} - {n_ok} gated artefact(s) regenerated by the ship, {n_ex} exempt, {len(faults)} fault(s)")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
