"""Menedżer schowka z historią."""

try:  # plik dopisuje packaging/build.py na podstawie tagu wersji
    from ._build_version import VERSION as __version__
except ImportError:
    __version__ = "1.3.0"

REPO = "schowek"  # github.com/SmileyyPK/<REPO> — stąd sprawdzanie aktualizacji
APP_NAME = "Schowek"
