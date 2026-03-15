from __future__ import annotations

import argparse
import json
from pathlib import Path

from .catalog import StreamHarbor


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="StreamHarbor: privacy-first local YouTube feed core")
    parser.add_argument(
        "--db",
        default="~/.streamharbor/streamharbor.db",
        help="SQLite database path (default: ~/.streamharbor/streamharbor.db)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    s_sub = sub.add_parser("subscribe", help="Add a channel subscription")
    s_sub.add_argument("channel", help="Channel ID or /channel/ URL")
    s_sub.add_argument("--title", default="", help="Optional display title")

    sub.add_parser("subscriptions", help="List subscriptions")

    r_sub = sub.add_parser("refresh", help="Refresh one channel or all subscriptions")
    r_sub.add_argument("--channel", default="", help="Optional specific channel")

    f_sub = sub.add_parser("feed", help="List newest local videos")
    f_sub.add_argument("--limit", type=int, default=20)
    f_sub.add_argument("--channel", default="")

    w_sub = sub.add_parser("watch", help="Resolve a watch URL and record event")
    w_sub.add_argument("video", help="Video id or URL")
    w_sub.add_argument("--frontend", default="youtube", choices=["youtube", "invidious", "piped"])
    w_sub.add_argument("--base-url", default="", help="Optional custom frontend host")

    h_sub = sub.add_parser("history", help="List watch history")
    h_sub.add_argument("--limit", type=int, default=20)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    db_path = Path(args.db).expanduser()
    app = StreamHarbor(db_path)

    try:
        if args.command == "subscribe":
            channel_id = app.subscribe(args.channel, title=args.title)
            print(json.dumps({"status": "ok", "channel_id": channel_id}))
            return 0

        if args.command == "subscriptions":
            print(json.dumps(app.subscriptions(), indent=2))
            return 0

        if args.command == "refresh":
            if args.channel:
                inserted = app.refresh_channel(args.channel)
                print(json.dumps({"channel": args.channel, "new_videos": inserted}))
            else:
                print(json.dumps(app.refresh_all(), indent=2))
            return 0

        if args.command == "feed":
            channel = args.channel or None
            print(json.dumps(app.feed(limit=args.limit, channel_ref=channel), indent=2))
            return 0

        if args.command == "watch":
            base_url = args.base_url or None
            watch_url = app.open_video(args.video, frontend=args.frontend, base_url=base_url)
            print(json.dumps({"watch_url": watch_url}))
            return 0

        if args.command == "history":
            print(json.dumps(app.history(limit=args.limit), indent=2))
            return 0

    finally:
        app.close()

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
