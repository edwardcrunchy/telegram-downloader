#!/usr/bin/env python3
"""Interactive login to create a Telethon session (run once per environment)."""
from __future__ import annotations

import asyncio
import os
import sys

from telethon import TelegramClient


async def main() -> int:
    api_id = os.environ.get("TELEGRAM_API_ID")
    api_hash = os.environ.get("TELEGRAM_API_HASH")
    session_path = os.environ.get("TELEGRAM_SESSION_PATH", "storage/telegram/session")

    if not api_id or not api_hash:
        print("Set TELEGRAM_API_ID and TELEGRAM_API_HASH", file=sys.stderr)
        return 1

    os.makedirs(os.path.dirname(session_path) or ".", exist_ok=True)
    client = TelegramClient(session_path, int(api_id), api_hash)
    await client.start()
    me = await client.get_me()
    print(f"Logged in as {me.id} ({getattr(me, 'username', None) or me.phone})", flush=True)
    await client.disconnect()
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
