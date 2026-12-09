"""Okno menedżera schowka (customtkinter)."""

from __future__ import annotations

import queue
import sys
import threading
import time
from typing import Optional

import customtkinter as ctk
from PIL import Image

from .clipboard import Clipboard
from .history import History, Item
from .hotkey import GlobalHotkey, HotkeyError
from .watcher import ClipboardWatcher

FILTERS = {"Wszystko": {}, "Tekst": {"kind": "text"}, "Obrazki": {"kind": "image"}, "📌 Przypięte": {"pinned_only": True}}
THUMB = 56
PIN_ON = "#F5A623"
IS_MAC = sys.platform == "darwin"
MOD = "Command" if IS_MAC else "Control"  # nazwa modyfikatora w tkinterze
PASTE = "⌘V" if IS_MAC else "Ctrl+V"
FIND = "⌘F" if IS_MAC else "Ctrl+F"


def time_ago(timestamp: float) -> str:
    seconds = int(time.time() - timestamp)
    if seconds < 60:
        return "przed chwilą"
    if seconds < 3600:
        return f"{seconds // 60} min temu"
    if seconds < 86400:
        return f"{seconds // 3600} godz. temu"
    return time.strftime("%d.%m %H:%M", time.localtime(timestamp))


def preview(text: str, limit: int = 90) -> str:
    one_line = " ⏎ ".join(line.strip() for line in text.strip().splitlines() if line.strip())
    return one_line if len(one_line) <= limit else one_line[: limit - 1] + "…"


class App(ctk.CTk):
    def __init__(self, history: History, watcher: ClipboardWatcher, hotkey_label: str = "") -> None:
        super().__init__()
        ctk.set_appearance_mode("system")
        ctk.set_default_color_theme("blue")
        self.title("Schowek")
        self.geometry("520x680")
        self.minsize(420, 480)

        self.history = history
        self.watcher = watcher
        self._thumbs: dict[str, ctk.CTkImage] = {}
        self._search_job: Optional[str] = None
        self._toast_job: Optional[str] = None
        self.hotkey_label = hotkey_label
        # Skrót może przyjść z innego wątku (Windows) — okno sprawdza tę flagę w swojej pętli.
        self.show_requested = threading.Event()
        self._hint_shown = False

        self._build()
        self.refresh()
        self.after(100, self._drain_queue)
        # Zamknięcie okna tylko je chowa — nasłuch i skrót działają dalej.
        self.protocol("WM_DELETE_WINDOW", self.hide)
        self.bind(f"<{MOD}-q>", lambda _: self.quit_app())
        if IS_MAC:
            self.createcommand("tk::mac::Quit", self.quit_app)  # ⌘Q i „Zakończ” z menu
            self.createcommand("tk::mac::ReopenApplication", self.show)  # klik w ikonę w Docku

    # ---------- wygląd ----------

    def _build(self) -> None:
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=(16, 6))
        ctk.CTkLabel(header, text="📋 Schowek", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")
        self.counter = ctk.CTkLabel(header, text="", text_color=("gray35", "gray65"))
        self.counter.pack(side="right")
        if self.hotkey_label:
            ctk.CTkLabel(
                self, text=f"Pokaż / ukryj z dowolnego miejsca: {self.hotkey_label}",
                text_color=("gray35", "gray65"), anchor="w",
            ).pack(fill="x", padx=18)

        self.search = ctk.CTkEntry(self, placeholder_text=f"🔍 Szukaj w historii…  ({FIND})", height=36)
        self.search.pack(fill="x", padx=16, pady=4)
        self.search.bind("<KeyRelease>", self._on_search)
        self.search.bind("<Return>", lambda _: self._copy_first(hide=True))
        self.bind("<Escape>", lambda _: self._on_escape())
        self.bind(f"<{MOD}-f>", lambda _: self.search.focus_set())

        self.filter = ctk.CTkSegmentedButton(self, values=list(FILTERS), command=lambda _: self.refresh())
        self.filter.set("Wszystko")
        self.filter.pack(fill="x", padx=16, pady=6)

        self.list = ctk.CTkScrollableFrame(self, corner_radius=12)
        self.list.pack(fill="both", expand=True, padx=16, pady=4)

        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=16, pady=(6, 14))
        self.pause_switch = ctk.CTkSwitch(footer, text="⏸ Wstrzymaj zapisywanie", command=self._toggle_pause)
        self.pause_switch.pack(side="left")
        ctk.CTkButton(
            footer, text="🧹 Wyczyść", width=90, fg_color="transparent", border_width=1,
            text_color=("gray20", "gray85"), command=self._clear_history,
        ).pack(side="right")
        ctk.CTkButton(
            footer, text="Zakończ", width=80, fg_color="transparent", border_width=1,
            text_color=("gray20", "gray85"), command=self.quit_app,
        ).pack(side="right", padx=6)

        self.toast = ctk.CTkLabel(self, text="", fg_color=("gray20", "gray80"), text_color=("white", "black"),
                                  corner_radius=8, height=30)

    def _thumbnail(self, item: Item) -> Optional[ctk.CTkImage]:
        if item.image_path is None or not item.image_path.exists():
            return None
        if item.hash not in self._thumbs:
            with Image.open(item.image_path) as image:
                image.thumbnail((THUMB * 2, THUMB))
                self._thumbs[item.hash] = ctk.CTkImage(image.copy(), size=image.size)
        return self._thumbs[item.hash]

    def _row(self, item: Item) -> None:
        row = ctk.CTkFrame(self.list, corner_radius=10, cursor="hand2")
        row.pack(fill="x", pady=3, padx=2)

        if item.kind == "image":
            thumb = self._thumbnail(item)
            body = ctk.CTkLabel(row, text="" if thumb else "🖼️ obrazek", image=thumb, anchor="w")
        else:
            body = ctk.CTkLabel(row, text=preview(item.text), anchor="w", justify="left", wraplength=320)
        body.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=8)

        ctk.CTkButton(
            row, text="🗑", width=30, height=28, fg_color="transparent", hover_color=("gray75", "gray30"),
            text_color=("gray30", "gray70"), command=lambda: self._delete(item),
        ).pack(side="right", padx=(0, 8))
        ctk.CTkButton(
            row, text="📌", width=30, height=28,
            fg_color=PIN_ON if item.pinned else "transparent", hover_color=("gray75", "gray30"),
            command=lambda: self._toggle_pin(item),
        ).pack(side="right", padx=2)
        ctk.CTkLabel(row, text=time_ago(item.last_used), text_color=("gray45", "gray55"),
                     font=ctk.CTkFont(size=11)).pack(side="right", padx=6)

        for widget in (row, body):
            widget.bind("<Button-1>", lambda _: self._copy(item))

    def refresh(self) -> None:
        for child in self.list.winfo_children():
            child.destroy()
        items = self.history.search(self.search.get().strip(), **FILTERS[self.filter.get()])
        for item in items:
            self._row(item)
        if not items:
            text = "Nic nie znaleziono." if self.search.get().strip() else "Skopiuj coś (⌘C), a pojawi się tutaj."
            ctk.CTkLabel(self.list, text=text, text_color=("gray40", "gray60")).pack(pady=30)
        self.counter.configure(text=f"{self.history.count()}/{self.history.limit}")

    def _show_toast(self, text: str) -> None:
        self.toast.configure(text=f"  {text}  ")
        self.toast.place(relx=0.5, rely=0.93, anchor="center")
        if self._toast_job:
            self.after_cancel(self._toast_job)
        self._toast_job = self.after(1400, self.toast.place_forget)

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
            self._show_toast("Plik obrazka zniknął")
            self.history.delete(item.id)
            self.refresh()
            return
        self.history.touch(item.id)
        self.refresh()
        self._show_toast(f"✅ Skopiowano — wklej {PASTE}")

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
        self._show_toast("Wyczyszczono (przypięte zostały)")

    def _toggle_pause(self) -> None:
        paused = bool(self.pause_switch.get())
        self.watcher.pause(paused)
        self._show_toast("⏸ Zapisywanie wstrzymane" if paused else "▶️ Zapisuję dalej")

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

    def hide(self) -> None:
        self.withdraw()
        if not self._hint_shown and self.hotkey_label:
            self._hint_shown = True
            print(f"Schowek działa w tle. Pokaż okno: {self.hotkey_label}")

    def quit_app(self) -> None:
        self.watcher.stop()
        self.history.close()
        self.destroy()


def run() -> None:
    history = History()
    watcher = ClipboardWatcher(Clipboard())
    watcher.start()

    app: Optional[App] = None
    hotkey = GlobalHotkey(lambda: app.show_requested.set() if app else None)
    try:
        hotkey.start()
        label = hotkey.label
    except HotkeyError as error:
        print(f"⚠️  {error} Okno działa bez skrótu.")
        label = ""

    app = App(history, watcher, hotkey_label=label)
    try:
        app.mainloop()
    finally:
        hotkey.stop()
