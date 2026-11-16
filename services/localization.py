import json
from pathlib import Path

TRANSLATION_DIR = (
    Path(__file__).resolve().parent.parent
    / "resources"
    / "translations"
)


class Localization:

    def __init__(self, language="en"):
        self.language = language
        self.translations = {}
        self.load_language(language)

    def load_language(self, language):
        if language not in ("en", "ru"):
            language = "en"

        path = TRANSLATION_DIR / f"{language}.json"

        with open(path, "r", encoding="utf-8") as file:
            self.translations = json.load(file)

        self.language = language

    def get(self, key):
        return self.translations.get(key, key)