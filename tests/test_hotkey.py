import sys
import threading
import unittest

from schowek.hotkey import GlobalHotkey


@unittest.skipUnless(sys.platform == "win32", "tylko Windows")
class WindowsHotkeyTest(unittest.TestCase):
    def test_register_receive_and_stop(self) -> None:
        from schowek.hotkey._windows import HOTKEY_ID, WM_HOTKEY, user32

        pressed = threading.Event()
        hotkey = GlobalHotkey(pressed.set)
        hotkey.start()
        try:
            # Udajemy wciśnięcie: wrzucamy WM_HOTKEY do kolejki wątku skrótu.
            user32.PostThreadMessageW(hotkey._thread_id, WM_HOTKEY, HOTKEY_ID, 0)
            self.assertTrue(pressed.wait(2))
        finally:
            hotkey.stop()
        self.assertFalse(hotkey._thread.is_alive())

        # Po stop() skrót jest zwolniony i da się go zarejestrować ponownie.
        again = GlobalHotkey(lambda: None)
        again.start()
        again.stop()


@unittest.skipUnless(sys.platform == "darwin", "tylko macOS")
class MacHotkeyTest(unittest.TestCase):
    def test_register_and_release(self) -> None:
        hotkey = GlobalHotkey(lambda: None)
        hotkey.start()
        hotkey.stop()
        hotkey.start()  # zwolniony skrót można zarejestrować znowu
        hotkey.stop()


if __name__ == "__main__":
    unittest.main()
