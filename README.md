# StreamHarbor Core (Clean-Room Educational Reimplementation)

StreamHarbor Core is a simplified, from-scratch educational reimplementation inspired by the **privacy-first local-feed concept** of FreeTube.

It is intentionally scoped to core behavior only:
- Local channel subscriptions (no account needed)
- RSS-based feed refresh from YouTube channel feeds
- Local SQLite storage for subscriptions, videos, and watch history
- Privacy frontend URL resolution (YouTube / Invidious / Piped)
- Small CLI workflow for automation and learning

## Why this exists

This project demonstrates how to build a privacy-oriented local video cataloger without copying original source code or app architecture from the upstream project.

## What is included

- `src/streamharbor/`
  - `catalog.py` – orchestration layer
  - `rss_client.py` – RSS URL building + feed parsing
  - `storage.py` – SQLite persistence
  - `privacy.py` – video ID normalization + frontend URL creation
  - `cli.py` – command-line interface
- `tests/` – unit and integration-style tests for core behavior and edge cases
- `CLEAN_ROOM_NOTICE.md` – legal and engineering boundaries
- `LICENSE` – MIT

## What is intentionally out of scope

- Desktop GUI / Electron shell
- Built-in media extractor / playback engine
- Ad/sponsor skipping integrations
- Remote account sync and full playlist UX
- Extension deep-link protocol handlers

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

Add and refresh subscriptions:

```bash
streamharbor subscribe UC_x5XG1OV2P6uZZ5FSM9Ttw --title "Google for Developers"
streamharbor refresh
streamharbor feed --limit 5
```

Resolve watch URL through privacy frontends:

```bash
streamharbor watch dQw4w9WgXcQ --frontend invidious --base-url https://yewtu.be
streamharbor history
```

## Testing

```bash
pip install pytest
pytest -q
```

## Release binaries (GitHub Actions)

A workflow is included at `.github/workflows/release.yml`.
On tag push (`v*`), it builds one-file CLI binaries for:
- Linux (`streamharbor-linux-x64`)
- Windows (`streamharbor-windows-x64.exe`)

Then it creates (or updates) a GitHub release with those assets.
