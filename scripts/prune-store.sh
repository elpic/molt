#!/usr/bin/env bash
# Remove files from the molt store that the store does not need.
#
# The expected set is closed:
#
#   molt.md           the store README
#   rules-<skill>.yml       one per skill in the pack, plus .molt-local
#   topic-*.md        domain knowledge, kept as found
#   topics.yml        only while at least one topic file exists
#
# Anything else — a README the gist was created with, a stray export, a
# renamed topic — is removed. The gist keeps a revision per write, so nothing
# is lost; `git revert` on a gist clone restores it.
#
#   scripts/prune-store.sh [--store <gist-id>] [--dry-run]
#
# Never removes the last file: a gist always keeps at least one.

set -euo pipefail
shopt -s nullglob

PACK="${MOLT_DIR:-$HOME/.molt}"
LOCAL="${MOLT_LOCAL_DIR:-$HOME/.molt-local}"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
OPENCODE_DIR="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"

STORE_ID="${MOLT_STORE:-}"
DRY_RUN=0

say() { printf '%s\n' "$*"; }

usage() {
  cat <<'EOF'
Remove files the molt store does not need.

  scripts/prune-store.sh [--store <gist-id>] [--dry-run]

Keeps molt.md, rules-<skill>.yml, topic-*.md, and topics.yml when topics exist.
Removes the rest.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_ID="${2:?--store needs a gist id}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "prune-store: unknown option: $1" >&2; usage >&2; exit 1 ;;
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

# 0 when $1 is part of the expected set.
is_expected() {
  local name="$1" skill
  case "$name" in
    molt.md) return 0 ;;
    topic-*.md) return 0 ;;
    *.yml) ;;
    *) return 1 ;;
  esac
  for skill in "${SKILLS[@]+"${SKILLS[@]}"}"; do
    [ "$name" = "rules-$skill.yml" ] && return 0
  done
  return 1
}

contains() {
  printf '%s\n' "$1" | grep -qx "$2"
}

main() {
  discover_store
  if [ -z "$STORE_ID" ]; then
    say "prune-store: no store configured; nothing to prune"
    return 0
  fi
  if ! command -v gh >/dev/null 2>&1; then
    say "prune-store: gh not found; skipping"
    return 0
  fi
  if ! gh auth status >/dev/null 2>&1; then
    say "prune-store: gh is not authenticated; skipping"
    return 0
  fi

  local existing
  if ! existing=$(gh gist view "$STORE_ID" --files 2>/dev/null); then
    say "prune-store: could not read gist $STORE_ID; nothing pruned"
    return 0
  fi
  if [ -z "$existing" ]; then
    say "prune-store: store is empty; nothing to prune"
    return 0
  fi

  # The skills this pack owns. Everything else is not a skill file.
  SKILLS=()
  local root dir skill
  for root in "$PACK/skills" "$LOCAL/skills"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      skill=$(basename "$dir")
      [ "$skill" = "_template" ] && continue
      SKILLS+=("$skill")
    done
  done

  local topics=0 file
  for file in $existing; do
    case "$file" in
      topic-*.md) topics=$((topics + 1)) ;;
    esac
  done

  local remove=() keep=()
  for file in $existing; do
    if is_expected "$file"; then
      keep+=("$file")
    elif [ "$file" = "topics.yml" ] && [ "$topics" -gt 0 ]; then
      keep+=("$file")
    else
      remove+=("$file")
    fi
  done

  # A legacy name is only safe to remove once its replacement is present.
  # migrate-store.sh does the rename; when it could not run, keep the data.
  if [ "${#remove[@]}" -gt 0 ]; then
    local guarded=() name candidate skill_id
    for file in "${remove[@]}"; do
      skill_id=""
      case "$file" in
        *.yml|*.md)
          candidate="${file%.*}"
          for skill in "${SKILLS[@]+"${SKILLS[@]}"}"; do
            [ "$candidate" = "$skill" ] && skill_id="$skill"
          done
          ;;
      esac
      if [ -n "$skill_id" ] && ! contains "$existing" "rules-$skill_id.yml"; then
        say "  kept $file: rules-$skill_id.yml is missing, run scripts/migrate-store.sh"
        keep+=("$file")
      else
        guarded+=("$file")
      fi
    done
    remove=("${guarded[@]+"${guarded[@]}"}")
  fi

  if [ "${#remove[@]}" = 0 ]; then
    say "prune-store: store already holds only skill and topic files"
    return 0
  fi
  if [ "${#keep[@]}" = 0 ]; then
    say "prune-store: refusing to empty the gist; expected set does not match any file"
    return 0
  fi

  for file in "${remove[@]}"; do
    if [ "$DRY_RUN" = 1 ]; then
      say "  would: remove $file"
    else
      gh gist edit "$STORE_ID" --remove "$file" >/dev/null
      say "  removed $file"
    fi
  done

  if [ "$DRY_RUN" = 1 ]; then
    say "prune-store: ${#remove[@]} file(s) would be removed"
  else
    say "prune-store: ${#remove[@]} file(s) removed, ${#keep[@]} kept"
  fi
}

main "$@"
