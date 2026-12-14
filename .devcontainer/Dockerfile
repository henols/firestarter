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

# GitHub CLI, Node.js 22 and Claude Code. They are installed here, not as devcontainer
# features, because features are applied after all Dockerfile steps: a change to any
# step would then reinstall them. Here they come from the build cache unless the apt
# step above changes.
RUN install -m 0755 -d /etc/apt/keyrings \
    && curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg \
        -o /etc/apt/keyrings/githubcli-archive-keyring.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" \
        > /etc/apt/sources.list.d/github-cli.list \
    && curl -fsSL https://deb.nodesource.com/gpgkey/nodesource-repo.gpg.key \
        | gpg --dearmor -o /etc/apt/keyrings/nodesource.gpg \
    && echo "deb [signed-by=/etc/apt/keyrings/nodesource.gpg] https://deb.nodesource.com/node_22.x nodistro main" \
        > /etc/apt/sources.list.d/nodesource.list \
    && apt-get update && apt-get install -y --no-install-recommends gh nodejs \
    && rm -rf /var/lib/apt/lists/* \
    && npm install -g @anthropic-ai/claude-code \
    && npm cache clean --force \
    && gh --version && node --version && claude --version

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
# a rebuild. The official installer script is used.
RUN curl -fsSL https://bun.sh/install | BUN_INSTALL=/usr/local bash \
    && /usr/local/bin/bun --version

# Install the standalone VS Code CLI at /usr/local/bin/code. devs-webadmin runs
# `code tunnel` with it to give remote access to this container. Its login and
# downloaded servers are in ~/.vscode/cli, which is a named volume (devcontainer.json).
RUN case "$(dpkg --print-architecture)" in \
        amd64) platform=x64 ;; \
        arm64) platform=arm64 ;; \
        *) echo "Unsupported architecture: $(dpkg --print-architecture)" >&2; exit 1 ;; \
    esac \
    && curl -fsSL --retry 2 "https://update.code.visualstudio.com/latest/cli-linux-$platform/stable" \
        | tar -xzO code > /usr/local/bin/code \
    && chmod 0755 /usr/local/bin/code \
    && /usr/local/bin/code --version

# Pre-create the persistent volume mount points owned by vscode, so Docker initialises
# new named volumes with that ownership instead of root.
RUN mkdir -p /home/vscode/.platformio /home/vscode/.config /home/vscode/.cache/pip /home/vscode/.claude \
        /home/vscode/.vscode/cli \
    && chown -R vscode:vscode /home/vscode/.platformio /home/vscode/.config /home/vscode/.cache/pip /home/vscode/.claude \
        /home/vscode/.vscode
