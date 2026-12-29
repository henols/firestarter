# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Structure

This is the meta repository for the Firestarter EPROM programmer project. The code is in three
submodules:

- `firestarter_fw/` — Arduino C++ firmware (PlatformIO). Read `firestarter_fw/CLAUDE.md`.
- `firestarter_app/` — Python host CLI application (pip package). Read `firestarter_app/CLAUDE.md`.
- `firestarter_ui/` — PySide6 desktop UI that runs the CLI. Read `firestarter_ui/CLAUDE.md`.

Issues and user documentation are only in this repository (issue tracker and wiki). The
sub-repos have issues and the wiki turned off.

User documentation is only in the `firestarter` GitHub wiki. `README.md` links to it.

## Release Hazards

Two rules that are costly to get wrong, because getting them wrong publishes something.

- **The meta repository must never publish a GitHub Release — bare milestone tags only.** A meta
  release such as `v1.42` makes `fw` report the firmware as up to date for every older CLI,
  silently and permanently.
- **A version-tag push in `firestarter_fw` or `firestarter_app` PUBLISHES.** For the app it also uploads to PyPI, and a
  PyPI version can never be reused. Push a version tag only when the operator asks for a release.

To make a release, use the `release` skill. `RELEASING.md` is the runbook for a person.

Each sub-repo has one working branch, `main`. Branch from `main` and open pull requests to `main`.
`main` is the 3.3 line: the binary command frame and the firmware offload. A merge to `main`
publishes nothing. The tag is the version: no file holds it. The sub-repos release
independently. `firestarter_ui` publishes from its own `release.yml` (see its
`DEVELOPMENT.md`); the `release` skill does not cover it.

## System Overview

Firestarter programs EPROM, Flash and SRAM devices. It uses an Arduino and the RURP
(Relatively-Universal-ROM-Programmer) shield.

The CLI and the firmware must have the same `MAJOR.MINOR` version. A 3.3 CLI operates only 3.3
firmware.

## Code Generators (shared contract between firmware and CLI)

The firmware and the CLI share the message IDs, the command frame, the 27C EPROM rows and the
protocol table. Each has one `.toml` source in `tools/`. The generators are only in this
repository. **Never edit the generated files in a sub-repo** (for example `include/messages.h`,
`include/command_frame.h`, `firestarter/messages.py`, `firestarter/protocols.py`). The full
source-to-output table is in `DEVELOPMENT.md`.

```bash
tools/catalog/sync_to_subrepos.sh     # tools/catalog/messages.toml
tools/protocol/sync_to_subrepos.sh    # tools/protocol/{command_frame,eprom_rows,protocols}.toml
tools/protocol/sync_to_subrepos.sh --verify   # write nothing; exit 1 if a sub-repo file drifted
python3 tools/catalog/codegen.py --catalog tools/catalog/messages.toml --check   # validate only
```

`tools/pinmap/sync_to_subrepos.sh` writes the host pin maps of the firmware datasheet tests
(`test/native/avr/_shared/host_pin_maps.h`) from the app chip database, for the parts in
`tools/pinmap/ds_rows.toml`. Run `tools/pinmap/sync_to_subrepos.sh --verify` before each gitlink
PR: drift means an app pin map change that the firmware suites do not have yet.

`tools/pinmap/sync_pinouts.sh` writes the datasheet DIP pinouts of `tools/pinmap/pinouts.toml` into
the firmware (`test/native/avr/_shared/ds_pinouts.h`, the model wiring) and the app
(`tests/golden/datasheet_pinouts.json`, the pin-map test). It takes `--verify`.

`tools/dsgroups/sync_to_subrepos.sh` writes the chip groups of the firmware datasheet tests
(`test/native/avr/_shared/ds_groups.json`) from the app chip database and
`tools/dsgroups/ds_ops.toml`. Run its `--verify` before each gitlink PR too. The firmware release
job runs `ds_groups.py --check` and stops on drift.

In `tools/protocol/`, `codegen.py` makes the command frame, and `eprom_rows.py` and
`protocols.py` make the other two outputs. Each takes `--spec <toml> --check`.

The sync scripts validate, generate and write into `firestarter_fw/` and `firestarter_app/`. They
need `python3` (3.11+) and `ruff`. A second run with no source change writes nothing.

A contract change is one change across three repos:

1. Edit the `.toml` and run the sync script.
2. Commit the generated files in each sub-repo and open a PR there.
3. After the sub-repo PRs merge, commit the `.toml` change here and point the gitlinks at the
   merged sub-repo commits (commit message form: `chore: point the app gitlink at app main (app #173)`).

The chip database (`tools/build_db.py`) and `gen_sdp_bus_config.py` are in `firestarter_app`, not
here. `chip_database.json` is generated: never edit it by hand.

## Meta-Repo Files

- `CHANGELOG.md` is the only change log for all three parts. Keep a Changelog format. Add entries
  under `[Unreleased]`, and start each line with **CLI**, **Firmware** or **UI**.
- `VALIDATED-EPROMS.md` lists chips that passed `firestarter dev test` on hardware. The
  `devtest-triage` and `devtest-rootcause` skills maintain it and work the `[dev test]` issues.
- `platformio.ini` at the root is generated by `.devcontainer/gen-platformio-ini.py` from
  `firestarter_fw/platformio.ini` (gitignored). Edit the firmware one.
- `firestarter.wiki/` is a local, gitignored clone of the GitHub wiki. Commit wiki changes in
  that clone, not in this repo.

## Writing Style (ASD-STE100)

Use the `asd-ste100` skill when it is relevant.

Comments, docstrings and messages carry no decision logs: no planning or phase tags, no change
history, no rejected alternatives, no issue numbers. Each sub-repo `CLAUDE.md` has the full rule
under "Comments and messages".
