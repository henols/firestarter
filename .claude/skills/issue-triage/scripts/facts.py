#!/usr/bin/env python3
"""Read-only fact lookups for issue triage. Stdlib only. Runs from any cwd.

  facts.py chip <part>      database rows for a part number (and ledger lines)
  facts.py error <name|id>  message catalog entry for MSG_* name, substring or 0xNN id
  facts.py tags             version of each checkout (git describe)

Each answer names its source file. No output means the fact was not found.
"""
import json
import re
import subprocess
import sys
from pathlib import Path


def find_root(start=None):
    p = Path(start or __file__).resolve()
    for d in [p, *p.parents]:
        if (d / "firestarter_app").is_dir() and (d / "tools" / "catalog").is_dir():
            return d
    raise SystemExit("meta repository root not found")


def sub_path(root, rel):
    """Find `rel` (e.g. firestarter_app/...) in the meta checkout or next to it."""
    for base in (root, root.parent):
        if (base / rel).is_file():
            return base / rel
    raise SystemExit(f"{rel} not found: check out the submodule")


def chip_rows(db, part):
    """Rows whose comma-separated part_number holds `part` (case-insensitive)."""
    want = part.strip().lower()
    out = []
    for maker, rows in db.items():
        for row in rows:
            names = [n.strip().lower() for n in row["part_number"].split(",")]
            if want in names:
                out.append((maker, row))
    return out


def catalog_entries(text):
    """Parse [[messages]] blocks of messages.toml without a TOML dependency."""
    entries = []
    for block in text.split("[[messages]]")[1:]:
        e = {}
        for key in ("id", "name", "severity", "format"):
            m = re.search(rf'^{key}\s*=\s*(.+?)\s*$', block, re.M)
            if m:
                e[key] = m.group(1).strip('"')
        if "name" in e:
            e["id_int"] = int(e["id"], 0)
            entries.append(e)
    return entries


def find_errors(entries, query):
    q = query.strip()
    try:
        n = int(q, 0)
        return [e for e in entries if e["id_int"] == n]
    except ValueError:
        pass
    q = q.upper()
    return [e for e in entries if q in e["name"]]


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    root = find_root()
    cmd, arg = argv[0], " ".join(argv[1:])
    if cmd == "chip":
        db = json.load(open(sub_path(root, "firestarter_app/firestarter/data/chip_database.json")))
        rows = chip_rows(db, arg)
        src = "firestarter_app/firestarter/data/chip_database.json"
        for maker, r in rows:
            print(f"{src}: {maker}\n{json.dumps(r, indent=1)}")
        ledger = root / "VALIDATED-EPROMS.md"
        for i, line in enumerate(ledger.read_text().splitlines(), 1):
            if line.startswith("|") and arg.lower() in line.lower():
                print(f"VALIDATED-EPROMS.md:{i}: {line}")
        return 0 if rows else 1
    if cmd == "error":
        text = (root / "tools/catalog/messages.toml").read_text()
        hits = find_errors(catalog_entries(text), arg)
        for e in hits:
            print(f"tools/catalog/messages.toml: {e['id']} {e['name']} [{e['severity']}] {e.get('format','')}")
        return 0 if hits else 1
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
