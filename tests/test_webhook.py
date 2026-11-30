"""Webhook endpoint tests with a fake Telegram application (no network)."""

import asyncio
from types import SimpleNamespace

from fastapi.testclient import TestClient

from kavach.api import app, webhook_secret

UPDATE = {
    "update_id": 1,
    "message": {
        "message_id": 1,
        "date": 0,
        "chat": {"id": 1, "type": "private"},
        "from": {"id": 1, "is_bot": False, "first_name": "Test"},
        "text": "hello",
    },
}


def test_webhook_disabled_without_public_url():
    with TestClient(app) as client:
        assert client.post("/telegram", json=UPDATE).status_code == 404


def test_webhook_checks_secret_and_queues_update():
    queue: asyncio.Queue = asyncio.Queue()
    with TestClient(app) as client:
        app.state.tg_app = SimpleNamespace(update_queue=queue, bot=None)
        app.state.webhook_secret = "s3cret"
        try:
            assert client.post("/telegram", json=UPDATE).status_code == 403
            wrong = {"X-Telegram-Bot-Api-Secret-Token": "nope"}
            assert client.post("/telegram", json=UPDATE, headers=wrong).status_code == 403
            right = {"X-Telegram-Bot-Api-Secret-Token": "s3cret"}
            assert client.post("/telegram", json=UPDATE, headers=right).status_code == 200
            assert queue.qsize() == 1
        finally:
            app.state.tg_app = None


def test_default_secret_is_stable_and_valid():
    s = webhook_secret("123:abc", None)
    assert s == webhook_secret("123:abc", None)
    assert s.isalnum() and len(s) <= 256
    assert webhook_secret("123:abc", "custom") == "custom"
