#!/usr/bin/env bash
# cloud_ship.sh — ship from a claude.ai/code cloud session, with the L14 switched off.
#
# Spec working/updates/NRG_spec_cloud_ship_2026-10-02.md, signed off by Martin 2026-10-02 17:50:
# the same ship as the L14's (ODT writes, archive, prune), pushed to main; refuses rather than
# runs the pipeline when outputs are stale; its log is committed to working/ship_logs/.
#
# It is a WRAPPER. The ship itself stays in working/nrg_git.sh --ship. What this adds is the set
# of checks that make a Drive copy of the documents safe to ship from, each of which stops the run
# BEFORE anything is written:
#   1. Drive reachable                         (else  SHIP: FAIL drive-token)
#   2. Drive is the last archive               (working/DRIVE_MANIFEST.json against the remote AND the
#                                                downloaded files, by MD5; else  FAIL drive-not-current)
#   3. clean tree, and the document lock free  (else  FAIL dirty-tree / docs-locked-by-<holder>)
#   4. no committed mirror is ahead of Drive   (refresh_mirrors --verify, on content not mtime;
#                                                else  FAIL mirrors-ahead-of-drive — CLAUDE.md 4b)
#   5. no outputs owed a rerun                 (output_lag --gate; else  FAIL outputs-stale — never
#                                                runs the pipeline unasked)
# then takes the lock as "cloud" (pushed privately), runs the ship, releases the lock with a note
# telling the L14 to pull, and commits the log.
#
# Run from the tree tools/cloud_setup.sh built (it decodes the Drive secret and copies the ODTs down).
# Usage:
#   bash tools/cloud_ship.sh --id <id> --approved "<Martin's words>" [--dry-run] [message]
# --dry-run stops after the checks, releases the lock, and tests the private push (CLAUDE.md 7: a
# dry run pushes nothing but the lock).
#
# Claims (1.1.0): --chat NAME (or NRG_CHAT) and --claims "doc:PaperM,pipeline" name the chat shipping
#   and what it holds (tools/doc_lock.py). Step 3 refuses commits that touch another chat's claim
#   (tools/ship_scope.py check), and the ship is given a request file so nrg_git.sh 1.29.0 scopes it.
#
# Version 1.6.0 — Hollingham (2026) — 2026-12-21 (Martin: "Apply both"; changelog 2026-12-21a). Step 2's download
#   half exempts a superseded version that is absent here (drive_pull PLAN never fetches one); the remote half and a
#   current version are checked as before. It was red on every pulled tree against a full manifest.
# 1.5.0 — Hollingham (2026) — 2026-11-26 (Martin approved deleting lock_push; the 11-08 review's fault 6). The
#   unguarded lock push is gone: doc_lock take/release publish the lock themselves (D-314), and step 3 now CHECKS that
#   the lock on the private origin equals this tree's (lock_published), failing "lock-not-published" when it does not.
# 1.4.0 — Hollingham (2026) — 2026-11-26 (Martin: fix the untrailered tool commits). Both of this script's own
#   commits (the lock push, the release-and-log) carry "Claude-Session: tool:cloud_ship" (rule_audit 1.2.0).
# 1.3.0 — Hollingham (2026) — 2026-11-24 (D-339). --paths "tools/number_fields.csv,…" names the shared registers
#   and other unclaimed paths the ship carries; without it a dirty register stops the ship (ship_scope 1.4.0).
# 1.2.1 — Hollingham (2026) — 2026-11-24 (Fable review). A trap releases the ship claim on every exit, a kill
#   included; a refused take names both causes (held elsewhere, or the chat unregistered).
# 1.2.0 — Hollingham (2026) — 2026-11-24. T-200 (D-324): step 3 takes the `ship` claim for --chat beside
#   the documents lock (nrg_git.sh 1.37.0 refuses a chat's push without it) and every exit releases it.
# 1.1.1 — Hollingham (2026) — 2026-11-08. lock_push commits only when the lock file has a
#   staged change, and pushes either way. D-314 made doc_lock commit and push the record itself, so
#   lock_push's commit had nothing to do and failed every cloud ship at step 3 since 2026-11-06.
# 1.1.0 — 2026-10-10. Claims (spec NRG_spec_parallel_chats_2026-10-10).
# 1.0.1 — 2026-10-03. Private pushes name origin HEAD:main rather than relying on
#   an upstream (the dry3 dry run: a --bare clone sets none, so the lock push was refused).
# 1.0.0 — 2026-10-02. First issue.
set -uo pipefail
cd "$(dirname "$0")/.." || exit 2

ID="" APPROVED="" DRY=0 MSG="" CHAT="${NRG_CHAT:-}" CLAIMS="" PATHS=""
while [ $# -gt 0 ]; do
  case "$1" in
    --id) ID="$2"; shift 2 ;;
    --chat) CHAT="$2"; shift 2 ;;
    --claims) CLAIMS="$2"; shift 2 ;;
    --paths) PATHS="$2"; shift 2 ;;     # 1.3.0 (D-339): shared registers and other unclaimed paths this ship carries
    --approved) APPROVED="$2"; shift 2 ;;
    --dry-run) DRY=1; shift ;;
    *) MSG="$1"; shift ;;
  esac
done
[ -n "$ID" ] && [ -n "$APPROVED" ] || { echo "SHIP: FAIL no-approval (need --id and --approved \"<Martin's words>\")"; exit 2; }
case "$ID" in *[!A-Za-z0-9_.-]*) echo "SHIP: FAIL bad-id"; exit 2 ;; esac

mkdir -p scratch
LOG="scratch/cloud_ship_${ID}.log"
exec > >(tee -a "$LOG") 2>&1
export PATH="$HOME/bin:$PATH"
VPY="venv/bin/python"; [ -x "$VPY" ] || VPY="python3"
WG=(git --git-dir=.git-working --work-tree=.)
export NRG_DOC_LOCK_HOLDER="cloud"
FILTER="tools/rclone-odt-filter.txt"
REMOTE="$(sed -n 's/^DRIVE_REMOTE="\([^"]*\)".*/\1/p' working/nrg_git.sh | head -1)"
LOCKED=0
SHIPCLAIM=0      # 1.2.0 (T-200, D-324): this run holds the `ship` claim, so nrg_git.sh's push_if_ahead lets it push
# 1.2.1 (Fable review): EVERY exit releases it, a kill included - a held `ship` blocks every other chat's push.
release_ship() { [ "$SHIPCLAIM" = 1 ] && { "$VPY" tools/doc_lock.py release ship --chat "$CHAT" >/dev/null 2>&1; SHIPCLAIM=0; }; return 0; }
trap release_ship EXIT
trap 'release_ship; exit 130' INT TERM HUP

step() { printf '\n  [%s] %s\n' "$1" "$2"; }

# 1.5.0 (2026-11-26; the 11-08 structure review's fault 6, Martin approved its deletion 2026-11-26): lock_push is
# gone. It was an unguarded `push origin HEAD:main` duplicating what doc_lock take/release already do with T-175's
# rider guard (D-314), and it carried a changelog commit and a ship log to the private origin unasked on 2026-11-08.
# What it guaranteed - the lock is on GitHub before the ship goes on - is now CHECKED, read-only:
lock_published() {   # the lock file on the private origin equals this tree's
  "${WG[@]}" fetch -q origin main 2>/dev/null || return 1
  "${WG[@]}" diff --quiet origin/main -- working/DOCUMENT_LOCK.json
}

fail() {
  echo "  $2"
  if [ "$LOCKED" = 1 ]; then
    "$VPY" tools/doc_lock.py release --force --note "cloud ship ${ID} failed before shipping: $1" >/dev/null
    lock_published || echo "  (the lock release is LOCAL ONLY - doc_lock's own push did not reach GitHub)"
  fi
  release_ship
  echo "SHIP: FAIL $1  (log ${LOG})"
  exit 1
}

echo "===== NRG cloud ship ${ID}  $(date -u +%FT%TZ)  approved: \"${APPROVED}\" ====="
[ -n "$REMOTE" ] || fail no-remote "DRIVE_REMOTE not found in working/nrg_git.sh"

step 1/7 "Drive reachable ($REMOTE)"
command -v rclone >/dev/null || fail drive-token "rclone is not installed (tools/cloud_setup.sh installs it)"
rclone lsf "$REMOTE" --max-depth 1 >/dev/null 2>&1 \
  || fail drive-token "Drive refused the token, or the secret is missing: on the laptop run bash tools/drive_token.sh and paste the line into the claude.ai/code environment"

step 2/7 "Drive is the last archive (working/DRIVE_MANIFEST.json)"
[ -f working/DRIVE_MANIFEST.json ] || fail drive-not-current "no working/DRIVE_MANIFEST.json yet: one L14 ship (nrg_git.sh 1.26.0+) writes it"
rclone md5sum "$REMOTE" --filter-from "$FILTER" > scratch/drive_remote.md5 2>/dev/null \
  || fail drive-not-current "rclone md5sum on the remote failed"
rclone lsf -R . --filter-from "$FILTER" --files-only --hash MD5 --format hp --separator '|' > scratch/drive_local.md5 2>/dev/null
"$VPY" - <<'PY' || fail drive-not-current "Drive or the downloaded copy differs from the last archive (list above)"
import json
man = json.load(open("working/DRIVE_MANIFEST.json"))["files"]
remote = {}
for line in open("scratch/drive_remote.md5"):
    h, _, p = line.rstrip("\n").partition("  ")
    if p:
        remote[p] = h
local = dict(reversed(l.rstrip("\n").split("|", 1)) for l in open("scratch/drive_local.md5") if "|" in l)

# T-171, 2026-11-07: a manifest entry may legitimately not be at its manifest path.
# nrg_git.sh --ship ARCHIVES, writes this manifest (what DRIVE holds, superseded versions
# included, deliberately), and THEN runs prune_versions, which moves superseded versions out
# of docs/ into archive/. tools/rclone-odt-filter.txt says so itself: "the ship archives
# BEFORE it prunes - so uploading it again under archive/ would only duplicate it on Drive",
# and it excludes archive/** for that reason, which is also why the local scan above cannot
# see them. So the manifest describes a state the same ship invalidated seconds later, and
# before this fix EVERY cloud ship after a pruning ship failed here: measured 2026-11-07,
# SHIP: FAIL drive-not-current, 5 "download missing" entries, all superseded, two hours after
# a successful ship by the same chat.
# A pruned file is the SAME file at archive/<rest>, so it is exempt only when its md5 still
# matches. The REMOTE half is untouched: "Drive is the last archive" is what this check is for.
import hashlib, os
def _pruned(path, want):
    if not path.startswith("docs/"):
        return False
    at = os.path.join("archive", path[len("docs/"):])
    if not os.path.isfile(at):
        return False
    h = hashlib.md5()
    with open(at, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest() == want

bad = [(p, "remote " + ("missing" if p not in remote else "differs")) for p, h in man.items() if remote.get(p) != h]
pruned = [p for p, h in man.items() if local.get(p) != h and _pruned(p, h)]
# 1.6.0 (2026-12-21): a superseded version that is ABSENT here is not a download fault either. tools/drive_pull.sh and
# cloud_setup.sh fetch by drive_manifest_list PLAN, which never fetches superseded versions (T-118, T-205), while the
# manifest names every version Drive holds (nrg_git.sh 1.45.0 merges it instead of rebuilding it from one tree). So
# on every pulled tree this half reported each superseded version "download missing" (295 on 2026-12-20). It is
# exempt only when absent: a superseded copy present here must still match. The REMOTE half above is untouched, and
# a CURRENT version missing here still fails.
import sys
sys.path.insert(0, "tools")
try:
    from drive_manifest_list import superseded
    _old = superseded(man)
except Exception as e:   # no exemption rather than a wrong one
    print(f"    note: drive_manifest_list.superseded unavailable ({e}) - no superseded exemption")
    _old = set()
notpulled = {p for p in man if p not in local and p in _old and p not in set(pruned)}
bad += [(p, "download " + ("missing" if p not in local else "differs"))
        for p, h in man.items() if local.get(p) != h and p not in set(pruned) and p not in notpulled]
if notpulled:
    print(f"    {len(notpulled)} superseded version(s) on Drive and not pulled here - "
          "not needed for a ship (drive_pull PLAN)")
for p, why in bad[:20]:
    print(f"    {why:18s} {p}")
if pruned:
    print(f"    {len(pruned)} superseded version(s) now under archive/, md5 unchanged - "
          "pruned, not missing (T-171)")
print(f"  {len(man)} documents in the manifest; {len(bad)} mismatch(es)")
raise SystemExit(1 if bad else 0)
PY

step 3/7 "clean tree, and the document lock"
[ -z "$(git status --porcelain --untracked-files=no)" ] || fail dirty-tree "the public tree has uncommitted changes: a cloud ship starts from a clean clone"
if ! "$VPY" tools/doc_lock.py check --quiet; then
  holder="$("$VPY" -c 'import json;print(json.load(open("working/DOCUMENT_LOCK.json")).get("holder"))' 2>/dev/null)"
  fail "docs-locked-by-${holder:-unknown}" "the documents are locked by ${holder}: release them there (after archiving) first"
fi
# 1.1.0: nothing this ship carries may be under a claim another chat holds.
NRG_CHAT="$CHAT" "$VPY" tools/ship_scope.py check --chat "$CHAT" --range origin/main..HEAD \
  || fail claimed-elsewhere "these commits touch files another chat has claimed (above): that chat ships them, or releases its claim"
"$VPY" tools/doc_lock.py take --note "cloud ship ${ID}" >/dev/null && LOCKED=1
# 1.2.0 (T-200, D-324): the right to push is the `ship` claim; take it beside the documents lock (it publishes itself)
if [ -n "$CHAT" ]; then
  "$VPY" tools/doc_lock.py take ship --chat "$CHAT" --note "cloud ship ${ID}" \
    || fail ship-claim-refused "could not take the ship claim - the reason is above: another chat holds it (ship from that chat, or after it releases), or chat '${CHAT}' is not registered (tools/chat_register.py register)"
  SHIPCLAIM=1
fi
lock_published || fail lock-not-published "the lock did not reach the private repo (doc_lock printed LOCAL ONLY above?): a claim nobody can see is not a claim (D-314)"

step 4/7 "no committed mirror is ahead of Drive (refresh_mirrors --verify, by content)"
"$VPY" tools/refresh_mirrors.py --verify \
  || fail mirrors-ahead-of-drive "a committed mirror differs from what Drive's ODT produces: some machine pushed a mirror without archiving its ODT. Archive from that machine (option 11), then ship again"

step 5/7 "no outputs owed a rerun (output_lag --gate)"
"$VPY" tools/output_lag.py --gate \
  || fail outputs-stale "outputs are behind their code (above). Run those steps deliberately, then ship; a cloud ship never runs the pipeline unasked"

if [ "$DRY" = 1 ]; then
  step 6/7 "DRY RUN: the private push works (Q6)"
  "${WG[@]}" push --dry-run origin HEAD >/dev/null 2>&1 && echo "  private push: OK" || echo "  private push: REFUSED"
  git push --dry-run origin HEAD >/dev/null 2>&1 && echo "  public push: OK" || echo "  public push: REFUSED"
  "$VPY" tools/doc_lock.py release --force --note "cloud ship ${ID}: dry run" >/dev/null
  release_ship
  lock_published || echo "  (the lock release is LOCAL ONLY - doc_lock's own push did not reach GitHub)"
  echo "SHIP: DRYRUN OK  (every check passed; nothing shipped; log ${LOG})"
  exit 0
fi

step 6/7 "ship (working/nrg_git.sh --ship)"
mkdir -p scratch
REQF="scratch/cloud_ship_request_${ID}.json"
"$VPY" -c 'import json,sys; sp=lambda x: [c for c in x.replace(",", " ").split() if c]; json.dump({"id": sys.argv[1], "chat": sys.argv[2] or None, "claims": sp(sys.argv[3]), "paths": sp(sys.argv[5])}, open(sys.argv[4], "w"))' \
  "$ID" "$CHAT" "$CLAIMS" "$REQF" "$PATHS"
NRG_CHAT="$CHAT" NRG_SHIP_REQUEST="$REQF" ./working/nrg_git.sh --ship "${MSG:-cloud ship ${ID}}"
rc=$?
line="$(grep -a '^SHIP: ' "$(ls -t scratch/ship_*.log 2>/dev/null | head -1)" 2>/dev/null | tail -1)"

step 7/7 "release the lock and keep the log"
release_ship
"$VPY" tools/doc_lock.py release --force \
  --note "cloud ship ${ID} wrote ODTs to Drive: on the L14 run bash tools/drive_pull.sh before editing" >/dev/null
mkdir -p working/ship_logs
cp "$LOG" "working/ship_logs/${ID}.log"
"${WG[@]}" add working/DOCUMENT_LOCK.json "working/ship_logs/${ID}.log" \
  && "${WG[@]}" commit -q -m "cloud ship ${ID}: lock released, log" -m "Claude-Session: tool:cloud_ship" \
  && "${WG[@]}" push -q origin HEAD:main || echo "  note: lock release / log not pushed"
echo "${line:-SHIP: FAIL no-verdict (nrg_git.sh exit ${rc}; log ${LOG})}"
exit "$rc"
