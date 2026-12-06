import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import facts  # noqa: E402

TOML = '''[[messages]]
id          = 0xC2
name        = "MSG_ERR_BAD_COMMAND"
severity    = "ERROR"
format      = "Command refused, reason %d"
'''


class Facts(unittest.TestCase):
    def test_chip_splits_comma_names(self):
        db = {"WINBOND": [{"part_number": "W27C512,W27E512"}]}
        self.assertEqual(len(facts.chip_rows(db, "w27e512")), 1)
        self.assertEqual(facts.chip_rows(db, "W27C51"), [])

    def test_error_by_id_and_name(self):
        e = facts.catalog_entries(TOML)
        self.assertEqual(facts.find_errors(e, "0xc2")[0]["name"], "MSG_ERR_BAD_COMMAND")
        self.assertEqual(len(facts.find_errors(e, "bad_command")), 1)
        self.assertEqual(facts.find_errors(e, "0x01"), [])


if __name__ == "__main__":
    unittest.main()
