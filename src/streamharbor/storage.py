from __future__ import annotations

import sqlite3
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from .models import VideoItem


class VaultStore:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._migrate()

    def close(self) -> None:
        self.conn.close()

    def _migrate(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS channels (
                channel_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS videos (
                video_id TEXT PRIMARY KEY,
                channel_id TEXT NOT NULL,
                title TEXT NOT NULL,
                published_at TEXT NOT NULL,
                inserted_at TEXT NOT NULL,
                FOREIGN KEY(channel_id) REFERENCES channels(channel_id)
            );

            CREATE TABLE IF NOT EXISTS watch_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                video_id TEXT NOT NULL,
                watched_at TEXT NOT NULL,
                frontend TEXT NOT NULL,
                watch_url TEXT NOT NULL,
                FOREIGN KEY(video_id) REFERENCES videos(video_id)
            );
            """
        )
        self.conn.commit()

    def upsert_channel(self, channel_id: str, title: str) -> None:
        now = _now_iso()
        self.conn.execute(
            """
            INSERT INTO channels(channel_id, title, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(channel_id) DO UPDATE SET title = excluded.title
            """,
            (channel_id, title.strip() or channel_id, now),
        )
        self.conn.commit()

    def list_channels(self) -> list[dict]:
        rows = self.conn.execute(
            "SELECT channel_id, title, created_at FROM channels ORDER BY title COLLATE NOCASE"
        ).fetchall()
        return [dict(row) for row in rows]

    def upsert_video(self, item: VideoItem) -> None:
        self.conn.execute(
            """
            INSERT INTO videos(video_id, channel_id, title, published_at, inserted_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(video_id) DO UPDATE SET
                title = excluded.title,
                published_at = excluded.published_at
            """,
            (
                item.video_id,
                item.channel_id,
                item.title,
                item.published_at.isoformat(),
                _now_iso(),
            ),
        )
        self.conn.commit()

    def list_recent_videos(self, limit: int = 20, channel_id: str | None = None) -> list[dict]:
        if channel_id:
            rows = self.conn.execute(
                """
                SELECT v.video_id, v.channel_id, v.title, v.published_at
                FROM videos v
                WHERE v.channel_id = ?
                ORDER BY v.published_at DESC
                LIMIT ?
                """,
                (channel_id, limit),
            ).fetchall()
        else:
            rows = self.conn.execute(
                """
                SELECT v.video_id, v.channel_id, v.title, v.published_at
                FROM videos v
                ORDER BY v.published_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def has_video(self, video_id: str) -> bool:
        row = self.conn.execute("SELECT 1 FROM videos WHERE video_id = ?", (video_id,)).fetchone()
        return row is not None

    def add_watch_event(self, video_id: str, frontend: str, watch_url: str) -> None:
        self.conn.execute(
            "INSERT INTO watch_history(video_id, watched_at, frontend, watch_url) VALUES (?, ?, ?, ?)",
            (video_id, _now_iso(), frontend, watch_url),
        )
        self.conn.commit()

    def list_history(self, limit: int = 20) -> list[dict]:
        rows = self.conn.execute(
            """
            SELECT h.video_id, h.watched_at, h.frontend, h.watch_url, v.title
            FROM watch_history h
            LEFT JOIN videos v ON v.video_id = h.video_id
            ORDER BY h.id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]



def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
