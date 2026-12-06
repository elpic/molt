#!/usr/bin/env bash
# Keep the molt store's metadata and seed files in shape.
#
# Called by install.sh. A missing <skill>.md is created from the seed rules in
# SKILL.md. An existing file is never touched unless --reseed is set and the
# file still contains only seed evidence. Seeds enter as Probation with
# `seed:` evidence, per protocol/artifact.md.
#
#   scripts/seed-store.sh [--store <gist-id>] [--only <skill>] [--reseed] [--dry-run]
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
RESEED=0
DRY_RUN=0
WORK=""

say() { printf '%s\n' "$*"; }

usage() {
  cat <<'EOF'
Seed missing skill files and the store metadata from the pack.

  scripts/seed-store.sh [--store <gist-id>] [--only <skill>] [--reseed] [--dry-run]

Existing <skill>.md files are never overwritten. --reseed replaces a file only
when every evidence line is still a seed line, and upgrades the default
README.md and index.md.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_ID="${2:?--store needs a gist id}"; shift 2 ;;
    --only) ONLY="${2:?--only needs a skill name}"; shift 2 ;;
    --reseed) RESEED=1; shift ;;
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

readme_body() {
  cat <<'EOF'
# molt rules

This gist is the shared store for molt. It holds learned rules and topic
knowledge, not the skill procedures.

- `<skill>.md`: rules for one skill, in Active, Probation, and Retired sections.
- `topic-<slug>.md`: sourced domain knowledge, one topic per file.
- `index.md`: the topic router.

Every rule has an id, a confidence from 0 to 1, one imperative sentence, and
dated evidence.

Read a skill file with `gh gist view <gist-id> --filename <skill>.md --raw`.

This gist is unlisted, not private. Do not store secrets, client names, or
confidential details.

Protocol: https://github.com/elpic/molt/tree/main/protocol
EOF
}

index_body() {
  cat <<'EOF'
# Topic index

Topics are added on demand, when a task needs durable subject knowledge that is
not in the store yet. Each row names the file, confidence, last update, and when
to review it.

| Topic | File | Confidence | Updated | Review after |
|---|---|---|---|---|
EOF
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
        printf "  - %s · seed: unverified baseline. Confirm or retire after the first run.\n", d
      }
    ' "$skill_md"
    printf '\n## Retired\n\n_none_\n'
  } > "$out"
}

list_files() {
  gh gist view "$STORE_ID" --files 2>/dev/null || true
}

read_file() {
  gh gist view "$STORE_ID" --filename "$1" --raw 2>/dev/null || true
}

has_file() {
  printf '%s\n' "$1" | grep -qx "$2"
}

write_file() {
  local name="$1" src="$2" mode="$3"
  if [ "$DRY_RUN" = 1 ]; then
    return 0
  fi
  if [ "$mode" = "add" ]; then
    gh gist edit "$STORE_ID" --add "$src" >/dev/null
  else
    gh gist edit "$STORE_ID" --filename "$name" "$src" >/dev/null
  fi
}

report() {
  if [ "$DRY_RUN" = 1 ]; then
    say "  would: $1"
  else
    say "  $2"
  fi
}

is_default_readme() {
  local body="$1"
  [ "$(printf '%s\n' "$body" | sed '/^[[:space:]]*$/d' | wc -l | tr -d ' ')" = "1" ] &&
    printf '%s\n' "$body" | grep -qx '# molt rules'
}

has_topics() {
  printf '%s\n' "$1" | grep -q 'topic-'
}

is_pure_seed() {
  local body="$1" bad
  printf '%s\n' "$body" | grep -q '^- \*\*' || return 1
  printf '%s\n' "$body" | grep -q 'seed:' || return 1
  bad=$(printf '%s\n' "$body" | grep '^  - ' | grep -v 'seed:' || true)
  [ -z "$bad" ]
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

  local files
  files=$(list_files)

  WORK=$(mktemp -d)
  trap 'rm -rf "${WORK:-}"' EXIT

  local added=0 kept=0 replaced=0

  if [ -z "$ONLY" ]; then
    if ! has_file "$files" README.md; then
      readme_body > "$WORK/README.md"
      write_file README.md "$WORK/README.md" add
      report "add README.md" "added README.md"
      added=$((added + 1))
    else
      local current
      current=$(read_file README.md)
      if [ -n "$current" ] && is_default_readme "$current"; then
        readme_body > "$WORK/README.md"
        write_file README.md "$WORK/README.md" replace
        report "replace README.md" "replaced README.md"
        replaced=$((replaced + 1))
      fi
    fi

    if ! has_file "$files" index.md; then
      index_body > "$WORK/index.md"
      write_file index.md "$WORK/index.md" add
      report "add index.md" "added index.md"
      added=$((added + 1))
    else
      local current_index
      current_index=$(read_file index.md)
      if [ -n "$current_index" ] && ! has_topics "$current_index"; then
        index_body > "$WORK/index.md"
        write_file index.md "$WORK/index.md" replace
        report "replace index.md" "replaced index.md"
        replaced=$((replaced + 1))
      fi
    fi
  fi

  local root dir skill file out count current_skill
  for root in "$PACK/skills" "$LOCAL/skills"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      skill=$(basename "$dir")
      [ "$skill" = "_template" ] && continue
      [ -n "$ONLY" ] && [ "$skill" != "$ONLY" ] && continue

      file="$skill.md"
      out="$WORK/$file"
      seed_rules "$dir/SKILL.md" "$out" "$(prefix_for "$dir/SKILL.md" "$skill")"
      count=$(grep -c '^- \*\*' "$out" || true)
      if [ "$count" = 0 ]; then
        say "  skipped $file (no seeds)"
        continue
      fi

      if has_file "$files" "$file"; then
        if [ "$RESEED" = 1 ]; then
          current_skill=$(read_file "$file")
          if is_pure_seed "$current_skill"; then
            write_file "$file" "$out" replace
            report "reseed $file ($count rules)" "reseeded $file ($count rules, probation)"
            replaced=$((replaced + 1))
            continue
          fi
        fi
        kept=$((kept + 1))
        continue
      fi

      write_file "$file" "$out" add
      report "seed $file ($count rules)" "seeded $file ($count rules, probation)"
      added=$((added + 1))
    done
  done

  if [ "$added" = 0 ] && [ "$replaced" = 0 ]; then
    say "seed-store: every skill is already seeded ($kept existing)"
  else
    say "seed-store: $added added, $replaced replaced, $kept already present"
  fi
}

main "$@"
