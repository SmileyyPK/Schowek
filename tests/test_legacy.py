import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from clipzy import autostart, legacy
from tests.test_autostart import fake_winreg


class SettingsMigrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, True)

    def test_moves_old_settings_folder(self) -> None:
        old = self.home / ".schowek"
        old.mkdir()
        (old / "settings.json").write_text(json.dumps({"target": "de"}), encoding="utf-8")
        self.assertTrue(legacy.migrate_settings(self.home))
        self.assertFalse(old.exists())
        data = json.loads((self.home / ".clipzy" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(data["target"], "de")

    def test_keeps_new_settings_when_both_exist(self) -> None:
        (self.home / ".schowek").mkdir()
        (self.home / ".clipzy").mkdir()
        self.assertFalse(legacy.migrate_settings(self.home))
        self.assertTrue((self.home / ".schowek").exists())

    def test_nothing_to_move(self) -> None:
        self.assertFalse(legacy.migrate_settings(self.home))
        self.assertFalse((self.home / ".clipzy").exists())


class MacAutostartMigrationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.home = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.home, True)
        for patch in (mock.patch.object(sys, "platform", "darwin"),
                      mock.patch("pathlib.Path.home", return_value=self.home)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_replaces_old_agent_with_new_one(self) -> None:
        old = legacy.old_agent_path()
        old.parent.mkdir(parents=True)
        old.write_bytes(b"old")
        self.assertTrue(legacy.migrate_autostart())
        self.assertFalse(old.exists())
        self.assertTrue(autostart.is_enabled())

    def test_without_old_agent_does_not_enable_autostart(self) -> None:
        self.assertFalse(legacy.migrate_autostart())
        self.assertFalse(autostart.is_enabled())


class WindowsAutostartMigrationTest(unittest.TestCase):
    exe = r"C:\Users\ja\Pobrane\Clipzy-Windows.exe"

    def setUp(self) -> None:
        self.winreg = fake_winreg()
        self.winreg.KEY_QUERY_VALUE = 1
        for patch in (mock.patch.object(sys, "platform", "win32"),
                      mock.patch.dict(sys.modules, {"winreg": self.winreg}),
                      mock.patch.object(sys, "frozen", True, create=True),
                      mock.patch.object(sys, "executable", self.exe)):
            patch.start()
            self.addCleanup(patch.stop)

    def test_replaces_old_run_value(self) -> None:
        self.winreg.values["Schowek"] = r'"C:\stary\Schowek-Windows.exe"'
        self.assertTrue(legacy.migrate_autostart())
        self.assertNotIn("Schowek", self.winreg.values)
        self.assertIn(self.exe, self.winreg.values["Clipzy"])

    def test_without_old_value_changes_nothing(self) -> None:
        self.assertFalse(legacy.migrate_autostart())
        self.assertEqual(self.winreg.values, {})


if __name__ == "__main__":
    unittest.main()
