FROM mcr.microsoft.com/devcontainers/python:3.12

# PlatformIO requires udev rules and the user in the dialout group for serial access
# unzip is needed by the Bun installer below (it unzips its download) and is declared
# here rather than assumed from the base image.
# cmake, ninja-build and the arm-none-eabi packages build the py32f071 firmware.
# CI installs the same packages in firestarter_fw/.github/actions/build-py32f071.
# CI gets libstdc++-arm-none-eabi-newlib (the image links -lstdc++_nano) as a
# recommend of gcc-arm-none-eabi; --no-install-recommends here needs it named.
# libegl1, libgl1, libxkbcommon0, libfontconfig1 and libdbus-1-3 let PySide6 load, so the
# firestarter_ui tests run headless (QT_QPA_PLATFORM=offscreen). The libxcb-*,
# libxkbcommon-x11-0 and libwayland-cursor0 packages are the Qt xcb and Wayland platform
# plugins, so `firestarter-ui` opens a window on the forwarded display.
RUN apt-get update && apt-get install -y --no-install-recommends \
        udev \
        libusb-1.0-0 \
        avrdude \
        unzip \
        cmake \
        ninja-build \
        gcc-arm-none-eabi \
        binutils-arm-none-eabi \
        libnewlib-arm-none-eabi \
        libstdc++-arm-none-eabi-newlib \
        libegl1 \
        libgl1 \
        libxkbcommon0 \
        libfontconfig1 \
        libdbus-1-3 \
        libxcb-cursor0 \
        libxcb-icccm4 \
        libxcb-image0 \
        libxcb-keysyms1 \
        libxcb-render-util0 \
        libxcb-shape0 \
        libxcb-util1 \
        libxcb-xkb1 \
        libxkbcommon-x11-0 \
        libwayland-cursor0 \
    && rm -rf /var/lib/apt/lists/*

# Add vscode user to dialout for serial port access
RUN usermod -aG dialout vscode

# Install PlatformIO CLI
RUN pip install --no-cache-dir platformio

# Install uv (used to install Python tooling and to manage venvs)
RUN pip install --no-cache-dir uv

# Install Bun (required by the official Claude Code Discord channel plugin, whose MCP
# server runs on Bun). Installed system-wide at image-build time (as root) with
# BUN_INSTALL=/usr/local so the binary lands at /usr/local/bin/bun, which is already on
# PATH for every shell -- including the non-interactive, non-login shell that Claude
# Code's MCP launcher uses, since the plugin's .mcp.json declares the bare command name
# "bun". Nothing is written to ~/.bun, which is not a named volume and would not survive
# a rebuild. The node devcontainer feature's package manager is not available yet at
# Dockerfile build time (it is applied after this image builds), so the official
# installer script is used instead.
RUN curl -fsSL https://bun.sh/install | BUN_INSTALL=/usr/local bash \
    && /usr/local/bin/bun --version

# Pre-create persistent volume mount points owned by vscode so Docker initialises
# the named volumes with the correct ownership on first run (not as root).
RUN mkdir -p /home/vscode/.platformio /home/vscode/.config /home/vscode/.cache/pip /home/vscode/.claude \
    && chown -R vscode:vscode /home/vscode/.platformio /home/vscode/.config /home/vscode/.cache/pip /home/vscode/.claude
