#!/usr/bin/env bash
set -e

echo "=== Generating platformio.ini wrapper ==="
python3 /workspaces/.devcontainer/gen-platformio-ini.py

echo "=== Installing Python CLI (dev mode) ==="
pip install -e /workspaces/firestarter_app

echo "=== Installing the desktop UI (dev mode) ==="
# After the CLI, so pip keeps the editable firestarter_app instead of a PyPI copy.
pip install -e '/workspaces/firestarter_ui[test]'

echo "=== Initialising PlatformIO project dependencies ==="
cd /workspaces/firestarter_fw && pio pkg install

echo "=== Done ==="
