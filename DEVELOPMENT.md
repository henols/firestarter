<p align="left"><img src="https://raw.githubusercontent.com/henols/firestarter/main/images/branding/firestarter_logo_horizontal.png" alt="Firestarter EPROM Programmer" width="400"></p>

# Development

This document tells you how the parts of Firestarter fit together for a developer, and how to run
the code generators of this repository. To use Firestarter, refer to the
[wiki](https://github.com/henols/firestarter/wiki).

## The repositories

Clone this repository with its submodules:

```bash
git clone --recurse-submodules https://github.com/henols/firestarter.git
```

| Submodule | Build and test |
|---|---|
| `firestarter_app` | [DEVELOPMENT.md](https://github.com/henols/firestarter_app/blob/main/DEVELOPMENT.md) |
| `firestarter_fw` | [DEVELOPMENT.md](https://github.com/henols/firestarter_fw/blob/main/DEVELOPMENT.md) |
| `firestarter_ui` | [DEVELOPMENT.md](https://github.com/henols/firestarter_ui/blob/main/DEVELOPMENT.md) |

Each sub-repository has one working branch, `main`. Send a pull request to the repository that
has the code. A release is a version tag; [RELEASING.md](RELEASING.md) tells how.

## Code generators

The firmware and the CLI must agree on the message IDs, the command frame and the protocol table. Each of these has
one source file in this repository. A generator writes the C++ header for the firmware and the
Python module for the CLI from it.

**Generate only here.** Never edit a generated file in a sub-repository. The sub-repositories do
not have the generators.

| Source | Firmware output | CLI output |
|---|---|---|
| `tools/catalog/messages.toml` | `include/messages.h` | `firestarter/messages.py` |
| `tools/protocol/command_frame.toml` | `include/command_frame.h`, `test/native/avr/test_command_decode/command_vectors.h` | `firestarter/command_frame.py`, `tests/golden/command_vectors.json` |
| `tools/protocol/eprom_rows.toml` | `include/eprom_rows.h` | `firestarter/eprom_rows.py` |
| `tools/protocol/protocols.toml` | `include/proto_constants.h` | `firestarter/protocols.py` |
| `tools/pinmap/ds_rows.toml` and the CLI chip database | `test/native/avr/_shared/host_pin_maps.h` | none |
| `tools/dsgroups/ds_ops.toml` and the CLI chip database | `test/native/avr/_shared/ds_groups.json` | none |
| `tools/pinmap/pinouts.toml` | `test/native/avr/_shared/ds_pinouts.h` | `tests/golden/datasheet_pinouts.json` |

To change one of them:

1. Edit the `.toml` file.
2. Run the sync script. It generates the files and writes them into `firestarter_fw` and
   `firestarter_app`. It needs `python3` and `ruff`.

   ```bash
   tools/catalog/sync_to_subrepos.sh     # messages
   tools/protocol/sync_to_subrepos.sh    # command frame, 27C EPROM rows and protocol table
   ```

3. Commit the change in each sub-repository and open a pull request there.
4. Commit the `.toml` change here, and point the gitlinks at the merged sub-repository commits.

A second run with no change in a source writes nothing.

### Host pin maps of the datasheet tests

The firmware datasheet suites (`test/native/avr/test_ds_*`) take their pin maps from the CLI
chip database. `tools/pinmap/ds_rows.toml` lists the parts that the suites test, one row each.
`tools/pinmap/sync_to_subrepos.sh` resolves each part as the CLI does, and writes the bus that
the CLI sends for that row into `test/native/avr/_shared/host_pin_maps.h` in `firestarter_fw`.
It needs `python3` with the CLI dependencies.

```bash
tools/pinmap/sync_to_subrepos.sh            # write the header into firestarter_fw
tools/pinmap/sync_to_subrepos.sh --verify   # write nothing; exit 1 on drift
```

Run `--verify` before each gitlink pull request. A pin map change in the CLI shows as drift.
Then run the sync, commit the header in `firestarter_fw`, and run the datasheet suites. A test
can start to pass or to fail. `--verify` also fails when a suite builds a pin map by hand without
the comment `not a host map:` and a reason.

### Datasheet pinouts

`tools/pinmap/pinouts.toml` holds the DIP pinout of each datasheet, pin by pin, with its citation,
and the socket of the shield (the bus line or the fixed net of each socket pin). Each pinout lists
the database chip names that it covers in `chips`. `tools/pinmap/sync_pinouts.sh` writes it into
`test/native/avr/_shared/ds_pinouts.h` in `firestarter_fw`, where the datasheet models take their
wiring from it, and into `tests/golden/datasheet_pinouts.json` in `firestarter_app`, where
`tests/test_datasheet_pinouts.py` checks the pin map of each database row that a pinout names. It
needs `python3` only.

```bash
tools/pinmap/sync_pinouts.sh            # write the header and the golden file
tools/pinmap/sync_pinouts.sh --verify   # write nothing; exit 1 on drift
python3 tools/pinmap/pinouts.py --spec tools/pinmap/pinouts.toml --check   # validate only
```

### Chip groups of the datasheet tests

The datasheet suites run each operation once for each group of chips that get the same command.
`tools/dsgroups/ds_ops.toml` lists the operations of each protocol, and the database facts that
each operation depends on (its key). `tools/dsgroups/sync_to_subrepos.sh` puts each row of the CLI
chip database that the CLI can program into one group for each operation, and writes the groups
into `test/native/avr/_shared/ds_groups.json` in `firestarter_fw`. A member that is a row of
`tools/pinmap/ds_rows.toml` names its `HOST_<id>` row: a suite part with that row is a datasheet
model of the group. A new chip of the database goes into the groups of its facts.

A fact is a value that the host sends, or another field of the database record (for example
`protect-on-after` or `non-volatile`). Two facts are added: `pinout`, and `needs-force` (the CLI
runs the row only with `--force`, so it sends `FLAG_FORCE`). A key must name each fact that changes
the command, or a decision of the host or the firmware, for its operation. The suites send no
`FLAG_FORCE`, so a row of `ds_rows.toml` must not need `--force`. The generator stops when a chip
name of `ds_rows.toml` is not a member name of its row, and when a name has a character that is
not printable ASCII (the firmware reader reads no other characters).

```bash
tools/dsgroups/sync_to_subrepos.sh            # write the groups into firestarter_fw
tools/dsgroups/sync_to_subrepos.sh --verify   # write nothing; exit 1 on drift
```

Run `--verify` before each gitlink pull request, with the pin map `--verify`. The firmware release
job runs the same check (`ds_groups.py --check`) for a beta or a stable tag, and stops on drift.

`FS_ROOT` and `FA_ROOT` set other paths for the two sub-repositories, for example worktrees.

`tools/dsgroups/ds_coverage.py` reads the generated groups and tells, for each chip name and
operation, whether a suite tests it. `tested`: the group has a datasheet model. `coverable`: a
group with a model has the same facts, so a `[[same_spec]]` entry can put the name into it.
`needs-force`: the row needs `--force`, so no model can have it. `untested`: the name needs a
model of its own. `--app` marks the names that the datasheet library lists in `Missing.txt`.
It writes nothing.

```bash
python3 tools/dsgroups/ds_coverage.py --groups firestarter_fw/test/native/avr/_shared/ds_groups.json \
    --app firestarter_app --summary            # the counts only
python3 tools/dsgroups/ds_coverage.py --groups ... --names names.txt   # only these names
```

The CLI also has its own generators: `tools/build_db.py` for the chip database and
`tools/gen_sdp_bus_config.py` for a firmware test header. The CLI
[DEVELOPMENT.md](https://github.com/henols/firestarter_app/blob/main/DEVELOPMENT.md) tells you how
to run them.
