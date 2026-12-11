"""Test okna: przełącznik języka przebudowuje interfejs i zapisuje wybór (ustawienia w folderze tymczasowym)."""

import json
import tempfile
import tkinter
import unittest
from pathlib import Path
from unittest import mock

from schowek import app as app_module
from schowek import i18n
from schowek.clipboard.base import Clip
from schowek.history import History
from schowek.settings import Settings
from schowek.watcher import ClipboardWatcher
from tests.helpers import FakeClipboard


def texts(widget) -> list:
    found = []
    for child in widget.winfo_children():
        try:
            text = child.cget("text")
        except (ValueError, tkinter.TclError):
            text = None
        if isinstance(text, str) and text.strip():
            found.append(text)
        found += texts(child)
    return found


class LanguageSwitchTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        folder = Path(self.tmp.name)
        self.history = History(folder)
        self.history.add(Clip("text", text="hello"))
        self.settings = Settings(folder / "settings.json")
        patcher = mock.patch.object(app_module.autostart, "is_enabled", return_value=False)
        patcher.start()
        self.addCleanup(patcher.stop)
        try:
            self.app = app_module.App(self.history, ClipboardWatcher(FakeClipboard()), "Ctrl+Alt+V",
                                      settings=self.settings)
        except tkinter.TclError as error:  # brak ekranu
            self.history.close()
            self.tmp.cleanup()
            self.skipTest(f"Tk niedostępny: {error}")
        self.app.withdraw()

    def tearDown(self):
        self.app.quit_app()
        i18n.set_language(i18n.DEFAULT_LANGUAGE)
        self.tmp.cleanup()

    def test_english_by_default_then_polish_after_switch(self):
        self.app.update()
        shown = texts(self.app)
        self.assertIn("Quit", shown)
        self.assertIn("Pause saving", shown)
        self.assertEqual(self.app.language_switch.get(), "English")

        self.app.search.insert(0, "hel")
        self.app._on_language("Polski")
        self.app.update()
        shown = texts(self.app)
        self.assertIn("Zakończ", shown)
        self.assertIn("Wstrzymaj zapisywanie", shown)
        self.assertNotIn("Quit", shown)
        self.assertEqual(self.app.search.get(), "hel")  # wyszukiwanie przetrwało przebudowę
        self.assertEqual(json.loads(self.settings.path.read_text("utf-8"))["language"], "pl")
        self.assertEqual(Settings.load(self.settings.path).language, "pl")

        # SmileyyHub --settings: podświetlenie ustawień na dole okna (jedno okno Tk na test, macOS nie lubi dwóch)
        with mock.patch.object(self.app, "show"):
            self.app.show_settings()
        self.assertEqual(self.app.language_label.cget("text_color"), app_module.RED)
        self.app._blink_settings(0)
        self.assertEqual(self.app.language_label.cget("text_color"), app_module.DIM)


if __name__ == "__main__":
    unittest.main()
