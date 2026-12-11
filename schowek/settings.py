"""Ustawienia aplikacji w ~/.schowek/settings.json (na razie tylko język interfejsu)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from . import i18n
from .history import DEFAULT_DIR

DEFAULT_PATH = DEFAULT_DIR / "settings.json"


class Settings:
    def __init__(self, path: Optional[Path] = None, language: str = i18n.DEFAULT_LANGUAGE) -> None:
        self.path = path or DEFAULT_PATH
        self.language = i18n.normalize(language)
        self._extra: dict = {}  # nieznane klucze zostają w pliku nietknięte

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "Settings":
        """Brak pliku, uszkodzony plik albo brak klucza `language`: angielski."""
        settings = cls(path)
        try:
            data = json.loads(settings.path.read_text("utf-8"))
        except (OSError, ValueError):
            return settings
        if isinstance(data, dict):
            settings._extra = {k: v for k, v in data.items() if k != "language"}
            settings.language = i18n.normalize(data.get("language"))
        return settings

    def save(self) -> None:
        """Rzuca OSError, gdy nie da się zapisać pliku."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        data = {**self._extra, "language": self.language}
        self.path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
