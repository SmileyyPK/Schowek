"""Okno menedżera schowka (customtkinter) w stylu strony smileyy. — tylko ciemny motyw."""

from __future__ import annotations

import queue
import re
import sys
import threading
import time
import tkinter
import webbrowser
from typing import Callable, Optional
from urllib.parse import urlparse

import customtkinter as ctk
from PIL import Image

from . import APP_NAME, REPO, __version__, autostart, i18n, legacy, selfupdate, updates
from .clipboard import Clipboard
from .history import History, Item
from .hotkey import GlobalHotkey, HotkeyError
from .hub import parse as parse_hub_args
from .i18n import plural, t
from .settings import Settings
from .theme import (
    APP_ICO, BG, BG_2, DIM, ERROR_TEXT, ICON_BG, LINE, LINE_2, MUTED, OK, ON_RED, ON_SELECTED, PANEL,
    PANEL_2, RED, RED_2, RED_HOVER, RED_LINE, RED_SOFT, TEXT, Picture, app_icon, font, ghost_button, icon, kbd,
    mono_font, rounded,
)
from .tk_fonts import load_fonts
from .watcher import ClipboardWatcher

FILTERS = {"all": {}, "text": {"kind": "text"}, "images": {"kind": "image"}, "pinned": {"pinned_only": True}}
THUMB_W, THUMB_H = 160, 56  # największa miniatura obrazka w liście
WIDTH = 520
PAD = 24  # margines okna
IS_MAC = sys.platform == "darwin"
MOD = "Command" if IS_MAC else "Control"  # nazwa modyfikatora w tkinterze
PASTE = "⌘V" if IS_MAC else "Ctrl+V"
COPY = "⌘C" if IS_MAC else "Ctrl+C"
FIND = "⌘F" if IS_MAC else "Ctrl+F"
ENTER = "↩" if IS_MAC else "Enter"

URL = re.compile(r"^(https?://|www\.)\S+$", re.IGNORECASE)
UPDATE_EVERY_MS = 24 * 60 * 60 * 1000  # okno działa w tle cały dzień — sprawdzamy raz na dobę
CODE_HINTS = ("{", "}", ";", "=>", "();", "</", "def ", "import ", "return ", "const ", "function ", "print(")


def time_ago(timestamp: float) -> str:
    seconds = int(time.time() - timestamp)
    if seconds < 60:
        return t("time.just_now")
    if seconds < 3600:
        return t("time.minutes", n=seconds // 60)
    if seconds < 86400:
        return t("time.hours", n=seconds // 3600)
    return time.strftime("%d.%m %H:%M", time.localtime(timestamp))


def preview(text: str, limit: int = 90) -> str:
    one_line = " ⏎ ".join(line.strip() for line in text.strip().splitlines() if line.strip())
    return one_line if len(one_line) <= limit else one_line[: limit - 1] + "…"


def look_of(item: Item) -> str:
    """Rodzaj wpisu tylko do wyglądu (ikona, podpis): image, link, code albo text."""
    if item.kind == "image":
        return "image"
    text = item.text.strip()
    if URL.match(text):
        return "link"
    hits = sum(hint in text for hint in CODE_HINTS)
    lines = [line for line in text.splitlines() if line.strip()]
    if hits >= 2 or (hits and len(lines) >= 2):
        return "code"
    return "text"


def describe(item: Item, look: str, size: Optional[tuple[int, int]] = None) -> str:
    """Podpis pod wpisem: rodzaj · szczegół · kiedy."""
    when = time_ago(item.last_used)
    if look == "image":
        name = t("kind.image")
        return f"{name} · {size[0]}×{size[1]} · {when}" if size else f"{name} · {when}"
    if look == "link":
        url = item.text.strip()
        host = urlparse(url if "://" in url else "http://" + url).netloc
        return f"{t('kind.link')} · {host.removeprefix('www.')} · {when}"
    if look == "code":
        lines = len([line for line in item.text.splitlines() if line.strip()])
        return f"{t('kind.code')} · {plural(lines, 'line')} · {when}"
    return f"{t('kind.text')} · {plural(len(item.text.strip()), 'char')} · {when}"


def fit(text: str, font_: ctk.CTkFont, width: int) -> str:
    """Skraca tekst z „…”, żeby zmieścił się w jednej linii o danej szerokości."""
    if font_.measure(text) <= width:
        return text
    lo, hi = 0, len(text)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font_.measure(text[:mid].rstrip() + "…") <= width:
            lo = mid
        else:
            hi = mid - 1
    return text[:lo].rstrip() + "…"


class Pills(ctk.CTkFrame):
    """Filtry-pigułki jak „Pokaż: Wszystkie 06” na stronie. Aktywny: czerwona poświata z obrysem.

    `values` to klucze filtrów, `labels` — ich podpisy w bieżącym języku.
    """

    def __init__(self, master, values: list[str], command: Callable[[str], None],
                 labels: Optional[dict[str, str]] = None) -> None:
        super().__init__(master, fg_color="transparent")
        self._value = values[0]
        self._hover: Optional[str] = None
        self._command = command
        self._pills: dict[str, tuple[ctk.CTkFrame, ctk.CTkLabel, ctk.CTkLabel]] = {}
        name_font, count_font = font(13), mono_font(11)
        for value in values:
            pill = ctk.CTkFrame(self, corner_radius=15, border_width=1, fg_color=BG, cursor="hand2")
            name = ctk.CTkLabel(pill, text=(labels or {}).get(value, value), font=name_font, height=20, cursor="hand2")
            count = ctk.CTkLabel(pill, text="", font=count_font, height=20, cursor="hand2")
            name.pack(side="left", padx=(12, 0), pady=5)
            count.pack(side="left", padx=(6, 12), pady=5)
            pill.pack(side="left", padx=(0, 4))
            for widget in (pill, name, count):
                widget.bind("<Button-1>", lambda _, v=value: self._click(v))
                widget.bind("<Enter>", lambda _, v=value: self._set_hover(v))
                widget.bind("<Leave>", lambda _: self._set_hover(None))
            self._pills[value] = (pill, name, count)
        self._paint()

    def get(self) -> str:
        return self._value

    def set(self, value: str) -> None:
        self._value = value
        self._paint()

    def set_counts(self, counts: dict[str, int]) -> None:
        for value, (_, _, count) in self._pills.items():
            count.configure(text=f"{counts.get(value, 0):02d}")

    def _click(self, value: str) -> None:
        self.set(value)
        self._command(value)

    def _set_hover(self, value: Optional[str]) -> None:
        if value != self._hover:
            self._hover = value
            self._paint()

    def _paint(self) -> None:
        for value, (pill, name, count) in self._pills.items():
            active, hot = value == self._value, value == self._hover
            pill.configure(fg_color=RED_SOFT if active else BG,
                           border_color=RED_LINE if active else LINE_2 if hot else BG)
            name.configure(text_color=TEXT if active or hot else MUTED)
            count.configure(text_color=RED if active else DIM)


class RowLook:
    """Wygląd jednego wiersza listy: kolory po najechaniu myszą i ikony przycisków."""

    def __init__(self, row: ctk.CTkFrame, pin: ctk.CTkButton, trash: ctk.CTkButton, item: Item, selected: bool) -> None:
        self.row, self.pin, self.trash = row, pin, trash
        self.item, self.selected = item, selected
        self.hovered = False
        self.trash_hot = False
        self.paint()

    def set_hover(self, on: bool) -> None:
        if on != self.hovered:
            self.hovered = on
            if not self.selected:
                self.row.configure(fg_color=PANEL_2 if on else PANEL)
            self.paint()

    def set_trash_hot(self, on: bool) -> None:
        self.trash_hot = on
        self.paint()

    def paint(self) -> None:
        # Nieprzypięta pinezka i kosz są ledwo widoczne, dopóki nie najedziesz na wiersz.
        if self.selected:
            pin = ("pin-filled", TEXT) if self.item.pinned else ("pin", ON_SELECTED)
            trash = TEXT if self.trash_hot else ON_SELECTED
        else:
            pin = ("pin-filled", RED) if self.item.pinned else ("pin", MUTED if self.hovered else LINE_2)
            trash = ERROR_TEXT if self.trash_hot else MUTED if self.hovered else LINE_2
        self.pin.configure(image=icon(*pin))
        self.trash.configure(image=icon("trash", trash))


class App(ctk.CTk):
    def __init__(self, history: History, watcher: ClipboardWatcher, hotkey_label: str = "",
                 settings: Optional[Settings] = None) -> None:
        load_fonts()  # przed utworzeniem okna — inaczej Tk nie zobaczy czcionek ze strony
        ctk.set_appearance_mode("dark")
        super().__init__(fg_color=BG)
        self.title(APP_NAME)
        self.geometry(f"{WIDTH}x680")
        self.minsize(460, 520)  # mniej — pigułki filtrów i przyciski by się nie zmieściły
        if sys.platform == "win32" and APP_ICO.exists():
            self.iconbitmap(str(APP_ICO))  # zamiast niebieskiej ikony customtkinter

        self.history = history
        self.watcher = watcher
        self.settings = settings if settings is not None else Settings.load()
        i18n.set_language(self.settings.language)
        selfupdate.language = i18n.get_language
        self._thumbs: dict[str, tuple[Picture, tuple[int, int]]] = {}
        self._titles: list[tuple[ctk.CTkLabel, str, ctk.CTkFont, int]] = []
        self._list_width = 0
        self._fit_job: Optional[str] = None
        self._search_job: Optional[str] = None
        self._toast_job: Optional[str] = None
        self.hotkey_label = hotkey_label
        # Skrót może przyjść z innego wątku (Windows) — okno sprawdza tę flagę w swojej pętli.
        self.show_requested = threading.Event()
        self._hint_shown = False
        self._update_skipped = ""  # wersja, dla której zamknięto pasek „Później”
        self._update_release: Optional[updates.Release] = None
        self._update_visible = False  # pasek „nowa wersja” wraca po przebudowie okna (zmiana języka)

        self._build()
        self.refresh()
        self.after(100, self._drain_queue)
        # Zamknięcie okna tylko je chowa — nasłuch i skrót działają dalej.
        self.protocol("WM_DELETE_WINDOW", self.hide)
        self.bind(f"<{MOD}-q>", lambda _: self.quit_app())
        if IS_MAC:
            self.createcommand("tk::mac::Quit", self.quit_app)  # ⌘Q i „Zakończ” z menu
            self.createcommand("tk::mac::ReopenApplication", self.show)  # klik w ikonę w Docku
        if updates.auto_check_allowed():
            self.after(3000, self._check_updates)

    # ---------- wygląd ----------

    def _build(self) -> None:
        self._fonts = {
            "title": font(14), "code": mono_font(13), "sub": mono_font(11),
            "empty": font(22, bold=True), "text": font(13),
        }

        # nagłówek marki: ikona + „Clipzy.” + status po prawej
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=PAD, pady=(20, 0))
        logo = app_icon(30)
        if logo is not None:
            ctk.CTkLabel(header, text="", image=logo, width=30).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(header, text=APP_NAME, font=font(28, bold=True), text_color=TEXT).pack(side="left")
        ctk.CTkLabel(header, text=".", font=font(28, bold=True), text_color=RED).pack(side="left")
        self.status_text = ctk.CTkLabel(header, text="", font=mono_font(11), text_color=DIM)
        self.status_text.pack(side="right")
        self.status_dot = ctk.CTkLabel(header, text="●", font=mono_font(10), text_color=OK, width=12)
        self.status_dot.pack(side="right", padx=(0, 6))
        self._paint_status()

        # pasek „nowa wersja” — pokazywany dopiero, gdy GitHub ma nowsze wydanie
        self.update_bar = ctk.CTkFrame(self, fg_color=RED_SOFT, border_width=1, border_color=RED_LINE, corner_radius=12)
        self.update_text = ctk.CTkLabel(self.update_bar, text="", font=font(13, bold=True), text_color=TEXT, anchor="w")
        self.update_text.pack(side="left", padx=(14, 6), pady=8)
        ctk.CTkButton(self.update_bar, text=t("update.later"), command=self._skip_update, width=70, height=28, corner_radius=14,
                      fg_color="transparent", hover_color=PANEL_2, text_color=MUTED, font=font(12, bold=True)
                      ).pack(side="right", padx=(0, 10))
        self.update_button = ctk.CTkButton(self.update_bar, text=selfupdate.t("install"), command=self._download_update,
                                           width=130, height=28, corner_radius=14, fg_color=RED, hover_color=RED_HOVER,
                                           text_color=ON_RED, font=font(12, bold=True))
        self.update_button.pack(side="right", padx=(0, 4))
        self._header = header

        # etykieta sekcji jak na stronie: czerwona kreska, „01 · HISTORIA”, licznik
        section = ctk.CTkFrame(self, fg_color="transparent")
        section.pack(fill="x", padx=PAD, pady=(18, 10))
        ctk.CTkFrame(section, width=32, height=2, corner_radius=0, fg_color=RED).pack(anchor="w", pady=(0, 6))
        ctk.CTkLabel(section, text="01", font=mono_font(11), text_color=RED, height=16).pack(side="left")
        ctk.CTkLabel(section, text=f"·  {t('section.history')}", font=mono_font(11), text_color=DIM, height=16).pack(
            side="left", padx=(8, 0))
        self.counter = ctk.CTkLabel(section, text="", font=mono_font(11), text_color=DIM, height=16)
        self.counter.pack(side="right")

        # wyszukiwarka: pole panel-2, czerwona lupa, czerwony obrys przy fokusie
        self.search_box = ctk.CTkFrame(self, fg_color=PANEL_2, border_width=1, border_color=LINE_2, corner_radius=12)
        self.search_box.pack(fill="x", padx=PAD)
        ctk.CTkLabel(self.search_box, text="", image=icon("search", RED), width=18).pack(side="left", padx=(14, 2))
        kbd(self.search_box, FIND, bg=PANEL_2).pack(side="right", padx=(6, 12))
        self.search = ctk.CTkEntry(
            self.search_box, placeholder_text=t("search.placeholder"), height=40, border_width=0, corner_radius=0,
            fg_color=PANEL_2, text_color=TEXT, placeholder_text_color=DIM, font=font(15),
        )
        self.search.pack(side="left", fill="x", expand=True, pady=2)
        entry = getattr(self.search, "_entry", None)  # zaznaczenie i kursor w kolorach strony (nie systemowy niebieski)
        if entry is not None:
            entry.configure(selectbackground=RED_LINE, selectforeground=TEXT, insertbackground=RED)
        self.search.bind("<FocusIn>", lambda _: self.search_box.configure(border_color=RED))
        self.search.bind("<FocusOut>", lambda _: self.search_box.configure(border_color=LINE_2))
        self.search.bind("<KeyRelease>", self._on_search)
        self.search.bind("<Return>", lambda _: self._copy_first(hide=True))
        self.bind("<Escape>", lambda _: self._on_escape())
        self.bind(f"<{MOD}-f>", lambda _: self.search.focus_set())

        self.filter = Pills(self, list(FILTERS), command=lambda _: self.refresh(),
                            labels={key: t(f"filter.{key}") for key in FILTERS})
        self.filter.set("all")
        self.filter.pack(fill="x", padx=PAD, pady=(12, 10))

        # dół: przełącznik i przyciski, pod nimi stopka ze skrótami (pakowane przed listą — nie znikną)
        bottom = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        bottom.pack(side="bottom", fill="x")
        actions = ctk.CTkFrame(bottom, fg_color="transparent")
        actions.pack(fill="x", padx=PAD, pady=(12, 14))
        switches = ctk.CTkFrame(actions, fg_color="transparent")
        switches.pack(side="left")
        self.pause_switch = self._switch(switches, t("switch.pause"), self._toggle_pause)
        if self.watcher.paused:
            self.pause_switch.select()
        self.pause_switch.pack(anchor="w")
        self.login_switch = self._switch(switches, t("switch.login"), self._toggle_login)
        if autostart.is_enabled():
            self.login_switch.select()
        if not autostart.available():  # Windows ze źródeł: nie ma czego wpisać do rejestru
            self.login_switch.configure(state="disabled", text_color=DIM)
        self.login_switch.pack(anchor="w", pady=(8, 0))
        right = ctk.CTkFrame(actions, fg_color="transparent")
        right.pack(side="right", anchor="n")
        buttons = ctk.CTkFrame(right, fg_color="transparent")
        buttons.pack(anchor="e")
        ghost_button(buttons, t("button.clear"), self._clear_history, danger=True, width=92).pack(side="right")
        ghost_button(buttons, t("button.quit"), self.quit_app, width=92).pack(side="right", padx=8)
        # przełącznik języka: zmiana od razu przebudowuje okno i zapisuje się w ustawieniach
        language = ctk.CTkFrame(right, fg_color="transparent")
        language.pack(anchor="e", pady=(8, 0))
        self.language_label = ctk.CTkLabel(language, text=t("language.label"), font=mono_font(11), text_color=DIM,
                                           height=16)
        self.language_label.pack(side="left", padx=(0, 8))
        self.language_switch = ctk.CTkSegmentedButton(
            language, values=list(i18n.LANGUAGES.values()), command=self._on_language, height=24, corner_radius=12,
            font=font(12, bold=True), fg_color=PANEL_2, selected_color=RED, selected_hover_color=RED_HOVER,
            unselected_color=PANEL_2, unselected_hover_color=LINE_2, text_color=TEXT,
        )
        self.language_switch.set(i18n.LANGUAGES[i18n.get_language()])
        self.language_switch.pack(side="left")

        ctk.CTkFrame(bottom, height=1, corner_radius=0, fg_color=LINE).pack(fill="x")
        footer = ctk.CTkFrame(bottom, fg_color=BG_2, corner_radius=0)
        footer.pack(fill="x")
        hints = [(ENTER, t("hint.copy")), ("Esc", t("hint.hide"))]
        for i, (key, text) in enumerate(hints):
            kbd(footer, key).pack(side="left", padx=(PAD if i == 0 else 12, 6), pady=9)
            ctk.CTkLabel(footer, text=text, font=mono_font(11), text_color=DIM, height=16).pack(side="left")
        if self.hotkey_label:
            ctk.CTkLabel(footer, text=t("hint.toggle"), font=mono_font(11), text_color=DIM, height=16).pack(
                side="right", padx=(6, PAD))
            kbd(footer, self.hotkey_label).pack(side="right", pady=9)
        # numer wersji: kliknięcie sprawdza aktualizacje
        self.version_label = ctk.CTkLabel(footer, text=f"v{__version__}", font=mono_font(11), text_color=DIM, height=16,
                                          cursor="hand2")
        self.version_label.pack(side="left", padx=(16, 0))
        self.version_label.bind("<Button-1>", lambda _: self._check_updates(manual=True))
        self.version_label.bind("<Enter>", lambda _: self.version_label.configure(text_color=RED))
        self.version_label.bind("<Leave>", lambda _: self.version_label.configure(text_color=DIM))

        self.list = ctk.CTkScrollableFrame(
            self, corner_radius=14, border_width=1, border_color=LINE, fg_color=PANEL,
            scrollbar_fg_color="transparent", scrollbar_button_color=LINE_2, scrollbar_button_hover_color=DIM,
        )
        self.list.pack(fill="both", expand=True, padx=PAD)
        self.list.bind("<Configure>", self._on_list_resize, add="+")

        self.toast = ctk.CTkLabel(self, text="", fg_color=TEXT, text_color=ON_RED, bg_color=PANEL,
                                  corner_radius=16, height=32, font=font(13, bold=True))
        self._bottom = bottom

    def _on_language(self, name: str) -> None:
        """Przełącznik języka: zapisuje wybór i od razu przebudowuje okno w nowym języku."""
        code = next((code for code, label in i18n.LANGUAGES.items() if label == name), i18n.DEFAULT_LANGUAGE)
        if code == i18n.get_language():
            return
        i18n.set_language(code)
        self.settings.language = code
        try:
            self.settings.save()
        except OSError as error:
            self._rebuild()
            self._show_toast(t("toast.failed", error=error.strerror or error))
            return
        self._rebuild()

    def _rebuild(self) -> None:
        """Tworzy wszystkie elementy okna od nowa (np. po zmianie języka), zachowując wyszukiwanie i filtr."""
        query, current = self.search.get(), self.filter.get()
        for job in (self._fit_job, self._search_job, self._toast_job):
            if job:
                self.after_cancel(job)
        self._fit_job = self._search_job = self._toast_job = None
        for child in self.winfo_children():
            child.destroy()
        self._list_width = 0
        self._build()
        if query:
            self.search.insert(0, query)
        self.filter.set(current)
        if self._update_visible and self._update_release:
            self._show_update(self._update_release)
        self.refresh()

    def _switch(self, master, text: str, command: Callable[[], None]) -> ctk.CTkSwitch:
        return ctk.CTkSwitch(
            master, text=text, command=command, font=font(13), text_color=MUTED,
            fg_color=LINE_2, progress_color=RED, button_color=TEXT, button_hover_color="#ffffff",
            switch_width=38, switch_height=20,
        )

    def _paint_status(self) -> None:
        paused = self.watcher.paused
        self.status_dot.configure(text_color=RED if paused else OK)
        self.status_text.configure(text=t("status.paused") if paused else t("status.running"))

    def _thumbnail(self, item: Item) -> Optional[tuple[Picture, tuple[int, int]]]:
        if item.image_path is None or not item.image_path.exists():
            return None
        if item.hash not in self._thumbs:
            with Image.open(item.image_path) as image:
                size = image.size
                image.thumbnail((THUMB_W * 2, THUMB_H * 2))  # 2× — ostrzej przy skalowaniu ekranu
                shown = (max(1, image.width // 2), max(1, image.height // 2))
                self._thumbs[item.hash] = (Picture(rounded(image, 12), shown), size)
        return self._thumbs[item.hash]

    def _row(self, item: Item, selected: bool) -> None:
        """Wiersz listy. Pierwszy (ten, który skopiuje Enter) jest czerwony — jak na stronie."""
        look = look_of(item)
        row = ctk.CTkFrame(self.list, corner_radius=12, fg_color=RED if selected else PANEL, cursor="hand2")
        row.pack(fill="x", pady=1)
        row.grid_columnconfigure(1, weight=1)

        if selected:
            square_bg, icon_color = RED_2, TEXT
        elif item.pinned:
            square_bg, icon_color = RED_SOFT, RED
        else:
            square_bg, icon_color = ICON_BG, MUTED
        square = ctk.CTkLabel(row, text="", image=icon(look, icon_color), width=36, height=36,
                              corner_radius=9, fg_color=square_bg)
        # przy obrazku ikona równa do góry miniatury, przy tekście — do środka wiersza
        square.grid(row=0, column=0, rowspan=2, padx=(10, 12), pady=10, sticky="n" if look == "image" else "")

        reserved = 10 + 36 + 12 + 2 + 30 + 4 + 30 + 10 + 8  # ikona, przyciski i odstępy
        thumb = self._thumbnail(item) if look == "image" else None
        if look == "image":
            body = ctk.CTkLabel(row, text="" if thumb else t("kind.image"), image=thumb[0] if thumb else None,
                                font=self._fonts["title"], text_color=TEXT, anchor="w")
            body.grid(row=0, column=1, sticky="w", pady=(10, 0))
        else:
            title_font = self._fonts["code"] if look == "code" else self._fonts["title"]
            body = ctk.CTkLabel(row, text="", font=title_font, text_color=TEXT, anchor="w", height=20)
            body.grid(row=0, column=1, sticky="ew", pady=(10, 0))
            if selected:
                reserved += self._fonts["sub"].measure(f"{ENTER} {t('hint.copy')}") + 12
            self._titles.append((body, preview(item.text), title_font, reserved))
        sub = ctk.CTkLabel(row, text=describe(item, look, thumb[1] if thumb else None), font=self._fonts["sub"],
                           text_color=ON_SELECTED if selected else DIM, anchor="w", height=16)
        sub.grid(row=1, column=1, sticky="w", pady=(1, 10))
        self._titles.append((sub, sub.cget("text"), self._fonts["sub"], reserved))
        clickable = [row, square, body, sub]

        if selected:
            hint = ctk.CTkLabel(row, text=f"{ENTER} {t('hint.copy')}", font=self._fonts["sub"], text_color=ON_SELECTED)
            hint.grid(row=0, column=2, rowspan=2, padx=(8, 4))
            clickable.append(hint)

        pinned_here = item.pinned and not selected
        pin = ctk.CTkButton(
            row, text="", width=30, height=30, corner_radius=8, command=lambda: self._toggle_pin(item),
            fg_color=RED_SOFT if pinned_here else RED_2 if item.pinned else "transparent",
            border_width=1 if pinned_here else 0, border_color=RED_LINE,
            hover_color=RED_2 if selected else "#33090f" if item.pinned else LINE_2,
        )
        pin.grid(row=0, column=3, rowspan=2, padx=2)
        trash = ctk.CTkButton(
            row, text="", width=30, height=30, corner_radius=8, command=lambda: self._delete(item),
            fg_color="transparent", hover_color=RED_2 if selected else RED_SOFT,
        )
        trash.grid(row=0, column=4, rowspan=2, padx=(2, 10))

        state = RowLook(row, pin, trash, item, selected)
        trash.bind("<Enter>", lambda _: state.set_trash_hot(True))
        trash.bind("<Leave>", lambda _: state.set_trash_hot(False))
        for widget in clickable + [pin, trash]:
            widget.bind("<Enter>", lambda _: state.set_hover(True))
            widget.bind("<Leave>", lambda _: self.after(15, self._check_hover, state))
        for widget in clickable:
            widget.bind("<Button-1>", lambda _: self._copy(item))

    def _check_hover(self, state: RowLook) -> None:
        """<Leave> przychodzi też przy przejściu na element wewnątrz wiersza — sprawdzamy, gdzie jest mysz."""
        try:
            if not state.row.winfo_exists():
                return
            under = self.winfo_containing(*self.winfo_pointerxy())
        except (KeyError, tkinter.TclError):
            under = None
        path = str(state.row)
        state.set_hover(under is not None and (str(under) == path or str(under).startswith(path + ".")))

    def _empty_state(self) -> None:
        query = self.search.get().strip()
        name = self.filter.get()
        if query:
            short = query if len(query) <= 24 else query[:23] + "…"
            look, title, text = "search", t("empty.search.title"), t("empty.search.text", query=short)
        elif name == "pinned":
            look, title, text = "pin", t("empty.pinned.title"), t("empty.pinned.text")
        elif name == "images":
            look, title, text = "image", t("empty.images.title"), t("empty.images.text")
        else:
            look, title, text = "clipboard", t("empty.all.title"), t("empty.all.text", shortcut=COPY)
        box = ctk.CTkFrame(self.list, fg_color="transparent")
        box.pack(fill="x", pady=(72, 24))
        ctk.CTkLabel(box, text="", image=icon(look, DIM, 48)).pack()
        heading = ctk.CTkFrame(box, fg_color="transparent")
        heading.pack(pady=(14, 4))
        ctk.CTkLabel(heading, text=title, font=self._fonts["empty"], text_color=TEXT).pack(side="left")
        ctk.CTkLabel(heading, text=".", font=self._fonts["empty"], text_color=RED).pack(side="left")
        ctk.CTkLabel(box, text=text, font=self._fonts["text"], text_color=MUTED, wraplength=300).pack()

    def refresh(self) -> None:
        for child in self.list.winfo_children():
            child.destroy()
        self._titles = []
        items = self.history.search(self.search.get().strip(), **FILTERS[self.filter.get()])
        for index, item in enumerate(items):
            self._row(item, selected=index == 0)
        if not items:
            self._empty_state()
        self._fit_titles()
        self.after_idle(self._update_scrollbar)
        self.counter.configure(text=f"{self.history.count()} / {self.history.limit}")
        self.filter.set_counts({name: len(self.history.search(**args)) for name, args in FILTERS.items()})

    def _update_scrollbar(self) -> None:
        """Pasek przewijania widać tylko, gdy lista się nie mieści (pełny pasek na krótkiej liście wygląda jak błąd).

        Nie chowamy go (grid_remove), tylko barwimy na kolor tła — układ wierszy się wtedy nie przesuwa.
        """
        bar, canvas = getattr(self.list, "_scrollbar", None), getattr(self.list, "_parent_canvas", None)
        if bar is None or canvas is None:
            return
        try:
            self.update_idletasks()
            fits = tuple(round(v, 3) for v in canvas.yview()) == (0.0, 1.0)
            bar.configure(button_color=PANEL if fits else LINE_2, button_hover_color=PANEL if fits else DIM)
        except tkinter.TclError:
            pass

    def _available_width(self) -> int:
        """Szerokość wnętrza listy w pikselach bez skalowania ekranu (w tych jednostkach mierzą czcionki)."""
        scaling = ctk.ScalingTracker.get_widget_scaling(self)
        width = self.list.winfo_width() / scaling
        if width <= 1:  # okno jeszcze niewidoczne — szacujemy z domyślnej szerokości
            width = WIDTH - 2 * PAD - 2 * 15 - 16
        return int(width)

    def _fit_titles(self) -> None:
        width = self._available_width()
        for label, text, title_font, reserved in self._titles:
            try:
                label.configure(text=fit(text, title_font, max(60, width - reserved)))
            except tkinter.TclError:  # wiersz już usunięty
                pass

    def _on_list_resize(self, event) -> None:
        if event.width != self._list_width:
            self._list_width = event.width
            if self._fit_job:
                self.after_cancel(self._fit_job)
            self._fit_job = self.after(50, self._fit_titles)
        self.after_idle(self._update_scrollbar)

    def _show_toast(self, text: str) -> None:
        self.toast.configure(text=f"   {text}   ")
        self.toast.place(relx=0.5, rely=1.0, y=-(self._bottom.winfo_height() + 14), anchor="s")
        self.toast.lift()
        if self._toast_job:
            self.after_cancel(self._toast_job)
        self._toast_job = self.after(1400, self.toast.place_forget)

    # ---------- aktualizacje ----------

    def _check_updates(self, manual: bool = False) -> None:
        """Pyta GitHuba w tle; wynik odbiera pętla okna (tkinter nie lubi innych wątków)."""
        if manual:
            self._show_toast(t("update.checking"))
        box: list = []
        updates.check_in_background(REPO, APP_NAME, __version__, lambda found, error: box.append((found, error)))

        def poll() -> None:
            if not box:
                self.after(300, poll)
                return
            found, error = box[0]
            if found and (manual or found.version != self._update_skipped):
                self._show_update(found)
            elif manual:
                self._show_toast(error or t("update.latest", version=__version__))
            if not manual:
                self.after(UPDATE_EVERY_MS, self._check_updates)

        self.after(300, poll)

    def _show_update(self, release: updates.Release) -> None:
        self._update_release = release
        self._update_visible = True
        self.update_text.configure(text=t("update.ready", version=release.version))
        if not self.update_bar.winfo_ismapped():
            self.update_bar.pack(fill="x", padx=PAD, pady=(14, 0), after=self._header)

    def _download_update(self) -> None:
        """Pobiera nową wersję, podmienia aplikację i uruchamia ją ponownie (bez możliwości: przeglądarka)."""
        release = self._update_release
        if not release:
            return
        events: list = []  # wyniki z wątku aktualizacji odbiera pętla okna
        started = selfupdate.update_or_open(release, webbrowser.open, lambda text: events.append(("status", text)),
                                            lambda: events.append(("quit", "")),
                                            on_failed=lambda text: events.append(("failed", text)))
        if not started:
            self._update_visible = False
            self.update_bar.pack_forget()
            return
        self.update_button.configure(state="disabled")

        def poll() -> None:
            while events:
                kind, text = events.pop(0)
                if kind == "quit":
                    self.quit_app()
                    return
                self.update_text.configure(text=text)
                if kind == "failed":
                    self.update_button.configure(state="normal")
                    return
            self.after(200, poll)

        poll()

    def _skip_update(self) -> None:
        if self._update_release:
            self._update_skipped = self._update_release.version
        self._update_visible = False
        self.update_bar.pack_forget()

    # ---------- akcje ----------

    def _drain_queue(self) -> None:
        """Odbiera nowe wpisy od wątku nasłuchującego."""
        changed = False
        while True:
            try:
                clip = self.watcher.clips.get_nowait()
            except queue.Empty:
                break
            self.history.add(clip)
            changed = True
        if changed:
            self.refresh()
        if self.show_requested.is_set():
            self.show_requested.clear()
            self.toggle()
        self.after(100, self._drain_queue)

    def _copy(self, item: Item) -> None:
        try:
            self.watcher.copy(item.to_clip())
        except FileNotFoundError:
            self._show_toast(t("toast.image_missing"))
            self.history.delete(item.id)
            self.refresh()
            return
        self.history.touch(item.id)
        self.refresh()
        self._show_toast(t("toast.copied", shortcut=PASTE))

    def _copy_first(self, hide: bool = False) -> None:
        """Enter w wyszukiwarce: kopiuje pierwszy wynik i chowa okno — od razu możesz wkleić."""
        items = self.history.search(self.search.get().strip(), **FILTERS[self.filter.get()])
        if items:
            self._copy(items[0])
            if hide:
                self.hide()

    def _toggle_pin(self, item: Item) -> None:
        self.history.set_pinned(item.id, not item.pinned)
        self.refresh()

    def _delete(self, item: Item) -> None:
        self.history.delete(item.id)
        self._thumbs.pop(item.hash, None)
        self.refresh()

    def _clear_history(self) -> None:
        self.history.clear()
        self._thumbs.clear()
        self.refresh()
        self._show_toast(t("toast.cleared"))

    def _toggle_pause(self) -> None:
        paused = bool(self.pause_switch.get())
        self.watcher.pause(paused)
        self._paint_status()
        self._show_toast(t("toast.paused") if paused else t("toast.resumed"))

    def _toggle_login(self) -> None:
        enabled = bool(self.login_switch.get())
        try:
            autostart.set_enabled(enabled)
        except OSError as error:
            self.login_switch.select() if autostart.is_enabled() else self.login_switch.deselect()
            self._show_toast(t("toast.failed", error=error.strerror or error))
            return
        self._show_toast(t("toast.login_on") if enabled else t("toast.login_off"))

    def _on_search(self, event) -> None:
        if event.keysym in ("Return", "Escape"):
            return
        if self._search_job:
            self.after_cancel(self._search_job)
        self._search_job = self.after(150, self.refresh)

    def _clear_search(self) -> None:
        self.search.delete(0, "end")
        self.refresh()

    def _on_escape(self) -> None:
        if self.search.get():
            self._clear_search()
        else:
            self.hide()

    # ---------- okno ----------

    def is_visible(self) -> bool:
        return self.state() not in ("withdrawn", "iconic")

    def toggle(self) -> None:
        if self.is_visible() and self.focus_get() is not None:
            self.hide()
        else:
            self.show()

    def show(self) -> None:
        self.deiconify()
        self.lift()
        # Chwilowe „zawsze na wierzchu” przebija okna innych programów.
        self.attributes("-topmost", True)
        self.after(150, lambda: self.attributes("-topmost", False))
        if IS_MAC:
            from AppKit import NSApplication

            NSApplication.sharedApplication().activateIgnoringOtherApps_(True)
        self.focus_force()
        self.search.focus_set()
        self.search.select_range(0, "end")

    def show_settings(self) -> None:
        """SmileyyHub --settings: ustawienia (start z systemem, język) są na dole okna, więc je podświetlamy."""
        self.show()
        self._blink_settings(6)

    def _blink_settings(self, left: int) -> None:
        on = left % 2 == 0 and left > 0
        if self.language_label.winfo_exists():
            self.language_label.configure(text_color=RED if on else DIM)
        if self.login_switch.winfo_exists() and autostart.available():
            self.login_switch.configure(text_color=RED if on else MUTED)
        if left > 0:
            self.after(260, lambda: self._blink_settings(left - 1))

    def hide(self) -> None:
        self.withdraw()
        if not self._hint_shown and self.hotkey_label:
            self._hint_shown = True
            print(t("cli.background", shortcut=self.hotkey_label))

    def quit_app(self) -> None:
        self.watcher.stop()
        self.history.close()
        self.destroy()


def run(argv: Optional[list[str]] = None) -> None:
    legacy.migrate()  # historia, ustawienia i autostart ze starej nazwy (Schowek) przechodzą na Clipzy
    hub = parse_hub_args(sys.argv[1:] if argv is None else argv)  # SmileyyHub: --settings, --language
    argv = hub.rest
    hidden = autostart.HIDDEN in argv  # start przy logowaniu: tylko nasłuch, okno schowane
    autostart.refresh()
    settings = Settings.load()
    if hub.language and hub.language != settings.language:
        settings.language = hub.language
        try:
            settings.save()
        except OSError as error:
            print(error)
    i18n.set_language(settings.language)
    history = History()
    watcher = ClipboardWatcher(Clipboard())
    watcher.start()

    app: Optional[App] = None
    hotkey = GlobalHotkey(lambda: app.show_requested.set() if app else None)
    try:
        hotkey.start()
        label = hotkey.label
    except HotkeyError as error:
        print(t("cli.no_hotkey", error=error))
        label = ""

    app = App(history, watcher, hotkey_label=label, settings=settings)
    if hidden and not hub.settings:
        app.withdraw()
        print(t("cli.background", shortcut=label or t("cli.dock_hint")))
    if hub.settings:
        app.after(400, app.show_settings)
    try:
        app.mainloop()
    finally:
        hotkey.stop()
