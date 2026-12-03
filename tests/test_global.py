"""Countries, languages and scams outside India."""

import json
import re
import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from kavach import links, regions, rules
from kavach.api import app, get_checker
from kavach.checker import Checker
from kavach.models import Verdict
from kavach.replies import format_reply, help_links, if_responded
from kavach.scam_guide import guide_payload
from kavach.store import Store

from .test_checker import SETTINGS

client = TestClient(app)
STATIC = Path(__file__).resolve().parents[1] / "src" / "kavach" / "static"


def fired(text: str) -> set[str]:
    return {s.id for s in rules.run(text)}


# ---- help by country ----


def test_help_follows_country_and_risk():
    money = regions.help_links("US", "en", ["money"])
    assert [h["href"] for h in money] == ["https://reportfraud.ftc.gov", "https://www.ic3.gov", None]
    # IC3 is for money lost online, so it's left out when only identity is at risk.
    identity = regions.help_links("US", "en", ["identity"])
    assert "https://www.ic3.gov" not in [h["href"] for h in identity]
    # 1930 only when money or bank details are involved.
    assert "tel:1930" in [h["href"] for h in regions.help_links("IN", "hi", ["credentials"])]
    assert "tel:1930" not in [h["href"] for h in regions.help_links("IN", "hi", ["device"])]


def test_unknown_country_gets_general_advice():
    assert regions.normalize("de") == "OTHER"
    assert regions.normalize("gb") == "GB"
    (tip,) = regions.help_links("XX", "es", ["money"])
    assert tip["kind"] == "tip" and "banco" in tip["label"]


@pytest.mark.parametrize("lang", ["en", "hi", "es", "pt", "fr"])
def test_every_label_exists_in_every_language(lang):
    for code in regions.REGIONS:
        for h in regions.help_links(code, lang, ["money", "credentials", "identity", "device"]):
            assert h["label"] and "{" not in h["label"]


def test_india_keeps_1930_wording_elsewhere_gets_bank_first():
    checker = Checker(SETTINGS)
    text = "Send Rs 5000 urgently, I had an accident and I'm in hospital. Don't tell anyone."
    india = checker.check(text, "en", "IN")
    uk = checker.check(text, "en", "GB")
    assert any("1930" in s for s in if_responded(india))
    assert not any("1930" in s for s in if_responded(uk))
    assert "0300 123 2040" in format_reply(uk)
    assert help_links(checker.check("hello, see you at 5", "en", "GB")) == []


def test_check_api_takes_country_and_returns_help():
    app.dependency_overrides[get_checker] = lambda: Checker(SETTINGS)
    try:
        r = client.post("/check", json={"text": "Hi mum, this is my new number, I dropped my phone",
                                         "lang": "fr", "country": "CA"})
    finally:
        app.dependency_overrides.clear()
    assert r.status_code == 200
    data = r.json()
    assert data["country"] == "CA" and data["language"] == "fr"
    assert data["help"][0]["href"] == "tel:+18884958501"
    assert data["help"][0]["label"].startswith("Vous avez perdu")
    assert data["advice"][0].startswith("Ne répondez pas")


def test_regions_endpoint_matches_the_page():
    codes = [r["code"] for r in client.get("/api/regions").json()]
    assert codes == list(regions.REGIONS)
    js = (STATIC / "guide.js").read_text(encoding="utf-8")
    assert re.findall(r'\["([A-Z]+)", "', js) == codes


# ---- rules outside India ----


@pytest.mark.parametrize(
    ("text", "rule"),
    [
        ("E-ZPass: unpaid toll of $4.15. Pay today to avoid a late fee", "toll_unpaid"),
        ("Microsoft Security: your PC is infected with a virus", "tech_support"),
        ("Hi Mum, it's me. Lost my phone, this is my new number", "hi_mum"),
        ("Pay the fine with Apple gift cards and send the codes", "gift_card_payment"),
        ("Dime el código que te llegó por SMS", "otp_request_intl"),
        ("Me passa o código de 6 dígitos que chegou", "otp_request_intl"),
        ("Merci de nous communiquer le code reçu par SMS", "otp_request_intl"),
        ("I sent you a code by mistake, please send it to me", "otp_request_intl"),
        ("This is the IRS. A warrant has been issued for your arrest", "authority_threat"),
        ("Correios: sua encomenda está retida na alfândega", "parcel_customs"),
    ],
)
def test_international_scams(text, rule):
    assert rule in fired(text)


@pytest.mark.parametrize(
    "text",
    [
        "Your code is 123456. Never share it with anyone.",
        "Tu código es 123456. No lo compartas con nadie.",
        "Seu código é 123456. Não informe a ninguém.",
        "Votre code est 123456. Ne le communiquez jamais.",
        "Call our toll-free number to pay your balance.",
        "Thanks for the gift card, mum!",
    ],
)
def test_normal_messages_stay_quiet(text):
    assert Checker(SETTINGS).check(text, "en", "US").verdict == Verdict.NO_RED_FLAGS


# ---- links ----


@pytest.mark.parametrize("host", ["irs.gov", "www.gov.uk", "gov.uk", "service.gov.au", "canada.gc.ca", "uidai.gov.in"])
def test_real_government_sites_are_not_flagged(host):
    assert links.is_official_gov(host)
    assert not any(s.id.startswith("link_fake_gov") for s in links.check_url(f"https://{host}/x"))


@pytest.mark.parametrize("url", ["http://hmrc-gov-refund.uk.com/claim", "https://irs-gov.help/pay", "gov-uk.top/tax"])
def test_fake_government_sites_are_flagged(url):
    assert any(s.id.startswith("link_fake_gov") for s in links.run(url))


def test_global_brand_lookalikes():
    ids = {s.id.split(":")[0] for s in links.run("https://paypal-secure-login.com/verify")}
    assert "link_lookalike" in ids
    assert not links.run("https://www.paypal.com/signin")
    assert not links.run("https://www.amazon.co.uk/orders")


# ---- guide and storage ----


def test_golden_rules_depend_on_country():
    india = " ".join(guide_payload("en", "IN")["rules"])
    abroad = " ".join(guide_payload("en", "US")["rules"])
    assert "1930" in india and "UPI" in india
    assert "1930" not in abroad and "UPI" not in abroad and "gift cards" in abroad
    scams = guide_payload("en", "US")["scams"]
    assert {s["id"] for s in scams if s["everywhere"]} >= {"otp", "toll", "parcel", "remote_access"}


def test_country_is_stored_and_old_databases_get_the_column(tmp_path):
    db = tmp_path / "old.db"
    # A v0.2 database without the country column.
    con = sqlite3.connect(db)
    con.execute(
        "CREATE TABLE checks (id VARCHAR(36) PRIMARY KEY, created_at DATETIME NOT NULL, verdict VARCHAR(16) "
        "NOT NULL, score INTEGER NOT NULL, rules VARCHAR(500) NOT NULL, scam_type VARCHAR(40), source "
        "VARCHAR(16) NOT NULL, lang VARCHAR(2) NOT NULL, ai_used BOOLEAN NOT NULL, vote INTEGER)"
    )
    con.commit()
    con.close()

    store = Store(f"sqlite:///{db}")
    result = Checker(SETTINGS).check("Your E-ZPass toll is unpaid, pay now", "en", "US")
    assert store.record(result, "web", "toll")
    assert store.stats()["by_country"] == {"US": 1}


# ---- disguised words and rules found on the public dataset ----


@pytest.mark.parametrize(
    "text",
    [
        "Share your 0TP now",
        "Please send the O.T.P to verify",
        "tell me the o t p",
        "Shаre yоur OTP",  # Cyrillic а and о
        "share​ otp quickly",
    ],
)
def test_disguised_otp_requests_are_caught(text):
    assert "otp_pin_request" in fired(text)


def test_normalize_leaves_normal_text_alone():
    assert rules.normalize("Meet at 5:30 in room B12, I got 100%") == "Meet at 5:30 in room B12, I got 100%"
    assert rules.normalize("Your acc0unt is bl0cked") == "Your account is blocked"


@pytest.mark.parametrize(
    ("text", "rule"),
    [
        ("Unusual activity on your banking. Log in via http://secure-check.co", "account_alert_link"),
        ("We tried to deliver your parcel today. Reschedule here: http://track-redeliver.top", "missed_delivery"),
        ("Your 4,500 reward points expire today. Redeem now at http://points-claim.xyz", "points_expiry"),
        ("Congratulations! You have been selected to receive a cash award", "lottery_prize"),
    ],
)
def test_rules_added_from_the_public_dataset(text, rule):
    assert rule in fired(text)


# ---- fake e-challan / over-speeding messages ----


@pytest.mark.parametrize(
    "text",
    [
        "Dear vehicle owner, your vehicle was caught overspeeding. Pay fine of Rs 500 today: https://bit.ly/3xYzAbc",
        "Your vehicle MH12AB1234 has an unpaid traffic fine. Clear it now or your licence will be suspended. "
        "Visit parivahan-echallan.in",
        "mParivahan: speed limit violation recorded. Download the mParivahan app from this link to pay the penalty",
        "Aapki gaadi ka overspeed challan pending hai, abhi pay karo: http://mparivahan-pay.in",
        "आपके वाहन का ओवरस्पीडिंग का चालान कटा है, ₹500 तुरंत भरें: http://parivahan-challan.top",
    ],
)
def test_fake_challans_are_scams(text):
    assert Checker(SETTINGS).check(text, "en", "IN").verdict == Verdict.SCAM


@pytest.mark.parametrize(
    "text",
    [
        "Challan No. DL123456 for vehicle DL3CAB1234 issued for overspeeding. Pay on https://echallan.parivahan.gov.in",
        "bhai overspeed mat karna, fine lagega",
        "RTO appointment kal 11 baje hai, documents le aana",
    ],
)
def test_real_challans_and_chat_are_not_flagged(text):
    assert Checker(SETTINGS).check(text, "en", "IN").verdict == Verdict.NO_RED_FLAGS


# ---- promotional SMS from a real phone (data/real, tune half) ----


def test_no_extra_charge_is_not_a_fee_request():
    vi = ("आप Vi VoLTE की बेहतरीन सेवा का आनंद ले चुके हैं। ये सब बिना किसी अतिरिक्त शुल्क के!! "
          "अधिक जानकारी के लिए क्लिक करें https://bit.ly/Vi_VoLTE")
    assert "fee_first" not in fired(vi)
    assert "fee_first" not in fired("HD calling at no extra charge. Turn on VoLTE in settings.")
    # "Free" doesn't cancel a fee request: this is the classic free-scheme scam.
    assert "fee_first" in fired("Free laptop yojana! Register now, registration fee only Rs 99")


def test_real_promotional_sms_are_not_flagged():
    import json

    real = Path(__file__).resolve().parents[1] / "data" / "real" / "messages.jsonl"
    rows = [json.loads(line) for line in real.read_text(encoding="utf-8").splitlines()]
    promos = [r["text"] for r in rows if r["label"] == "spam" and "my phone" in r["source"]]
    assert len(promos) >= 11
    checker = Checker(SETTINGS)
    assert [t for t in promos if checker.check(t, None, "IN").verdict != Verdict.NO_RED_FLAGS] == []


def test_amzn_lookalike_but_real_amazon_short_links_are_fine():
    assert any(s.id.startswith("link_lookalike") for s in links.run("https://amzn-offer.top/claim"))
    assert not links.run("https://amzn.to/3abcd")


INDIA_ONLY = re.compile(r"\bIndia\b|1930|cybercrime\.gov\.in|Chakshu|SEBI|\bUPI\b|Aadhaar|\bKBC\b|Play Store|Kisan|₹")


@pytest.mark.parametrize("country", ["US", "GB", "OTHER"])
def test_guide_outside_india_has_no_india_only_details(country):
    data = guide_payload("en", country)
    shown = [s for s in data["scams"] if s["everywhere"]]
    parts = [" ".join([s["name"], s["how"], *s["signs"], *s["todo"]]) for s in shown]
    text = " ".join(parts + data["rules"])
    assert INDIA_ONLY.findall(text) == []


def test_guide_in_india_keeps_the_indian_details():
    text = json.dumps(guide_payload("en", "IN"), ensure_ascii=False)
    for word in ("SEBI", "cybercrime.gov.in", "KBC", "1930", "UPI"):
        assert word in text
