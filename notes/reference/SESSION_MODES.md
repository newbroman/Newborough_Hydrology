# Which kind of session am I in, and what can it do?

Read this before asking Martin to run anything on the L14. Most work does not need
it. CLAUDE.md §4 (bridge), §4g (cloud) and MACHINE_SETUP.md §7 carry the detail;
this page is the decision.

Written 2026-11-03 from a measured probe of a claude.ai chat session (below).
Re-measure rather than trust it: the probe commands are at the end.

## The three kinds of session

| | **claude.ai/code** cloud session | **claude.ai chat** (Cowork) cloud session | **Bridge** (desktop app, L14 folder) |
|---|---|---|---|
| How to tell | `NRG_RCLONE_CONF_B64` is set | a cloud sandbox, secret unset | `mcp__remote-devices__device_bash` present; tree under `$HOME/mnt/NRG` |
| Builds the pipeline environment | yes (`tools/cloud_setup.sh`) | yes (`tools/cloud_setup.sh`) | no (D-155) |
| Runs the pipeline / `check_all` verdict counts | yes | yes | no (`env_audit` fails by design) |
| Builds published PDFs and `report.pdf` | yes (LibreOffice is the recorded version) | yes | no |
| Pushes both repos | yes, on Martin's yes | yes, on Martin's yes (GitHub linked; attach both repos with push access) | yes, via the credential helper in the L14 tree |
| Reaches the ODTs on Drive | yes (rclone secret) | **no** | yes (they are on disk) |
| Can ship (`tools/cloud_ship.sh`, D-233) | yes | no (needs Drive) | no (`--ship` needs the environment) |

**There is a FOURTH kind this table does not cover: the desktop app running NATIVELY on
the L14** — not the bridge, not a cloud session, and the only kind with a browser. It
would make this table unreadable as a column, so it has its own section at the end
(2026-11-07, T-183). The bridge column is the one people wrongly assume covers it.

**And a read-only kind outside the table: the supervisor** (2026-12-02, D-356). It is not a working session, so none of the rows above apply. See its own section below.

## So, by task

- **Script change, new analysis, pipeline rerun, gates, tooling** → any cloud
  session. No L14.
- **Rebuild a PDF, including `report.pdf`** → any cloud session that has the ODTs,
  i.e. claude.ai/code. A chat session has no ODTs to build from.
- **Edit an ODT (report chapters, Supplement, papers)** → claude.ai/code with the
  secret, or the bridge. Take the document lock first either way (CLAUDE.md §4b).
- **Ship** → claude.ai/code (`tools/cloud_ship.sh`) or the L14 (`nrg_git.sh --ship`).
- **Martin's eyes on a document in LibreOffice** → the L14. That is the only task
  that is his machine's by nature.

The default for a working session is therefore **claude.ai/code on the
environment that holds the secret** (D-298, confirmed by Martin 2026-11-03). A chat session is fine for code and
pipeline work; when it reaches an ODT step it hands that step on rather than
sending Martin to the L14 for the whole job.

## In a chat session, attach both repos with push access

    add_repo newbroman/Newborough_Hydrology          access=push
    add_repo newbroman/Newborough_Hydrology_working  access=push
    bash <(curl -sSL https://raw.githubusercontent.com/newbroman/Newborough_Hydrology/main/tools/cloud_setup.sh) "$HOME/NRG"

Credentials come from Martin's linked GitHub account, freshly each session. Never
ask for, accept or type a token in the conversation (CLAUDE.md §4g).

**Attaching BOTH is not optional, and since D-300 the tools say so rather than
guessing.** The claim lock lives in `working/DOCUMENT_LOCK.json`, in the private
repository. A session holding only the public one used to be told every claim was
`free` — which is how the 2026-11-04 water-balance chat came to read `doc:PaperM`
as free while another chat was editing Paper M. `doc_lock` and `work_board` now
report **UNKNOWN**, the board says so in its first line, `take` refuses with the
two lines above, and a write into a `doc:` family is refused (`pipeline` and
`tools` are warned and permitted, so a deliberately public-only session still
runs; `NRG_NO_PRIVATE_STORE=1` declares that intent). If a board says UNKNOWN,
attach the private repository — do not take a claim and hope.

## Setting the Drive secret (Martin, once; again only if a session says DRIVE TOKEN REFUSED)

On the L14:

    cd ~/projects/NRG && bash tools/drive_token.sh

A browser opens for Google's consent (answer **n** to the Shared Drive question).
The script checks the token against `NRG_documents_v2` and puts one line starting
`NRG_RCLONE_CONF_B64=` on the clipboard, never on the screen. Paste that line into
the claude.ai/code environment's environment variables (replacing any old value),
save, and start a **new** session on that environment: a running session does not
see a changed variable. `cloud_setup.sh` step 4 then reports the documents copied
and the MD5 check. Never paste the line into a chat.

## Why not the Google Drive connector?

A chat session can see `NRG_documents_v2` through the Drive connector, but it is
not a route for ODTs: a download comes back through the conversation as base64
(the chapters run to ~100 MB), and the connector can upload a new file but not
replace a file's content, which would break `working/DRIVE_MANIFEST.json` and so
every cloud ship after it. Use rclone.

## Register, whatever kind of session this is (D-301)

Compulsory, before the first claim or commit — and before it, attach BOTH repositories, because the
register is in the private half:

    python3 tools/chat_register.py register --chat "<a short name>" \
        --kind pipeline|document|tools|readonly|fieldwork \
        --claim <the one claim you will take, or omit for read-only> \
        --purpose "<one line: what this chat is for>"

Then `python3 tools/work_board.py`, then take that claim. When the work is done and the ship has
reached GitHub: `chat_register.py status --chat "<name>" --set done --outcome "<one line>"`, and
release the claim.

A chat that registers another chat's row is recorded as having done so (`registered_by`, shown as
SEEDED). That is not a reproach — seeding an existing chat's row is useful — but the row is not
evidence that chat read the rules, and the agent treats it accordingly.

**Starting a new chat?** Do it from the NRG HQ page, which writes the brief for the kind of work and
tells the new chat to register. **Paste it into Claude Code (claude.ai/code), on the NRG environment with
both repositories selected — never into a claude.ai chat**, which has no repositories and stops at its
setup check (J-35, 2026-12-02: the page's button now opens Claude Code, and every prompt's first line
says so).

One chat name per job: since `chat_register` 1.1.0 a second `register` of a name that is not `done` is
refused unless it comes from the same session (the same `--link`) or adopts a row another chat seeded.
J-19 ran in two sessions under one name on 2026-11-18 and both did the work. `job_queue.py fire`
already refuses a job that is fired or done. A release also prints any queued job it made ready
(`working/job_queue.csv`) and the line that fires it: a job fires when a session is already running,
so firing it is the releasing session's last act, or HQ's next pass.

## The launcher: one standing session starts the jobs (J-35, 2026-12-02)

Martin talks to ONE standing NRG Claude Code session, the launcher; the job sessions talk to the
launcher. It replaces Martin carrying prompts between sessions and keeps the number of open sessions
to what he can follow.

**What a launched session gets, measured 2026-12-02** on the J-35 session itself
(`session_0121bgnDbAbx1pUG3ZgJ3yCZ`, launched by `session_0121bgnCukmkrd2qQkM61yh7`):

- `create_session` with `environment_id` NRG and `source_url` = the public repository gives the child
  **only the public repository**, although the NRG environment lists both. (On 2026-12-01 the audit
  session, launched without the private repository either, started with none and stopped.)
- `add_repo newbroman/Newborough_Hydrology_working access=push` in the launched child, in auto mode,
  **worked at once**: no stall, no prompt (08:43:09-08:43:21 UTC). J-17's stall was a session a PERSON
  opened, asked to call add_repo by a prompt that was not Martin's own.
- The child must NOT make the separate clone add_repo's result suggests: `cloud_setup.sh` step 2 clones
  the private repository into `.git-working` itself. A second clone would pull it twice through the
  proxy's two-transfer cap.

So the launcher passes the job's **launched** prompt, which permits add_repo for the private repository
and nothing else; the prompt a person pastes keeps J-17's rule.

**Starting a job**

    python3 tools/job_queue.py prompt J-xx --launched     # the prompt, verbatim

then `create_session` with:

- `environment_id` — the NRG environment (`list_environments`; never invented);
- `source_url` — `https://github.com/newbroman/Newborough_Hydrology`;
- `prompt` — the output above, unedited. Anything the launcher must add (an override Martin gave) goes
  ABOVE it, says who authorised it, and is recorded in the job's changelog;
- `title` — `NRG <Kind> J-xx: <the job's title, short>`;
- `tags` — `nrg`, `job:J-xx`, and the job's claim kind.

The child fires the job itself (`job_queue.py fire`), registers, and takes the claim: the launcher does
none of that for it, so the register stays self-reported (D-301) and a refused claim stops the child,
not the launcher.

**Watching.** `list_sessions` with `children: true`, and `get_session` on a child: `status_bucket`
`failed` means its last turn errored, `blocked` means it waits on Martin. Read its result with
`list_events` (`kinds: ["result"]`). The board (`work_board.py`) and `chat_register.py` say what the
child claimed and whether it set itself done. A question a child asks is relayed to Martin; the
launcher does not answer a design question for him.

**Archiving.** `archive_session` on a child only when all of these hold: its `chat_register` row is
`done`, its job is `done` in `job_queue.py`, its claims are released (`work_board.py`), and its commits
are on origin's `main` in BOTH repositories — or Martin has said the child's work is abandoned. A child
that has committed and not pushed is waiting for Martin's yes, not finished.

## The supervisor: a read-only, public-only session (2026-12-02)

`SUPERVISOR.md` (repository root) defines it, and `notes/reference/QUESTION_REGISTER.md` is
the register it reads. It stands in for a project supervisor: it reads what the working sessions
produced and advises Martin on what to pursue, what to report as it stands and what to stop. It
gives him direction; it does not do the work. Written with Martin and adopted on 2026-12-02 (D-356).

| | supervisor |
|---|---|
| Started from | claude.ai/code with the **public** repository `newbroman/Newborough_Hydrology` only; the start prompt is in `SUPERVISOR.md` |
| Runs `tools/cloud_setup.sh` | **no**. It also does not follow CLAUDE.md's "Start here, every session" steps, which are for working sessions |
| Private repository, Drive, ODTs | **no**. It sees what is published: `DECISIONS_PUBLIC.md`, `outputs/`, the mirrors under `docs/`, `notes/` |
| Runs the pipeline, a model fit or a new test | **no**. If a run is needed it writes a brief for a working session and stops |
| Edits, commits, pushes | **no**, in either repository. It drafts register changes as text; a working session commits them on Martin's yes |
| Registers, takes a claim or a doc lock, queues a job | **no**, except that, only when Martin tells it to, it passes a brief he has agreed, whole, by send_message to the working chat he names, which runs it (`SUPERVISOR.md` §3). Never on its own initiative |
| Needs the L14 | **no**. It must work with the laptop switched off |
| May plot | a committed output CSV, in a scratch directory outside the checkout: a look, not a test |
| Its verdict | advice, not a gate. It states the commit it read |

Because it registers nothing, it does not appear on the work board or the HQ page, and a working
session must not wait on it. A brief it sends is a peer's message to the receiving chat: that chat
still asks Martin for every decision and push. Its output reaches the record only through a working session:
register changes on Martin's yes, and briefs that become jobs. It shares the working sessions' model and
therefore their blind spots, so `SUPERVISOR.md` §9 tells it to send Martin to a person, not to
another session, when a question needs independent judgement.

## Probe (run at the start of any session in doubt)

    echo "drive secret: ${NRG_RCLONE_CONF_B64:+set}"
    git rev-parse --abbrev-ref HEAD        # must be main before any ship - see below
    soffice --version; python3 -c 'import uno; print("uno ok")'; pandoc --version | head -1
    python3 -c "import json;print(json.load(open('tools/environment.json'))['externals']['soffice'])"
    git push --dry-run origin HEAD:refs/heads/_probe

Measured 2026-11-03 in a claude.ai chat session: secret unset; LibreOffice
24.2.7.2 (= recorded); UNO ok; pandoc 3.1.3; push dry-run accepted on the public
repo; both repos attached with push access; `cloud_setup.sh` built the full tree
and `nrg_env.sh` reported every recorded version and the BLAS pin matching; step 4
reported NOT FETCHED, as expected without the secret.

## Which branch is the tree on? (2026-11-06)

**The project ships from `main`, and a harness branch is not a route to GitHub.** An agent
harness may check the public tree out on a branch of its own — `claude/<name>`, level with
origin's `main` — and the probe's first new line is there to catch it. Every gate, mirror,
published PDF and index count in this corpus reads `main`. Until `nrg_git.sh` 1.32.0 the ship
counted its commits against origin's `main` while a bare `git push` followed the current branch's
upstream, so on a branch tracking itself the commits landed on the side branch and `Pushed.`
printed with `main` unmoved: measured 2026-11-06 in a throwaway pair of repositories, 1 commit
ahead of origin's `main` before the push and still 1 ahead after it, exit code 0 throughout.
`push_if_ahead` now refuses off `main` and names its target `origin HEAD:main`, which
`tools/cloud_ship.sh` 1.0.1 had already adopted privately on 2026-10-03 for the same reason.

So: ship from `main` (`git checkout main && git merge --ff-only <branch>`). A branch kept on
purpose — CLAUDE.md §4g's "long work goes on a branch" — is pushed by hand, never by a ship.

## `check_all` cannot go green without the ODTs

Three gates read the ODTs themselves and report STALE on a tree that has none:
`starmath_log` (EQUATION_LEDGER), `build_provenance_ledger` and `build_doc_ledger`
(measured 2026-11-03: all three read `docs/report/source/odt/` or `docs/**/*.odt`). So a
chat session's `check_all` ends FAIL by construction. Quote it, name those three
as the documents-only reds, and treat any OTHER red as real. The binding verdict
comes from a session that has the documents (claude.ai/code with the secret, the
bridge, or the ship itself, which regenerates them, D-213).

## The document lock from the bridge

A bridge chat takes the machine lock as the L14 (D-299): `doc_lock` reads the L14's name from
`.git/nrg_machine`. If `take` refuses because the name is missing, Martin runs
`python3 tools/doc_lock.py status` once on the L14. Archiving to Drive and releasing after it are
done on the L14. A holder shaped `rcw-…@claude` is a pre-D-299 bridge lock under the wrong name.

## After a Mint upgrade on the L14

The recorded LibreOffice is the one Ubuntu 24.04 ships, which the cloud image
also has. A newer Mint will very likely ship a different one, and from then on
the L14's published PDFs fail `artefact_lint` Check C while the cloud's pass.
Check `soffice --version` against `tools/environment.json` after the upgrade;
if they differ, build PDFs in the cloud rather than re-recording the version.

## Browser access and the L14's folder: a cloud session has neither (2026-11-07)

Martin wants future Water Watch chats to have **a browser** and **the L14's folder**, so
that a session can read a Facebook group it is writing for and run the L14's own commands.
Neither is available in a cloud session, and this section is what was measured on the day,
so it is not rediscovered. **T-183 carries the open part.**

What a session has is fixed **when it starts**. There is no tool to add either capability
mid-session, and enabling the setting in the desktop app does not reach a session already
running.

| | measured 2026-11-07 |
|---|---|
| browser tools | **absent.** `ToolSearch` by exact name (`mcp__Claude_Browser__*`, `mcp__claude-in-chrome__*`, `mcp__remote-devices__Claude_Browser__*`) and by behaviour returns nothing — and no `enable__*` tool either, so there is nothing to turn on from inside |
| after Martin enabled browser tools in the app | **unchanged** — a running session's tool surface does not grow |
| the L14's folder, before linking | `list_computer_folders` → `{"folders":[],"cannot_be_used":[]}` |
| after Martin linked `NRG` in Code settings | listed, but under **`cannot_be_used`**, `reason: not_available` — *"that computer does not offer it to cloud sessions and did not say why"* |
| after the desktop app updated | **unchanged**, same refusal |

The three causes the refusal names are a hidden directory under home, `~/Library`, or an app
needing an update. **None fits**: `~/projects/NRG` is neither, and the update changed nothing.
So the remaining explanation is the one the tool's own description gives — **serving a folder
to a cloud session is not available on every account yet**. The folder being *listed* proves
the L14's end is configured correctly; the computer simply declines the request. Do not tell
Martin to re-link it, re-update, or hunt a setting: his end is done.

**A desktop-app session can still be a CLOUD session.** This one was started from the app and
runs in a managed remote container, which is why it has neither capability while other Code
sessions in the same app have both. `list_computer_folders` returning nothing usable is the
quickest tell, and it is the same boundary in both cases: the browser and the folder both live
on Martin's side, and a container cannot reach them.

**What this does and does not cost.** It costs nothing that matters for the pipeline: a cloud
session runs the gates, the PDFs, the newsletter and both pushes. What it costs is the typing
— a cloud session must hand Martin the `git pull` and the `rclone copy` instead of running
them. That, and reading any web page at all — note that this is about needing a BROWSER, not
about a login: the Facebook group of J-8 is public and the app's browser pane read it with no
session, while an HTTP fetch of the same URL returns Facebook's login page. Do not infer a
site's accessibility from an HTTP fetch. For the real L14-only jobs (his eyes on a
document in LibreOffice, anything that must land on that disk) nothing has changed: they were
always his.

## A fourth kind: the desktop app running NATIVELY on the L14 (2026-11-07)

**Route established: a Claude Code session in the desktop app, running natively on the
L14 itself, has both a browser and the L14 — because it *is* the L14.** That is the
session kind T-183 was looking for, and it was found by accident: Martin meant to open a
cloud fieldwork chat and got this instead.

It is not the bridge and it is not a cloud session, and the section above is about the
latter. **The bridge column is the one people assume covers "the desktop app", and it does
not**: the bridge is a separate Linux VM with `~/projects` mounted, tree under
`$HOME/mnt/NRG`, `mcp__remote-devices__device_bash`, pandoc 2.9.2, no scipy. This mode has
none of those tells. Measured in that session on 2026-11-07:

| | measured 2026-11-07 |
|---|---|
| `hostname` | `john-ThinkPad-L14` |
| `whoami` / `$HOME` | `john` / `/home/john` — the REAL home, not the VM's |
| tree | `/home/john/projects/NRG`, with `.git` **and** `.git-working` both present |
| branch | `main` |
| `python3` | 3.12.3 at `/usr/bin/python3` |
| `pandoc` | 3.1.3 |
| `soffice` | `/usr/bin/soffice` |
| `rclone` | v1.75.2, remotes configured: `gdrive:` `gdrivefile:` |
| `gh`, `git`, `uv` | present |
| ODTs | `docs/report/source/odt/` populated **on disk** |
| `venv`, `venv/.bridge` | both present |
| a browser | **yes** — the app's own cookie-isolated browser pane |

In the terms of the table at the top this mode reads: pipeline **yes**, published PDFs
**yes**, pushes both repos **yes**, ship **yes**, ODTs **yes — on disk, and no Drive secret
is needed because rclone is configured locally** — plus a browser, which no existing column
has. Being native on the laptop, it is not excluded by D-155/D-227 the way the bridge is:
it is the recorded environment, on the recorded machine.

**One thing was NOT verified, and the distinction matters.** `env_audit` was not run in
that session. So every entry in the paragraph above except the browser is **inference from
the environment being the recorded one**, not a measured verdict. The measured rows are the
table; the capability claims are the inference. Before shipping from this mode, run
`env_audit` and quote it.

**Now measured (2026-11-22, chat "Paper M proofread", shipping Paper M v1_49 from this mode).
`env_audit` was run as that paragraph asks, both ways, and the answer is that THE INTERPRETER
DECIDES — the mode passes only with the pinned venv on PATH:**

    ./venv/bin/python tools/env_audit.py   # PASSES: "john@john-ThinkPad-L14 - the recorded
                                           # machine. every recorded version matches."
                                           # python 3.12.3, pandoc 3.1.3, pdftotext 24.02.0,
                                           # soffice 24.2.7.2, git 2.43.0
    python3 tools/env_audit.py             # FAILS on /usr/bin/python3

The OS interpreter is **not** the recorded environment: pandas 2.1.4 against a recorded 3.0.3,
scipy 1.11.4 against 1.17.1, `cairosvg` / `pastas` / `reportlab` **not importable**, and none of
the BLAS pins set. `env_audit`'s own verdict on it is "Nothing in this run that touches an output
can be trusted from this environment."

So, in this mode: **`export PATH="$PWD/venv/bin:$PATH"` before the gates, the pipeline, a ship or
anything that writes an output.** `session_handover.py` reports the host interpreter (`python
3.12.3 at /usr/bin/python3`), which reads like a pass and is not one. The chat that found this had
already run a full `check_all` under the OS python before measuring; it re-ran the gates under the
venv, and `refresh_mirrors.py --verify` then confirmed the mirrors it had produced reproduced byte
for byte, so nothing was lost — but the verdict of that first run was not trustworthy.

With the venv on PATH the inferred capabilities in the paragraph above are now measured for the
pipeline half: that ship ran `check_all` green, rebuilt every published PDF, pushed both
repositories and archived to Drive from this mode.

**The tell is where the session RUNS, not which app started it.** The section above is right
that a desktop-app session can be a cloud session; what it could not know is that the app
also starts sessions natively, and those are a different thing entirely. `hostname` and
`$HOME` separate all four in one line — see the probe addition below.

## The Facebook group reads logged out — correcting a standing assumption (2026-11-07)

The Water Watch newsletter channel referred to at `living/MONTHLY_ROUTINE.md:54` is the
group `https://www.facebook.com/groups/1164026318685018` ("Newborough Warren Water
Levels"). The assumption in circulation — including in the section above, which counts
"reading a page behind a login" among a cloud session's costs — was that fetching it
logged out returns only Facebook's login page. **Measured false on 2026-11-07**, in the
desktop app's own cookie-isolated browser pane with no Facebook session of any kind: it is
a **public group** (22 members) and Facebook serves its content. The full text of the
4 July 2026 featured post — the June 2026 water level report — was retrieved untruncated
via its permalink:

    https://www.facebook.com/groups/1164026318685018/posts/1570889587998687/

- **Works logged out:** group metadata, member count, tab structure, the featured post in
  full, and **any post whose permalink is already known** — the
  `/groups/<gid>/posts/<id>/` form fetches directly.
- **Does not:** enumerating the discussion feed. The landing page renders only the pinned
  post and Facebook substitutes a login wall for the rest, so post IDs not already held
  cannot be discovered without a session.

Two obstacles worth recording for whoever does this next. A **cookie consent dialog**
appears first and is **not in the accessibility tree** — `find` will not locate it; dismiss
it from a screenshot, declining the optional cookies. Then a **login modal** overlays the
page, whose Close button **is** in the a11y tree: use that ref rather than clicking the
visual X by coordinate, which on the day missed and hit the cover-photo link behind it.

**The significance: any session with a browser can read this group with no sign-in, no
cookie import and no dependency on Martin's Chrome being signed in.** That is a more
durable route than the alternative. Claude in Chrome also exists and was connected on that
machine (extension `fcoeoabgfenejglbffodgkkbkcdhcgfn`, v1.0.105) and would read the whole
feed as Martin — but Martin judged the public-readable content sufficient, and that route
carries his real identity. Record it as the heavier fallback, not the default.

## Probe addition: which of the FOUR kinds is this? (2026-11-07)

The probe above does not distinguish the native-L14 mode — nothing in it reads the host, so
a session on the L14 and a session in a container answer it identically. Two lines settle it:

    hostname; whoami; echo "$HOME"   # john-ThinkPad-L14 / john / /home/john = native on the L14
    ls -d "$HOME/mnt/NRG" 2>/dev/null && echo bridge   # $HOME=/sessions/rcw-… and a mount = bridge

Anything else — a container hostname with `$HOME` of `/home/user` or `/root`, no mount — is
a cloud session, and `${NRG_RCLONE_CONF_B64:+set}` then separates claude.ai/code from a chat.
