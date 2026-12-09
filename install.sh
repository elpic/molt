#!/usr/bin/env bash
# molt installer: clone the pack, link the skills and commands, create the
# shared gist, and record the STORE pointer in harness memory. Idempotent.
#
#   curl -fsSL https://raw.githubusercontent.com/elpic/molt/main/install.sh | bash
#
# Flags:
#   --store <spec>      gist:<id>, file:<path>, cmd:<program>, or a bare gist id
#   --no-store          install skills only, do not create a gist
#   --no-seed           create the skill files without seed rules
#   --no-prune          keep extra files in the gist instead of removing them
#   --no-claude         skip Claude Code
#   --no-opencode       skip OpenCode
#   --no-commands       do not link the molt commands
#   --no-config         do not write the STORE pointer into memory files
#   --dir <path>        install directory (default: ~/.molt)
#   --dry-run           print actions, change nothing
#   -h, --help          show this help

set -euo pipefail
shopt -s nullglob

REPO_URL="https://github.com/elpic/molt.git"
MOLT_DIR="${MOLT_DIR:-$HOME/.molt}"
MOLT_LOCAL_DIR="${MOLT_LOCAL_DIR:-$HOME/.molt-local}"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
OPENCODE_DIR="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"

INSTALL_CLAUDE=1
INSTALL_OPENCODE=1
INSTALL_COMMANDS=1
CREATE_STORE=1
SEED_STORE=1
PRUNE_STORE=1
WRITE_CONFIG=1
DRY_RUN=0
STORE_SPEC="${MOLT_STORE:-}"

usage() {
  cat <<'EOF'
molt installer: clone the pack, link the skills and commands, create the
shared gist, and record the STORE pointer in harness memory. Idempotent.

  curl -fsSL https://raw.githubusercontent.com/elpic/molt/main/install.sh | bash

Flags:
  --store <spec>      gist:<id>, file:<path>, cmd:<program>, or a bare gist id
  --no-store          install skills only, do not create a gist
  --no-seed           create the skill files without seed rules
  --no-prune          keep extra files in the gist instead of removing them
  --no-claude         skip Claude Code
  --no-opencode       skip OpenCode
  --no-commands       do not link the molt commands
  --no-config         do not write the STORE pointer into memory files
  --dir <path>        install directory (default: ~/.molt)
  --dry-run           print actions, change nothing
  -h, --help          show this help
EOF
}

# Capture the original arguments before the parser shifts them. The bootstrap
# re-exec needs every flag, including --store and --dir.
BOOTSTRAP_ARGS=("$@")

while [ $# -gt 0 ]; do
  case "$1" in
    --store) STORE_SPEC="${2:?--store needs a backend specification}"; shift 2 ;;
    --no-store) CREATE_STORE=0; shift ;;
    --no-seed) SEED_STORE=0; shift ;;
    --no-prune) PRUNE_STORE=0; shift ;;
    --no-claude) INSTALL_CLAUDE=0; shift ;;
    --no-opencode) INSTALL_OPENCODE=0; shift ;;
    --no-commands) INSTALL_COMMANDS=0; shift ;;
    --no-config) WRITE_CONFIG=0; shift ;;
    --dir) MOLT_DIR="${2:?--dir needs a path}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "molt: unknown option: $1" >&2; usage >&2; exit 1 ;;
  esac
done

# Accept gist:<id>, file:<path>, cmd:<program>, a full gist URL, or a bare
# gist id, and store the canonical "kind value" form.
normalize_store() {
  local spec="$1" value
  case "$spec" in
    gist\ *|file\ *|cmd\ *) ;;
    gist:*|file:*|cmd:*) spec="${spec%%:*}"' '"${spec#*:}" ;;
    https://gist.github.com/*) spec="gist ${spec##*/}" ;;
    "") ;;
    *) spec="gist $spec" ;;
  esac
  if [ "${spec%% *}" = "gist" ]; then
    value="${spec#gist }"
    spec="gist ${value##*/}"
  fi
  printf '%s' "$spec"
}

STORE_SPEC=$(normalize_store "$STORE_SPEC")

store_kind() {
  printf '%s' "${STORE_SPEC%% *}"
}

store_value() {
  [ "$STORE_SPEC" = "$(store_kind)" ] && return 0
  printf '%s' "${STORE_SPEC#* }"
}

say() { printf '%s\n' "$*"; }
run() {
  if [ "$DRY_RUN" = 1 ]; then
    say "  would: $*"
  else
    "$@"
  fi
}

check_prereqs() {
  command -v git >/dev/null 2>&1 || { echo "molt: git is required" >&2; exit 1; }
}

clone_or_update() {
  if [ -d "$MOLT_DIR/.git" ]; then
    say "==> updating $MOLT_DIR"
    if [ -n "$(git -C "$MOLT_DIR" status --porcelain 2>/dev/null)" ]; then
      say "==> local changes in the pack; refusing to update"
      say "    move them to $MOLT_LOCAL_DIR or commit them on a branch"
      exit 1
    fi
    run git -C "$MOLT_DIR" pull --ff-only
  else
    say "==> cloning into $MOLT_DIR"
    run git clone --depth 1 "$REPO_URL" "$MOLT_DIR"
  fi
}

link_skills() {
  local dest="$1" label="$2"
  local roots=("$MOLT_DIR/skills" "$MOLT_LOCAL_DIR/skills")
  say "==> linking skills for $label ($dest)"

  [ -d "$MOLT_DIR/skills" ] || { [ "$DRY_RUN" = 1 ] || { echo "molt: $MOLT_DIR/skills missing" >&2; exit 1; }; }

  run mkdir -p "$dest"
  local root dir name
  for root in "${roots[@]}"; do
    [ -d "$root" ] || continue
    for dir in "$root"/*/; do
      name=$(basename "$dir")
      [ "$name" = "_template" ] && continue
      run ln -sfn "${dir%/}" "$dest/$name"
    done
  done

  # Remove links that point into this install but whose skill was deleted.
  for link in "$dest"/*; do
    [ -L "$link" ] || continue
    case "$(readlink "$link")" in
      "$MOLT_DIR"/skills/*|"$MOLT_LOCAL_DIR"/skills/*)
        if [ ! -e "$link" ]; then
          run rm -f "$link"
        fi
        ;;
    esac
  done
}

link_commands() {
  local dest="$1" label="$2"
  say "==> linking commands for $label ($dest/molt)"

  run mkdir -p "$dest/molt"
  local file
  for file in "$MOLT_DIR"/commands/molt/*.md; do
    run ln -sfn "$file" "$dest/molt/$(basename "$file")"
  done

  # Remove links whose command was deleted upstream.
  for file in "$dest"/molt/*; do
    [ -L "$file" ] || continue
    case "$(readlink "$file")" in
      "$MOLT_DIR"/commands/molt/*)
        [ -e "$file" ] || run rm -f "$file"
        ;;
    esac
  done
}

link_plugin() {
  [ "$INSTALL_OPENCODE" = 1 ] || return 0
  local src="$MOLT_DIR/plugins/opencode/molt-status"
  local dest="$OPENCODE_DIR/plugins/molt-status"
  [ -d "$src" ] || return 0

  say "==> linking the OpenCode status plugin ($dest)"
  run mkdir -p "$OPENCODE_DIR/plugins"
  if [ -L "$dest" ]; then
    run rm -f "$dest"
  elif [ -e "$dest" ]; then
    say "    keeping the existing $dest; compare it with $src"
    return 0
  fi
  run ln -sfn "$src" "$dest"
}

discover_store() {
  [ -n "$STORE_SPEC" ] && return 0
  local file line
  for file in "$CLAUDE_DIR/CLAUDE.md" "$OPENCODE_DIR/AGENTS.md"; do
    [ -f "$file" ] || continue
    line=$(sed -n 's/^STORE:[[:space:]]*\(.*\)$/\1/p' "$file" | head -n 1)
    if [ -n "$line" ]; then
      STORE_SPEC=$(normalize_store "$line")
      say "==> reusing store from $file"
      return 0
    fi
  done
}

create_store() {
  if [ -n "$STORE_SPEC" ]; then
    case "$(store_kind)" in
      file)
        local path
        path=$(store_value)
        if [ "$DRY_RUN" = 1 ]; then
          say "==> would create the file store at $path"
        else
          run mkdir -p "$path"
          say "==> using the file store at $path"
        fi
        ;;
      cmd)
        say "==> using the command store: $(store_value)"
        ;;
    esac
    return 0
  fi
  [ "$CREATE_STORE" = 1 ] || return 0

  if ! command -v gh >/dev/null 2>&1; then
    say "==> gh not found; skipping store creation (use --store <gist-id>)"
    return 0
  fi
  if ! gh auth status >/dev/null 2>&1; then
    say "==> gh is not authenticated; skipping store creation (use --store <gist-id>)"
    return 0
  fi

  say "==> creating a secret gist for the rules"
  local work files
  work=$(mktemp -d)
  trap 'rm -rf "${work:-}"' EXIT

  # Create the gist from the skill files themselves. A brand-new store holds
  # exactly what the protocol expects: molt.md and rules-<skill>.yml. No other README
  # and no topic index, which only exist as noise to prune later.
  local args=(--dir "$work")
  if [ "$SEED_STORE" = 1 ]; then
    bash "$MOLT_DIR/scripts/seed-store.sh" "${args[@]}" >/dev/null || true
  else
    bash "$MOLT_DIR/scripts/seed-store.sh" "${args[@]}" --skeleton >/dev/null || true
  fi

  files=("$work"/*.yml)
  if [ -f "$work/molt.md" ]; then
    files=("$work/molt.md" "${files[@]}")
  fi
  if [ "${#files[@]}" = 0 ]; then
    say "    no skill files to write; store creation skipped"
    rm -rf "$work"
    trap - EXIT
    return 0
  fi
  if [ "$DRY_RUN" = 1 ]; then
    STORE_SPEC="gist <new-gist-id>"
    say "  would: create gist with ${#files[@]} skill file(s), no README or topic index"
    rm -rf "$work"
    trap - EXIT
    return 0
  fi

  local url
  url=$(gh gist create --desc "molt" "${files[@]}")
  STORE_SPEC=$(normalize_store "$url")
  say "    $url"
  rm -rf "$work"
  trap - EXIT
}

# A store written by an older installer names rule files <skill>.yml or
# <skill>.md. Rename them before seeding and pruning, or the seed file replaces
# the learned rules and the pruner deletes the old one.
migrate_store() {
  [ "$SEED_STORE" = 1 ] || [ "$PRUNE_STORE" = 1 ] || return 0
  [ -n "$STORE_SPEC" ] || return 0
  [ -f "$MOLT_DIR/scripts/migrate-store.sh" ] || return 0

  local args=(--store "$STORE_SPEC")
  if [ "$DRY_RUN" = 1 ]; then
    args+=(--dry-run)
  fi
  local status=0
  bash "$MOLT_DIR/scripts/migrate-store.sh" "${args[@]}" || status=$?
  if [ "$status" = 3 ]; then
    # A legacy <skill>.md holds learned rules. Seeding would create a fresh
    # rules-<skill>.yml beside it and pruning would remove the original.
    say "==> legacy Markdown rule files need conversion; seeding and pruning skipped"
    say "    run scripts/migrate_rule_store.py, then rerun the installer"
    SEED_STORE=0
    PRUNE_STORE=0
  elif [ "$status" != 0 ]; then
    say "==> migration did not finish; legacy rule files are kept"
  fi
}

seed_store() {
  [ "$SEED_STORE" = 1 ] || return 0
  [ -n "$STORE_SPEC" ] || return 0
  [ -f "$MOLT_DIR/scripts/seed-store.sh" ] || return 0

  say "==> seeding the store from SKILL.md seed rules"
  local args=(--store "$STORE_SPEC")
  if [ "$DRY_RUN" = 1 ]; then
    args+=(--dry-run)
  fi
  if ! bash "$MOLT_DIR/scripts/seed-store.sh" "${args[@]}"; then
    say "==> seeding did not finish; each skill seeds on its first use"
  fi
}

# The store holds only what a run reads: rules-<skill>.yml and topic-*.md, plus
# topics.yml while topics exist. A gist made by an older installer carries a
# README.md, rule .md files, or an empty index.md; remove them here so the file
# set stays closed.
prune_store() {
  [ "$PRUNE_STORE" = 1 ] || return 0
  [ -n "$STORE_SPEC" ] || return 0
  [ -f "$MOLT_DIR/scripts/prune-store.sh" ] || return 0

  say "==> pruning files the store does not need"
  local args=(--store "$STORE_SPEC")
  if [ "$DRY_RUN" = 1 ]; then
    args+=(--dry-run)
  fi
  if ! bash "$MOLT_DIR/scripts/prune-store.sh" "${args[@]}"; then
    say "==> pruning did not finish; run /molt:sync later"
  fi
}

write_config() {
  local file="$1" slot="$2"
  local tmp
  tmp=$(mktemp)
  if [ -f "$file" ]; then
    sed '/<!-- molt:config:start -->/,/<!-- molt:config:end -->/d' "$file" > "$tmp"
  fi

  cat >> "$tmp" <<EOF

<!-- molt:config:start -->
## molt

STORE: $STORE_SPEC
MEMORY SLOT: $file

Portable skills live in $MOLT_DIR/skills. Before a matching task, read
\`rules-<skill>.yml\` with \`bash $MOLT_DIR/scripts/store.sh read rules-<skill>.yml\`,
follow the procedure, and write the change back through the same client afterwards.
The client resolves the backend; never call \`gh\` or the filesystem directly.
Each skill has a \`LEARNING.md\`; read it before acting and after every run.
Say so in one line before acting, so the user can see the skill in play:
\`molt: <skill> — <active> active, <probation> probation\`.
Commands: inspect, add, review, sync, doctor, new, history, clear under the \`molt/\` command folder.
If a molt block is unsynced, reconcile it at session start before using the rules.
See $MOLT_DIR/protocol/ for the loop, backend protocol, and fallback rules.
Never create a local rules file.
<!-- molt:config:end -->
EOF

  run mkdir -p "$(dirname "$file")"
  if [ "$DRY_RUN" = 1 ]; then
    say "  would: write STORE block to $file ($slot)"
  else
    mv "$tmp" "$file"
    say "    $file"
  fi
}

main() {
  check_prereqs
  clone_or_update

  # A git pull can replace this file while bash is still reading it. Restart
  # once from the updated copy so the rest of the run uses the new logic.
  if [ -z "${MOLT_BOOTSTRAPPED:-}" ] && [ "$DRY_RUN" = 0 ] && [ -f "$MOLT_DIR/install.sh" ]; then
    say "==> restarting from the updated installer"
    MOLT_BOOTSTRAPPED=1 exec bash "$MOLT_DIR/install.sh" ${BOOTSTRAP_ARGS[@]+"${BOOTSTRAP_ARGS[@]}"}
  fi

  discover_store
  create_store
  migrate_store
  seed_store
  prune_store

  if [ "$INSTALL_CLAUDE" = 1 ]; then
    link_skills "$CLAUDE_DIR/skills" "Claude Code"
    if [ "$INSTALL_COMMANDS" = 1 ]; then
      link_commands "$CLAUDE_DIR/commands" "Claude Code"
    fi
  fi
  if [ "$INSTALL_OPENCODE" = 1 ]; then
    link_skills "$OPENCODE_DIR/skills" "OpenCode"
    if [ "$INSTALL_COMMANDS" = 1 ]; then
      link_commands "$OPENCODE_DIR/commands" "OpenCode"
    fi
    link_plugin
  fi

  if [ "$WRITE_CONFIG" = 1 ]; then
    if [ -z "$STORE_SPEC" ]; then
      say "==> no store configured; skills installed but learning is off"
      say "    create a gist and re-run with --store <gist-id>"
    else
      say "==> recording the store pointer"
      if [ "$INSTALL_CLAUDE" = 1 ]; then
        write_config "$CLAUDE_DIR/CLAUDE.md" "Claude Code"
      fi
      if [ "$INSTALL_OPENCODE" = 1 ]; then
        write_config "$OPENCODE_DIR/AGENTS.md" "OpenCode"
      fi
    fi
  fi

  # Surface queued fallback changes. They reconcile at the start of the next
  # session; the installer cannot merge them without an agent.
  unsynced=0
  for file in "$CLAUDE_DIR/CLAUDE.md" "$OPENCODE_DIR/AGENTS.md"; do
    [ -f "$file" ] || continue
    if grep -q '^unsynced: true' "$file"; then
      unsynced=$((unsynced + 1))
    fi
  done
  if [ "$unsynced" -gt 0 ]; then
    say ""
    say "==> $unsynced memory file(s) contain unsynced molt blocks"
    say "    They reconcile at the start of the next session."
    say "    To force it now: /molt:sync (Claude Code) or /molt/sync (OpenCode)"
  fi

  say ""
  say "Done."
  if [ -d "$MOLT_DIR" ]; then
    say "Pack:  $MOLT_DIR"
    say "Molt:  $(git -C "$MOLT_DIR" describe --tags --abbrev=0 2>/dev/null || echo unknown)"
  fi
  if [ -n "$STORE_SPEC" ]; then
    say "Store: $STORE_SPEC"
  fi
  if [ "$INSTALL_COMMANDS" = 1 ]; then
    say "Try:   /molt:inspect in Claude Code, /molt/inspect in OpenCode"
  fi
  say "Next:  start a new session and ask what \`molt:debugging\` remembers."
}

main "$@"
