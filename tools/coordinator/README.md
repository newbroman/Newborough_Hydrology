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
