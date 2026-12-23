#!/usr/bin/env python3
"""Generate the chip groups of the firmware datasheet suites from the CLI chip database.

Each row of the firestarter_app chip database that the host can program goes
into one group for each operation of its protocol (tools/dsgroups/ds_ops.toml).
Two rows are in the same group of an operation when the database facts of the
operation's key are equal: the host sends them the same command. A row can be
in a different group for each operation.

The suites (firestarter_fw test/native/avr/test_ds_*) run each operation once
for each group, on a part of the group that has a datasheet model. A member
whose row is a row of tools/pinmap/ds_rows.toml has "hosts": ["<id>", ...],
the HOST_<id> rows of _shared/host_pin_maps.h. A part of a suite with one of
these host rows is a model of the group.

  ds_groups.py --spec ds_ops.toml --app <firestarter_app> --out <json>
  ds_groups.py --spec ds_ops.toml --app <firestarter_app> --check <json>

--check writes nothing. It exits 1 and shows the difference when <json> is
not what the chip database gives.

Determinism: two runs against the same spec and database give byte-identical
output (sorted, no timestamps, LF line endings).

Python 3.11+ (tomllib). Imports the app package from --app.
"""

import argparse
import difflib
import json
import logging
import sys
import tomllib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS / "pinmap"))

import ds_pin_maps

HOST_SPEC = TOOLS / "pinmap" / "ds_rows.toml"
FORMAT = 1


class SpecError(Exception):
    pass


def load_spec(path: Path) -> tuple[dict[str, list[str]], dict[int, dict[str, str]]]:
    with path.open("rb") as handle:
        spec = tomllib.load(handle)
    unknown = set(spec) - {"keys", "ops"}
    if unknown:
        raise SpecError(f"{path}: unknown top-level keys {sorted(unknown)}")
    keys = spec.get("keys", {})
    if not keys:
        raise SpecError(f"{path}: no [keys]")
    ops: dict[int, dict[str, str]] = {}
    for proto, table in spec.get("ops", {}).items():
        try:
            number = int(proto, 16)
        except ValueError as error:
            raise SpecError(
                f"{path}: protocol {proto!r} is not a hex number"
            ) from error
        for op, key in table.items():
            if key not in keys:
                raise SpecError(f"{path}: {proto} {op} uses the unknown key {key!r}")
        ops[number] = dict(table)
    if not ops:
        raise SpecError(f"{path}: no [ops]")
    return keys, ops


def member_names(db, ambiguous, ic_config: dict, manufacturer: str) -> list[str]:
    """The names that select the row, as the CLI takes them: an alias that
    also selects rows that program differently gets @MANUFACTURER."""
    names = []
    for alias in ic_config.get("part_number", "").split(","):
        alias = alias.strip()
        if not alias:
            continue
        if alias.lower() in ambiguous:
            alias = db.qualified_chip_name(alias, ic_config, manufacturer)
        if alias not in names:
            names.append(alias)
    return names


def host_rows(db) -> dict[int, list[str]]:
    """The ds_rows.toml ids of each database row that a datasheet suite
    models, keyed by the id() of the row. Two ids can select the same row."""
    hosts: dict[int, list[str]] = {}
    for row in ds_pin_maps.load_spec(HOST_SPEC):
        config, _manufacturer = db.get_eprom_config(row["chip"])
        if config is None:
            raise SpecError(f"{HOST_SPEC}: {row['chip']!r} selects no row")
        hosts.setdefault(id(config), []).append(row["id"])
    return hosts


def build(app_root: Path, spec_path: Path) -> dict:
    keys, ops = load_spec(spec_path)
    ds_pin_maps.load_app(app_root)
    from firestarter import chip_resolver
    from firestarter.database import EpromDatabase
    from firestarter.exceptions import ChipNotFoundError, ChipNotImplementedError

    # resolve_chip(force=True) logs a warning for each low-VCC row.
    logging.getLogger("Firestarter").setLevel(logging.ERROR)
    db = EpromDatabase(skip_local_override=True)
    ambiguous = db._ambiguous_aliases()
    hosts = host_rows(db)

    groups: dict[tuple[int, str, str], list[dict]] = {}
    for manufacturer, ics in db.proms.items():
        for ic_config in ics:
            data = db._map_data(ic_config, manufacturer)
            protocol = data.get("protocol-id", 0)
            if protocol not in ops:
                continue
            names = member_names(db, ambiguous, ic_config, manufacturer)
            if not names:
                continue
            try:
                chip_resolver.resolve_chip(
                    db.qualified_chip_name(names[0], ic_config, manufacturer),
                    db,
                    force=True,
                )
            except (ChipNotFoundError, ChipNotImplementedError):
                continue
            facts = dict(db.convert_to_programmer(data))
            facts["pinout"] = data.get("pin-map")
            row_hosts = hosts.get(id(ic_config), [])
            members = [{"chip": name, "hosts": row_hosts} for name in names]
            for op, key_name in ops[protocol].items():
                key = {fact: facts[fact] for fact in keys[key_name] if fact in facts}
                text = json.dumps(key, sort_keys=True, separators=(",", ":"))
                groups.setdefault((protocol, op, text), []).extend(members)

    out = []
    for (protocol, op, text), members in groups.items():
        unique: dict[str, set[str]] = {}
        for member in members:
            unique.setdefault(member["chip"], set()).update(member["hosts"])
        members = []
        for chip in sorted(unique, key=lambda c: (c.lower(), c)):
            member: dict = {"chip": chip}
            if unique[chip]:
                member["hosts"] = sorted(unique[chip])
            members.append(member)
        out.append(
            {
                "id": f"{op}:{members[0]['chip']}",
                "protocol": protocol,
                "operation": op,
                "key": json.loads(text),
                "members": members,
            }
        )
    out.sort(key=lambda g: (g["protocol"], g["operation"], g["id"].lower(), g["id"]))
    seen = set()
    for group in out:
        if group["id"] in seen:
            group["id"] = f"{group['id']}@{group['protocol']:#04x}"
        if group["id"] in seen:
            raise SpecError(f"two groups have the id {group['id']!r}")
        seen.add(group["id"])
    return {"format": FORMAT, "groups": out}


def render(document: dict) -> str:
    """One member per line, so a change of the database shows as a short diff."""
    lines = ["{", f'  "format": {document["format"]},', '  "groups": [']
    groups = document["groups"]
    for i, group in enumerate(groups):
        lines.append("    {")
        lines.append(f'      "id": {json.dumps(group["id"])},')
        lines.append(f'      "protocol": {group["protocol"]},')
        lines.append(f'      "operation": {json.dumps(group["operation"])},')
        key = json.dumps(group["key"], sort_keys=True, separators=(", ", ": "))
        lines.append(f'      "key": {key},')
        lines.append('      "members": [')
        members = group["members"]
        for j, member in enumerate(members):
            text = json.dumps(member, separators=(", ", ": "))
            lines.append(f"        {text}{',' if j + 1 < len(members) else ''}")
        lines.append("      ]")
        lines.append("    }" + ("," if i + 1 < len(groups) else ""))
    lines.append("  ]")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--spec", type=Path, required=True)
    parser.add_argument(
        "--app", type=Path, required=True, help="the firestarter_app checkout"
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--out", type=Path, help="write the groups here ('-' for stdout)")
    mode.add_argument(
        "--check",
        type=Path,
        metavar="JSON",
        help="write nothing; exit 1 when JSON is not what the database gives",
    )
    args = parser.parse_args()
    try:
        text = render(build(args.app, args.spec))
    except (SpecError, ds_pin_maps.SpecError) as error:
        print(f"ds_groups: {error}", file=sys.stderr)
        return 1
    if args.check is not None:
        try:
            current = args.check.read_text(encoding="utf-8")
        except OSError as error:
            print(f"ds_groups: {error}", file=sys.stderr)
            return 1
        if current == text:
            groups = text.count('"operation"')
            print(
                f"ds_groups: {args.check} has the {groups} groups that the database gives"
            )
            return 0
        sys.stdout.writelines(
            difflib.unified_diff(
                current.splitlines(keepends=True),
                text.splitlines(keepends=True),
                str(args.check),
                "chip database",
            )
        )
        print(
            f"ds_groups: {args.check} differs from the chip database. "
            "Run tools/dsgroups/sync_to_subrepos.sh in the meta repository.",
            file=sys.stderr,
        )
        return 1
    if str(args.out) == "-":
        sys.stdout.write(text)
    else:
        args.out.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
