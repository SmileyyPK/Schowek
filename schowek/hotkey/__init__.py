"""Skrót klawiszowy działający w całym systemie — pokazuje i chowa okno."""

import sys

from .base import HotkeyError

if sys.platform == "darwin":
    from ._macos import GlobalHotkey
elif sys.platform == "win32":
    from ._windows import GlobalHotkey
else:
    raise ImportError("Skrót globalny działa na macOS i Windowsie.")

__all__ = ["GlobalHotkey", "HotkeyError"]
