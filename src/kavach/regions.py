"""Where to get help, by country.

The checks are the same everywhere; what changes is who you call and where you report.
Numbers and sites are official channels, listed with sources in docs/sources.txt.
Anything not listed falls back to OTHER (call your bank, report to the police).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .models import Lang, RiskTopic

Kind = Literal["call", "web", "tip"]

# Label templates. {x} is a number or site, {name} the service's name.
LABELS: dict[str, dict[str, str]] = {
    "lost_call": {
        "en": "Lost money? Call {x}",
        "hi": "पैसे गए? {x} पर कॉल करें",
        "es": "¿Perdiste dinero? Llama al {x}",
        "pt": "Perdeu dinheiro? Ligue {x}",
        "fr": "Vous avez perdu de l'argent ? Appelez le {x}",
    },
    "check_call": {
        "en": "Not sure? Call the {name} helpline {x}",
        "hi": "पक्का नहीं? {name} हेल्पलाइन {x} पर कॉल करें",
        "es": "¿No estás seguro? Llama a la línea de {name}: {x}",
        "pt": "Na dúvida? Ligue para a linha {name}: {x}",
        "fr": "Un doute ? Appelez la ligne {name} : {x}",
    },
    "recover_call": {
        "en": "Need help recovering? Call {name} {x}",
        "hi": "मदद चाहिए? {name} को {x} पर कॉल करें",
        "es": "¿Necesitas ayuda? Llama a {name}: {x}",
        "pt": "Precisa de ajuda? Ligue para {name}: {x}",
        "fr": "Besoin d'aide ? Appelez {name} : {x}",
    },
    "report_web": {
        "en": "Report it: {x}",
        "hi": "शिकायत करें: {x}",
        "es": "Denúncialo: {x}",
        "pt": "Denuncie: {x}",
        "fr": "Signalez-le : {x}",
    },
    "report_money_web": {
        "en": "Lost money online? Report it: {x}",
        "hi": "ऑनलाइन पैसे गए? शिकायत करें: {x}",
        "es": "¿Perdiste dinero en línea? Denúncialo: {x}",
        "pt": "Perdeu dinheiro online? Denuncie: {x}",
        "fr": "Argent perdu en ligne ? Signalez-le : {x}",
    },
    "forward_sms": {
        "en": "Forward the scam text to {x} (free)",
        "hi": "स्कैम SMS को {x} पर फ़ॉरवर्ड करें (मुफ़्त)",
        "es": "Reenvía el mensaje fraudulento al {x} (gratis)",
        "pt": "Encaminhe a mensagem golpista para {x} (grátis)",
        "fr": "Transférez le SMS frauduleux au {x} (gratuit)",
    },
    "chakshu": {
        "en": "Report fraud calls/SMS: Chakshu ({x})",
        "hi": "फ़्रॉड कॉल/SMS की रिपोर्ट: Chakshu ({x})",
        "es": "Denuncia llamadas/SMS fraudulentos: Chakshu ({x})",
        "pt": "Denuncie chamadas/SMS fraudulentos: Chakshu ({x})",
        "fr": "Signalez appels/SMS frauduleux : Chakshu ({x})",
    },
    "bank_tip": {
        "en": "Lost money? Call your bank right away (use the number on your card), then report it to the police.",
        "hi": "पैसे गए? तुरंत अपने बैंक को कॉल करें (कार्ड पर लिखे नंबर पर), फिर पुलिस में शिकायत करें।",
        "es": "¿Perdiste dinero? Llama a tu banco de inmediato (al número de tu tarjeta) y denúncialo a la policía.",
        "pt": "Perdeu dinheiro? Ligue já para o seu banco (número do cartão) e registre um boletim de ocorrência.",
        "fr": "Argent perdu ? Appelez votre banque tout de suite (numéro au dos de la carte), puis portez plainte.",
    },
}

_MONEY: frozenset[RiskTopic] = frozenset({"money", "credentials"})


@dataclass(frozen=True)
class Help:
    kind: Kind
    label: str  # key in LABELS
    x: str = ""
    href: str | None = None
    name: str = ""
    # Only shown when one of these is at risk; None means always.
    topics: frozenset[RiskTopic] | None = None


@dataclass(frozen=True)
class Region:
    code: str
    name: str
    flag: str
    help: tuple[Help, ...]


REGIONS: dict[str, Region] = {
    r.code: r
    for r in [
        Region("IN", "India", "🇮🇳", (
            Help("call", "lost_call", "1930", "tel:1930", topics=_MONEY),
            Help("web", "report_web", "cybercrime.gov.in", "https://cybercrime.gov.in"),
            Help("web", "chakshu", "sancharsaathi.gov.in", "https://sancharsaathi.gov.in"),
        )),
        Region("US", "United States", "🇺🇸", (
            Help("web", "report_web", "ReportFraud.ftc.gov", "https://reportfraud.ftc.gov"),
            Help("web", "report_money_web", "ic3.gov (FBI)", "https://www.ic3.gov", topics=_MONEY),
            Help("tip", "forward_sms", "7726"),
        )),
        Region("GB", "United Kingdom", "🇬🇧", (
            Help("call", "lost_call", "0300 123 2040", "tel:03001232040", topics=_MONEY),
            Help("web", "report_web", "reportfraud.police.uk", "https://www.reportfraud.police.uk"),
            Help("tip", "forward_sms", "7726"),
        )),
        Region("CA", "Canada", "🇨🇦", (
            Help("call", "lost_call", "1-888-495-8501", "tel:+18884958501", topics=_MONEY),
            Help("web", "report_web", "antifraudcentre.ca",
                 "https://antifraudcentre-centreantifraude.ca/report-signalez-eng.htm"),
            Help("tip", "forward_sms", "7726"),
        )),
        Region("AU", "Australia", "🇦🇺", (
            Help("web", "report_web", "scamwatch.gov.au", "https://www.scamwatch.gov.au/report-a-scam"),
            Help("web", "report_money_web", "ReportCyber (cyber.gov.au)", "https://www.cyber.gov.au", topics=_MONEY),
            Help("call", "recover_call", "1800 595 160", "tel:1800595160", name="IDCARE",
                 topics=frozenset({"identity", "credentials"})),
        )),
        Region("SG", "Singapore", "🇸🇬", (
            Help("call", "check_call", "1799", "tel:1799", name="ScamShield"),
            Help("web", "report_web", "scamshield.gov.sg", "https://www.scamshield.gov.sg"),
        )),
        Region("OTHER", "Other country", "🌍", (
            Help("tip", "bank_tip", topics=_MONEY),
        )),
    ]
}


def region(code: str | None) -> Region:
    return REGIONS.get((code or "").upper(), REGIONS["OTHER"])


def normalize(code: str | None) -> str:
    return region(code).code


def help_links(code: str | None, lang: Lang, topics: list[RiskTopic]) -> list[dict]:
    """Help for this country, in this language, matching what's at risk."""
    out = []
    for h in region(code).help:
        if h.topics is not None and not h.topics.intersection(topics):
            continue
        texts = LABELS[h.label]
        label = (texts.get(lang) or texts["en"]).format(x=h.x, name=h.name)
        out.append({"kind": h.kind, "label": label, "href": h.href})
    return out


def listing() -> list[dict]:
    return [{"code": r.code, "name": r.name, "flag": r.flag} for r in REGIONS.values()]
