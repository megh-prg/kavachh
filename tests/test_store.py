from fastapi.testclient import TestClient

from kavach.api import app, get_checker, get_image_reader, get_store
from kavach.checker import Checker
from kavach.store import Store, _engine_url

from .test_checker import SETTINGS
from .test_vision import PNG, fake_reader

client = TestClient(app)


def make_store(tmp_path):
    return Store(f"sqlite:///{tmp_path / 'kavach.db'}")


def test_engine_url_for_postgres():
    assert _engine_url("postgres://u:p@h/db").startswith("postgresql+psycopg://")
    assert _engine_url("postgresql://u:p@h/db").startswith("postgresql+psycopg://")
    assert _engine_url("sqlite:///x.db") == "sqlite:///x.db"


def test_record_vote_and_stats(tmp_path):
    store = make_store(tmp_path)
    result = Checker(SETTINGS).check("You are under digital arrest, pay now", "en")
    check_id = store.record(result, "web", "digital_arrest")
    assert check_id
    assert store.vote(check_id, True) is True
    assert store.vote(check_id, False) is False  # only the first vote counts
    assert store.vote("00000000-0000-0000-0000-000000000000", True) is False

    stats = store.stats()
    assert stats["total"] == 1
    assert stats["by_verdict"] == {"SCAM": 1}
    assert stats["by_scam_type"] == {"digital_arrest": 1}
    assert stats["feedback"] == {"helpful": 1, "wrong": 0}
    assert len(stats["per_day"]) == 1


def test_message_text_is_not_stored(tmp_path):
    store = make_store(tmp_path)
    secret = "Send OTP to 9876543210 for account 1234"
    store.record(Checker(SETTINGS).check(secret, "en"), "web", None)
    raw = (tmp_path / "kavach.db").read_bytes()
    assert b"9876543210" not in raw
    assert b"Send OTP" not in raw


def test_api_check_feedback_and_stats(tmp_path):
    store = make_store(tmp_path)
    app.dependency_overrides[get_checker] = lambda: Checker(SETTINGS)
    app.dependency_overrides[get_store] = lambda: store
    try:
        body = client.post("/check", json={"text": "Share your OTP now", "lang": "en", "source": "web"}).json()
        assert body["check_id"]
        assert client.post("/feedback", json={"check_id": body["check_id"], "helpful": False}).json() == {"saved": True}
        stats = client.get("/api/stats").json()
        assert stats["enabled"] is True
        assert stats["by_source"] == {"web": 1}
        assert stats["feedback"]["wrong"] == 1
    finally:
        app.dependency_overrides.pop(get_store)
        app.dependency_overrides.pop(get_checker)


def test_stats_off_without_database():
    app.dependency_overrides[get_store] = lambda: None
    try:
        assert client.get("/api/stats").json() == {"enabled": False}
        r = client.post("/feedback", json={"check_id": "0" * 36, "helpful": True})
        assert r.status_code == 503
    finally:
        app.dependency_overrides.pop(get_store)


def test_check_image_endpoint():
    app.dependency_overrides[get_checker] = lambda: Checker(SETTINGS)
    app.dependency_overrides[get_store] = lambda: None
    reply = '{"text": "Your OTP is needed to stop digital arrest"}'
    app.dependency_overrides[get_image_reader] = lambda: fake_reader(reply)
    try:
        r = client.post("/check-image", files={"image": ("s.png", PNG, "image/png")}, data={"lang": "en"})
        assert r.status_code == 200
        body = r.json()
        assert body["verdict_label"] == "SCAM"
        assert body["extracted_text"].startswith("Your OTP")

        app.dependency_overrides[get_image_reader] = lambda: fake_reader('{"text": "", "has_message": false}')
        r = client.post("/check-image", files={"image": ("s.png", PNG, "image/png")})
        assert r.status_code == 422

        app.dependency_overrides[get_image_reader] = lambda: None
        r = client.post("/check-image", files={"image": ("s.png", PNG, "image/png")})
        assert r.status_code == 503
    finally:
        for dep in (get_checker, get_store, get_image_reader):
            app.dependency_overrides.pop(dep)


def test_share_fallback_redirects_with_text():
    r = client.post("/share", data={"text": "KYC expired"}, follow_redirects=False)
    assert r.status_code == 303
    assert r.headers["location"] == "/?text=KYC+expired"


def test_stats_page_and_manifest_accepts_images():
    assert client.get("/stats").status_code == 200
    assert client.get("/static/stats.js").status_code == 200
    share = client.get("/manifest.webmanifest").json()["share_target"]
    assert share["method"] == "POST"
    assert share["params"]["files"][0]["name"] == "image"
