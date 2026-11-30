"""Mask personal data before text is sent to the LLM."""

from __future__ import annotations

import re

# Cards and Aadhaar go before phone numbers so they aren't partly masked as a phone.
_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("[EMAIL]", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b")),
    ("[UPI_ID]", re.compile(r"\b[\w.-]{2,}@[a-zA-Z]{2,}\b")),
    ("[CARD]", re.compile(r"(?<!\d)(?:\d[ -]?){13,16}(?!\d)")),
    ("[AADHAAR]", re.compile(r"(?<!\d)\d{4}[ -]?\d{4}[ -]?\d{4}(?!\d)")),
    ("[PHONE]", re.compile(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")),
]


def mask(text: str) -> str:
    for placeholder, pattern in _PATTERNS:
        text = pattern.sub(placeholder, text)
    return text
