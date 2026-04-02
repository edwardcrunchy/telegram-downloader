# Telegram downloader (v1)

Small **Flask** app to queue Telegram channel media downloads via **Telethon** (user session). Uses **SQLite** (WAL) under `instance/` by default, **Tailwind** via CDN, and a background **thread pool** worker that streams `scripts/telegram_download.py` output into each run’s log.

## Requirements

- Python 3.12+
- Telegram API ID/hash from [my.telegram.org](https://my.telegram.org)
- A Telethon session (run auth once): `python3 scripts/telegram_auth.py`

## Local setup

```bash
cp .env.example .env
# fill TELEGRAM_API_ID and TELEGRAM_API_HASH
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export FLASK_APP=wsgi:app
flask run --host 0.0.0.0 --port 3000 --debug
```

Or: `chmod +x bin/dev && PORT=3000 bin/dev`

Open http://localhost:3000 — submit a channel (`@name` or `t.me/...`), then open the run to watch logs.

## Docker (dev)

Runtime discovery: single **web** process (`flask run` via `bin/dev` / `Dockerfile.dev`); no Postgres service; Telethon + SQLite on a bind-mounted workspace; Tailwind is CDN-only (no Node).

```bash
docker compose -f docker-compose.dev.yml build
docker compose -f docker-compose.dev.yml run --rm web python3 scripts/telegram_auth.py   # once, interactive
docker compose -f docker-compose.dev.yml up
```

## How to test

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pytest -q
```

## Paperclip / CRU-189

Stack pivot from Rails to Flask per issue plan; PR #1 (Rails) closed unmerged in favor of this branch.
