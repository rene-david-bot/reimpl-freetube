from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Channel:
    channel_id: str
    title: str


@dataclass(frozen=True)
class VideoItem:
    video_id: str
    channel_id: str
    title: str
    published_at: datetime
