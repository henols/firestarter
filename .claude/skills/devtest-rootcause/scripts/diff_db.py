"""
Per-chip diff of chip_database.json: the working file against the file on
the app's origin/main.

  python3 diff_db.py

FIRESTARTER_DB_FILE sets the new file, FIRESTARTER_BASELINE_FILE the old one.
Without FIRESTARTER_BASELINE_FILE, the old file is
`git show origin/main:firestarter/data/chip_database.json` in the app checkout
(FIRESTARTER_APP_DIR, else firestarter_app/ of this checkout).

Each row is keyed by (manufacturer, part_number, occurrence): one part_number
can have more than one row under a manufacturer. The script prints the rows
that are new, the rows that are gone, and each changed field, then the counts.

Exit codes: 0 after the report (a diff is not an error), 2 when an input file
cannot be read or parsed.
"""

import json
import os
import subprocess
import sys

DB_PATH = "firestarter/data/chip_database.json"


def _repo_root() -> str:
    """The checkout that holds this file: <root>/.claude/skills/<s>/scripts/."""
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.normpath(os.path.join(here, *[os.pardir] * 4))
    return root if os.path.isdir(os.path.join(root, "firestarter_app")) else os.getcwd()


APP_DIR = os.environ.get("FIRESTARTER_APP_DIR") or os.path.join(
    _repo_root(), "firestarter_app"
)


def _load_new() -> dict:
    path = os.environ.get("FIRESTARTER_DB_FILE", os.path.join(APP_DIR, DB_PATH))
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _load_old() -> dict:
    path = os.environ.get("FIRESTARTER_BASELINE_FILE")
    if path:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    text = subprocess.run(
        ["git", "-C", APP_DIR, "show", f"origin/main:{DB_PATH}"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    return json.loads(text)


def _index(db: dict) -> dict:
    rows = {}
    for mfg, chips in db.items():
        seen = {}
        for chip in chips:
            part = chip.get("part_number", "?")
            n = seen.get(part, 0)
            seen[part] = n + 1
            rows[(mfg, part, n)] = chip
    return rows


def _flat(row: dict, prefix: str = "") -> dict:
    out = {}
    for key, value in row.items():
        path = f"{prefix}{key}"
        if isinstance(value, dict):
            out.update(_flat(value, f"{path}."))
        else:
            out[path] = value
    return out


def _label(key) -> str:
    mfg, part, n = key
    return f"{mfg}/{part}" + (f" #{n}" if n else "")


def main() -> int:
    try:
        old, new = _index(_load_old()), _index(_load_new())
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        print(f"cannot read the databases: {exc}", file=sys.stderr)
        return 2

    added = sorted(set(new) - set(old))
    removed = sorted(set(old) - set(new))
    changed = 0
    for key in sorted(set(old) & set(new)):
        before, after = _flat(old[key]), _flat(new[key])
        fields = sorted(f for f in set(before) | set(after) if before.get(f) != after.get(f))
        if not fields:
            continue
        changed += 1
        print(_label(key))
        for field in fields:
            print(f"  {field}: {before.get(field, '-')!r} -> {after.get(field, '-')!r}")
    for key in added:
        print(f"NEW  {_label(key)}")
    for key in removed:
        print(f"GONE {_label(key)}")
    print(
        f"{changed} rows changed, {len(added)} new, {len(removed)} gone "
        f"({len(old)} rows before, {len(new)} after)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
