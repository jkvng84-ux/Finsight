
import unittest
from services.validators import (
    validate_description,
    validate_category,
    validate_month
)


class TestValidators(unittest.TestCase):

    def test_valid_description(self):
        self.assertTrue(validate_description("Monthly salary"))

    def test_invalid_description(self):
        self.assertFalse(validate_description("Salary@123!"))

    def test_valid_category(self):
        self.assertTrue(validate_category("Food & Dining"))

    def test_valid_month(self):
        self.assertTrue(validate_month("2026-11"))

    def test_invalid_month(self):
        self.assertFalse(validate_month("2026-15"))


if __name__ == "__main__":
    unittest.main()
