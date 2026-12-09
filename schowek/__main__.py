"""Uruchamianie: python -m schowek"""

import sys

if sys.platform != "darwin":
    sys.exit("Ta wersja obsługuje schowek macOS (NSPasteboard).")

from .app import run

if __name__ == "__main__":
    run()
