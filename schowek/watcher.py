"""Nasłuchiwanie schowka w tle.

macOS nie wysyła zdarzenia „coś skopiowano”, więc wątek co chwilę porównuje
changeCount schowka. To bardzo tanie — treść czytamy tylko, gdy licznik się zmieni.
Nowe wpisy trafiają do kolejki, którą odbiera okno (tkinter nie lubi innych wątków).
"""

from __future__ import annotations

import logging
import queue
import threading
from typing import Optional

from .clipboard.base import Clip, ClipboardBackend

log = logging.getLogger("schowek")


class ClipboardWatcher(threading.Thread):
    def __init__(self, clipboard: ClipboardBackend, interval: float = 0.5) -> None:
        super().__init__(name="clipboard-watcher", daemon=True)
        self.clipboard = clipboard
        self.interval = interval
        self.clips: "queue.Queue[Clip]" = queue.Queue()
        self._stop_event = threading.Event()
        self._paused = threading.Event()
        self._last_count = clipboard.change_count()
        self._ignore_count: Optional[int] = None
        self._lock = threading.Lock()

    def run(self) -> None:
        while not self._stop_event.wait(self.interval):
            try:
                with self._lock:
                    self._poll()
            except Exception:  # jeden dziwny wpis nie może zatrzymać nasłuchu
                log.exception("Nie udało się odczytać schowka")

    def _poll(self) -> None:
        count = self.clipboard.change_count()
        if count == self._last_count:
            return
        self._last_count = count
        if self._paused.is_set() or count == self._ignore_count:
            return
        clip = self.clipboard.read()
        if clip is not None:
            self.clips.put(clip)

    def copy(self, clip: Clip) -> None:
        """Wkleja wpis z historii do schowka, nie dodając go drugi raz jako „nowy”."""
        with self._lock:
            self.clipboard.write(clip)
            self._ignore_count = self.clipboard.change_count()
            self._last_count = self._ignore_count

    def pause(self, paused: bool) -> None:
        """Wstrzymuje zapisywanie (np. gdy wpisujesz coś prywatnego)."""
        if paused:
            self._paused.set()
        else:
            self._paused.clear()

    @property
    def paused(self) -> bool:
        return self._paused.is_set()

    def stop(self) -> None:
        self._stop_event.set()
