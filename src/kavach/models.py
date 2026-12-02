"""Data models."""

from __future__ import annotations

from enum import IntEnum
from typing import Literal

from pydantic import BaseModel, Field

# Languages the app answers in. Rule reasons exist in en and hi; for other languages the
# LLM writes the explanation, and without it the reasons fall back to English.
Lang = Literal["en", "hi", "es", "pt", "fr"]
LANGS: tuple[str, ...] = ("en", "hi", "es", "pt", "fr")


class Verdict(IntEnum):
    """Ordered by risk so that max() gives the stricter verdict. There is no SAFE."""

    NO_RED_FLAGS = 0
    SUSPICIOUS = 1
    SCAM = 2

    @property
    def label(self) -> str:
        return self.name


class Signal(BaseModel):
    id: str
    category: str
    weight: int
    critical: bool = False
    reason_en: str
    reason_hi: str

    def reason(self, lang: Lang) -> str:
        return self.reason_hi if lang == "hi" else self.reason_en


# What the scammer is after. Decides which "if you already responded" steps to show.
RiskTopic = Literal["money", "credentials", "identity", "device"]


class CheckResult(BaseModel):
    verdict: Verdict
    score: int
    signals: list[Signal] = Field(default_factory=list)
    reasons: list[str] = Field(default_factory=list)
    advice: list[str] = Field(default_factory=list)
    scam_type: str | None = None
    risk_topics: list[RiskTopic] = Field(default_factory=list)
    language: Lang = "en"
    # ISO country code; decides which helplines and reporting sites are shown.
    country: str = "IN"
    ai_used: bool = False
