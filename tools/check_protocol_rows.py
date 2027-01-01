#!/usr/bin/env python3
"""
Compare the host rows of the protocol tests with what the CLI sends.

firestarter_protocol_tests/adapters/firestarter/rows.h holds, by hand, the row
that the CLI sends to the firmware for each baseline chip. This script resolves
each chip with the CLI code of the firestarter_app checkout and compares:

  - the comment of the row: the names, the manufacturer, the pinout key, the
    pin count and the size in the chip database;
  - the pin map: the pinout key, the pin count, the size, the address lines,
    the /WE or /PGM line, the VPP line and the static-high lines;
  - the protocol, VPP, pulse width, page size and chip ID;
  - the options of a write (can-erase, skip-SDP-unlock, 555 unlock, MARGIN
    MODE) and of an erase command.

The CLI code comes from the checkout, not from the installed package. Its
dependencies must be installed (pip install -e firestarter_app).

Exit code: 0 when each row agrees, 1 when a row differs, 2 when the check
cannot run.
"""

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# The bits of `Option` in rows.h.
OPTIONS = {
    "OPT_NONE": 0,
    "OPT_CAN_ERASE": 1 << 0,
    "OPT_SKIP_SDP_UNLOCK": 1 << 1,
    "OPT_UNLOCK_555": 1 << 2,
    "OPT_MARGIN_MODE": 1 << 3,
    "OPT_X25_3X": 1 << 4,
    "OPT_X15_4X": 1 << 5,
    "OPT_X20_1X": 1 << 6,
    "OPT_BOOT_BLOCKS": 1 << 7,
}
NO_LINE = 0xFF

HOST_ROW = re.compile(
    r"/\* ((?:(?!\*/).)*?)\*/\s*static const HostRow (\w+) = "
    r'\{"([^"]+)", "(\w+)", (\d+), (0x[0-9A-Fa-f]+),\s*'
    r"pin_map\(\{([^}]*)\}, (0x[0-9A-Fa-f]+), (0x[0-9A-Fa-f]+), (0x[0-9A-Fa-f]+)u\)\};",
    re.DOTALL,
)
ROW = re.compile(
    r'\{"(\w+)", (P\w+), (HOST_\w+), ([\w |]+), ([\w |]+), (\d+), (\d+), (\d+), (0x[0-9A-Fa-f]+|0)\}'
)
PROTOCOL = re.compile(r"(P\w+) = (0x[0-9A-Fa-f]+)")


def options(text):
    return sum(OPTIONS[name.strip()] for name in text.split("|"))


def parse_rows(text):
    """Return the rows of rows.h as dicts."""
    protocols = {name: int(value, 16) for name, value in PROTOCOL.findall(text)}
    hosts = {}
    for m in HOST_ROW.finditer(text):
        comment, var, chip, pinout, pins, size, lines, rw, vpp, static = m.groups()
        # The regex can start at an earlier comment: keep the last one.
        comment = comment.split("/*")[-1]
        hosts[var] = {
            "comment": " ".join(comment.replace("*", " ").split()),
            "chip": chip,
            "pinout": pinout,
            "pins": int(pins),
            "size": int(size, 16),
            "bus": [int(x) for x in lines.split(",")],
            "rw": int(rw, 16),
            "vpp": int(vpp, 16),
            "static": int(static, 16),
        }
    rows = []
    for name, proto, var, opts, erase_opts, vpp_mv, pulse, page, chip_id in ROW.findall(
        text
    ):
        if var not in hosts:
            raise ValueError(f"{name}: no HostRow {var}")
        rows.append(
            dict(
                hosts[var],
                name=name,
                protocol=protocols[proto],
                options=options(opts),
                erase_options=options(erase_opts),
                vpp_mv=int(vpp_mv),
                pulse=int(pulse),
                page=int(page),
                chip_id=int(chip_id, 16),
            )
        )
    if not rows or len(rows) != len(hosts):
        raise ValueError(f"found {len(rows)} rows and {len(hosts)} host rows")
    return rows


def expected(chip, app):
    """Return what the CLI sends for `chip`."""
    db = app["db"]
    sent = app["resolve_chip"](chip, db)
    raw, manufacturer = db.get_eprom_config(chip)
    full = db.get_eprom(chip)
    bus = sent.get("bus-config", {})
    flags = sent["flags"]
    # Bit 0x800 is FLAG_UNLOCK_555 on protocol 0x06 and FLAG_BOOT_BLOCK_LOCKOUT
    # on protocol 0x05.
    bit_800 = "OPT_BOOT_BLOCKS" if sent["algorithm"] == 0x05 else "OPT_UNLOCK_555"
    common = (OPTIONS[bit_800] if flags & app["FLAG_UNLOCK_555"] else 0) | (
        OPTIONS["OPT_MARGIN_MODE"] if flags & app["FLAG_MARGIN_MODE"] else 0
    )
    code = (flags & app["ALGORITHM_FLAG_MASK"]) >> app["ALGORITHM_FLAG_SHIFT"]
    if code:
        name = next(n for n, a in app["ALGORITHMS"].items() if a[0] == code)
        common |= OPTIONS[f"OPT_{name.upper()}"]
    skip_sdp = app["sdp_decision"](chip, db, False)[0]
    can_erase_cmd = app["erase_supported"](full)
    electrical = raw["electrical"]
    names = ", ".join(raw["part_number"].split(","))
    return {
        "comment": f"{names} ({manufacturer}): {raw['pinout']}, {electrical['pin_count']} pins, "
        f"{electrical['size_bytes']} bytes",
        "pinout": raw["pinout"],
        "pins": sent["pin-count"],
        "size": sent["memory-size"],
        "bus": bus.get("bus"),
        "rw": bus.get("rw-pin", NO_LINE),
        "vpp": bus.get("vpp-pin", NO_LINE),
        "static": sum(1 << line for line in bus.get("static-high", [])),
        "protocol": sent["algorithm"],
        "options": common
        | (OPTIONS["OPT_CAN_ERASE"] if flags & app["FLAG_CAN_ERASE"] else 0)
        | (OPTIONS["OPT_SKIP_SDP_UNLOCK"] if skip_sdp else 0),
        "erase_options": common | (OPTIONS["OPT_CAN_ERASE"] if can_erase_cmd else 0),
        "erase_allowed": can_erase_cmd,
        "vpp_mv": sent["vpp_mv"],
        "pulse": sent["pulse-delay"],
        "page": sent.get("page-size", 0),
        "chip_id": sent.get("chip-id") or 0,
    }


def differences(row, want):
    diffs = []
    for key in (
        "comment",
        "pinout",
        "pins",
        "size",
        "bus",
        "rw",
        "vpp",
        "static",
        "protocol",
        "options",
        "vpp_mv",
        "pulse",
        "page",
        "chip_id",
    ):
        if row[key] != want[key]:
            diffs.append(f"{key}: rows.h {row[key]!r}, CLI {want[key]!r}")
    # The host refuses an erase that it does not allow, so the erase options
    # of such a row are not sent. The firmware reads skip-SDP-unlock only on a
    # write, so it is not compared for an erase.
    skip = OPTIONS["OPT_SKIP_SDP_UNLOCK"]
    if want["erase_allowed"] and row["erase_options"] & ~skip != want["erase_options"]:
        diffs.append(
            f"erase_options: rows.h {row['erase_options']}, CLI {want['erase_options']}"
        )
    return diffs


def load_app(app_dir):
    sys.path.insert(0, str(app_dir))
    from firestarter.api.checks import sdp_decision
    from firestarter.chip_resolver import resolve_chip
    from firestarter.constants import FLAG_CAN_ERASE, FLAG_MARGIN_MODE, FLAG_UNLOCK_555
    from firestarter.database import EpromDatabase
    from firestarter.eprom_rows import ALGORITHM_FLAG_MASK, ALGORITHM_FLAG_SHIFT, ALGORITHMS
    from firestarter.erase_support import erase_supported
    from firestarter.exceptions import ChipNotFoundError, ChipNotImplementedError

    return {
        "db": EpromDatabase(skip_local_override=True),
        "resolve_chip": resolve_chip,
        "sdp_decision": sdp_decision,
        "erase_supported": erase_supported,
        "refusals": (ChipNotFoundError, ChipNotImplementedError),
        "FLAG_CAN_ERASE": FLAG_CAN_ERASE,
        "FLAG_UNLOCK_555": FLAG_UNLOCK_555,
        "FLAG_MARGIN_MODE": FLAG_MARGIN_MODE,
        "ALGORITHM_FLAG_MASK": ALGORITHM_FLAG_MASK,
        "ALGORITHM_FLAG_SHIFT": ALGORITHM_FLAG_SHIFT,
        "ALGORITHMS": ALGORITHMS,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--app",
        type=Path,
        default=ROOT / "firestarter_app",
        help="the firestarter_app checkout",
    )
    parser.add_argument(
        "--rows",
        type=Path,
        default=ROOT / "firestarter_protocol_tests/adapters/firestarter/rows.h",
        help="the rows.h of the protocol tests",
    )
    args = parser.parse_args(argv)
    try:
        rows = parse_rows(args.rows.read_text())
        app = load_app(args.app.resolve())
    except (OSError, ValueError, ImportError) as error:
        print(f"check_protocol_rows: {error}", file=sys.stderr)
        return 2

    failed = 0
    for row in rows:
        try:
            diffs = differences(row, expected(row["chip"], app))
        except app["refusals"] as error:
            diffs = [
                f"the CLI does not resolve {row['chip']!r}: {type(error).__name__}: {error}"
            ]
        if diffs:
            failed += 1
            print(f"{row['name']} ({row['chip']}):")
            for line in diffs:
                print(f"    {line}")
    print(f"{len(rows) - failed} of {len(rows)} rows agree with the CLI")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
