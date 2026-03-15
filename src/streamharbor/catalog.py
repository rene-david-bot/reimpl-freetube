from __future__ import annotations

from pathlib import Path
from urllib.request import urlopen

from .models import VideoItem
from .privacy import make_watch_url, normalize_video_id
from .rss_client import channel_rss_url, extract_channel_id, parse_feed
from .storage import VaultStore


class StreamHarbor:
    """Clean-room core: private subscriptions + local feed + watch history."""

    def __init__(self, db_path: Path):
        self.store = VaultStore(db_path)

    def close(self) -> None:
        self.store.close()

    def subscribe(self, channel_ref: str, title: str | None = None) -> str:
        channel_id = extract_channel_id(channel_ref)
        display = (title or "").strip() or channel_id
        self.store.upsert_channel(channel_id, display)
        return channel_id

    def subscriptions(self) -> list[dict]:
        return self.store.list_channels()

    def refresh_channel(self, channel_ref: str) -> int:
        channel_id = extract_channel_id(channel_ref)
        xml_text = self._download_text(channel_rss_url(channel_id))
        parsed_channel_id, videos = parse_feed(xml_text)
        if not _channel_ids_compatible(channel_id, parsed_channel_id):
            raise ValueError("feed channel mismatch")

        inserted = 0
        for item in videos:
            normalized_item = VideoItem(
                video_id=item.video_id,
                channel_id=channel_id,
                title=item.title,
                published_at=item.published_at,
            )
            if not self.store.has_video(normalized_item.video_id):
                inserted += 1
            self.store.upsert_video(normalized_item)
        return inserted

    def refresh_all(self) -> dict[str, int]:
        results: dict[str, int] = {}
        for row in self.subscriptions():
            channel_id = row["channel_id"]
            results[channel_id] = self.refresh_channel(channel_id)
        return results

    def feed(self, limit: int = 20, channel_ref: str | None = None) -> list[dict]:
        channel_id = extract_channel_id(channel_ref) if channel_ref else None
        return self.store.list_recent_videos(limit=limit, channel_id=channel_id)

    def open_video(self, video_ref: str, frontend: str = "youtube", base_url: str | None = None) -> str:
        video_id = normalize_video_id(video_ref)
        if not self.store.has_video(video_id):
            raise ValueError("video not found in local feed. refresh first.")
        watch_url = make_watch_url(video_id, frontend=frontend, base_url=base_url)
        self.store.add_watch_event(video_id, frontend, watch_url)
        return watch_url

    def history(self, limit: int = 20) -> list[dict]:
        return self.store.list_history(limit=limit)

    @staticmethod
    def _download_text(url: str) -> str:
        with urlopen(url, timeout=20) as response:  # nosec B310 - fixed YouTube RSS endpoint usage
            data = response.read()
        return data.decode("utf-8")


def _channel_ids_compatible(requested_id: str, feed_id: str) -> bool:
    req = requested_id.strip()
    got = feed_id.strip()
    if not req or not got:
        return False
    if req == got:
        return True
    if req.startswith("UC") and req[2:] == got:
        return True
    return False
