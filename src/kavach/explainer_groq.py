"""Groq explainer (JSON mode, validated against AIAnalysis)."""

from __future__ import annotations

import json
import logging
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


class GroqExplainer:
    def __init__(self, api_key: str, model: str, timeout: float = 20.0, client: Any = None):
        self._client = client or groq.Groq(api_key=api_key, timeout=timeout, max_retries=1)
        self._model = model

    def explain(
        self, masked_text: str, signals: list[Signal], lang: Lang, country: str = "IN"
    ) -> AIAnalysis | None:
        try:
            response = self._client.chat.completions.create(
                model=self._model,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT + JSON_INSTRUCTIONS},
                    {"role": "user", "content": build_user_prompt(masked_text, signals, lang, country)},
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
                max_completion_tokens=2000,
            )
        except groq.APIConnectionError:
            log.warning("Groq: network error, using rules only")
            return None
        except groq.RateLimitError:
            log.warning("Groq: free-tier limit reached, using rules only")
            return None
        except groq.APIStatusError as e:
            log.warning("Groq: API error %s, using rules only", e.status_code)
            return None

        content = response.choices[0].message.content if response.choices else None
        if not content:
            log.warning("Groq: empty answer, using rules only")
            return None
        try:
            return AIAnalysis.model_validate(json.loads(content))
        except (json.JSONDecodeError, ValidationError):
            log.warning("Groq: answer was not valid JSON in the expected shape, using rules only")
            return None
