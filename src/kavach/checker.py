"""Runs the rules and link checks, scores the message and calls the explainer."""

from __future__ import annotations

import logging
import re

from . import links, privacy, regions, rules
from .classifier import TextModel, load_model
from .config import Settings, load_settings
from .explainer import Explainer, build_explainer
from .models import CheckResult, Lang, RiskTopic, Signal, Verdict
from .netlinks import LinkInspector

log = logging.getLogger(__name__)

_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
MAX_REASONS = 4

# Which rule categories / rule ids point to which risk.
TOPIC_BY_CATEGORY: dict[str, RiskTopic] = {
    "upi": "money",
    "investment": "money",
    "advance_fee": "money",
    "lottery": "money",
    "refund": "money",
    "job": "money",
    "parcel": "money",
    "utility": "money",
    "digital_arrest": "money",
    "loan": "money",
    "sextortion": "money",
    "govt_scheme": "money",
    "toll": "money",
    "gift_card": "money",
    "credentials": "credentials",
    "banking": "credentials",
    "identity": "identity",
    "remote_access": "device",
    "malware": "device",
}
TOPIC_BY_RULE: dict[str, RiskTopic] = {
    "family_emergency": "money",
    "hi_mum": "money",
    "authority_threat": "money",
    "link_apk": "device",
}
_TOPIC_ORDER: list[RiskTopic] = ["credentials", "money", "identity", "device"]


def risk_topics(signals: list[Signal], extra: list[RiskTopic] | None = None) -> list[RiskTopic]:
    found = set(extra or [])
    for s in signals:
        rule_id = s.id.split(":")[0]
        topic = TOPIC_BY_RULE.get(rule_id) or TOPIC_BY_CATEGORY.get(s.category)
        if topic:
            found.add(topic)
    return [t for t in _TOPIC_ORDER if t in found]

DEFAULT_ADVICE: dict[Verdict, dict[str, list[str]]] = {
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
        "es": [
            "No respondas, no llames, no abras el enlace y no pagues nada.",
            "Bloquea y denuncia al remitente.",
            "Para comprobarlo, usa la app, web o número oficial de ese banco o empresa.",
        ],
        "pt": [
            "Não responda, não ligue, não abra o link e não pague nada.",
            "Bloqueie e denuncie o remetente.",
            "Para conferir, use o app, site ou número oficial do banco ou empresa.",
        ],
        "fr": [
            "Ne répondez pas, n'appelez pas, n'ouvrez pas le lien et ne payez rien.",
            "Bloquez et signalez l'expéditeur.",
            "Pour vérifier, utilisez l'appli, le site ou le numéro officiel de la banque ou de l'entreprise.",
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
        "es": [
            "Todavía no hagas nada de lo que pide el mensaje.",
            "Comprueba directamente con la empresa en su app, web o número oficial.",
        ],
        "pt": [
            "Ainda não faça nada do que a mensagem pede.",
            "Confira diretamente com a empresa pelo app, site ou número oficial.",
        ],
        "fr": [
            "Ne faites encore rien de ce que demande le message.",
            "Vérifiez directement auprès de l'entreprise via son appli, son site ou son numéro officiel.",
        ],
    },
    Verdict.NO_RED_FLAGS: {
        "en": ["We found no common scam signs, but stay careful if anyone asks for money or OTP."],
        "hi": ["हमें ठगी के आम संकेत नहीं मिले, फिर भी पैसे या OTP माँगे जाएँ तो सावधान रहें।"],
        "es": ["No encontramos señales comunes de estafa, pero ten cuidado si alguien te pide dinero o un código."],
        "pt": ["Não encontramos sinais comuns de golpe, mas cuidado se alguém pedir dinheiro ou um código."],
        "fr": ["Aucun signe d'arnaque courant, mais méfiez-vous si on vous demande de l'argent ou un code."],
    },
}


def detect_language(text: str) -> Lang:
    return "hi" if _DEVANAGARI.search(text) else "en"


def _shown(signals: list[Signal], verdict: Verdict) -> list[Signal]:
    # The model is only a supporting signal: don't show "similar to scam messages" under a
    # verdict that says no red flags were found.
    if verdict == Verdict.NO_RED_FLAGS:
        return [s for s in signals if s.id != "ml_model"]
    return signals


def score_to_verdict(signals: list[Signal], settings: Settings) -> tuple[int, Verdict]:
    score = sum(s.weight for s in signals)
    if any(s.critical for s in signals) or score >= settings.scam_threshold:
        return score, Verdict.SCAM
    if score >= settings.suspicious_threshold:
        return score, Verdict.SUSPICIOUS
    return score, Verdict.NO_RED_FLAGS


class Checker:
    def __init__(
        self,
        settings: Settings | None = None,
        explainer: Explainer | None = None,
        inspector: LinkInspector | None = None,
        model: TextModel | None = None,
    ):
        self.settings = settings or load_settings()
        self.explainer = explainer
        self.inspector = inspector
        self.model = model

    @classmethod
    def from_settings(cls, settings: Settings | None = None) -> Checker:
        settings = settings or load_settings()
        inspector = LinkInspector() if settings.online_link_checks else None
        model = load_model() if settings.use_model else None
        return cls(settings=settings, explainer=build_explainer(settings), inspector=inspector, model=model)

    def check(self, text: str, lang: Lang | None = None, country: str | None = None) -> CheckResult:
        lang = lang or detect_language(text)
        country = regions.normalize(country or "IN")

        # Rules need the original text (e.g. to see a mobile number).
        signals = rules.run(text) + links.run(text)
        if self.inspector is not None:
            signals += self.inspector.run(text)
        if self.model is not None and (ml := self.model.signal(text)) is not None:
            signals.append(ml)
        signals = list({s.id: s for s in signals}.values())
        signals.sort(key=lambda s: (s.critical, s.weight), reverse=True)
        score, verdict = score_to_verdict(signals, self.settings)

        result = CheckResult(
            verdict=verdict,
            score=score,
            signals=signals,
            reasons=[s.reason(lang) for s in _shown(signals, verdict)[:MAX_REASONS]],
            advice=DEFAULT_ADVICE[verdict][lang],
            risk_topics=risk_topics(signals),
            language=lang,
            country=country,
        )

        # The LLM only sees masked text and can only make the verdict stricter.
        if self.explainer is not None:
            ai = self.explainer.explain(privacy.mask(text), signals, lang, country)
            if ai is not None:
                result.verdict = max(verdict, ai.verdict_enum)
                result.scam_type = ai.scam_type
                if ai.reasons:
                    result.reasons = ai.reasons[:MAX_REASONS]
                if ai.advice:
                    result.advice = ai.advice[:3]
                elif result.verdict != verdict:
                    result.advice = DEFAULT_ADVICE[result.verdict][lang]
                result.risk_topics = risk_topics(signals, ai.risk_topics)
                result.ai_used = True

        if result.verdict == Verdict.NO_RED_FLAGS:
            result.risk_topics = []

        # Don't log message text.
        log.info(
            "check verdict=%s score=%d signals=%s ai=%s",
            result.verdict.label, score, [s.id.split(":")[0] for s in signals], result.ai_used,
        )
        return result
