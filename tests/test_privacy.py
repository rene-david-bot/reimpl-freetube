import pytest

from streamharbor.privacy import make_watch_url, normalize_video_id


@pytest.mark.parametrize(
    "value,expected",
    [
        ("dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://youtu.be/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=3", "dQw4w9WgXcQ"),
        ("https://www.youtube.com/shorts/dQw4w9WgXcQ", "dQw4w9WgXcQ"),
    ],
)
def test_normalize_video_id(value, expected):
    assert normalize_video_id(value) == expected


def test_normalize_video_id_rejects_invalid():
    with pytest.raises(ValueError):
        normalize_video_id("https://example.com/video")


def test_make_watch_url_frontends():
    vid = "dQw4w9WgXcQ"
    assert make_watch_url(vid, frontend="youtube") == f"https://www.youtube.com/watch?v={vid}"
    assert make_watch_url(vid, frontend="invidious", base_url="https://inv.example") == f"https://inv.example/watch?v={vid}"
    assert make_watch_url(vid, frontend="piped", base_url="https://piped.example") == f"https://piped.example/watch?v={vid}"


def test_make_watch_url_unsupported_frontend():
    with pytest.raises(ValueError):
        make_watch_url("dQw4w9WgXcQ", frontend="other")
