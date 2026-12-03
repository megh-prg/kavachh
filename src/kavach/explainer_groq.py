"""Groq explainer (JSON mode, validated against AIAnalysis).

Groq's free plan limits each model separately (requests and tokens per minute and per day).
When a model is rate-limited it is skipped until Groq's retry-after time has passed, and the
next model in the list is used meanwhile. If every model is limited, the rules answer alone.
"""

from __future__ import annotations

import json
import logging
import time
from collections.abc import Callable
from typing import Any

import groq
from pydantic import ValidationError

from .explainer import SYSTEM_PROMPT, AIAnalysis, build_user_prompt
from .models import Lang, Signal

log = logging.getLogger(__name__)

# JSON mode needs the expected shape (and the word JSON) in the prompt.
JSON_INSTRUCTIONS = """

Answer with ONLY a JSON object in exactly this shape:
{"verdict": "SCAM" | "SUSPICIOUS" | "NO_RED_FLAGS",
 "scam_type": string or null,
 "reasons": [string, ...],
 "advice": [string, ...],
 "risk_topics": ["money" | "credentials" | "identity" | "device", ...]}"""

DEFAULT_COOLDOWN = 60.0
MAX_COOLDOWN = 6 * 3600.0


def _retry_after(error: groq.RateLimitError) -> float:
    """Seconds to wait, from Groq's retry-after header (default one minute)."""
    try:
        value = float(error.response.headers.get("retry-after", DEFAULT_COOLDOWN))
    except (AttributeError, TypeError, ValueError):
        value = DEFAULT_COOLDOWN
    return min(max(value, 1.0), MAX_COOLDOWN)


class GroqExplainer:
    def __init__(
        self,
        api_key: str,
        model: str | list[str],
        timeout: float = 20.0,
        client: Any = None,
        clock: Callable[[], float] = time.monotonic,
    ):
        self._client = client or groq.Groq(api_key=api_key, timeout=timeout, max_retries=1)
        self.models = [model] if isinstance(model, str) else [m for m in model if m]
        self._clock = clock
        self._blocked_until: dict[str, float] = {}

    def available(self) -> list[str]:
        now = self._clock()
        return [m for m in self.models if self._blocked_until.get(m, 0.0) <= now]

    def explain(
        self, masked_text: str, signals: list[Signal], lang: Lang, country: str = "IN"
    ) -> AIAnalysis | None:
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT + JSON_INSTRUCTIONS},
            {"role": "user", "content": build_user_prompt(masked_text, signals, lang, country)},
        ]
        models = self.available()
        if not models:
            log.info("Groq: all models are rate-limited for now, using rules only")
            return None
        for model in models:
            try:
                response = self._client.chat.completions.create(
                    model=model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=0.2,
                    max_completion_tokens=2000,
                )
            except groq.RateLimitError as e:
                wait = _retry_after(e)
                self._blocked_until[model] = self._clock() + wait
                log.warning("Groq: %s hit its free-tier limit, skipping it for %.0f s", model, wait)
                continue
            except groq.APIConnectionError:
                log.warning("Groq: network error, using rules only")
                return None
            except groq.APIStatusError as e:
                log.warning("Groq: API error %s on %s, using rules only", e.status_code, model)
                return None
            return self._parse(response, model)
        log.warning("Groq: every model is rate-limited, using rules only")
        return None

    @staticmethod
    def _parse(response: Any, model: str) -> AIAnalysis | None:
        content = response.choices[0].message.content if response.choices else None
        if not content:
            log.warning("Groq: empty answer from %s, using rules only", model)
            return None
        try:
            return AIAnalysis.model_validate(json.loads(content))
        except (json.JSONDecodeError, ValidationError):
            log.warning("Groq: answer from %s was not valid JSON in the expected shape, using rules only", model)
            return None
