#!/usr/bin/env bash
# handoff_bundle.sh — hand a working chat's unpushed commits to the coordinator through Drive (D-366).
#
# Why: a working chat's own permission check refuses a push on an approval relayed from another session
# (D-363's Revisit-if, fired 2026-12-03 on J-36). Martin approves in the coordinator chat; so the commits travel
# to the coordinator, which pushes them there, on his word, after checking them.
#
#   working chat:  bash tools/handoff_bundle.sh send --chat "Divergence J-36"
#                  -> bundles origin/main..HEAD of BOTH repositories, copies them with a manifest to
#                     <remote>/<UTC stamp>_<chat slug>/, prints the folder and the two HEAD shas to send.
#   coordinator:   bash tools/handoff_bundle.sh receive <folder> --public SHA --private SHA
#                  -> copies the folder down, verifies each bundle, fetches its HEAD into
#                     refs/handoff/<folder>/{public,private}, refuses unless the shas match, shows log + diffstat.
#                  bash tools/handoff_bundle.sh land <folder>
#                  -> on a clean main, merges both refs (fast-forward where it can). Then check_all and,
#                     on Martin's word in the coordinator chat, push. Nothing here pushes.
#
# A repository with nothing ahead of origin is skipped (its sha is given as "-"). The remote defaults to
# gdrivefile:NRG_handoff; NRG_HANDOFF_REMOTE overrides it (a local directory works, for tests). The repository
# root is NRG_REPO_ROOT or the git top level.
#
# 1.0.0 — Hollingham (2026) — 2026-12-03. First issue (D-366; Martin: "yes, log D-366 and build it").
set -euo pipefail
VERSION="1.0.0"

ROOT="${NRG_REPO_ROOT:-$(git rev-parse --show-toplevel)}"
cd "$ROOT"
REMOTE="${NRG_HANDOFF_REMOTE:-gdrivefile:NRG_handoff}"
RCLONE="${RCLONE:-$(command -v rclone || echo /root/bin/rclone)}"
LOCAL="$ROOT/scratch/handoff"
PUB=(git)
PRIV=(git --git-dir="$ROOT/.git-working" --work-tree="$ROOT")

die() { echo "handoff_bundle: REFUSED - $*" >&2; exit 2; }
say() { echo "handoff_bundle: $*"; }
copy() { if [[ "$REMOTE" == *:* && "$REMOTE" != /* ]]; then "$RCLONE" copy -q "$1" "$2"; else mkdir -p "$2"; cp -r "$1"/. "$2"/; fi; }

bundle_one() {  # name, git-cmd... ; writes $OUT/<name>.bundle, echoes the HEAD sha or "-"
  local name="$1"; shift
  "$@" fetch -q origin main
  local ahead; ahead="$("$@" rev-list --count origin/main..HEAD)"
  if [[ "$ahead" == 0 ]]; then echo "-"; return; fi
  "$@" bundle create -q "$OUT/$name.bundle" origin/main..HEAD 2>/dev/null || "$@" bundle create "$OUT/$name.bundle" origin/main..HEAD >/dev/null 2>&1
  "$@" log --oneline origin/main..HEAD > "$OUT/$name.log"
  "$@" rev-parse HEAD
}

cmd_send() {
  local chat=""
  while [[ $# -gt 0 ]]; do case "$1" in --chat) chat="$2"; shift 2;; *) die "unknown argument $1";; esac; done
  [[ -n "$chat" ]] || die "--chat NAME is required"
  [[ "$(git branch --show-current)" == main ]] || die "public tree is not on main"
  [[ -z "$(git status --porcelain --untracked-files=no)" ]] || die "public tree has uncommitted changes: commit first"
  local slug stamp; slug="$(echo "$chat" | tr -cs 'A-Za-z0-9' '_' | sed 's/_*$//')"; stamp="$(date -u +%Y%m%dT%H%M%SZ)"
  local folder="${stamp}_${slug}"
  OUT="$LOCAL/$folder"; mkdir -p "$OUT"
  local pub priv
  pub="$(bundle_one public "${PUB[@]}")"
  priv="$(bundle_one private "${PRIV[@]}")"
  [[ "$pub" != "-" || "$priv" != "-" ]] || die "nothing ahead of origin in either repository"
  printf '{"tool":"handoff_bundle.sh %s","chat":"%s","folder":"%s","public_head":"%s","private_head":"%s","created":"%s"}\n' \
    "$VERSION" "$chat" "$folder" "$pub" "$priv" "$stamp" > "$OUT/manifest.json"
  copy "$OUT" "$REMOTE/$folder"
  say "sent to $REMOTE/$folder"
  echo "  public  $pub";  [[ -f "$OUT/public.log" ]]  && sed 's/^/    /' "$OUT/public.log"
  echo "  private $priv"; [[ -f "$OUT/private.log" ]] && sed 's/^/    /' "$OUT/private.log"
  echo "  send the coordinator: handoff $folder public $pub private $priv"
}

fetch_one() {  # name, expected, folder, git-cmd...
  local name="$1" want="$2" folder="$3"; shift 3
  local f="$LOCAL/$folder/$name.bundle" ref="refs/handoff/$folder/$name"
  if [[ "$want" == "-" ]]; then [[ ! -f "$f" ]] || die "$name bundle present but expected none"; return; fi
  [[ -f "$f" ]] || die "$name bundle missing from $folder"
  "$@" fetch -q origin main
  "$@" bundle verify -q "$f" >/dev/null 2>&1 || die "$name bundle does not verify against this clone (fetch origin, or its base is not on GitHub)"
  "$@" fetch -q "$f" "HEAD:$ref"
  local got; got="$("$@" rev-parse "$ref")"
  [[ "$got" == "$want"* ]] || die "$name HEAD is $got, the chat said $want"
  say "$name $got verified ($ref)"
  "$@" log --oneline "origin/main..$ref" | sed 's/^/    /'
  "$@" diff --stat "origin/main...$ref" | tail -1 | sed 's/^/    /'
}

cmd_receive() {
  local folder="${1:-}"; shift || true; local pub="" priv=""
  while [[ $# -gt 0 ]]; do case "$1" in --public) pub="$2"; shift 2;; --private) priv="$2"; shift 2;; *) die "unknown argument $1";; esac; done
  [[ -n "$folder" && -n "$pub" && -n "$priv" ]] || die "usage: receive <folder> --public SHA|- --private SHA|-"
  mkdir -p "$LOCAL/$folder"; copy "$REMOTE/$folder" "$LOCAL/$folder"
  [[ -f "$LOCAL/$folder/manifest.json" ]] || die "no manifest in $folder"
  cat "$LOCAL/$folder/manifest.json"
  fetch_one public "$pub" "$folder" "${PUB[@]}"
  fetch_one private "$priv" "$folder" "${PRIV[@]}"
  say "received; next: land $folder, check_all, then push on Martin's word"
}

cmd_land() {
  local folder="${1:-}"; [[ -n "$folder" ]] || die "usage: land <folder>"
  [[ "$(git branch --show-current)" == main ]] || die "public tree is not on main"
  [[ -z "$(git status --porcelain --untracked-files=no)" ]] || die "public tree has uncommitted changes"
  local ref
  for side in public private; do
    ref="refs/handoff/$folder/$side"
    if [[ $side == public ]]; then G=("${PUB[@]}"); else G=("${PRIV[@]}"); fi
    "${G[@]}" rev-parse -q --verify "$ref" >/dev/null || { say "$side: nothing to land"; continue; }
    "${G[@]}" merge --ff-only -q "$ref" 2>/dev/null || "${G[@]}" merge --no-edit -q "$ref"
    say "$side landed: $("${G[@]}" rev-parse --short HEAD)"
  done
  say "now: bash tools/check_all.sh, then push both on Martin's word (origin HEAD:main)"
}

case "${1:-}" in
  send) shift; cmd_send "$@";;
  receive) shift; cmd_receive "$@";;
  land) shift; cmd_land "$@";;
  --version) echo "$VERSION";;
  *) echo "usage: handoff_bundle.sh send --chat NAME | receive <folder> --public SHA|- --private SHA|- | land <folder>"; exit 1;;
esac
