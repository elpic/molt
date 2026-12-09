#!/usr/bin/env bash
# Sandboxed installer test. No network, no real gist, no real harness config.
#
#   /bin/bash scripts/test-install.sh
#
# Runs under bash 3.2 on macOS, where an empty array expansion under `set -u`
# is an error. That is the regression this test exists to catch.

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
BASH_BIN="${BASH_BIN:-/bin/bash}"
WORK=$(mktemp -d "${TMPDIR:-/tmp}/molt-test.XXXXXX")
trap 'rm -rf "$WORK"' EXIT

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

ok() {
  printf 'ok: %s\n' "$*"
}

make_pack() {
  local dest="$1"
  mkdir -p "$dest"
  (cd "$ROOT" && tar -cf - --exclude=.git .) | (cd "$dest" && tar -xf -)
  git -C "$dest" init -q
  git -C "$dest" add -A
  git -C "$dest" -c user.email=test@example.com -c user.name=test commit -qm test
  git -C "$dest" branch -M main
  git -C "$dest" remote add origin "$dest"
  git -C "$dest" update-ref refs/remotes/origin/main HEAD
  git -C "$dest" branch --set-upstream-to=origin/main >/dev/null
}

make_fake_gh() {
  local dir="$1"
  mkdir -p "$dir"
  cat > "$dir/gh" <<'EOF'
#!/bin/sh
log="${FAKE_GH_LOG:-/dev/null}"
printf '%s\n' "$*" >> "$log"
if [ "${FAKE_GH_MODE:-fail}" = "auth-ok" ]; then
  case "$1" in
    auth) exit 0 ;;
    gist)
      case "$2" in
        view)
          filename=""
          prev=""
          for arg in "$@"; do
            case "$prev" in
              --filename) filename="$arg" ;;
            esac
            prev="$arg"
          done
          if [ -n "$filename" ]; then
            if [ -n "${FAKE_GIST_DIR:-}" ] && [ -f "$FAKE_GIST_DIR/$filename" ]; then
              cat "$FAKE_GIST_DIR/$filename"
              exit 0
            fi
            exit 1
          fi
          if [ -n "${FAKE_GIST_DIR:-}" ]; then
            (cd "$FAKE_GIST_DIR" && ls -1)
            exit 0
          fi
          if [ -n "${FAKE_GIST_FILES:-}" ]; then
            printf '%s\n' "$FAKE_GIST_FILES"
            exit 0
          fi
          exit 1
          ;;
        create)
          printf 'https://gist.github.com/fake/feedfacecafebeef\n'
          exit 0
          ;;
        edit)
          shift 2
          while [ $# -gt 0 ]; do
            case "$1" in
              --remove)
                printf 'removed %s\n' "$2" >> "$log"
                if [ -n "${FAKE_GIST_DIR:-}" ]; then rm -f "$FAKE_GIST_DIR/$2"; fi
                shift 2
                ;;
              --add)
                if [ "${FAKE_GH_SEED_FAIL:-0}" = 1 ]; then exit 1; fi
                printf 'added %s\n' "$2" >> "$log"
                if [ -n "${FAKE_GIST_DIR:-}" ]; then cp "$2" "$FAKE_GIST_DIR/$(basename "$2")"; fi
                shift 2
                ;;
              --filename)
                if [ "${FAKE_GH_SEED_FAIL:-0}" = 1 ]; then exit 1; fi
                printf 'wrote %s\n' "$2" >> "$log"
                if [ -n "${FAKE_GIST_DIR:-}" ]; then cp "$3" "$FAKE_GIST_DIR/$2"; fi
                shift 3
                ;;
              *) shift ;;
            esac
          done
          exit 0
          ;;
      esac
      ;;
  esac
fi
echo "fake gh: $*" >&2
exit 1
EOF
  chmod +x "$dir/gh"
}

write_memory() {
  local dir="$1" store="$2" unsynced="${3:-}"
  mkdir -p "$dir"
  {
    printf '# memory\n\n'
    printf '<!-- molt:config:start -->\n'
    printf 'STORE: gist %s\n' "$store"
    printf '<!-- molt:config:end -->\n'
    if [ -n "$unsynced" ]; then
      printf '\n<!-- molt:debugging:start -->\n'
      printf 'unsynced: true\n'
      printf '<!-- molt:debugging:end -->\n'
    fi
  } > "$dir/CLAUDE.md"
}

run_install() {
  local pack="$1" home="$2" out="$3"
  shift 3
  FAKE_GH_MODE="${FAKE_GH_MODE:-fail}" \
    FAKE_GH_LOG="${FAKE_GH_LOG:-}" \
    FAKE_GIST_FILES="${FAKE_GIST_FILES:-}" \
    FAKE_GIST_DIR="${FAKE_GIST_DIR:-}" \
    FAKE_GH_SEED_FAIL="${FAKE_GH_SEED_FAIL:-0}" \
    PATH="$home/bin:$PATH" \
    MOLT_DIR="$pack" \
    MOLT_LOCAL_DIR="$home/local" \
    CLAUDE_CONFIG_DIR="$home/claude" \
    OPENCODE_CONFIG_DIR="$home/opencode" \
    "$BASH_BIN" "$pack/install.sh" "$@" >"$out" 2>&1
}

test_default_install() {
  local home="$WORK/default" out="$WORK/default.log"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"
  write_memory "$home/claude" deadbeef yes

  FAKE_GH_MODE=auth-ok
  FAKE_GH_SEED_FAIL=1
  if ! run_install "$home/pack" "$home" "$out"; then
    cat "$out" >&2
    fail "installer exited non-zero with no arguments"
  fi
  if grep -q 'unbound variable' "$out"; then
    cat "$out" >&2
    fail "empty argument array broke the bootstrap re-exec"
  fi
  grep -q 'reusing store' "$out" || fail "store was not reused"
  grep -q 'unsynced molt blocks' "$out" || fail "unsynced queue was not reported"
  grep -q 'seeding did not finish' "$out" || fail "failed seeding was not tolerated"
  grep -q '^STORE: gist deadbeef' "$home/claude/CLAUDE.md" || fail "store pointer changed"
  [ -L "$home/claude/skills/debugging" ] || fail "Claude skill link missing"
  [ -L "$home/opencode/skills/debugging" ] || fail "OpenCode skill link missing"
  [ -L "$home/claude/commands/molt/sync.md" ] || fail "Claude sync command missing"
  [ -L "$home/opencode/commands/molt/sync.md" ] || fail "OpenCode sync command missing"
  [ -L "$home/opencode/plugins/molt-status" ] || fail "OpenCode status plugin link missing"
  FAKE_GH_MODE=fail
  FAKE_GH_SEED_FAIL=0
  ok "default install, store reuse, links, unsynced reporting, and seed failure"
}

test_new_store_holds_only_skill_files() {
  local home="$WORK/newstore" out="$WORK/newstore.log" log="$WORK/newstore.log.args"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"
  : > "$log"

  FAKE_GH_MODE=auth-ok
  FAKE_GH_LOG="$log"
  if ! run_install "$home/pack" "$home" "$out"; then
    cat "$out" >&2
    fail "installer exited non-zero while creating a store"
  fi

  grep -q 'gist create' "$log" || fail "no gist was created"
  if grep -q 'README.md' "$log" || grep -q 'index.md' "$log"; then
    cat "$log" >&2
    fail "the new store was created with README.md or index.md"
  fi
  grep -q 'molt.md' "$log" || fail "the new store was created without molt.md"
  grep -q 'rules-planning.yml' "$log" || fail "the new store was not created from skill files"
  grep -q '^STORE: gist feedfacecafebeef' "$home/claude/CLAUDE.md" || fail "created store id was not recorded"
  FAKE_GH_MODE=fail
  FAKE_GH_LOG=""
  ok "a new store is created with molt.md and YAML rule files, no README.md or topic index"
}

test_dirty_pack_refused() {
  local home="$WORK/dirty" out="$WORK/dirty.log"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"
  printf '\nlocal edit\n' >> "$home/pack/README.md"

  if run_install "$home/pack" "$home" "$out"; then
    cat "$out" >&2
    fail "installer updated a pack with local changes"
  fi
  grep -q 'local changes in the pack' "$out" || fail "dirty pack was not reported"
  grep -q 'move them to' "$out" || fail "dirty pack message did not point at the local layer"
  ok "a dirty pack is refused with a pointer to the local layer"
}

test_file_store() {
  local home="$WORK/filestore" out="$WORK/filestore.log" store="$WORK/filestore-data"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"

  if ! run_install "$home/pack" "$home" "$out" --store "file:$store"; then
    cat "$out" >&2
    fail "installer exited non-zero with a file store"
  fi

  [ -f "$store/molt.md" ] || fail "file store has no molt.md"
  ls "$store"/rules-*.yml >/dev/null 2>&1 || fail "file store has no rule files"
  grep -q "^STORE: file $store" "$home/claude/CLAUDE.md" || fail "file store pointer is missing"

  local before
  before=$(ls "$store" | sort)
  if ! run_install "$home/pack" "$home" "$out" --store "file:$store"; then
    cat "$out" >&2
    fail "second install with a file store failed"
  fi
  [ "$(ls "$store" | sort)" = "$before" ] || fail "a second install changed the file store"

  ok "a file store is created, seeded, pointed at, and reused"
}

test_prune_removes_extras() {
  local home="$WORK/prune" out="$WORK/prune.log" log="$WORK/prune.log.args"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"
  write_memory "$home/claude" deadbeef
  : > "$log"

  FAKE_GH_MODE=auth-ok
  FAKE_GH_LOG="$log"
  FAKE_GIST_FILES="README.md
index.md
rules-planning.yml
report-2026.md"
  if ! run_install "$home/pack" "$home" "$out"; then
    cat "$out" >&2
    fail "installer exited non-zero while pruning"
  fi

  grep -q 'removed README.md' "$log" || fail "README.md was not pruned"
  grep -q 'removed index.md' "$log" || fail "an index with no topics was not pruned"
  grep -q 'removed report-2026.md' "$log" || fail "a stray file was not pruned"
  if grep -q 'removed rules-planning.yml' "$log"; then
    fail "a skill file was pruned"
  fi

  # A topic makes topics.yml legitimate.
  : > "$log"
  FAKE_GIST_FILES="rules-planning.yml
topics.yml
topic-testing-strategy.md"
  if ! run_install "$home/pack" "$home" "$out"; then
    cat "$out" >&2
    fail "installer exited non-zero with a topic present"
  fi
  if grep -q 'removed topics.yml' "$log"; then
    fail "topics.yml was pruned while a topic existed"
  fi

  # --no-prune leaves the store alone.
  : > "$log"
  FAKE_GIST_FILES="README.md
rules-planning.yml"
  if ! run_install "$home/pack" "$home" "$out" --no-prune; then
    cat "$out" >&2
    fail "installer exited non-zero with --no-prune"
  fi
  if grep -q 'removed ' "$log"; then
    fail "--no-prune still removed files"
  fi
  FAKE_GH_MODE=fail
  FAKE_GH_LOG=""
  FAKE_GIST_FILES=""
  ok "pruning removes extras, keeps YAML skills, keeps a live topic index, and honours --no-prune"
}

test_flags_survive_reexec() {
  local home="$WORK/flags" out="$WORK/flags.log"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"

  if ! run_install "$home/pack" "$home" "$out" --store deadbeef --no-claude --no-commands --no-seed; then
    cat "$out" >&2
    fail "installer exited non-zero with flags"
  fi
  [ ! -e "$home/claude/skills" ] || fail "--no-claude was lost across the re-exec"
  [ ! -e "$home/opencode/commands/molt" ] || fail "--no-commands was lost across the re-exec"
  [ -L "$home/opencode/skills/debugging" ] || fail "OpenCode skill link missing"
  grep -q '^STORE: gist deadbeef' "$home/opencode/AGENTS.md" || fail "--store was lost across the re-exec"
  ok "flags survive the bootstrap re-exec"
}

test_dry_run() {
  local home="$WORK/dry" out="$WORK/dry.log"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"

  if ! run_install "$home/pack" "$home" "$out" --dry-run --no-store --no-config; then
    cat "$out" >&2
    fail "dry run exited non-zero"
  fi
  grep -q 'would:' "$out" || fail "dry run printed no planned actions"
  if grep -q 'restarting from the updated installer' "$out"; then
    fail "dry run restarted the installer"
  fi
  [ ! -e "$home/claude/skills" ] || fail "dry run created harness links"
  ok "dry run stays in the first process and writes nothing"
}

test_legacy_rule_migration() {
  local home="$WORK/legacy" out="$WORK/legacy.log" log="$WORK/legacy.log.args" gist="$WORK/legacy.gist"
  make_pack "$home/pack"
  make_fake_gh "$home/bin"
  write_memory "$home/claude" deadbeef
  mkdir -p "$gist"
  cat > "$gist/planning.yml" <<'YAML'
version: 1
skill: planning
prefix: PL
updated: 2026-12-01
rules:
  - id: PL7
    status: active
    rule: A learned planning rule that must survive the rename.
    applies_to: [planning]
    scope: all
    evidence:
      - date: 2026-12-01
        note: learned in a real run
YAML
  printf 'molt store\n' > "$gist/molt.md"
  : > "$log"

  FAKE_GH_MODE=auth-ok
  FAKE_GH_LOG="$log"
  FAKE_GIST_DIR="$gist"
  if ! run_install "$home/pack" "$home" "$out"; then
    cat "$out" >&2
    fail "installer exited non-zero while migrating a legacy store"
  fi

  grep -q 'migrated planning.yml -> rules-planning.yml' "$out" || fail "the legacy file was not migrated"
  [ -f "$gist/rules-planning.yml" ] || fail "rules-planning.yml was not written"
  grep -q 'PL7' "$gist/rules-planning.yml" || fail "the learned rule did not survive the migration"
  [ ! -f "$gist/planning.yml" ] || fail "the legacy file was not removed after migration"
  grep -q 'removed planning.yml' "$log" || fail "the legacy file was not removed through the API"

  # A legacy Markdown file cannot be migrated automatically. Seeding must not
  # create a replacement that lets the pruner delete the learned rules.
  local gist2="$WORK/legacy-md.gist" home2="$WORK/legacy-md" out2="$WORK/legacy-md.log" log2="$WORK/legacy-md.log.args"
  make_pack "$home2/pack"
  make_fake_gh "$home2/bin"
  write_memory "$home2/claude" deadbeef
  mkdir -p "$gist2"
  printf '# planning rules\n\n- a learned planning rule\n' > "$gist2/planning.md"
  printf 'molt store\n' > "$gist2/molt.md"
  : > "$log2"

  FAKE_GH_MODE=auth-ok
  FAKE_GH_LOG="$log2"
  FAKE_GIST_DIR="$gist2"
  if ! run_install "$home2/pack" "$home2" "$out2"; then
    cat "$out2" >&2
    fail "installer exited non-zero with a legacy Markdown rule file"
  fi

  grep -q 'legacy Markdown rule files need conversion' "$out2" || fail "the legacy Markdown file was not reported"
  [ -f "$gist2/planning.md" ] || fail "the legacy Markdown file was removed"
  [ ! -f "$gist2/rules-planning.yml" ] || fail "seeding ran next to a legacy Markdown file"
  if grep -q 'removed planning.md' "$log2"; then
    fail "pruning removed a legacy Markdown file"
  fi

  # When the rename fails, the pruner must keep the old file rather than
  # delete the only copy of the learned rules.
  local gist3="$WORK/legacy-fail.gist" home3="$WORK/legacy-fail" out3="$WORK/legacy-fail.log" log3="$WORK/legacy-fail.log.args"
  make_pack "$home3/pack"
  make_fake_gh "$home3/bin"
  write_memory "$home3/claude" deadbeef
  mkdir -p "$gist3"
  printf 'version: 1\nskill: planning\nrules:\n  - id: PL7\n    status: active\n' > "$gist3/planning.yml"
  printf 'molt store\n' > "$gist3/molt.md"
  : > "$log3"

  FAKE_GH_MODE=auth-ok
  FAKE_GH_SEED_FAIL=1
  FAKE_GH_LOG="$log3"
  FAKE_GIST_DIR="$gist3"
  if ! run_install "$home3/pack" "$home3" "$out3"; then
    cat "$out3" >&2
    fail "installer exited non-zero when the legacy rename failed"
  fi

  [ -f "$gist3/planning.yml" ] || fail "a failed migration lost the legacy file"
  grep -q 'kept planning.yml' "$out3" || fail "the pruner did not keep a legacy file with no replacement"

  FAKE_GH_MODE=fail
  FAKE_GH_SEED_FAIL=0
  FAKE_GH_LOG=""
  FAKE_GIST_DIR=""
  ok "a legacy rules file is migrated, a legacy Markdown file blocks seeding, and a failed rename is kept"
}

test_default_install
test_new_store_holds_only_skill_files
test_dirty_pack_refused
test_file_store
test_prune_removes_extras
test_legacy_rule_migration
test_flags_survive_reexec
test_dry_run

printf 'all installer tests passed under %s\n' "$("$BASH_BIN" --version | head -n 1)"
