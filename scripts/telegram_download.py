#!/usr/bin/env python3
"""
Download media from a Telegram channel using Telethon (user session).
Environment:
  TELEGRAM_API_ID, TELEGRAM_API_HASH — from https://my.telegram.org
  TELEGRAM_SESSION_PATH — path to the .session file (create via scripts/telegram_auth.py)
  TELEGRAM_DOWNLOAD_DIR — output directory
Arguments:
  channel — @username, t.me/..., or numeric id
"""
from __future__ import annotations

import asyncio
import os
import sys

from telethon import TelegramClient


async def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: telegram_download.py <channel>", flush=True)
        return 1

    channel = sys.argv[1].strip()
    api_id = os.environ.get("TELEGRAM_API_ID")
    api_hash = os.environ.get("TELEGRAM_API_HASH")
    session_path = os.environ.get("TELEGRAM_SESSION_PATH", "storage/telegram/session")
    download_dir = os.environ.get("TELEGRAM_DOWNLOAD_DIR", "storage/downloads")

    if not api_id or not api_hash:
        print("Missing TELEGRAM_API_ID or TELEGRAM_API_HASH", flush=True)
        return 1

    session_file = session_path
    if not os.path.exists(session_file) and not os.path.exists(session_file + ".session"):
        print(
            "No Telegram session found. Run: python3 scripts/telegram_auth.py (interactive login).",
            flush=True,
        )
        return 2

    os.makedirs(download_dir, exist_ok=True)

    client = TelegramClient(session_file, int(api_id), api_hash)
    await client.connect()
    if not await client.is_user_authorized():
        print("Session not authorized. Run scripts/telegram_auth.py first.", flush=True)
        await client.disconnect()
        return 2

    entity = await client.get_entity(channel)
    print(f"Channel: {entity.title if hasattr(entity, 'title') else channel}", flush=True)

    count = 0
    async for message in client.iter_messages(entity, reverse=True):
        if not message.media:
            continue
        try:
            path = await client.download_media(message, file=download_dir)
            if path:
                count += 1
                print(f"[OK] {path}", flush=True)
        except Exception as exc:  # noqa: BLE001 — surface per-message errors
            print(f"[ERROR] msg {message.id}: {exc}", flush=True)

    print(f"Total files downloaded: {count}", flush=True)
    await client.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
