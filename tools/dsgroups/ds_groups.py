#!/usr/bin/env python3
"""Generate the chip groups of the firmware datasheet suites from the CLI chip database.

Each chip name of a firestarter_app chip database row goes into one group
for each operation of its protocol (tools/dsgroups/ds_ops.toml). All members
of a group have the same specs for the tests of the operation, so each result
applies to every member. Two names are in the same group of an operation when
the database facts of the operation's key are equal (the host sends them the
same command and makes the same decisions for them) and they have the same
datasheet model. A name can be in a different group for each operation.

The facts of a row are the values that the host sends
(EpromDatabase.convert_to_programmer), the other fields of its database record
(EpromDatabase._map_data), "pinout" (the pinout key of the row) and
"needs-force" (true when the operating VCC is below what the shield supplies:
the CLI then runs the row only with --force, and sends FLAG_FORCE).

The datasheet model of a name is the row of tools/pinmap/ds_rows.toml whose
chip name selects that name, on each database row with the name. A name with
a mode annotation ("DS1230AB(RW)") has the model of the name without it, when
the CLI resolves that name to the same row. Such a
member has "hosts": ["<id>"], the HOST_<id> row of _shared/host_pin_maps.h,
and the key of its groups has "model": "<id>". A group has at most one model,
and a model has one group for each operation. The suites (firestarter_fw
test/native/avr/test_ds_*) run the tests of each group with a model on the
part of the suite with that host row. A name that no ds_rows.toml chip name
selects (an alias with no model), or that two select (one name for two
datasheets), has no model: it is only in groups without a model, and those
groups have no test. The suites send no FLAG_FORCE, so a row of ds_rows.toml
must not need --force.

A [[same_spec]] entry of ds_rows.toml gives a name or a model the datasheet
rules of the model `as` for the operations `ops`, as the datasheets in `cite`
show. For each of these operations the key model of the name is `as`:

- `chip` is a ds_rows.toml id: each member whose model is that id. The member
  keeps "hosts": ["<chip>"], and the group gets "same_spec": [{"host":
  "<chip>", "cite": ...}]. The suites compare the specs of the two models for
  the operation.
- `chip` is a database name: each member with no model that the name selects
  (an alias). The member has no "hosts".

An entry stops the generator when its keys are wrong, when `as` is not an id,
is `chip` or has an entry of its own for the operation, when a database name
selects no member without a model, when an operation is not an operation of
the protocol of `as`, when two entries give one name and one operation, when a
declared member needs --force, and when the row facts of a declared member
differ from those of `as` (the member is then not in the group of `as`).

A row that the CLI refuses (ChipNotImplementedError) is in groups too: the
suites show what the firmware does with it.

A member lists each name that the CLI takes for the row: each alias, an alias
that also selects rows that program differently as ALIAS@MANUFACTURER, and an
alias without its mode annotation ("DS1230AB" for "DS1230AB(RW)") when the CLI
resolves that name to this row. Each chip name of ds_rows.toml must be a member
name of its row.

The firmware reader (ds_groups.h) reads printable ASCII only. A name or a value
with another character stops the generator.

  ds_groups.py --spec ds_ops.toml --app <firestarter_app> --out <json>
  ds_groups.py --spec ds_ops.toml --app <firestarter_app> --check <json>

--rows gives another ds_rows.toml. --check writes nothing. It exits 1 and shows the difference when <json> is
not what the chip database gives.

Determinism: two runs against the same spec and database give byte-identical
output (sorted, no timestamps, LF line endings).

Python 3.11+ (tomllib). Imports the app package from --app.
"""

import argparse
import difflib
import json
import logging
import re
import sys
import tomllib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOOLS / "pinmap"))

import ds_pin_maps

HOST_SPEC = TOOLS / "pinmap" / "ds_rows.toml"
FORMAT = 2
SAME_SPEC_KEYS = {"chip", "as", "ops", "cite"}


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


def load_same_spec(path: Path, spec_rows: list[dict]) -> list[dict]:
    """The [[same_spec]] entries of ds_rows.toml, checked for their form."""
    with path.open("rb") as handle:
        entries = tomllib.load(handle).get("same_spec", [])
    ids = {row["id"] for row in spec_rows}
    previous: tuple[str, str] = ("", "")
    for entry in entries:
        if set(entry) != SAME_SPEC_KEYS:
            raise SpecError(
                f"{path}: same_spec {entry!r} must have exactly the keys "
                f"{sorted(SAME_SPEC_KEYS)}"
            )
        chip, model, ops, cite = (entry[k] for k in ("chip", "as", "ops", "cite"))
        where = f"{path}: same_spec chip {chip!r} as {model!r}"
        if not isinstance(chip, str) or not chip:
            raise SpecError(f"{where}: chip must be a name")
        if (
            not isinstance(ops, list)
            or not ops
            or not all(isinstance(op, str) for op in ops)
            or len(set(ops)) != len(ops)
        ):
            raise SpecError(f"{where}: ops must be a list of operations, each one time")
        if not isinstance(cite, str) or not cite.strip():
            raise SpecError(f"{where}: cite must name the datasheets and their pages")
        if model not in ids:
            raise SpecError(f"{where}: as must be an id of a [[row]]")
        if chip == model:
            raise SpecError(f"{where}: chip and as are the same model")
        if (chip, model) < previous:
            raise SpecError(f"{where}: entries must be sorted by chip, then as")
        previous = (chip, model)
    for entry in entries:
        for other in entries:
            shared = set(entry["ops"]) & set(other["ops"])
            if other["chip"] == entry["as"] and shared:
                raise SpecError(
                    f"{path}: same_spec chip {other['chip']!r} has an entry for "
                    f"{sorted(shared)}, so it cannot be the as of {entry['chip']!r}"
                )
    return entries


MODE = re.compile(r"\([^)]*\)")


def cli_selects(db, name: str, ic_config: dict) -> bool:
    """True when the CLI resolves `name` to this row: the row is the first
    row that the name selects, and the CLI does not refuse the name as
    ambiguous."""
    from firestarter import chip_resolver
    from firestarter.exceptions import AmbiguousChipNameError

    matches = db.find_chip_configs(name)
    if not matches or matches[0][0] is not ic_config:
        return False
    try:
        chip_resolver.refuse_if_ambiguous(name, db)
    except AmbiguousChipNameError:
        return False
    return True


def has_datasheet_per_manufacturer(alias: str, host_chips: dict[str, str]) -> bool:
    """True when two or more host rows give `alias` a datasheet, each for one
    manufacturer (chip names with @MANUFACTURER). Each row of the alias then
    has the model of its own manufacturer."""
    hosts = [chip for chip in host_chips.values() if chip_matches(alias, chip)]
    return len(hosts) > 1 and all("@" in chip for chip in hosts)


def member_names(
    db, ambiguous, ic_config: dict, manufacturer: str, host_chips: dict[str, str]
) -> list[str]:
    """The names that select the row, as the CLI takes them. An alias that
    also selects rows that program differently gets @MANUFACTURER. So does an
    alias with a datasheet for each manufacturer. An alias with a mode
    annotation also gives the name without it, when the CLI resolves that
    name to this row."""
    names = []
    for alias in ic_config.get("part_number", "").split(","):
        alias = alias.strip()
        if not alias:
            continue
        name = alias
        if alias.lower() in ambiguous or has_datasheet_per_manufacturer(
            alias, host_chips
        ):
            name = db.qualified_chip_name(alias, ic_config, manufacturer)
        if name not in names:
            names.append(name)
        stripped = MODE.sub("", alias).strip()
        if (
            stripped
            and stripped != alias
            and stripped not in names
            and cli_selects(db, stripped, ic_config)
        ):
            names.append(stripped)
    return names


def chip_matches(chip: str, name: str) -> bool:
    """ds::chip_matches of ds_groups.h: True when the operator's name selects
    the member `chip`. The case does not matter. A name with @MANUFACTURER
    selects a member with no manufacturer, or one whose manufacturer starts
    with it."""
    chip_part, chip_at, chip_mfr = chip.partition("@")
    name_part, name_at, name_mfr = name.partition("@")
    if chip_part.upper() != name_part.upper():
        return False
    if not name_at or not chip_at:
        return True
    return chip_mfr.upper().startswith(name_mfr.upper())


def check_ascii(value, where: str) -> None:
    """Refuse a string with a character outside printable ASCII. The
    firmware reader reads no other characters and no escapes for them."""
    if isinstance(value, str):
        bad = [c for c in value if not " " <= c <= "~"]
        if bad:
            raise SpecError(
                f"{where}: {value!r} has the character {bad[0]!r}. The "
                "firmware reader (ds_groups.h) reads printable ASCII only."
            )
    elif isinstance(value, dict):
        for k, v in value.items():
            check_ascii(k, where)
            check_ascii(v, where)
    elif isinstance(value, list):
        for v in value:
            check_ascii(v, where)


def needs_force(data: dict) -> bool:
    """True when the CLI runs the row only with --force: its operating VCC
    is below what the shield supplies."""
    from firestarter import chip_resolver

    vcc_mv = data.get("vcc_mv")
    return isinstance(vcc_mv, int) and 0 < vcc_mv < chip_resolver._SHIELD_MIN_VCC_MV


def row_facts(db, data: dict) -> dict:
    """The facts that a key can name: the values that the host sends, the
    other fields of the database record, "pinout" and "needs-force"."""
    facts = dict(data)
    facts.update(db.convert_to_programmer(data))
    facts["pinout"] = data.get("pin-map")
    facts["needs-force"] = needs_force(data)
    return facts


def check_host_rows(db, spec_rows: list[dict], rows_path: Path) -> None:
    """Each chip name of ds_rows.toml must select a database row that the CLI
    runs without --force: the suites send no FLAG_FORCE."""
    for row in spec_rows:
        config, manufacturer = db.get_eprom_config(row["chip"])
        if config is None:
            raise SpecError(f"{rows_path}: {row['chip']!r} selects no row")
        if needs_force(db._map_data(config, manufacturer)):
            raise SpecError(
                f"{rows_path}: {row['chip']!r} needs --force (its VCC is below "
                "what the shield supplies). The suites send no FLAG_FORCE, so "
                "they cannot test it as the CLI runs it."
            )


def model_of(name: str, host_chips: dict[str, str]) -> str | None:
    """The ds_rows.toml id whose datasheet model has the specs of the member
    `name`: the one host row whose chip name selects `name`. The model belongs
    to the part number, so it applies on each database row that has the name.
    None when no host chip name selects it (an alias with no model), or when
    two do (one name for two datasheets)."""
    models = [host for host, chip in host_chips.items() if chip_matches(name, chip)]
    return models[0] if len(models) == 1 else None


def check_host_names(
    spec_rows: list[dict], groups: list[dict], rows_path: Path
) -> None:
    """Each chip name of ds_rows.toml must select a member with its host id,
    so that -c of the suites selects the row and its tests run. A chip name
    of two rows (one name for two datasheets) gives its names no model: those
    rows have no member and no test."""
    for row in spec_rows:
        if sum(other["chip"] == row["chip"] for other in spec_rows) > 1:
            continue
        names = [
            member["chip"]
            for group in groups
            for member in group["members"]
            if row["id"] in member.get("hosts", [])
        ]
        if not any(chip_matches(name, row["chip"]) for name in names):
            raise SpecError(
                f"{rows_path}: {row['chip']!r} is not a member name of row "
                f"{row['id']!r}, so -c of the suites cannot select it"
            )


def build(app_root: Path, spec_path: Path, rows_path: Path = HOST_SPEC) -> dict:
    keys, ops = load_spec(spec_path)
    ds_pin_maps.load_app(app_root)
    from firestarter import chip_resolver
    from firestarter.database import EpromDatabase
    from firestarter.exceptions import ChipNotFoundError, ChipNotImplementedError

    # resolve_chip(force=True) logs a warning for each low-VCC row.
    logging.getLogger("Firestarter").setLevel(logging.ERROR)
    db = EpromDatabase(skip_local_override=True)
    ambiguous = db._ambiguous_aliases()
    spec_rows = ds_pin_maps.load_spec(rows_path)
    check_host_rows(db, spec_rows, rows_path)
    host_chips = {row["id"]: row["chip"] for row in spec_rows}
    same_spec = load_same_spec(rows_path, spec_rows)
    as_protocol = {}
    for entry in same_spec:
        config, manufacturer = db.get_eprom_config(host_chips[entry["as"]])
        protocol = db._map_data(config, manufacturer).get("protocol-id", 0)
        missing = [op for op in entry["ops"] if op not in ops.get(protocol, {})]
        if missing:
            raise SpecError(
                f"{rows_path}: same_spec chip {entry['chip']!r} as {entry['as']!r}: "
                f"{missing} are not operations of protocol {protocol:#04x} "
                f"({spec_path})"
            )
        as_protocol[entry["as"]] = protocol

    def declaration(name: str, model: str | None, op: str) -> dict | None:
        """The [[same_spec]] entry that gives the member `name` (with the
        model `model`) the model of another part for `op`, or None."""
        found = [
            entry
            for entry in same_spec
            if op in entry["ops"]
            and (
                entry["chip"] == model
                if model
                else entry["chip"] not in host_chips
                and chip_matches(name, entry["chip"])
            )
        ]
        if len(found) > 1:
            raise SpecError(
                f"{rows_path}: two same_spec entries give {name!r} a model for {op}: "
                f"{[entry['chip'] for entry in found]}"
            )
        return found[0] if found else None

    groups: dict[tuple[int, str, str], list[dict]] = {}
    # The key texts of each (protocol, op, model) from members that keep
    # their own model, and from members that a same_spec entry gives it.
    own_keys: dict[tuple[int, str, str], set[str]] = {}
    declared_keys: dict[tuple[int, str, str], dict[str, str]] = {}
    selected: dict[int, int] = {}
    selected_with_model: dict[int, list[str]] = {}
    for manufacturer, ics in db.proms.items():
        for ic_config in ics:
            data = db._map_data(ic_config, manufacturer)
            protocol = data.get("protocol-id", 0)
            if protocol not in ops:
                continue
            names = member_names(db, ambiguous, ic_config, manufacturer, host_chips)
            if not names:
                continue
            try:
                chip_resolver.resolve_chip(
                    db.qualified_chip_name(names[0], ic_config, manufacturer),
                    db,
                    force=True,
                )
            except ChipNotImplementedError:
                pass
            except ChipNotFoundError:
                continue
            facts = row_facts(db, data)
            for name in names:
                model = model_of(name, host_chips)
                bare = MODE.sub("", name).strip()
                if model is None and bare != name and bare in names:
                    # The CLI resolves the bare name to this row: one part.
                    model = model_of(bare, host_chips)
                member = {"chip": name, "hosts": [model] if model else []}
                if model:
                    for i, entry in enumerate(same_spec):
                        if entry["chip"] not in host_chips and chip_matches(
                            name, entry["chip"]
                        ):
                            selected_with_model.setdefault(i, []).append(name)
                for op, key_name in ops[protocol].items():
                    key = {
                        fact: facts[fact] for fact in keys[key_name] if fact in facts
                    }
                    entry = declaration(name, model, op)
                    key_model = entry["as"] if entry else model
                    if key_model:
                        key["model"] = key_model
                    text = json.dumps(key, sort_keys=True, separators=(",", ":"))
                    groups.setdefault((protocol, op, text), []).append(member)
                    if entry:
                        if protocol != as_protocol[entry["as"]]:
                            raise SpecError(
                                f"{rows_path}: same_spec chip {entry['chip']!r} as "
                                f"{entry['as']!r}: {name!r} has protocol "
                                f"{protocol:#04x}, {entry['as']!r} has "
                                f"{as_protocol[entry['as']]:#04x}"
                            )
                        if facts["needs-force"]:
                            raise SpecError(
                                f"{rows_path}: same_spec chip {entry['chip']!r} as "
                                f"{entry['as']!r}: {name!r} needs --force (its VCC "
                                "is below what the shield supplies). The suites send "
                                "no FLAG_FORCE, so they cannot test it as the CLI "
                                "runs it."
                            )
                        i = same_spec.index(entry)
                        selected[i] = selected.get(i, 0) + 1
                        declared_keys.setdefault(
                            (protocol, op, key_model), {}
                        ).setdefault(text, name)
                    elif model:
                        own_keys.setdefault((protocol, op, model), set()).add(text)

    for i, entry in enumerate(same_spec):
        if entry["chip"] not in host_chips and not selected.get(i):
            hint = ""
            if selected_with_model.get(i):
                hint = (
                    f". It selects only names with a model "
                    f"({sorted(set(selected_with_model[i]))}): give the [[row]] id as chip"
                )
            raise SpecError(
                f"{rows_path}: same_spec chip {entry['chip']!r} selects no name "
                f"without a model{hint}"
            )
    for (protocol, op, model), texts in sorted(declared_keys.items()):
        own = own_keys.get((protocol, op, model), set())
        for text, name in texts.items():
            if text not in own:
                raise SpecError(
                    f"{rows_path}: same_spec gives {name!r} the model {model!r} for "
                    f"{op}, but the row facts differ, so it is not in the group of "
                    f"{model!r}: {text} is not {' or '.join(sorted(own)) or 'a key'}"
                )

    out = []
    model_groups: set[tuple[int, str, str]] = set()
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
        key = json.loads(text)
        model = key.get("model")
        hosts = {host for member in members for host in member.get("hosts", [])}
        declared = [
            {"host": entry["chip"], "cite": entry["cite"]}
            for entry in same_spec
            if entry["as"] == model and op in entry["ops"] and entry["chip"] in hosts
        ]
        others = hosts - {model} - {d["host"] for d in declared}
        if others:
            raise SpecError(
                f"the {op} group of {members[0]['chip']!r} has the models "
                f"{sorted(hosts | {model})}"
            )
        if model:
            if (protocol, op, model) in model_groups:
                raise SpecError(
                    f"the model {model!r} is in two {op} groups: rows with the name and "
                    "different facts. One test cannot stand for both."
                )
            model_groups.add((protocol, op, model))
        group = {
            "id": f"{op}:{members[0]['chip']}",
            "protocol": protocol,
            "operation": op,
            "key": key,
            "members": members,
        }
        if declared:
            group["same_spec"] = sorted(declared, key=lambda d: d["host"])
        out.append(group)
    out.sort(key=lambda g: (g["protocol"], g["operation"], g["id"].lower(), g["id"]))
    seen = set()
    for group in out:
        if group["id"] in seen:
            group["id"] = f"{group['id']}@{group['protocol']:#04x}"
        if group["id"] in seen:
            raise SpecError(f"two groups have the id {group['id']!r}")
        seen.add(group["id"])
        check_ascii(group, f"group {group['id']!r}")
    check_host_names(spec_rows, out, rows_path)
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
        if "same_spec" in group:
            same = json.dumps(group["same_spec"], separators=(", ", ": "))
            lines.append(f'      "same_spec": {same},')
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
    parser.add_argument(
        "--rows", type=Path, default=HOST_SPEC, help="the ds_rows.toml to read"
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
        text = render(build(args.app, args.spec, args.rows))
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
