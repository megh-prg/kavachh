from fastapi.testclient import TestClient

from kavach.api import app, get_checker
from kavach.checker import Checker

from .test_checker import SETTINGS

app.dependency_overrides[get_checker] = lambda: Checker(SETTINGS)
client = TestClient(app)


def test_health():
    assert client.get("/health").json()["status"] == "ok"


def test_check_scam():
    r = client.post("/check", json={"text": "You are under digital arrest", "lang": "en"})
    assert r.status_code == 200
    body = r.json()
    assert body["verdict_label"] == "SCAM"
    assert "1930" in body["reply_text"]


def test_check_rejects_empty_text():
    assert client.post("/check", json={"text": ""}).status_code == 422
