#!/usr/bin/env python3
"""hq_snapshot — everything the NRG HQ page shows, gathered into one payload (D-301).

The page (tools/hq_page.py) renders from the artifact's `db`, and only a SESSION can write that db:
the ArtifactData tool belongs to the conversation, not to a script. So the split is deliberate -

    this script gathers and computes;  the session writes one batch;  the page renders.

Nothing here touches the network or the db, which is why it can be tested in a throwaway tree.

WHAT IT GATHERS
  board          tools/work_board.py  - claims, both repositories, ships, uncommitted files
  tasks          tools/task_lint.py --json  (runs every row's check: the slow part, ~1-2 min)
  gate           scratch/check_all_summary.json + the tee'd log, for the advisory lines
  queue          tools/job_queue.py   - jobs, which of their conditions hold, and the START PROMPT
                 of each job that would be started (J-20: tools/job_start_prompt.md, filled from the row)
  chats          tools/chat_register.py
  proof          tools/proof_copy.py --refresh (1.2.0, J-12): the proof page's bundle rebuilt from the
                 committed mirrors, its tasks tab fed from the task sweep above (so the checks are not
                 run twice), and whether the published proof artifact is behind it. The SESSION
                 republishes and stamps (notes/reference/HQ_DAILY_PASS.md step 7b) - a script cannot.
  owed           republishes owed, the proof page behind its bundle, stale unmerged branches
  audit          tools/rule_audit.py  - the conduct checks (step 5, phase 3): commits against the
                 claims held at the time, handover entries, decision fields, version bumps, the
                 chat register and the override log. It re-implements no lint.

HISTORY LIVES IN THE PRIVATE REPOSITORY, NOT IN THE DB (decided 2026-11-05)

  The tasks band wants a trend (spec D6: over the last 7 runs) and the gate band wants "newly red
  since the last run". Both need yesterday. Keeping that only in the db would mean the script could
  not compute either without a session to read it back, and a run with no db - a bridge session, a
  test - would silently have no history at all.

  So working/hq_history.json is the record, appended per run, last HISTORY_RUNS kept, and the db
  gets the DERIVED answer. It is private, like the lock and the registers.

A RUN WITHOUT THE PRIVATE STORE WRITES NOTHING (D-300, applied to the auditor)

  A task's status is store-dependent: a public-only session measured 104 of 133 done on 2026-11-05
  where a session with both repositories measured 120 of 134. So a snapshot taken without the
  private store would invent 14 open tasks and a dozen free claims. Such a run refuses to write the
  history or the payload, and says what it cannot see - it never reports "all clear".

Usage:
  python3 tools/hq_snapshot.py                       # gather, write the payload, append history
  python3 tools/hq_snapshot.py --no-tasks            # skip the slow part (board/queue/gate only)
  python3 tools/hq_snapshot.py --out PATH --no-history
  python3 tools/hq_snapshot.py --db-ops [--target coordinator|hq]   # 1.5.0: coordinator is the default
  python3 tools/hq_snapshot.py --check | --selftest
"""
from __future__ import annotations

__version__ = "1.6.0"  # Hollingham (2026) — 2026-12-27 (Martin, coordinator chat: "go ahead and make those
#   changes"). drive_sync(): the ODTs on this disk against the COMMITTED working/DRIVE_MANIFEST.json. A cloud session
#   takes its tree from GitHub and its ODTs from Drive; when another machine archived to Drive before pushing, the
#   ODTs are newer than the mirrors, number fields and manifest describe, and check_all goes red with nothing wrong
#   (12-26: 4 red; Drive archived 01:04, the commits pushed 16:17). payload["drive_sync"] says so, meta/snapshot
#   carries driveAheadOfGitHub, and HQ_DAILY_PASS.md reports "Drive ahead of GitHub" instead of the red list.
#   nrg_git.sh 1.47.0 now refuses to archive while either repository is ahead of origin, so this should stay empty.
# 1.5.0 — 2026-12-03 (J-45, Martin in the coordinator chat: "the coordinator
#   also need the NRG Hq incorporating"; of jobs waiting on a push: "so really these should be on the needs you list").
#   ONE PAGE, ONE DB. The batch now addresses the COORDINATOR page's store by default (--target coordinator; the
#   URL is `coordinator_url` in working/.hq_artifact.json), and HQ's own page becomes a pointer to it (hq_page
#   2.0.0). Nothing here gathers anything new: collect() is unchanged, and the two targets differ only in db_ops.
#   (1) jobs/<J-n> is ONE shape for both readers. The coordinator writes `title`, `detail`, `link` and `state` by
#   hand; this pass MERGES (update, create_if_missing) the queue's fields beside them - `queueTitle`, `status`,
#   `conditions`, `waitsOn`, `startPrompt`, `chatLink`, ... - and a `state` derived from the queue's status, so the
#   card list and the queue panel read one document. It never writes `title`, `detail` or `link`.
#   (2) A JOB THAT WAITS ON MARTIN IS A CARD (items/auto-...). A queued job whose conditions all hold in this tree
#   but not on GitHub waits on a push; a job whose only unmet condition is held_by_martin, or that is held with
#   every condition holding, waits on his word. martin_cards() makes each an `items/` card naming the job it
#   frees ("Push: this starts J-43"); a card this pass made and no longer makes is CLOSED (status closed), never
#   deleted - the card and any answer to it stay. The ids made are kept in the history for that reason.
#   --target hq writes the old shape to the old store (kept for a rollback; the pointer page reads nothing).
# 1.4.0  # Hollingham (2026) — 2026-11-22 (J-28, option 4 of the brief, which Martin's
#   ruling of option 3 left standing: "worth doing whichever is chosen"). A CHAT HAS ONE DOCUMENT. A chat that
#   registered BEFORE it was linked to its seed got a document under the slug of its name, and when it later
#   adopted the seed (hq_row) this pass began writing it at the seed's id instead - leaving the slug document
#   behind, never written again. `Pipeline-Nov-5` read `active` with `pipeline` claimed a fortnight after
#   that chat finished, beside its own `done` row (found 2026-11-21, fixed then in the data only). db_ops now
#   emits a DELETE of that slug twin for every chat whose document lives at its hq_row, marked
#   `only_if_exists` because the pass cannot see the store and a delete of a missing document must not sink
#   an atomic batch (HQ_DAILY_PASS.md step 7). This is the pass's own derived copy of a chat's register row,
#   not another chat's work (D-302): the register row it mirrors is untouched. meta/snapshot carries
#   `chatsRegistered`, the count the store's chats collection should equal once the batch is written.
#   With hq_page 1.6.0 the launcher no longer seeds, so no new hq_row ids are minted; the two adopted
#   rows keep their ids.
# 1.3.0  # Hollingham (2026) — 2026-11-18 (J-20, Martin: "should I have an NRG app to
#   manage this" - agreed to build it into the HQ page). Each job the queue would start now carries its
#   START PROMPT into the db (jobs/<id>.startPrompt), composed by job_queue.start_prompt() from the one
#   committed template tools/job_start_prompt.md. Nothing is composed here: the wording belongs to the
#   template and the filling to job_queue, so `job_queue.py ready`, `job_queue.py prompt` and the page all
#   show the same text. A job that starts no session (target notify) and a done or held job carry "".
# 1.2.0  # Hollingham (2026) — 2026-11-11 (J-12, T-196; Martin 2026-11-09 on Q9 of the J-10
#   review: "move to the hq daily pass"). The proof page's refresh moves here from check_all (1.41.0), where it
#   took 249-269 s of every run, gated nothing and could not republish. collect() runs proof_copy --refresh
#   after the task sweep, feeding it task_lint's --open text from the SAME evaluation (task_lint 1.3.0
#   as_json(with_text=True)), and carries the result as payload["proof"]: chapters regenerated, whether the
#   published artifact is current, and what to publish where (working/.proof_artifact.json). Refreshing and
#   republishing the pass's OWN proof page is not intervention in another chat's work (D-302 binds the pass
#   to report-only for OTHER chats' work): it releases no claim and edits nothing a chat holds -
#   tools/proof_bundle_state.json is under no claim (doc_lock.claim_for_path). --no-proof skips it;
#   --no-tasks skips it too, because the tasks tab needs the sweep.
# 1.1.0  # Hollingham (2026) — 2026-11-05 (D-301 phase 3, T-137). Step 5 wired in:
#   collect() calls rule_audit.audit() with the board and newly-red list it has already computed, db_ops
#   writes the `findings` collection with `serious` set EXPLICITLY on every row (the page's band renders
#   serious !== false, so a missing field would read as serious), and run_record keeps the finding KEYS
#   so the next run can say which are newly found.
# 1.0.0  # Hollingham (2026) — 2026-11-05 (D-301, spec NRG_handover_HQ_page_2026-11-05,
#   signed off). First issue: the payload for the HQ page's db, the 7-run task trend and the newly-red gate
#   comparison from working/hq_history.json (private), and a refusal to write anything without the private store.
#   --db-ops writes the ArtifactData batch, one file per document, with the snake_case -> camelCase contract in
#   one place: a 150 kB payload must not pass through a conversation to reach the store.

import argparse
import csv
import datetime
import io
import json
import os
import re
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(os.environ.get("NRG_REPO_ROOT") or HERE).resolve()
sys.path.insert(0, str(HERE / "tools"))

import doc_lock                                                       # noqa: E402
import work_board                                                     # noqa: E402
import job_queue                                                      # noqa: E402
import chat_register                                                  # noqa: E402
import rule_audit                                                     # noqa: E402

HISTORY = REPO / "working/hq_history.json"
HISTORY_RUNS = 30                 # enough for D6's 7-run trend with room to look further back
TREND_RUNS = 7                    # spec D6, signed off
PAYLOAD = REPO / "scratch/hq/payload.json"
GATE_SUMMARY = REPO / (os.environ.get("NRG_GATE_SUMMARY") or "scratch/check_all_summary.json")
PROOF_ARTIFACT = REPO / "working/.proof_artifact.json"   # private: the proof page's URL (J-12)
PROOF_TIMEOUT = 1800              # a cold refresh regenerates all 25 chapters: 269 s measured 2026-11-11
HQ_STATE = REPO / "working/.hq_artifact.json"          # private: both URLs (1.5.0: coordinator_url)
TARGETS = ("coordinator", "hq")                       # 1.5.0 (J-45): which store the batch addresses
STALE_BRANCH_DAYS = 7             # spec §4.8: unmerged branches older than a week are "owed"

# An advisory count line is one a section prints that does NOT set rc: a backlog, a known-dangling
# reference, a stale ledger version. They are work outstanding, so the page shows them with their
# trend - but they are matched from the log rather than captured per section, because capturing
# stdout inside check_all would reorder fifty sections' output to buy a line we can read afterwards.
ADVISORY_RE = r"(?i)\b(\d+)\s+(advisory|backlog|outstanding|dangling|to change|unresolved)\b"


def now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def need_store(what: str) -> bool:
    if doc_lock.store_ok():
        return True
    doc_lock.refuse_absent_store(what)
    return False


def _git(*args: str, private: bool = False) -> str:
    gd = REPO / (".git-working" if private else ".git")
    cmd = ["git", "--no-optional-locks", f"--git-dir={gd}"]
    if private:
        cmd.append(f"--work-tree={REPO}")
    try:
        p = subprocess.run(cmd + list(args), cwd=str(REPO), capture_output=True, text=True, timeout=30)
        return p.stdout.strip() if p.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def stale_branches() -> list[dict]:
    """Branches pushed and not merged into main for more than a week (spec §4.8). The notes branch
    of 2026-11-04 is the first - it carries the specs this build was written from."""
    out = []
    raw = _git("for-each-ref", "--format=%(refname:short)%09%(committerdate:iso8601)%09%(subject)",
               "refs/remotes/origin")
    merged = set(_git("branch", "-r", "--merged", "main", "--format=%(refname:short)").split())
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=STALE_BRANCH_DAYS)
    for line in raw.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        name, when = parts[0], parts[1]
        if name in merged or name.endswith("/HEAD") or name in ("origin/main", "origin/gh-pages"):
            continue
        try:
            dt = datetime.datetime.fromisoformat(when.replace(" ", "T", 1).replace(" ", ""))
        except ValueError:
            continue
        if dt < cutoff:
            out.append({"branch": name, "last_commit": when,
                        "days": round((datetime.datetime.now(datetime.timezone.utc) - dt).days),
                        "subject": (parts[2] if len(parts) > 2 else "")[:120]})
    return sorted(out, key=lambda b: -b["days"])


def owed() -> list[dict]:
    """Things behind where they should be. Each one names what to run."""
    out = []
    st = REPO / "tools/proof_bundle_state.json"
    if st.exists():
        try:
            d = json.loads(st.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            d = {}
        if d.get("bundle_sha256") and d.get("published_sha256") != d.get("bundle_sha256"):
            out.append({"what": "the proof page is behind its bundle",
                        "since": d.get("published_at") or "unknown",
                        "do": "the HQ daily pass republishes it (notes/reference/HQ_DAILY_PASS.md step 7b)"})
    for marker, what, do in (
            (doc_lock.PUBLISH_OWED, "the work board page is behind the lock",
             "python3 tools/board_artifact.py  (D7: folded into HQ - republish HQ instead)"),
            ("working/.hq_publish_owed", "the HQ page is behind the db",
             "python3 tools/hq_page.py, then republish the HQ artifact")):
        m = REPO / marker
        if m.exists():
            try:
                why = m.read_text(encoding="utf-8").strip()
            except OSError:
                why = ""
            if why:                      # an empty marker is not an owed republish, it is a stray file
                out.append({"what": what, "since": "", "why": why[:200], "do": do})
    for b in stale_branches():
        out.append({"what": f"{b['branch']} is unmerged after {b['days']} days",
                    "since": b["last_commit"], "do": "merge it, or say in the handover why it stays apart"})
    return out


def gate() -> dict:
    """The last check_all, from the summary check_all.sh now writes (1.34.0). The log beside it, if
    one is there, gives the advisory lines - matched, not captured; see ADVISORY_RE."""
    if not GATE_SUMMARY.exists():
        return {"present": False,
                "why": f"no {GATE_SUMMARY.name}: run bash tools/check_all.sh (1.34.0 writes it)"}
    try:
        d = json.loads(GATE_SUMMARY.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        return {"present": False, "why": f"{GATE_SUMMARY.name} is not readable: {e}"}
    d["present"] = True
    d["advisory"] = advisory_lines()
    return d


DRIVE_MANIFEST = REPO / "working/DRIVE_MANIFEST.json"


def drive_sync() -> dict:
    """1.6.0: are the documents on this disk the ones GitHub's Drive manifest describes? Every ODT/ODM the
    manifest lists and this disk holds is hashed (md5, as rclone and the manifest use); a document that
    differs, or one on disk the manifest does not list, means the documents ran ahead of the commits that
    describe them (or, on a working machine, unarchived local edits). Absent files are not counted: a cloud
    session fetches only what it needs."""
    import hashlib
    if not DRIVE_MANIFEST.exists():
        return {"present": False, "why": f"no {DRIVE_MANIFEST.name}"}
    try:
        files = json.loads(DRIVE_MANIFEST.read_text(encoding="utf-8")).get("files") or {}
    except (OSError, ValueError) as e:
        return {"present": False, "why": f"{DRIVE_MANIFEST.name} is not readable: {e}"}
    differs, unlisted, checked = [], [], 0
    for rel, want in sorted(files.items()):
        f = REPO / rel
        if not f.is_file():
            continue
        h = hashlib.md5()
        with f.open("rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        checked += 1
        if h.hexdigest() != want:
            differs.append(rel)
    for f in sorted(list((REPO / "docs").rglob("*.odt")) + list((REPO / "docs").rglob("*.odm"))):
        rel = f.relative_to(REPO).as_posix()
        if rel not in files:
            unlisted.append(rel)
    return {"present": True, "checked": checked, "differs": differs, "unlisted": unlisted,
            "ahead": bool(differs or unlisted)}


def advisory_lines() -> list[dict]:
    """Count lines a gate log printed that no gate failed on. Read from the newest log in scratch/
    whose name looks like a check_all run, because that is where the project tees them (CLAUDE.md 4)."""
    import re
    logs = sorted((REPO / "scratch").glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True) \
        if (REPO / "scratch").is_dir() else []
    log = next((p for p in logs if "check_all" in p.name), None)
    if log is None:
        return []
    try:
        text = log.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return []
    out, section = [], ""
    for line in text.splitlines():
        if line.startswith("── "):
            section = line[3:].split("─")[0].split(" (")[0].strip()
        m = re.search(ADVISORY_RE, line)
        if m and "FAIL" not in line:
            out.append({"section": section, "count": int(m.group(1)), "line": line.strip()[:160]})
    return out[:60]


def history() -> list[dict]:
    if not HISTORY.exists():
        return []
    try:
        d = json.loads(HISTORY.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return d.get("runs", []) if isinstance(d, dict) else []


def append_history(run: dict) -> int:
    runs = history() + [run]
    runs = runs[-HISTORY_RUNS:]
    HISTORY.parent.mkdir(parents=True, exist_ok=True)
    HISTORY.write_text(json.dumps({"kept": HISTORY_RUNS, "runs": runs}, indent=2) + "\n",
                       encoding="utf-8")
    return len(runs)


def trend(task_id: str, got: str, runs: list[dict]) -> str:
    """D6: closer to done, further, or unchanged, over the last TREND_RUNS runs.

    A task's value is whatever its check prints, so it is compared as a number when both ends are
    numbers and as a string otherwise - which is the honest answer for a check that answers a word.
    """
    past = [r for r in runs[-TREND_RUNS:] if task_id in (r.get("tasks") or {})]
    if not past:
        return "new"
    then = (past[0]["tasks"][task_id] or {}).get("got", "")
    if then == got:
        return "unchanged"
    try:
        a, b = float(then), float(got)
    except (TypeError, ValueError):
        return "changed"
    return "closer" if abs(b) < abs(a) else "further"


def newly_red(sections: list[dict], runs: list[dict]) -> list[str]:
    """A section that failed this run and passed the one before. Keyed by `key` (index + name),
    because two sections may share a name - "claims" did until check_all 1.34.0 renamed one."""
    prev = next((r for r in reversed(runs) if r.get("gate_sections")), None)
    if prev is None:
        return []
    was = {k: v for k, v in (prev.get("gate_sections") or {}).items()}
    return [s["key"] for s in sections
            if s["verdict"] != "OK" and was.get(s["key"], "OK") == "OK"]


def proof_refresh(tasks_text: str | None) -> dict:
    """1.2.0 (J-12): rebuild the proof page's bundle and say whether the published artifact is behind it.
    Runs proof_copy as a subprocess (it loads cite_check's value map, ~1 GB of state this process does
    not need afterwards). The tasks tab is fed tasks_text, task_lint's --open output from the sweep this
    pass has already run. Never raises: a failed refresh is reported, it does not stop the snapshot."""
    import tempfile
    res: dict = {"ran": False}
    tf = None
    try:
        cmd = [sys.executable, str(HERE / "tools/proof_copy.py"), "--refresh", "--quiet"]
        if tasks_text is not None:
            fd, tf = tempfile.mkstemp(prefix="hq_proof_tasks_", suffix=".txt")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(tasks_text + "\n")
            cmd += ["--tasks-from", tf]
        t0 = datetime.datetime.now()
        p = subprocess.run(cmd, cwd=str(HERE), capture_output=True, text=True, timeout=PROOF_TIMEOUT)
        res.update(ran=True, rc=p.returncode, seconds=round((datetime.datetime.now() - t0).total_seconds()),
                   log=(p.stdout + p.stderr).strip().splitlines()[-30:])
        res["regenerated"] = [ln.split("regenerated", 1)[1].strip() for ln in p.stdout.splitlines()
                              if ln.strip().startswith("regenerated ")]
    except (OSError, subprocess.SubprocessError) as e:
        res.update(ran=False, rc=None, error=str(e)[:300])
    finally:
        if tf:
            try:
                os.unlink(tf)
            except OSError:
                pass
    st_path = HERE / "tools/proof_bundle_state.json"
    try:
        st = json.loads(st_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        st = {}
    res["bundle_sha256"] = st.get("bundle_sha256")
    res["published_sha256"] = st.get("published_sha256")
    res["published_version"] = st.get("published_version")
    res["published_at"] = st.get("published_at")
    res["current"] = bool(st.get("bundle_sha256")) and st.get("published_sha256") == st.get("bundle_sha256")
    url = ""
    try:
        url = json.loads(PROOF_ARTIFACT.read_text(encoding="utf-8")).get("url", "")
    except (OSError, ValueError):
        pass
    res["artifact_url"] = url
    res["publish"] = {"page": "scratch/proof_bundle/NRG_proof_shell.html",
                      "files": {"proof_chapters.json": "scratch/proof_bundle/proof_chapters.json"},
                      "then": "python3 tools/proof_copy.py --published <version>"}
    return res


# ── 1.5.0 (J-45): what waits on Martin ───────────────────────────────────────────────────────────
#
# Martin, 2026-12-03, of jobs waiting on a push: "so really these should be on the needs you list". The rule is
# made mechanical here. A job is on his list when the ONLY thing between it and starting is something he does:
#
#   push     every condition holds in THIS tree, and at least one does not hold on GitHub (origin/main of the
#            repository that answers it). The work that frees the job has landed here and not been pushed - the
#            coordinator's tree after a `handoff_bundle land` is exactly this state.
#   unhold   the job's only unmet conditions are held_by_martin; or it is `held` and every condition holds.
#
# "An answer" has no condition kind in the queue, so it cannot be detected; a job that waits on an answer says so
# with held_by_martin. A job blocked by another active job for its claim is NOT his: that waits on a chat.

JOB_STATE = {"fired": "active", "ready": "queued", "queued": "queued", "held": "held", "done": "done"}


def _git_raw(args: list[str], private: bool) -> tuple[int, str]:
    gd = REPO / (".git-working" if private else ".git")
    try:
        p = subprocess.run(["git", "--no-optional-locks", f"--git-dir={gd}", *args], cwd=str(REPO),
                           capture_output=True, text=True, timeout=30)
        return p.returncode, p.stdout
    except (OSError, subprocess.SubprocessError):
        return 1, ""


def origin_view() -> dict:
    """The queue and the lock as GitHub holds them (origin/main of the private repository). `ok` False when
    either cannot be read: then no push card is made - a card that claimed a push frees a job, on evidence
    this pass could not read, would be a guess on Martin's list."""
    rc1, q = _git_raw(["show", "origin/main:working/job_queue.csv"], private=True)
    rc2, lk = _git_raw(["show", "origin/main:working/DOCUMENT_LOCK.json"], private=True)
    if rc1 or rc2:
        return {"ok": False, "why": "origin/main's queue or lock is not readable here"}
    try:
        claims = {k: v.get("chat") for k, v in ((json.loads(lk) or {}).get("claims") or {}).items()
                  if v and v.get("chat")}
    except ValueError:
        return {"ok": False, "why": "origin/main's lock is not valid json"}
    rows = {(r.get("id") or "").strip(): r for r in csv.DictReader(io.StringIO(q))}
    return {"ok": True, "rows": rows, "claims": claims}


def holds_at_origin(cond: str, ov: dict) -> bool | None:
    """The same condition, asked of GitHub. None = this pass cannot say (task_done runs a local check, and
    a check's answer is not a property of a commit) - treated as 'no different from here'."""
    kind, _, arg = cond.partition(":")
    if kind == "held_by_martin":
        return False
    if kind == "claim_free":
        return arg not in ov["claims"]
    if kind == "job_done":
        return (ov["rows"].get(arg) or {}).get("status") == "done"
    if kind == "on_main":
        private = arg.startswith("working/")
        rc, _ = _git_raw(["cat-file", "-e", f"origin/main:{arg}"], private=private)
        return rc == 0
    return None


def ahead_commits() -> dict:
    """The commits on main that GitHub does not have, per repository: what a push would carry."""
    out = {}
    for name, private in (("public", False), ("private", True)):
        rc, log = _git_raw(["log", "--format=%h %s", "origin/main..main"], private=private)
        out[name] = [ln[:100] for ln in log.splitlines()] if rc == 0 else []
    return out


def martin_cards(jobs: list[dict], ov: dict, ahead: dict, at: str, at_origin=None) -> list[dict]:
    """The items/ cards for the jobs that wait on Martin. Pure, given the origin view: `at_origin(cond, ov)`
    is injectable so the selftest needs no repository. Ids are stable while the thing waited on is the same,
    and change when it changes: a push card carries the private head it would push, so an answered card is
    never re-opened for a later, different push of the same job."""
    at_origin = at_origin or holds_at_origin
    cards = []
    pushes = []
    for j in jobs:
        st = (j.get("status") or "").strip()
        if st not in ("queued", "ready", "held") or j.get("blocked_by"):
            continue
        conds = j.get("conditions") or []
        unmet = [c for c in conds if not c.get("holds")]
        jid = j.get("id") or "?"
        title = (j.get("title") or "")[:90]
        if st == "held" and not unmet:
            cards.append({"id": f"auto-unhold-{_slug(jid)}", "job": jid, "kind": "question", "priority": 2,
                          "title": f"Unhold {jid}? Everything else it waits for is in place",
                          "explain": f"{jid}: {title}\n\nIt is HELD, and every condition it waits for now holds."
                                     + (f"\n\nWhy it was held: {j.get('note')[:300]}" if j.get("note") else ""),
                          "recommendation": f"Unhold {jid} if the reason it was held has passed.",
                          "options": [{"id": "unhold", "label": f"Unhold {jid}", "recommended": False},
                                      {"id": "keep", "label": "Keep it held"}]})
            continue
        if st == "held":
            continue
        if unmet and all(c.get("cond") == "held_by_martin" for c in unmet):
            cards.append({"id": f"auto-unhold-{_slug(jid)}", "job": jid, "kind": "question", "priority": 2,
                          "title": f"Release {jid}? It waits only for you",
                          "explain": f"{jid}: {title}\n\nIts only unmet condition is held_by_martin; every other "
                                     "condition holds.",
                          "recommendation": f"Release {jid} when you are ready for it to start.",
                          "options": [{"id": "unhold", "label": f"Release {jid}", "recommended": False},
                                      {"id": "keep", "label": "Not yet"}]})
            continue
        if unmet or not ov.get("ok"):
            continue
        behind = [c["cond"] for c in conds if at_origin(c["cond"], ov) is False]
        if behind:
            pushes.append((jid, title, behind))
    if pushes:
        head = (ahead.get("private") or [""])[0].split(" ")[0] or (ahead.get("public") or [""])[0].split(" ")[0]
        jids = [p[0] for p in pushes]
        explain = "\n\n".join(f"{jid}: {t}\nHolds here, not yet on GitHub: {', '.join(b)}" for jid, t, b in pushes)
        explain += ("\n\nA push carries:\n" + "\n".join(f"{n}: {len(ahead.get(n) or [])} commit(s)"
                                                    + "".join(f"\n  {c}" for c in (ahead.get(n) or [])[:8])
                                                    for n in ("public", "private")))
        cards.append({"id": f"auto-push-{_slug('-'.join(jids))}-{head or 'x'}", "job": ", ".join(jids),
                      "kind": "push", "priority": 1, "repo": "both",
                      "shas": [f"{n}: {(ahead.get(n) or ['none'])[0].split(' ')[0]}" for n in ("public", "private")],
                      "title": "Push: this starts " + ", ".join(jids),
                      "explain": explain,
                      "recommendation": "Push, if the commits listed are the ones you expect. If a chat's own push "
                                        "card covers the same commits, one answer does for both.",
                      "options": [{"id": "push", "label": "Push", "recommended": True},
                                  {"id": "notyet", "label": "Not yet"}]})
    for c in cards:
        c.update(chat="HQ pass", status="open", created=at, auto=True, source="hq_snapshot")
    return cards


def collect(do_tasks: bool = True, do_probe: bool = False, do_proof: bool = True) -> dict:
    state, why = doc_lock.store_state()
    board = work_board.collect(do_probe=do_probe)
    q = job_queue.collect()
    chats = chat_register.collect()
    g = gate()
    tasks = None
    if do_tasks:
        import task_lint
        tasks = task_lint.as_json(with_text=do_proof)
    open_text = tasks.pop("open_text", None) if tasks else None
    # 1.2.0 (J-12): after the sweep, so the tasks tab reuses it; before owed(), so owed() reads the
    # state this refresh has just written.
    proof = proof_refresh(open_text) if (do_tasks and do_proof) else None
    runs = history()
    secs = g.get("sections") or []
    payload = {
        "generated": now(),
        "store": state,
        "store_why": why,
        "can_report": state != "ABSENT",
        "mode": doc_lock.session_mode(),
        "host": os.uname().nodename if hasattr(os, "uname") else "",
        "board": board,
        "digest": work_board.digest(board),
        "queue": q,
        "chats": chats,
        "gate": g,
        "gate_newly_red": newly_red(secs, runs) if secs else [],
        "drive_sync": drive_sync(),
        "tasks": tasks,
        "proof": proof,
        "owed": owed(),
        "history_runs": len(runs),
    }
    # Step 5 (spec §7): the conduct checks. rule_audit is given the board and the newly-red list
    # this pass has already computed, so work_board is not walked twice and the two agree by
    # construction. It returns its own refusal when the store is absent, which cannot happen here -
    # collect() is only reached with the store present - but the field is carried either way, so
    # the page can say "UNKNOWN" rather than show an empty findings band as if it were clean.
    payload["audit"] = rule_audit.audit(board=board, newly_red=payload["gate_newly_red"])
    # 1.5.0 (J-45): the jobs that wait on Martin, as cards for the coordinator page's "Needs you".
    ov = origin_view()
    payload["origin_view"] = {"ok": ov["ok"], "why": ov.get("why", "")}
    payload["ahead"] = ahead_commits()
    payload["martin"] = martin_cards(q.get("jobs") or [], ov, payload["ahead"], payload["generated"])
    if tasks:
        for t in tasks["tasks"]:
            t["trend"] = trend(t["id"], t.get("got", ""), runs)
    return payload


def run_record(payload: dict) -> dict:
    """What goes into the history: small, and only what a trend needs."""
    return {
        "at": payload["generated"],
        "store": payload["store"],
        "verdict": (payload.get("gate") or {}).get("verdict"),
        "gate_sections": {s["key"]: s["verdict"] for s in ((payload.get("gate") or {}).get("sections") or [])},
        "counts": ((payload.get("tasks") or {}).get("counts") or {}),
        "tasks": {t["id"]: {"got": t.get("got", ""), "status": t.get("status")}
                  for t in ((payload.get("tasks") or {}).get("tasks") or [])},
        # The findings' KEYS, so the next run can say which are newly found - the same contract
        # gate_sections uses for newly_red(). Keys only: the titles would bloat 30 runs of history.
        # 1.5.0 (J-45): the auto cards this run made, so the next run can CLOSE the ones it no longer makes.
        "martin_cards": sorted(c["id"] for c in (payload.get("martin") or [])),
        "finding_keys": sorted(f["key"] for f in ((payload.get("audit") or {}).get("findings") or [])),
    }


# ── the db documents ────────────────────────────────────────────────────────────────────────
#
# The page reads camelCase; the tools speak snake_case. The translation lives HERE, in one place,
# so there is exactly one definition of the contract between the two - and each document is written
# to its own file, so a 150 kB payload never passes through a conversation to reach the store.
DB_DIR = REPO / "scratch/hq/db"


def _slug(s: str) -> str:
    out = "".join(c if (c.isalnum() or c in "_-.~:@+") else "-" for c in (s or "").strip())
    return (out.strip("-") or "x")[:200]


def chat_doc_id(c: dict) -> str:
    """The ONE document id a register row is written at: its hq_row if it adopted a seed (T-152),
    else the slug of its name. `if seed else`, NOT `_slug(seed) or ...` - see db_ops."""
    seed = (c.get("hq_row") or "").strip()
    return _slug(seed) if seed else _slug(c.get("chat", ""))


def chat_doc_ids(payload: dict) -> list[str]:
    return sorted({chat_doc_id(c) for c in (payload.get("chats") or {}).get("chats") or []})


def chat_twins(payload: dict) -> list[str]:
    """1.4.0 (J-28): slug documents left behind by a chat that now lives at its hq_row. A slug that
    is itself some register row's document is never a twin - deleting it would delete a live chat."""
    live = set(chat_doc_ids(payload))
    out = set()
    for c in (payload.get("chats") or {}).get("chats") or []:
        if (c.get("hq_row") or "").strip():
            slug = _slug(c.get("chat", ""))
            if slug not in live:
                out.add(slug)
    return sorted(out)


def target_url(target: str) -> str:
    """The store the batch is for. 1.5.0: `coordinator_url` in working/.hq_artifact.json, beside HQ's own `url`."""
    try:
        st = json.loads(HQ_STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return ""
    return st.get("coordinator_url" if target == "coordinator" else "url") or ""


def db_ops(payload: dict, target: str = "coordinator", prev_cards: list[str] | None = None) -> list[dict]:
    """The batch a session writes with ArtifactData. Returns [{op, collection, doc_id, file_path}].
    1.5.0: `target` picks the store's shape - see the version note. `prev_cards` is the auto card ids the
    previous run made; any it does not make again is closed."""
    if target not in TARGETS:
        raise SystemExit(f"hq_snapshot: --target must be one of {TARGETS}")
    DB_DIR.mkdir(parents=True, exist_ok=True)
    for old in DB_DIR.glob("*.json"):            # a file left from an earlier run must not be mistaken for this one's
        old.unlink()
    ops: list[dict] = []

    def merge(collection: str, doc_id: str, data: dict, **extra) -> None:
        f = DB_DIR / f"{collection.replace('/', '_')}_{doc_id}.json"
        f.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        ops.append(dict({"op": "update", "collection": collection, "doc_id": doc_id,
                         "file_path": str(f.relative_to(DB_DIR.parents[2])), "create_if_missing": True}, **extra))

    def put(collection: str, doc_id: str, data: dict) -> None:
        f = DB_DIR / f"{collection.replace('/', '_')}_{doc_id}.json"
        f.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        ops.append({"op": "set", "collection": collection, "doc_id": doc_id,
                    "file_path": str(f.relative_to(DB_DIR.parents[2]))})

    g = payload.get("gate") or {}
    put("meta", "snapshot", {
        "generated": payload["generated"], "store": payload["store"],
        "storeWhy": payload["store_why"], "canReport": payload["can_report"],
        "digest": payload["digest"], "mode": payload.get("mode", ""),
        "host": payload.get("host", ""), "historyRuns": payload.get("history_runs", 0),
        "gateNewlyRed": payload.get("gate_newly_red") or [],
        # 1.6.0: documents newer than GitHub's Drive manifest; when true, read a red gate as timing first.
        "driveAheadOfGitHub": bool((payload.get("drive_sync") or {}).get("ahead")),
        "driveAheadFiles": ((payload.get("drive_sync") or {}).get("differs") or [])
                           + ((payload.get("drive_sync") or {}).get("unlisted") or []),
        "warnings": (payload.get("board") or {}).get("warnings") or [],
        # 1.4.0 (J-28): one chats document per register row, so the store's chats collection should
        # hold exactly this many documents once the batch is written. A session compares the two.
        "chatsRegistered": len(chat_doc_ids(payload)),
    })
    put("meta", "owed", {"items": payload.get("owed") or [], "generated": payload["generated"]})
    # meta/links is MERGED, never replaced: the HQ session link and the project link are Martin's to
    # set, and this tool does not know them. It writes only the links it can derive.
    links = {"repoPublic": "https://github.com/newbroman/Newborough_Hydrology",
             "repoPrivate": "https://github.com/newbroman/Newborough_Hydrology_working"}
    for key, f in (("board", "working/.board_artifact.json"), ("hqPage", "working/.hq_artifact.json")):
        try:
            u = json.loads((REPO / f).read_text(encoding="utf-8")).get("url")
        except (OSError, ValueError):
            u = None
        if u:
            links[key] = u
    if target_url("coordinator"):
        links["coordinator"] = target_url("coordinator")
    lf = DB_DIR / "meta_links.json"
    lf.write_text(json.dumps(links, indent=2) + "\n", encoding="utf-8")
    # An `update` to a document that does not exist is REFUSED ("no such ... document"), and the
    # batch is atomic, so the very first HQ write failed on this one op and wrote nothing (measured
    # 2026-11-05). So the op carries the fallback: try update, and set it if it is not there yet.
    ops.append({"op": "update", "collection": "meta", "doc_id": "links",
                "file_path": str(lf.relative_to(DB_DIR.parents[2])), "create_if_missing": True})
    put("board", "current", dict(payload.get("board") or {}, generated=payload["generated"]))
    t = payload.get("tasks")
    if t:
        put("tasks", "current", {"counts": t["counts"], "tasks": t["tasks"],
                                 "generated": t.get("generated") or payload["generated"],
                                 "store": t.get("store")})
    if g.get("present"):
        at = g.get("generated") or payload["generated"]
        put("gate_runs", _slug(at.replace("-", "").replace(":", "")), {
            "at": at, "host": g.get("host", ""), "verdict": g.get("verdict"),
            "counts": g.get("counts") or {}, "sections": g.get("sections") or [],
            "advisory": g.get("advisory") or [], "newlyRed": payload.get("gate_newly_red") or [],
        })
    def job_chat_link(jid: str) -> str:
        """The chat that works the job: the newest register row whose name or purpose names it (a chat
        registers as "<name> J-45" with purpose "J-45: ..."). NOT fired_by, which names the chat that fired it."""
        pat = re.compile(rf"(?<![\w-]){re.escape(jid)}(?!\d)")
        hits = [c for c in (payload.get("chats") or {}).get("chats") or []
                if c.get("link") and (pat.search(c.get("chat") or "") or pat.search(c.get("purpose") or ""))]
        hits.sort(key=lambda c: c.get("touched") or "", reverse=True)
        return hits[0]["link"] if hits else ""
    for j in ((payload.get("queue") or {}).get("jobs") or []) if target == "coordinator" else []:
        # 1.5.0 (J-45): ONE jobs/<J-n> shape for the card list and the queue panel. MERGED, never set: `title`,
        # `detail` and `link` are the coordinator's, written by hand, and this pass does not know them. It writes
        # the queue's own fields beside them, and `state` - the coordinator's list key - derived from `status`.
        # `chatLink` is the registered link of the chat that fired the job, when the register has one.
        # what it waits on means something only before it starts: a fired job "waits" on its own claim
        unmet = [c for c in (j.get("conditions") or []) if not c.get("holds")] \
            if j.get("status") in ("queued", "ready", "held") else []
        merge("jobs", _slug(j.get("id", "")), {
            "id": j.get("id"), "queueTitle": j.get("title"), "state": JOB_STATE.get(j.get("status") or "", "queued"),
            "status": j.get("status"), "brief": j.get("brief"), "claim": j.get("claim"), "target": j.get("target"),
            "waitsFor": j.get("waits_for"), "conditions": j.get("conditions") or [],
            "waitsOn": [f"{c.get('cond')}: {c.get('why')}" for c in unmet], "allHold": j.get("all_hold"),
            "blockedBy": j.get("blocked_by"), "firedAt": j.get("fired_at"), "firedBy": j.get("fired_by"),
            "note": j.get("note"), "startPrompt": j.get("start_prompt") or "",
            "chatLink": job_chat_link(j.get("id") or ""),
            "generated": payload["generated"],
        })
    if target == "coordinator":
        # 1.5.0 (J-45): the jobs that wait on Martin, as cards. MERGED, and without `status`: a card the
        # coordinator has closed stays closed while this pass keeps making it (the page reads a missing status
        # as open). A card this pass no longer makes is closed - never deleted: the card and its answer stay.
        made = set()
        for c in payload.get("martin") or []:
            made.add(c["id"])
            merge("items", c["id"], {k: v for k, v in c.items() if k not in ("id", "status", "created")}
                  | {"updated": payload["generated"]})
        for cid in sorted(set(prev_cards or []) - made):
            f = DB_DIR / f"items_{cid}.json"
            f.write_text(json.dumps({"status": "closed", "closedAt": payload["generated"],
                                     "closedBy": "hq_snapshot: the job no longer waits on this"}, indent=2) + "\n",
                         encoding="utf-8")
            ops.append({"op": "update", "collection": "items", "doc_id": cid, "file_path": str(f.relative_to(DB_DIR.parents[2])),
                        "only_if_exists": True, "why": "an auto card the job no longer needs (J-45)"})
    for j in ((payload.get("queue") or {}).get("jobs") or []) if target == "hq" else []:
        put("jobs", _slug(j.get("id", "")), {
            "id": j.get("id"), "title": j.get("title"), "brief": j.get("brief"),
            "claim": j.get("claim"), "target": j.get("target"), "status": j.get("status"),
            "waitsFor": j.get("waits_for"), "conditions": j.get("conditions") or [],
            "allHold": j.get("all_hold"), "blockedBy": j.get("blocked_by"),
            "firedAt": j.get("fired_at"), "firedBy": j.get("fired_by"), "note": j.get("note"),
            # J-20: the prompt Martin pastes into a new session for this job. It is composed in
            # job_queue (one template, one filler) and carried here, so the page needs no wording
            # of its own and a chat handing it over by hand hands over the same text.
            "startPrompt": j.get("start_prompt") or "",
        })
    # findings (phase 3, T-137). The page's "Needs you" band renders f.serious !== false, so every
    # finding carries `serious` EXPLICITLY - a missing field would read as serious.
    for f in (payload.get("audit") or {}).get("findings") or []:
        put("findings", _slug(f.get("key", "")), {
            "key": f.get("key"), "rule": f.get("rule"), "subject": f.get("subject"),
            "title": f.get("title"), "detail": f.get("detail"), "evidence": f.get("evidence"),
            "serious": bool(f.get("serious")), "chat": f.get("chat"), "commit": f.get("commit"),
            "file": f.get("file"), "at": f.get("at"),
            "generated": payload["generated"],
        })
    for c in (payload.get("chats") or {}).get("chats") or []:
        # T-152: a chat started from the HQ launcher carries the id of the row the page seeded
        # (chat_register --adopt, column hq_row). Writing the registration AT THAT ID overwrites
        # the seed rather than adding a second document, which is what made the "who is working on
        # what" band overstate the live chats - nothing linked the row HQ seeded to the row the
        # chat registered, because the chat picks its own name. Measured 2026-11-06: 5 unresolvable
        # `starting-` rows, one chat seeded three times inside sixteen seconds.
        #
        # AN EMPTY hq_row FALLS BACK TO THE SLUG, and that line is not incidental: a chat started
        # by hand has no seeded row and no hq_row, so writing only at hq_row would give it NO
        # document at all - a worse bug than the one this fixes, and invisible in exactly the same
        # way (Martin 2026-11-06).
        #
        # The seeding stays visible, as a property of the chat rather than a stranded row: hqRow
        # keeps the id, seededBy records that the launcher opened it, and seededAt is recovered
        # from the id itself, which is 'starting-' + Date.now() in base 36.
        seed = (c.get("hq_row") or "").strip()
        at = ""
        if seed.startswith("starting-"):
            try:
                at = datetime.datetime.fromtimestamp(
                    int(seed[len("starting-"):], 36) / 1000, datetime.timezone.utc
                ).strftime("%Y-%m-%dT%H:%M:%SZ")
            except (ValueError, OSError, OverflowError):
                at = ""
        # `if seed else`, NOT `_slug(seed) or ...`: _slug("") returns the placeholder "x", which is
        # TRUTHY, so the or-form never reached the fallback and wrote EVERY hand-started chat to one
        # shared document called "x". Caught 2026-11-06 by asserting the id rather than that a
        # document existed - which is the whole point of the fallback having its own test.
        put("chats", chat_doc_id(c), {
            "hqRow": seed, "seededBy": "the HQ page" if seed else "",
            "seededAt": at,
            "chat": c.get("chat"), "kind": c.get("kind"), "claim": c.get("claim"),
            "mode": c.get("mode"), "link": c.get("link"), "status": c.get("status"),
            "purpose": c.get("purpose"), "outcome": c.get("outcome"),
            "opened": c.get("opened"), "touched": c.get("touched"),
            "registeredBy": c.get("registered_by"),
            "seeded": bool(c.get("registered_by")) and c.get("registered_by") != c.get("chat"),
        })
    # 1.4.0 (J-28): retire each chat's twin. `only_if_exists`: the pass cannot see the store, a twin is
    # usually already gone, and a batch is atomic - so the session drops this op when its `list` of the
    # chats collection does not show the document, and pins it (if_version) when it does.
    for twin in chat_twins(payload):
        ops.append({"op": "delete", "collection": "chats", "doc_id": twin, "only_if_exists": True,
                    "why": "slug twin of a chat whose document lives at its hq_row (J-28)"})
    (DB_DIR / "ops.json").write_text(json.dumps(ops, indent=2) + "\n", encoding="utf-8")
    return ops


def check() -> int:
    """Gate: cheap by construction. It must NOT re-run the 134 task checks - task_lint's own section
    has just done that - so this asks only whether the pieces the page needs are there."""
    state, why = doc_lock.store_state()
    if state == "ABSENT":
        print(f"  hq_snapshot: SKIP — {why}")
        return 0
    notes = []
    if not GATE_SUMMARY.exists():
        notes.append(f"no {GATE_SUMMARY.name} yet (check_all 1.34.0 writes it; this run will)")
    if not HISTORY.exists():
        notes.append("no history yet: the first snapshot writes working/hq_history.json")
    else:
        runs = history()
        if runs:
            last = runs[-1].get("at", "")
            notes.append(f"{len(runs)} run(s) in history, last {last}")
    print("  hq_snapshot: OK" + (f" — {'; '.join(notes)}" if notes else ""))
    return 0


def _selftest() -> int:
    import tempfile
    ok = True

    def check_(label: str, cond: bool, detail: str = "") -> None:
        nonlocal ok
        if not cond:
            ok = False
            print(f"  FAIL  {label}" + (f"\n        {detail.strip()[:500]}" if detail else ""))

    def run(args, tree, **env_extra):
        env = dict(os.environ, NRG_REPO_ROOT=str(tree))
        for k in ("NRG_CHAT", "NRG_NO_PRIVATE_STORE", "NRG_GATE_SUMMARY"):
            env.pop(k, None)
        env.update({k: v for k, v in env_extra.items() if v is not None})
        p = subprocess.run([sys.executable, str(HERE / "tools/hq_snapshot.py"), *args],
                           capture_output=True, text=True, env=env, cwd=str(HERE))
        return p.returncode, p.stdout + p.stderr

    with tempfile.TemporaryDirectory() as td:
        T = pathlib.Path(td)

        # 1. No private store: nothing is written, and the payload does not claim it can report.
        t1 = doc_lock._mktree(T / "public_only", private=False, lock=None)
        rc, out = run(["--no-tasks"], t1)
        check_("1a no store: refuses to write", rc == 1, out)
        check_("1b no store: says what it cannot see", "not present" in out.lower(), out)
        check_("1c no store: no payload written", not (t1 / "scratch/hq/payload.json").exists(), out)
        check_("1d no store: no history written", not (t1 / "working/hq_history.json").exists(), out)
        rc, out = run(["--check"], t1)
        check_("1e no store: the gate skips rather than passing green", rc == 0 and "SKIP" in out, out)

        # 2. With the store: a payload, and a history that grows by one per run.
        t2 = doc_lock._mktree(T / "both", private=True, lock={"holder": None, "claims": {}})
        (t2 / "scratch").mkdir(exist_ok=True)
        (t2 / "scratch/check_all_summary.json").write_text(json.dumps({
            "generated": now(), "verdict": "FAIL", "host": "test",
            "sections": [{"index": 1, "key": "01 mirrors", "section": "mirrors", "verdict": "OK",
                          "seconds": 2},
                         {"index": 2, "key": "02 tasks", "section": "tasks", "verdict": "FAIL",
                          "seconds": 9}]}), encoding="utf-8")
        rc, out = run(["--no-tasks"], t2)
        check_("2a with the store: a payload is written", rc == 0
               and (t2 / "scratch/hq/payload.json").exists(), out)
        pay = json.loads((t2 / "scratch/hq/payload.json").read_text())
        check_("2b it carries the gate's sections", len(pay["gate"]["sections"]) == 2, str(pay["gate"])[:200])
        check_("2c and can_report is true", pay["can_report"] is True, str(pay)[:200])
        check_("2d the first run has no newly-red (nothing to compare)", pay["gate_newly_red"] == [],
               str(pay["gate_newly_red"]))
        check_("2d1 no Drive manifest: drive_sync says so, not ahead",
               pay["drive_sync"].get("present") is False, str(pay["drive_sync"]))
        h1 = json.loads((t2 / "working/hq_history.json").read_text())["runs"]
        check_("2e history has one run", len(h1) == 1, str(h1)[:200])

        # 3. Newly red: the SECOND run sees a section that passed before and fails now.
        (t2 / "scratch/check_all_summary.json").write_text(json.dumps({
            "generated": now(), "verdict": "FAIL", "host": "test",
            "sections": [{"index": 1, "key": "01 mirrors", "section": "mirrors", "verdict": "FAIL",
                          "seconds": 2},
                         {"index": 2, "key": "02 tasks", "section": "tasks", "verdict": "FAIL",
                          "seconds": 9}]}), encoding="utf-8")
        rc, out = run(["--no-tasks"], t2)
        pay = json.loads((t2 / "scratch/hq/payload.json").read_text())
        check_("3a mirrors is flagged newly red", pay["gate_newly_red"] == ["01 mirrors"],
               str(pay["gate_newly_red"]))
        check_("3b tasks, red in both runs, is NOT flagged", "02 tasks" not in pay["gate_newly_red"],
               str(pay["gate_newly_red"]))
        check_("3c history has two runs",
               len(json.loads((t2 / "working/hq_history.json").read_text())["runs"]) == 2, "")

        # 4. --no-history leaves the record alone (so a test or a bridge run cannot pollute it).
        rc, out = run(["--no-tasks", "--no-history"], t2)
        check_("4a --no-history does not append",
               len(json.loads((t2 / "working/hq_history.json").read_text())["runs"]) == 2, out)

        # 5. The trend reads a number as a number and a word as a word.
        runs = [{"tasks": {"T-1": {"got": "9"}, "T-2": {"got": "ok"}, "T-3": {"got": "2"}}}]
        check_("5a a falling number is closer", trend("T-1", "4", runs) == "closer")
        check_("5b a rising number is further", trend("T-3", "7", runs) == "further")
        check_("5c the same value is unchanged", trend("T-2", "ok", runs) == "unchanged")
        check_("5d a word that moved is 'changed', never 'closer'", trend("T-2", "no", runs) == "changed")
        check_("5e a task with no history is new", trend("T-9", "1", runs) == "new")

        # 6. An EMPTY owed marker is a stray file, not an owed republish (the board_artifact bug of
        #    2026-11-04: unlink raised, the fallback wrote "", and --check then claimed it was owed).
        t6 = doc_lock._mktree(T / "owed", private=True, lock={"holder": None, "claims": {}})
        (t6 / "working/.hq_publish_owed").write_text("", encoding="utf-8")
        rc, out = run(["--no-tasks"], t6)
        pay = json.loads((t6 / "scratch/hq/payload.json").read_text())
        check_("6a an empty marker is not owed", not any("HQ page" in o["what"] for o in pay["owed"]),
               str(pay["owed"]))
        (t6 / "working/.hq_publish_owed").write_text("a claim was taken", encoding="utf-8")
        rc, out = run(["--no-tasks"], t6)
        pay = json.loads((t6 / "scratch/hq/payload.json").read_text())
        check_("6b a marker with a reason IS owed", any("HQ page" in o["what"] for o in pay["owed"]),
               str(pay["owed"]))

        # 7. (1.4.0, J-28) One document per chat: a chat started by hand is written at its slug; an
        #    adopted (seeded) chat at its hq_row, and its slug twin is retired with a guarded delete;
        #    a slug that is ANOTHER live chat's document is never deleted; the count is carried.
        t7 = doc_lock._mktree(T / "chats", private=True, lock={"holder": None, "claims": {}})
        reg = t7 / "working/chat_register.csv"
        reg.write_text(
            "chat,kind,claim,mode,link,opened,touched,status,purpose,outcome,registered_by,hq_row\n"
            "By hand,tools,tools,cloud,,2026-11-22T10:00:00Z,2026-11-22T10:00:00Z,active,p,,By hand,\n"
            "Pipeline Nov 5,pipeline,pipeline,laptop,,2026-11-05T10:00:00Z,2026-11-06T10:00:00Z,done,p,o,"
            "Pipeline Nov 5,starting-mw46kao7\n", encoding="utf-8")
        rc, out = run(["--no-tasks", "--no-history", "--db-ops"], t7)
        check_("7a with chats: the batch is written", rc == 0
               and (t7 / "scratch/hq/db/ops.json").exists(), out)
        ops7 = json.loads((t7 / "scratch/hq/db/ops.json").read_text()) if rc == 0 else []
        sets = sorted(o["doc_id"] for o in ops7 if o["collection"] == "chats" and o["op"] == "set")
        dels = [o for o in ops7 if o["collection"] == "chats" and o["op"] == "delete"]
        check_("7b a hand-started chat is written at its slug, the adopted one at its hq_row",
               sets == ["By-hand", "starting-mw46kao7"], str(sets))
        check_("7c the adopted chat's slug twin is retired, guarded",
               [(d["doc_id"], d.get("only_if_exists")) for d in dels] == [("Pipeline-Nov-5", True)],
               str(dels))
        seeded = json.loads((t7 / "scratch/hq/db/chats_starting-mw46kao7.json").read_text()) if rc == 0 else {}
        check_("7d the adopted row keeps its seed as a property",
               seeded.get("hqRow") == "starting-mw46kao7" and seeded.get("seededAt", "").startswith("2026-"),
               str(seeded)[:200])
        snap = json.loads((t7 / "scratch/hq/db/meta_snapshot.json").read_text()) if rc == 0 else {}
        check_("7e meta/snapshot carries the count the store should hold", snap.get("chatsRegistered") == 2,
               str(snap.get("chatsRegistered")))
        check_("7f a slug that is another live chat's document is never a twin",
               chat_twins({"chats": {"chats": [{"chat": "A", "hq_row": "s1"},
                                               {"chat": "s2", "hq_row": ""},
                                               {"chat": "Z", "hq_row": "A"}]}}) == ["Z"],
               "A's slug is Z's live document, so only Z's own slug is retired")

        # 8. (1.5.0, J-45) A job that waits on Martin is a card; one that waits on a chat is not.
        def job(jid, status, conds, blocked=None):
            return {"id": jid, "title": f"job {jid}", "status": status, "blocked_by": blocked,
                    "conditions": [{"cond": c, "holds": h, "why": ""} for c, h in conds]}
        ov = {"ok": True, "rows": {}, "claims": {}}
        origin = {"claim_free:doc:report": False, "job_done:J-1": True}        # what GitHub would answer
        at_o = lambda c, _ov: origin.get(c, True)
        jobs8 = [job("J-2", "queued", [("claim_free:doc:report", True), ("job_done:J-1", True)]),   # push frees it
                 job("J-3", "queued", [("held_by_martin", False), ("job_done:J-1", True)]),        # his word
                 job("J-4", "held", [("job_done:J-1", True)]),                                    # held, all hold
                 job("J-5", "queued", [("claim_free:pipeline", False)]),                          # waits on a chat
                 job("J-6", "ready", [("job_done:J-1", True)], blocked="J-9"),                    # blocked: a chat's
                 job("J-7", "queued", [("held_by_martin", False), ("claim_free:x", False)])]      # not only him
        ahead8 = {"public": [], "private": ["abc1234 doc_lock: tools released"]}
        cards = martin_cards(jobs8, ov, ahead8, "2026-12-03T12:00:00Z", at_origin=at_o)
        ids = sorted(c["id"] for c in cards)
        check_("8a push, held_by_martin and held-all-hold each make a card; a chat's wait does not",
               ids == ["auto-push-J-2-abc1234", "auto-unhold-J-3", "auto-unhold-J-4"], str(ids))
        push = next((c for c in cards if c["kind"] == "push"), {})
        check_("8b the push card names the job it frees", push.get("title") == "Push: this starts J-2", str(push))
        check_("8c with origin unreadable, no push card is guessed",
               not [c for c in martin_cards(jobs8, {"ok": False}, ahead8, "t", at_origin=at_o) if c["kind"] == "push"])
        pay8 = {"generated": "2026-12-03T12:00:00Z", "store": "PRESENT", "store_why": "", "can_report": True,
                "digest": "", "queue": {"jobs": [dict(jobs8[0], waits_for="x", start_prompt="")]},
                "chats": {"chats": [{"chat": "Other J-20", "link": "https://claude.ai/code/wrong", "touched": "2"},
                                    {"chat": "Thing", "purpose": "J-2: the job", "link": "https://claude.ai/code/right",
                                     "touched": "1"}]}, "martin": cards}
        # db_ops writes under DB_DIR and clears it first: point it at the temp tree, never at a real batch.
        real_db_dir = globals()["DB_DIR"]
        globals()["DB_DIR"] = T / "db8" / "scratch/hq/db"
        rel = lambda o: T / "db8" / o["file_path"]
        try:
            ops8 = db_ops(pay8, "coordinator", prev_cards=["auto-push-J-2-abc1234", "auto-unhold-J-old"])
        finally:
            globals()["DB_DIR"] = real_db_dir
        jop = next((o for o in ops8 if o["collection"] == "jobs"), {})
        jdoc = json.loads(rel(jop).read_text()) if jop else {}
        check_("8d jobs are MERGED beside the coordinator's fields, never set",
               jop.get("op") == "update" and jop.get("create_if_missing") and "title" not in jdoc
               and "detail" not in jdoc and "link" not in jdoc and jdoc.get("state") == "queued", str(jop) + str(jdoc))
        closes = [o["doc_id"] for o in ops8 if o["collection"] == "items" and o.get("only_if_exists")]
        check_("8d2 chatLink is the chat that names the job (J-2), not J-20's",
               jdoc.get("chatLink") == "https://claude.ai/code/right", str(jdoc.get("chatLink")))
        check_("8e a card the pass no longer makes is closed (update), never deleted",
               closes == ["auto-unhold-J-old"] and not any(o["op"] == "delete" and o["collection"] == "items"
                                                          for o in ops8), str(closes))
        made = [json.loads(rel(o).read_text()) for o in ops8
                if o["collection"] == "items" and not o.get("only_if_exists")]
        check_("8f a card is written without `status`, so a card the coordinator closed stays closed",
               made and all("status" not in d for d in made), str(made)[:300])
        globals()["DB_DIR"] = T / "db8h" / "scratch/hq/db"
        try:
            ops8h = db_ops(pay8, "hq")
        finally:
            globals()["DB_DIR"] = real_db_dir
        check_("8g --target hq keeps the old shape: jobs set, no cards",
               any(o["collection"] == "jobs" and o["op"] == "set" for o in ops8h)
               and not any(o["collection"] == "items" for o in ops8h), str(ops8h)[:300])

        # 9. 1.6.0 drive_sync: documents against the committed Drive manifest.
        import hashlib
        t9 = T / "drive9"
        (t9 / "working").mkdir(parents=True)
        (t9 / "docs/papers").mkdir(parents=True)
        (t9 / "docs/papers/A_v1_1.odt").write_bytes(b"one")
        (t9 / "docs/papers/B_v1_1.odt").write_bytes(b"two-newer")
        (t9 / "docs/papers/C_v1_1.odt").write_bytes(b"three")
        (t9 / "working/DRIVE_MANIFEST.json").write_text(json.dumps({"files": {
            "docs/papers/A_v1_1.odt": hashlib.md5(b"one").hexdigest(),
            "docs/papers/B_v1_1.odt": hashlib.md5(b"two").hexdigest(),
            "docs/papers/D_v1_1.odt": "0" * 32}}), encoding="utf-8")
        real_repo, real_man = REPO, DRIVE_MANIFEST
        globals()["REPO"], globals()["DRIVE_MANIFEST"] = t9, t9 / "working/DRIVE_MANIFEST.json"
        try:
            d9 = drive_sync()
        finally:
            globals()["REPO"], globals()["DRIVE_MANIFEST"] = real_repo, real_man
        check_("9a a changed document is reported", d9.get("differs") == ["docs/papers/B_v1_1.odt"], str(d9))
        check_("9b a document the manifest lacks is reported", d9.get("unlisted") == ["docs/papers/C_v1_1.odt"],
               str(d9))
        check_("9c an absent document is not counted", d9.get("checked") == 2, str(d9))
        check_("9d so the documents are ahead of GitHub", d9.get("ahead") is True, str(d9))

    print("hq_snapshot selftest: " + ("OK" if ok else "FAIL"))
    return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(PAYLOAD))
    ap.add_argument("--no-tasks", action="store_true", help="skip the 1-2 minute task sweep")
    ap.add_argument("--no-history", action="store_true",
                    help="do not append to working/hq_history.json, and do not move the "
                         "audit watermark (the two go together)")
    ap.add_argument("--probe", action="store_true", help="ask each origin whether it has moved")
    ap.add_argument("--db-ops", dest="db_ops", action="store_true",
                    help="also write the ArtifactData batch (scratch/hq/db/, index ops.json)")
    ap.add_argument("--target", choices=TARGETS, default="coordinator",
                    help="1.5.0 (J-45): whose store the batch is for - the coordinator page (default) or the "
                         "old HQ store (its page is a pointer now; kept for a rollback)")
    ap.add_argument("--no-proof", action="store_true",
                    help="skip the proof page's refresh (1.2.0, J-12; --no-tasks skips it too)")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()

    if a.selftest:
        return _selftest()
    if a.check:
        return check()
    if not need_store("take an HQ snapshot"):
        print("  nothing written: a snapshot taken without the private store would invent open tasks\n"
              "  and free claims, and this tool does not report 'all clear' for what it cannot see.")
        return 1

    payload = collect(do_tasks=not a.no_tasks, do_probe=a.probe, do_proof=not a.no_proof)
    out = pathlib.Path(a.out)
    if not out.is_absolute():
        out = REPO / out
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    prev = next((r.get("martin_cards") for r in reversed(history()) if "martin_cards" in r), [])
    ops = db_ops(payload, a.target, prev) if a.db_ops else []
    kept = append_history(run_record(payload)) if not a.no_history else len(history())
    # The audit's watermark moves with the history, and for the same reason: both say "this run
    # happened". --no-history holds both back, so a test or a dry run never advances the window and
    # silently hides a day's conduct from the next pass.
    if not a.no_history and (payload.get("audit") or {}).get("can_report"):
        rule_audit.write_state(payload["audit"])
    if not a.quiet:
        g = payload.get("gate") or {}
        t = payload.get("tasks") or {}
        print(f"  hq_snapshot: {out.relative_to(REPO) if out.is_relative_to(REPO) else out}"
              f"  ({out.stat().st_size:,} bytes)")
        print(f"    {payload['digest']}")
        print(f"    gate {g.get('verdict') or 'not run'}"
              + (f", {g.get('counts', {}).get('failed', 0)} of {g.get('counts', {}).get('sections', 0)}"
                 f" section(s) red" if g.get("present") else f" ({g.get('why','')})"))
        if payload["gate_newly_red"]:
            print(f"    >>> NEWLY RED since the last run: {', '.join(payload['gate_newly_red'])}")
        if t:
            c = t["counts"]
            print(f"    tasks {c['total']}: {c['done']} done, {c['open']} open, {c['broken']} broken")
        pr = payload.get("proof")
        if pr:
            if not pr.get("ran") or pr.get("rc"):
                print(f"    >>> proof page: refresh FAILED ({pr.get('error') or 'exit ' + str(pr.get('rc'))})")
            elif pr["current"]:
                print(f"    proof page: {len(pr['regenerated'])} chapter(s) regenerated in {pr['seconds']} s;"
                      f" the published artifact is current ({pr['published_version']})")
            else:
                print(f"    proof page: {len(pr['regenerated'])} chapter(s) regenerated in {pr['seconds']} s;"
                      f" BEHIND - republish {pr['publish']['page']} + proof_chapters.json to"
                      f" {pr['artifact_url'] or 'the proof artifact (no working/.proof_artifact.json)'},"
                      f" then {pr['publish']['then']}  (HQ_DAILY_PASS.md step 7b)")
        for c in payload.get("martin") or []:
            print(f"    >>> NEEDS MARTIN: {c['title']}  (card items/{c['id']})")
        if not (payload.get("origin_view") or {}).get("ok", True):
            print(f"    push cards: not made - {(payload.get('origin_view') or {}).get('why')}")
        if ops:
            url = target_url(a.target)
            print(f"    {len(ops)} document(s) for the {a.target} page's store: scratch/hq/db/ops.json")
            print(f"      write them to {url or '(no URL recorded in working/.hq_artifact.json)'}")
            if any(o.get("create_if_missing") for o in ops):
                print("      (meta/links is an update with create_if_missing: an update to a "
                      "document that\n       does not exist is refused, and a batch is atomic)")
        au = payload.get("audit") or {}
        if au.get("can_report"):
            ac = au.get("counts") or {}
            print(f"    findings {ac.get('total', 0)}: {ac.get('serious', 0)} serious,"
                  f" {ac.get('suppressed', 0)} suppressed"
                  f"  (window {(au.get('window') or {}).get('commits', 0)} commit(s))")
            for f in (au.get("findings") or []):
                if f.get("serious"):
                    print(f"      >>> SERIOUS [{f['rule']}] {f['title']}")
        elif au:
            print(f"    findings: CANNOT AUDIT — {au.get('why_nothing', '')}")
        print(f"    queue {len(payload['queue'].get('jobs') or [])} job(s);"
              f" chats {len(payload['chats'].get('chats') or [])};"
              f" owed {len(payload['owed'])};  history {kept} run(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
