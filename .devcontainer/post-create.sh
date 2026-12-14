#!/usr/bin/env bash
set -e

echo "=== Generating platformio.ini wrapper ==="
python3 /workspaces/.devcontainer/gen-platformio-ini.py

echo "=== Installing Python CLI (dev mode) ==="
pip install -e '/workspaces/firestarter_app[py32]'

echo "=== Configuring git to use the gh credential helper ==="
# ~/.gitconfig is not in a volume, so set the helper again after each rebuild.
# The gh login is in the firestarter-config volume. If gh is not logged in, skip this step.
gh auth setup-git || echo "gh is not logged in: run 'gh auth login', then 'gh auth setup-git'"

echo "=== Initialising PlatformIO project dependencies ==="
cd /workspaces/firestarter_fw && pio pkg install

echo "=== Installing graphify skill (writes into ~/.claude volume) ==="
# graphify itself is installed in the image (Dockerfile); this step installs the
# skill/references into the ~/.claude named volume, which is only mounted at runtime.
graphify install

echo "=== Done ==="
