from kavach.checker import Checker, detect_language
from kavach.config import Settings
from kavach.explainer import AIAnalysis
from kavach.models import Verdict
from kavach.replies import format_reply

SETTINGS = Settings(
    telegram_bot_token=None,
    ai_provider="none",
    groq_api_key=None,
    groq_model="test",
    anthropic_api_key=None,
    claude_model="test",
    claude_effort="low",
    ai_timeout_seconds=1,
    scam_threshold=6,
    suspicious_threshold=3,
)

ELECTRICITY_SCAM = (
    "Dear customer your electricity connection will be disconnected tonight. "
    "Call officer 9876543210 immediately."
)


class FakeExplainer:
    """Records what it was sent and returns a fixed answer."""

    def __init__(self, answer: AIAnalysis | None):
        self.answer = answer
        self.seen_text: str | None = None

    def explain(self, masked_text, signals, lang, country="IN"):
        self.seen_text = masked_text
        return self.answer


def test_rules_only_scam():
    result = Checker(SETTINGS).check(ELECTRICITY_SCAM)
    assert result.verdict == Verdict.SCAM
    assert result.score >= 6
    assert not result.ai_used
    assert result.reasons


def test_genuine_message_has_no_red_flags():
    result = Checker(SETTINGS).check("Hi, are we still meeting at 6 for dinner?")
    assert result.verdict == Verdict.NO_RED_FLAGS


def test_critical_rule_alone_is_scam():
    result = Checker(SETTINGS).check("Please share the OTP you received")
    assert result.verdict == Verdict.SCAM


def test_ai_cannot_lower_the_verdict():
    fake = FakeExplainer(AIAnalysis(verdict="NO_RED_FLAGS", reasons=["looks fine"]))
    result = Checker(SETTINGS, explainer=fake).check(ELECTRICITY_SCAM)
    assert result.verdict == Verdict.SCAM
    assert result.ai_used


def test_ai_can_raise_the_verdict():
    fake = FakeExplainer(AIAnalysis(verdict="SCAM", scam_type="new scam", reasons=["odd"]))
    result = Checker(SETTINGS, explainer=fake).check("Hello, please reply quickly about the gift")
    assert result.verdict == Verdict.SCAM
    assert result.scam_type == "new scam"


def test_ai_only_sees_masked_text():
    fake = FakeExplainer(AIAnalysis(verdict="SCAM"))
    Checker(SETTINGS, explainer=fake).check(ELECTRICITY_SCAM)
    assert "9876543210" not in fake.seen_text
    assert "[PHONE]" in fake.seen_text


def test_ai_failure_falls_back_to_rules():
    result = Checker(SETTINGS, explainer=FakeExplainer(None)).check(ELECTRICITY_SCAM)
    assert result.verdict == Verdict.SCAM
    assert not result.ai_used


def test_language_detection_and_hindi_reply():
    assert detect_language("आपका बिजली कनेक्शन कट जाएगा") == "hi"
    assert detect_language("bijli kat jayegi") == "en"
    result = Checker(SETTINGS).check("आपका बिजली कनेक्शन आज रात कट जाएगा, तुरंत कॉल करें 9876543210")
    reply = format_reply(result)
    assert "स्कैम" in reply
    assert "1930" in reply


def test_reply_never_says_safe():
    reply = format_reply(Checker(SETTINGS).check("See you tomorrow"))
    assert "safe" not in reply.lower()


def test_aadhaar_request_gets_identity_help_not_1930():
    result = Checker(SETTINGS).check("Ek aadmi ne call karke mera aadhar aur pan number maanga hai")
    assert result.verdict >= Verdict.SUSPICIOUS
    assert result.risk_topics == ["identity"]
    reply = format_reply(result)
    assert "1930" not in reply
    assert "Aadhaar" in reply


def test_otp_request_gets_bank_help():
    result = Checker(SETTINGS).check("Please share the OTP you received")
    assert "credentials" in result.risk_topics
    assert "block the card" in format_reply(result)


def test_ai_risk_topics_are_added():
    fake = FakeExplainer(AIAnalysis(verdict="SCAM", risk_topics=["device"]))
    result = Checker(SETTINGS, explainer=fake).check("Hello, please do what I said")
    assert result.risk_topics == ["device"]


def test_no_red_flags_has_no_report_section():
    result = Checker(SETTINGS).check("Kal shaam 6 baje milte hain")
    assert result.risk_topics == []
    assert "sancharsaathi" not in format_reply(result)
