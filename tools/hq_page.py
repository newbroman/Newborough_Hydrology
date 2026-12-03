#!/usr/bin/env python3
"""hq_page — NRG HQ's page, which since 2.0.0 is a POINTER to the coordinator page (D-301, D-367; J-45).

Martin, 2026-12-03, in the coordinator chat: "the coordinator also need the NRG Hq incorporating". HQ's panels -
who holds what, the queue, gates, owed, tasks, findings, dates - now live on the coordinator page
(tools/coordinator/nrg_coordinator.html), which renders them from ITS store; tools/hq_snapshot.py writes that store
(--target coordinator). One page, one db. HQ's URL is not deleted, because dated records link to it: it is
republished as one line pointing at the coordinator page.

THIS SCRIPT CARRIES NO DATA, as before. The pointer's only content is the coordinator page's URL, read at render
time from working/.hq_artifact.json (private) and written into gitignored scratch/hq/index.html.

WHAT --check WATCHES (both pages, advisory in check_all - only a session can publish)
  the HQ pointer      published at this script's shell version            (`url`, `shell_version`)
  the coordinator     published at the version its source carries, in     (`coordinator_url`,
                      <meta name="nrg-coordinator-shell">                  `coordinator_shell`)

Usage
  python3 tools/hq_page.py                                  # render the pointer to scratch/hq/index.html
  python3 tools/hq_page.py --check                          # is either page behind? (exit 1 if so)
  python3 tools/hq_page.py --published URL                  # record the pointer's publish, clear the marker
  python3 tools/hq_page.py --coordinator-published URL      # record the coordinator page's publish
  python3 tools/hq_page.py --url
"""
from __future__ import annotations

__version__ = "2.0.0"  # Hollingham (2026) — 2026-12-03 (J-45; Martin: "the coordinator also need the NRG Hq
#   incorporating"). HQ's shell - the nine bands, the start console and its five briefs - is REMOVED: the panels are
#   on the coordinator page now, rendered from the store hq_snapshot 1.5.0 writes there. This script renders the
#   pointer HQ's URL now shows, and --check watches both pages: the pointer at this version, and the coordinator page
#   at the version its source stamps (<meta name="nrg-coordinator-shell">), recorded by --coordinator-published.
#   The old shell is in git history at 1.8.0 (tools/hq_page.py before J-45).
# "1.8.0"  # Hollingham (2026) — 2026-12-02 (J-35, Martin: "when I work from the nrg hq prompt it
#   opens chats not code sessions"). Every way the page starts work now says it runs in CLAUDE CODE on NRG, not in
#   a claude.ai chat, and goes there: the start console's button opens claude.ai/code (it opened the claude.ai
#   PROJECT, i.e. a chat, from meta/links.project) and its brief's first line says where it must run; each job's
#   start block names Claude Code with a link beside the Copy button; the header gains a "Claude Code" link. The
#   job prompts' own first line comes from tools/job_start_prompt.md (job_queue 1.2.0).
# "1.7.0"  # Hollingham (2026) — 2026-11-24 (T-144). The page carries <meta name="nrg-hq-shell">; --live FILE
#   records the version a LIVE copy carries (saved by a session with Artifact read), and --check believes it over
#   the local record, so a page AHEAD of the repo reads as ahead, not as current.
# "1.6.0"  # Hollingham (2026) — 2026-11-22 (J-28; Martin's ruling on the brief's open
#   question: option 3, "stop seeding"). The start console NO LONGER WRITES A ROW to the chats store. Every
#   press of "Copy brief and open the project" used to seed `chats/starting-<base36>`, and a press that never
#   became a chat left that row behind with nothing to collect it: 9 seeded rows on 2026-11-21, 7 of them
#   orphans, 3 identical from one afternoon, pruned by hand. Now a chat's row is created only when a real
#   chat registers (hq_snapshot writes it from working/chat_register.csv), so nothing has to be deleted on a
#   timer and the store stays the size of the register. The brief no longer mints an id or asks for
#   `--adopt`; chat_register keeps the flag for a brief already in someone's clipboard, and hq_snapshot
#   keeps writing the two adopted rows at their seeded ids. "A chat I started has not reported in" is the
#   job queue's to show: it already knows a job was fired and no chat registered against it.
# 1.5.0  # Hollingham (2026) — 2026-11-21 (Martin: "I need to archive chats that are
#   complete. I can't tell which chat I should go back to in the project"). Each of the five briefs now asks
#   the chat to register its own conversation URL (--link), which is the Claude-Session trailer it already
#   puts in every commit. tools/chat_links.py backfilled the rows that had committed; this is what keeps
#   the next one from needing it. Wording only.
# 1.4.0  # Hollingham (2026) — 2026-11-19 (T-219, raised by J-20 against itself).
#   The START CONSOLE's five briefs opened with two add_repo lines each, and the store-absent banner handed
#   out a third - the step the environment makes unnecessary and the auto-mode check refuses in a prompt that
#   is not Martin's own (J-17). They now carry the same setup as a job's prompt: no add_repo, cloud_setup.sh
#   backgrounded with "$PWD" and a tee'd log, the D-143 start, registration BEFORE any claim, the claim and
#   nothing else, and NRG_CHAT in every call - plus, per kind, the ODT rules and the Drive archive before the
#   documents lock is released (document), the throwaway-tree rule (tools), and why both repositories matter
#   even read-only (D-300). Wording only; no data and no db change.
# 1.3.0  # Hollingham (2026) — 2026-11-18 (J-20, Martin: job sessions are started by HIM
#   from the app, so the page has to hand him the prompt). renderJobs() shows each startable job's START
#   PROMPT in a collapsed block with a Copy button, under the line that says how to use it: new session ->
#   environment NRG -> select both repositories -> paste. The prompt is NOT composed here - it comes from
#   the db, where hq_snapshot put the text job_queue composed from tools/job_start_prompt.md, so the page
#   keeps its privacy design (the shell carries no data) and the wording has one home.
#   AND A FIX WORTH ITS OWN LINE: line 62 re-assigned __version__ = "1.1.0" after this one, so the module
#   reported 1.1.0, --check compared the published 1.1.0 against 1.1.0 and read OK, and T-152/T-153's shell
#   changes were never flagged for republish - the published page has been a version behind since
#   2026-11-06. The history lines below are comments now, like every other tool's.
# 1.2.0  # Hollingham (2026) — 2026-11-06 (T-152, T-153, Martin's rulings).
#   T-153: ofRun() filters BOTH findings bands on the snapshot's `generated`, so a superseded finding
#   leaves the band without leaving the store - a read-time filter, never a delete, because pruning a
#   findings store is rewriting a dated record. Fixing only renderNeeds() would have moved the noise
#   into renderNoted(). No-snapshot fallback shows everything rather than a false all-clear.
#   T-152: the launcher mints the seeded row id BEFORE the brief and quotes it, so the new chat's
#   `chat_register register --adopt <id>` overwrites that row instead of opening a second one.
# 1.1.0  # Hollingham (2026) — 2026-11-05 (T-142, Martin's call: "a band of its own").
#   renderNoted() renders the note-level findings rule_audit writes - every finding with serious === false,
#   which renderNeeds() filters out and nothing else read, so they were stored and displayed nowhere.
# 1.0.1  # Hollingham (2026) — 2026-11-05 (D-301, spec NRG_handover_HQ_page_2026-11-05,
#   D1-D9 signed off). First issue: the nine bands, the start console, the job queue band, and a shell that
#   carries no data because it renders from the db.
# 1.0.1  # Hollingham (2026) — 2026-11-05. Martin, 11:59: the page "doesn't render nicely on the mobile
#   claude app — jobs waiting doesn't wrap", and "it says the L14 still has a lock; the L14 isn't editing".
#   (1) Long ids, brief paths and job conditions now wrap on a phone: .cond's text column is minmax(0,1fr)
#   (a bare 1fr has a min-content floor, so one long path widened the column past the screen), list items
#   and flex rows get min-width 0 and overflow-wrap anywhere. (2) The machine-lock card says what the lock
#   means — the machine whose copy of the ODTs is newer than Drive, which since D-299 a bridge chat takes
#   under the L14's name — rather than reading as a laptop in use. (3) The 'fired' job pill had no
#   style; it takes the amber of 'ready'. Rendering only; no data change.

import argparse
import datetime
import html
import json
import os
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parents[1]
REPO = pathlib.Path(os.environ.get("NRG_REPO_ROOT") or HERE).resolve()
sys.path.insert(0, str(HERE / "tools"))

OUT = REPO / "scratch/hq/index.html"              # gitignored
STATE = REPO / "working/.hq_artifact.json"        # private half
OWED = REPO / "working/.hq_publish_owed"
COORD_SRC = HERE / "tools/coordinator/nrg_coordinator.html"


def coordinator_source_version() -> str:
    m = re.search(r'<meta name="nrg-coordinator-shell" content="([0-9.]+)"', COORD_SRC.read_text(encoding="utf-8"))
    return m.group(1) if m else ""


def render() -> str:
    """The pointer. Its one piece of content is the coordinator page's URL, from the private record."""
    url = state().get("coordinator_url") or ""
    if not url.startswith("https://claude.ai/"):
        raise SystemExit("hq_page: no coordinator_url in working/.hq_artifact.json - record it first "
                         "(python3 tools/hq_page.py --coordinator-published URL)")
    u = html.escape(url, quote=True)
    return ("<title>NRG HQ</title>\n"
            f'<meta name="nrg-hq-shell" content="{__version__}">\n'      # 1.7.0 (T-144): read back by --live
            "<style>:root{color-scheme:light dark;--bg:light-dark(#fff,#04140d);--ink:light-dark(#0b0b0b,#eef5f1);"
            "--em:light-dark(#00754b,#7ff0c2)}body{margin:0;background:var(--bg);color:var(--ink);"
            "font:18px/1.5 system-ui,sans-serif}main{max-width:640px;margin:0 auto;padding:40px 16px}"
            "a{color:var(--em);font-weight:600}</style>\n"
            f'<main><h1>NRG HQ has moved</h1><p>HQ is part of the <a href="{u}" target="_blank" rel="noopener">NRG coordinator page</a> now: '
            "what needs you first, then who holds what, the queue, the gates, what is owed, the tasks, the findings "
            "and the dates, from one store.</p></main>\n")


def published_shell_read(path: str) -> str | None:
    """1.7.0 (T-144): the shell version a LIVE page carries, from a copy a session saved with the Artifact
    tool's read action. None when the page predates the stamp (published before 1.7.0)."""
    m = re.search(r'<meta name="nrg-hq-shell" content="([0-9.]+)"', pathlib.Path(path).read_text(encoding="utf-8"))
    return m.group(1) if m else None


def _vkey(v: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", v or "0"))


def state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def owed_why() -> str:
    """An EMPTY marker is a stray file, not an owed republish. board_artifact 1.0.0 got this wrong:
    unlink() raised FileNotFoundError, the fallback wrote "", and --check then reported a republish
    was owed for ever. Measured and fixed 2026-11-04; the same shape is avoided here."""
    if not OWED.exists():
        return ""
    try:
        return OWED.read_text(encoding="utf-8").strip()
    except OSError:
        return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--published", metavar="URL")
    ap.add_argument("--url", action="store_true")
    ap.add_argument("--coordinator-published", metavar="URL",
                    help="2.0.0: record the coordinator page's publish, at the version its source carries")
    ap.add_argument("--live", metavar="FILE", help="a saved copy of the LIVE page (Artifact read): record its shell")
    a = ap.parse_args()

    if a.url:
        print(state().get("url") or "(no HQ page recorded yet)")
        return 0

    if a.live:
        st = state()
        live = published_shell_read(a.live)
        st.update({"live_shell": live or "unstamped", "live_read_at": datetime.datetime.now(datetime.timezone.utc)
                   .strftime("%Y-%m-%dT%H:%M:%SZ")})
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")
        print(f"  recorded: the live page carries shell {live or '(no stamp: published before 1.7.0)'}")
        return 0

    if a.coordinator_published:
        st = state()
        st.update({"coordinator_url": a.coordinator_published, "coordinator_shell": coordinator_source_version(),
                   "coordinator_published_at": datetime.datetime.now(datetime.timezone.utc)
                   .strftime("%Y-%m-%dT%H:%M:%SZ")})
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")
        print(f"  recorded: the coordinator page {a.coordinator_published} at shell {st['coordinator_shell']}")
        return 0

    if a.published:
        st = state()
        st.update({"url": a.published, "published_at": datetime.datetime.now(datetime.timezone.utc)
                   .strftime("%Y-%m-%dT%H:%M:%SZ"), "shell_version": __version__})
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps(st, indent=2) + "\n", encoding="utf-8")
        OWED.unlink(missing_ok=True)
        print(f"  recorded: {a.published}")
        return 0

    if a.check:
        why = owed_why()
        st = state()
        # 2.0.0 (J-45): the coordinator page first - it is the page Martin reads.
        cv = coordinator_source_version()
        if not st.get("coordinator_url"):
            print("  hq_page: no coordinator page recorded - after publishing tools/coordinator/nrg_coordinator.html: "
                  "python3 tools/hq_page.py --coordinator-published <URL>")
            return 1
        if st.get("coordinator_shell") != cv:
            print(f"  hq_page: the coordinator page is published at shell {st.get('coordinator_shell')}, its source is "
                  f"{cv} - republish it ({st['coordinator_url']}), keeping its db and user capabilities, then "
                  "--coordinator-published")
            return 1
        print(f"  hq_page: the coordinator page is current (shell {cv})")
        if not st.get("url"):
            print("  hq_page: the HQ page has not been published yet — publish it as a PRIVATE "
                  "artifact, then: python3 tools/hq_page.py --published <URL>")
            return 0
        # 1.7.0 (T-144): the LIVE page's own stamp, when a session has read it, outranks the record - the record
        # is only what this tree last wrote, and a page published from another clone is invisible to it.
        live = st.get("live_shell")
        if live and live != "unstamped" and _vkey(live) > _vkey(__version__):
            print(f"  hq_page: the LIVE page is AHEAD of this repo (live shell {live}, here {__version__}, read "
                  f"{st.get('live_read_at')}) - pull before anything; republishing from here would go backwards")
            return 1
        if live and live != "unstamped" and _vkey(live) < _vkey(__version__):
            print(f"  hq_page: the live page carries shell {live}, this is {__version__} - republish it ({st['url']})")
            return 1
        if not live or live == "unstamped":
            print("  hq_page: note - the live page's own version is unread"
                  + (" (it predates the stamp)" if live == "unstamped" else "")
                  + "; a session can save it (Artifact read) and run --live FILE")
        if st.get("shell_version") != __version__:
            print(f"  hq_page: the published shell is {st.get('shell_version')}, this is "
                  f"{__version__} — republish it ({st['url']})")
            return 1
        if why:
            print(f"  hq_page: a republish is owed — {why}")
            print(f"           {st['url']}")
            return 1
        print(f"  hq_page: OK — the HQ pointer {st['url']} is current (shell {__version__})")
        return 0

    html_out = render()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html_out, encoding="utf-8")
    print(f"  wrote {OUT}  ({len(html_out):,} bytes)")
    st = state()
    if st.get("url"):
        print(f"  publish it to {st['url']} (the pointer reads nothing), then:")
    else:
        print("  publish it as a PRIVATE artifact (it needs no capabilities: it reads nothing), then:")
    print("    python3 tools/hq_page.py --published <URL>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
