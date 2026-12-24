#!/usr/bin/env python3
"""Show which chip names the firmware datasheet suites test, operation by operation.

The input is the chip group file that ds_groups.py writes
(firestarter_fw test/native/avr/_shared/ds_groups.json). Each chip name is in
one group for each operation of its protocol. The tool gives each pair of a
name and an operation one status:

  tested     the group has a datasheet model, so the suite runs the tests of
             the operation for the name.
  coverable  the group has no model, but a group of the same operation with a
             model has the same facts. A [[same_spec]] entry of ds_rows.toml
             can put the name into that group, when the two datasheets give
             the same rules.
  untested   no group of the operation with a model has the same facts. The
             name needs a datasheet model of its own.

A pair whose facts have "needs-force": true is shown apart. The suites send
no FLAG_FORCE, so no model can have such a row.

The report lists a name in the first of untested, needs-force and coverable
that one of its operations has, and gives each operation that is not tested.

A name that firestarter_app datasheets/Memory_Datasheets/Missing.txt names
has no datasheet in the library. The report marks it with "(missing)".

  ds_coverage.py --groups <ds_groups.json> [--app <firestarter_app>]
                 [--names FILE] [--summary]

--names gives a file with one chip name on each line: the report then shows
only these names. --summary shows only the counts. The tool writes nothing and
exits 0, also when names are untested.
"""

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

MISSING = Path("datasheets/Memory_Datasheets/Missing.txt")


def fact_key(group: dict) -> str:
    key = dict(group["key"])
    key.pop("model", None)
    return json.dumps(key, sort_keys=True)


def coverage(groups: list[dict]) -> dict[str, dict[tuple[int, str], str]]:
    modeled = {
        (g["protocol"], g["operation"], fact_key(g))
        for g in groups
        if "model" in g["key"]
    }
    status: dict[str, dict[tuple[int, str], str]] = defaultdict(dict)
    for group in groups:
        pair = (group["protocol"], group["operation"])
        if "model" in group["key"]:
            state = "tested"
        elif (*pair, fact_key(group)) in modeled:
            state = "coverable"
        elif group["key"].get("needs-force"):
            state = "needs-force"
        else:
            state = "untested"
        for member in group["members"]:
            status[member["chip"]][pair] = state
    return status


def missing_names(app: Path | None) -> set[str]:
    if app is None:
        return set()
    text = (app / MISSING).read_text(encoding="utf-8")
    return set(re.findall(r"[A-Z0-9][A-Z0-9-]*[0-9][A-Z0-9-]*", text.upper()))


def base_name(name: str) -> str:
    return re.sub(r"\(.*?\)", "", name.split("@")[0]).upper()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--groups", type=Path, required=True)
    parser.add_argument("--app", type=Path, help="firestarter_app checkout")
    parser.add_argument("--names", type=Path, help="one chip name on each line")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()

    groups = json.loads(args.groups.read_text(encoding="utf-8"))["groups"]
    status = coverage(groups)
    missing = missing_names(args.app)

    names = sorted(status)
    if args.names:
        wanted = [
            line.strip()
            for line in args.names.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        ]
        unknown = [name for name in wanted if name not in status]
        if unknown:
            print(f"not in any group: {', '.join(unknown)}", file=sys.stderr)
        names = [name for name in wanted if name in status]

    sections: dict[str, list[str]] = defaultdict(list)
    op_counts: dict[str, Counter] = defaultdict(Counter)
    for name in names:
        ops = status[name]
        states = set(ops.values())
        if "untested" in states:
            section = "untested"
        elif "needs-force" in states:
            section = "needs-force"
        elif "coverable" in states:
            section = "coverable"
        else:
            section = "tested"
        sections[section].append(name)
        for (proto, op), state in ops.items():
            if state != "tested":
                op_counts[state][op] += 1
        if section != "tested" and not args.summary:
            open_ops = sorted(
                f"0x{proto:02X} {op}"
                if state == section
                else f"0x{proto:02X} {op} ({state})"
                for (proto, op), state in ops.items()
                if state != "tested"
            )
            mark = " (missing)" if base_name(name) in missing else ""
            sections[section][-1] = f"{name}{mark}: {', '.join(open_ops)}"

    print(f"{len(names)} names")
    for section in ("tested", "coverable", "needs-force", "untested"):
        print(f"  {section}: {len(sections[section])}")
    for section in ("untested", "needs-force", "coverable"):
        if not sections[section]:
            continue
        print(f"\n{section} ({len(sections[section])} names)")
        counts = op_counts[section]
        print(
            "  operations: " + ", ".join(f"{op} {n}" for op, n in counts.most_common())
        )
        if not args.summary:
            for line in sections[section]:
                print(f"  {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
