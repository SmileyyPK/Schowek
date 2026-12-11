"""SmileyyHub contract: --settings and --language are taken out of the arguments."""

import unittest

from schowek.hub import parse


class HubArgsTest(unittest.TestCase):
    def test_nothing(self):
        args = parse([])
        self.assertFalse(args.settings)
        self.assertIsNone(args.language)
        self.assertEqual(args.rest, [])

    def test_settings_and_language(self):
        args = parse(["--language", "pl", "--settings"])
        self.assertTrue(args.settings)
        self.assertEqual(args.language, "pl")
        self.assertEqual(args.rest, [])

    def test_equals_form_and_case(self):
        self.assertEqual(parse(["--language=EN"]).language, "en")

    def test_unknown_language_is_ignored(self):
        args = parse(["--language", "de", "--settings"])
        self.assertIsNone(args.language)
        self.assertTrue(args.settings)

    def test_language_without_value(self):
        args = parse(["--language"])
        self.assertIsNone(args.language)
        self.assertEqual(args.rest, [])

    def test_other_arguments_stay(self):
        args = parse(["-psn_0_123", "--settings", "song.mp3"])
        self.assertEqual(args.rest, ["-psn_0_123", "song.mp3"])


class RunTest(unittest.TestCase):
    """run(): --language zapisuje język przed zbudowaniem okna, --settings pokazuje ustawienia."""

    def tearDown(self):
        from schowek import i18n

        i18n.set_language(i18n.DEFAULT_LANGUAGE)

    def test_run_with_hub_arguments(self):
        import tempfile
        from pathlib import Path
        from unittest import mock

        from schowek import app as app_module
        from schowek.settings import Settings

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "settings.json"
            fake_app = mock.MagicMock()
            with mock.patch.object(app_module, "Settings") as settings_cls, \
                    mock.patch.object(app_module, "History"), mock.patch.object(app_module, "ClipboardWatcher"), \
                    mock.patch.object(app_module, "Clipboard"), mock.patch.object(app_module, "GlobalHotkey"), \
                    mock.patch.object(app_module.autostart, "refresh"), \
                    mock.patch.object(app_module, "App", return_value=fake_app) as app_cls:
                settings_cls.load.return_value = Settings(path)
                app_module.run(["--language", "pl", "--settings"])
            self.assertEqual(Settings.load(path).language, "pl")
            self.assertEqual(app_cls.call_args.kwargs["settings"].language, "pl")
            fake_app.after.assert_called_once_with(400, fake_app.show_settings)
            fake_app.mainloop.assert_called_once()


if __name__ == "__main__":
    unittest.main()
