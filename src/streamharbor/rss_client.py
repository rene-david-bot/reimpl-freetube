from __future__ import annotations

from datetime import datetime, timezone
from urllib.parse import urlparse, parse_qs
from xml.etree import ElementTree

from .models import VideoItem

ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def channel_rss_url(channel_id: str) -> str:
    clean = channel_id.strip()
    if not clean:
        raise ValueError("channel_id is required")
    return f"https://www.youtube.com/feeds/videos.xml?channel_id={clean}"


def parse_feed(xml_text: str) -> tuple[str, list[VideoItem]]:
    try:
        root = ElementTree.fromstring(xml_text)
    except ElementTree.ParseError as exc:
        raise ValueError(f"invalid feed xml: {exc}") from exc

    channel_id = root.findtext("yt:channelId", namespaces=ATOM_NS) or ""
    if not channel_id:
        raise ValueError("feed missing channel id")

    items: list[VideoItem] = []
    for entry in root.findall("atom:entry", namespaces=ATOM_NS):
        video_id = entry.findtext("yt:videoId", namespaces=ATOM_NS) or ""
        title = entry.findtext("atom:title", namespaces=ATOM_NS) or "Untitled"
        published_raw = entry.findtext("atom:published", namespaces=ATOM_NS) or ""
        if not video_id or not published_raw:
            continue
        items.append(
            VideoItem(
                video_id=video_id,
                channel_id=channel_id,
                title=title,
                published_at=_parse_rfc3339(published_raw),
            )
        )

    return channel_id, items


def extract_channel_id(channel_value: str) -> str:
    value = channel_value.strip()
    if not value:
        raise ValueError("channel identifier is empty")

    if value.startswith("UC") and "/" not in value and "?" not in value:
        return value

    parsed = urlparse(value)
    if parsed.netloc and "youtube" in parsed.netloc:
        parts = [p for p in parsed.path.split("/") if p]
        if len(parts) >= 2 and parts[0] == "channel":
            return parts[1]
        query_channel = parse_qs(parsed.query).get("channel_id")
        if query_channel:
            return query_channel[0]

    raise ValueError(f"unsupported channel reference: {channel_value}")


def _parse_rfc3339(value: str) -> datetime:
    text = value.strip().replace("Z", "+00:00")
    dt = datetime.fromisoformat(text)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)
