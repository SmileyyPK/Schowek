"""Schowek systemowy — właściwa implementacja zależy od systemu."""

import sys

from .base import Clip

if sys.platform == "darwin":
    from ._macos import Clipboard
elif sys.platform == "win32":
    from ._windows import Clipboard
else:
    raise ImportError("Schowek działa na macOS i Windowsie.")

__all__ = ["Clip", "Clipboard"]
