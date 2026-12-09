"""Uruchamianie: python -m schowek"""

import sys

if sys.platform not in ("darwin", "win32"):
    sys.exit("Schowek działa na macOS i Windowsie.")

from .app import run

if __name__ == "__main__":
    run()
