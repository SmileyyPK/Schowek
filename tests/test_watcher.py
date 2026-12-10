import queue
import unittest

from schowek.clipboard.base import Clip
from schowek.watcher import ClipboardWatcher
from tests.helpers import FakeClipboard, png_bytes


class WatcherTest(unittest.TestCase):
    def setUp(self) -> None:
        self.clipboard = FakeClipboard()
        self.watcher = ClipboardWatcher(self.clipboard, interval=0.02)
        self.watcher.start()

    def tearDown(self) -> None:
        self.watcher.stop()
        self.watcher.join(1)

    def next_clip(self, timeout: float = 1.0) -> Clip:
        return self.watcher.clips.get(timeout=timeout)

    def test_detects_text_and_image(self) -> None:
        self.clipboard.write(Clip("text", text="hej"))
        self.assertEqual(self.next_clip(), Clip("text", text="hej"))
        self.clipboard.write(Clip("image", png=png_bytes()))
        self.assertEqual(self.next_clip().kind, "image")

    def test_copy_from_history_is_not_recorded_again(self) -> None:
        self.watcher.copy(Clip("text", text="z historii"))
        with self.assertRaises(queue.Empty):
            self.next_clip(timeout=0.2)

    def test_pause(self) -> None:
        self.watcher.pause(True)
        self.clipboard.write(Clip("text", text="prywatne"))
        with self.assertRaises(queue.Empty):
            self.next_clip(timeout=0.2)
        self.watcher.pause(False)
        self.clipboard.write(Clip("text", text="jawne"))
        self.assertEqual(self.next_clip().text, "jawne")

    def test_survives_read_errors(self) -> None:
        def broken():
            raise OSError("schowek zajęty")

        self.clipboard.read = broken
        # zapis dopiero w środku assertLogs — na wolnym runnerze wątek zdążyłby zalogować błąd wcześniej
        with self.assertLogs("schowek", level="ERROR"):
            self.clipboard.write(Clip("text", text="x"))
            import time
            time.sleep(0.3)
        self.assertTrue(self.watcher.is_alive())


if __name__ == "__main__":
    unittest.main()
