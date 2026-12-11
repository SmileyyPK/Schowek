"""Uruchamianie: python -m schowek"""

import sys

if sys.platform not in ("darwin", "win32"):
    sys.exit("Schowek runs on macOS and Windows.")

from .app import run

if __name__ == "__main__":
    run()
