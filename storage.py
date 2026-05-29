"""Stockage SQLite + déduplication. N'utilise que la bibliothèque standard."""
import sqlite3
import hashlib
from contextlib import contextmanager
from datetime import datetime, timezone

DB_PATH = "aggregator.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS items (
    uid          TEXT PRIMARY KEY,
    source       TEXT NOT NULL,
    title        TEXT NOT NULL,
    url          TEXT,
    summary      TEXT,
    published    TEXT,
    collected_at TEXT NOT NULL,
    sent         INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_sent ON items(sent);
"""


def make_uid(source, url, title):
    """Identifiant stable d'une info : permet de détecter les doublons."""
    basis = f"{url or ''}|{title or ''}|{source}"
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:16]


@contextmanager
def connect(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path=DB_PATH):
    with connect(db_path) as conn:
        conn.executescript(SCHEMA)


def add_item(item, db_path=DB_PATH):
    """Insère l'info si elle est nouvelle. Renvoie True si insérée, False si doublon."""
    uid = make_uid(item["source"], item.get("url"), item["title"])
    with connect(db_path) as conn:
        cur = conn.execute(
            "INSERT OR IGNORE INTO items "
            "(uid, source, title, url, summary, published, collected_at) "
            "VALUES (?,?,?,?,?,?,?)",
            (
                uid,
                item["source"],
                item["title"],
                item.get("url"),
                item.get("summary"),
                item.get("published"),
                datetime.now(timezone.utc).isoformat(),
            ),
        )
        return cur.rowcount > 0


def get_unsent(db_path=DB_PATH):
    """Toutes les infos pas encore envoyées dans un résumé."""
    with connect(db_path) as conn:
        rows = conn.execute(
            "SELECT * FROM items WHERE sent = 0 ORDER BY source, collected_at"
        ).fetchall()
        return [dict(r) for r in rows]


def mark_sent(uids, db_path=DB_PATH):
    if not uids:
        return
    with connect(db_path) as conn:
        conn.executemany(
            "UPDATE items SET sent = 1 WHERE uid = ?", [(u,) for u in uids]
        )
