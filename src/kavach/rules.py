"""Scam pattern rules.

A rule fires when every pattern in `match` is found and none in `unless` is.
Hindi words are matched without \b, since \b doesn't handle Devanagari vowel signs.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .models import Signal

PHONE = r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)"


@dataclass(frozen=True)
class Rule:
    id: str
    category: str
    weight: int
    match: list[str]
    reason_en: str
    reason_hi: str
    unless: list[str] = field(default_factory=list)
    critical: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "_match", [re.compile(p, re.IGNORECASE) for p in self.match])
        object.__setattr__(self, "_unless", [re.compile(p, re.IGNORECASE) for p in self.unless])

    def fires(self, text: str) -> bool:
        if any(p.search(text) for p in self._unless):  # type: ignore[attr-defined]
            return False
        return all(p.search(text) for p in self._match)  # type: ignore[attr-defined]

    def to_signal(self) -> Signal:
        return Signal(
            id=self.id,
            category=self.category,
            weight=self.weight,
            critical=self.critical,
            reason_en=self.reason_en,
            reason_hi=self.reason_hi,
        )


RULES: list[Rule] = [
    # critical
    Rule(
        id="otp_pin_request",
        category="credentials",
        weight=10,
        critical=True,
        match=[
            r"(share|send|tell|give|provide|forward|read out|batao|bataiye|bataye|bata do|bhejo"
            r"|bhej do|de do|बताएं|बताइए|बता दो|भेजें|भेज दो)\W+(?:\w+\W+){0,4}"
            r"(otp|o\.t\.p|upi pin|atm pin|pin\b(?!\s*code)|cvv|password|ओटीपी|पिन)"
            r"|(otp|ओटीपी|upi pin|cvv)\W+(?:\w+\W+){0,2}(batao|bata do|bhejo|bhej do|de do"
            r"|share karo|send karo|बताएं|बता दो|भेज)"
        ],
        unless=[
            r"(do not|don't|dont|never|not to)\s+(?:\w+\s+){0,3}(share|disclose|tell|give)",
            r"(kabhi|kisi ko)\s+(?:\w+\s+){0,3}(mat|na|nahi)",
            r"(किसी को|कभी)\s*(?:\S+\s+){0,3}(न|मत|नहीं)",
        ],
        reason_en="Asks for your OTP / PIN / CVV. No bank, company or officer ever asks for these.",
        reason_hi="आपसे OTP / PIN / CVV माँगा जा रहा है। कोई बैंक या अधिकारी कभी यह नहीं माँगता।",
    ),
    Rule(
        id="digital_arrest",
        category="digital_arrest",
        weight=10,
        critical=True,
        match=[r"digital\s*arrest|डिजिटल\s*अरेस्ट|डिजिटल\s*गिरफ्तारी"],
        reason_en='"Digital arrest" does not exist in Indian law. Police never arrest anyone on a '
        "video call.",
        reason_hi='"डिजिटल अरेस्ट" जैसा कोई कानून नहीं है। पुलिस वीडियो कॉल पर गिरफ्तार नहीं करती।',
    ),
    Rule(
        id="pin_to_receive",
        category="upi",
        weight=10,
        critical=True,
        match=[
            r"(scan|enter|daal|dalo|डालें|स्कैन)\W+(?:\w+\W+){0,4}(qr|pin|क्यूआर|पिन)",
            r"receive|recieve|get (the )?(money|amount|payment|refund|prize)|credit|refund"
            r"|cashback|prize|milenge|aayenge|प्राप्त|मिलेंगे|मिलेगा",
        ],
        reason_en="Says to scan a QR code or enter your PIN to RECEIVE money. A UPI PIN is only ever "
        "used to SEND money.",
        reason_hi="पैसे पाने के लिए QR स्कैन या PIN डालने को कहा गया है। PIN सिर्फ़ पैसे भेजने के लिए होता है।",
    ),
    Rule(
        id="authority_threat",
        category="impersonation",
        weight=6,
        match=[
            r"\b(cbi|crime branch|narcotics|ncb|customs officer|enforcement directorate|cyber cell"
            r"|mumbai police|delhi police|police officer|ips officer)\b|पुलिस|सीबीआई",
            r"arrest|warrant|\bfir\b|money laundering|case (is )?(registered|filed)|video call"
            r"|skype|गिरफ्तार|वारंट",
        ],
        reason_en="Someone claims to be police / CBI / customs and threatens arrest. Real officers "
        "send written notices, they do not threaten you on calls or chats.",
        reason_hi="कोई पुलिस / CBI / कस्टम बनकर गिरफ्तारी की धमकी दे रहा है। असली अधिकारी फ़ोन पर धमकी नहीं देते।",
    ),
    Rule(
        id="remote_access_app",
        category="remote_access",
        weight=5,
        match=[
            r"anydesk|any desk|teamviewer|team viewer|quick ?support|rustdesk|airdroid"
            r"|screen ?shar(e|ing)"
        ],
        reason_en="Asks you to install a screen-sharing app (AnyDesk, TeamViewer…). This lets "
        "a stranger control your phone and your bank apps.",
        reason_hi="स्क्रीन-शेयर ऐप (AnyDesk, TeamViewer) डालने को कहा गया है। इससे कोई आपका फ़ोन चला सकता है।",
    ),
    Rule(
        id="apk_download",
        category="malware",
        weight=5,
        match=[r"\bapk\b|download (this|the|our|given) app|app download kar|ऐप डाउनलोड"],
        reason_en="Asks you to install an app file (APK) from a link. Fake apps steal OTPs and "
        "bank details. Install apps only from the Play Store.",
        reason_hi="लिंक से ऐप (APK) डालने को कहा गया है। नकली ऐप OTP और बैंक जानकारी चुराते हैं।",
    ),
    Rule(
        id="electricity_cut",
        category="utility",
        weight=4,
        match=[
            r"electricity|electric bill|bijli|बिजली|power supply|light bill",
            r"disconnect|\bcut\b|\bkat|कट|\bband\b|बंद|suspend",
        ],
        reason_en="Threatens to cut your electricity. Electricity boards don't send such messages "
        "asking you to call a personal number.",
        reason_hi="बिजली काटने की धमकी दी गई है। बिजली विभाग ऐसे मैसेज भेजकर निजी नंबर पर कॉल नहीं करवाता।",
    ),
    Rule(
        id="parcel_customs",
        category="parcel",
        weight=4,
        match=[
            r"parcel|courier|package|fedex|dhl|blue ?dart|india post|पार्सल|कूरियर",
            r"held|seized|stuck|customs|drugs|illegal|contraband|address (is )?(incomplete|wrong)"
            r"|re-?deliver|undeliver|रोका|रुका|जब्त|ज़ब्त|कस्टम|ड्रग्स|अवैध",
        ],
        reason_en="Claims a parcel is stuck or seized. This is a common scam to scare you or make "
        "you pay a fake fee.",
        reason_hi="पार्सल रुकने या ज़ब्त होने की बात है। यह डराकर पैसे लेने का आम तरीका है।",
    ),
    Rule(
        id="guaranteed_returns",
        category="investment",
        weight=4,
        match=[
            r"guaranteed (return|profit|income)|assured (return|profit)|double (your|the) money"
            r"|money double|paisa double|paise double|\d+\s?%\s*(daily |weekly |monthly )?"
            r"(return|profit)|daily profit|risk[- ]free (return|profit|trading)|ipo allotment"
            r"|vip (stock|trading)|stock tips|trading tips|गारंटीड|दोगुना"
        ],
        reason_en="Promises guaranteed or very high returns. No real investment is guaranteed. "
        "Investment scams cause most cyber-fraud losses in India.",
        reason_hi="पक्का या बहुत ज़्यादा मुनाफ़ा बताया गया है। असली निवेश में कोई गारंटी नहीं होती।",
    ),
    Rule(
        id="trai_sim_block",
        category="telecom",
        weight=4,
        match=[
            r"\btrai\b|ट्राई|department of telecom|\bdot\b|\bsim\b|सिम",
            r"block|deactivat|disconnect|suspend|\bband\b|बंद",
        ],
        reason_en="Threatens to block your SIM / number. TRAI and telecom departments don't call or "
        "message people to block their numbers.",
        reason_hi="सिम / नंबर बंद करने की धमकी दी गई है। TRAI ऐसे कॉल या मैसेज नहीं करता।",
    ),
    Rule(
        id="family_emergency",
        category="impersonation",
        weight=4,
        match=[
            r"accident|hospital|arrested|police station|emergency|एक्सीडेंट|अस्पताल",
            r"send (money|rs|₹|\d)|transfer (money|rs|₹|\d)|paise bhej|paisa bhej"
            r"|urgent(ly)? (need|money)|पैसे भेज",
        ],
        reason_en="Says a family member is in trouble and needs money urgently. Call that person "
        "on their old number first.",
        reason_hi="परिवार के किसी सदस्य के मुसीबत में होने और तुरंत पैसे की बात है। पहले उन्हें पुराने नंबर पर कॉल करें।",
    ),
    Rule(
        id="new_number",
        category="impersonation",
        weight=3,
        match=[r"(this is )?my new number|naya number|नया नंबर"],
        reason_en='"This is my new number" is how many family-impersonation scams start.',
        reason_hi='"यह मेरा नया नंबर है" – ऐसे ही ज़्यादातर रिश्तेदार बनकर ठगी शुरू होती है।',
    ),
    Rule(
        id="lottery_prize",
        category="lottery",
        weight=3,
        match=[
            r"lottery|lucky draw|jackpot|\bkbc\b|kaun banega|you (have )?won|winner|prize|inaam"
            r"|इनाम|लॉटरी"
        ],
        reason_en="Says you won a lottery or prize you never entered.",
        reason_hi="ऐसी लॉटरी या इनाम जीतने की बात है जिसमें आपने हिस्सा ही नहीं लिया।",
    ),
    Rule(
        id="fee_first",
        category="advance_fee",
        weight=3,
        match=[
            r"processing fee|registration fee|security deposit|advance (payment|fee)|token amount"
            r"|clearance fee|release fee|delivery charge|gst (charge|fee)|शुल्क"
        ],
        reason_en="Asks you to pay a fee first to get money, a job or a prize. Real ones never "
        "ask for this.",
        reason_hi="पैसा, नौकरी या इनाम पाने के लिए पहले फ़ीस माँगी जा रही है।",
    ),
    Rule(
        id="kyc_expiry",
        category="banking",
        weight=3,
        match=[
            r"\bkyc\b|केवाईसी|re-?kyc",
            r"update|expire|pending|block|suspend|incomplete|\bband\b|बंद|अपडेट",
        ],
        reason_en="Says your KYC is expiring or pending. Banks don't ask you to update KYC through "
        "links or phone calls.",
        reason_hi="KYC खत्म होने या अधूरी होने की बात है। बैंक लिंक या कॉल से KYC नहीं करवाते।",
    ),
    Rule(
        id="task_job",
        category="job",
        weight=3,
        match=[
            r"work from home|part[- ]time (job|work)|ghar baithe|घर बैठे|like (youtube )?videos"
            r"|rate (hotels|products)|review (hotels|products)|prepaid task"
            r"|earn (rs\.?|₹|inr)?\s?\d[\d,]*\s*(per day|daily|/day|a day)|daily (income|earning)"
        ],
        reason_en="Offers easy money for simple online tasks. These \"task jobs\" later ask you to "
        "deposit money and never pay back.",
        reason_hi="आसान ऑनलाइन काम के बदले पैसे का लालच है। बाद में ये आपसे ही पैसे जमा करवाते हैं।",
    ),
    Rule(
        id="secrecy",
        category="pressure",
        weight=3,
        match=[
            r"don'?t tell anyone|do not (tell|inform)|keep (this|it) (secret|confidential)"
            r"|kisi ko (mat|na) bata|किसी को (मत|न) बता"
        ],
        reason_en="Tells you to keep it secret. Scammers do this so nobody can warn you.",
        reason_hi="बात छुपाने को कहा गया है, ताकि कोई आपको सावधान न कर सके।",
    ),
    Rule(
        id="id_documents",
        category="identity",
        weight=4,
        match=[
            r"aadhaa?r|\bpan\b|pan card|आधार|पैन",
            r"send|share|bhej|de do|dedo|provide|upload|batao|bata do|details?|photo|copy|scan|number"
            r"|maang|mang|ask(ed|ing)?|verify|भेज|बता|दें|डिटेल|फ़ोटो|फोटो|माँग|मांग",
        ],
        unless=[
            r"(do not|don't|dont|never)\s+(?:\w+\s+){0,3}(share|send|give)",
            r"(kisi ko|किसी को)\s*(?:\S+\s+){0,3}(mat|na|मत|न)",
        ],
        reason_en="Asks for your Aadhaar or PAN details. Scammers use these to take loans or SIM cards in "
        "your name.",
        reason_hi="आपसे आधार या PAN की जानकारी माँगी जा रही है। ठग इनसे आपके नाम पर लोन या सिम ले लेते हैं।",
    ),
    Rule(
        id="credentials_form",
        category="credentials",
        weight=4,
        match=[
            r"(enter|share|update|verify|confirm|fill)\W+(?:\w+\W+){0,3}(net ?banking|login"
            r"|password|card details|card number|debit card|credit card|atm pin)"
        ],
        unless=[r"(do not|don't|dont|never)\s+(?:\w+\s+){0,3}(share|enter)"],
        reason_en="Asks you to enter bank login or card details. Never do this from a message link.",
        reason_hi="बैंक लॉगिन या कार्ड की जानकारी डालने को कहा गया है। मैसेज के लिंक से यह कभी न करें।",
    ),
    # weak signals
    Rule(
        id="urgency",
        category="pressure",
        weight=2,
        match=[
            r"immediately|urgent|within \d+\s*(hours?|hrs|minutes?|mins)|tonight|today itself"
            r"|last (warning|chance|reminder)|final (notice|warning)|act now|turant|तुरंत"
            r"|aaj raat|आज रात|jaldi|जल्दी"
        ],
        reason_en="Creates panic and hurry, so you act before thinking.",
        reason_hi="डर और जल्दबाज़ी पैदा की जा रही है, ताकि आप बिना सोचे कदम उठाएँ।",
    ),
    Rule(
        id="call_personal_number",
        category="contact",
        weight=2,
        match=[r"call|contact|whatsapp|message|sampark|संपर्क|कॉल", PHONE],
        reason_en="Asks you to call or message a personal mobile number. Official services use "
        "toll-free or official numbers.",
        reason_hi="निजी मोबाइल नंबर पर कॉल या मैसेज करने को कहा गया है। असली सेवाएँ आधिकारिक नंबर देती हैं।",
    ),
    Rule(
        id="account_block_threat",
        category="banking",
        weight=2,
        match=[
            r"(account|a/c|card|wallet|\bpan\b(?!\s*masala)|aadhaa?r|खाता|आधार).{0,30}(block|suspend|frozen"
            r"|freeze|deactivat|closed?|\bband\b|बंद)"
        ],
        reason_en="Threatens that your account, card or Aadhaar/PAN will be blocked.",
        reason_hi="खाता, कार्ड या आधार/PAN बंद होने की धमकी दी गई है।",
    ),
    Rule(
        id="join_group",
        category="investment",
        weight=2,
        match=[r"join (our |my |the )?(telegram|whatsapp) (group|channel)|t\.me/|chat\.whatsapp\.com"],
        reason_en="Invites you to a Telegram / WhatsApp group. Most trading and task scams run "
        "inside such groups.",
        reason_hi="Telegram / WhatsApp ग्रुप में जुड़ने को कहा गया है। ज़्यादातर ट्रेडिंग ठगी ऐसे ग्रुप में होती है।",
    ),
    Rule(
        id="refund_link",
        category="refund",
        weight=2,
        match=[
            r"refund|cashback|reward points|redeem|रिफंड|कैशबैक",
            r"click|link|form|fill|open|tap|क्लिक|लिंक",
        ],
        reason_en="Offers a refund or reward through a link. Real refunds come back on their own, "
        "with no link to click.",
        reason_hi="लिंक से रिफंड या इनाम देने की बात है। असली रिफंड अपने-आप आता है।",
    ),
]


def run(text: str) -> list[Signal]:
    return [rule.to_signal() for rule in RULES if rule.fires(text)]
