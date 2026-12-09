#!/usr/bin/env bash
# Run the behavior evals in evals/suites through promptfoo and OpenCode.
#
#   scripts/run-evals.sh                      # current working tree
#   MOLT_PROMPT_REF=v0.7.0 scripts/run-evals.sh   # baseline prompt from a tag
#   MOLT_EVAL_MODEL=openai/gpt-5 scripts/run-evals.sh
#   scripts/run-evals.sh --filter-pattern debugging
#   scripts/run-evals.sh --local            # suites in ~/.molt-local/evals
#
# Requires Node (npx) and an OpenCode model that is signed in. Results land in
# evals/results/ and a compact summary is appended to evals/history.jsonl.
# PROMPTFOO_VERSION pins the framework; override only on purpose.

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
VERSION="${PROMPTFOO_VERSION:-0.127.0}"
LABEL="${MOLT_EVAL_LABEL:-manual}"
REF="${MOLT_PROMPT_REF:-}"
CONCURRENCY="${MOLT_EVAL_CONCURRENCY:-2}"
LOCAL_DIR="${MOLT_LOCAL_DIR:-$HOME/.molt-local}"
RESULTS_DIR="${MOLT_EVAL_RESULTS_DIR:-$ROOT/evals/results}"
CONFIG="${MOLT_EVAL_CONFIG:-$ROOT/evals/promptfooconfig.yaml}"

LOCAL=0
PASSTHRU=()
for arg in "$@"; do
  case "$arg" in
    --local) LOCAL=1 ;;
    *) PASSTHRU+=("$arg") ;;
  esac
done

if [ "$LOCAL" = 1 ]; then
  local_evals="$LOCAL_DIR/evals"
  [ -d "$local_evals/suites" ] || {
    echo "run-evals: no local suites in $local_evals/suites" >&2
    exit 1
  }
  set -- "$local_evals"/suites/*.yaml
  [ -e "$1" ] || {
    echo "run-evals: no local suites in $local_evals/suites" >&2
    exit 1
  }
  CONFIG="$local_evals/promptfooconfig.yaml"
  {
    echo "description: local molt behavior evals"
    echo ""
    echo "prompts:"
    echo "  - '{{input}}'"
    echo ""
    echo "providers:"
    echo "  - id: file://$ROOT/evals/provider.js"
    echo "    label: local"
    echo ""
    echo "tests:"
    for file in "$@"; do
      echo "  - file://$file"
    done
    echo ""
    echo "evaluateOptions:"
    echo "  maxConcurrency: $CONCURRENCY"
  } > "$CONFIG"
  RESULTS_DIR="${MOLT_EVAL_RESULTS_DIR:-$local_evals/results}"
  export MOLT_EVAL_HISTORY="${MOLT_EVAL_HISTORY:-$local_evals/history.jsonl}"
fi

# Python assertions run through `python`; use python3 where that is the only name.
export PROMPTFOO_PYTHON="${PROMPTFOO_PYTHON:-python3}"

command -v npx >/dev/null 2>&1 || {
  echo "run-evals: npx is required (install Node.js)" >&2
  exit 1
}

mkdir -p "$RESULTS_DIR"
stamp=$(date -u +%Y%m%dT%H%M%SZ)
out="$RESULTS_DIR/${stamp}-${LABEL//\//-}.json"

echo "behavior evals · label $LABEL · ref ${REF:-working tree}"
[ -n "${MOLT_EVAL_MODEL:-}" ] && echo "model: $MOLT_EVAL_MODEL"

status=0
npx --yes "promptfoo@$VERSION" eval \
  -c "$CONFIG" \
  --no-cache --no-progress-bar \
  --max-concurrency "$CONCURRENCY" \
  -o "$out" ${PASSTHRU[@]+"${PASSTHRU[@]}"} || status=$?

if [ ! -f "$out" ]; then
  echo "run-evals: promptfoo wrote no results file" >&2
  exit 1
fi

echo "results_file=$out"

if [ "${MOLT_EVAL_SKIP_HISTORY:-0}" != "1" ]; then
  python3 "$ROOT/scripts/eval_history.py" record "$out" --label "$LABEL" ${REF:+--ref "$REF"}
  python3 "$ROOT/scripts/eval_history.py" report
fi

exit "$status"
