#!/usr/bin/env bash
# Show the revision history of the molt store and explain what changed.
#
# A gist is a git repository, so every write is a commit. This script clones it
# once into a cache, pulls on later runs, and prints one block per revision: the
# commit, the skill file, the rule ids that moved, and the evidence line that
# justifies the move.
#
#   scripts/gist-history.sh [skill] [--limit N] [--diff] [--store <gist-id>]
#
# `--diff` prints the raw patch after the summary.

set -euo pipefail

STORE_ID="${MOLT_STORE:-}"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
OPENCODE_DIR="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"
CACHE_ROOT="${MOLT_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/molt}"

SKILL=""
LIMIT=10
SHOW_DIFF=0

say() { printf '%s\n' "$*"; }

usage() {
  cat <<'EOF'
Show what changed in the molt store, and why.

  scripts/gist-history.sh [skill] [--limit N] [--diff] [--store <gist-id>]

  skill        only revisions touching <skill>.md
  --limit N    revisions to show (default 10)
  --diff       also print the raw patch for each revision
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_ID="${2:?--store needs a gist id}"; shift 2 ;;
    --limit) LIMIT="${2:?--limit needs a number}"; shift 2 ;;
    --diff) SHOW_DIFF=1; shift ;;
    -h|--help) usage; exit 0 ;;
    -*) echo "gist-history: unknown option: $1" >&2; usage >&2; exit 1 ;;
    *) SKILL="$1"; shift ;;
  esac
done

STORE_ID="${STORE_ID##*/}"

discover_store() {
  [ -n "$STORE_ID" ] && return 0
  local file id
  for file in "$CLAUDE_DIR/CLAUDE.md" "$OPENCODE_DIR/AGENTS.md"; do
    [ -f "$file" ] || continue
    id=$(sed -n 's/^STORE: gist \([A-Za-z0-9]*\).*/\1/p' "$file" | head -n 1)
    if [ -n "$id" ]; then
      STORE_ID="$id"
      return 0
    fi
  done
}

sync_cache() {
  local dir="$1"
  if [ -d "$dir/.git" ]; then
    git -C "$dir" pull --ff-only --quiet 2>/dev/null ||
      say "warning: could not pull; showing the cached copy" >&2
    return 0
  fi
  mkdir -p "$(dirname "$dir")"
  if command -v gh >/dev/null 2>&1; then
    gh gist clone "$STORE_ID" "$dir" >/dev/null
  else
    git clone --quiet "https://gist.github.com/$STORE_ID.git" "$dir"
  fi
}

summarize_file() {
  local repo="$1" rev="$2" file="$3"
  git -C "$repo" show --unified=0 --format= "$rev" -- "$file" |
    awk '
      function id_from(s) { sub(/^~~/, "", s); sub(/~~.*/, "", s); sub(/^\*\*/, "", s); sub(/\*\*.*/, "", s); return s }
      function conf_from(s) { sub(/^\*\*[^*]*\*\* · /, "", s); sub(/ · .*/, "", s); return s }
      function text_from(s) { sub(/^\*\*[^*]*\*\* · [0-9.]+ · /, "", s); if (length(s) > 76) s = substr(s, 1, 73) "..."; return s }
      {
        if (substr($0, 1, 1) != "+" && substr($0, 1, 1) != "-") next
        marker = substr($0, 1, 1)
        body = substr($0, 2)
        if (body ~ /^[-+][-+] /) next              # diff file headers
        if (body ~ /^- /) body = substr(body, 3)   # whole-file add or delete
        if (body ~ /^\*\*[A-Za-z]+[0-9]+\*\* · [0-9.]+ · /) {
          id = id_from(body)
          if (marker == "-") { rem_conf[id] = conf_from(body); rem_text[id] = text_from(body) }
          else { add_conf[id] = conf_from(body); add_text[id] = text_from(body); order[++n] = id }
          next
        }
        if (body ~ /^~~[A-Za-z]+[0-9]+~~/) { retired[id_from(body)] = 1; next }
        if (marker == "+" && body ~ /^  - [0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9] · /) {
          s = body
          sub(/^  - /, "", s)
          if (!(s in ev)) { ev_order[++m] = s }
          ev[s]++
          next
        }
      }
      END {
        for (i = 1; i <= n; i++) {
          id = order[i]
          if (retired[id]) { printf "    - %s retired\n", id; continue }
          if (id in rem_conf) {
            seen[id] = 1
            if (rem_conf[id] != add_conf[id])
              printf "    ~ %s %s -> %s  %s\n", id, rem_conf[id], add_conf[id], add_text[id]
            else if (rem_text[id] != add_text[id])
              printf "    ~ %s refined  %s\n", id, add_text[id]
            else
              printf "    = %s confirmed %s\n", id, add_conf[id]
          } else {
            printf "    + %s %s  %s\n", id, add_conf[id], add_text[id]
          }
        }
        for (id in rem_conf)
          if (!(id in seen) && !(id in retired))
            printf "    - %s removed\n", id
        for (id in retired)
          if (!(id in add_conf))
            printf "    - %s retired\n", id
        for (i = 1; i <= m && i <= 3; i++) {
          s = ev_order[i]
          if (ev[s] > 1) printf "    why: %s (x%d)\n", s, ev[s]
          else printf "    why: %s\n", s
        }
        if (m > 3) printf "    why: (+%d more evidence lines)\n", m - 3
      }
    '
}

main() {
  discover_store
  if [ -z "$STORE_ID" ]; then
    say "gist-history: no store configured; run the installer with --store <gist-id>"
    exit 1
  fi

  local dir="$CACHE_ROOT/$STORE_ID"
  sync_cache "$dir"

  local total revs
  total=$(git -C "$dir" rev-list --count HEAD)
  revs=$(git -C "$dir" log --format=%H --max-count="$LIMIT" ${SKILL:+-- " $SKILL.md"} 2>/dev/null || true)
  if [ -n "$SKILL" ]; then
    revs=$(git -C "$dir" log --format=%H --max-count="$LIMIT" -- "$SKILL.md")
  else
    revs=$(git -C "$dir" log --format=%H --max-count="$LIMIT")
  fi

  say "store $STORE_ID · $total revision(s)"
  say "cache $dir"
  [ -n "$SKILL" ] && say "filter ${SKILL}.md"
  say ""

  local rev when msg files file
  for rev in $revs; do
    when=$(git -C "$dir" log -1 --format='%cd' --date='format:%Y-%m-%d %H:%M' "$rev")
    msg=$(git -C "$dir" log -1 --format='%s' "$rev")
    [ -z "$msg" ] && msg="(no message)"
    say "$(printf '%.7s' "$rev")  $when  $msg"

    files=$(git -C "$dir" show --name-only --format= "$rev" | grep -E '\.md$' | grep -vxE 'README\.md|index\.md' || true)
    if [ -z "$files" ]; then
      say "    (index or README only)"
    else
      for file in $files; do
        [ -n "$SKILL" ] && [ "$file" != "$SKILL.md" ] && continue
        say "    $file"
        summarize_file "$dir" "$rev" "$file"
      done
    fi

    if [ "$SHOW_DIFF" = 1 ]; then
      say ""
      git -C "$dir" show --format= --no-color "$rev" | sed 's/^/    /'
    fi
    say ""
  done
}

main "$@"
