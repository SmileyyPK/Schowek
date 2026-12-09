import tempfile
import unittest
from pathlib import Path

from schowek.clipboard import Clip
from schowek.history import History
from tests.test_clipboard import png_bytes


class HistoryTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.history = History(Path(self._tmp.name), limit=3)

    def tearDown(self) -> None:
        self.history.close()
        self._tmp.cleanup()

    def texts(self, **kwargs) -> list:
        return [i.text for i in self.history.search(**kwargs)]

    def test_newest_first_and_no_duplicates(self) -> None:
        for text in ["a", "b", "a"]:
            self.history.add(Clip("text", text=text))
        self.assertEqual(self.texts(), ["a", "b"])

    def test_limit_keeps_pinned(self) -> None:
        first = self.history.add(Clip("text", text="ulubione"))
        self.history.set_pinned(first.id, True)
        for text in ["1", "2", "3", "4"]:
            self.history.add(Clip("text", text=text))
        self.assertEqual(self.texts(), ["ulubione", "4", "3", "2"])

    def test_search_is_case_insensitive_with_polish_letters(self) -> None:
        self.history.add(Clip("text", text="Żółw na łące"))
        self.history.add(Clip("text", text="kot"))
        self.assertEqual(self.texts(query="żółw"), ["Żółw na łące"])
        self.assertEqual(self.texts(query="100%"), [])

    def test_pinned_only(self) -> None:
        item = self.history.add(Clip("text", text="x"))
        self.history.add(Clip("text", text="y"))
        self.history.set_pinned(item.id, True)
        self.assertEqual(self.texts(pinned_only=True), ["x"])

    def test_filter_by_kind(self) -> None:
        self.history.add(Clip("text", text="t"))
        self.history.add(Clip("image", png=png_bytes()))
        self.assertEqual([i.kind for i in self.history.search(kind="image")], ["image"])
        self.assertEqual(self.history.count(), 2)

    def test_image_saved_and_removed(self) -> None:
        item = self.history.add(Clip("image", png=png_bytes()))
        self.assertTrue(item.image_path.exists())
        self.assertEqual(item.to_clip().png, png_bytes())
        self.history.delete(item.id)
        self.assertFalse(item.image_path.exists())

    def test_trim_removes_old_image_files(self) -> None:
        image = self.history.add(Clip("image", png=png_bytes("green")))
        for text in ["1", "2", "3"]:
            self.history.add(Clip("text", text=text))
        self.assertFalse(image.image_path.exists())

    def test_clear_keeps_pinned(self) -> None:
        item = self.history.add(Clip("text", text="zostaje"))
        self.history.set_pinned(item.id, True)
        self.history.add(Clip("text", text="znika"))
        self.history.clear()
        self.assertEqual(self.texts(), ["zostaje"])


if __name__ == "__main__":
    unittest.main()
