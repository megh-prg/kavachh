"""Turn a CheckResult into the message the user reads on their phone."""

from __future__ import annotations

from .models import CheckResult, Lang, RiskTopic, Verdict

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
    "responded": {"en": "If you already responded:", "hi": "अगर आप जवाब दे चुके हैं:"},
}

# Help that matches what the scammer was after, so we don't send someone to the
# financial-fraud helpline when only their Aadhaar was asked for.
IF_RESPONDED: dict[RiskTopic, dict[Lang, str]] = {
    "credentials": {
        "en": "Shared an OTP, PIN or card details? Call your bank now to block the card/UPI, "
        "and change your passwords.",
        "hi": "OTP, PIN या कार्ड की जानकारी दे दी? तुरंत बैंक को कॉल करके कार्ड/UPI ब्लॉक करवाएँ और पासवर्ड बदलें।",
    },
    "money": {
        "en": "Already paid? Call 1930 as soon as possible (within the first hour is best) and report at "
        "cybercrime.gov.in. Reporting quickly can help stop the money.",
        "hi": "पैसे भेज दिए? जितनी जल्दी हो सके (पहले घंटे में सबसे अच्छा) 1930 पर कॉल करें और cybercrime.gov.in पर "
        "शिकायत करें। जल्दी शिकायत से पैसा रुक सकता है।",
    },
    "identity": {
        "en": "Shared Aadhaar or PAN? Lock your Aadhaar biometrics on the UIDAI website or mAadhaar app, and watch "
        "for loans or SIM cards you didn't take.",
        "hi": "आधार या PAN दे दिया? UIDAI की वेबसाइट या mAadhaar ऐप से आधार बायोमेट्रिक लॉक करें, और अपने नाम पर "
        "अनजान लोन या सिम पर नज़र रखें।",
    },
    "device": {
        "en": "Installed an app or shared your screen? Uninstall it, turn off mobile data, and call your bank.",
        "hi": "कोई ऐप डाला या स्क्रीन शेयर की? ऐप हटाएँ, मोबाइल डेटा बंद करें और बैंक को कॉल करें।",
    },
}

REPORT_LINE = {
    "en": "📵 Report the number or message: sancharsaathi.gov.in (Chakshu)",
    "hi": "📵 नंबर या मैसेज की रिपोर्ट करें: sancharsaathi.gov.in (Chakshu)",
}


def if_responded(result: CheckResult) -> list[str]:
    if result.verdict == Verdict.NO_RED_FLAGS:
        return []
    return [IF_RESPONDED[t][result.language] for t in result.risk_topics]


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

    if result.verdict != Verdict.NO_RED_FLAGS:
        steps = if_responded(result)
        if steps:
            lines += ["", LABELS["responded"][lang]]
            lines += [f"• {step}" for step in steps]
        lines += ["", REPORT_LINE[lang]]
    return "\n".join(lines)
