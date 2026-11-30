"""Speech-to-text with Groq's Whisper (free tier)."""

from __future__ import annotations

import logging
from typing import Any

import groq

from .models import Lang

log = logging.getLogger(__name__)

MAX_AUDIO_BYTES = 10 * 1024 * 1024


class TranscriptionError(Exception):
    pass


class Transcriber:
    def __init__(self, api_key: str, model: str, timeout: float = 30.0, client: Any = None):
        self._client = client or groq.Groq(api_key=api_key, timeout=timeout, max_retries=1)
        self._model = model

    def transcribe(self, audio: bytes, filename: str, lang: Lang | None = None) -> str:
        if not audio:
            raise TranscriptionError("empty audio")
        if len(audio) > MAX_AUDIO_BYTES:
            raise TranscriptionError("audio too large")
        try:
            result = self._client.audio.transcriptions.create(
                model=self._model,
                file=(filename, audio),
                # Without a language hint Whisper sometimes writes Hindi speech in Urdu script.
                language=lang or "hi",
                response_format="json",
                temperature=0.0,
            )
        except groq.RateLimitError as e:
            log.warning("Whisper: free-tier limit reached")
            raise TranscriptionError("busy, try again in a minute") from e
        except groq.APIError as e:
            log.warning("Whisper: API error (%s)", type(e).__name__)
            raise TranscriptionError("could not transcribe") from e
        return (getattr(result, "text", "") or "").strip()
