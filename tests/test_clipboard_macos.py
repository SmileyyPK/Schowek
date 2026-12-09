import io
import sys
import unittest

from PIL import Image

from tests.helpers import png_bytes

if sys.platform == "darwin":
    from AppKit import NSPasteboard
    from Foundation import NSData

    from schowek.clipboard import Clip, Clipboard


@unittest.skipUnless(sys.platform == "darwin", "tylko macOS")
class MacClipboardTest(unittest.TestCase):
    def setUp(self) -> None:
        self.board = NSPasteboard.pasteboardWithUniqueName()
        self.clipboard = Clipboard(self.board)

    def tearDown(self) -> None:
        self.board.releaseGlobally()

    def put(self, **types) -> None:
        """put(**{'public.tiff': b'...', 'public.utf8-plain-text': 'tekst'})"""
        self.board.clearContents()
        self.board.declareTypes_owner_(list(types), None)
        for kind, value in types.items():
            if isinstance(value, str):
                self.board.setString_forType_(value, kind)
            else:
                self.board.setData_forType_(NSData.dataWithBytes_length_(value, len(value)), kind)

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
        self.put(**{"public.tiff": out.getvalue()})
        clip = self.clipboard.read()
        self.assertEqual(clip.kind, "image")
        self.assertTrue(clip.png.startswith(b"\x89PNG"))

    def test_office_text_with_preview_is_text(self) -> None:
        # Word/Excel: tekst + RTF + obrazek podglądu -> zapisujemy tekst
        self.put(**{"public.utf8-plain-text": "komórka", "public.rtf": b"{\\rtf1 x}", "public.png": png_bytes()})
        self.assertEqual(self.clipboard.read(), Clip("text", text="komórka"))

    def test_image_with_plain_caption_is_image(self) -> None:
        # Np. obrazek z przeglądarki z dołączonym adresem jako zwykłym tekstem
        self.put(**{"public.png": png_bytes(), "public.utf8-plain-text": "https://example.com/kot.png"})
        self.assertEqual(self.clipboard.read().kind, "image")

    def test_password_is_ignored(self) -> None:
        self.put(**{"public.utf8-plain-text": "tajne-haslo", "org.nspasteboard.ConcealedType": ""})
        self.assertIsNone(self.clipboard.read())

    def test_empty_text_is_ignored(self) -> None:
        self.clipboard.write(Clip("text", text="   "))
        self.assertIsNone(self.clipboard.read())


if __name__ == "__main__":
    unittest.main()
