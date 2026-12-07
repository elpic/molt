#!/usr/bin/env bash
# Compatibility shim. History now lives in the store client, so the same
# command works for every backend.
#
#   scripts/gist-history.sh [skill] [--limit N] [--diff] [--store <spec>]

set -euo pipefail

DIR=$(cd "$(dirname "$0")" && pwd)
exec bash "$DIR/store.sh" history --format text "$@"
