#!/usr/bin/env bash
# Keep the store's skill files in shape.
#
# Called by install.sh. A missing rules-<skill>.yml is created from the seed rules in
# SKILL.md. An existing file is never touched unless --reseed is set and the
# file still contains only seed evidence. Seeds enter as Probation with
# `seed:` evidence, per protocol/artifact.md.
#
#   scripts/seed-store.sh [--store <gist-id>] [--only <skill>] [--reseed]
#                          [--dir <path>] [--skeleton] [--dry-run]
#
# --dir renders the files into a local directory instead of the gist. The
# installer uses it to create the gist from exactly the skill files, with no
# README.md and no topic index. --skeleton omits the seed rules and leaves an
# empty rules list, for `--no-seed` installs.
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
OUT_DIR=""
SKELETON=0
DRY_RUN=0
WORK=""

say() { printf '%s\n' "$*"; }

usage() {
  cat <<'EOF'
Seed missing skill files and the store metadata from the pack.

  scripts/seed-store.sh [--store <gist-id>] [--only <skill>] [--reseed]
                        [--dir <path>] [--skeleton] [--dry-run]

Existing rules-<skill>.yml files are never overwritten. --reseed replaces a file only
when every note is still a seed note. --dir writes the rendered files locally
instead of touching the gist.
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_ID="${2:?--store needs a gist id}"; shift 2 ;;
    --only) ONLY="${2:?--only needs a skill name}"; shift 2 ;;
    --reseed) RESEED=1; shift ;;
    --dir) OUT_DIR="${2:?--dir needs a path}"; shift 2 ;;
    --skeleton) SKELETON=1; shift ;;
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
# molt

This gist is the shared rule store for molt. It holds one `rules-<skill>.yml`
file per skill, topic knowledge in `topic-<slug>.md`, and `topics.yml` once a
topic exists.

Schema: https://github.com/elpic/molt/blob/main/protocol/rules-format.md

The gist is unlisted, not private. Do not store secrets or confidential detail.
EOF
}

seed_rules() {
  local skill_md="$1" out="$2" skill="$3" prefix="$4"
  local seeds="$out.seeds" line text n=0
  # Each seed is one bullet. A bullet may wrap across indented lines in
  # SKILL.md; join them so the rule is not truncated at the first line.
  awk '
    /^### Seed rules/ { f = 1; next }
    f && /^## /      { f = 0 }
    f && /^- / {
      if (item != "") print item
      item = substr($0, 3)
      next
    }
    f && item != "" && /^[[:space:]]+[^[:space:]]/ {
      line = $0
      sub(/^[[:space:]]+/, "", line)
      item = item " " line
      next
    }
    END { if (item != "") print item }
  ' "$skill_md" > "$seeds"
  {
    printf '# molt, one file per skill. Schema: protocol/rules-format.md\n'
    printf 'version: 1\n'
    printf 'skill: %s\n' "$skill"
    printf 'prefix: %s\n' "$prefix"
    printf 'updated: %s\n' "$TODAY"
    if [ "$SKELETON" = 1 ] || [ ! -s "$seeds" ]; then
      printf 'rules: []\n'
    else
      printf 'rules:\n'
      while IFS= read -r line; do
        text="$line"
        # A YAML single-quoted scalar only needs doubled single quotes. Tabs
        # and carriage returns would change meaning or break the line, so
        # normalise them before quoting.
        text=$(printf '%s' "$text" | tr -d '\r' | tr '\t' ' ' | sed "s/'/''/g")
        case "$text" in
          *[[:cntrl:]]*)
            say "seed-store: control character in the seed for $skill; skipped"
            continue
            ;;
        esac
        n=$((n + 1))
        printf '  - id: %s%d\n' "$prefix" "$n"
        printf '    status: probation\n'
        printf '    confidence: 0.5\n'
        printf "    rule: '%s'\n" "$text"
        printf '    applies_to: [%s]\n' "$skill"
        printf '    scope: all\n'
        printf '    evidence:\n'
        printf '      - date: %s\n' "$TODAY"
        printf "        note: 'seed: unverified baseline. Confirm or retire after the first run.'\n"
      done < "$seeds"
    fi
  } > "$out"
  rm -f "$seeds"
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

is_pure_seed() {
  local body="$1" bad
  printf '%s\n' "$body" | grep -q '^version: 1' || return 1
  if printf '%s\n' "$body" | grep -q '^rules: \[\]'; then
    return 0
  fi
  printf '%s\n' "$body" | grep -Eq '^[[:space:]]*- id:' || return 1
  printf '%s\n' "$body" | grep -q 'seed:' || return 1
  if printf '%s\n' "$body" | grep -q 'status: active'; then
    return 1
  fi
  if printf '%s\n' "$body" | grep -q 'status: retired'; then
    return 1
  fi
  bad=$(printf '%s\n' "$body" | grep 'note:' | grep -v 'seed:' || true)
  [ -z "$bad" ]
}

# Render one file per skill into a local directory, with no gist involved.
render_all() {
  local out_dir="$1" root dir skill out rendered=0
  mkdir -p "$out_dir"
  if [ -z "$ONLY" ]; then
    readme_body > "$out_dir/molt.md"
  fi
  for root in "$PACK/skills" "$LOCAL/skills"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      skill=$(basename "$dir")
      [ "$skill" = "_template" ] && continue
      [ -n "$ONLY" ] && [ "$skill" != "$ONLY" ] && continue
      out="$out_dir/rules-$skill.yml"
      seed_rules "$dir/SKILL.md" "$out" "$skill" "$(prefix_for "$dir/SKILL.md" "$skill")"
      rendered=$((rendered + 1))
    done
  done
  say "seed-store: rendered $rendered skill file(s) into $out_dir"
}

main() {
  if [ -n "$OUT_DIR" ]; then
    render_all "$OUT_DIR"
    return 0
  fi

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

  if [ -z "$ONLY" ] && ! has_file "$files" "molt.md"; then
    readme_body > "$WORK/molt.md"
    write_file "molt.md" "$WORK/molt.md" add
    report "add molt.md" "added molt.md"
    added=$((added + 1))
  fi

  local root dir skill file out count current_skill
  for root in "$PACK/skills" "$LOCAL/skills"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      skill=$(basename "$dir")
      [ "$skill" = "_template" ] && continue
      [ -n "$ONLY" ] && [ "$skill" != "$ONLY" ] && continue

      file="rules-$skill.yml"
      out="$WORK/$file"
      seed_rules "$dir/SKILL.md" "$out" "$skill" "$(prefix_for "$dir/SKILL.md" "$skill")"
      count=$(grep -Ec '^[[:space:]]*- id:' "$out" || true)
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
