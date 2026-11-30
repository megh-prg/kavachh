"""Rules added for the scam guide: each should fire on typical messages and stay quiet on normal ones."""

import pytest

from kavach import rules
from kavach.scam_guide import GUIDE, guide_ids_for, guide_payload

CASES = {
    "sextortion": [
        "Maine tumhara video call record kar liya hai, paise bhejo warna viral kar dunga",
        "I have your private video, pay or I will send it to your family",
    ],
    "loan_offer": [
        "Congratulations! Your loan is approved for Rs 2,00,000. Send Aadhaar and PAN to process",
        "आपका मुद्रा लोन मंजूर हो गया है",
    ],
    "crypto_trading": ["Invest in USDT and earn 5% daily profit"],
    "withdrawal_fee": ["To withdraw your profit please pay 20% tax first"],
    "army_buyer": ["I am in Army, I want to buy your bike from OLX, I will send QR"],
    "upi_collect": ["I have sent a collect request, please accept and enter PIN to get refund"],
    "gas_kyc": ["Your LPG gas connection will be blocked today, complete KYC now"],
    "account_rental": ["Rent your bank account to us and get 10% commission on every transfer"],
    "boss_impersonation": ["Hi, this is your CEO. I am in a meeting, buy Amazon gift cards urgently"],
    "govt_scheme": ["PM Kisan 24th kist ke liye KYC karein, link: pmkisan-kyc.xyz"],
    "e_challan": ["Your vehicle has a traffic challan of Rs 500, pay now: http://echallan-pay.top"],
    "wrong_transfer": ["Maine galti se aapko 5000 bhej diye, please wapas kar do"],
}

NORMAL = [
    "Your e-challan has been issued. Pay at https://echallan.parivahan.gov.in",
    "Watch my new video, upload ho gaya",
    "Rent agreement ke liye car chahiye",
    "I bought a new car",
    "PM Kisan installment credited. Details: https://pmkisan.gov.in",
    "Please accept the meeting invite",
    "Army day parade today",
    "Your OTP is 1234. Do not share.",
]


@pytest.mark.parametrize(("rule_id", "text"), [(r, t) for r, texts in CASES.items() for t in texts])
def test_new_rule_fires(rule_id, text):
    assert rule_id in {s.id for s in rules.run(text)}


@pytest.mark.parametrize("text", NORMAL)
def test_normal_messages_stay_below_suspicious(text):
    assert sum(s.weight for s in rules.run(text)) < 3


def test_every_guide_rule_exists():
    known = {r.id for r in rules.RULES} | {"link_apk", "link_lookalike", "link_fake_gov"}
    for entry in GUIDE:
        for rule_id in entry.rules:
            assert rule_id in known, (entry.id, rule_id)


def test_guide_ids_for_signals():
    assert guide_ids_for(["otp_pin_request", "urgency", "link_lookalike:sbi-kyc.xyz"]) == ["otp", "kyc"]


@pytest.mark.parametrize("lang", ["en", "hi"])
def test_guide_payload(lang):
    payload = guide_payload(lang)
    assert len(payload["scams"]) == len(GUIDE)
    assert all(s["name"] and s["how"] and s["signs"] and s["todo"] for s in payload["scams"])
    assert len(payload["rules"]) >= 5


def test_electricity_cut_hindi_kaat():
    text = "प्रिय उपभोक्ता, आपका बिजली कनेक्शन आज रात 9:30 बजे काट दिया जाएगा। तुरंत संपर्क करें 9876543210"
    assert "electricity_cut" in {s.id for s in rules.run(text)}
