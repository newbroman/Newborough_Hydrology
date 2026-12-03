# The coordinator page

`nrg_coordinator.html` is the page Martin answers the coordinator through (Martin, 2026-12-02: "something like the
HQ but its an interface to you ... what needs my attention in order of priority, when I click on a heading it opens
up an explanation and gives me options to answer. There will be a queued task list and an active task list too").
Published as an Artifact with the `db` and `user` capabilities: https://claude.ai/artifact/9mMP2b95yR7APCJ4Zcv5Ke

The page holds no data. Its store:

| collection | written by | holds |
|---|---|---|
| `items/<id>` | the coordinator (ArtifactData) | a card: `priority`, `kind` (question / push / in its window), `title`, `chat`, `job`, `link`, `explain`, `recommendation`, `options[{id,label,recommended}]`, `status` (open / closed); a push card adds `repo`, `shas` |
| `answers/<id>` | **the page only** (Martin's click) | `item`, `option`, `words` (his exact wording), `at`, `by` (his user id); a push answer adds `repo`, `shas`, `used` |
| `jobs/<J-n>` | the coordinator | `title`, `state` (active / queued / held / done / archived), `detail`, `link` |
| `meta/state` | the coordinator | `updated`, `locks` |
| `meta/snapshot`, `meta/owed`, `meta/links`, `board/current`, `tasks/current`, `gate_runs/<at>`, `findings/<key>`, `chats/<id>` | the HQ pass (`tools/hq_snapshot.py --db-ops`, a session writes the batch) | HQ's panels: who holds what, gates, owed, tasks with their 7-run trend, rule_audit's findings, the chat register with its links |
| `dates/<id>` | by hand | Martin's own dates (none yet) |

## HQ is folded in (J-45, 2026-12-03; shell 2.0.0)

Martin, 2026-12-03: "the coordinator also need the NRG Hq incorporating". One page, one db. Below "Needs you",
which is unchanged and first, the page carries HQ's panels, each collapsed until opened (the open ones are
remembered per browser): **who holds what** (claims, repositories, chats with their links), **queue** (active /
ready / waiting, each condition with whether it holds, and the start prompt), **gates**, **owed**, **tasks**,
**findings**, **dates**. The HTML still holds no data. HQ's own URL shows one line pointing here
(`tools/hq_page.py` 2.0.0); its old store is no longer written.

**`jobs/<J-n>` is one shape for both readers.** The coordinator writes `title`, `detail`, `link`, `state` by hand.
The HQ pass MERGES the queue's fields beside them and never writes those three: `queueTitle`, `status` (the
queue's: queued / ready / fired / held / done), `state` (derived from `status`: fired→active, queued and
ready→queued, held→held, done→done), `claim`, `brief`, `target`, `waitsFor`, `conditions[{cond,holds,why}]`,
`waitsOn` (the unmet ones, for a job not yet started), `allHold`, `blockedBy`, `firedAt`, `firedBy`, `note`,
`startPrompt`, `chatLink` (the registered chat that names the job), `generated`. The card list shows
`title || queueTitle`, `link || chatLink`, `detail ||` what it waits on. A pass sets `state` to `done` over an
`archived`; both are in "Finished and archived".

**A job that waits on Martin is a card** (Martin, same day: "so really these should be on the needs you list").
`hq_snapshot` emits `items/auto-…` cards (`auto: true`, `chat` "HQ pass"), mechanically:

| card | when |
|---|---|
| `auto-push-<jobs>-<head>`, kind push | a queued job's conditions all hold in the pass's tree but not on GitHub (origin/main's queue, lock or files): a push starts it. The card lists the commits a push carries. |
| `auto-unhold-<J-n>`, kind question | the job's only unmet condition is `held_by_martin`, or it is `held` with every condition holding |

The queue has no condition kind for "an answer", so a job that waits on one says so with `held_by_martin`. A job
blocked by another active job for its claim waits on a chat, not on Martin, and gets no card. The cards are
merged without `status`, so a card the coordinator closes stays closed; a card the pass no longer makes is closed
by the pass (`status: closed`, `closedBy`), never deleted. A push card can repeat one the coordinator made for the
same commits; one answer does for both.

**D-363:** a push answer is the record a working chat reads itself before pushing; the coordinator sets `used`
once the push lands. No session writes an answer. **D-364:** finished sessions are archived by the coordinator.

Limits, stated: the page cannot wake the coordinator session, so answers wait until the coordinator next checks
(Martin can say "answered" in its chat). Edit the HTML here and republish to the same URL.

## A working chat's push (D-366)

A working chat's own permission check refuses a push on a relayed approval. So the chat runs
`bash tools/handoff_bundle.sh send --chat "<its name>"` and sends the coordinator the folder and both shas; the
coordinator runs `receive <folder> --public SHA --private SHA`, shows Martin the change, and on his word in the
coordinator chat runs `land <folder>`, `check_all`, and pushes. Tested 2026-12-03 in throwaway repositories
(send, receive, a wrong sha refused, land) and a Drive round-trip of the bundles.
