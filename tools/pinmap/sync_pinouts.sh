#!/usr/bin/env bash
#
# Firestarter datasheet pinout sync: the DIP pinouts of the datasheets and the
# socket of the shield.
#
# Generation happens HERE, in the meta repo. The sub-repos receive the
# generated files only and never regenerate them.
#
# Source:              tools/pinmap/pinouts.toml
# Firmware artifact:   firestarter_fw/test/native/avr/_shared/ds_pinouts.h
# App artifact:        firestarter_app/tests/golden/datasheet_pinouts.json
#
# Idempotent: re-running with no change in the spec is a no-op.
#
#   sync_pinouts.sh            write the files into the sub-repos
#   sync_pinouts.sh --verify   write nothing; exit 1 if a sub-repo file drifted
#
# FS_ROOT and FA_ROOT override the submodule paths (for a worktree).
#
# Requirements: bash, python3 (3.11+), diff.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FS_ROOT="${FS_ROOT:-$SCRIPT_DIR/../../firestarter_fw}"
FA_ROOT="${FA_ROOT:-$SCRIPT_DIR/../../firestarter_app}"
FW_REL="test/native/avr/_shared/ds_pinouts.h"
APP_REL="tests/golden/datasheet_pinouts.json"

VERIFY=0
if [[ "${1:-}" == "--verify" ]]; then
    VERIFY=1
fi

out_dir="$(mktemp -d)"
trap 'rm -rf "$out_dir"' EXIT
python3 "$SCRIPT_DIR/pinouts.py" --spec "$SCRIPT_DIR/pinouts.toml" \
    --out-header "$out_dir/ds_pinouts.h" --out-json "$out_dir/datasheet_pinouts.json"

pairs=(
    "$out_dir/ds_pinouts.h|$FS_ROOT/$FW_REL|fw $FW_REL"
    "$out_dir/datasheet_pinouts.json|$FA_ROOT/$APP_REL|app $APP_REL"
)

if [[ "$VERIFY" == 1 ]]; then
    status=0
    for pair in "${pairs[@]}"; do
        IFS='|' read -r generated target label <<<"$pair"
        if ! diff -q "$generated" "$target" >/dev/null 2>&1; then
            echo "DRIFT: $label differs from tools/pinmap/pinouts.toml" >&2
            diff -u "$target" "$generated" >&2 || true
            status=1
        fi
    done
    if [[ "$status" == 0 ]]; then
        echo "OK: the sub-repos carry the pinouts of tools/pinmap/pinouts.toml."
    else
        echo "Run tools/pinmap/sync_pinouts.sh and commit the files in the sub-repos." >&2
    fi
    exit "$status"
fi

for pair in "${pairs[@]}"; do
    IFS='|' read -r generated target label <<<"$pair"
    mkdir -p "$(dirname "$target")"
    cp "$generated" "$target"
done
echo "OK: datasheet pinouts synced to the firmware and the app."
