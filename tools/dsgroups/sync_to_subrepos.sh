#!/usr/bin/env bash
#
# Firestarter chip group sync: the chip groups of the firmware datasheet tests.
#
# Generation happens HERE, in the meta repo. The firmware receives the
# generated file only and never regenerates it.
#
# Source of the groups: firestarter_app (chip_database.json, EpromDatabase,
#                       chip_resolver)
# Operations and keys:  tools/dsgroups/ds_ops.toml
# Modeled rows:         tools/pinmap/ds_rows.toml (the "hosts" of a member)
# Firmware artifact:    firestarter_fw/test/native/avr/_shared/ds_groups.json
#
# Run --verify at each gitlink PR. A change of the app chip database shows as
# DRIFT. Then run the sync, commit the file in the firmware, and run the
# datasheet suites. The firmware release job runs the same check
# (ds_groups.py --check).
#
# Idempotent: re-running with no change in the app or the spec is a no-op.
#
#   sync_to_subrepos.sh            write the groups into the firmware
#   sync_to_subrepos.sh --verify   write nothing; exit 1 on drift
#
# FS_ROOT and FA_ROOT override the submodule paths (for a worktree).
#
# Requirements: bash, python3 (3.11+) with the firestarter_app dependencies.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FS_ROOT="${FS_ROOT:-$SCRIPT_DIR/../../firestarter_fw}"
FA_ROOT="${FA_ROOT:-$SCRIPT_DIR/../../firestarter_app}"
GEN=(python3 "$SCRIPT_DIR/ds_groups.py" --spec "$SCRIPT_DIR/ds_ops.toml" --app "$FA_ROOT")
REL="test/native/avr/_shared/ds_groups.json"
target="$FS_ROOT/$REL"

if [[ "${1:-}" == "--verify" ]]; then
    if "${GEN[@]}" --check "$target" >&2; then
        echo "OK: the firmware datasheet suites carry the chip groups that the app database gives."
        exit 0
    fi
    echo "DRIFT: fw $REL differs from what the app database gives." >&2
    echo "Run tools/dsgroups/sync_to_subrepos.sh, commit the file in the firmware, and run the datasheet suites." >&2
    exit 1
fi

mkdir -p "$(dirname "$target")"
"${GEN[@]}" --out "$target"
echo "OK: chip groups synced to the firmware."
