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
    import schowek.updates  # noqa: F401
    import certifi

    from schowek.tk_fonts import FONT_DIR

    print("Tcl/Tk", tkinter.Tcl().eval("info patchlevel"))
    if not os.path.exists(certifi.where()):
        sys.exit("Brak certyfikatów certifi (sprawdzanie aktualizacji)")
    fonts = sorted(f.name for f in FONT_DIR.glob("*.ttf"))
    print("Czcionki:", ", ".join(fonts))
    if not fonts:
        sys.exit(f"Brak czcionek w {FONT_DIR}")
    sys.exit(0)

run()
