"""Tests of the chip groups that ds_groups.py builds: the member names of an
alias with a datasheet per manufacturer, and the groups of a part with an
operating VCC below 4.5 V, the VCC below which the CLI runs a row only with
--force.

Run standalone from the meta repository root:

    python3 -m unittest tools/dsgroups/test_ds_groups.py -v

The build tests read the chip database of the firestarter_app submodule (FA_ROOT
overrides the path, as for sync_to_subrepos.sh). They fail when the app is not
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


def require_chip_database() -> None:
    if not CHIP_DATABASE.is_file():
        raise AssertionError(
            f"{CHIP_DATABASE} is missing: check out the firestarter_app "
            "submodule or set FA_ROOT"
        )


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
        require_chip_database()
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


class FakeDb:
    def qualified_chip_name(
        self, chip_name: str, ic_config: dict, manufacturer: str
    ) -> str:
        return f"{chip_name}@{manufacturer}"


class HasDatasheetPerManufacturer(unittest.TestCase):
    def test_two_manufacturer_rows_qualify_the_alias(self):
        hosts = {"M2732A": "M2732A@SGS-THOMSON", "M2732A_INTEL": "M2732A@INTEL"}
        self.assertTrue(ds_groups.has_datasheet_per_manufacturer("M2732A", hosts))

    def test_one_row_does_not_qualify_the_alias(self):
        hosts = {"M2732A": "M2732A@SGS-THOMSON"}
        self.assertFalse(ds_groups.has_datasheet_per_manufacturer("M2732A", hosts))

    def test_a_row_without_a_manufacturer_does_not_qualify_the_alias(self):
        hosts = {"M2732A": "M2732A", "M2732A_INTEL": "M2732A@INTEL"}
        self.assertFalse(ds_groups.has_datasheet_per_manufacturer("M2732A", hosts))

    def test_other_aliases_are_not_qualified(self):
        hosts = {"M2732A": "M2732A@SGS-THOMSON", "M2732A_INTEL": "M2732A@INTEL"}
        self.assertFalse(ds_groups.has_datasheet_per_manufacturer("2732A", hosts))


HOSTS = {"M2732A": "M2732A@SGS-THOMSON", "M2732A_INTEL": "M2732A@INTEL"}


class MemberNames(unittest.TestCase):
    def test_the_alias_with_a_datasheet_per_manufacturer_gets_the_manufacturer(self):
        names = ds_groups.member_names(
            FakeDb(), set(), {"part_number": "2732A,M2732A"}, "INTEL", HOSTS
        )
        self.assertEqual(names, ["2732A", "M2732A@INTEL"])

    def test_an_ambiguous_alias_gets_the_manufacturer(self):
        names = ds_groups.member_names(
            FakeDb(), {"2716"}, {"part_number": "2716"}, "INTEL", {}
        )
        self.assertEqual(names, ["2716@INTEL"])

    def test_a_plain_alias_keeps_its_name(self):
        names = ds_groups.member_names(
            FakeDb(), set(), {"part_number": "2732,M2732"}, "INTEL", HOSTS
        )
        self.assertEqual(names, ["2732", "M2732"])

    def test_each_nmc2732_row_gets_its_manufacturer(self):
        hosts = {"NMC2732_FAIRCHILD": "NMC2732@FAIRCHILD", "NMC2732_NSC": "NMC2732@NSC"}
        for manufacturer in ("FAIRCHILD", "NSC"):
            names = ds_groups.member_names(
                FakeDb(), set(), {"part_number": "NMC2732"}, manufacturer, hosts
            )
            self.assertEqual(names, [f"NMC2732@{manufacturer}"])


class BuildM2732A(unittest.TestCase):
    """The Intel and the SGS-THOMSON M2732A program the same (21 V, one 50 ms
    pulse), so the CLI takes M2732A without a manufacturer. Each has its own
    datasheet model: each row gets a group with its own model. The ST row
    joins the SGS-THOMSON model through its [[same_spec]] entry."""

    ROWS = (
        '[[row]]\nid = "M2732A"\nchip = "M2732A@SGS-THOMSON"\n\n'
        '[[row]]\nid = "M2732A_INTEL"\nchip = "M2732A@INTEL"\n\n'
        '[[same_spec]]\nchip = "M2732A@ST"\nas = "M2732A"\nops = ["read", "write"]\n'
        'cite = "Memory_Datasheets/30/M2732A.pdf: SGS-THOMSON is now ST"\n'
    )

    @classmethod
    def setUpClass(cls):
        require_chip_database()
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

    def test_the_intel_row_has_the_intel_model(self):
        group = self.group("write:M2732A@INTEL")
        self.assertEqual(group["key"]["model"], "M2732A_INTEL")
        self.assertEqual(self.members(group), ["M2732A@INTEL"])

    def test_the_sgs_thomson_and_st_rows_have_the_sgs_thomson_model(self):
        group = self.group("write:M2732A@SGS-THOMSON")
        self.assertEqual(group["key"]["model"], "M2732A")
        self.assertEqual(self.members(group), ["M2732A@SGS-THOMSON", "M2732A@ST"])

    def test_no_member_is_the_unqualified_name(self):
        names = [
            member["chip"]
            for group in self.document["groups"]
            for member in group["members"]
        ]
        self.assertNotIn("M2732A", names)


class BuildNMC2732(unittest.TestCase):
    """The Fairchild and the National NMC2732 program the same (25 V, one 50 ms
    pulse), so the CLI takes NMC2732 without a manufacturer. Each has its own
    datasheet model: each row gets a group with its own model."""

    ROWS = (
        '[[row]]\nid = "NMC2732_FAIRCHILD"\nchip = "NMC2732@FAIRCHILD"\n\n'
        '[[row]]\nid = "NMC2732_NSC"\nchip = "NMC2732@NSC"\n'
    )

    @classmethod
    def setUpClass(cls):
        require_chip_database()
        with tempfile.TemporaryDirectory() as tmp:
            rows = Path(tmp) / "ds_rows.toml"
            rows.write_text(cls.ROWS)
            cls.document = ds_groups.build(APP_ROOT, HERE / "ds_ops.toml", rows)

    def group(self, group_id: str) -> dict:
        found = [g for g in self.document["groups"] if g["id"] == group_id]
        self.assertEqual(len(found), 1, group_id)
        return found[0]

    def test_each_row_has_its_own_model(self):
        for manufacturer in ("FAIRCHILD", "NSC"):
            for op in ("read", "write"):
                with self.subTest(manufacturer=manufacturer, op=op):
                    group = self.group(f"{op}:NMC2732@{manufacturer}")
                    self.assertEqual(group["key"]["model"], f"NMC2732_{manufacturer}")
                    self.assertEqual(
                        [member["chip"] for member in group["members"]],
                        [f"NMC2732@{manufacturer}"],
                    )

    def test_no_member_is_the_unqualified_name(self):
        names = [
            member["chip"]
            for group in self.document["groups"]
            for member in group["members"]
        ]
        self.assertNotIn("NMC2732", names)


if __name__ == "__main__":
    unittest.main()
