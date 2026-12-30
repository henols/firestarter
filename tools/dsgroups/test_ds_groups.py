"""Tests of the chip groups that ds_groups.py gives a part with an operating VCC
below 4.5 V, the VCC below which the CLI runs a row only with --force.

Run standalone from the meta repository root:

    python3 -m unittest tools/dsgroups/test_ds_groups.py -v

The build test reads the chip database of the firestarter_app submodule (FA_ROOT
overrides the path, as for sync_to_subrepos.sh). It fails when the app is not
checked out: run `git submodule update --init firestarter_app` first.
"""

from __future__ import annotations

import os
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ds_groups

APP_ROOT = Path(os.environ.get("FA_ROOT", HERE.parent.parent / "firestarter_app"))
CHIP_DATABASE = APP_ROOT / "firestarter" / "data" / "chip_database.json"


class OpsSpec(unittest.TestCase):
    def test_no_key_names_a_force_fact(self):
        with open(HERE / "ds_ops.toml", "rb") as f:
            spec = tomllib.load(f)
        for name, key in spec["keys"].items():
            with self.subTest(key=name):
                self.assertNotIn("needs-force", key)


class BuildLowVcc(unittest.TestCase):
    """The DS1230W (3.3 V SRAM) and the AT29LV256 (3.3 V page flash) have a
    VCC below 4.5 V: the CLI runs them only with --force. The suites test them
    at their datasheet VCC, so each row gets a group with its own model."""

    ROWS = (
        '[[row]]\nid = "AT29LV256"\nchip = "AT29LV256"\n\n'
        '[[row]]\nid = "DS1230W"\nchip = "DS1230W(RW3.3V)"\n\n'
        '[[same_spec]]\nchip = "DS1230W(TEST3.3V)"\nas = "DS1230W"\n'
        'ops = ["write_read", "write", "read"]\n'
        'cite = "Memory_Datasheets/40/DS1230W.pdf p.2"\n'
    )

    @classmethod
    def setUpClass(cls):
        if not CHIP_DATABASE.is_file():
            raise AssertionError(
                f"{CHIP_DATABASE} is missing: check out the firestarter_app "
                "submodule or set FA_ROOT"
            )
        with tempfile.TemporaryDirectory() as tmp:
            rows = Path(tmp) / "ds_rows.toml"
            rows.write_text(cls.ROWS)
            cls.document = ds_groups.build(APP_ROOT, HERE / "ds_ops.toml", rows)

    def group(self, group_id: str) -> dict:
        found = [g for g in self.document["groups"] if g["id"] == group_id]
        self.assertEqual(len(found), 1, group_id)
        return found[0]

    def members(self, group: dict) -> list[str]:
        return [member["chip"] for member in group["members"]]

    def test_the_low_vcc_row_has_its_model(self):
        for op in ("write_read", "write", "read"):
            with self.subTest(op=op):
                group = self.group(f"{op}:DS1230W(RW3.3V)")
                self.assertEqual(group["key"]["model"], "DS1230W")
                self.assertEqual(
                    self.members(group), ["DS1230W(RW3.3V)", "DS1230W(TEST3.3V)"]
                )

    def test_a_low_vcc_chip_id_row_has_its_model(self):
        for op in ("write", "chip_erase", "check_chip_id", "read"):
            with self.subTest(op=op):
                group = self.group(f"{op}:AT29LV256")
                self.assertEqual(group["key"]["model"], "AT29LV256")
                self.assertEqual(self.members(group), ["AT29LV256"])

    def test_a_low_vcc_name_shares_the_group_of_its_5v_twin(self):
        members = self.members(self.group("write:28C010"))
        self.assertIn("28C010", members)
        self.assertIn("AT28LV010", members)

    def test_no_group_key_names_a_force_fact(self):
        for group in self.document["groups"]:
            self.assertNotIn("needs-force", group["key"], group["id"])


if __name__ == "__main__":
    unittest.main()
