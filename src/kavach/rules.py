"""Scam pattern rules.

A rule fires when every pattern in `match` is found and none in `unless` is.
Hindi words are matched without \b, since \b doesn't handle Devanagari vowel signs.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

from .models import Signal

# A mobile number, or the [PHONE] placeholder that privacy.mask() leaves in cleaned test data.
PHONE = r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)|\[PHONE\]"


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
            r"|mumbai police|delhi police|police officer|ips officer|irs|hmrc|fbi|interpol"
            r"|social security administration|internal revenue service|canada revenue agency)\b"
            r"|पुलिस|सीबीआई",
            r"arrest|warrant|\bfir\b|money laundering|case (is )?(registered|filed)|video call"
            r"|skype|lawsuit|legal action|suspend(ed)? your (ssn|social security)|गिरफ्तार|वारंट",
        ],
        reason_en="Someone claims to be police, a tax agency or customs and threatens arrest or legal "
        "action. Real officers send written notices, they do not threaten you on calls or chats.",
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
        match=[
            r"\bapk\b|download (this|the|our|given) app|app download kar|ऐप डाउनलोड"
            # "download the mParivahan app from this link"
            r"|(download|install)\W+(?:[\w-]+\W+){0,3}app\W+(?:\w+\W+){0,2}(from|via|using|on) (this|the|given|below)"
            r" link"
        ],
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
            r"disconnect|\bcut\b|\bkaa?t|कट|काट|\bband\b|बंद|suspend",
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
            r"parcel|courier|package|fedex|dhl|blue ?dart|india post|\busps\b|royal mail|canada post"
            r"|australia post|auspost|\bevri\b|paquete|encomenda|correios|colis|पार्सल|कूरियर",
            r"held|seized|stuck|customs|drugs|illegal|contraband|address (is )?(incomplete|wrong)"
            r"|re-?deliver|undeliver|could not be delivered|retenid|retid|aduana|alf[aâ]ndega|douane"
            r"|रोका|रुका|जब्त|ज़ब्त|कस्टम|ड्रग्स|अवैध",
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
            r"|(been|are|r|ur) (specially )?(awarded|selected to (receive|win))|claim (your |a )?(cash|award|reward)"
            r"|\bcash award|इनाम|लॉटरी"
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
        # "बिना किसी अतिरिक्त शुल्क के" / "at no extra charge" says there is NO fee (seen in a Vi promo).
        # Not "free": "free laptop, registration fee Rs 99" is the classic scam.
        unless=[
            r"बिना\s*(?:किसी\s*)?(?:अतिरिक्\S*\s*)?शुल्क|(no|without any) (extra|additional|hidden) (charges?|fees?|cost)"
            r"|at no (extra|additional) (charge|cost)"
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
    Rule(
        id="sextortion",
        category="sextortion",
        weight=6,
        match=[
            r"nude|obscene|private video|intimate|recorded (your )?video|video call (recording|record)"
            r"|tera video|tumhara video|aapka video|अश्लील|तेरा वीडियो|आपका वीडियो",
            r"viral|leak|send (it )?to (your )?(family|contacts|friends)|pay or|paise do|paise bhej|वायरल|घरवालों",
        ],
        reason_en="Threatens to spread a video of you unless you pay. This is blackmail. Paying never makes it stop.",
        reason_hi="पैसे न देने पर आपका वीडियो फैलाने की धमकी है। यह ब्लैकमेल है, पैसे देने से यह नहीं रुकता।",
    ),
    Rule(
        id="loan_offer",
        category="loan",
        weight=3,
        match=[
            r"loan (is |has been )?(approved|sanctioned|pass)|pre-?approved loan|instant loan|mudra loan"
            r"|loan offer|लोन (मंजूर|पास|अप्रूव)|मुद्रा लोन"
        ],
        reason_en="Offers a loan you didn't apply for. Fake loan offers collect documents and 'processing fees'.",
        reason_hi="बिना अप्लाई किए लोन का ऑफ़र है। नकली लोन ऑफ़र दस्तावेज़ और 'प्रोसेसिंग फ़ीस' ठगते हैं।",
    ),
    Rule(
        id="crypto_trading",
        category="investment",
        weight=3,
        match=[
            r"crypto|bitcoin|\busdt\b|forex|binary option|trading app|क्रिप्टो",
            r"profit|return|invest|deposit|earn|मुनाफ़ा|मुनाफा|कमाई",
        ],
        reason_en="Pushes crypto, forex or a trading app with promises of profit. Most such offers are scams.",
        reason_hi="क्रिप्टो, फ़ॉरेक्स या ट्रेडिंग ऐप में मुनाफ़े का लालच है। ऐसे ज़्यादातर ऑफ़र ठगी होते हैं।",
    ),
    Rule(
        id="withdrawal_fee",
        category="investment",
        weight=4,
        match=[r"(withdraw|withdrawal|nikal|निकाल)\w*.{0,40}(tax|fee|charge|deposit|टैक्स|फ़ीस|फीस)"],
        reason_en="Asks for a tax or fee before you can withdraw your money. Real platforms deduct charges, "
        "they don't ask you to pay more.",
        reason_hi="पैसा निकालने से पहले टैक्स या फ़ीस माँगी जा रही है। असली प्लेटफ़ॉर्म ऐसे अलग से पैसे नहीं माँगते।",
    ),
    Rule(
        id="army_buyer",
        category="upi",
        weight=4,
        match=[
            r"\barmy\b|military|\bcrpf\b|\bbsf\b|jawan|fauji|फौजी|फ़ौजी|सेना",
            r"\b(olx|rent|room|flat|house|bike|car|buy|purchase|advance|payment|qr)\b|किराए|खरीद",
        ],
        reason_en="Buyer or seller says they are in the army. This is a very common OLX / rent scam.",
        reason_hi="खरीदार या मकान मालिक खुद को फ़ौजी बताता है। यह OLX / किराए की बहुत आम ठगी है।",
    ),
    Rule(
        id="upi_collect",
        category="upi",
        weight=4,
        match=[
            r"collect request|payment request|request (bheji|sent|bheja)|रिक्वेस्ट",
            r"accept|approve|\bpin\b|स्वीकार|पिन",
        ],
        reason_en="Asks you to accept a UPI request. Accepting a collect request sends money out of your account.",
        reason_hi="UPI रिक्वेस्ट स्वीकार करने को कहा गया है। कलेक्ट रिक्वेस्ट स्वीकार करने से पैसे आपके खाते से जाते हैं।",
    ),
    Rule(
        id="gas_kyc",
        category="utility",
        weight=3,
        match=[
            r"gas connection|\blpg\b|indane|hp gas|bharat gas|गैस",
            r"disconnect|block|\bband\b|बंद|kyc|suspend|cancel",
        ],
        reason_en="Threatens to cut or block your gas connection. Check only with your gas agency or its official app.",
        reason_hi="गैस कनेक्शन बंद करने की धमकी है। सिर्फ़ गैस एजेंसी या उसके आधिकारिक ऐप से जाँच करें।",
    ),
    Rule(
        id="account_rental",
        category="job",
        weight=4,
        match=[
            r"(rent|lend|use|kiraye|किराए)\W+(?:\w+\W+){0,3}(bank account|account|sim)|commission\W+(?:\w+\W+){0,4}"
            r"(account|transfer)|apna account (do|de do)|खाता किराए"
        ],
        reason_en="Asks to use or 'rent' your bank account or SIM. This is used to move stolen money and can "
        "get you arrested.",
        reason_hi="आपका बैंक खाता या सिम 'किराए' पर माँगा जा रहा है। इससे चोरी का पैसा घुमाया जाता है और आप पर केस हो सकता है।",
    ),
    Rule(
        id="boss_impersonation",
        category="impersonation",
        weight=4,
        match=[
            r"(i am|this is|main) (your )?(boss|ceo|director|manager|\bmd\b)|(boss|ceo|director|sir|madam)\W+"
            r"(?:\w+\W+){0,4}new number",
            r"gift card|amazon (pay )?card|google play card|urgent(ly)? (transfer|payment|pay)|in a meeting"
            r"|meeting mein|confidential",
        ],
        reason_en="Someone claims to be your boss and wants urgent payment or gift cards. Confirm with them in "
        "person or on their known number.",
        reason_hi="कोई आपका बॉस बनकर तुरंत भुगतान या गिफ़्ट कार्ड माँग रहा है। उनसे खुद या पुराने नंबर पर पक्का करें।",
    ),
    Rule(
        id="govt_scheme",
        category="govt_scheme",
        weight=3,
        match=[
            r"pm[- ]?kisan|mudra|yojana|योजना|free laptop|free recharge|free scooty|subsidy|सब्सिडी"
            r"|government scheme|sarkari scheme|सरकारी",
            r"apk|link|register|fee|kyc|click|http|form|claim|शुल्क|लिंक|रजिस्टर",
        ],
        unless=[r"\.gov\.in(?![\w.-])|\.nic\.in(?![\w.-])"],
        reason_en="Talks about a government scheme but uses a link, app or fee that is not from a .gov.in site.",
        reason_hi="सरकारी योजना की बात है, लेकिन लिंक, ऐप या फ़ीस किसी .gov.in साइट से नहीं है।",
    ),
    Rule(
        id="e_challan",
        category="govt_scheme",
        weight=4,
        match=[
            r"chall?an|chalan|चालान|traffic (fine|violation|penalty|offen[cs]e)|over-?\s?speed|speed(ing)? (limit )?"
            r"violation|\brto\b|m-?parivahan|ओवरस्पीड|ट्रैफ़िक|ट्रैफिक",
            # Not "fine" on its own: "overspeed mat karna, fine lagega" is just advice between friends.
            r"\bpay|clear (it|the|your)|visit|link|apk|download|\bapp\b|https?://|www\.|\.in\b|licen[cs]e\W+(?:\w+\W+)"
            r"{0,3}(suspend|cancel|block)|court|भुगतान|लिंक|भरें|जमा",
        ],
        unless=[r"parivahan\.gov\.in(?![\w.-])"],
        reason_en="Traffic challan or over-speeding message with a payment link or app. Traffic police never send "
        "payment links or apps; check challans only on echallan.parivahan.gov.in.",
        reason_hi="ट्रैफ़िक चालान या ओवरस्पीडिंग का मैसेज, जिसमें भुगतान का लिंक या ऐप है। ट्रैफ़िक पुलिस ऐसे लिंक या ऐप नहीं "
        "भेजती; चालान सिर्फ़ echallan.parivahan.gov.in पर देखें।",
    ),
    Rule(
        id="wrong_transfer",
        category="upi",
        weight=4,
        match=[
            r"(galti se|by mistake|wrongly|mistakenly|गलती से)\W+(?:\w+\W+){0,8}(sent|transfer|bhej|credited|aa gaya"
            r"|aa gaye|भेज|आ गए|आ गया)",
            r"return|wapas|vapas|refund|back|लौटा|वापस",
        ],
        reason_en="Says money was sent to you by mistake and asks you to return it. Check your bank app, not the SMS.",
        reason_hi="कहा जा रहा है कि गलती से पैसे भेज दिए, वापस करो। SMS नहीं, अपना बैंक ऐप देखें।",
    ),
    # weak signals
    # Common outside India (US, UK, Canada, Australia, Europe, Latin America).
    Rule(
        id="otp_request_intl",
        category="credentials",
        weight=10,
        critical=True,
        match=[
            r"\b(comp[aá]rte(lo|nos)?|env[ií]a(lo|nos|me)?|d[ií](me|nos)|proporciona|ind[ií]ca(nos|me)"
            r"|compartilhe|envie|informe|me passa|passe|partage[zr]?|envoie[zr]?|communique[zr]?|donne[zr]?)\b"
            r"\W+(?:\w+\W+){0,4}(c[oó]digo|contrase[nñ]a|clave|senha|token|\bpin\b|cvv|code|mot de passe)"
            # English: the WhatsApp/account takeover "send me the code I sent you" message.
            r"|\b(send|share|forward|tell|give|read)\b\W+(?:\w+\W+){0,4}((verification|security|login|whatsapp"
            r"|one[- ]time|6[- ]digit) code|code (i|we) (just )?sent)"
            r"|(sent|texted) you a\W+(?:[\w-]+\W+){0,3}code\b.{0,80}\b(send|forward|share|tell)\b",
        ],
        unless=[
            r"\bno (lo |la |le )?(compartas|env[ií]es|digas)|nunca|nadie|n[aã]o (compartilhe|passe|envie|informe)"
            r"|ningu[eé]m|ne (le |la )?(partagez|communiquez|donnez)|jamais|personne"
            r"|(do not|don't|dont|never|not to)\s+(?:\w+\s+){0,3}(share|disclose|tell|give|send|forward)",
        ],
        reason_en="Asks for a verification code, PIN or password. No bank, company or official ever "
        "asks for these.",
        reason_hi="आपसे वेरिफ़िकेशन कोड, PIN या पासवर्ड माँगा जा रहा है। कोई बैंक या अधिकारी कभी यह नहीं माँगता।",
    ),
    Rule(
        id="toll_unpaid",
        category="toll",
        weight=4,
        match=[
            r"\btolls?\b(?![- ]?free)|e-?z ?pass|fastrak|sunpass|txtag|peach pass|i-?pass|toll road|peaje|p[eé]dagio",
            r"unpaid|outstanding|overdue|balance due|late fee|penalt|pay (now|today|your)|suspend|pendiente"
            r"|pagar|vencid|pendente",
        ],
        reason_en="Says you owe an unpaid road toll. Toll agencies don't text links to pay; this is one "
        "of the most common scam texts.",
        reason_hi="कहा जा रहा है कि आपका टोल बकाया है। टोल एजेंसियाँ भुगतान के लिंक SMS से नहीं भेजतीं।",
    ),
    Rule(
        id="tech_support",
        category="remote_access",
        weight=4,
        match=[
            r"(microsoft|windows|apple|icloud|norton|mcafee|geek squad|amazon|paypal)\W+(?:\w+\W+){0,2}"
            r"(support|security|technician|help ?desk|team|department)|tech(nical)? support",
            r"virus|malware|hack(ed|ers?)|infected|compromised|locked|suspicious (login|activity|sign-?in)"
            r"|unauthori[sz]ed",
        ],
        reason_en="Claims to be tech support warning about a virus, hacking or a locked account. Real "
        "companies don't contact you like this.",
        reason_hi="टेक सपोर्ट बनकर वायरस, हैकिंग या अकाउंट लॉक की बात की जा रही है। असली कंपनियाँ ऐसे संपर्क नहीं करतीं।",
    ),
    Rule(
        id="hi_mum",
        category="family",
        weight=4,
        match=[
            r"\b(hi|hey|hello|hola|oi|ol[aá]|coucou|salut)\W+(mum|mom|mam|mama|mamá|mãe|mae|maman|dad|papa"
            r"|papá|pai|ma|mummy)\b",
            r"new (number|phone)|lost my phone|(broke|dropped|smashed) my phone|phone (is )?(broken|dead"
            r"|lost)|can'?t (call|talk)|n[uú]mero nuevo|nuevo n[uú]mero|n[uú]mero novo|nouveau num[eé]ro",
        ],
        reason_en="A 'Hi Mum/Dad, this is my new number' message. Scammers pretend to be your child and "
        "soon ask for money.",
        reason_hi="'हाय मम्मी/पापा, यह मेरा नया नंबर है' वाला मैसेज। ठग आपका बच्चा बनकर जल्द पैसे माँगते हैं।",
    ),
    Rule(
        id="gift_card_payment",
        category="gift_card",
        weight=4,
        match=[
            r"gift ?cards?|itunes card|apple card|google play card|steam card|tarjeta(s)? de regalo"
            r"|cart[aã]o(-| )presente|carte(s)? cadeau",
            r"send (me )?(the )?(codes?|numbers?|photos?|pictures?|pics?)|scratch|(pay|settle) (the |your )?"
            r"(fine|fee|bill|tax|debt)|c[oó]digos?|photo",
        ],
        reason_en="Asks you to pay with gift cards or send the card codes. Only scammers ask for payment "
        "this way.",
        reason_hi="गिफ़्ट कार्ड से भुगतान या कार्ड के कोड भेजने को कहा जा रहा है। ऐसा सिर्फ़ ठग करते हैं।",
    ),
    # Found while testing on the public SMS phishing dataset (train/dev splits only).
    Rule(
        id="account_alert_link",
        category="credentials",
        weight=4,
        match=[
            r"(unusual|suspicious|unauthori[sz]ed|irregular|strange) (activity|sign-?in|log-?in|login|access"
            r"|transaction)|(account|card|banking) (has been |is )?(locked|limited|restricted|on hold)",
            r"https?://|www\.|\blink\b|log ?in|sign ?in|verify|confirm|click|tap here",
        ],
        reason_en="Warns about 'unusual activity' and sends you to a link to log in. Banks don't ask you to "
        "log in from a message; open the bank's app yourself instead.",
        reason_hi="'अजीब गतिविधि' की चेतावनी देकर लिंक से लॉग-इन करवाया जा रहा है। बैंक मैसेज से लॉग-इन नहीं करवाते; "
        "खुद बैंक का ऐप खोलें।",
    ),
    Rule(
        id="missed_delivery",
        category="parcel",
        weight=3,
        match=[
            r"(tried|attempted|unable|were not able) to (make a |your |the )?deliver|missed (a |your )?delivery"
            r"|delivery (attempt )?(has )?failed|could not deliver",
            r"call|click|link|https?://|www\.|re-?schedule|reply|pay|fee",
        ],
        reason_en="A 'missed delivery' message asking you to call, click or pay. Check deliveries only in the "
        "courier's own app or website.",
        reason_hi="'डिलीवरी नहीं हो पाई' वाला मैसेज जिसमें कॉल, क्लिक या भुगतान करने को कहा गया है। डिलीवरी सिर्फ़ कूरियर "
        "के अपने ऐप या वेबसाइट पर देखें।",
    ),
    Rule(
        id="points_expiry",
        category="refund",
        weight=3,
        match=[
            r"(unredeemed|reward|bonus|loyalty|credit card) points|points? (will )?expir",
            r"expir|redeem|claim|call|click|link|https?://",
        ],
        reason_en="Says your reward points are about to expire and you must claim them now. A common way to "
        "get you to a fake page.",
        reason_hi="कहा जा रहा है कि आपके रिवॉर्ड पॉइंट खत्म होने वाले हैं और अभी क्लेम करें। यह नकली पेज पर ले जाने का आम तरीका है।",
    ),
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


# ---- undoing disguised words ----
# Scammers write "0TP", "O.T.P", "o t p", "PA$$WORD" or use Cyrillic look-alike letters to
# slip past filters. normalize() undoes that; rules run on both the original and this text.

_HOMOGLYPHS = str.maketrans({
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x", "і": "i", "ѕ": "s", "ј": "j",
    "А": "A", "В": "B", "Е": "E", "К": "K", "М": "M", "Н": "H", "О": "O", "Р": "P", "С": "C", "Т": "T", "Х": "X",
})
_INVISIBLE = re.compile("[​‌‍⁠﻿­]")
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"})
# A word made of letters with a few look-alike digits or symbols mixed in: 0TP, bl0cked, PA$$WORD.
_MIXED_WORD = re.compile(r"(?<![\w$@])(?=[\w$@]*[A-Za-z])(?=[\w$@]*[013457$@])[A-Za-z013457$@]{3,}(?![\w$@])")
# Single letters split by dots, spaces or dashes: O.T.P, o t p, K-Y-C.
_SPACED = re.compile(r"(?<![A-Za-z])(?:[A-Za-z][.\s\-_*]{1,2}){2,}[A-Za-z](?![A-Za-z])")


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = _INVISIBLE.sub("", text).translate(_HOMOGLYPHS)

    def unleet(m: re.Match) -> str:
        word = m.group(0)
        # Keep codes such as "A1B2" or "4G"-style tokens that are mostly digits.
        digits = sum(ch in "013457$@" for ch in word)
        return word.translate(_LEET) if digits <= len(word) // 2 else word

    text = _MIXED_WORD.sub(unleet, text)
    return _SPACED.sub(lambda m: re.sub(r"[.\s\-_*]", "", m.group(0)), text)


def run(text: str) -> list[Signal]:
    cleaned = normalize(text)
    variants = [text] if cleaned == text else [text, cleaned]
    return [rule.to_signal() for rule in RULES if any(rule.fires(v) for v in variants)]
