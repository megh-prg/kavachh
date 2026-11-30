"""Runs the rules and link checks, scores the message and calls the explainer."""

from __future__ import annotations

import logging
import re

from . import links, privacy, rules
from .config import Settings, load_settings
from .explainer import Explainer, build_explainer
from .models import CheckResult, Lang, Signal, Verdict

log = logging.getLogger(__name__)

_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
MAX_REASONS = 4

DEFAULT_ADVICE: dict[Verdict, dict[Lang, list[str]]] = {
    Verdict.SCAM: {
        "en": [
            "Do not reply, call, click the link or pay anything.",
            "Block and report the sender.",
            "To check, use the official app, website or number of that bank/company.",
        ],
        "hi": [
            "जवाब न दें, कॉल न करें, लिंक न खोलें और कोई पैसा न भेजें।",
            "भेजने वाले को ब्लॉक और रिपोर्ट करें।",
            "जाँच करनी हो तो उस बैंक/कंपनी के आधिकारिक ऐप, वेबसाइट या नंबर का ही इस्तेमाल करें।",
        ],
    },
    Verdict.SUSPICIOUS: {
        "en": [
            "Don't act on this message yet.",
            "Check directly with the company using its official app, website or number.",
        ],
        "hi": [
            "अभी इस मैसेज के कहने पर कुछ न करें।",
            "कंपनी के आधिकारिक ऐप, वेबसाइट या नंबर से खुद जाँच करें।",
        ],
    },
    Verdict.NO_RED_FLAGS: {
        "en": ["We found no common scam signs, but stay careful if anyone asks for money or OTP."],
        "hi": ["हमें ठगी के आम संकेत नहीं मिले, फिर भी पैसे या OTP माँगे जाएँ तो सावधान रहें।"],
    },
}


def detect_language(text: str) -> Lang:
    return "hi" if _DEVANAGARI.search(text) else "en"


def score_to_verdict(signals: list[Signal], settings: Settings) -> tuple[int, Verdict]:
    score = sum(s.weight for s in signals)
    if any(s.critical for s in signals) or score >= settings.scam_threshold:
        return score, Verdict.SCAM
    if score >= settings.suspicious_threshold:
        return score, Verdict.SUSPICIOUS
    return score, Verdict.NO_RED_FLAGS


class Checker:
    def __init__(self, settings: Settings | None = None, explainer: Explainer | None = None):
        self.settings = settings or load_settings()
        self.explainer = explainer

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> Checker:
        settings = settings or load_settings()
        return cls(settings=settings, explainer=build_explainer(settings))

    def check(self, text: str, lang: Lang | None = None) -> CheckResult:
        lang = lang or detect_language(text)

        # Rules need the original text (e.g. to see a mobile number).
        signals = rules.run(text) + links.run(text)
        signals.sort(key=lambda s: (s.critical, s.weight), reverse=True)
        score, verdict = score_to_verdict(signals, self.settings)

        result = CheckResult(
            verdict=verdict,
            score=score,
            signals=signals,
            reasons=[s.reason(lang) for s in signals[:MAX_REASONS]],
            advice=DEFAULT_ADVICE[verdict][lang],
            language=lang,
        )

        # The LLM only sees masked text and can only make the verdict stricter.
        if self.explainer is not None:
            ai = self.explainer.explain(privacy.mask(text), signals, lang)
            if ai is not None:
                result.verdict = max(verdict, ai.verdict_enum)
                result.scam_type = ai.scam_type
                if ai.reasons:
                    result.reasons = ai.reasons[:MAX_REASONS]
                if ai.advice:
                    result.advice = ai.advice[:3]
                elif result.verdict != verdict:
                    result.advice = DEFAULT_ADVICE[result.verdict][lang]
                result.ai_used = True

        # Don't log message text.
        log.info(
            "check verdict=%s score=%d signals=%s ai=%s",
            result.verdict.label, score, [s.id.split(":")[0] for s in signals], result.ai_used,
        )
        return result
