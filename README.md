# Telegram Downloader

Rails 7 web UI to queue **Telethon** (user-account) downloads from Telegram channels. Media is written under `storage/downloads/`. Jobs run via **Active Job** (`:async` adapter in development).

## Prerequisites

- Ruby **3.2.2** (see `.ruby-version`), Bundler, PostgreSQL **16+** (or use Docker only).
- Python **3** with **Telethon** for local runs outside Docker (`pip install telethon`), or use the dev Docker image (venv included).
- Telegram **API ID** and **API hash** from [my.telegram.org](https://my.telegram.org).

## Configuration

Copy `.env.example` to `.env` (optional for local use) and set:

- `TELEGRAM_API_ID`
- `TELEGRAM_API_HASH`
- `TELEGRAM_SESSION_PATH` — path **without** the `.session` suffix (default: `storage/telegram/session`)
- `TELEGRAM_DOWNLOAD_DIR` — default: `storage/downloads`

## First-time Telegram login

Create a session file (interactive; run on your machine or `docker compose exec web …`):

```bash
export TELEGRAM_API_ID=... TELEGRAM_API_HASH=...
python3 scripts/telegram_auth.py
```

Then use the web UI to start a channel download.

## Local development (host Ruby)

```bash
bundle install
bin/rails db:prepare
bin/dev
```

Open [http://localhost:3000](http://localhost:3000).

## Docker development

Runtime processes (from `Procfile.dev`): **Puma** (`bin/rails server -b 0.0.0.0`) and **Tailwind watch** (`bin/rails tailwindcss:watch`). Database: **PostgreSQL 16**.

```bash
docker compose -f docker-compose.dev.yml build
docker compose -f docker-compose.dev.yml run --rm web ./bin/rails db:prepare
docker compose -f docker-compose.dev.yml up
```

- App: [http://localhost:3000](http://localhost:3000)
- Postgres: `localhost:5432` (user/password `postgres`)

Interactive Telethon login inside the stack:

```bash
docker compose -f docker-compose.dev.yml exec web python3 scripts/telegram_auth.py
```

## Tests

```bash
bin/rails test
```

## Governance / ops notes

- Feature work uses branch `feature/<issue>-slug` and PRs into the default branch (no direct pushes to `main`).
- Docker baseline: `Dockerfile.dev` + `docker-compose.dev.yml` mirror `bin/dev` (web + CSS watcher) and PostgreSQL.
