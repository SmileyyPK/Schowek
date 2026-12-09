import io
import unittest

from AppKit import NSPasteboard
from PIL import Image

from schowek.clipboard import Clip, Clipboard


def png_bytes(color: str = "red") -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (4, 3), color).save(out, format="PNG")
    return out.getvalue()


class ClipboardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.board = NSPasteboard.pasteboardWithUniqueName()
        self.clipboard = Clipboard(self.board)

    def tearDown(self) -> None:
        self.board.releaseGlobally()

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

    def test_tiff_only_is_converted(self) -> None:
        out = io.BytesIO()
        Image.new("RGB", (2, 2), "blue").save(out, format="TIFF")
        from AppKit import NSPasteboardTypeTIFF
        from Foundation import NSData
        self.board.clearContents()
        data = out.getvalue()
        self.board.setData_forType_(NSData.dataWithBytes_length_(data, len(data)), NSPasteboardTypeTIFF)
        clip = self.clipboard.read()
        self.assertEqual(clip.kind, "image")
        self.assertTrue(clip.png.startswith(b"\x89PNG"))

    def test_password_is_ignored(self) -> None:
        self.board.clearContents()
        self.board.declareTypes_owner_(["public.utf8-plain-text", "org.nspasteboard.ConcealedType"], None)
        self.board.setString_forType_("tajne-haslo", "public.utf8-plain-text")
        self.assertIsNone(self.clipboard.read())

    def test_empty_text_is_ignored(self) -> None:
        self.clipboard.write(Clip("text", text="   "))
        self.assertIsNone(self.clipboard.read())


if __name__ == "__main__":
    unittest.main()
