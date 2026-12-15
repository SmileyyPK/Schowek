"""Wspólne elementy wszystkich systemów."""

from __future__ import annotations

import io
from dataclasses import dataclass
from typing import Optional, Protocol

from PIL import Image


@dataclass(frozen=True)
class Clip:
    kind: str  # "text" albo "image"
    text: str = ""
    png: bytes = b""


class ClipboardBackend(Protocol):
    """To musi umieć schowek każdego systemu."""

    def change_count(self) -> int: ...
    def read(self) -> Optional[Clip]: ...
    def write(self, clip: Clip) -> None: ...


def to_png(image: Image.Image) -> bytes:
    out = io.BytesIO()
    image.save(out, format="PNG")
    return out.getvalue()


def convert(data: bytes, fmt: str) -> bytes:
    """Zamienia obrazek (np. TIFF, PNG) na inny format: 'PNG', 'TIFF', 'BMP'."""
    with Image.open(io.BytesIO(data)) as image:
        out = io.BytesIO()
        image.save(out, format=fmt)
        return out.getvalue()


def prefer_text(has_text: bool, has_rich_text: bool, has_image: bool) -> bool:
    """Czy zapisać tekst, gdy w schowku jest też obrazek?

    Word, Excel czy Finder dokładają do kopiowanego tekstu/pliku obrazek (podgląd, ikonę).
    Jeśli obok zwykłego tekstu jest wersja sformatowana (RTF/HTML) albo plik — to tekst.
    Zrzut ekranu czy obrazek z przeglądarki nie mają zwykłego tekstu — to obrazek.
    """
    if not has_text:
        return False
    return has_rich_text or not has_image
