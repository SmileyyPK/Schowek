"""Punkt startowy wersji do pobrania (PyInstaller)."""
import os
import sys

if sys.platform not in ("darwin", "win32"):
    sys.exit("Schowek działa na macOS i Windowsie.")

from schowek.app import run

if os.environ.get("SMOKE_TEST"):  # CI: czy spakowana aplikacja ma wszystkie moduły
    import tkinter

    import customtkinter  # noqa: F401  (wczytuje motywy z plików danych)
    import schowek.clipboard  # noqa: F401
    import schowek.hotkey  # noqa: F401

    print("Tcl/Tk", tkinter.Tcl().eval("info patchlevel"))
    sys.exit(0)

run()
