"""Testy na prawdziwym schowku Windows — uruchamiane w CI albo gdy ustawisz SCHOWEK_REAL_CLIPBOARD=1
(nadpiszą to, co masz skopiowane)."""

import io
import os
import sys
import unittest

from PIL import Image

from tests.helpers import png_bytes

RUN = sys.platform == "win32" and (os.environ.get("CI") or os.environ.get("SCHOWEK_REAL_CLIPBOARD"))

if sys.platform == "win32":
    import win32clipboard as wcb
    import win32con

    from schowek.clipboard import Clip, Clipboard


@unittest.skipUnless(RUN, "tylko Windows (CI lub SCHOWEK_REAL_CLIPBOARD=1)")
class WindowsClipboardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.clipboard = Clipboard()

    def put(self, items: dict) -> None:
        """items: {format: dane} — format to liczba albo nazwa formatu do rejestracji."""
        wcb.OpenClipboard()
        try:
            wcb.EmptyClipboard()
            for fmt, data in items.items():
                if isinstance(fmt, str):
                    fmt = wcb.RegisterClipboardFormat(fmt)
                if isinstance(data, str):
                    wcb.SetClipboardText(data, fmt)
                else:
                    wcb.SetClipboardData(fmt, data)
        finally:
            wcb.CloseClipboard()

    def test_text_roundtrip(self) -> None:
        before = self.clipboard.change_count()
        self.clipboard.write(Clip("text", text="zażółć gęślą jaźń"))
        self.assertGreater(self.clipboard.change_count(), before)
        self.assertEqual(self.clipboard.read(), Clip("text", text="zażółć gęślą jaźń"))

    def test_image_roundtrip(self) -> None:
        self.clipboard.write(Clip("image", png=png_bytes()))
        clip = self.clipboard.read()
        self.assertEqual(clip.kind, "image")
        with Image.open(io.BytesIO(clip.png)) as image:
            self.assertEqual(image.size, (4, 3))

    def test_dib_only_is_converted(self) -> None:
        out = io.BytesIO()
        Image.new("RGB", (5, 2), "blue").save(out, format="BMP")
        self.put({win32con.CF_DIB: out.getvalue()[14:]})
        clip = self.clipboard.read()
        self.assertEqual(clip.kind, "image")
        with Image.open(io.BytesIO(clip.png)) as image:
            self.assertEqual(image.size, (5, 2))
            self.assertEqual(image.convert("RGB").getpixel((0, 0)), (0, 0, 255))

    def test_office_text_with_preview_is_text(self) -> None:
        dib = io.BytesIO()
        Image.new("RGB", (2, 2)).save(dib, format="BMP")
        self.put({
            win32con.CF_UNICODETEXT: "komórka",
            "HTML Format": b"<td>kom</td>",
            win32con.CF_DIB: dib.getvalue()[14:],
        })
        self.assertEqual(self.clipboard.read(), Clip("text", text="komórka"))

    def test_password_is_ignored(self) -> None:
        self.put({win32con.CF_UNICODETEXT: "tajne-haslo", "ExcludeClipboardContentFromMonitorProcessing": b"\0"})
        self.assertIsNone(self.clipboard.read())

    def test_history_flag_zero_is_ignored(self) -> None:
        self.put({win32con.CF_UNICODETEXT: "tajne", "CanIncludeInClipboardHistory": b"\0\0\0\0"})
        self.assertIsNone(self.clipboard.read())


if __name__ == "__main__":
    unittest.main()
