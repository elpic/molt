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
if [ "${FAKE_GH_MODE:-fail}" = "auth-ok" ]; then
  case "$1" in
    auth) exit 0 ;;
    gist)
      case "$2" in
        view) exit 0 ;;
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
  FAKE_GH_MODE=fail
  ok "default install, store reuse, links, unsynced reporting, and seed failure"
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

test_default_install
test_flags_survive_reexec
test_dry_run

printf 'all installer tests passed under %s\n' "$("$BASH_BIN" --version | head -n 1)"
