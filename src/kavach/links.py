"""URL extraction and offline domain checks."""

from __future__ import annotations

import re
from urllib.parse import urlsplit

from .models import Signal

_TLDS = (
    "com|in|net|org|info|xyz|top|click|live|shop|online|site|icu|buzz|cfd|sbs|rest|monster"
    "|cyou|vip|win|bid|loan|work|link|app|io|co|me|ly|gl|gd|to|sbi|bank|gov|nic|biz|club"
    "|uk|ca|au|sg|br|mx|es|fr|de|ae|ph|ng|ke|za|mil"
)
_URL_RE = re.compile(
    rf"(?i)\b(?:https?://[^\s<>\"']+|www\.[^\s<>\"']+"
    rf"|(?:[a-z0-9-]+\.)+(?:{_TLDS})\b(?:/[^\s<>\"']*)?)"
)

SHORTENERS = {
    "bit.ly", "tinyurl.com", "cutt.ly", "is.gd", "t.ly", "rb.gy", "shorturl.at", "tiny.cc",
    "ow.ly", "goo.gl", "rebrand.ly", "bl.ink", "s.id", "v.gd", "shorturl.gg",
}
CHEAP_TLDS = {
    "xyz", "top", "click", "icu", "buzz", "cfd", "sbs", "rest", "monster", "cyou", "vip",
    "win", "bid", "loan", "work", "live", "shop", "club",
}

# keyword -> (display name, official domains). A host containing the keyword that
# isn't one of these domains or a subdomain of one is flagged as a lookalike.
OFFICIAL_DOMAINS: dict[str, tuple[str, list[str]]] = {
    "sbi": ("SBI", ["sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "sbicard.com", "yonosbi.com"]),
    "hdfc": ("HDFC Bank", ["hdfcbank.com", "hdfc.bank.in", "hdfc.com"]),
    "icici": ("ICICI Bank", ["icicibank.com", "icici.bank.in"]),
    "axisbank": ("Axis Bank", ["axisbank.com", "axis.bank.in"]),
    "kotak": ("Kotak Bank", ["kotak.com", "kotak.bank.in"]),
    "paytm": ("Paytm", ["paytm.com", "paytmbank.com"]),
    "phonepe": ("PhonePe", ["phonepe.com"]),
    "amazon": ("Amazon", [
        "amazon.in", "amazon.com", "amazon.co.uk", "amazon.ca", "amazon.com.au", "amazon.de", "amazon.fr",
        "amazon.es", "amazon.it", "amazon.com.br", "amazon.com.mx", "amazon.sg", "amazon.ae", "amazon.co.jp",
        "amazonaws.com",
    ]),
    "amzn": ("Amazon", ["amzn.to", "amzn.in", "amzn.eu", "amzn.asia", "amazon.com", "amazon.in"]),
    "paypal": ("PayPal", ["paypal.com", "paypal.me"]),
    "apple": ("Apple", ["apple.com", "icloud.com"]),
    "icloud": ("Apple iCloud", ["icloud.com", "apple.com"]),
    "microsoft": ("Microsoft", ["microsoft.com", "live.com", "office.com", "microsoftonline.com"]),
    "netflix": ("Netflix", ["netflix.com"]),
    "whatsapp": ("WhatsApp", ["whatsapp.com", "whatsapp.net"]),
    "facebook": ("Facebook", ["facebook.com", "fb.com"]),
    "instagram": ("Instagram", ["instagram.com"]),
    "usps": ("USPS", ["usps.com", "usps.gov"]),
    "royalmail": ("Royal Mail", ["royalmail.com"]),
    "fedex": ("FedEx", ["fedex.com"]),
    "dhl": ("DHL", ["dhl.com", "dhl.de", "dhl.co.uk", "dhl.fr", "dhl.es"]),
    "canadapost": ("Canada Post", ["canadapost.ca", "canadapost-postescanada.ca"]),
    "auspost": ("Australia Post", ["auspost.com.au"]),
    "correios": ("Correios", ["correios.com.br"]),
    "wellsfargo": ("Wells Fargo", ["wellsfargo.com"]),
    "bankofamerica": ("Bank of America", ["bankofamerica.com"]),
    "hsbc": ("HSBC", ["hsbc.com", "hsbc.co.uk", "hsbc.co.in", "hsbc.ca", "hsbc.com.au", "hsbc.com.sg"]),
    "barclays": ("Barclays", ["barclays.co.uk", "barclays.com", "barclays.in"]),
    "coinbase": ("Coinbase", ["coinbase.com"]),
    "binance": ("Binance", ["binance.com"]),
    "flipkart": ("Flipkart", ["flipkart.com"]),
    "irctc": ("IRCTC", ["irctc.co.in"]),
    "indiapost": ("India Post", ["indiapost.gov.in"]),
    "uidai": ("UIDAI / Aadhaar", ["uidai.gov.in"]),
    "aadhaar": ("UIDAI / Aadhaar", ["uidai.gov.in"]),
    "incometax": ("Income Tax Department", ["incometax.gov.in"]),
    "epfo": ("EPFO", ["epfindia.gov.in"]),
    "parivahan": ("Parivahan / e-Challan", ["parivahan.gov.in"]),
    "echallan": ("Parivahan / e-Challan", ["parivahan.gov.in"]),
    "npci": ("NPCI", ["npci.org.in"]),
}


def extract_urls(text: str) -> list[str]:
    urls = []
    for m in _URL_RE.finditer(text):
        url = m.group(0).rstrip(".,);:!?'\"")
        if url not in urls:
            urls.append(url)
    return urls


def _host(url: str) -> tuple[str, str, str]:
    has_scheme = re.match(r"(?i)https?://", url) is not None
    parts = urlsplit(url if has_scheme else "http://" + url)
    host = (parts.hostname or "").lower()
    if host.startswith("www."):
        host = host[4:]
    return (parts.scheme.lower() if has_scheme else ""), host, parts.path.lower()


def _is_under(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


# Government domains that only governments can register: .gov (US), .gov.<country> (.gov.in,
# .gov.uk, .gov.au, .gov.sg, .gov.br, ...), .gob.<country>, .gouv.fr, .gc.ca, .nic.in, .mil.
_OFFICIAL_GOV = re.compile(r"\.(gov|mil)$|(^|\.)(gov|gob|gouv|govt)\.[a-z]{2}$|(^|\.)nic\.in$|(^|\.)gc\.ca$")


def is_official_gov(host: str) -> bool:
    return _OFFICIAL_GOV.search(host) is not None


def _signal(id_: str, weight: int, en: str, hi: str) -> Signal:
    return Signal(id=id_, category="link", weight=weight, reason_en=en, reason_hi=hi)


def check_url(url: str) -> list[Signal]:
    scheme, host, path = _host(url)
    if not host:
        return []
    out: list[Signal] = []

    for keyword, (brand, official) in OFFICIAL_DOMAINS.items():
        if keyword in host and not any(_is_under(host, d) for d in official):
            out.append(_signal(
                f"link_lookalike:{host}", 5,
                f"The link '{host}' uses the name {brand} but is NOT an official {brand} website.",
                f"लिंक '{host}' में {brand} का नाम है, लेकिन यह {brand} की असली वेबसाइट नहीं है।",
            ))
            break

    if re.search(r"(^|[.-])(govt?|gob|gouv)([.-]|$)", host) and not is_official_gov(host):
        out.append(_signal(
            f"link_fake_gov:{host}", 5,
            f"The link '{host}' pretends to be a government site. Real government sites end in an "
            "official ending like .gov.in, .nic.in, .gov or .gov.uk.",
            f"लिंक '{host}' सरकारी होने का दिखावा करता है। असली सरकारी साइट .gov.in या .nic.in पर खत्म होती है।",
        ))

    if path.endswith(".apk"):
        out.append(_signal(
            f"link_apk:{host}", 5,
            "The link downloads an app file (.apk) directly. Fake apps steal OTPs and bank details.",
            "यह लिंक सीधे ऐप फ़ाइल (.apk) डाउनलोड करता है। नकली ऐप OTP और बैंक जानकारी चुराते हैं।",
        ))

    if re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", host):
        out.append(_signal(
            f"link_ip:{host}", 4,
            "The link uses a raw number address instead of a website name. Real companies don't.",
            "लिंक में वेबसाइट के नाम की जगह सिर्फ़ नंबर हैं। असली कंपनियाँ ऐसा नहीं करतीं।",
        ))

    if "xn--" in host:
        out.append(_signal(
            f"link_punycode:{host}", 4,
            "The link uses look-alike letters to copy a real website's name.",
            "लिंक में असली वेबसाइट जैसे दिखने वाले नकली अक्षर हैं।",
        ))

    if host in SHORTENERS:
        out.append(_signal(
            f"link_shortener:{host}", 2,
            "The link is shortened, which hides where it really goes.",
            "लिंक छोटा (short) किया गया है, जिससे असली पता छुप जाता है।",
        ))

    tld = host.rsplit(".", 1)[-1]
    if tld in CHEAP_TLDS:
        out.append(_signal(
            f"link_cheap_tld:{host}", 2,
            f"The link ends in '.{tld}', a cheap domain often used by scam sites.",
            f"लिंक '.{tld}' पर खत्म होता है, जो अक्सर ठगी वाली साइटों में होता है।",
        ))

    if scheme == "http":
        out.append(_signal(
            f"link_no_https:{host}", 1,
            "The link is not secure (http, not https).",
            "लिंक सुरक्षित नहीं है (https नहीं है)।",
        ))

    return out


def run(text: str) -> list[Signal]:
    signals: list[Signal] = []
    seen: set[str] = set()
    for url in extract_urls(text):
        for s in check_url(url):
            if s.id not in seen:
                seen.add(s.id)
                signals.append(s)
    return signals
