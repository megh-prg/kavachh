import json
from collections import defaultdict, deque
from types import SimpleNamespace

from fastapi.testclient import TestClient

from kavach.api import app, get_checker, get_transcriber
from kavach.checker import Checker
from kavach.ratelimit import RateLimiter
from kavach.speech import Transcriber

from .test_checker import SETTINGS

client = TestClient(app)


def test_index_page():
    r = client.get("/")
    assert r.status_code == 200
    assert "Kavach" in r.text
    assert "/manifest.webmanifest" in r.text


def test_manifest_has_share_target():
    r = client.get("/manifest.webmanifest")
    manifest = json.loads(r.text)
    assert manifest["share_target"]["params"]["text"] == "text"
    assert {i["sizes"] for i in manifest["icons"]} == {"192x192", "512x512"}


def test_static_files_and_service_worker():
    for path in ("/static/app.js", "/static/style.css", "/static/icon-192.png", "/sw.js"):
        assert client.get(path).status_code == 200, path
    assert client.get("/static/../api.py").status_code == 404
    assert client.get("/static/secret.txt").status_code == 404


def fake_transcriber(text="", error=None):
    def create(**kwargs):
        if error:
            raise error
        return SimpleNamespace(text=text)

    fake = SimpleNamespace(audio=SimpleNamespace(transcriptions=SimpleNamespace(create=create)))
    return Transcriber(api_key="", model="m", client=fake)


def test_transcribe_without_key_is_503():
    app.dependency_overrides[get_transcriber] = lambda: None
    try:
        r = client.post("/transcribe", files={"audio": ("a.webm", b"123", "audio/webm")})
        assert r.status_code == 503
    finally:
        app.dependency_overrides.pop(get_transcriber)


def test_transcribe_returns_text():
    app.dependency_overrides[get_transcriber] = lambda: fake_transcriber("bijli kat jayegi")
    try:
        r = client.post(
            "/transcribe", files={"audio": ("a.webm", b"123", "audio/webm")}, data={"lang": "hi"}
        )
        assert r.status_code == 200
        assert r.json()["text"] == "bijli kat jayegi"
    finally:
        app.dependency_overrides.pop(get_transcriber)


def test_transcribe_rejects_empty_audio():
    app.dependency_overrides[get_transcriber] = lambda: fake_transcriber("x")
    try:
        r = client.post("/transcribe", files={"audio": ("a.webm", b"", "audio/webm")})
        assert r.status_code == 422
    finally:
        app.dependency_overrides.pop(get_transcriber)


def test_rate_limiter_window():
    rl = RateLimiter(limit=2, window_seconds=60)
    assert rl.check("ip", now=0)
    assert rl.check("ip", now=1)
    assert not rl.check("ip", now=2)
    assert rl.check("other", now=2)
    assert rl.check("ip", now=61.5)


def test_check_is_rate_limited(monkeypatch):
    from kavach import api

    monkeypatch.setattr(api.check_limiter, "limit", 1)
    monkeypatch.setattr(api.check_limiter, "_hits", defaultdict(deque))
    app.dependency_overrides[get_checker] = lambda: Checker(SETTINGS)
    headers = {"X-Forwarded-For": "203.0.113.9"}
    assert client.post("/check", json={"text": "hi"}, headers=headers).status_code == 200
    assert client.post("/check", json={"text": "hi"}, headers=headers).status_code == 429


def test_guide_page_and_data():
    assert client.get("/guide").status_code == 200
    assert client.get("/static/guide.js").status_code == 200
    hi = client.get("/api/guide", params={"lang": "hi"}).json()
    en = client.get("/api/guide", params={"lang": "en"}).json()
    assert len(hi["scams"]) == len(en["scams"]) >= 15
    assert any(s["common"] for s in en["scams"])
    assert client.get("/api/guide", params={"lang": "de"}).status_code == 422


def test_check_links_to_guide():
    app.dependency_overrides[get_checker] = lambda: Checker(SETTINGS)
    body = client.post("/check", json={"text": "Please share the OTP you received"}).json()
    assert body["guide_ids"][0] == "otp"
