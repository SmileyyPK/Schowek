"""Teksty interfejsu po angielsku (domyślnie) i po polsku.

Wszystkie napisy widoczne dla użytkownika są tutaj. `t("klucz", nazwa=wartość)` zwraca tekst
w bieżącym języku; język zmienia `set_language("pl")`. Bez zapisanego ustawienia: angielski.
"""

from __future__ import annotations

import threading

DEFAULT_LANGUAGE = "en"
LANGUAGES = {"en": "English", "pl": "Polski"}  # kod -> nazwa w przełączniku (zawsze w swoim języku)

STRINGS: dict[str, dict[str, str]] = {
    "en": {
        # filtry
        "filter.all": "All",
        "filter.text": "Text",
        "filter.images": "Images",
        "filter.pinned": "Pinned",
        # czas
        "time.just_now": "just now",
        "time.minutes": "{n} min ago",
        "time.hours": "{n} h ago",
        # podpis wpisu
        "kind.image": "image",
        "kind.link": "link",
        "kind.code": "code",
        "kind.text": "text",
        "unit.line.one": "line",
        "unit.line.few": "lines",
        "unit.line.many": "lines",
        "unit.char.one": "char",
        "unit.char.few": "chars",
        "unit.char.many": "chars",
        # nagłówek, sekcja, wyszukiwarka
        "status.running": "RUNNING",
        "status.paused": "PAUSED",
        "section.history": "HISTORY",
        "search.placeholder": "Search history…",
        # dół okna
        "switch.pause": "Pause saving",
        "switch.login": "Open at login",
        "button.clear": "Clear",
        "button.quit": "Quit",
        "language.label": "Language",
        "hint.copy": "copy",
        "hint.hide": "hide",
        "hint.toggle": "show / hide",
        # pusta lista
        "empty.search.title": "Nothing found",
        "empty.search.text": "No entries with “{query}”. Esc clears the search.",
        "empty.pinned.title": "Nothing pinned",
        "empty.pinned.text": "Click the pin next to an entry to keep it at the top.",
        "empty.images.title": "No images",
        "empty.images.text": "Take a screenshot or copy an image and it will show up here.",
        "empty.all.title": "History goes here",
        "empty.all.text": "Copy something ({shortcut}) and it will show up here.",
        # komunikaty
        "toast.image_missing": "The image file is gone",
        "toast.copied": "Copied — paste with {shortcut}",
        "toast.cleared": "Cleared (pinned items kept)",
        "toast.paused": "Saving paused",
        "toast.resumed": "Saving again",
        "toast.failed": "Failed: {error}",
        "toast.login_on": "Schowek will start in the background after login",
        "toast.login_off": "Won't start at login",
        # aktualizacje
        "update.ready": "Version {version} is available",
        "update.download": "Download",
        "update.later": "Later",
        "update.checking": "Checking for updates…",
        "update.latest": "You have the latest version ({version})",
        "update.error.no_release": "There are no releases on GitHub yet.",
        "update.error.rate_limit": "GitHub is limiting requests right now. Try again later.",
        "update.error.http": "GitHub responded with error {code}.",
        "update.error.offline": "No connection to GitHub. Check your internet.",
        "update.error.no_version": "GitHub returned a release without a version number.",
        "update.error.failed": "Could not check for updates ({error}).",
        # skrót globalny
        "hotkey.handler_failed": "Could not install the shortcut handler (code {code}).",
        "hotkey.taken_app": "The shortcut {label} is used by another app (code {code}).",
        "hotkey.taken_program": "The shortcut {label} is used by another program (error {code}).",
        # terminal
        "cli.background": "Schowek is running in the background. Show the window: {shortcut}",
        "cli.dock_hint": "click the icon in the Dock",
        "cli.no_hotkey": "⚠️  {error} The window works without the shortcut.",
    },
    "pl": {
        "filter.all": "Wszystko",
        "filter.text": "Tekst",
        "filter.images": "Obrazki",
        "filter.pinned": "Przypięte",
        "time.just_now": "przed chwilą",
        "time.minutes": "{n} min temu",
        "time.hours": "{n} godz. temu",
        "kind.image": "obrazek",
        "kind.link": "link",
        "kind.code": "kod",
        "kind.text": "tekst",
        "unit.line.one": "linia",
        "unit.line.few": "linie",
        "unit.line.many": "linii",
        "unit.char.one": "znak",
        "unit.char.few": "znaki",
        "unit.char.many": "znaków",
        "status.running": "DZIAŁA",
        "status.paused": "WSTRZYMANE",
        "section.history": "HISTORIA",
        "search.placeholder": "Szukaj w historii…",
        "switch.pause": "Wstrzymaj zapisywanie",
        "switch.login": "Uruchamiaj przy logowaniu",
        "button.clear": "Wyczyść",
        "button.quit": "Zakończ",
        "language.label": "Język",
        "hint.copy": "kopiuj",
        "hint.hide": "ukryj",
        "hint.toggle": "pokaż / ukryj",
        "empty.search.title": "Nic nie znaleziono",
        "empty.search.text": "Brak wpisów z „{query}”. Esc czyści wyszukiwanie.",
        "empty.pinned.title": "Nic nie przypięto",
        "empty.pinned.text": "Kliknij pinezkę przy wpisie — zostanie na górze listy.",
        "empty.images.title": "Brak obrazków",
        "empty.images.text": "Zrób zrzut ekranu albo skopiuj obrazek, a pojawi się tutaj.",
        "empty.all.title": "Tu będzie historia",
        "empty.all.text": "Skopiuj coś ({shortcut}), a pojawi się tutaj.",
        "toast.image_missing": "Plik obrazka zniknął",
        "toast.copied": "Skopiowano — wklej {shortcut}",
        "toast.cleared": "Wyczyszczono (przypięte zostały)",
        "toast.paused": "Zapisywanie wstrzymane",
        "toast.resumed": "Zapisuję dalej",
        "toast.failed": "Nie udało się: {error}",
        "toast.login_on": "Schowek ruszy w tle po zalogowaniu",
        "toast.login_off": "Bez startu przy logowaniu",
        "update.ready": "Nowa wersja {version} jest gotowa",
        "update.download": "Pobierz",
        "update.later": "Później",
        "update.checking": "Sprawdzam aktualizacje…",
        "update.latest": "Masz najnowszą wersję ({version})",
        "update.error.no_release": "Na GitHubie nie ma jeszcze żadnego wydania.",
        "update.error.rate_limit": "GitHub chwilowo ograniczył liczbę zapytań. Spróbuj później.",
        "update.error.http": "GitHub odpowiedział błędem {code}.",
        "update.error.offline": "Brak połączenia z GitHubem. Sprawdź internet.",
        "update.error.no_version": "GitHub zwrócił wydanie bez numeru wersji.",
        "update.error.failed": "Nie udało się sprawdzić aktualizacji ({error}).",
        "hotkey.handler_failed": "Nie udało się zainstalować obsługi skrótu (kod {code}).",
        "hotkey.taken_app": "Skrót {label} jest zajęty przez inną aplikację (kod {code}).",
        "hotkey.taken_program": "Skrót {label} jest zajęty przez inny program (błąd {code}).",
        "cli.background": "Schowek działa w tle. Pokaż okno: {shortcut}",
        "cli.dock_hint": "kliknij ikonę w Docku",
        "cli.no_hotkey": "⚠️  {error} Okno działa bez skrótu.",
    },
}

_lock = threading.Lock()
_language = DEFAULT_LANGUAGE


def normalize(code: object) -> str:
    """Znany kod języka albo domyślny angielski (np. dla starego pliku ustawień bez tego klucza)."""
    return code if isinstance(code, str) and code in STRINGS else DEFAULT_LANGUAGE


def set_language(code: str) -> str:
    global _language
    with _lock:
        _language = normalize(code)
        return _language


def get_language() -> str:
    return _language


def t(key: str, **kwargs: object) -> str:
    """Tekst w bieżącym języku; brakujący klucz: angielski, a w ostateczności sam klucz."""
    text = STRINGS[_language].get(key) or STRINGS[DEFAULT_LANGUAGE].get(key, key)
    return text.format(**kwargs) if kwargs else text


def plural(n: int, unit: str) -> str:
    """'1 char', '5 chars' / '1 znak', '2 znaki', '5 znaków' — odmiana przy liczbach."""
    if n == 1:
        form = "one"
    elif _language == "pl" and 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        form = "few"
    else:
        form = "many"
    return f"{n} {t(f'unit.{unit}.{form}')}"
