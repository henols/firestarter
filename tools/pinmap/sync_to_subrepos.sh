#!/usr/bin/env bash
#
# Firestarter pin map sync: the host pin maps of the firmware datasheet tests.
#
# Generation happens HERE, in the meta repo. The firmware receives the
# generated header only and never regenerates it.
#
# Source of the maps:  firestarter_app (chip_database.json, pinouts.json,
#                      EpromDatabase.get_eprom, command_codec)
# Rows to generate:    tools/pinmap/ds_rows.toml (the parts the suites test)
# Firmware artifact:   firestarter_fw/test/native/avr/_shared/host_pin_maps.h
#
# Run --verify at each gitlink PR. An app change to a pin map that a suite
# uses shows as DRIFT. Then run the sync, commit the header in the firmware,
# and run the datasheet suites: a known failure can start to pass, or a test
# can start to fail.
#
# --verify also fails when a datasheet suite calls pin_map( without the
# marker "not a host map:" on that line or on the line above it. A suite
# takes its maps from host_pin_maps.h. A hand map must say why it is not a
# host map.
#
# Idempotent: re-running with no change in the app or the spec is a no-op.
#
#   sync_to_subrepos.sh            write the header into the firmware
#   sync_to_subrepos.sh --verify   write nothing; exit 1 on drift or an
#                                  unmarked hand map
#
# FS_ROOT and FA_ROOT override the submodule paths (for a worktree).
#
# Requirements: bash, python3 (3.11+) with the firestarter_app dependencies, diff.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FS_ROOT="${FS_ROOT:-$SCRIPT_DIR/../../firestarter_fw}"
FA_ROOT="${FA_ROOT:-$SCRIPT_DIR/../../firestarter_app}"
GEN=(python3 "$SCRIPT_DIR/ds_pin_maps.py" --spec "$SCRIPT_DIR/ds_rows.toml" --app "$FA_ROOT")
REL="test/native/avr/_shared/host_pin_maps.h"
SUITES="$FS_ROOT/test/native/avr"

VERIFY=0
if [[ "${1:-}" == "--verify" ]]; then
    VERIFY=1
fi

out_dir="$(mktemp -d)"
trap 'rm -rf "$out_dir"' EXIT
generated="$out_dir/host_pin_maps.h"
"${GEN[@]}" --out "$generated"
target="$FS_ROOT/$REL"

# Each pin_map( call in a datasheet suite, with no marker on its line or the
# line above it. A longer name that ends in pin_map (assert_pin_map) is not a
# pin map.
unmarked="$(
    for file in "$SUITES"/test_ds_*/*.cpp "$SUITES"/test_ds_*/*.h; do
        [[ -e "$file" ]] || continue
        awk -v f="${file#"$FS_ROOT"/}" '
            /(^|[^_A-Za-z0-9])pin_map\(/ && $0 !~ /not a host map:/ && prev !~ /not a host map:/ { print f ":" FNR ": " $0 }
            { prev = $0 }
        ' "$file"
    done
)"

if [[ "$VERIFY" == 1 ]]; then
    status=0
    if ! diff -q "$generated" "$target" >/dev/null 2>&1; then
        echo "DRIFT: fw $REL differs from what the app database gives for tools/pinmap/ds_rows.toml" >&2
        diff -u "$target" "$generated" >&2 || true
        echo "Run tools/pinmap/sync_to_subrepos.sh, commit the header in the firmware, and run the datasheet suites." >&2
        status=1
    fi
    if [[ -n "$unmarked" ]]; then
        echo "UNMARKED: a datasheet suite builds a pin map by hand without 'not a host map:':" >&2
        echo "$unmarked" >&2
        echo "Use HOST_<id>.bus from $REL (add the part to tools/pinmap/ds_rows.toml), or give the reason." >&2
        status=1
    fi
    if [[ "$status" == 0 ]]; then
        echo "OK: the firmware datasheet suites carry the pin maps that the app database gives."
    fi
    exit "$status"
fi

mkdir -p "$(dirname "$target")"
cp "$generated" "$target"
if [[ -n "$unmarked" ]]; then
    echo "WARNING: hand pin maps without 'not a host map:' (--verify fails):" >&2
    echo "$unmarked" >&2
fi
echo "OK: host pin maps synced to the firmware."
