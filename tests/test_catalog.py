from pathlib import Path

import pytest

from streamharbor.catalog import StreamHarbor

SAMPLE_FEED = """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<feed xmlns:yt=\"http://www.youtube.com/xml/schemas/2015\" xmlns=\"http://www.w3.org/2005/Atom\">
  <yt:channelId>UCabc123XYZ</yt:channelId>
  <entry>
    <yt:videoId>vid001AAA</yt:videoId>
    <title>Intro</title>
    <published>2026-03-14T10:00:00+00:00</published>
  </entry>
</feed>
"""

SAMPLE_FEED_STRIPPED_UC = """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<feed xmlns:yt=\"http://www.youtube.com/xml/schemas/2015\" xmlns=\"http://www.w3.org/2005/Atom\">
  <yt:channelId>abc123XYZ</yt:channelId>
  <entry>
    <yt:videoId>vid002BBB</yt:videoId>
    <title>Compatibility Test</title>
    <published>2026-03-15T09:00:00+00:00</published>
  </entry>
</feed>
"""


@pytest.fixture
def app(tmp_path: Path):
    instance = StreamHarbor(tmp_path / "db.sqlite3")
    yield instance
    instance.close()


def test_subscribe_and_list(app: StreamHarbor):
    cid = app.subscribe("https://www.youtube.com/channel/UCabc123XYZ", title="Sample")
    assert cid == "UCabc123XYZ"
    subs = app.subscriptions()
    assert len(subs) == 1
    assert subs[0]["title"] == "Sample"


def test_refresh_channel_insert_count_and_dedup(monkeypatch, app: StreamHarbor):
    app.subscribe("UCabc123XYZ")

    monkeypatch.setattr(StreamHarbor, "_download_text", staticmethod(lambda _: SAMPLE_FEED))
    first = app.refresh_channel("UCabc123XYZ")
    second = app.refresh_channel("UCabc123XYZ")

    assert first == 1
    assert second == 0


def test_refresh_accepts_feed_channel_id_without_uc_prefix(monkeypatch, app: StreamHarbor):
    app.subscribe("UCabc123XYZ")
    monkeypatch.setattr(StreamHarbor, "_download_text", staticmethod(lambda _: SAMPLE_FEED_STRIPPED_UC))
    inserted = app.refresh_channel("UCabc123XYZ")
    assert inserted == 1
    feed = app.feed(limit=5)
    assert feed[0]["channel_id"] == "UCabc123XYZ"


def test_open_video_requires_local_presence(app: StreamHarbor):
    with pytest.raises(ValueError):
        app.open_video("dQw4w9WgXcQ")


def test_open_video_records_history(monkeypatch, app: StreamHarbor):
    app.subscribe("UCabc123XYZ")
    monkeypatch.setattr(StreamHarbor, "_download_text", staticmethod(lambda _: SAMPLE_FEED))
    app.refresh_channel("UCabc123XYZ")

    url = app.open_video("vid001AAA", frontend="invidious", base_url="https://inv.example")
    assert url == "https://inv.example/watch?v=vid001AAA"

    history = app.history(limit=5)
    assert len(history) == 1
    assert history[0]["frontend"] == "invidious"
