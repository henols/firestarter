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
| `tools/pinmap/pinouts.toml` | none | `tests/golden/datasheet_pinouts.json` |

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

### Chip protocol tests

The tests of the chip protocols are in
[firestarter_protocol_tests](https://github.com/henols/firestarter_protocol_tests). They run the
handlers of a firmware checkout against datasheet models of a small set of chips. They have their
own pinouts and chip rows, so no generator here writes into them.

### Datasheet pinouts

`tools/pinmap/pinouts.toml` holds the DIP pinout of each datasheet, pin by pin, with its citation,
and the socket of the shield (the bus line or the fixed net of each socket pin). Each pinout lists
the database chip names that it covers in `chips`. `tools/pinmap/sync_pinouts.sh` writes it into
`tests/golden/datasheet_pinouts.json` in `firestarter_app`, where
`tests/test_datasheet_pinouts.py` checks the pin map of each database row that a pinout names. It
needs `python3` only.

```bash
tools/pinmap/sync_pinouts.sh            # write the golden file
tools/pinmap/sync_pinouts.sh --verify   # write nothing; exit 1 on drift
python3 tools/pinmap/pinouts.py --spec tools/pinmap/pinouts.toml --check   # validate only
```

`FA_ROOT` sets another path for `firestarter_app`, for example a worktree.

The CLI also has its own generators: `tools/build_db.py` for the chip database and
`tools/gen_sdp_bus_config.py` for a firmware test header. The CLI
[DEVELOPMENT.md](https://github.com/henols/firestarter_app/blob/main/DEVELOPMENT.md) tells you how
to run them.
