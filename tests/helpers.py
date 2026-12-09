import io

from PIL import Image

from schowek.clipboard.base import Clip


def png_bytes(color: str = "red", size=(4, 3)) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", size, color).save(out, format="PNG")
    return out.getvalue()


class FakeClipboard:
    """Schowek w pamięci — do testów niezależnych od systemu."""

    def __init__(self) -> None:
        self.count = 0
        self.clip = None

    def change_count(self) -> int:
        return self.count

    def read(self):
        return self.clip

    def write(self, clip: Clip) -> None:
        self.clip = clip
        self.count += 1
