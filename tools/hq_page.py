#!/usr/bin/env python3
"""hq_page — NRG HQ: the landing page for every chat and every piece of code work (D-301).

Martin, 2026-11-05 02:59: "A project management page, a bit like the one I designed for Music of the
Spheres. A landing page for all chats and code work about the project, and it uses an agent to
monitor all the chats to make sure they are behaving and following the rules."

THIS SCRIPT CARRIES NO DATA. That is the whole privacy design.

  The board page (tools/board_artifact.py) bakes the claims into the HTML, so its output must stay
  in gitignored scratch/. This page does not: it renders from the artifact's `db` at view time, so
  the HTML is a shell with no chat name, note or claim in it, and the only private things are the
  db itself (Martin's, private to him) and the recorded URL in working/.hq_artifact.json.

  It also means the page is live. A claim taken at midnight shows at midnight without anyone
  republishing - which is what the board page could not do, and why D7 folds it in here.

ONLY A SESSION CAN WRITE THE DB

  ArtifactData belongs to a conversation, not to a script. So the division is:
    tools/hq_snapshot.py  gathers and computes, and emits the batch of writes
    the session          writes that batch, and publishes this page when the SHELL changes
    this page            renders whatever is in the db
  A take or release leaves working/.hq_publish_owed, and `--check` tells the next session.

  The shell changes rarely; the data changes daily. So most days nothing is republished at all.

THE DB LAYOUT (spec §5, with two deliberate departures)

  meta/snapshot   when, store state, digest, mode, host, history depth
  meta/links      hq, project, both repositories, proof page
  meta/owed       things behind where they should be
  board/current   the work board snapshot (work_board.collect)
  tasks/current   the task register snapshot, each task carrying its 7-run trend
  gate_runs/<at>  one per run: verdict, per-section verdicts, advisory counts, newly red
  jobs/<id>       the job queue, each job with its conditions and which hold
  chats/<id>      the chat register
  findings/<id>   the HQ agent's findings (phase 3)
  dates/<id>      Martin's own dates

  Departure 1: `tasks` and `board` are ONE DOC each, not a collection of 134. The page shows the
  latest snapshot, and 134 document writes a day to say the same thing costs more than it buys.
  Departure 2: there is no `task_history` collection. The history lives in the private repository
  (working/hq_history.json), the trend is computed from it, and each task carries its answer - so
  the db holds the conclusion rather than a second copy of the record.

Usage
  python3 tools/hq_page.py                      # render to scratch/hq/index.html
  python3 tools/hq_page.py --check              # is a republish owed? (exit 1 if so)
  python3 tools/hq_page.py --published URL      # record the publish, clear the marker
  python3 tools/hq_page.py --url
"""
from __future__ import annotations

__version__ = "1.8.0"  # Hollingham (2026) — 2026-12-02 (J-35, Martin: "when I work from the nrg hq prompt it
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

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Spectral:wght@500;600&family=IBM+Plex+Sans:wght@400;500;600&'
         'family=IBM+Plex+Mono:wght@400;500&display=swap">')

# The palette is the ground this project measures: wet sand and marram over a slate ink, with a
# saltmarsh accent. Semantic colour (ok / warn / crit) is kept off the accent, so a flag never
# reads as decoration. Both themes, every token defined on bare :root first.
CSS = """
<style>
/* Layout: a wide column of labelled bands - what needs you, then the work, then the record.
   Two columns above 900px where a band has a natural sidebar; one column on a phone. */
:root {
  --bg: #f4f1e8; --panel: #fbf9f3; --panel-2: #ece7d8; --ink: #1f2420; --ink-2: #5c6358;
  --rule: #d8d1bf; --accent: #2d5c4e; --accent-ink: #f7fbf8; --accent-soft: #dbe7e0;
  --ok: #37704a; --ok-bg: #e2eee4; --warn: #8d5d12; --warn-bg: #f6e9d2;
  --crit: #9d2f23; --crit-bg: #f6e0dc; --quiet-bg: #e8e4d7;
  --display: "Spectral", Georgia, "Times New Roman", serif;
  --body: "IBM Plex Sans", ui-sans-serif, system-ui, sans-serif;
  --mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #12150f; --panel: #1b1f16; --panel-2: #242920; --ink: #e9e7dc; --ink-2: #a5a997;
  --rule: #343a2a; --accent: #7cb7a3; --accent-ink: #0f1510; --accent-soft: #23312b;
  --ok: #7cc08d; --ok-bg: #16281c; --warn: #d6a44f; --warn-bg: #2b2113;
  --crit: #e2887c; --crit-bg: #2e1815; --quiet-bg: #1f2319;
  color-scheme: dark; } }
:root[data-theme="dark"] {
  --bg: #12150f; --panel: #1b1f16; --panel-2: #242920; --ink: #e9e7dc; --ink-2: #a5a997;
  --rule: #343a2a; --accent: #7cb7a3; --accent-ink: #0f1510; --accent-soft: #23312b;
  --ok: #7cc08d; --ok-bg: #16281c; --warn: #d6a44f; --warn-bg: #2b2113;
  --crit: #e2887c; --crit-bg: #2e1815; --quiet-bg: #1f2319;
  color-scheme: dark; }
* { box-sizing: border-box; }
body { background: var(--bg); color: var(--ink); font: 400 16px/1.55 var(--body);
  padding-block: 22px 64px;
  padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px)); }
.wrap { max-width: 1060px; margin: 0 auto; display: grid; gap: 20px; }
h1, h2 { font-family: var(--display); font-weight: 600; margin: 0; text-wrap: balance; }
h1 { font-size: clamp(2rem, 1.5rem + 2.2vw, 3rem); line-height: 1.04; letter-spacing: -0.01em; }
h2 { font-size: 1.32rem; }
h3 { margin: 0; font: 600 0.74rem var(--body); text-transform: uppercase; letter-spacing: 0.09em;
  color: var(--ink-2); }
.eyebrow { font: 500 0.76rem var(--body); letter-spacing: 0.13em; text-transform: uppercase;
  color: var(--accent); }
.sub { color: var(--ink-2); margin: 0.3rem 0 0; max-width: 64ch; }
header { display: flex; justify-content: space-between; align-items: flex-end; gap: 16px;
  flex-wrap: wrap; }
.links { display: flex; gap: 8px; flex-wrap: wrap; }
a.btn, button { font: 500 0.94rem var(--body); color: var(--ink); background: var(--panel);
  border: 1px solid var(--rule); border-radius: 8px; padding: 8px 14px; text-decoration: none;
  cursor: pointer; display: inline-flex; align-items: center; gap: 6px; }
a.btn:hover, button:hover { border-color: var(--accent); }
.primary { background: var(--accent) !important; color: var(--accent-ink) !important;
  border-color: var(--accent) !important; font-weight: 600 !important; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; }
section { background: var(--panel); border: 1px solid var(--rule); border-radius: 12px;
  padding: 17px; display: grid; gap: 13px; min-width: 0; }
section.alert { border-color: var(--crit); border-left-width: 4px; }
.two { display: grid; grid-template-columns: minmax(0, 1.9fr) minmax(0, 1fr); gap: 20px;
  align-items: start; }
@media (max-width: 900px) { .two { grid-template-columns: 1fr; } }
.col { display: grid; gap: 20px; min-width: 0; }
.digest { font: 500 0.92rem var(--mono); background: var(--panel-2); border-left: 3px solid var(--accent);
  padding: 0.65rem 0.8rem; border-radius: 0 5px 5px 0; overflow-wrap: anywhere; }
.banner { background: var(--crit-bg); color: var(--crit); padding: 11px 14px; border-radius: 8px;
  font-size: 0.93rem; }
.banner code { font-family: var(--mono); display: block; margin-top: 4px; }
.cards { display: grid; gap: 11px; grid-template-columns: repeat(auto-fit, minmax(13rem, 1fr)); }
.card { background: var(--panel-2); border: 1px solid var(--rule); border-radius: 9px;
  padding: 11px 13px; min-width: 0; }
.card .big { font: 500 1rem var(--mono); margin-top: 5px; font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere; }
.card .meta { color: var(--ink-2); font-size: 0.8rem; margin-top: 5px; overflow-wrap: anywhere; }
.pill { font: 500 0.72rem var(--mono); padding: 2px 8px; border-radius: 99px; white-space: nowrap; }
.p-ok { background: var(--ok-bg); color: var(--ok); }
.p-warn, .p-active, .p-ready, .p-fired { background: var(--warn-bg); color: var(--warn); }
.p-crit, .p-broken { background: var(--crit-bg); color: var(--crit); }
.p-quiet, .p-parked, .p-starting, .p-queued, .p-done, .p-skip { background: var(--quiet-bg); color: var(--ink-2); }
table { border-collapse: collapse; width: 100%; font-size: 0.88rem; }
.tablewrap { overflow-x: auto; }
th { text-align: left; font: 600 0.69rem var(--body); text-transform: uppercase;
  letter-spacing: 0.08em; color: var(--ink-2); border-bottom: 1px solid var(--rule);
  padding: 4px 10px 4px 0; white-space: nowrap; }
td { padding: 7px 10px 7px 0; border-bottom: 1px solid var(--rule); vertical-align: top;
  min-width: 0; }
td.mono, .mono { font-family: var(--mono); font-variant-numeric: tabular-nums; }
.muted { color: var(--ink-2); font-size: 0.86rem; }
.empty { color: var(--ink-2); border: 1px dashed var(--rule); border-radius: 9px; padding: 15px;
  text-align: center; font-size: 0.92rem; }
ul.plain { list-style: none; margin: 0; padding: 0; display: grid; gap: 9px; }
ul.plain li { display: grid; gap: 2px; min-width: 0; overflow-wrap: anywhere; }
/* 1.0.1: long ids, paths and conditions wrap on a phone instead of pushing the column wide */
.row { min-width: 0; } .row > * { min-width: 0; overflow-wrap: anywhere; }
.mono, .muted { overflow-wrap: anywhere; }
@media (max-width: 520px) { .tablewrap td, .tablewrap th { font-size: 0.82rem; }
  a.btn { padding: 7px 11px; } }
ol.how { margin: 0; padding-left: 1.15em; color: var(--ink-2); font-size: 0.92rem;
  display: grid; gap: 4px; }
label.f { display: grid; gap: 4px; font: 500 0.74rem var(--body); letter-spacing: 0.08em;
  text-transform: uppercase; color: var(--ink-2); }
textarea, input, select { font: 400 1rem var(--body); color: var(--ink); background: var(--bg);
  border: 1px solid var(--rule); border-radius: 8px; padding: 9px 10px; width: 100%;
  text-transform: none; letter-spacing: 0; }
textarea { min-height: 80px; resize: vertical; }
.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chips button { padding: 5px 11px; border-radius: 99px; font-size: 0.87rem; }
.chips button[aria-pressed="true"] { background: var(--accent-soft); border-color: var(--accent); }
.row { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }
.filters { display: flex; gap: 6px; }
.filters button { padding: 4px 10px; font-size: 0.84rem; }
.filters button[aria-pressed="true"] { border-color: var(--accent); color: var(--accent); }
.toolbar { display: flex; justify-content: space-between; align-items: center; gap: 10px;
  flex-wrap: wrap; }
/* J-20: a startable job's prompt, collapsed. white-space: pre-wrap and no inner max-height, so it
   wraps on a phone and the PAGE scrolls rather than a box inside it. */
details.startp > summary { cursor: pointer; color: var(--ink-2); font-size: 0.86rem;
  padding: 3px 0; }
pre.prompt { font: 400 0.78rem/1.5 var(--mono); background: var(--panel-2);
  border: 1px solid var(--rule); border-radius: 8px; padding: 10px; margin: 7px 0 0;
  white-space: pre-wrap; overflow-wrap: anywhere; }
.startp .copied { color: var(--ok); font-size: 0.82rem; }
.cond { font: 400 0.82rem var(--mono); display: grid; grid-template-columns: 1.6rem minmax(0, 1fr); gap: 2px 6px; }
.cond span { min-width: 0; overflow-wrap: anywhere; }
.cond .y { color: var(--ok); } .cond .n { color: var(--warn); }
.trend-closer { color: var(--ok); } .trend-further { color: var(--crit); }
.trend-unchanged, .trend-new, .trend-changed { color: var(--ink-2); }
footer { border-top: 1px solid var(--rule); padding-top: 12px; color: var(--ink-2);
  font-size: 0.8rem; }
footer code { font-family: var(--mono); }
a { color: var(--accent); }
@media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
"""

BODY = """
<div class="wrap">
  <header>
    <div>
      <div class="eyebrow">Newborough Warren &middot; dipwell hydrology</div>
      <h1>NRG HQ</h1>
      <p class="sub">Start a piece of work, see every chat on the project and what it holds, and
        read the state of the tree: the board, the tasks, the gate and the queue.</p>
    </div>
    <nav class="links" aria-label="Places">
      <a class="btn primary" id="lnk-hq" href="#" target="_blank" rel="noopener">Talk to HQ</a>
      <a class="btn" id="lnk-code" href="__CODE_URL__" target="_blank" rel="noopener">Claude Code</a>
      <a class="btn" id="lnk-project" href="#" target="_blank" rel="noopener">Project</a>
      <a class="btn" id="lnk-public" href="https://github.com/newbroman/Newborough_Hydrology"
         target="_blank" rel="noopener">Public repo</a>
      <a class="btn" id="lnk-private" href="https://github.com/newbroman/Newborough_Hydrology_working"
         target="_blank" rel="noopener">Private repo</a>
      <a class="btn" id="lnk-proof" href="#" target="_blank" rel="noopener">Proof page</a>
    </nav>
  </header>

  <div id="banner" class="banner" hidden></div>
  <p class="digest" id="digest">Loading the board&hellip;</p>

  <section class="alert" id="needsSec" aria-labelledby="needsH" hidden>
    <h2 id="needsH">Needs you</h2>
    <div id="needs"></div>
  </section>

  <div class="two">
    <div class="col">
      <section aria-labelledby="startH">
        <h2 id="startH">Start a new session</h2>
        <form id="startForm">
          <div>
            <div class="muted" style="margin-bottom:6px">What kind of work?</div>
            <div class="chips" id="kinds" role="group" aria-label="Kind of work"></div>
          </div>
          <label class="f" for="what" style="margin-top:11px">What do you want it to do?
            <textarea id="what" placeholder="For example: build Script 55 from the water-balance spec, or read Paper M v1_42 for the journal's house style"></textarea>
          </label>
          <div class="row" style="margin-top:11px">
            <button class="primary" type="submit">Copy brief and open Claude Code</button>
            <span class="muted">Paste it into a new <strong>Claude Code</strong> session on the
              <strong>NRG</strong> environment with both repositories selected &mdash; not a claude.ai
              chat, which has no repositories. The brief tells it to register first.</span>
          </div>
          <div id="startMsg" class="muted" hidden></div>
          <label class="f" for="brief" id="briefLab" hidden style="margin-top:9px">The brief (copying did not work &mdash; select it here)
            <textarea id="brief" readonly style="min-height:150px"></textarea>
          </label>
        </form>
      </section>

      <section aria-labelledby="jobsH">
        <h2 id="jobsH">Jobs waiting to fire</h2>
        <div id="jobs"><div class="empty">Loading&hellip;</div></div>
        <p class="muted">A job fires when every condition holds &mdash; on the release that frees
          its claim, or at HQ&rsquo;s next pass. Nothing fires while HQ cannot read the private
          repository. A job that is ready, or fired and not yet picked up, carries the prompt to
          paste into its new session; the wording is <code>tools/job_start_prompt.md</code>.</p>
      </section>

      <section aria-labelledby="chatsH">
        <div class="toolbar">
          <h2 id="chatsH">Chats on the project</h2>
          <div class="filters" id="filters">
            <button data-f="active" aria-pressed="true">Active</button>
            <button data-f="done" aria-pressed="false">Done</button>
            <button data-f="all" aria-pressed="false">All</button>
          </div>
        </div>
        <div id="chats"><div class="empty">Loading&hellip;</div></div>
      </section>

      <section aria-labelledby="tasksH">
        <div class="toolbar">
          <h2 id="tasksH">Tasks</h2>
          <span class="muted" id="taskHead"></span>
        </div>
        <div id="tasks"><div class="empty">Loading&hellip;</div></div>
      </section>
    </div>

    <div class="col">
      <section aria-labelledby="boardH">
        <h2 id="boardH">Work board</h2>
        <div id="board"><div class="empty">Loading&hellip;</div></div>
      </section>

      <section aria-labelledby="gateH">
        <h2 id="gateH">Gate</h2>
        <div id="gate"><div class="empty">Loading&hellip;</div></div>
      </section>

      <section aria-labelledby="notedH" id="notedSec" hidden>
        <h2 id="notedH">Noted &mdash; no action</h2>
        <div id="noted"></div>
      </section>

      <section aria-labelledby="owedH">
        <h2 id="owedH">Coming up and owed</h2>
        <div id="owed"><div class="empty">Loading&hellip;</div></div>
      </section>

      <section aria-labelledby="howH">
        <h2 id="howH">How it works</h2>
        <ol class="how">
          <li>Start every new chat from this page, so it arrives knowing the rules.</li>
          <li>Each chat registers itself before its first claim or commit, and claims what it
            works on. A seeded row is marked: it is not evidence the chat read the rule.</li>
          <li>HQ audits after the fact &mdash; from commits, handovers, the decision log, claims
            and the gate &mdash; and reports. It releases nothing and edits nothing.</li>
          <li>Anything it cannot see, it says it cannot see. It never reports all clear for a
            repository it does not hold.</li>
        </ol>
      </section>
    </div>
  </div>

  <footer>
    <span id="foot">NRG HQ renders live from its own store; nothing here is in the public
      repository.</span>
  </footer>
</div>
"""

# The five kinds of work the console offers (spec §4.2, D2 signed off). Each brief is
# SELF-CONTAINED: the chat that receives it has no memory of this page or of Martin's request.
KIND_BRIEFS = {
    'Pipeline / analysis': ('pipeline', 'pipeline', """Setup: both repositories are attached by this environment — do NOT call add_repo; a session
that asks for one stalls on the auto-mode check (J-17). Run tools/cloud_setup.sh for the Drive
copy of the ODTs and the pinned venv, in the background with its log tee'd, and read the log:

    mkdir -p scratch && nohup bash tools/cloud_setup.sh "$PWD" > scratch/cloud_setup.log 2>&1 &

Pass "$PWD" from the checkout: with no argument it builds a second tree at $HOME/NRG, which is
not the one the environment attached. It takes a few minutes and must not be time-limited.

Then, in this order:
1. Read working/HANDOVER_BOOTSTRAP.md and run python3 tools/session_handover.py (D-143).
2. Register this chat — compulsory, before any claim or commit (D-301):
   python3 tools/chat_register.py register --chat "<a short name>" --kind pipeline --claim pipeline --purpose "<one line>" \\
     --link "<this chat's URL>"
   The link is the Claude-Session URL your harness gives you for commit messages. It is what
   makes this chat clickable on the HQ page, so Martin can find it again to carry on or to
   archive it; without it he is matching names to the sidebar by eye.
3. python3 tools/work_board.py, then take the `pipeline` claim ONLY:
   python3 tools/doc_lock.py take pipeline --chat "<a short name>" --note "<what>"
4. export NRG_CHAT="<the name you registered>" in EVERY shell call."""),
    'Document edit': ('document', 'doc:<family>', """Setup: both repositories are attached by this environment — do NOT call add_repo; a session
that asks for one stalls on the auto-mode check (J-17). Run tools/cloud_setup.sh for the Drive
copy of the ODTs and the pinned venv, in the background with its log tee'd, and read the log:

    mkdir -p scratch && nohup bash tools/cloud_setup.sh "$PWD" > scratch/cloud_setup.log 2>&1 &

Pass "$PWD" from the checkout: with no argument it builds a second tree at $HOME/NRG, which is
not the one the environment attached. It takes a few minutes and must not be time-limited.

Then, in this order:
1. Read working/HANDOVER_BOOTSTRAP.md and run python3 tools/session_handover.py (D-143).
2. Register this chat — compulsory, before any claim or commit (D-301):
   python3 tools/chat_register.py register --chat "<a short name>" --kind document --claim doc:<family> --purpose "<one line>" \\
     --link "<this chat's URL>"
   The link is the Claude-Session URL your harness gives you for commit messages. It is what
   makes this chat clickable on the HQ page, so Martin can find it again to carry on or to
   archive it; without it he is matching names to the sidebar by eye.
3. python3 tools/work_board.py FIRST, and take only the doc: family you are editing. Before any
   ODT edit take the documents lock too: python3 tools/doc_lock.py take --chat "<a short name>"
4. export NRG_CHAT="<the name you registered>" in EVERY shell call.
ODTs are edited only through tools/odt_edit.py, never odfpy, and a document is versioned: edit
Doc_v1_9_46.odt and WRITE Doc_v1_9_47.odt. Read the passage back from the SAVED file through
headless LibreOffice with `txt:Text (encoded):UTF8` — plain `txt:Text` prints Greek as '?'.
Archive the ODTs to Drive (working/nrg_git.sh option 11, or a ship) BEFORE releasing that lock."""),
    'Tools': ('tools', 'tools', """Setup: both repositories are attached by this environment — do NOT call add_repo; a session
that asks for one stalls on the auto-mode check (J-17). Run tools/cloud_setup.sh for the Drive
copy of the ODTs and the pinned venv, in the background with its log tee'd, and read the log:

    mkdir -p scratch && nohup bash tools/cloud_setup.sh "$PWD" > scratch/cloud_setup.log 2>&1 &

Pass "$PWD" from the checkout: with no argument it builds a second tree at $HOME/NRG, which is
not the one the environment attached. It takes a few minutes and must not be time-limited.

Then, in this order:
1. Read working/HANDOVER_BOOTSTRAP.md and run python3 tools/session_handover.py (D-143).
2. Register this chat — compulsory, before any claim or commit (D-301):
   python3 tools/chat_register.py register --chat "<a short name>" --kind tools --claim tools --purpose "<one line>" \\
     --link "<this chat's URL>"
   The link is the Claude-Session URL your harness gives you for commit messages. It is what
   makes this chat clickable on the HQ page, so Martin can find it again to carry on or to
   archive it; without it he is matching names to the sidebar by eye.
3. python3 tools/work_board.py, then take the `tools` claim ONLY:
   python3 tools/doc_lock.py take tools --chat "<a short name>" --note "<what>"
4. export NRG_CHAT="<the name you registered>" in EVERY shell call.
Test in throwaway trees through NRG_REPO_ROOT, never against the real lock or registers."""),
    'Read-only / a question': ('readonly', '', """Setup: both repositories are attached by this environment — do NOT call add_repo; a session
that asks for one stalls on the auto-mode check (J-17). Run tools/cloud_setup.sh for the Drive
copy of the ODTs and the pinned venv, in the background with its log tee'd, and read the log:

    mkdir -p scratch && nohup bash tools/cloud_setup.sh "$PWD" > scratch/cloud_setup.log 2>&1 &

Pass "$PWD" from the checkout: with no argument it builds a second tree at $HOME/NRG, which is
not the one the environment attached. It takes a few minutes and must not be time-limited.

Then, in this order:
1. Read working/HANDOVER_BOOTSTRAP.md and run python3 tools/session_handover.py (D-143).
2. Register this chat — compulsory, before any claim or commit (D-301):
   python3 tools/chat_register.py register --chat "<a short name>" --kind readonly --purpose "<one line>" \\
     --link "<this chat's URL>"
   The link is the Claude-Session URL your harness gives you for commit messages. It is what
   makes this chat clickable on the HQ page, so Martin can find it again to carry on or to
   archive it; without it he is matching names to the sidebar by eye.
3. export NRG_CHAT="<the name you registered>" in EVERY shell call.
TAKE NO CLAIM AND COMMIT NOTHING. Read, measure, and report. If the answer turns out to need a
change, say so and stop: that is a different chat, with a claim. Both repositories matter even
here: without the private one every claim reads UNKNOWN, which is not the same as free (D-300)."""),
    'Fieldwork / data in': ('fieldwork', 'pipeline', """Setup: both repositories are attached by this environment — do NOT call add_repo; a session
that asks for one stalls on the auto-mode check (J-17). Run tools/cloud_setup.sh for the Drive
copy of the ODTs and the pinned venv, in the background with its log tee'd, and read the log:

    mkdir -p scratch && nohup bash tools/cloud_setup.sh "$PWD" > scratch/cloud_setup.log 2>&1 &

Pass "$PWD" from the checkout: with no argument it builds a second tree at $HOME/NRG, which is
not the one the environment attached. It takes a few minutes and must not be time-limited.

Then, in this order:
1. Read working/HANDOVER_BOOTSTRAP.md and run python3 tools/session_handover.py (D-143).
2. Register this chat — compulsory, before any claim or commit (D-301):
   python3 tools/chat_register.py register --chat "<a short name>" --kind fieldwork --claim pipeline --purpose "<one line>" \\
     --link "<this chat's URL>"
   The link is the Claude-Session URL your harness gives you for commit messages. It is what
   makes this chat clickable on the HQ page, so Martin can find it again to carry on or to
   archive it; without it he is matching names to the sidebar by eye.
3. Take `pipeline` before writing anything under data/ or outputs/:
   python3 tools/doc_lock.py take pipeline --chat "<a short name>" --note "<what>"
4. export NRG_CHAT="<the name you registered>" in EVERY shell call.
New readings go in as data, never as an edited output. Third-party data that is not in either
repository goes in the PRIVATE one (CLAUDE.md 4g), and the pipeline run that uses it comes after."""),
}

TAIL = """
<script>
const $ = s => document.querySelector(s);
const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const KINDS = __KINDS__;
const BRIEFS = __BRIEFS__;
const RULES = __RULES__;
const CODE_URL = __CODE_URL_JS__;
const WHERE = __WHERE__;

let kind = Object.keys(KINDS)[0], filter = 'active', db = null, user = null;
let SNAP = {}, LINKS = {}, OWED = {}, BOARD = {}, TASKS = {}, JOBS = [], CHATS = [], FIND = [], GATES = [];
try { const k = localStorage.getItem('nrg.kind'); if (KINDS[k]) kind = k;
      const f = localStorage.getItem('nrg.filter'); if (f) filter = f; } catch (e) {}

function banner(m, code) {
  const b = $('#banner');
  b.innerHTML = m ? esc(m) + (code ? '<code>' + esc(code) + '</code>' : '') : '';
  b.hidden = !m;
}
function pill(txt, cls) { return '<span class="pill p-' + (cls || 'quiet') + '">' + esc(txt) + '</span>'; }
function fmt(ts) {
  if (!ts) return '';
  const d = new Date(ts);
  return isNaN(d) ? String(ts) : d.toLocaleString('en-GB',
    { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
}

/* ── the store line comes first, because what the rest is worth depends on it (D-300) ───── */
function renderDigest() {
  const s = SNAP || {};
  if (s.store === 'ABSENT') {
    banner('HQ could not read the private repository when it last ran, so the claims and the queue '
         + 'below are UNKNOWN, not free, and nothing fired. ' + (s.storeWhy || ''),
           'Start the session in the NRG environment, which attaches both '
         + 'repositories; run tools/cloud_setup.sh, then the HQ pass again.');
  } else if (!s.generated) {
    banner('No snapshot yet. Run the HQ pass in a session with both repositories attached.');
  } else { banner(''); }
  $('#digest').textContent = (s.digest || 'No board snapshot yet.')
    + (s.generated ? '   ·   as of ' + fmt(s.generated) + (s.mode ? ' (' + s.mode + ')' : '') : '');
  $('#foot').textContent = 'NRG HQ renders live from its own store; nothing here is in the public '
    + 'repository.' + (s.historyRuns ? '  ' + s.historyRuns + ' run(s) of history.' : '');
}

/* ── T-153: a finding belongs to the run that wrote it ───────────────────────────────────────
   Both bands below render the WHOLE findings collection filtered only on `serious`, and db_ops
   only ever set()s - it deletes from neither. A finding id keyed by timestamp (gate-verdict:<at>)
   therefore adds a row every run and no row is ever retired, so superseded verdicts sat in
   "Needs you" beside current ones, distinguishable only by reading each row's `at`. Measured
   2026-11-06: the store held a 3-red verdict and newly-red rows for sections 20 and 42 after
   both had gone green.

   Martin's ruling 2026-11-06: filter at READ time on the snapshot's `generated`, and do NOT
   prune in db_ops. A delete is irreversible and throws away the history working/hq_history.json
   exists to carry, and - the deciding reason - PRUNING A FINDINGS STORE IS REWRITING A DATED
   RECORD, which this project forbids outright. A read-time filter is reversible, leaves the
   store whole, and goes in where both bands already read, so ONE helper covers both. Fixing
   only "Needs you" would have moved the noise into "Noted" (T-142), not removed it.

   The no-snapshot fallback is deliberate: before meta/snapshot arrives, SNAP.generated is
   undefined and filtering on it would empty BOTH bands, which reads as "nothing needs you" -
   a false all-clear, the one failure mode worse than the noise. */
function ofRun(pred) {
  const rows = FIND.filter(pred);
  const g = SNAP.generated;
  if (!g) return { rows: rows, hidden: 0 };
  const live = rows.filter(f => f.generated === g);
  return { rows: live, hidden: rows.length - live.length };
}
function olderLine(n) {
  return n ? '<div class="meta">' + n + ' finding(s) from earlier runs are not shown; they stay '
    + 'in the store and in the private history.</div>' : '';
}

/* ── needs you ───────────────────────────────────────────────────────────────────────────── */
function renderNeeds() {
  const got = ofRun(f => f.serious !== false);
  const rows = got.rows;
  const red = (SNAP.gateNewlyRed || []);
  const has = rows.length || red.length;
  $('#needsSec').hidden = !has;
  if (!has) return;
  let h = '';
  if (red.length) h += '<div class="card"><h3>newly red</h3><div class="big">' + esc(red.join(', '))
    + '</div><div class="meta">these gate sections passed on the previous run</div></div>';
  h += '<ul class="plain">' + rows.map(f =>
    '<li><strong>' + esc(f.title || f.rule || 'finding') + '</strong>'
    + (f.chat ? ' ' + pill(f.chat, 'warn') : '')
    + '<span class="muted">' + esc(f.detail || '') + '</span>'
    + (f.evidence ? '<span class="mono muted">' + esc(f.evidence) + '</span>' : '')
    + '</li>').join('') + '</ul>' + olderLine(got.hidden);
  $('#needs').innerHTML = h;
}

/* ── noted: the findings that do NOT need him (T-142) ────────────────────────────────────── */
/* rule_audit writes every finding to the store, serious or not. Until now renderNeeds() was the
   only reader and it filtered `f.serious !== false`, so the note-level half - a dozen or more on
   the day it landed - was stored and displayed nowhere, while spec §7 says it waits on the page.
   Martin's call, 2026-11-05: a band of its own. Deliberately NOT a sub-list under "Needs you":
   that band means something needs him, and a note does not. */
function renderNoted() {
  const got = ofRun(f => f.serious === false);   /* T-153: the same run filter as "Needs you" */
  const rows = got.rows;
  $('#notedSec').hidden = !rows.length;
  if (!rows.length) return;
  $('#noted').innerHTML = '<ul class="plain">' + rows.map(f =>
    '<li><strong>' + esc(f.title || f.rule || 'finding') + '</strong>'
    + (f.chat ? ' ' + pill(f.chat, 'quiet') : '')
    + '<span class="muted">' + esc(f.detail || '') + '</span>'
    + (f.evidence ? '<span class="mono muted">' + esc(f.evidence) + '</span>' : '')
    + '</li>').join('') + '</ul>' + olderLine(got.hidden);
}

/* ── a job's start prompt (J-20) ──────────────────────────────────────────────────────────────
   Martin starts these sessions himself: new session -> environment NRG -> paste. The text is
   hq_snapshot's, composed by job_queue from tools/job_start_prompt.md; the page only shows it.
   The <pre> is the single source for the copy, so what is copied is exactly what is on screen. */
function startBlock(j) {
  const p = j.startPrompt || '';
  if (!p) return '';
  const id = 'pp-' + String(j.id).replace(/[^A-Za-z0-9_-]/g, '-');
  return '<div class="muted" style="margin-top:5px">Ready to start: <a href="' + CODE_URL
    + '" target="_blank" rel="noopener"><strong>Claude Code</strong></a> (not a claude.ai chat) &rarr; '
    + 'new session &rarr; environment <strong>NRG</strong> &rarr; select both repositories &rarr; paste.</div>'
    + '<details class="startp"><summary>start prompt (' + p.split('\\n').length
    + ' lines)</summary>'
    + '<div class="row" style="margin-top:6px"><button type="button" data-copy="' + id + '">'
    + 'Copy start prompt</button><span class="muted" data-said="' + id + '"></span></div>'
    + '<pre class="prompt" id="' + id + '">' + esc(p) + '</pre></details>';
}

/* Copy, with a fallback that SELECTS the text: clipboard writes are refused without a secure
   context or a user gesture the browser trusts, and a button that silently does nothing is worse
   than one that hands you the selection. Same shape as the start console's fallback. */
async function copyPrompt(id, said) {
  const pre = document.getElementById(id);
  if (!pre) return;
  let done = false;
  try { await navigator.clipboard.writeText(pre.textContent); done = true; } catch (_) {}
  if (!done) {
    try {
      const r = document.createRange(); r.selectNodeContents(pre);
      const sel = window.getSelection(); sel.removeAllRanges(); sel.addRange(r);
    } catch (_) {}
  }
  if (said) {
    said.textContent = done ? 'Copied. Paste it into a new Claude Code session on NRG.'
                            : 'Selected — press copy on your keyboard or tap Copy.';
    said.className = done ? 'copied' : 'muted';
  }
}

/* ── the job queue, condition by condition ───────────────────────────────────────────────── */
function renderJobs() {
  if (!JOBS.length) { $('#jobs').innerHTML = '<div class="empty">The queue is empty.</div>'; return; }
  const order = { ready: 0, queued: 1, fired: 2, held: 3, done: 4 };
  $('#jobs').innerHTML = '<ul class="plain">' + [...JOBS]
    .sort((a, b) => (order[a.status] ?? 9) - (order[b.status] ?? 9) || String(a.id).localeCompare(b.id))
    .map(j => {
      const ready = j.allHold && (j.status === 'queued' || j.status === 'ready');
      return '<li><div class="row"><span class="mono">' + esc(j.id) + '</span> '
        + pill(ready ? 'ready' : (j.status || '?'), ready ? 'ready' : (j.status || 'quiet'))
        + ' <strong>' + esc(j.title || '') + '</strong></div>'
        + '<span class="muted mono">' + esc(j.claim || 'no claim') + ' · ' + esc(j.target || '')
        + ' · ' + esc(j.brief || '') + '</span>'
        + (j.conditions && j.conditions.length ? '<div class="cond">' + j.conditions.map(c =>
            '<span class="' + (c.holds ? 'y' : 'n') + '">' + (c.holds ? 'yes' : 'no') + '</span>'
            + '<span>' + esc(c.cond) + ' &mdash; ' + esc(c.why) + '</span>').join('') + '</div>' : '')
        + (j.blockedBy ? '<span class="muted">blocked: ' + esc(j.blockedBy)
            + ' is active for the same claim</span>' : '')
        + (j.firedAt ? '<span class="muted">fired ' + fmt(j.firedAt) + ' by ' + esc(j.firedBy || '')
            + '</span>' : '')
        + startBlock(j)
        + '</li>'; }).join('') + '</ul>';
}

/* ── chats ───────────────────────────────────────────────────────────────────────────────── */
function renderChats() {
  let rows = [...CHATS];
  if (filter === 'active') rows = rows.filter(r => r.status !== 'done');
  if (filter === 'done') rows = rows.filter(r => r.status === 'done');
  rows.sort((a, b) => String(b.touched || '').localeCompare(String(a.touched || '')));
  if (!rows.length) {
    $('#chats').innerHTML = '<div class="empty">' + (CHATS.length ? 'No chats in this view.'
      : 'No chats registered yet.') + '</div>';
    return;
  }
  $('#chats').innerHTML = '<div class="tablewrap"><table><thead><tr><th>chat</th><th>kind</th>'
    + '<th>claim</th><th>where</th><th>last seen</th></tr></thead><tbody>'
    + rows.map(r => '<tr><td><strong>' + (r.link
          ? '<a href="' + esc(r.link) + '" target="_blank" rel="noopener">' + esc(r.chat) + '</a>'
          : esc(r.chat)) + '</strong> ' + pill(r.status || '?', r.status || 'quiet')
        + (r.seeded ? ' <span class="muted">seeded</span>' : '')
        + '<div class="muted">' + esc(r.purpose || '')
        + (r.outcome ? ' &rarr; ' + esc(r.outcome) : '') + '</div></td>'
        + '<td>' + esc(r.kind || '') + '</td><td class="mono">' + esc(r.claim || '-') + '</td>'
        + '<td>' + esc(r.mode || '') + '</td><td class="mono">' + fmt(r.touched) + '</td></tr>').join('')
    + '</tbody></table></div>';
}

/* ── tasks: open first, each with what it wants and where it is going (D6) ──────────────── */
function renderTasks() {
  const t = TASKS || {};
  const all = t.tasks || [];
  if (!all.length) { $('#tasks').innerHTML = '<div class="empty">No task snapshot yet.</div>'; return; }
  const c = t.counts || {};
  $('#taskHead').textContent = (c.total || 0) + ' tasks · ' + (c.open || 0) + ' open · '
    + (c.done || 0) + ' done' + (c.broken ? ' · ' + c.broken + ' BROKEN' : '')
    + (c.skipped ? ' · ' + c.skipped + ' skipped' : '');
  const by = s => all.filter(x => x.status === s);
  const line = x => '<tr><td class="mono">' + esc(x.id) + '</td><td><strong>' + esc(x.title || '')
    + '</strong>' + (x.implements ? '<div class="muted">' + esc(x.implements) + '</div>' : '')
    + '</td><td class="mono">' + esc(x.got || '') + (x.want !== undefined && x.want !== ''
        ? ' <span class="muted">want ' + esc(x.want) + '</span>' : '') + '</td>'
    + '<td class="mono">' + esc(x.claim || '-') + '</td>'
    + '<td class="trend-' + esc(x.trend || 'new') + '">' + esc(x.trend || '') + '</td>'
    + '<td class="mono muted">' + esc(x.opened || '') + '</td></tr>';
  let h = '';
  for (const [label, rows, cls] of [['broken', by('BROKEN'), 'broken'], ['open', by('OPEN'), 'warn'],
                                    ['skipped', by('SKIP'), 'skip']]) {
    if (!rows.length) continue;
    h += '<h3 style="margin-top:9px">' + rows.length + ' ' + label + '</h3>'
      + '<div class="tablewrap"><table><thead><tr><th>id</th><th>task</th><th>now</th>'
      + '<th>claim</th><th>trend</th><th>opened</th></tr></thead><tbody>'
      + rows.sort((a, b) => String(a.id).localeCompare(b.id)).map(line).join('')
      + '</tbody></table></div>';
  }
  const done = by('DONE');
  if (done.length) h += '<details><summary class="muted">' + done.length
    + ' done (kept as regression guards)</summary><div class="tablewrap"><table><tbody>'
    + done.sort((a, b) => String(a.id).localeCompare(b.id)).map(x =>
        '<tr><td class="mono">' + esc(x.id) + '</td><td>' + esc(x.title || '') + '</td></tr>').join('')
    + '</tbody></table></div></details>';
  $('#tasks').innerHTML = h || '<div class="empty">Nothing outstanding.</div>';
}

/* ── the work board (D7: this replaces the separate board page) ──────────────────────────── */
function renderBoard() {
  const b = BOARD || {};
  if (!b.generated && !b.claims) { $('#board').innerHTML = '<div class="empty">No board snapshot yet.</div>'; return; }
  let h = '<div class="cards">' + (b.repos || []).map(r =>
    '<div class="card"><h3>' + esc(r.name) + ' ' + (r.present
        ? pill(r.behind || r.ahead ? (r.ahead || 0) + '/' + (r.behind || 0) : 'level',
               r.behind || r.ahead ? 'warn' : 'ok')
        : pill('absent', 'crit')) + '</h3>'
    + '<div class="big">' + esc(r.head || '?') + ' on ' + esc(r.branch || '?') + '</div>'
    + '<div class="meta">' + esc(r.holds || '')
    + (r.origin_moved ? '<br>origin has moved &mdash; fetch' : '')
    + (r.last_fetch ? '<br>fetched ' + esc(r.last_fetch) : '') + '</div></div>').join('') + '</div>';

  const ml = b.machine_lock || {};
  // 1.0.1: the holder is a MACHINE, and since D-299 a chat working through the bridge takes it under
  // the L14's name - so "held by the L14" reads as "the laptop is editing" when it means "the L14's copy
  // of the ODTs is the current one". Say what it means, and who took it.
  h += '<div class="card"><h3>documents &mdash; machine lock</h3><div class="big">'
    + esc(ml.unknown ? 'UNKNOWN' : (ml.holder ? 'current copy: ' + ml.holder : 'free')) + '</div><div class="meta">'
    + esc(ml.unknown ? 'the lock cannot be read from the session that ran HQ'
          : (ml.holder ? 'since ' + fmt(ml.since) + (ml.note ? ' — ' + ml.note : '')
             : 'take it before editing any ODT'))
    + (ml.holder && !ml.unknown ? '<br>This names the machine whose copy of the ODTs is the working copy, '
        + 'not a machine in use: a chat editing documents through the bridge takes it under the L14’s '
        + 'name (D-299). It clears when that chat archives to Drive and releases it.' : '')
    + '</div></div>';

  const cl = b.claims || {};
  const held = Object.entries(cl).filter(([, v]) => v && v !== 'UNKNOWN');
  const unk = Object.keys(cl).filter(k => cl[k] === 'UNKNOWN');
  const free = Object.keys(cl).filter(k => !cl[k]);
  if (held.length) h += '<div class="tablewrap"><table><thead><tr><th>claim</th><th>chat</th>'
    + '<th>last activity</th></tr></thead><tbody>' + held.map(([k, v]) => {
      const st = (b.stale || {})[k] || {};
      return '<tr><td class="mono">' + esc(k) + '</td><td>' + esc(v.chat || '')
        + (st.flag ? ' ' + pill(st.flag, st.flag === 'ABANDONED' ? 'crit' : 'warn') : '')
        + '<div class="muted">' + esc(v.note || '') + '</div></td>'
        + '<td class="mono">' + fmt(v.touched || v.since) + '</td></tr>'; }).join('')
    + '</tbody></table></div>';
  if (unk.length) h += '<p class="muted mono">UNKNOWN (no private store): ' + esc(unk.join(', ')) + '</p>';
  if (free.length) h += '<p class="muted mono">free: ' + esc(free.join(', ')) + '</p>';

  const ch = b.changes || {};
  const keys = Object.keys(ch);
  if (keys.length) h += '<h3 style="margin-top:9px">uncommitted in the tree</h3><ul class="plain">'
    + keys.map(k => '<li><span class="mono">' + esc(k) + '</span> <span class="muted">'
        + ch[k].length + ' file(s)</span></li>').join('') + '</ul>';
  const s = b.ship || {};
  if (s.id) h += '<p class="muted">last ship request <span class="mono">' + esc(s.id) + '</span>: '
    + esc(s.state || '') + (s.ship_line ? ' &mdash; ' + esc(s.ship_line) : '') + '</p>';
  $('#board').innerHTML = h;
}

/* ── the gate, section by section ─────────────────────────────────────────────────────────── */
function renderGate() {
  const g = GATES[0];
  if (!g) { $('#gate').innerHTML = '<div class="empty">No gate run recorded yet.</div>'; return; }
  const red = (g.sections || []).filter(s => s.verdict !== 'OK');
  const newly = new Set(g.newlyRed || []);
  let h = '<div class="card"><h3>' + esc(g.verdict === 'OK' ? 'check_all: OK' : 'check_all: FAIL')
    + '</h3><div class="big">' + (g.sections || []).length + ' sections, ' + red.length
    + ' red</div><div class="meta">' + fmt(g.at) + (g.host ? ' on ' + esc(g.host) : '') + '</div></div>';
  if (red.length) h += '<ul class="plain">' + red.map(s =>
    '<li><span class="mono">' + esc(s.section) + '</span> ' + pill('FAIL', 'crit')
    + (newly.has(s.key) ? ' ' + pill('newly red', 'crit') : '') + '</li>').join('') + '</ul>';
  h += '<details><summary class="muted">every section</summary><div class="tablewrap"><table><tbody>'
    + (g.sections || []).map(s => '<tr><td class="mono">' + esc(s.section) + '</td><td>'
        + pill(s.verdict, s.verdict === 'OK' ? 'ok' : 'crit') + '</td>'
        + '<td class="mono muted">' + (s.seconds || 0) + 's</td></tr>').join('')
    + '</tbody></table></div></details>';
  const adv = g.advisory || [];
  if (adv.length) h += '<details><summary class="muted">' + adv.length
    + ' advisory count(s) &mdash; outstanding work no gate fails on</summary><ul class="plain">'
    + adv.map(a => '<li><span class="mono">' + esc(a.section) + '</span> <span class="muted">'
        + esc(a.line) + '</span></li>').join('') + '</ul></details>';
  $('#gate').innerHTML = h;
}

/* ── owed, and Martin's own dates ─────────────────────────────────────────────────────────── */
function renderOwed() {
  const rows = (OWED.items || []);
  const dates = (OWED.dates || []);
  if (!rows.length && !dates.length) {
    $('#owed').innerHTML = '<div class="empty">Nothing owed.</div>'; return;
  }
  let h = '';
  if (rows.length) h += '<ul class="plain">' + rows.map(o =>
    '<li><strong>' + esc(o.what) + '</strong>'
    + (o.do ? '<span class="muted mono">' + esc(o.do) + '</span>' : '')
    + '</li>').join('') + '</ul>';
  if (dates.length) h += '<h3 style="margin-top:9px">dates</h3><ul class="plain">'
    + dates.sort((a, b) => String(a.date).localeCompare(String(b.date))).map(d =>
        '<li><span class="mono">' + esc(d.date) + '</span> ' + esc(d.what || '') + '</li>').join('')
    + '</ul>';
  $('#owed').innerHTML = h;
}

/* ── the start console ───────────────────────────────────────────────────────────────────── */
function renderKinds() {
  $('#kinds').innerHTML = Object.keys(KINDS).map(k =>
    '<button type="button" aria-pressed="' + (k === kind) + '" data-k="' + esc(k) + '">'
    + esc(k) + '</button>').join('');
}
function renderFilters() {
  document.querySelectorAll('#filters button').forEach(b =>
    b.setAttribute('aria-pressed', String(b.dataset.f === filter)));
}
/* 1.6.0 (J-28, Martin's ruling): the launcher writes NOTHING to the store. The chat's row appears
   when the chat registers itself and the HQ pass carries the register into the store, so a press
   that never becomes a chat leaves nothing behind. Before this, every press seeded a
   `starting-<id>` row and the brief asked for --adopt <id> (T-152); orphans were pruned by hand. */
function makeBrief(what) {
  return WHERE + '\\n\\nNew NRG session: ' + kind + '.\\n\\n' + what.trim() + '\\n\\n' + BRIEFS[kind] + '\\n\\n'
    + RULES;
}

document.addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.k) { kind = b.dataset.k;
    try { localStorage.setItem('nrg.kind', kind); } catch (_) {} renderKinds(); }
  if (b.dataset.copy) { copyPrompt(b.dataset.copy,
      document.querySelector('[data-said="' + b.dataset.copy + '"]')); }
  if (b.dataset.f) { filter = b.dataset.f;
    try { localStorage.setItem('nrg.filter', filter); } catch (_) {} renderFilters(); renderChats(); }
});

$('#startForm').addEventListener('submit', async e => {
  e.preventDefault();
  const what = $('#what').value;
  const msg = $('#startMsg');
  if (!what.trim()) { $('#what').focus(); msg.hidden = false;
    msg.textContent = 'Say in a line what the chat is for.'; return; }
  const brief = makeBrief(what);
  $('#brief').value = brief;
  let copied = false;
  try { await navigator.clipboard.writeText(brief); copied = true; } catch (_) {}
  $('#briefLab').hidden = copied;
  if (!copied) { $('#brief').focus(); $('#brief').select(); }
  /* 1.8.0 (J-35): open Claude Code, not the claude.ai project - the project starts a CHAT, which has no
     repositories, and the brief then stops at its setup check. */
  const a = document.createElement('a');
  a.href = CODE_URL; a.target = '_blank'; a.rel = 'noopener';
  document.body.appendChild(a); a.click(); a.remove();
  msg.hidden = false;
  msg.textContent = (copied ? 'Brief copied. ' : 'Copy the brief below. ')
    + 'In Claude Code: new session, environment NRG, both repositories selected, then paste. '
    + 'It appears under the chats once it registers itself.';
});

/* ── boot ────────────────────────────────────────────────────────────────────────────────── */
renderKinds(); renderFilters();
(async () => {
  const timer = setTimeout(() => {
    if (!SNAP.generated && !BOARD.generated) {
      banner('The store did not answer. Open this page on claude.ai, signed in.');
    }
  }, 10000);
  try { db = await window.claude?.use?.('db'); } catch (e) { db = null; }
  try { user = await window.claude?.use?.('user'); } catch (e) { user = null; }
  if (!db) {
    clearTimeout(timer);
    banner('This page reads its data from its own store, which loads when it is opened on '
         + 'claude.ai while signed in.');
    for (const id of ['jobs', 'chats', 'tasks', 'board', 'gate', 'owed']) {
      $('#' + id).innerHTML = '<div class="empty">Not loaded.</div>';
    }
    return;
  }
  const sub = (ref, fn) => { try { ref.onSnapshot(s => { clearTimeout(timer); fn(s); },
      () => banner('The store stopped updating. Reload the page.')); } catch (e) {} };
  sub(db.doc('meta/snapshot'), s => { SNAP = s.exists ? s.data() : {}; renderDigest(); renderNeeds(); });
  sub(db.doc('meta/links'), s => {
    LINKS = s.exists ? s.data() : {};
    for (const [k, id] of [['hq', 'lnk-hq'], ['project', 'lnk-project'], ['proof', 'lnk-proof'],
                           ['repoPublic', 'lnk-public'], ['repoPrivate', 'lnk-private']]) {
      if (LINKS[k]) $('#' + id).href = LINKS[k];
    }
  });
  sub(db.doc('meta/owed'), s => { OWED = s.exists ? s.data() : {}; renderOwed(); });
  sub(db.doc('board/current'), s => { BOARD = s.exists ? s.data() : {}; renderBoard(); });
  sub(db.doc('tasks/current'), s => { TASKS = s.exists ? s.data() : {}; renderTasks(); });
  sub(db.collection('jobs'), s => { JOBS = s.docs.map(d => ({ id: d.id, ...d.data() })); renderJobs(); });
  sub(db.collection('chats'), s => { CHATS = s.docs.map(d => ({ id: d.id, ...d.data() })); renderChats(); });
  sub(db.collection('findings'), s => { FIND = s.docs.map(d => ({ id: d.id, ...d.data() }));
    renderNeeds(); renderNoted(); });
  sub(db.collection('gate_runs'), s => {
    GATES = s.docs.map(d => ({ id: d.id, ...d.data() }))
      .sort((a, b) => String(b.at || '').localeCompare(String(a.at || '')));
    renderGate();
  });
  sub(db.collection('dates'), s => {
    OWED = Object.assign({}, OWED, { dates: s.docs.map(d => ({ id: d.id, ...d.data() })) });
    renderOwed();
  });
})();
</script>
"""

RULES = """Then, whatever the work is:
- Read working/HANDOVER_BOOTSTRAP.md and CLAUDE.md before touching anything. CLAUDE.md is the traps.
- A claim held by another chat is a refusal, not advice. Never take `--force` without saying who to.
- Run `bash tools/check_all.sh` through `tee`, quote the verdict in the commit, and use
  ${PIPESTATUS[0]} for the real exit code. A gate you did not touch going red is a stop sign.
- ASK BEFORE EVERY PUSH. A ship is TWO pushes (public and private); working/nrg_git.sh --ship does both.
- End with a dated entry at the top of working/updates/HANDOVER_NOTE.md (<=40 lines), a changelog
  delta under working/changelogs/, and `python3 tools/session_handover.py --write --check` green.
- Set your chat's status when you finish: python3 tools/chat_register.py status --chat "<name>"
  --set done --outcome "<one line>", and release your claim once the ship has reached GitHub.
- If a design question comes up that your brief does not answer, STOP, set out the question with
  your recommendation, and wait for Martin. Do not decide it."""


# 1.8.0 (J-35): where every session must run. The page links Claude Code itself, and the start console's brief
# opens with the SAME first line the job prompts carry - read from tools/job_start_prompt.md, so the wording lives
# in one place. A template without it is an error, not a page with no warning on it.
CODE_URL = "https://claude.ai/code"


def where_line() -> str:
    tpl = pathlib.Path(__file__).resolve().parent / "job_start_prompt.md"
    # The header comment quotes <!--if--> examples, so a comment strip cannot find the first prompt line;
    # the line is found by what it says instead.
    lines = tpl.read_text(encoding="utf-8").splitlines()
    first = next((ln.strip() for ln in lines if ln.startswith("Run in Claude Code")), "")
    if "claude.ai/code" not in first:
        raise SystemExit(f"hq_page: {tpl.name}'s first line no longer says where to run (J-35): {first[:80]!r}")
    return first


def render() -> str:
    kinds = {k: v[0] for k, v in KIND_BRIEFS.items()}
    briefs = {k: v[2] for k, v in KIND_BRIEFS.items()}
    js = (TAIL.replace("__KINDS__", json.dumps(kinds))
              .replace("__BRIEFS__", json.dumps(briefs))
              .replace("__RULES__", json.dumps(RULES))
              .replace("__CODE_URL_JS__", json.dumps(CODE_URL))
              .replace("__WHERE__", json.dumps(where_line())))
    return ("<title>NRG HQ</title>\n"
            '<meta name="claude:viewport-fit-sides" content="cover">\n'
            + f'<meta name="nrg-hq-shell" content="{__version__}">\n'      # 1.7.0 (T-144): read back by --live
            + FONTS + "\n" + CSS + BODY.replace("__CODE_URL__", CODE_URL) + js)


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
        print(f"  hq_page: OK — {st['url']} is current (shell {__version__})")
        return 0

    html_out = render()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html_out, encoding="utf-8")
    print(f"  wrote {OUT}  ({len(html_out):,} bytes)")
    st = state()
    if st.get("url"):
        print(f"  publish it to {st['url']} (capabilities db + user), then:")
    else:
        print("  publish it as a PRIVATE artifact with capabilities db + user, then:")
    print("    python3 tools/hq_page.py --published <URL>")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
