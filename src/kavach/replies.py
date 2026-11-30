"""Turn a CheckResult into the message the user reads on their phone."""

from __future__ import annotations

from .models import CheckResult, Lang, Verdict

HEADLINES: dict[Verdict, dict[Lang, str]] = {
    Verdict.SCAM: {"en": "🔴 This is a SCAM", "hi": "🔴 यह स्कैम (ठगी) है"},
    Verdict.SUSPICIOUS: {"en": "🟠 This looks SUSPICIOUS", "hi": "🟠 यह संदिग्ध (शक वाला) है"},
    Verdict.NO_RED_FLAGS: {
        "en": "🟢 No common scam signs found",
        "hi": "🟢 ठगी के आम संकेत नहीं मिले",
    },
}

LABELS = {
    "why": {"en": "Why:", "hi": "क्यों:"},
    "what": {"en": "What to do:", "hi": "क्या करें:"},
}

FOOTER = {
    "en": (
        "⚠️ Never share your OTP or UPI PIN with anyone.\n"
        "💸 Lost money? Call 1930 right away or report at cybercrime.gov.in"
    ),
    "hi": (
        "⚠️ OTP या UPI PIN कभी किसी को न बताएं।\n"
        "💸 पैसे चले गए? तुरंत 1930 पर कॉल करें या cybercrime.gov.in पर शिकायत करें।"
    ),
}


def format_reply(result: CheckResult) -> str:
    lang = result.language
    lines = [HEADLINES[result.verdict][lang]]
    if result.scam_type and result.verdict != Verdict.NO_RED_FLAGS:
        lines.append(f"({result.scam_type})")

    if result.reasons:
        lines += ["", LABELS["why"][lang]]
        lines += [f"• {r}" for r in result.reasons]

    if result.advice:
        lines += ["", LABELS["what"][lang]]
        lines += [f"✅ {a}" for a in result.advice]

    lines += ["", FOOTER[lang]]
    return "\n".join(lines)
