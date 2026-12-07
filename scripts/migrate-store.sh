#!/usr/bin/env bash
# Migrate legacy store names before seeding and pruning.
#
#   <skill>.yml -> rules-<skill>.yml
#   <skill>.md  -> reported; run scripts/migrate_rule_store.py first
#
# The old file is removed only after the new file is added and read back.
# A legacy Markdown file is never removed here, and the pruner keeps it while
# no rules-<skill>.yml exists.

set -euo pipefail
shopt -s nullglob

PACK="${MOLT_DIR:-$HOME/.molt}"
LOCAL="${MOLT_LOCAL_DIR:-$HOME/.molt-local}"

STORE_SPEC="${MOLT_STORE:-}"
DRY_RUN=0
WORK=""

say() { printf '%s\n' "$*"; }

store() {
  MOLT_STORE="$STORE_SPEC" bash "$PACK/scripts/store.sh" "$@"
}

usage() {
  cat <<'EOF'
Migrate legacy store file names before the installer seeds and prunes.

  scripts/migrate-store.sh [--store <spec>] [--dry-run]

<skill>.yml becomes rules-<skill>.yml. A legacy <skill>.md is reported and
left in place; convert it with scripts/migrate_rule_store.py.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_SPEC="${2:?--store needs a backend specification}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "migrate-store: unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

list_files() {
  store list 2>/dev/null || true
}

read_file() {
  store read "$1" 2>/dev/null || true
}

has_file() {
  printf '%s\n' "$1" | grep -qx "$2"
}

main() {
  if ! store backend >/dev/null 2>&1; then
    say "migrate-store: no store configured; nothing to migrate"
    return 0
  fi

  local files
  files=$(list_files)

  WORK=$(mktemp -d)
  trap 'rm -rf "${WORK:-}"' EXIT

  local root dir skill old new md content readback migrated=0 legacy=0
  for root in "$PACK/skills" "$LOCAL/skills"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      skill=$(basename "$dir")
      [ "$skill" = "_template" ] && continue

      old="$skill.yml"
      new="rules-$skill.yml"
      md="$skill.md"

      if has_file "$files" "$new"; then
        continue
      fi

      if has_file "$files" "$old"; then
        content=$(read_file "$old")
        if [ -z "$content" ]; then
          say "  could not read $old; leaving it in place"
          continue
        fi
        printf '%s\n' "$content" > "$WORK/$new"
        if [ "$DRY_RUN" = 1 ]; then
          say "  would: migrate $old -> $new"
          migrated=$((migrated + 1))
          continue
        fi
        store write "$new" "$WORK/$new" >/dev/null
        readback=$(read_file "$new")
        if ! printf '%s\n' "$readback" | grep -q '^version: 1' ||
          ! printf '%s\n' "$readback" | grep -Eq '^[[:space:]]*- id:'; then
          say "  read-back failed for $new; keeping $old"
          continue
        fi
        store delete "$old" >/dev/null
        say "  migrated $old -> $new"
        migrated=$((migrated + 1))
        continue
      fi

      if has_file "$files" "$md"; then
        say "  legacy $md found; run scripts/migrate_rule_store.py --store $STORE_SPEC --skill $skill, then rerun"
        legacy=$((legacy + 1))
      fi
    done
  done

  if [ "$migrated" = 0 ] && [ "$legacy" = 0 ]; then
    say "migrate-store: no legacy rule files"
    return 0
  fi
  if [ "$legacy" -gt 0 ]; then
    say "migrate-store: $migrated migrated, $legacy legacy Markdown file(s) need conversion"
    # Seeding would write a fresh file next to the legacy one and the pruner
    # would then delete the learned Markdown. Stop the caller instead.
    return 3
  fi
  say "migrate-store: $migrated migrated"
}

main "$@"
