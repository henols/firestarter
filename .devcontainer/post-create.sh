#!/usr/bin/env bash
set -e

echo "=== Generating platformio.ini wrapper ==="
python3 /workspaces/.devcontainer/gen-platformio-ini.py

echo "=== Installing Python CLI (dev mode) ==="
pip install -e /workspaces/firestarter_app

echo "=== Installing the desktop UI (dev mode) ==="
# After the CLI, so pip keeps the editable firestarter_app instead of a PyPI copy.
pip install -e '/workspaces/firestarter_ui[test]'

echo "=== Configuring git to use the gh credential helper ==="
# ~/.gitconfig is not in a volume, so set the helper again after each rebuild.
# The gh login is in the firestarter-config volume. If gh is not logged in, skip this step.
gh auth setup-git || echo "gh is not logged in: run 'gh auth login', then 'gh auth setup-git'"

echo "=== Initialising PlatformIO project dependencies ==="
cd /workspaces/firestarter_fw && pio pkg install

echo "=== Done ==="
