from __future__ import annotations

import re

YOUTUBE_HOST = "https://www.youtube.com"


_VIDEO_PATTERNS = [
    re.compile(r"(?:v=)([A-Za-z0-9_-]{6,})"),
    re.compile(r"youtu\.be/([A-Za-z0-9_-]{6,})"),
    re.compile(r"/shorts/([A-Za-z0-9_-]{6,})"),
    re.compile(r"/embed/([A-Za-z0-9_-]{6,})"),
]


def normalize_video_id(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("video identifier is empty")

    if re.fullmatch(r"[A-Za-z0-9_-]{6,}", value):
        return value

    for pattern in _VIDEO_PATTERNS:
        match = pattern.search(value)
        if match:
            return match.group(1)

    raise ValueError(f"unable to extract video id from: {value}")


def make_watch_url(video_id: str, frontend: str = "youtube", base_url: str | None = None) -> str:
    clean_id = normalize_video_id(video_id)
    frontend = frontend.lower().strip()

    if frontend == "youtube":
        return f"{YOUTUBE_HOST}/watch?v={clean_id}"

    if frontend == "invidious":
        host = (base_url or "https://yewtu.be").rstrip("/")
        return f"{host}/watch?v={clean_id}"

    if frontend == "piped":
        host = (base_url or "https://piped.video").rstrip("/")
        return f"{host}/watch?v={clean_id}"

    raise ValueError(f"unsupported frontend: {frontend}")
