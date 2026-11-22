import unittest
from services.localization import Localization


class TestLocalization(unittest.TestCase):
    def test_english_translation(self):
        localization = Localization("en")
        self.assertEqual(localization.get("dashboard"), "Dashboard")

    def test_russian_translation(self):
        localization = Localization("ru")
        self.assertEqual(localization.get("dashboard"), "Панель управления")

    def test_language_switch(self):
        localization = Localization("en")
        localization.load_language("ru")
        self.assertEqual(localization.get("reports"), "Отчёты")

    def test_unknown_language_falls_back_to_english(self):
        localization = Localization("fr")
        self.assertEqual(localization.language, "en")


if __name__ == "__main__":
    unittest.main()
