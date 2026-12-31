# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository Structure

This is the meta repository for the Firestarter EPROM programmer project. The code is in four
submodules:

- `firestarter_fw/` — Arduino C++ firmware (PlatformIO). Read `firestarter_fw/CLAUDE.md`.
- `firestarter_app/` — Python host CLI application (pip package). Read `firestarter_app/CLAUDE.md`.
- `firestarter_ui/` — PySide6 desktop UI that runs the CLI. Read `firestarter_ui/CLAUDE.md`.
- `firestarter_protocol_tests/` — Tests of the firmware chip protocols against datasheet models. Read
  `firestarter_protocol_tests/CLAUDE.md`.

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

The tests of the chip protocols are in `firestarter_protocol_tests/` (see "How the code is
verified"). They take nothing from this repository.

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

## How the code is verified

| What | Repo | Command | CI |
|---|---|---|---|
| CLI, API, database generator | `firestarter_app` | `FIRESTARTER_DEV_TOOLS=1 pytest tests/ -n auto` | `ci.yml`, Python 3.11 |
| Firmware logic, refusals, high-voltage safety | `firestarter_fw` | `pio test -e native`, `pio test -e native_nodevtools`, `pytest tests/` | `build.yml` |
| Firmware handlers and host rows against datasheets | `firestarter_protocol_tests` | `./ptest all` (firmware at `../firestarter_fw`) | `./ptest selftest` only; `firmware.yml` is manual |
| Generated contract files | meta | `tools/protocol/sync_to_subrepos.sh --verify` | none |
| Host rows of the protocol tests | meta | `python3 tools/check_protocol_rows.py` | none |
| UI | `firestarter_ui` | `pytest` | its `CLAUDE.md` |

- The protocol tests are the only check of a chip protocol without a chip on the bench. They
  compile the real firmware handlers and run them against datasheet models of the baseline chips
  on the three shield profiles. Run `./ptest all` before and after a change in
  `firestarter_fw/src/proms/` and compare the reports. They check signals and timing, not
  voltages.
- `firestarter_protocol_tests/adapters/firestarter/rows.h` is a hand copy of the database rows of
  the baseline chips. A database change that moves the row of a baseline chip changes `rows.h`
  too. `tools/check_protocol_rows.py` resolves each baseline chip with the CLI code of the
  `firestarter_app` checkout and compares the pin map, the protocol, the flags, VPP, the pulse,
  the page size and the chip ID with `rows.h`. It exits 1 on a difference. No CI runs it.
- The datasheets are only in `firestarter_protocol_tests/datasheets/`, and only the cited ones
  (`tools/check_datasheets.py`, run by `./ptest selftest`).
- How `chip_database.json` and its override files work: `firestarter_app/CLAUDE.md`, "Database
  Pipeline".

## Meta-Repo Files

- Do not add a change log, a todo list or other tracking documents to the repositories. The GitHub
  releases and the issue tracker hold that information.
- The `devtest-triage` and `devtest-rootcause` skills work the `[dev test]` issues.
- `platformio.ini` at the root is generated by `.devcontainer/gen-platformio-ini.py` from
  `firestarter_fw/platformio.ini` (gitignored). Edit the firmware one.
- `firestarter.wiki/` is a local, gitignored clone of the GitHub wiki. Commit wiki changes in
  that clone, not in this repo.

## Writing Style (ASD-STE100)

Use the `asd-ste100` skill when it is relevant.

Comments, docstrings and messages carry no decision logs: no planning or phase tags, no change
history, no rejected alternatives, no issue numbers. Each sub-repo `CLAUDE.md` has the full rule
under "Comments and messages".
