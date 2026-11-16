import unittest
from services.localization import Localization


class TestLocalization(unittest.TestCase):

    def test_english_translation(self):
        language = Localization("en")
        self.assertEqual(language.get("dashboard"), "Dashboard")

    def test_russian_translation(self):
        language = Localization("ru")
        self.assertEqual(
            language.get("dashboard"),
            "Панель управления"
        )

    def test_language_switch(self):
        language = Localization("en")
        language.load_language("ru")
        self.assertEqual(language.get("income"), "Доходы")


if __name__ == "__main__":
    unittest.main()