from datetime import datetime, timezone

from streamharbor.models import VideoItem
from streamharbor.storage import VaultStore



def test_channel_upsert_and_listing(tmp_path):
    store = VaultStore(tmp_path / "state.db")
    try:
        store.upsert_channel("UC1", "Alpha")
        store.upsert_channel("UC2", "Beta")
        store.upsert_channel("UC1", "Alpha Renamed")
        rows = store.list_channels()
        assert len(rows) == 2
        assert any(r["title"] == "Alpha Renamed" for r in rows)
    finally:
        store.close()


def test_video_and_history_flow(tmp_path):
    store = VaultStore(tmp_path / "state.db")
    try:
        store.upsert_channel("UC1", "Alpha")
        video = VideoItem(
            video_id="vid101",
            channel_id="UC1",
            title="Episode",
            published_at=datetime(2026, 3, 15, 9, 0, tzinfo=timezone.utc),
        )
        store.upsert_video(video)
        assert store.has_video("vid101") is True

        recent = store.list_recent_videos(limit=5)
        assert recent[0]["video_id"] == "vid101"

        store.add_watch_event("vid101", "youtube", "https://www.youtube.com/watch?v=vid101")
        history = store.list_history(limit=3)
        assert history[0]["video_id"] == "vid101"
        assert history[0]["title"] == "Episode"
    finally:
        store.close()
