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
