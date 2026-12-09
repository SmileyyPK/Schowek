"""Historia schowka w SQLite. Obrazki leżą obok jako pliki PNG."""

from __future__ import annotations

import hashlib
import sqlite3
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from .clipboard.base import Clip

DEFAULT_DIR = Path.home() / ".schowek"
DEFAULT_LIMIT = 100

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    id        INTEGER PRIMARY KEY,
    kind      TEXT    NOT NULL,             -- 'text' albo 'image'
    text      TEXT    NOT NULL DEFAULT '',
    hash      TEXT    NOT NULL UNIQUE,      -- żeby ta sama rzecz nie była dwa razy
    pinned    INTEGER NOT NULL DEFAULT 0,
    created   REAL    NOT NULL,
    last_used REAL    NOT NULL
);
"""


@dataclass(frozen=True)
class Item:
    id: int
    kind: str
    text: str
    hash: str
    pinned: bool
    created: float
    last_used: float
    image_path: Optional[Path] = None

    def to_clip(self) -> Clip:
        if self.kind == "image" and self.image_path is not None:
            return Clip("image", png=self.image_path.read_bytes())
        return Clip("text", text=self.text)


def clip_hash(clip: Clip) -> str:
    data = clip.text.encode("utf-8") if clip.kind == "text" else clip.png
    return hashlib.sha256(clip.kind.encode() + b":" + data).hexdigest()


class History:
    def __init__(self, folder: Path = DEFAULT_DIR, limit: int = DEFAULT_LIMIT) -> None:
        self.limit = limit
        self.images = folder / "images"
        self.images.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(folder / "history.db")
        self.db.row_factory = sqlite3.Row
        # Wbudowane LOWER w SQLite zna tylko ASCII — "Ż" nie zamieni się w "ż".
        self.db.create_function("py_lower", 1, lambda value: (value or "").lower(), deterministic=True)
        self.db.executescript(SCHEMA)

    def close(self) -> None:
        self.db.close()

    def _image_path(self, digest: str) -> Path:
        return self.images / f"{digest}.png"

    def _item(self, row: sqlite3.Row) -> Item:
        path = self._image_path(row["hash"]) if row["kind"] == "image" else None
        return Item(
            id=row["id"],
            kind=row["kind"],
            text=row["text"],
            hash=row["hash"],
            pinned=bool(row["pinned"]),
            created=row["created"],
            last_used=row["last_used"],
            image_path=path,
        )

    def add(self, clip: Clip) -> Item:
        """Dodaje wpis. Jeśli już był — tylko przesuwa go na górę listy."""
        digest = clip_hash(clip)
        now = time.time()
        with self.db:
            updated = self.db.execute("UPDATE items SET last_used = ? WHERE hash = ?", (now, digest))
            if updated.rowcount == 0:
                if clip.kind == "image":
                    self._image_path(digest).write_bytes(clip.png)
                self.db.execute(
                    "INSERT INTO items (kind, text, hash, created, last_used) VALUES (?, ?, ?, ?, ?)",
                    (clip.kind, clip.text, digest, now, now),
                )
        self.trim()
        row = self.db.execute("SELECT * FROM items WHERE hash = ?", (digest,)).fetchone()
        return self._item(row)

    def search(self, query: str = "", pinned_only: bool = False, kind: Optional[str] = None) -> list[Item]:
        """Przypięte na górze, potem od najnowszych. Szuka bez względu na wielkość liter."""
        sql = "SELECT * FROM items WHERE 1=1"
        params: list = []
        if query:
            sql += " AND kind = 'text' AND py_lower(text) LIKE ? ESCAPE '\\'"
            escaped = query.lower().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            params.append(f"%{escaped}%")
        if pinned_only:
            sql += " AND pinned = 1"
        if kind:
            sql += " AND kind = ?"
            params.append(kind)
        sql += " ORDER BY pinned DESC, last_used DESC"
        return [self._item(row) for row in self.db.execute(sql, params)]

    def count(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM items WHERE pinned = 0").fetchone()[0]

    def set_pinned(self, item_id: int, pinned: bool) -> None:
        with self.db:
            self.db.execute("UPDATE items SET pinned = ? WHERE id = ?", (int(pinned), item_id))

    def touch(self, item_id: int) -> None:
        """Oznacza wpis jako użyty teraz (przy ponownym skopiowaniu z historii)."""
        with self.db:
            self.db.execute("UPDATE items SET last_used = ? WHERE id = ?", (time.time(), item_id))

    def delete(self, item_id: int) -> None:
        row = self.db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
        if row is None:
            return
        with self.db:
            self.db.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if row["kind"] == "image":
            self._image_path(row["hash"]).unlink(missing_ok=True)

    def clear(self) -> None:
        """Czyści historię, ale zostawia przypięte."""
        for row in self.db.execute("SELECT id FROM items WHERE pinned = 0").fetchall():
            self.delete(row["id"])

    def trim(self) -> None:
        """Zostawia `limit` najnowszych nieprzypiętych wpisów. Przypięte nie liczą się do limitu."""
        rows = self.db.execute(
            "SELECT id FROM items WHERE pinned = 0 ORDER BY last_used DESC LIMIT -1 OFFSET ?",
            (self.limit,),
        ).fetchall()
        for row in rows:
            self.delete(row["id"])
