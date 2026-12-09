"""Skrót globalny na macOS przez Carbon (RegisterEventHotKey) wywoływany z ctypes.

Dlaczego Carbon, a nie „podsłuch” klawiatury? RegisterEventHotKey rezerwuje jedną
kombinację klawiszy i NIE wymaga zgody na „Dostępność” ani „Monitorowanie wprowadzania”.
Zdarzenia przychodzą przez pętlę zdarzeń aplikacji, którą prowadzi tkinter.
"""

from __future__ import annotations

import ctypes
import ctypes.util
from typing import Callable

from .base import HotkeyError

carbon = ctypes.cdll.LoadLibrary(ctypes.util.find_library("Carbon"))

# Kody z <HIToolbox/Events.h> i <CarbonEvents.h>
KEY_V = 0x09
CMD, SHIFT, OPTION, CONTROL = 0x0100, 0x0200, 0x0800, 0x1000
EVENT_HOTKEY_PRESSED = 5


def _fourcc(code: str) -> int:
    return int.from_bytes(code.encode("ascii"), "big")


class EventHotKeyID(ctypes.Structure):
    _fields_ = [("signature", ctypes.c_uint32), ("id", ctypes.c_uint32)]


class EventTypeSpec(ctypes.Structure):
    _fields_ = [("eventClass", ctypes.c_uint32), ("eventKind", ctypes.c_uint32)]


EventHandler = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p)

carbon.GetEventDispatcherTarget.restype = ctypes.c_void_p
carbon.InstallEventHandler.argtypes = [
    ctypes.c_void_p, EventHandler, ctypes.c_uint32, ctypes.POINTER(EventTypeSpec),
    ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p),
]
carbon.InstallEventHandler.restype = ctypes.c_int32
carbon.RegisterEventHotKey.argtypes = [
    ctypes.c_uint32, ctypes.c_uint32, EventHotKeyID, ctypes.c_void_p,
    ctypes.c_uint32, ctypes.POINTER(ctypes.c_void_p),
]
carbon.RegisterEventHotKey.restype = ctypes.c_int32
carbon.UnregisterEventHotKey.argtypes = [ctypes.c_void_p]
carbon.RemoveEventHandler.argtypes = [ctypes.c_void_p]


class GlobalHotkey:
    label = "⌃⌘V"

    def __init__(self, callback: Callable[[], None]) -> None:
        self.callback = callback
        self._handler_ref = ctypes.c_void_p()
        self._hotkey_ref = ctypes.c_void_p()
        # Trzymamy referencję — inaczej Python usunąłby funkcję, a Carbon wołałby pustkę.
        self._c_handler = EventHandler(self._on_event)

    def _on_event(self, _next_handler, _event, _user_data) -> int:
        self.callback()
        return 0

    def start(self) -> None:
        target = carbon.GetEventDispatcherTarget()
        spec = EventTypeSpec(_fourcc("keyb"), EVENT_HOTKEY_PRESSED)
        status = carbon.InstallEventHandler(
            target, self._c_handler, 1, ctypes.byref(spec), None, ctypes.byref(self._handler_ref)
        )
        if status != 0:
            raise HotkeyError(f"Nie udało się zainstalować obsługi skrótu (kod {status}).")
        status = carbon.RegisterEventHotKey(
            KEY_V, CMD | CONTROL, EventHotKeyID(_fourcc("schw"), 1), target, 0, ctypes.byref(self._hotkey_ref)
        )
        if status != 0:
            self.stop()
            raise HotkeyError(f"Skrót {self.label} jest zajęty przez inną aplikację (kod {status}).")

    def stop(self) -> None:
        if self._hotkey_ref:
            carbon.UnregisterEventHotKey(self._hotkey_ref)
            self._hotkey_ref = ctypes.c_void_p()
        if self._handler_ref:
            carbon.RemoveEventHandler(self._handler_ref)
            self._handler_ref = ctypes.c_void_p()
