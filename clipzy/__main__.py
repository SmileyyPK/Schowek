"""Uruchamianie: python -m clipzy"""

import sys

if sys.platform not in ("darwin", "win32"):
    sys.exit("Clipzy runs on macOS and Windows.")

from .app import run

if __name__ == "__main__":
    run()
