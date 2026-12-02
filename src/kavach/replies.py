"""Turn a CheckResult into the message the user reads on their phone."""

from __future__ import annotations

from . import regions
from .models import CheckResult, Lang, RiskTopic, Verdict

HEADLINES: dict[Verdict, dict[str, str]] = {
    Verdict.SCAM: {
        "en": "🔴 This is a SCAM",
        "hi": "🔴 यह स्कैम (ठगी) है",
        "es": "🔴 Esto es una ESTAFA",
        "pt": "🔴 Isto é um GOLPE",
        "fr": "🔴 C'est une ARNAQUE",
    },
    Verdict.SUSPICIOUS: {
        "en": "🟠 This looks SUSPICIOUS",
        "hi": "🟠 यह संदिग्ध (शक वाला) है",
        "es": "🟠 Esto parece SOSPECHOSO",
        "pt": "🟠 Isto parece SUSPEITO",
        "fr": "🟠 Ceci semble SUSPECT",
    },
    Verdict.NO_RED_FLAGS: {
        "en": "🟢 No common scam signs found",
        "hi": "🟢 ठगी के आम संकेत नहीं मिले",
        "es": "🟢 No se encontraron señales comunes de estafa",
        "pt": "🟢 Nenhum sinal comum de golpe encontrado",
        "fr": "🟢 Aucun signe d'arnaque courant trouvé",
    },
}

LABELS: dict[str, dict[str, str]] = {
    "why": {"en": "Why:", "hi": "क्यों:", "es": "Por qué:", "pt": "Por quê:", "fr": "Pourquoi :"},
    "what": {"en": "What to do:", "hi": "क्या करें:", "es": "Qué hacer:", "pt": "O que fazer:", "fr": "Que faire :"},
    "responded": {
        "en": "If you already responded:",
        "hi": "अगर आप जवाब दे चुके हैं:",
        "es": "Si ya respondiste:",
        "pt": "Se você já respondeu:",
        "fr": "Si vous avez déjà répondu :",
    },
    "help": {"en": "Get help:", "hi": "मदद:", "es": "Ayuda:", "pt": "Ajuda:", "fr": "Aide :"},
}

# Help that matches what the scammer was after, so we don't send someone to the
# financial-fraud helpline when only their ID was asked for.
# India has its own wording (1930, UPI, Aadhaar); everywhere else gets the general version.
IF_RESPONDED_IN: dict[RiskTopic, dict[str, str]] = {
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

IF_RESPONDED: dict[RiskTopic, dict[str, str]] = {
    "credentials": {
        "en": "Shared a code, PIN, password or card details? Call your bank now to block the card, "
        "and change your passwords.",
        "hi": "कोड, PIN, पासवर्ड या कार्ड की जानकारी दे दी? तुरंत बैंक को कॉल करके कार्ड ब्लॉक करवाएँ और पासवर्ड बदलें।",
        "es": "¿Compartiste un código, PIN, contraseña o datos de tarjeta? Llama ya a tu banco para bloquear la "
        "tarjeta y cambia tus contraseñas.",
        "pt": "Passou um código, PIN, senha ou dados do cartão? Ligue já para o banco para bloquear o cartão e "
        "troque suas senhas.",
        "fr": "Vous avez donné un code, un PIN, un mot de passe ou votre carte ? Appelez votre banque pour bloquer "
        "la carte et changez vos mots de passe.",
    },
    "money": {
        "en": "Already paid? Call your bank right away and ask them to stop or recall the payment. "
        "The sooner, the better the chance. Then report it (see below).",
        "hi": "पैसे भेज दिए? तुरंत बैंक को कॉल करके भुगतान रोकने को कहें। जितनी जल्दी, उतना अच्छा। फिर शिकायत करें (नीचे देखें)।",
        "es": "¿Ya pagaste? Llama a tu banco de inmediato y pide que detengan o reviertan el pago. Cuanto antes, "
        "mejor. Luego denúncialo (ver abajo).",
        "pt": "Já pagou? Ligue imediatamente para o banco e peça para bloquear ou estornar o pagamento. Quanto antes, "
        "melhor. Depois denuncie (veja abaixo).",
        "fr": "Déjà payé ? Appelez votre banque tout de suite pour bloquer ou annuler le paiement. Plus vite c'est "
        "fait, mieux c'est. Puis signalez-le (voir ci-dessous).",
    },
    "identity": {
        "en": "Shared ID documents or personal details? Watch for accounts, loans or SIM cards you didn't open, "
        "and ask about a credit freeze.",
        "hi": "पहचान पत्र या निजी जानकारी दे दी? अपने नाम पर अनजान खाते, लोन या सिम पर नज़र रखें।",
        "es": "¿Compartiste documentos de identidad o datos personales? Vigila cuentas, préstamos o líneas que no "
        "abriste y pregunta por congelar tu crédito.",
        "pt": "Passou documentos ou dados pessoais? Fique atento a contas, empréstimos ou chips que você não abriu.",
        "fr": "Vous avez donné des pièces d'identité ou des données personnelles ? Surveillez les comptes, crédits "
        "ou lignes que vous n'avez pas ouverts.",
    },
    "device": {
        "en": "Installed an app or shared your screen? Uninstall it, disconnect from the internet, and call your bank.",
        "hi": "कोई ऐप डाला या स्क्रीन शेयर की? ऐप हटाएँ, इंटरनेट बंद करें और बैंक को कॉल करें।",
        "es": "¿Instalaste una app o compartiste tu pantalla? Desinstálala, desconéctate de internet y llama "
        "a tu banco.",
        "pt": "Instalou um app ou compartilhou a tela? Desinstale, desligue a internet e ligue para o banco.",
        "fr": "Vous avez installé une appli ou partagé votre écran ? Désinstallez-la, coupez internet et appelez "
        "votre banque.",
    },
}


def _pick(texts: dict[str, str], lang: Lang) -> str:
    return texts.get(lang) or texts["en"]


def if_responded(result: CheckResult) -> list[str]:
    if result.verdict == Verdict.NO_RED_FLAGS:
        return []
    table = IF_RESPONDED_IN if result.country == "IN" else IF_RESPONDED
    return [_pick(table[t], result.language) for t in result.risk_topics]


def help_links(result: CheckResult) -> list[dict]:
    if result.verdict == Verdict.NO_RED_FLAGS:
        return []
    return regions.help_links(result.country, result.language, result.risk_topics)


def format_reply(result: CheckResult) -> str:
    lang = result.language
    lines = [_pick(HEADLINES[result.verdict], lang)]
    if result.scam_type and result.verdict != Verdict.NO_RED_FLAGS:
        lines.append(f"({result.scam_type})")

    if result.reasons:
        lines += ["", _pick(LABELS["why"], lang)]
        lines += [f"• {r}" for r in result.reasons]

    if result.advice:
        lines += ["", _pick(LABELS["what"], lang)]
        lines += [f"✅ {a}" for a in result.advice]

    if result.verdict != Verdict.NO_RED_FLAGS:
        steps = if_responded(result)
        if steps:
            lines += ["", _pick(LABELS["responded"], lang)]
            lines += [f"• {step}" for step in steps]
        links = help_links(result)
        if links:
            lines += ["", _pick(LABELS["help"], lang)]
            lines += [f"• {h['label']}" for h in links]
    return "\n".join(lines)
