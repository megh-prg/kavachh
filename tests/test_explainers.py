"""Explainer tests with fake clients (no network)."""

from dataclasses import replace
from types import SimpleNamespace

import groq
import httpx
import pytest

from kavach import config
from kavach.explainer import build_explainer
from kavach.explainer_groq import GroqExplainer

from .test_checker import SETTINGS


def fake_groq_client(content=None, error=None):
    def create(**kwargs):
        fake_groq_client.last_kwargs = kwargs
        if error:
            raise error
        message = SimpleNamespace(content=content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


def explain_with(client):
    return GroqExplainer(api_key="", model="m", client=client).explain("masked text", [], "hi")


def test_groq_valid_json_is_parsed():
    content = '{"verdict": "SCAM", "scam_type": "fake KYC", "reasons": ["a"], "advice": ["b"]}'
    result = explain_with(fake_groq_client(content))
    assert result.verdict == "SCAM"
    assert result.scam_type == "fake KYC"
    assert fake_groq_client.last_kwargs["response_format"] == {"type": "json_object"}


@pytest.mark.parametrize(
    "content",
    ["not json at all", '{"verdict": "PROBABLY_FINE"}', "", None],
)
def test_groq_bad_answers_fall_back_to_rules(content):
    assert explain_with(fake_groq_client(content)) is None


def test_groq_rate_limit_falls_back_to_rules():
    request = httpx.Request("POST", "https://api.groq.com")
    error = groq.RateLimitError("limit", response=httpx.Response(429, request=request), body=None)
    assert explain_with(fake_groq_client(error=error)) is None


def test_build_explainer_picks_provider():
    assert build_explainer(SETTINGS) is None
    groq_settings = replace(SETTINGS, ai_provider="groq", groq_api_key="test-key")
    assert isinstance(build_explainer(groq_settings), GroqExplainer)


def test_provider_auto_detected_from_keys(monkeypatch):
    monkeypatch.delenv("KAVACH_AI_PROVIDER", raising=False)
    assert config._pick_provider(None, None) == "none"
    assert config._pick_provider("g", None) == "groq"
    assert config._pick_provider(None, "a") == "claude"
    assert config._pick_provider("g", "a") == "groq"


def test_provider_without_key_is_an_error(monkeypatch):
    monkeypatch.setenv("KAVACH_AI_PROVIDER", "groq")
    with pytest.raises(SystemExit):
        config._pick_provider(None, None)


# ---- fallback model and cache ----


def rate_limit_error(retry_after="30"):
    request = httpx.Request("POST", "https://api.groq.com")
    response = httpx.Response(429, request=request, headers={"retry-after": retry_after})
    return groq.RateLimitError("limit", response=response, body=None)


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def scripted_client(plan):
    """plan: model -> list of results (an exception to raise, or a JSON string)."""
    calls = []

    def create(**kwargs):
        calls.append(kwargs["model"])
        outcome = plan[kwargs["model"]].pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=outcome))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    return client, calls


OK = '{"verdict": "SCAM", "reasons": ["r"], "advice": ["a"]}'


def test_rate_limited_model_is_skipped_until_retry_after():
    clock = Clock()
    client, calls = scripted_client({"big": [rate_limit_error("30"), OK], "small": [OK, OK]})
    explainer = GroqExplainer(api_key="", model=["big", "small"], client=client, clock=clock)

    assert explainer.explain("text one", [], "en").verdict == "SCAM"  # big limited -> small
    assert explainer.available() == ["small"]
    assert explainer.explain("text two", [], "en") is not None  # big skipped, no wasted call
    clock.now += 31
    assert explainer.available() == ["big", "small"]
    assert explainer.explain("text three", [], "en") is not None  # big is back
    assert calls == ["big", "small", "small", "big"]


def test_all_models_limited_falls_back_to_rules():
    clock = Clock()
    client, calls = scripted_client({"big": [rate_limit_error()], "small": [rate_limit_error()]})
    explainer = GroqExplainer(api_key="", model=["big", "small"], client=client, clock=clock)
    assert explainer.explain("text", [], "en") is None
    assert explainer.explain("text", [], "en") is None  # no more calls while both are cooling down
    assert calls == ["big", "small"]


def test_cache_reuses_answers_but_not_failures():
    from kavach.explainer import CachedExplainer

    clock = Clock()
    client, calls = scripted_client({"m": [OK, OK, OK]})
    cached = CachedExplainer(GroqExplainer(api_key="", model="m", client=client), ttl_seconds=60, clock=clock)

    assert cached.explain("Your KYC   expires TODAY", [], "en") is not None
    assert cached.explain("your kyc expires today", [], "en") is not None  # same text, spacing/case aside
    assert calls == ["m"] and (cached.hits, cached.misses) == (1, 1)
    assert cached.explain("your kyc expires today", [], "hi") is not None  # other language: new call
    clock.now += 61
    assert cached.explain("your kyc expires today", [], "en") is not None  # expired
    assert calls == ["m", "m", "m"]

    failing, fcalls = scripted_client({"m": ["not json", OK]})
    cached = CachedExplainer(GroqExplainer(api_key="", model="m", client=failing))
    assert cached.explain("x", [], "en") is None
    assert cached.explain("x", [], "en") is not None  # the failure wasn't cached
    assert fcalls == ["m", "m"]


def test_cache_keeps_only_the_newest_entries():
    from kavach.explainer import CachedExplainer

    client, calls = scripted_client({"m": [OK] * 5})
    cached = CachedExplainer(GroqExplainer(api_key="", model="m", client=client), max_entries=2)
    for text in ("a", "b", "c"):
        cached.explain(text, [], "en")
    cached.explain("a", [], "en")  # "a" was pushed out
    assert calls == ["m"] * 4


def test_default_settings_turn_on_cache_and_fallback(monkeypatch):
    from kavach.explainer import CachedExplainer

    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    monkeypatch.delenv("KAVACH_AI_PROVIDER", raising=False)
    monkeypatch.delenv("KAVACH_AI_CACHE_HOURS", raising=False)
    monkeypatch.delenv("KAVACH_GROQ_FALLBACK_MODEL", raising=False)
    explainer = build_explainer(config.load_settings())
    assert isinstance(explainer, CachedExplainer)
    assert explainer.inner.models == ["openai/gpt-oss-120b", "openai/gpt-oss-20b"]
