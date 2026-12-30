#!/usr/bin/env bash
#
# Firestarter datasheet pinout sync: the DIP pinouts of the datasheets and the
# socket of the shield.
#
# Generation happens HERE, in the meta repo. The app receives the generated
# file only and never regenerates it.
#
# Source:              tools/pinmap/pinouts.toml
# App artifact:        firestarter_app/tests/golden/datasheet_pinouts.json
#
# Idempotent: re-running with no change in the spec is a no-op.
#
#   sync_pinouts.sh            write the file into the app
#   sync_pinouts.sh --verify   write nothing; exit 1 if the app file drifted
#
# FA_ROOT overrides the submodule path (for a worktree).
#
# Requirements: bash, python3 (3.11+), diff.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FA_ROOT="${FA_ROOT:-$SCRIPT_DIR/../../firestarter_app}"
APP_REL="tests/golden/datasheet_pinouts.json"

VERIFY=0
if [[ "${1:-}" == "--verify" ]]; then
    VERIFY=1
fi

out_dir="$(mktemp -d)"
trap 'rm -rf "$out_dir"' EXIT
generated="$out_dir/datasheet_pinouts.json"
target="$FA_ROOT/$APP_REL"
python3 "$SCRIPT_DIR/pinouts.py" --spec "$SCRIPT_DIR/pinouts.toml" --out-json "$generated"

if [[ "$VERIFY" == 1 ]]; then
    if ! diff -u "$target" "$generated" >&2; then
        echo "DRIFT: app $APP_REL differs from tools/pinmap/pinouts.toml" >&2
        echo "Run tools/pinmap/sync_pinouts.sh and commit the file in the app." >&2
        exit 1
    fi
    echo "OK: the app carries the pinouts of tools/pinmap/pinouts.toml."
    exit 0
fi

mkdir -p "$(dirname "$target")"
cp "$generated" "$target"
echo "OK: datasheet pinouts synced to the app."
