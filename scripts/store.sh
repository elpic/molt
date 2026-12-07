#!/usr/bin/env bash
# The molt store client: one command surface for every backend.
#
#   scripts/store.sh list
#   scripts/store.sh read <name> [--rev <rev>]
#   scripts/store.sh write <name> <local-file>
#   scripts/store.sh delete <name>
#   scripts/store.sh history [<name>] [--limit N] [--format text|tsv] [--diff]
#   scripts/store.sh backend
#   scripts/store.sh open
#
# Backends are selected by the STORE: line in harness memory, or MOLT_STORE:
#
#   STORE: gist <id>                  a secret GitHub gist (default)
#   STORE: file <path>                a directory of files
#   STORE: cmd <program> [args...]    any program that implements this CLI
#
# The protocol is documented in protocol/backend.md. Exit codes: 0 success,
# 1 error, 2 unsupported operation for this backend.

set -euo pipefail
shopt -s nullglob

CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
OPENCODE_DIR="${OPENCODE_CONFIG_DIR:-$HOME/.config/opencode}"
CACHE_ROOT="${MOLT_CACHE_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/molt}"

BACKEND_KIND=""
BACKEND_VALUE=""
SPEC_OVERRIDE="${MOLT_STORE:-}"

say() { printf '%s\n' "$*"; }

usage() {
  cat <<'EOF'
Read and write the molt store through its backend.

  scripts/store.sh list
  scripts/store.sh read <name> [--rev <rev>]
  scripts/store.sh write <name> <local-file>
  scripts/store.sh delete <name>
  scripts/store.sh history [<name>] [--limit N] [--format text|tsv] [--diff]
  scripts/store.sh backend
  scripts/store.sh open

The backend comes from MOLT_STORE or the STORE: line:
  gist <id>, file <path>, or cmd <program> [args...].
EOF
}

trim() {
  local value="$1"
  value="${value#"${value%%[![:space:]]*}"}"
  value="${value%"${value##*[![:space:]]}"}"
  printf '%s' "$value"
}

normalize_spec() {
  local spec
  spec=$(trim "$1")
  case "$spec" in
    gist\ *) BACKEND_KIND="gist"; BACKEND_VALUE=$(trim "${spec#gist }") ;;
    file\ *) BACKEND_KIND="file"; BACKEND_VALUE=$(trim "${spec#file }") ;;
    cmd\ *)  BACKEND_KIND="cmd";  BACKEND_VALUE=$(trim "${spec#cmd }") ;;
    gist:*)  BACKEND_KIND="gist"; BACKEND_VALUE=$(trim "${spec#gist:}") ;;
    file:*)  BACKEND_KIND="file"; BACKEND_VALUE=$(trim "${spec#file:}") ;;
    cmd:*)   BACKEND_KIND="cmd";  BACKEND_VALUE=$(trim "${spec#cmd:}") ;;
    "")      return 1 ;;
    *)       BACKEND_KIND="gist"; BACKEND_VALUE="$spec" ;;
  esac
  if [ "$BACKEND_KIND" = "gist" ]; then
    BACKEND_VALUE="${BACKEND_VALUE##*/}"
    [ -n "$BACKEND_VALUE" ] || return 1
  fi
  return 0
}

discover_spec() {
  [ -n "$SPEC_OVERRIDE" ] && return 0
  local file line
  for file in "$CLAUDE_DIR/CLAUDE.md" "$OPENCODE_DIR/AGENTS.md"; do
    [ -f "$file" ] || continue
    line=$(sed -n 's/^STORE:[[:space:]]*\(.*\)$/\1/p' "$file" | head -n 1)
    if [ -n "$line" ]; then
      SPEC_OVERRIDE="$line"
      return 0
    fi
  done
  return 1
}

resolve_backend() {
  if ! discover_spec; then
    say "store: no store configured; run the installer with --store" >&2
    exit 1
  fi
  if ! normalize_spec "$SPEC_OVERRIDE"; then
    say "store: could not parse STORE: $SPEC_OVERRIDE" >&2
    exit 1
  fi
}

run_cmd_backend() {
  # Word splitting is intentional: cmd may be "python3 /path/backend.py".
  # shellcheck disable=SC2086
  $BACKEND_VALUE "$@"
}

gist_cache() {
  printf '%s/gist-%s' "$CACHE_ROOT" "$BACKEND_VALUE"
}

gist_sync_cache() {
  local dir
  dir=$(gist_cache)
  if [ -d "$dir/.git" ]; then
    git -C "$dir" pull --ff-only --quiet 2>/dev/null ||
      say "store: could not refresh the cache; using the cached copy" >&2
    return 0
  fi
  mkdir -p "$(dirname "$dir")"
  if command -v gh >/dev/null 2>&1; then
    gh gist clone "$BACKEND_VALUE" "$dir" >/dev/null 2>&1
  else
    git clone --quiet "https://gist.github.com/$BACKEND_VALUE.git" "$dir"
  fi
}

repo_dir() {
  case "$BACKEND_KIND" in
    gist) gist_cache ;;
    file) printf '%s' "$BACKEND_VALUE" ;;
    *) return 1 ;;
  esac
}

backend_list() {
  case "$BACKEND_KIND" in
    gist) gh gist view "$BACKEND_VALUE" --files ;;
    file)
      local file
      for file in "$BACKEND_VALUE"/*; do
        [ -f "$file" ] && basename "$file"
      done
      ;;
    cmd) run_cmd_backend list ;;
  esac
}

backend_read() {
  local name="$1" rev="${2:-}"
  case "$BACKEND_KIND" in
    gist)
      if [ -n "$rev" ]; then
        gist_sync_cache
        git -C "$(gist_cache)" show "$rev:$name"
      else
        gh gist view "$BACKEND_VALUE" --filename "$name" --raw
      fi
      ;;
    file)
      if [ -n "$rev" ]; then
        [ -d "$BACKEND_VALUE/.git" ] || return 2
        git -C "$BACKEND_VALUE" show "$rev:$name"
      else
        cat "$BACKEND_VALUE/$name"
      fi
      ;;
    cmd)
      if [ -n "$rev" ]; then
        run_cmd_backend read "$name" --rev "$rev"
      else
        run_cmd_backend read "$name"
      fi
      ;;
  esac
}

backend_write() {
  local name="$1" source="$2"
  case "$BACKEND_KIND" in
    gist)
      if gh gist view "$BACKEND_VALUE" --files 2>/dev/null | grep -qx "$name"; then
        gh gist edit "$BACKEND_VALUE" --filename "$name" "$source"
      else
        # gh gist edit --add names the file after the local path, so stage it
        # under the store name first.
        local stage
        stage=$(mktemp -d)
        cp "$source" "$stage/$name"
        gh gist edit "$BACKEND_VALUE" --add "$stage/$name"
        rm -rf "$stage"
      fi
      ;;
    file)
      mkdir -p "$BACKEND_VALUE"
      cp "$source" "$BACKEND_VALUE/$name"
      ;;
    cmd) run_cmd_backend write "$name" "$source" ;;
  esac
}

backend_delete() {
  local name="$1"
  case "$BACKEND_KIND" in
    gist) gh gist edit "$BACKEND_VALUE" --remove "$name" ;;
    file) rm -f "$BACKEND_VALUE/$name" ;;
    cmd) run_cmd_backend delete "$name" ;;
  esac
}

backend_history() {
  local name="$1" limit="$2" format="$3" diff="$4"
  local dir
  case "$BACKEND_KIND" in
    gist)
      gist_sync_cache
      dir=$(gist_cache)
      ;;
    file)
      [ -d "$BACKEND_VALUE/.git" ] || return 2
      dir="$BACKEND_VALUE"
      ;;
    cmd)
      if [ -n "$name" ]; then
        run_cmd_backend history "$name" --limit "$limit" --format "$format"
      else
        run_cmd_backend history --limit "$limit" --format "$format"
      fi
      return 0
      ;;
  esac

  local args=(log --format='%H%x09%cI%x09%s' --max-count="$limit")
  [ -n "$name" ] && args+=("--" "$name")

  if [ "$format" = "tsv" ]; then
    git -C "$dir" "${args[@]}"
    return 0
  fi

  local total
  total=$(git -C "$dir" rev-list --count HEAD)
  say "store $BACKEND_KIND $BACKEND_VALUE · $total revision(s)"
  say "cache $dir"
  [ -n "$name" ] && say "filter $name"
  say ""

  local revs rev when msg files file
  revs=$(git -C "$dir" "${args[@]}" | cut -f1)
  for rev in $revs; do
    when=$(git -C "$dir" log -1 --format='%cd' --date='format:%Y-%m-%d %H:%M' "$rev")
    msg=$(git -C "$dir" log -1 --format='%s' "$rev")
    [ -z "$msg" ] && msg="(no message)"
    say "$(printf '%.7s' "$rev")  $when  $msg"

    files=$(git -C "$dir" show --name-only --format= "$rev" | grep -E '\.(yml|md)$' || true)
    if [ -z "$files" ]; then
      say "    (no store files in this revision)"
    else
      for file in $files; do
        [ -n "$name" ] && [ "$file" != "$name" ] && continue
        say "    $file"
        git -C "$dir" show --format= --unified=3 --no-color "$rev" -- "$file" |
          sed 's/^/    /'
      done
    fi

    if [ "$diff" = 1 ]; then
      say ""
      git -C "$dir" show --format= --no-color "$rev" | sed 's/^/    /'
    fi
    say ""
  done
}

backend_open() {
  case "$BACKEND_KIND" in
    gist) gh gist view "$BACKEND_VALUE" --web ;;
    file) say "$BACKEND_VALUE" ;;
    cmd) run_cmd_backend open ;;
  esac
}

main() {
  local command="${1:-}"
  [ -n "$command" ] || { usage >&2; exit 1; }
  shift || true

  local name="" rev="" source="" limit=20 format=text diff=0
  local positional=()

  while [ $# -gt 0 ]; do
    case "$1" in
      --rev) rev="${2:?--rev needs a revision}"; shift 2 ;;
      --limit) limit="${2:?--limit needs a number}"; shift 2 ;;
      --format) format="${2:?--format needs text or tsv}"; shift 2 ;;
      --diff) diff=1; shift ;;
      --store) SPEC_OVERRIDE="$2"; shift 2 ;;
      -h|--help) usage; exit 0 ;;
      -*) say "store: unknown option: $1" >&2; usage >&2; exit 1 ;;
      *) positional+=("$1"); shift ;;
    esac
  done

  resolve_backend

  case "$command" in
    list)
      [ "${#positional[@]}" -eq 0 ] || { say "store: list takes no arguments" >&2; exit 1; }
      backend_list
      ;;
    read)
      [ "${#positional[@]}" -ge 1 ] || { say "store: read needs a file name" >&2; exit 1; }
      backend_read "${positional[0]}" "$rev"
      ;;
    write)
      [ "${#positional[@]}" -eq 2 ] || { say "store: write needs a file name and a local path" >&2; exit 1; }
      backend_write "${positional[0]}" "${positional[1]}"
      ;;
    delete)
      [ "${#positional[@]}" -eq 1 ] || { say "store: delete needs a file name" >&2; exit 1; }
      backend_delete "${positional[0]}"
      ;;
    history)
      [ "${#positional[@]}" -le 1 ] || { say "store: history takes one optional file name" >&2; exit 1; }
      name="${positional[0]:-}"
      backend_history "$name" "$limit" "$format" "$diff"
      ;;
    backend)
      say "$BACKEND_KIND $BACKEND_VALUE"
      ;;
    open)
      backend_open
      ;;
    *)
      say "store: unknown command: $command" >&2
      usage >&2
      exit 1
      ;;
  esac
}

main "$@"
