"""Stockage SQLite + déduplication. N'utilise que la bibliothèque standard."""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from datetime import UTC, datetime

from vigie.models import Item, StoredItem

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    uid          TEXT PRIMARY KEY,
    source       TEXT NOT NULL,
    title        TEXT NOT NULL,
    url          TEXT,
    summary      TEXT,
    published    TEXT,
    category     TEXT NOT NULL DEFAULT '',
    collected_at TEXT NOT NULL,
    sent         INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_sent ON items(sent);
"""


class Storage:
    """Encapsule la connexion et les opérations sur la base."""

    def __init__(self, db_path: str = "data.db") -> None:
        self.db_path = db_path
        self.init_db()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(SCHEMA)
            # Migration douce : ajoute la colonne 'category' aux bases antérieures.
            cols = {row["name"] for row in conn.execute("PRAGMA table_info(items)")}
            if "category" not in cols:
                conn.execute("ALTER TABLE items ADD COLUMN category TEXT NOT NULL DEFAULT ''")

    def add_item(self, item: Item) -> bool:
        """Insère l'info si elle est nouvelle. True si insérée, False si doublon."""
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT OR IGNORE INTO items "
                "(uid, source, title, url, summary, published, category, collected_at) "
                "VALUES (?,?,?,?,?,?,?,?)",
                (
                    item.uid,
                    item.source,
                    item.title,
                    item.url,
                    item.summary,
                    item.published,
                    item.category,
                    datetime.now(UTC).isoformat(),
                ),
            )
            return cur.rowcount > 0

    def add_items(self, items: Sequence[Item]) -> int:
        """Insère un lot d'items, renvoie le nombre de nouveautés."""
        return sum(self.add_item(it) for it in items)

    def get_unsent(self) -> list[StoredItem]:
        """Toutes les infos pas encore envoyées dans un résumé."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM items WHERE sent = 0 ORDER BY source, collected_at"
            ).fetchall()
        return [
            StoredItem(
                source=r["source"],
                title=r["title"],
                url=r["url"],
                summary=r["summary"] or "",
                published=r["published"] or "",
                category=r["category"] or "",
                collected_at=r["collected_at"],
                sent=bool(r["sent"]),
                _uid=r["uid"],
            )
            for r in rows
        ]

    def mark_sent(self, uids: Sequence[str]) -> None:
        if not uids:
            return
        with self._connect() as conn:
            conn.executemany("UPDATE items SET sent = 1 WHERE uid = ?", [(u,) for u in uids])
