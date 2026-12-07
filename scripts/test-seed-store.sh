#!/usr/bin/env bash
# Seed rendering test. Runs seed-store.sh --dir against a temporary pack and
# parses the result, so a seed that would break YAML is caught before it lands
# in the gist.
#
#   /bin/bash scripts/test-seed-store.sh
#
# Needs python3 with pyyaml, which the Integration workflow installs.

set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
WORK=$(mktemp -d "${TMPDIR:-/tmp}/molt-seed-test.XXXXXX")
trap 'rm -rf "$WORK"' EXIT

fail() {
  printf 'FAIL: %s\n' "$*" >&2
  exit 1
}

pack="$WORK/pack"
mkdir -p "$pack/skills/demo"
cat > "$pack/skills/demo/SKILL.md" <<'MD'
---
name: demo
description: "A demo skill for the seed test."
prefix: DM
---

# Demo

## How this skill learns

### Seed rules (first write only)

- A single-line rule with an apostrophe, it's fine.

- A wrapped rule that starts here and continues on the next indented line
  with the rest of the sentence.
- A rule with a tab	inside it.

## Procedure

1. Do the thing.
MD

MOLT_DIR="$pack" MOLT_LOCAL_DIR="$WORK/local" \
  bash "$ROOT/scripts/seed-store.sh" --dir "$WORK/out" >/dev/null ||
  fail "seed-store.sh --dir failed"

[ -f "$WORK/out/molt.md" ] || fail "molt.md was not rendered"
[ -f "$WORK/out/rules-demo.yml" ] || fail "rules-demo.yml was not rendered"

python3 - "$WORK/out/rules-demo.yml" <<'PY' || fail "the rendered seed file is not valid YAML"
import sys

import yaml

with open(sys.argv[1], encoding="utf-8") as handle:
    doc = yaml.safe_load(handle)

rules = doc["rules"]
assert len(rules) == 3, f"expected 3 rules, got {len(rules)}"
assert [rule["id"] for rule in rules] == ["DM1", "DM2", "DM3"], rules

assert "it's fine." in rules[0]["rule"], rules[0]["rule"]
assert rules[1]["rule"] == (
    "A wrapped rule that starts here and continues on the next indented line "
    "with the rest of the sentence."
), rules[1]["rule"]
assert "\t" not in rules[2]["rule"], repr(rules[2]["rule"])
assert rules[2]["rule"] == "A rule with a tab inside it.", rules[2]["rule"]
PY

printf 'ok: seeds stay valid YAML, wrapped bullets join, and quotes and tabs survive\n'
