#!/usr/bin/env python3
"""docref_lint — every markdown document a source file cites must exist.

WHY THIS EXISTS

  Writing INTERCEPTION_TREATMENT.md on 2026-08-25 turned up three references to
  documents that had never been written:

      DECISION_LOG.md D-022     -> INTERCEPTION_TREATMENT.md
      DECISION_LOG.md D-020     -> PARTITION_HISTORY.md
      17_wtf_specific_yield.py  -> wtf_interception_methodology.md
      20_spatial_figures.py     -> DEFECT_NOTE_script20_residual_field_2026-08-06 [repointed 2026-09-04]

  Each read as a promise that the reasoning was recorded somewhere. None of them
  was. A reader following the pointer finds nothing; a reader who does not
  follow it assumes the derivation exists and moves on. Both are worse than an
  honest silence.

  This is the same failure the project has now found in five registers, in its
  purest form: a reference nothing matches is invisible to the thing that would
  report it. So this gate matches them.

WHAT IT DOES

  Sweeps the source and prose for anything shaped like a markdown filename and
  checks that it resolves — either at the path given, or by basename anywhere in
  the repository. A reference that resolves nowhere is a FAULT and fails the
  gate.

WHAT IT DELIBERATELY DOES NOT DO

  It does not check anchors, section numbers, or whether the document says what
  the citation claims. It answers one question - does the file exist - because
  that is the question that can be answered mechanically and without judgement.
"""
import re, sys, pathlib, argparse

REPO = pathlib.Path(__file__).resolve().parents[1]
# 2026-12-08 (T-16 Step 0): the one report_edits spelling here is marked `doc_paths: literal` - it is prose
#   quoted in recovered documents, so it must keep its old spelling after a move (tools/doc_paths.py --check).

# Live source and live prose only. changelogs/ is deliberately absent: a
# changelog is a dated record of what was true then, and a path that existed in
# June and does not exist now is history, not a fault. Rewriting dated records
# to make a linter happy is the one thing this project does not do.
# This list has now lost references TWICE to a directory move, on the same day,
# in the tool whose whole job is to notice a reference going missing.
#   notes/**    added when the root tidy moved 26 documents there: 347 -> 287.
#   working/*   added when tier 2 moved DECISION_LOG.md, WORK_REGISTER.md and
#               README_WORKING.md off the root: 357 -> 290.
# Only working/*.md, deliberately — NOT working/**. The 231 files under
# working/changelogs/ and working/updates/ have never been scanned; they are
# dated working records, they cite documents that were superseded or lost on
# purpose, and sweeping them would bury the live corpus in historical dangles.
# ANY move of a scanned document must be followed by re-running this tool and
# comparing the count. A move is exactly when the net silently narrows.
SCAN_GLOBS = ["src/**/*.py", "tools/*.py", "*.md", "docs/**/*.md",
              "notes/**/*.md", "working/*.md", "data/*.md"]

# Directories that hold snapshots, recoveries and scratch. A dangling reference
# inside a backup is a fact about the past, not a fault in the project.
SKIP_PARTS = {".git", ".git-working", "backups", "_recovered_2026-08-25",
              "_audit_tmp", "_to_delete", "_frozen", "_superseded",
              "node_modules", "__pycache__",
              # third-party code vendored under src/. Its citations are other
              # projects' documentation and none of this project's business.
              "venv", "site-packages"}

# Not references. Each needs a reason, and the reason has to be that the string
# is not a pointer to a document - never that the document is missing.
EXEMPT = {
    # glob patterns in tool configuration, not filenames
    "*.md", "**/*.md", "*.py", "text/*.md",
    # --selftest fixtures of the 2026-09-21 gates: written to a TemporaryDirectory
    # and deleted with it; they are not documents and never existed on disk
    # (xref_lint, retired_phrase_lint, csv_mention_lint, docglob_lint,
    # record_basis_claims_lint)
    "report99.md", "fixture.md", "doc.md", "t.md", "Paper.md", "docs/paper/text/Paper.md",
    "docs/x/text/Doc.md",   # doc_tier_lint 1.1.0 --selftest (R07 witness, 2026-11-24): a mirror in a throwaway repo
    # build_chat_corpus.py --selftest probes (D-245, 2026-10-08): paths the corpus allowlist
    # must deny or allow, tested as STRINGS against its rules, never opened
    "docs/report/text/Paper1_extract.md", "literature/open/van_willegen_2025.md",
    # the *_results.md memo pattern (scripts build a <script>_results.md memo);
    # written as prose in apply_main_guards.py and DECISION_LOG.md, not a filename
    "_results.md",
    # the review's *_verified.md pattern (D-349's Traces line, 2026-11-27: "the four *_verified.md
    # reports" under working/updates/review_2026-11-27/); prose naming a set of files, not a filename
    "_verified.md",
    # BOOTSTRAP.md was renamed MACHINE_SETUP.md on 2026-09-10, because it collided
    # with working/HANDOVER_BOOTSTRAP.md - the SESSION bootstrap every session is
    # told to read first - and a reader could open the wrong one. The live
    # references were repointed; the five in DECISION_LOG.md and the one they
    # generate in DECISIONS_PUBLIC.md are DATED RECORDS and are not rewritten
    # (the same rule that keeps changelogs out of repoint_refs). They name what
    # the file was called when the entry was written, which is correct.
    "BOOTSTRAP.md",
    # T-154 (2026-11-24, Martin 2026-11-06: "option 1, and explicitly not option 2" - name each path with its
    # reason; do NOT teach the lint that any untracked path is out of scope, which would silence a forgotten commit).
    # Gitignored BY DECISION 2026-08-24 (.gitignore block "Working records: private by decision"): on disk and
    # maintained on Martin's machine, deliberately in neither repository, so absent from every clone.
    "PAPER2_EDITS.md", "docs/papers/paper_2/PAPER2_EDITS.md",
    "living/HANDOVER_pipeline_forecaster_regen_2026-07-04.md",
    # session working files under scratch/ (gitignored, ephemeral), cited from DATED records - the decision log and
    # dated notes/findings - which are not rewritten (CLAUDE.md section 3)
    "scratch/proof/gate_coverage_audit.md", "scratch/proof/unsourced_trace_24l.md",
    "scratch/resolve_martin_2026-09-29.md",
    # 2026-11-26 (same rule, T-154's option 1; Martin "do the check_all fix"): cited from working/DECISION_LOG.md, a
    # dated record; a review written to the L14's gitignored scratch/ on 2026-11-24, in no repository
    "scratch/fable_review_2026-11-24.md",
    # signposts to machine-local directories: _audit_tmp/ is the L14's audit scratch (gitignored), and venv/.bridge
    # exists only where tools/bridge_py.sh has built it (the bridge VM), never in a cloud session
    "_audit_tmp", "venv/.bridge",
    # a filename built at runtime from a template
    "{name}.md", "{stem}.md",
    # tools/build_diary.py names its own --public output, which exists only once
    # that flag is used. A path a tool CREATES is not a dangling reference.
    "notes/PROJECT_HISTORY.md",
    # Script 14b is on demand only since run_analysis 2.29.0 (D-296): its memo is
    # written by --step 14b and git-ignored. A path a tool CREATES is not dangling.
    "14b_year_of_crossing_results.md",
    # 2026-11-30: tools/field_meaning_audit.py WRITES its summary as SUMMARY.md into its scratch output directory
    # (scratch/field_meaning/, gitignored). Resolved only on a tree that has run the audit; a clean clone reported it
    # dangling. A path a tool creates, not a cited document.
    "SUMMARY.md",
    # scratch names constructed inside a tool at run time, never on disk
    "out.md", "probe.md", "a.md", "b.md",
    # placeholders with a stand-in for a number, written as prose in the
    # recovered documents: "methods_supplement_master_v1_8_N" means any of the
    # v1_8_* series, "report_edits/text/reportN.md" means report8, 9, 10...
    "methods_supplement_master_v1_8_N.md",
    "report_edits/text/reportN.md",  # doc_paths: literal - a phrase quoted in recovered documents, not a path (T-16)
    # T-16 Step 2 (2026-12-08): the same placeholder at the sources' new home, as notes/reference/REPORT_STRUCTURE.md
    # now writes it ("the text mirror at docs/report/source/text/reportN.md").
    "docs/report/source/text/reportN.md",
    # a generic pointer, not a document with that name; the project keeps
    # dated deltas in changelogs/ (T-10 ruling, 2026-09-04)
    "CHANGELOG.md",
    # ── 2026-11-06, T-154 (Martin's ruling: exempt with reasons, and explicitly NOT
    # "treat any untracked path as out of scope"). check_all section 37 was red in
    # every fresh clone. All five name working documents kept BESIDE the project and
    # never in it - the class section 6 of CLAUDE.md describes - cited from records
    # that must not be rewritten: six of the eight citations are in DECISION_LOG.md
    # and two in dated notes/findings/ documents, so repointing would falsify a dated
    # record (CLAUDE.md section 3).
    #
    # Session working files written under the gitignored scratch/ (.gitignore:73) by
    # the audit each one reports, and cited BY that audit's own dated record. They
    # were never committed artefacts and were never meant to be: the finding is the
    # committed thing, the scratch file was its workings.
    "scratch/proof/gate_coverage_audit.md", "scratch/proof/unsourced_trace_24l.md",
    "scratch/resolve_martin_2026-09-29.md",
    #
    # Both of the next two are gitignored by decision 2026-08-24 (.gitignore lines
    # 152-153, in the block headed "Working records: private by decision", whose own
    # comment ends "These stay on disk and out of git") - on disk and maintained,
    # deliberately untracked in BOTH halves, since the private repo's exclude is /*
    # plus two re-includes; cited from a dated record that was true when written.
    #
    # Checked with `git check-ignore -v <path>`, which is the question to ask first:
    # absence from history is not absence from the project. A 2026-11-06 pass instead
    # deepened the clone to 1023 commits, found neither path in any commit, and read
    # that as "written beside the project and never in it" (CLAUDE.md section 6). The
    # facts were right and the cause was wrong - they appear in no commit because a
    # decision put them in .gitignore. Same shape as section 5's rule about
    # citation_index: find the occurrence and read its header before believing the
    # report. The 2026-08-23 log entry calling PAPER2_EDITS.md "kept and maintained"
    # PREDATES that ignore decision by one day, says nothing about the repository,
    # and is true as written - so it gets no Note (Martin 2026-11-06).
    "PAPER2_EDITS.md", "docs/papers/paper_2/PAPER2_EDITS.md",
    "living/HANDOVER_pipeline_forecaster_regen_2026-07-04.md",
}

# A reference inside a URL is a link to someone else's repository, not a
# pointer into this one. Matched on the whole line rather than the token,
# because the token itself looks like a path.
_URLISH = re.compile(r"https?://|www\.|github\.com|\.org/|\.io/")

# ── the frozen debt ─────────────────────────────────────────────────────────
# Documents the live source cites that do not exist in the repository, as
# inventoried on 2026-08-25 when this gate was written. They are almost all
# working notes, specs and audits from the build - the kind of thing that lived
# beside the project rather than in it. Whether each was lost, never committed,
# or still sits in a folder on the author's machine is not yet established.
#
# 2026-08-25, later the same day: the question is answered for some of them.
# Four were found and two recovered into this repository - wtf_interception_
# methodology and site_geography, both with a superseded-values banner because
# they predate the k=5 repartition. Local backups held none of the rest, and
# git has never carried any of them: they were written beside the project, not
# in it.
# They are in the author's Google Drive project store, under `methods/` and its
# parent - INTERCEPTION_TREATMENT.md and PARTITION_HISTORY.md were recovered
# from there and are now in this repository. Entries below carry the Drive id
# where one is known, so recovery is a fetch rather than a search.
#
# They are frozen here rather than deleted or repointed for one reason: a
# citation is evidence that the reasoning existed, and a silent deletion
# destroys that evidence. The gate's job is to stop the list GROWING.
#
# Remove an entry when the document is found, written, or the citation is
# repointed. Do not add one without deciding, explicitly, that the document is
# not going to be recovered.
#
# 2026-08-26, T-10 closing pass. Two more recovered and now in this repository:
# DDP_EVALUATION.md, from a zip member in ~/Downloads (the only archive hit in
# 108 archives), and DIAGNOSTIC_script21_vs_script10_summer_minima.md, from
# ~/Downloads/cleanup - the question whose answer,
# FINDINGS_script21_summer_minima.md, was recovered earlier the same day. Both
# carry status banners: the DDP recommendation still stands and every number in
# it has moved, and all five script-21 divergences were fixed by v1.1.0 the day
# the brief was written. Restoring the DDP note added BETA2_DECOMPOSITION.md to
# this list, below. The old c3_detrend results file is gone from both dicts: it
# was a committed output under a different name, and on 2026-08-26 its one
# citation in Script 29 was repointed at outputs/28_c3_detrend/, so there is
# nothing left to freeze.
#
# Ten of the original thirteen remain. They were searched for on 2026-08-26
# across every mounted root (home, Downloads, Documents, Desktop, Files_sync,
# projects, audit, NRG-rewrite and the whole of Google Drive including the
# earlier NRG tree under Reports/Gemini Paper/scripts/NRG), inside 108 archives,
# and in the git history of the audit clone and NRG-rewrite. Not one of the ten
# leaves a trace anywhere. They were working notes that lived beside the project
# and were never in it. The full account is in
# Updates_required/T10_RECOVERY_2026-08-26.md.

# Documents that are missing BY RULING, not by loss. Searching the disk for
# these is wasted effort and finding one is not good news: an old copy of a
# retired document is exactly the fork the ruling removed. Frozen for gating
# like KNOWN_DANGLING, but excluded from --list-missing.
RETIRED = {
    'paper2.md':
        "deleted deliberately — WORK_REGISTER M33, closed 2026-08-23: a month "
        "stale, carried the superseded +0.120 m clearfell step and the withdrawn "
        "climate ranking. the PAPER2_EDITS, PAPER2_TABLES and PAPER2_FIGURES notes are the maintained surface.",
    'methods_supplement_master_v1_9_7.md':
        "retired by D-012 as a hand-maintained master — a second editable copy of "
        "a document is a fork, not a source. The ODT is canonical; "
        "docs/report/text/Newborough_Methods_Supplement.md is its mirror.",
    '_to_delete/ledgers_DECISION_LOG_premerge_2026-08-16.md':
        "the pre-merge original behind the D-id collision. An archival trace, not "
        "a live document; the merged root DECISION_LOG.md supersedes it.",
    'BETA2_DECOMPOSITION.md':
        "superseded, not lost - T-10 ruling 2026-09-04. The pre-rebuild beta-2 "
        "note, cited by DDP_EVALUATION.md sec 4 for the superseded C4 lambda=0.05. "
        "Its successor notes/findings/BETA2_DECOMPOSITION_UPDATED.md is in the "
        "repository and is the maintained surface; an old copy survives in the "
        "desktop trash but restoring it would reintroduce the fork the successor "
        "removed (cf. paper2.md).",
    # 2026-12-08, T-82 (spec signed off 2026-10-06; Martin 2026-12-08: "T82, that's the important one").
    'VALUE_REGISTER.md':
        "folded into PROVENANCE_LEDGER.md as the section 'Cited values and symbols, by output file' "
        "(T-82, 2026-12-08), row for row; tools/build_value_register.py --check asserts it stays retired. "
        "Citations before that date name the register as it then was.",
    'notes/ledgers/VALUE_REGISTER.md':
        "the same file by its path - retired by T-82 (2026-12-08); see VALUE_REGISTER.md above.",
    # 2026-12-08, T-82 (Martin's card answer D: "retire it completely; derive volatility; proof page reads
    # the field register").
    'NUMBER_LEDGER.md':
        "retired 2026-12-08 (T-82): a hand-written index whose notes held numbers no script verified. Its "
        "collision gate is build_value_ledger --check, volatility is derived there, and proof_copy's lookup "
        "reads tools/number_fields.csv. Citations before that date name the ledger as it then was.",
    'notes/ledgers/NUMBER_LEDGER.md':
        "the same file by its path - retired by T-82 (2026-12-08); see NUMBER_LEDGER.md above.",
    'ledgers/NUMBER_LEDGER.md':
        "the same file by a shorter path (DECISION_LOG.md, a dated record) - retired by T-82; see above.",
}

KNOWN_DANGLING = {
    # 2026-09-04, T-10 CLOSED. The frozen inventory is now empty: every document
    # the live source cited but the repository lacked has been resolved by one of
    # this gate's own sanctioned means -
    #   recovered  - NRG_methods_code_audit_2026-08-14.md (Claude project store),
    #                DIAGNOSTIC_REPORT_script_26_cluster_assignment.md (trash);
    #   rebuilt    - AUDIT_10series_PRE_FELL_START.md, HANDOVER_c3_detrend_check.md,
    #                SPEC_script35_per_well_amplification_metric.md,
    #                SPEC_script37_scale_factor_regression_2026-07-06.md
    #                (labelled 2026-09-04 reconstructions from the surviving code + MS);
    #   repointed  - the script-20 residual-field defect note and the 2026-08-08
    #                pipe_top_upstand changelog;
    #   built      - TABLE_LEDGER.md, DOC_LEDGER.md and FIGURE_LEDGER.md, now
    #                generated by tools/build_table_ledger.py, build_doc_ledger.py
    #                and build_figure_ledger.py;
    #   retired    - BETA2_DECOMPOSITION.md -> RETIRED;
    #   exempted   - CHANGELOG.md and the claude/ store-path rule (main()).
    # See D-122 and working/updates/T10_RECOVERY_2026-08-26.md. This dict is kept
    # (empty) so the mechanism and its history remain in one place; the gate's job
    # was always to stop it GROWING, and an entry is added here only after deciding,
    # explicitly, that a document will not be recovered, rebuilt or repointed.
}

_CAND = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./\\-]*\.md\b")


# working/PROJECT_DIARY.md is GENERATED by tools/build_diary.py and quotes commit
# subjects and note titles verbatim — including documents renamed or retired
# months ago, which is the point of a history. Scanning it turned every historical
# filename into a dangling reference and took this gate red within a minute of
# the diary first being built. A derived record cannot be evidence about what
# exists now.
_GENERATED = ("working/PROJECT_DIARY.md", "notes/PROJECT_HISTORY.md",
              # generated by build_value_ledger.py; untracked-value context
              # snippets quote prose verbatim and can contain truncated
              # filename fragments that are not real references.
              "notes/ledgers/VALUE_LEDGER.md", "notes/ledgers/VALUE_LEDGER_report.md",
              "notes/ledgers/PROVENANCE_LEDGER.md")  # VALUE_REGISTER folded in (T-82, 2026-12-08)


def iter_files():
    for g in SCAN_GLOBS:
        for p in REPO.glob(g):
            if not p.is_file():
                continue
            if SKIP_PARTS & set(p.relative_to(REPO).parts):
                continue
            if p.relative_to(REPO).as_posix() in _GENERATED:
                continue
            yield p


def resolves(ref, basenames):
    if "*" in ref or "{" in ref:
        return True
    if (REPO / ref).exists():
        return True
    return pathlib.PurePosixPath(ref).name in basenames


# Files whose whole job is to tell someone where to look. A dead path in an
# analysis note is a stale note; a dead path in one of these is a person sent to
# a folder that does not exist — which is what happened on 2026-08-28, when
# WORK_REGISTER.md went on naming `Updates_required/` and `store/` for a day
# after the restructure renamed both.
SIGNPOSTS = [
    "working/WORK_REGISTER.md", "working/README_WORKING.md",
    "MACHINE_SETUP.md", "CLAUDE.md", "readme.md", "PIPELINE_README.md",
]
# A line may name a path deliberately dead — the "was -> is" table in
# WORK_REGISTER.md documents exactly the names that stopped working. Marking the
# line opts it out. Local to the line, so no central exemption list to maintain.
_FORMER = "<!-- former path -->"
_PATHISH = re.compile(r"`([A-Za-z0-9_][A-Za-z0-9_./-]*/[A-Za-z0-9_./-]*)`")


# 2026-11-13 (J-9; the HQ daily pass's section 38 red of 2026-11-12/13): paths a TOOL CREATES, which a
# signpost may name although a fresh clone does not hold them yet. Named one by one, each with the tool and the
# moment it writes the path - the same rule as EXEMPT's "a path a tool CREATES is not a dangling reference", and
# not the rejected "an untracked path is out of scope" (T-154). check_all.sh writes the gate summary at the END of a
# run, so a fresh clone's first check_all reached this section before the file existed (the 2026-11-11 handover's
# "Found, not fixed"), and the daily pass, which runs in a fresh tree, read red every day.
CREATED = {
    "scratch/check_all_summary.json": "written by tools/check_all.sh at the end of every run (its 1.34.0)",
}


def check_signposts() -> int:
    """Does every path a signpost names still exist?"""
    faults = []
    for rel in SIGNPOSTS:
        f = REPO / rel
        if not f.exists():
            continue
        for n, line in enumerate(f.read_text(encoding="utf8",
                                             errors="replace").splitlines(), 1):
            if _FORMER in line:
                continue
            for m in _PATHISH.finditer(line):
                path = m.group(1).rstrip("/")
                if path.startswith(("http", "~", "$")) or " " in path:
                    continue
                # a bare domain is a URL, not a path on this disk
                if re.match(r"^[\w.-]+\.(com|org|net|io|uk|gov)(/|$)", path):
                    continue
                # a signpost inside working/ writes `changelogs/`, meaning the
                # one beside it. Resolve relative to the FILE as well as to the
                # repository root before calling a path dead.
                # Documents write paths relative to an implied root:
                # PIPELINE_README says `utils/mechanism_fig_utils.py` meaning
                # src/, and `01_data_prep/...` meaning outputs/. A path that
                # resolves under any known root is findable; the fault this
                # check exists for is a path that resolves under NONE.
                roots = [REPO, f.parent, REPO / "src", REPO / "outputs",
                         REPO / "working", REPO / ".git", REPO / "docs"]
                # 2026-10-28: a link counts. venv/bin/python links to the uv interpreter
                # in ~/.local, which the bridge cannot see; the path itself is right.
                if any((r / path).exists() or (r / path).is_symlink() for r in roots):
                    continue
                # a glob or a pattern is not a claim that a file is there
                if any(c in path for c in "*?["):
                    continue
                # 2026-11-06 (T-154): a path under a directory this linter ALREADY skips
                # is not project content, so a signpost naming it is not a pointer to a
                # document. SKIP_PARTS is a fixed, named list - `_audit_tmp`, `venv`,
                # `_to_delete`, `node_modules` and the graveyards - so this is not the
                # rejected rule "an untracked path is out of scope" (Martin 2026-11-06:
                # a path missing because nobody committed it is indistinguishable from a
                # gitignored one, so that rule would silence the fault the gate exists
                # for). It is the narrower statement the linter already makes elsewhere.
                # The two it clears: MACHINE_SETUP.md's "What is deliberately not
                # reproduced" section, whose whole point is that `_audit_tmp/` is absent
                # here, and CLAUDE.md's `venv/.bridge/`, which bridge_py.sh creates on
                # the bridge VM and no other machine has.
                if set(pathlib.Path(path).parts) & SKIP_PARTS:
                    continue
                if path in CREATED:            # 2026-11-13: a tool writes it (see CREATED)
                    continue
                faults.append((rel, n, path))
    if faults:
        print("  docref_lint: FAULT — signpost names a path that does not exist")
        for rel, n, path in faults:
            print(f"    {rel}:{n}  {path}")
        print("  These files exist to send someone to the right place. Fix the")
        print(f"  path, or mark the line {_FORMER} if the name is deliberately")
        print("  historical.")
        return 1
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--list-missing", action="store_true",
                    help="print the documents worth searching for, one per line: "
                         "KNOWN_DANGLING minus RETIRED minus names too generic to "
                         "search by. The recovery tools read this rather than "
                         "keeping their own copy of the list.")
    a = ap.parse_args()

    if a.list_missing:
        # 'CHANGELOG.md' is a generic pointer, not a document with that name.
        for name in sorted(KNOWN_DANGLING):
            if name in RETIRED or name == "CHANGELOG.md":
                continue
            print(name.rsplit("/", 1)[-1])
        return 0

    basenames = {p.name for p in REPO.rglob("*.md")
                 if not (SKIP_PARTS & set(p.relative_to(REPO).parts))}

    faults, frozen, n_refs = {}, {}, 0
    for p in iter_files():
        rel = p.relative_to(REPO).as_posix()
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for m in _CAND.finditer(text):
            ref = m.group(0).replace("\\", "/")
            if ref in EXEMPT:
                continue
            # a claude/ path is a pointer into the Claude project store, a
            # deliberately-external document surface, not a path in this repo
            # (T-10, 2026-09-04). Handovers live there by design.
            if ref.startswith("claude/"):
                continue
            ls = text.rfind("\n", 0, m.start()) + 1
            le = text.find("\n", m.end())
            if _URLISH.search(text[ls: le if le > 0 else len(text)]):
                continue
            n_refs += 1
            if resolves(ref, basenames):
                continue
            line = text.count("\n", 0, m.start()) + 1
            known = ref in KNOWN_DANGLING or ref in RETIRED
            bucket = frozen if known else faults
            bucket.setdefault(ref, []).append(f"{rel}:{line}")

    if frozen and not a.quiet:
        n = sum(len(v) for v in frozen.values())
        n_ret = sum(1 for r in frozen if r in RETIRED)
        print(f"  docref_lint: {len(frozen) - n_ret} known-missing + {n_ret} "
              f"retired-by-ruling document(s), {n} citation(s) — frozen inventory")

    rc_sign = check_signposts()

    if faults:
        print("  docref_lint: FAULT — NEW reference(s) to documents that do not exist")
        for ref in sorted(faults):
            print(f"    {ref}")
            for w in faults[ref]:
                print(f"        cited at {w}")
        print("  Write the document, repoint the citation, or add the string to")
        print("  EXEMPT with a reason that is not 'the file is missing'.")
        return 1
    if rc_sign:
        return 1

    if not a.quiet:
        n_frozen = sum(len(v) for v in frozen.values())
        print(f"  docref_lint: OK — {n_refs} document reference(s) checked, "
              f"{n_refs - n_frozen} resolve, {n_frozen} frozen")
    return 0


if __name__ == "__main__":
    sys.exit(main())
