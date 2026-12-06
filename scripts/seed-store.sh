#!/usr/bin/env bash
# Seed <skill>.md files in the molt store from the seed rules in SKILL.md.
#
# Called by install.sh. Safe to re-run: a skill whose file already exists in the
# gist is left untouched. Seeds enter as Probation with `seed: unverified`
# evidence, per protocol/artifact.md.
#
#   scripts/seed-store.sh [--store <gist-id>] [--only <skill>] [--dry-run]
#
# The store id falls back to MOLT_STORE, then to the STORE: line in harness
# memory. Prefixes come from `prefix:` in SKILL.md frontmatter.

set -euo pipefail
shopt -s nullglob

PACK="${MOLT_DIR:-$HOME/.molt}"
LOCAL="${MOLT_LOCAL_DIR:-$HOME/.molt-local}"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
OPENCODE_DIR="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"
TODAY=$(date +%Y-%m-%d)

STORE_ID="${MOLT_STORE:-}"
ONLY=""
DRY_RUN=0

say() { printf '%s\n' "$*"; }

usage() {
  cat <<'EOF'
Seed missing skill files in the molt store from SKILL.md.

  scripts/seed-store.sh [--store <gist-id>] [--only <skill>] [--dry-run]

Existing <skill>.md files are never overwritten.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_ID="${2:?--store needs a gist id}"; shift 2 ;;
    --only) ONLY="${2:?--only needs a skill name}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "seed-store: unknown option: $1" >&2; usage >&2; exit 1 ;;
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

prefix_for() {
  local skill_md="$1" name="$2" p=""
  if [ -f "$skill_md" ]; then
    p=$(sed -n 's/^prefix:[[:space:]]*\([A-Za-z]\{1,3\}\).*/\1/p' "$skill_md" | head -n 1)
  fi
  if [ -z "$p" ]; then
    p=$(printf '%s' "$name" | tr '[:lower:]-' '[:upper:] ' | awk '{s="";for(i=1;i<=NF;i++)s=s substr($i,1,1);print s}')
  fi
  printf '%s' "$p"
}

seed_rules() {
  local skill_md="$1" out="$2" prefix="$3"
  {
    printf '# Rules — %s\n\n' "$(basename "$out" .md)"
    printf 'updated: %s\n\n' "$TODAY"
    printf '## Active\n\n_none_\n\n'
    printf '## Probation\n\n'
    awk -v p="$prefix" -v d="$TODAY" '
      /^### Seed rules/ { f = 1; next }
      f && /^## /      { f = 0 }
      f && /^- / {
        n++
        text = $0
        sub(/^- /, "", text)
        printf "- **%s%d** · 0.5 · %s\n", p, n, text
        printf "  - %s · seed: baseline practice, unverified. Confirm or retire after the first run.\n", d
      }
    ' "$skill_md"
    printf '\n## Retired\n\n_none_\n'
  } > "$out"
}

main() {
  discover_store
  if [ -z "$STORE_ID" ]; then
    say "seed-store: no store configured; nothing to seed"
    return 0
  fi
  if ! command -v gh >/dev/null 2>&1; then
    say "seed-store: gh not found; skipping seeding"
    return 0
  fi
  if ! gh auth status >/dev/null 2>&1; then
    say "seed-store: gh is not authenticated; skipping seeding"
    return 0
  fi

  local existing
  existing=$(gh gist view "$STORE_ID" --files 2>/dev/null || true)

  local work added=0 kept=0 root dir skill file
  work=$(mktemp -d)
  trap 'rm -rf "${work:-}"' EXIT

  for root in "$PACK/skills" "$LOCAL/skills"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      skill=$(basename "$dir")
      [ "$skill" = "_template" ] && continue
      [ -n "$ONLY" ] && [ "$skill" != "$ONLY" ] && continue

      file="$skill.md"
      if printf '%s\n' "$existing" | grep -qx "$file"; then
        kept=$((kept + 1))
        continue
      fi

      out="$work/$file"
      seed_rules "$dir/SKILL.md" "$out" "$(prefix_for "$dir/SKILL.md" "$skill")"

      local count
      count=$(grep -c '^- \*\*' "$out" || true)
      if [ "$DRY_RUN" = 1 ]; then
        say "  would: seed $file ($count rules)"
      else
        gh gist edit "$STORE_ID" --add "$out" >/dev/null
        say "  seeded $file ($count rules, probation)"
      fi
      added=$((added + 1))
    done
  done

  if [ "$added" = 0 ]; then
    say "seed-store: every skill is already seeded ($kept existing)"
  else
    say "seed-store: $added seeded, $kept already present"
  fi
}

main "$@"
