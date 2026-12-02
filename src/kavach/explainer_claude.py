"""Claude explainer (structured output)."""

from __future__ import annotations

import logging

import anthropic

from .explainer import SYSTEM_PROMPT, AIAnalysis, build_user_prompt
from .models import Lang, Signal

log = logging.getLogger(__name__)


class ClaudeExplainer:
    def __init__(self, api_key: str, model: str, effort: str = "low", timeout: float = 20.0):
        self._client = anthropic.Anthropic(api_key=api_key, timeout=timeout, max_retries=1)
        self._model = model
        self._effort = effort

    def explain(
        self, masked_text: str, signals: list[Signal], lang: Lang, country: str = "IN"
    ) -> AIAnalysis | None:
        try:
            response = self._client.beta.messages.parse(
                model=self._model,
                max_tokens=2000,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": build_user_prompt(masked_text, signals, lang, country)}],
                output_format=AIAnalysis,
                output_config={"effort": self._effort},
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
            )
        except anthropic.APIConnectionError:
            log.warning("Claude: network error, using rules only")
            return None
        except anthropic.RateLimitError:
            log.warning("Claude: rate limited, using rules only")
            return None
        except anthropic.APIStatusError as e:
            log.warning("Claude: API error %s, using rules only", e.status_code)
            return None

        if response.stop_reason == "refusal" or response.parsed_output is None:
            log.warning("Claude: no usable answer (stop_reason=%s)", response.stop_reason)
            return None
        return response.parsed_output
