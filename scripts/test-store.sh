#!/usr/bin/env bash
# Store client test. No network: the gist backend runs against a fake gh that
# maps to a local directory and a local git repository.
#
#   /bin/bash scripts/test-store.sh

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d "${TMPDIR:-/tmp}/molt-store-test.XXXXXX")
trap 'rm -rf "$WORK"' EXIT

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

ok() {
  printf 'ok: %s\n' "$*"
}

make_fake_gh() {
  local dir="$1"
  mkdir -p "$dir"
  cat > "$dir/gh" <<'EOF'
#!/bin/sh
case "$1" in
  gist)
    case "$2" in
      view)
        filename=""
        prev=""
        for arg in "$@"; do
          [ "$prev" = "--filename" ] && filename="$arg"
          prev="$arg"
        done
        if [ -n "$filename" ]; then
          [ -f "$FAKE_GIST_DIR/$filename" ] || exit 1
          cat "$FAKE_GIST_DIR/$filename"
          exit 0
        fi
        for arg in "$@"; do
          [ "$arg" = "--web" ] && { printf 'https://gist.github.com/fake\n'; exit 0; }
        done
        (cd "$FAKE_GIST_DIR" && ls -1)
        exit 0
        ;;
      edit)
        shift 2
        while [ $# -gt 0 ]; do
          case "$1" in
            --remove) rm -f "$FAKE_GIST_DIR/$2"; shift 2 ;;
            --filename)
              cp "$3" "$FAKE_GIST_DIR/$2"
              shift 3
              ;;
            --add)
              cp "$2" "$FAKE_GIST_DIR/$(basename "$2")"
              shift 2
              ;;
            *) shift ;;
          esac
        done
        exit 0
        ;;
      clone)
        git clone --quiet "$FAKE_GIST_REPO" "$4"
        exit 0
        ;;
    esac
    ;;
esac
echo "fake gh: $*" >&2
exit 1
EOF
  chmod +x "$dir/gh"
}

test_file_backend() {
  local store="$WORK/file-store"
  mkdir -p "$store"
  printf 'first\n' > "$store/rules-demo.yml"
  printf 'second\n' > "$WORK/source.yml"

  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" backend |
    grep -qx "file $store" || fail "backend did not report the file backend"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" list |
    grep -qx 'rules-demo.yml' || fail "list missed a file"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" read rules-demo.yml |
    grep -qx 'first' || fail "read returned the wrong content"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" write rules-other.yml "$WORK/source.yml"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" read rules-other.yml |
    grep -qx 'second' || fail "write did not persist"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" delete rules-other.yml
  [ ! -f "$store/rules-other.yml" ] || fail "delete did not remove the file"

  if MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" history >/dev/null 2>&1; then
    fail "history succeeded on a store that is not a git repository"
  else
    [ "$?" = 2 ] || fail "history should exit 2 when unsupported"
  fi
  ok "file backend lists, reads, writes, deletes, and reports unsupported history"
}

test_file_history() {
  local store="$WORK/file-git"
  mkdir -p "$store"
  git -C "$store" init -q
  git -C "$store" config user.email test@example.com
  git -C "$store" config user.name test
  printf 'version: 1\nrules: []\n' > "$store/rules-demo.yml"
  git -C "$store" add -A
  git -C "$store" commit -qm "seed"
  printf 'version: 1\nrules:\n  - id: DM1\n' > "$store/rules-demo.yml"
  git -C "$store" add -A
  git -C "$store" commit -qm "add DM1"
  local first
  first=$(git -C "$store" rev-list --max-parents=0 HEAD)

  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" history --format tsv > "$WORK/history.tsv"
  grep -q 'add DM1' "$WORK/history.tsv" || fail "history missed a revision"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" read rules-demo.yml --rev "$first" > "$WORK/old.yml"
  grep -q 'rules: \[\]' "$WORK/old.yml" || fail "read --rev returned the current file, not the revision"
  MOLT_STORE="file $store" bash "$ROOT/scripts/store.sh" history --format text > "$WORK/history.txt"
  grep -q 'add DM1' "$WORK/history.txt" || fail "text history missed a revision"
  ok "file backend reads history and revisions from git"
}

test_cmd_backend() {
  local store="$WORK/cmd-store"
  mkdir -p "$store"
  local spec="cmd python3 $ROOT/scripts/backend-template.py $store"

  printf 'version: 1\nrules: []\n' > "$WORK/seed.yml"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" write rules-demo.yml "$WORK/seed.yml"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" list |
    grep -qx 'rules-demo.yml' || fail "cmd backend list failed"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" read rules-demo.yml |
    grep -q 'rules: \[\]' || fail "cmd backend read failed"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" delete rules-demo.yml
  [ ! -f "$store/rules-demo.yml" ] || fail "cmd backend delete failed"
  ok "cmd backend delegates to a Python program"
}

test_discovery() {
  local store="$WORK/discovered"
  mkdir -p "$store" "$WORK/memory"
  printf 'x\n' > "$store/rules-demo.yml"
  {
    printf '# memory\n\n'
    printf '<!-- molt:config:start -->\n'
    printf 'STORE: file %s\n' "$store"
    printf '<!-- molt:config:end -->\n'
  } > "$WORK/memory/CLAUDE.md"

  CLAUDE_CONFIG_DIR="$WORK/memory" \
    bash "$ROOT/scripts/store.sh" list |
    grep -qx 'rules-demo.yml' || fail "STORE: file was not discovered from memory"
  ok "the STORE: line selects a backend"
}

test_gist_backend() {
  local gist="$WORK/gist" repo="$WORK/gist-repo"
  mkdir -p "$gist" "$repo"
  printf 'version: 1\nrules: []\n' > "$gist/rules-demo.yml"
  printf 'molt\n' > "$gist/molt.md"

  cp -R "$gist/." "$repo/"
  git -C "$repo" init -q
  git -C "$repo" config user.email test@example.com
  git -C "$repo" config user.name test
  git -C "$repo" add -A
  git -C "$repo" commit -qm "seed"
  printf 'version: 1\nrules:\n  - id: DM1\n' > "$repo/rules-demo.yml"
  git -C "$repo" add -A
  git -C "$repo" commit -qm "add DM1"

  mkdir -p "$WORK/bin"
  make_fake_gh "$WORK/bin"

  local env_path="$WORK/bin:$PATH"
  PATH="$env_path" FAKE_GIST_DIR="$gist" FAKE_GIST_REPO="$repo" \
    MOLT_STORE="gist abc123" MOLT_CACHE_DIR="$WORK/cache" \
    bash "$ROOT/scripts/store.sh" backend |
    grep -qx 'gist abc123' || fail "gist backend was not reported"
  PATH="$env_path" FAKE_GIST_DIR="$gist" FAKE_GIST_REPO="$repo" \
    MOLT_STORE="gist abc123" MOLT_CACHE_DIR="$WORK/cache" \
    bash "$ROOT/scripts/store.sh" list |
    grep -qx 'molt.md' || fail "gist list missed a file"
  PATH="$env_path" FAKE_GIST_DIR="$gist" FAKE_GIST_REPO="$repo" \
    MOLT_STORE="gist abc123" MOLT_CACHE_DIR="$WORK/cache" \
    bash "$ROOT/scripts/store.sh" read rules-demo.yml |
    grep -q 'rules: \[\]' || fail "gist read failed"

  printf 'version: 1\nrules:\n  - id: DM2\n' > "$WORK/new.yml"
  PATH="$env_path" FAKE_GIST_DIR="$gist" FAKE_GIST_REPO="$repo" \
    MOLT_STORE="gist abc123" MOLT_CACHE_DIR="$WORK/cache" \
    bash "$ROOT/scripts/store.sh" write rules-demo.yml "$WORK/new.yml"
  grep -q 'DM2' "$gist/rules-demo.yml" || fail "gist write did not reach the store"

  PATH="$env_path" FAKE_GIST_DIR="$gist" FAKE_GIST_REPO="$repo" \
    MOLT_STORE="gist abc123" MOLT_CACHE_DIR="$WORK/cache" \
    bash "$ROOT/scripts/store.sh" history --format tsv > "$WORK/gist-history.tsv"
  grep -q 'add DM1' "$WORK/gist-history.tsv" || fail "gist history missed a revision"

  PATH="$env_path" FAKE_GIST_DIR="$gist" FAKE_GIST_REPO="$repo" \
    MOLT_STORE="gist abc123" MOLT_CACHE_DIR="$WORK/cache" \
    bash "$ROOT/scripts/store.sh" delete molt.md
  [ ! -f "$gist/molt.md" ] || fail "gist delete did not reach the store"
  ok "gist backend lists, reads, writes, deletes, and reads history"
}

test_memory_backend() {
  local state="$WORK/memory-store.json"
  local spec="cmd python3 $ROOT/scripts/backend_memory.py"
  export MOLT_MEMORY_STATE="$state"

  printf 'version: 1\nrules: []\n' > "$WORK/memory.yml"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" write rules-demo.yml "$WORK/memory.yml"
  [ -f "$state" ] || fail "the memory backend did not persist its state file"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" list |
    grep -qx 'rules-demo.yml' || fail "memory backend list failed"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" read rules-demo.yml |
    grep -q 'rules: \[\]' || fail "memory backend read failed"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" history --format tsv > "$WORK/memory-history.tsv"
  grep -q 'memory: write' "$WORK/memory-history.tsv" || fail "memory backend history failed"
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" delete rules-demo.yml
  MOLT_STORE="$spec" bash "$ROOT/scripts/store.sh" list > "$WORK/memory-list.txt"
  if grep -qx 'rules-demo.yml' "$WORK/memory-list.txt"; then
    fail "memory backend delete failed"
  fi

  unset MOLT_MEMORY_STATE
  ok "memory backend persists list, read, write, delete, and history across processes"
}

test_file_backend
test_memory_backend
test_file_history
test_cmd_backend
test_discovery
test_gist_backend

printf 'all store tests passed\n'
