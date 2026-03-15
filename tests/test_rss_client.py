from datetime import timezone

import pytest

from streamharbor.rss_client import channel_rss_url, extract_channel_id, parse_feed

SAMPLE_FEED = """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<feed xmlns:yt=\"http://www.youtube.com/xml/schemas/2015\" xmlns=\"http://www.w3.org/2005/Atom\">
  <yt:channelId>UCabc123XYZ</yt:channelId>
  <entry>
    <yt:videoId>vid001AAA</yt:videoId>
    <title>Intro</title>
    <published>2026-03-14T10:00:00+00:00</published>
  </entry>
  <entry>
    <yt:videoId>vid002BBB</yt:videoId>
    <title>Deep Dive</title>
    <published>2026-03-15T11:30:00+00:00</published>
  </entry>
</feed>
"""


def test_channel_rss_url():
    assert channel_rss_url("UCabc") == "https://www.youtube.com/feeds/videos.xml?channel_id=UCabc"


def test_extract_channel_id_from_id_and_url():
    assert extract_channel_id("UCabc123") == "UCabc123"
    assert extract_channel_id("https://www.youtube.com/channel/UCxyz987") == "UCxyz987"


def test_extract_channel_id_invalid():
    with pytest.raises(ValueError):
        extract_channel_id("https://www.youtube.com/@handle")


def test_parse_feed_success():
    cid, items = parse_feed(SAMPLE_FEED)
    assert cid == "UCabc123XYZ"
    assert len(items) == 2
    assert items[0].video_id == "vid001AAA"
    assert items[1].published_at.tzinfo == timezone.utc


def test_parse_feed_invalid_xml():
    with pytest.raises(ValueError):
        parse_feed("<feed>")
