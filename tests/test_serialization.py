import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from services import serialization


class TestSerialization(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.export_dir = Path(self.temp_dir.name)
        self.sample = [
            {
                "id": 1,
                "description": "Monthly salary",
                "category": "Income",
                "transaction_type": "income",
                "amount_cents": 250000,
                "transaction_date": "2026-11-01",
            },
            {
                "id": 2,
                "description": "Groceries",
                "category": "Food",
                "transaction_type": "expense",
                "amount_cents": 12500,
                "transaction_date": "2026-11-02",
            },
        ]
        self.patch_dir = patch.object(serialization, "EXPORT_DIR", self.export_dir)
        self.patch_dir.start()

    def tearDown(self):
        self.patch_dir.stop()
        self.temp_dir.cleanup()

    def test_json_round_trip(self):
        serialization.export_json(self.sample)
        self.assertEqual(serialization.import_json(), self.sample)

    def test_xml_round_trip(self):
        serialization.export_xml(self.sample)
        restored = serialization.import_xml()
        self.assertEqual(len(restored), 2)
        self.assertEqual(restored[0]["description"], "Monthly salary")
        self.assertEqual(restored[1]["amount_cents"], "12500")

    def test_binary_round_trip(self):
        serialization.export_binary(self.sample)
        self.assertEqual(serialization.import_binary(), self.sample)


if __name__ == "__main__":
    unittest.main()
