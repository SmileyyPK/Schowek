"""Schowek Windows (WinAPI przez pywin32) — tekst i obrazki."""

from __future__ import annotations

import io
import time
from contextlib import contextmanager
from typing import Iterator, Optional

import pywintypes
import win32clipboard as wcb
import win32con
from PIL import BmpImagePlugin, Image

from .base import Clip, convert, prefer_text, to_png

# Menedżery haseł (KeePass, 1Password, Bitwarden) dokładają te formaty do haseł.
# https://learn.microsoft.com/windows/win32/dataxchg/clipboard-formats#cloud-clipboard-and-clipboard-history-formats
PRIVATE_FORMATS = ("ExcludeClipboardContentFromMonitorProcessing", "Clipboard Viewer Ignore")
RICH_FORMATS = ("HTML Format", "Rich Text Format")


def _png_to_dib(png: bytes) -> bytes:
    """BMP bez 14-bajtowego nagłówka pliku = CF_DIB, który rozumie każdy program."""
    with Image.open(io.BytesIO(png)) as image:
        out = io.BytesIO()
        image.convert("RGB").save(out, format="BMP")
    return out.getvalue()[14:]


class ClipboardBusy(Exception):
    """Inny program trzyma schowek otwarty."""


class Clipboard:
    def __init__(self) -> None:
        self._private = [wcb.RegisterClipboardFormat(name) for name in PRIVATE_FORMATS]
        self._rich = [wcb.RegisterClipboardFormat(name) for name in RICH_FORMATS] + [win32con.CF_HDROP]
        self._history_flag = wcb.RegisterClipboardFormat("CanIncludeInClipboardHistory")
        self._png = wcb.RegisterClipboardFormat("PNG")

    def change_count(self) -> int:
        """Odpowiednik changeCount z macOS: numer rośnie przy każdej zmianie schowka."""
        return int(wcb.GetClipboardSequenceNumber())

    @contextmanager
    def _opened(self, attempts: int = 10) -> Iterator[None]:
        # Schowek może mieć otwarty tylko jeden program naraz — próbujemy kilka razy.
        for _ in range(attempts):
            try:
                wcb.OpenClipboard()
                break
            except pywintypes.error:
                time.sleep(0.05)
        else:
            raise ClipboardBusy("Schowek jest zajęty przez inny program.")
        try:
            yield
        finally:
            wcb.CloseClipboard()

    def _available(self, fmt: int) -> bool:
        return bool(wcb.IsClipboardFormatAvailable(fmt))

    def _is_private(self) -> bool:
        if any(self._available(fmt) for fmt in self._private):
            return True
        if self._available(self._history_flag):
            # DWORD 0 = „nie zapisuj w historii schowka”
            return bytes(wcb.GetClipboardData(self._history_flag))[:4] == b"\0\0\0\0"
        return False

    def read(self) -> Optional[Clip]:
        with self._opened():
            if self._is_private():
                return None
            text = ""
            if self._available(win32con.CF_UNICODETEXT):
                text = wcb.GetClipboardData(win32con.CF_UNICODETEXT) or ""
            has_rich = any(self._available(fmt) for fmt in self._rich)
            has_png = self._available(self._png)
            has_dib = self._available(win32con.CF_DIB)

            if prefer_text(bool(text.strip()), has_rich, has_png or has_dib):
                return Clip("text", text=text)
            if has_png:
                # Przeglądarki dają PNG — zachowuje przezroczystość.
                return Clip("image", png=convert(bytes(wcb.GetClipboardData(self._png)), "PNG"))
            if has_dib:
                # CF_DIB to bitmapa bez nagłówka pliku; Pillow czyta ją jako format „DIB”.
                dib = bytes(wcb.GetClipboardData(win32con.CF_DIB))
                with BmpImagePlugin.DibImageFile(io.BytesIO(dib)) as image:
                    return Clip("image", png=to_png(image))
        return None

    def write(self, clip: Clip) -> None:
        with self._opened():
            wcb.EmptyClipboard()
            if clip.kind == "text":
                wcb.SetClipboardText(clip.text, win32con.CF_UNICODETEXT)
                return
            wcb.SetClipboardData(win32con.CF_DIB, _png_to_dib(clip.png))
            wcb.SetClipboardData(self._png, clip.png)  # z przezroczystością, dla nowszych programów
