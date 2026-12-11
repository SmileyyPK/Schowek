"""Testy języka interfejsu: angielski domyślnie, polski do wyboru, zapis ustawienia, komplet tłumaczeń."""

import json
import string
import tempfile
import time
import unittest
from pathlib import Path

from schowek import i18n
from schowek.app import describe, time_ago
from schowek.history import Item
from schowek.i18n import plural, t
from schowek.settings import Settings


def placeholders(text: str) -> set:
    return {name for _, name, _, _ in string.Formatter().parse(text) if name}


def item(text: str) -> Item:
    now = time.time()
    return Item(id=1, kind="text", text=text, hash="x", pinned=False, created=now, last_used=now)


class LanguageTest(unittest.TestCase):
    def tearDown(self):
        i18n.set_language(i18n.DEFAULT_LANGUAGE)

    def test_english_is_the_default(self):
        self.assertEqual(i18n.DEFAULT_LANGUAGE, "en")
        self.assertEqual(i18n.get_language(), "en")
        self.assertEqual(t("button.quit"), "Quit")
        self.assertEqual(t("filter.all"), "All")

    def test_switching_to_polish_changes_texts(self):
        i18n.set_language("pl")
        self.assertEqual(t("button.quit"), "Zakończ")
        self.assertEqual(t("toast.copied", shortcut="⌘V"), "Skopiowano — wklej ⌘V")
        self.assertEqual(time_ago(time.time()), "przed chwilą")
        self.assertEqual(describe(item("abcde"), "text"), "tekst · 5 znaków · przed chwilą")
        i18n.set_language("en")
        self.assertEqual(describe(item("abcde"), "text"), "text · 5 chars · just now")

    def test_unknown_language_falls_back_to_english(self):
        self.assertEqual(i18n.set_language("de"), "en")
        self.assertEqual(i18n.normalize(None), "en")

    def test_plural_forms(self):
        self.assertEqual([plural(n, "char") for n in (1, 2, 5)], ["1 char", "2 chars", "5 chars"])
        i18n.set_language("pl")
        self.assertEqual([plural(n, "char") for n in (1, 2, 5, 12, 22)],
                         ["1 znak", "2 znaki", "5 znaków", "12 znaków", "22 znaki"])
        self.assertEqual(plural(3, "line"), "3 linie")

    def test_every_key_exists_in_every_language(self):
        keys = set(i18n.STRINGS[i18n.DEFAULT_LANGUAGE])
        self.assertEqual(set(i18n.STRINGS), set(i18n.LANGUAGES))
        for language, strings in i18n.STRINGS.items():
            with self.subTest(language=language):
                self.assertEqual(set(strings), keys)
                self.assertTrue(all(value.strip() for value in strings.values()))

    def test_placeholders_match_between_languages(self):
        for key, english in i18n.STRINGS["en"].items():
            for language, strings in i18n.STRINGS.items():
                with self.subTest(key=key, language=language):
                    self.assertEqual(placeholders(strings[key]), placeholders(english))


class SettingsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "settings.json"

    def tearDown(self):
        self.tmp.cleanup()

    def test_no_file_means_english(self):
        self.assertEqual(Settings.load(self.path).language, "en")

    def test_old_file_without_language_means_english(self):
        self.path.write_text(json.dumps({"other": 1}), "utf-8")
        self.assertEqual(Settings.load(self.path).language, "en")

    def test_broken_file_means_english(self):
        self.path.write_text("{nie json", "utf-8")
        self.assertEqual(Settings.load(self.path).language, "en")

    def test_language_persists_and_other_keys_stay(self):
        self.path.write_text(json.dumps({"other": 1}), "utf-8")
        settings = Settings.load(self.path)
        settings.language = "pl"
        settings.save()
        self.assertEqual(Settings.load(self.path).language, "pl")
        self.assertEqual(json.loads(self.path.read_text("utf-8")), {"other": 1, "language": "pl"})


if __name__ == "__main__":
    unittest.main()
