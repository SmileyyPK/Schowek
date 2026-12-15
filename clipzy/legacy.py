"""Przejście ze starej nazwy (Schowek, do wersji 1.6) na Clipzy.

Przy starcie przenosi ustawienia z ~/.schowek do ~/.clipzy i zamienia stary wpis
startu przy logowaniu (pl.smileyy.schowek / wartość „Schowek” w rejestrze) na nowy.
Każdy krok wykonuje się raz: gdy starych danych już nie ma, nic się nie dzieje.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Optional

from . import autostart

OLD_DIR = ".schowek"
NEW_DIR = ".clipzy"
OLD_LABEL = "pl.smileyy.schowek"
OLD_RUN_VALUE = "Schowek"


def migrate_settings(home: Optional[Path] = None) -> bool:
    """Przenosi stary folder ustawień, jeśli nowego jeszcze nie ma. Zwraca True, gdy coś przeniesiono."""
    home = home or Path.home()
    old, new = home / OLD_DIR, home / NEW_DIR
    if not old.is_dir() or new.exists():
        return False
    try:
        old.rename(new)
    except OSError:
        shutil.copytree(old, new)
    return True


def old_agent_path(home: Optional[Path] = None) -> Path:
    return (home or Path.home()) / "Library" / "LaunchAgents" / f"{OLD_LABEL}.plist"


def migrate_autostart(home: Optional[Path] = None, platform: Optional[str] = None) -> bool:
    """Usuwa stary wpis startu i włącza nowy. Zwraca True, gdy stary wpis był."""
    platform = platform or sys.platform
    if platform == "darwin":
        old = old_agent_path(home)
        if not old.exists():
            return False
        old.unlink()
    elif platform == "win32":
        if not _remove_old_run_value():
            return False
    else:
        return False
    if autostart.available():
        autostart.set_enabled(True)
    return True


def _remove_old_run_value() -> bool:
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, autostart.RUN_KEY, 0,
                            winreg.KEY_QUERY_VALUE | winreg.KEY_SET_VALUE) as key:
            winreg.QueryValueEx(key, OLD_RUN_VALUE)
            winreg.DeleteValue(key, OLD_RUN_VALUE)
            return True
    except OSError:
        return False


def migrate() -> None:
    """Wywoływane raz przy starcie aplikacji. Błędy nie zatrzymują startu."""
    for step in (migrate_settings, migrate_autostart):
        try:
            step()
        except OSError as error:
            print(f"⚠️  {error}")
