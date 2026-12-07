#!/usr/bin/env bash
# Show the revision history of the molt store.
#
# A gist is a git repository, so every write is a commit. This script clones it
# once into a cache, pulls on later runs, and prints one block per revision with
# the YAML diff for the skill files. Read the diff to see which rule ids and
# fields moved, and which evidence line justified it.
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

  skill        only revisions touching rules-<skill>.yml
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
  if [ -n "$SKILL" ]; then
    revs=$(git -C "$dir" log --format=%H --max-count="$LIMIT" -- "rules-$SKILL.yml")
  else
    revs=$(git -C "$dir" log --format=%H --max-count="$LIMIT")
  fi

  say "store $STORE_ID · $total revision(s)"
  say "cache $dir"
  [ -n "$SKILL" ] && say "filter rules-${SKILL}.yml"
  say ""

  local rev when msg files file
  for rev in $revs; do
    when=$(git -C "$dir" log -1 --format='%cd' --date='format:%Y-%m-%d %H:%M' "$rev")
    msg=$(git -C "$dir" log -1 --format='%s' "$rev")
    [ -z "$msg" ] && msg="(no message)"
    say "$(printf '%.7s' "$rev")  $when  $msg"

    files=$(git -C "$dir" show --name-only --format= "$rev" | grep -E '\.yml$' || true)
    if [ -z "$files" ]; then
      say "    (no YAML files in this revision)"
    else
      for file in $files; do
        [ -n "$SKILL" ] && [ "$file" != "rules-$SKILL.yml" ] && continue
        say "    $file"
        git -C "$dir" show --format= --unified=3 --no-color "$rev" -- "$file" |
          sed 's/^/    /'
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
