from __future__ import annotations


def test_index_ok(client) -> None:
    res = client.get("/")
    assert res.status_code == 200
    assert b"Telegram downloader" in res.data


def test_create_run_requires_channel(client) -> None:
    res = client.post("/runs", data={})
    assert res.status_code == 422
