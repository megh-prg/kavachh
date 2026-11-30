import pytest

from kavach import rules


def ids(text: str) -> set[str]:
    return {s.id for s in rules.run(text)}


@pytest.mark.parametrize(
    "text",
    [
        "Please share the OTP you received",
        "OTP bata do jaldi",
        "Sir tell me your UPI PIN to verify",
        "कृपया ओटीपी बताएं",
    ],
)
def test_otp_request_detected(text):
    assert "otp_pin_request" in ids(text)


@pytest.mark.parametrize(
    "text",
    [
        "Your OTP is 482913. Do not share it with anyone.",
        "Never share your OTP with anyone. -HDFC Bank",
        "OTP kisi ko mat batana",
        "अपना ओटीपी किसी को न बताएं",
        "Please send your pin code for delivery",
    ],
)
def test_genuine_otp_warnings_not_flagged(text):
    assert "otp_pin_request" not in ids(text)


def test_digital_arrest():
    assert "digital_arrest" in ids("You are under digital arrest, stay on the call")
    assert "digital_arrest" in ids("आप डिजिटल अरेस्ट में हैं")


def test_authority_threat():
    assert "authority_threat" in ids("CBI has issued an arrest warrant in your name")


def test_qr_to_receive_money():
    assert "pin_to_receive" in ids("Scan this QR code to receive Rs 5000")


def test_electricity_hinglish():
    assert "electricity_cut" in ids("Aapki bijli aaj raat kat jayegi")


def test_electricity_hindi():
    assert "electricity_cut" in ids("आपका बिजली कनेक्शन कट जाएगा")


def test_parcel_hindi():
    assert "parcel_customs" in ids("आपका पार्सल कस्टम में रुका है, उसमें ड्रग्स मिले हैं")


def test_genuine_bill_has_no_threat():
    assert "electricity_cut" not in ids("Your electricity bill of Rs 1,240 is generated.")


def test_call_personal_number_needs_mobile():
    assert "call_personal_number" in ids("Call 9876543210 now")
    assert "call_personal_number" not in ids("Call 1800 1234 toll free")


def test_investment():
    assert "guaranteed_returns" in ids("Guaranteed 30% monthly return")
    assert "join_group" in ids("join our telegram group t.me/abc")


def test_task_job():
    assert "task_job" in ids("Earn Rs 5000 daily by liking YouTube videos")


def test_aadhaar_pan_request():
    assert "id_documents" in ids("Please send your aadhar card and pan card copy for verification")
    assert "id_documents" not in ids("Do not share your Aadhaar number with anyone.")
    assert ids("pan masala khana band karo") == set()
