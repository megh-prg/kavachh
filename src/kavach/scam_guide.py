"""Plain-language guide to common scams, in English and Hindi.

Most entries are about India. Those in EVERYWHERE happen in most countries and are the ones
shown to users outside India. Other languages get the English text.

Used by the /guide page and to link a check result to "how this scam works".
Keep entries short and practical; sources are listed in docs/sources.txt.
"""

from __future__ import annotations

from dataclasses import dataclass

from .models import Lang


@dataclass(frozen=True)
class Text:
    en: str
    hi: str

    def get(self, lang: Lang, country: str = "IN") -> str:
        return self.hi if lang == "hi" else self.en


@dataclass(frozen=True)
class ByCountry:
    """A line with an India version (SEBI, UPI, cybercrime.gov.in, ...) and one for everywhere else."""

    india: Text
    other: Text

    def get(self, lang: Lang, country: str = "IN") -> str:
        return (self.india if country.upper() == "IN" else self.other).get(lang)


Line = Text | ByCountry


@dataclass(frozen=True)
class ScamType:
    id: str
    name: Line
    how: Line
    signs: tuple[Line, ...]
    todo: tuple[Line, ...]
    rules: tuple[str, ...] = ()  # rule ids in rules.py / links.py that point to this entry
    common: bool = False  # shown on the home page

    def to_dict(self, lang: Lang, country: str = "IN") -> dict:
        return {
            "id": self.id,
            "name": self.name.get(lang, country),
            "how": self.how.get(lang, country),
            "signs": [s.get(lang, country) for s in self.signs],
            "todo": [t.get(lang, country) for t in self.todo],
            "common": self.common,
            "everywhere": self.id in EVERYWHERE,
        }


EVERYWHERE = {
    "investment", "apk", "otp", "parcel", "job", "sextortion", "impersonation", "remote_access",
    "lottery", "toll",
}


T = Text

GUIDE: list[ScamType] = [
    ScamType(
        id="investment",
        name=T("Stock tips and trading-app scams", "शेयर टिप्स और ट्रेडिंग ऐप ठगी"),
        how=ByCountry(
            T(
                "You're added to a WhatsApp or Telegram group with 'experts' and fake profit screenshots. They get "
                "you to install a trading app that shows your money growing. When you try to withdraw, they ask for "
                "a 'tax' or fee, and the money never comes back. This causes most of the money lost to cyber fraud "
                "in India.",
                "आपको WhatsApp/Telegram ग्रुप में जोड़ा जाता है जहाँ 'एक्सपर्ट' और नकली मुनाफ़े के स्क्रीनशॉट होते हैं। फिर एक "
                "ट्रेडिंग ऐप डलवाया जाता है जिसमें पैसा बढ़ता दिखता है। पैसा निकालने पर 'टैक्स' या फ़ीस माँगी जाती है और पैसा कभी "
                "वापस नहीं आता। भारत में साइबर ठगी का सबसे ज़्यादा पैसा इसी में जाता है।",
            ),
            T(
                "You're added to a WhatsApp or Telegram group, or contacted by a friendly stranger, with 'experts' and "
                "fake profit screenshots. They get you to use a trading or crypto app that shows your money growing. "
                "When you try to withdraw, they ask for a 'tax' or fee, and the money never comes back. It is one of "
                "the costliest scams worldwide.",
                "आपको WhatsApp/Telegram ग्रुप में जोड़ा जाता है या कोई दोस्ताना अजनबी संपर्क करता है, साथ में 'एक्सपर्ट' और नकली मुनाफ़े "
                "के स्क्रीनशॉट। फिर ट्रेडिंग या क्रिप्टो ऐप में पैसा बढ़ता दिखाया जाता है। पैसा निकालने पर 'टैक्स' या फ़ीस माँगी जाती है "
                "और पैसा कभी वापस नहीं आता।",
            ),
        ),
        signs=(
            T("Guaranteed or very high returns", "पक्का या बहुत ज़्यादा मुनाफ़ा"),
            T("Group uses the name of a famous broker, bank or celebrity", "ग्रुप किसी बड़े ब्रोकर, बैंक या सेलिब्रिटी के नाम पर"),
            T("App not in the official app store, or sent as a link", "ऐप आधिकारिक ऐप स्टोर पर नहीं, या लिंक से भेजा गया"),
            T("Fee or tax asked before you can withdraw", "पैसा निकालने से पहले फ़ीस या टैक्स"),
        ),
        todo=(
            ByCountry(
                T("Invest only through SEBI-registered brokers and apps from the Play Store",
                  "सिर्फ़ SEBI-रजिस्टर्ड ब्रोकर और Play Store के ऐप से निवेश करें"),
                T("Invest only through brokers registered with your country's financial regulator, using apps "
                  "from the official app store",
                  "सिर्फ़ अपने देश के वित्तीय नियामक में रजिस्टर्ड ब्रोकर और आधिकारिक ऐप स्टोर के ऐप से निवेश करें"),
            ),
            T("Never pay to 'unlock' a withdrawal", "पैसा निकालने के लिए कभी फ़ीस न दें"),
        ),
        rules=("guaranteed_returns", "join_group", "crypto_trading", "withdrawal_fee"),
        common=True,
    ),
    ScamType(
        id="digital_arrest",
        name=T("'Digital arrest' / fake police", "'डिजिटल अरेस्ट' / नकली पुलिस"),
        how=T(
            "Someone posing as police, CBI, ED, customs or a judge says a parcel or bank account in your name is "
            "linked to a crime. They keep you on a video call for hours and ask you to transfer money to "
            "'verify' it. Real officers never arrest anyone over a video call.",
            "कोई पुलिस, CBI, ED, कस्टम या जज बनकर कहता है कि आपके नाम का पार्सल या खाता किसी अपराध से जुड़ा है। घंटों वीडियो "
            "कॉल पर रखकर 'जाँच' के नाम पर पैसे ट्रांसफर करवाते हैं। असली अधिकारी कभी वीडियो कॉल पर गिरफ्तार नहीं करते।",
        ),
        signs=(
            T("Threat of arrest on a call or video call", "कॉल या वीडियो कॉल पर गिरफ्तारी की धमकी"),
            T("Told not to tell family", "परिवार को न बताने को कहा जाता है"),
            T("Asked to move money to a 'safe' account", "पैसे 'सुरक्षित' खाते में भेजने को कहा जाता है"),
        ),
        todo=(
            T("Hang up. Tell a family member right away", "फ़ोन काटें और तुरंत परिवार को बताएँ"),
            T("Call your local police station on its official number", "अपने थाने के आधिकारिक नंबर पर बात करें"),
        ),
        rules=("digital_arrest", "authority_threat"),
        common=True,
    ),
    ScamType(
        id="apk",
        name=T("Fake app files (.apk) on WhatsApp", "WhatsApp पर नकली ऐप फ़ाइल (.apk)"),
        how=ByCountry(
            T(
                "A file like 'Wedding card.apk', 'Electricity bill.apk', 'PM Kisan KYC.apk' or 'e-challan.apk' is "
                "sent on WhatsApp. Installing it gives criminals your SMS and OTPs, and they empty your bank account.",
                "WhatsApp पर 'शादी का कार्ड.apk', 'बिजली बिल.apk', 'PM किसान KYC.apk' या 'चालान.apk' जैसी फ़ाइल भेजी जाती है। "
                "इसे डालते ही ठगों को आपके SMS और OTP मिल जाते हैं और वे बैंक खाता खाली कर देते हैं।",
            ),
            T(
                "A file like 'Invoice.apk', 'Delivery update.apk' or 'Bank security.apk', or a link to 'download our "
                "app', is sent by message. Installing it gives criminals your texts and verification codes, and they "
                "empty your bank account.",
                "मैसेज में 'Invoice.apk', 'Delivery update.apk' या 'Bank security.apk' जैसी फ़ाइल या 'हमारा ऐप डाउनलोड करें' वाला "
                "लिंक आता है। इसे डालते ही ठगों को आपके SMS और कोड मिल जाते हैं और वे बैंक खाता खाली कर देते हैं।",
            ),
        ),
        signs=(
            T("File name ends in .apk", "फ़ाइल का नाम .apk पर खत्म होता है"),
            T("Sent by an unknown number, or a hacked friend's account", "अनजान नंबर या किसी दोस्त के हैक हुए अकाउंट से"),
        ),
        todo=(
            T("Never install apps or .apk files sent in chats. Use only the official app store",
              "चैट से आई .apk या ऐप कभी न डालें, सिर्फ़ आधिकारिक ऐप स्टोर इस्तेमाल करें"),
            T("If installed: uninstall, turn off mobile data, call your bank", "डाल दी हो: हटाएँ, मोबाइल डेटा बंद करें, बैंक को कॉल करें"),
        ),
        rules=("apk_download", "link_apk"),
        common=True,
    ),
    ScamType(
        id="upi_qr",
        name=T("QR code or PIN to 'receive' money", "पैसे 'पाने' के लिए QR या PIN"),
        how=T(
            "A buyer, 'refund' agent or 'army officer' sends a QR code or a collect request and says you'll receive "
            "money. Scanning it or entering your UPI PIN actually sends money from your account.",
            "कोई खरीदार, 'रिफंड' एजेंट या 'आर्मी वाला' QR कोड या कलेक्ट रिक्वेस्ट भेजकर कहता है कि पैसे मिलेंगे। स्कैन करने या "
            "UPI PIN डालने पर असल में आपके खाते से पैसे कट जाते हैं।",
        ),
        signs=(
            T("Asked to scan a QR or enter PIN to get money", "पैसे पाने के लिए QR स्कैन या PIN डालने को कहा जाए"),
            T("Buyer on OLX/Facebook says they are in the army", "OLX/Facebook पर खरीदार खुद को फ़ौजी बताए"),
        ),
        todo=(
            T("Remember: PIN is only for sending money, never for receiving", "याद रखें: PIN सिर्फ़ पैसे भेजने के लिए है, पाने के लिए नहीं"),
        ),
        rules=("pin_to_receive", "army_buyer", "upi_collect"),
        common=True,
    ),
    ScamType(
        id="otp",
        name=T("OTP / PIN requests", "OTP / PIN माँगना"),
        how=T(
            "The caller says an OTP came to you 'by mistake', or that they are from your bank and need it to stop "
            "a block. With the OTP they take over your bank, payment app or WhatsApp account.",
            "कोई कहता है कि OTP 'गलती से' आपके पास आ गया, या बैंक से बोलकर ब्लॉक रोकने के लिए OTP माँगता है। OTP मिलते ही वे "
            "आपका बैंक, पेमेंट ऐप (UPI) या WhatsApp अकाउंट ले लेते हैं।",
        ),
        signs=(T("Anyone asking for an OTP, PIN, CVV or password", "कोई भी OTP, PIN, CVV या पासवर्ड माँगे"),),
        todo=(T("Never share an OTP with anyone, not even 'bank staff'", "OTP किसी को न बताएं, 'बैंक वाले' को भी नहीं"),),
        rules=("otp_pin_request", "otp_request_intl", "credentials_form"),
        common=True,
    ),
    ScamType(
        id="kyc",
        name=T("KYC update / account block", "KYC अपडेट / खाता बंद"),
        how=T(
            "A message says your bank KYC, SIM or wallet will be blocked today unless you update it through a link "
            "or call. The link is a fake bank page that steals your login or card details.",
            "मैसेज आता है कि आज KYC अपडेट न करने पर बैंक खाता, सिम या वॉलेट बंद हो जाएगा। लिंक बैंक जैसा दिखने वाला नकली पेज "
            "होता है जो लॉगिन या कार्ड की जानकारी चुरा लेता है।",
        ),
        signs=(
            T("Deadline like 'today' or '24 hours'", "'आज' या '24 घंटे' जैसी समय-सीमा"),
            T("Link that is not your bank's official website", "बैंक की असली वेबसाइट नहीं, कोई और लिंक"),
        ),
        todo=(T("Update KYC only in your bank's app or branch", "KYC सिर्फ़ बैंक के ऐप या ब्रांच में करें"),),
        rules=("kyc_expiry", "account_block_threat", "link_lookalike", "account_alert_link"),
        common=True,
    ),
    ScamType(
        id="utility",
        name=T("Electricity / gas disconnection", "बिजली / गैस कनेक्शन कटना"),
        how=T(
            "An SMS says your electricity or gas connection will be cut tonight because a bill wasn't updated, and "
            "gives an 'officer' number. The officer asks you to install an app or pay a small amount.",
            "SMS आता है कि बिल अपडेट न होने से आज रात बिजली या गैस कट जाएगी, और एक 'अधिकारी' का नंबर दिया जाता है। वह ऐप "
            "डलवाता है या छोटी रकम भरवाता है।",
        ),
        signs=(
            T("Personal mobile number to call", "कॉल करने के लिए निजी मोबाइल नंबर"),
            T("'Tonight' deadline", "'आज रात' की धमकी"),
        ),
        todo=(T("Check your bill only on the official app or website", "बिल सिर्फ़ आधिकारिक ऐप या वेबसाइट पर देखें"),),
        rules=("electricity_cut", "gas_kyc"),
    ),
    ScamType(
        id="parcel",
        name=T("Parcel / courier held at customs", "पार्सल / कूरियर कस्टम में रुका"),
        how=T(
            "A call or message says a parcel in your name was seized with drugs, or that a gift from abroad needs a "
            "customs fee. It either leads to a 'digital arrest' or to paying fees that never end.",
            "कॉल या मैसेज आता है कि आपके नाम का पार्सल ड्रग्स के साथ पकड़ा गया, या विदेश से आए गिफ़्ट के लिए कस्टम फ़ीस भरनी है। "
            "इससे या तो 'डिजिटल अरेस्ट' होता है या कभी न खत्म होने वाली फ़ीस।",
        ),
        signs=(T("Parcel you never ordered", "ऐसा पार्सल जो आपने मँगाया ही नहीं"), T("Fee to release a gift", "गिफ़्ट छुड़ाने के लिए फ़ीस")),
        todo=(T("Check tracking only on the courier's official website", "ट्रैकिंग सिर्फ़ कूरियर की आधिकारिक वेबसाइट पर देखें"),),
        rules=("parcel_customs",),
    ),
    ScamType(
        id="job",
        name=T("Part-time task jobs", "पार्ट-टाइम टास्क जॉब"),
        how=T(
            "You're offered money for liking videos or rating hotels. You get paid small amounts at first, then "
            "you must 'deposit' money for bigger tasks, and it disappears. Some 'jobs' only want to use your bank "
            "account to move stolen money, which can get you arrested.",
            "वीडियो लाइक करने या होटल रेटिंग के बदले पैसे का ऑफ़र मिलता है। पहले थोड़े पैसे मिलते हैं, फिर बड़े टास्क के लिए पैसे "
            "'जमा' करवाए जाते हैं जो डूब जाते हैं। कुछ 'नौकरियाँ' आपका बैंक खाता चोरी का पैसा घुमाने में इस्तेमाल करती हैं, जिससे "
            "आप पर ही केस हो सकता है।",
        ),
        signs=(
            T("Easy money for simple online tasks", "आसान ऑनलाइन काम के बदले पैसे"),
            T("Asked to deposit money or lend your bank account", "पैसे जमा करने या अपना बैंक खाता देने को कहा जाए"),
        ),
        todo=(T("Never pay to get a job, and never let anyone use your account", "नौकरी के लिए पैसे न दें, अपना खाता किसी को न दें"),),
        rules=("task_job", "account_rental", "fee_first"),
    ),
    ScamType(
        id="loan",
        name=T("Fake loan offers", "नकली लोन ऑफ़र"),
        how=T(
            "A message says a loan (sometimes a 'MUDRA' or 'PM scheme' loan) is approved. They ask for Aadhaar, "
            "PAN and photos, then a processing fee. The loan never comes, and your documents may be used to take "
            "loans or SIMs in your name.",
            "मैसेज आता है कि लोन (कभी 'मुद्रा' या 'PM योजना' लोन) मंजूर हो गया। आधार, PAN और फ़ोटो माँगी जाती है, फिर प्रोसेसिंग "
            "फ़ीस। लोन कभी नहीं आता, और आपके दस्तावेज़ों से आपके नाम पर लोन या सिम ली जा सकती है।",
        ),
        signs=(
            T("Loan 'approved' that you didn't apply for", "बिना अप्लाई किए लोन 'मंजूर'"),
            T("Fee before the loan is paid out", "लोन मिलने से पहले फ़ीस"),
            T("Documents asked on WhatsApp", "WhatsApp पर दस्तावेज़ माँगे जाएँ"),
        ),
        todo=(T("Take loans only from banks or RBI-registered lenders", "लोन सिर्फ़ बैंक या RBI-रजिस्टर्ड संस्था से लें"),),
        rules=("loan_offer",),
    ),
    ScamType(
        id="identity",
        name=T("Aadhaar / PAN requests", "आधार / PAN माँगना"),
        how=T(
            "Someone asks for your Aadhaar, PAN or their photos for a loan, job, prize or 'verification'. These are "
            "used to open loans, bank accounts or SIM cards in your name.",
            "कोई लोन, नौकरी, इनाम या 'वेरिफ़िकेशन' के नाम पर आधार, PAN या उनकी फ़ोटो माँगता है। इनसे आपके नाम पर लोन, बैंक "
            "खाता या सिम खोली जाती है।",
        ),
        signs=(T("Documents asked over call or chat", "कॉल या चैट पर दस्तावेज़ माँगे जाएँ"),),
        todo=(
            T("Lock Aadhaar biometrics on the UIDAI website or mAadhaar app", "UIDAI वेबसाइट या mAadhaar ऐप से आधार बायोमेट्रिक लॉक करें"),
            T("Check your credit report for loans you didn't take", "क्रेडिट रिपोर्ट में अनजान लोन देखें"),
        ),
        rules=("id_documents",),
    ),
    ScamType(
        id="sextortion",
        name=T("Video-call blackmail (sextortion)", "वीडियो कॉल ब्लैकमेल (सेक्सटॉर्शन)"),
        how=T(
            "A stranger video-calls, records a fake or edited obscene clip, then threatens to send it to your "
            "family unless you pay. Paying never stops it.",
            "कोई अनजान वीडियो कॉल करके अश्लील या एडिट की हुई क्लिप रिकॉर्ड करता है, फिर पैसे न देने पर परिवार को भेजने की धमकी "
            "देता है। पैसे देने से यह कभी नहीं रुकता।",
        ),
        signs=(T("Video call from an unknown number", "अनजान नंबर से वीडियो कॉल"), T("Threat to make a video 'viral'", "वीडियो 'वायरल' करने की धमकी")),
        todo=(
            ByCountry(
                T("Don't pay. Block, keep screenshots and report at cybercrime.gov.in",
                  "पैसे न दें। ब्लॉक करें, स्क्रीनशॉट रखें, cybercrime.gov.in पर शिकायत करें"),
                T("Don't pay; paying leads to more demands. Block, keep screenshots and report it to the police",
                  "पैसे न दें, देने पर माँगें बढ़ती हैं। ब्लॉक करें, स्क्रीनशॉट रखें और पुलिस में शिकायत करें"),
            ),
        ),
        rules=("sextortion",),
    ),
    ScamType(
        id="impersonation",
        name=T("'New number' from a relative or boss", "रिश्तेदार या बॉस का 'नया नंबर'"),
        how=T(
            "A message from a new number claims to be your child, relative or boss. There's an emergency, or a "
            "secret payment, and they need money or gift cards right now.",
            "नए नंबर से मैसेज आता है कि वह आपका बच्चा, रिश्तेदार या बॉस है। कोई इमरजेंसी या गुप्त भुगतान है और तुरंत पैसे या "
            "गिफ़्ट कार्ड चाहिए।",
        ),
        signs=(T("'This is my new number'", "'यह मेरा नया नंबर है'"), T("Urgent money or gift cards", "तुरंत पैसे या गिफ़्ट कार्ड")),
        todo=(T("Call the person on their old number before doing anything", "कुछ भी करने से पहले उनके पुराने नंबर पर कॉल करें"),),
        rules=("new_number", "family_emergency", "boss_impersonation", "hi_mum", "gift_card_payment"),
    ),
    ScamType(
        id="govt_scheme",
        name=T("Fake government schemes and challans", "नकली सरकारी योजना और चालान"),
        how=T(
            "Messages or deepfake videos promise PM Kisan money, free laptops, free recharge or subsidies, or say "
            "you have a traffic challan to pay. The link or app steals your details or money.",
            "मैसेज या डीपफ़ेक वीडियो में PM किसान का पैसा, फ़्री लैपटॉप, फ़्री रिचार्ज या सब्सिडी का वादा होता है, या ट्रैफ़िक चालान "
            "भरने को कहा जाता है। लिंक या ऐप आपकी जानकारी या पैसे चुरा लेता है।",
        ),
        signs=(
            T("Link that doesn't end in .gov.in", "लिंक जो .gov.in पर खत्म नहीं होता"),
            T("Registration fee for a 'free' scheme", "'फ़्री' योजना के लिए रजिस्ट्रेशन फ़ीस"),
            T("A challan with no vehicle number or offence, or an 'RTO Challan' / 'mParivahan' APK to install",
              "चालान जिसमें गाड़ी का नंबर या गलती नहीं लिखी, या 'RTO Challan' / 'mParivahan' APK डालने को कहा जाए"),
        ),
        todo=(T("Check schemes and challans only on official .gov.in websites", "योजना और चालान सिर्फ़ .gov.in वेबसाइट पर देखें"),),
        rules=("govt_scheme", "e_challan", "link_fake_gov"),
    ),
    ScamType(
        id="wrong_transfer",
        name=T("'Sent money by mistake, please return'", "'गलती से पैसे भेज दिए, वापस करो'"),
        how=T(
            "You get a fake 'credited' SMS or a real small payment, then a call asking you to send it back. The SMS "
            "is fake, or the payment was made with stolen money and returning it involves you.",
            "नकली 'पैसे जमा' SMS या असली छोटी रकम आती है, फिर कॉल आता है कि वापस भेज दो। SMS नकली होता है, या पैसा चोरी का "
            "होता है और लौटाने पर आप फँस सकते हैं।",
        ),
        signs=(T("Pressure to return money quickly", "पैसे जल्दी लौटाने का दबाव"),),
        todo=(T("Check your bank app, not the SMS. Ask them to contact your bank", "SMS नहीं, बैंक ऐप में देखें। उन्हें बैंक से संपर्क करने को कहें"),),
        rules=("wrong_transfer",),
    ),
    ScamType(
        id="remote_access",
        name=T("Fake customer care and screen-sharing apps", "नकली कस्टमर केयर और स्क्रीन-शेयर ऐप"),
        how=T(
            "Fake helpline numbers show up in search results. The 'agent' asks you to install AnyDesk or another "
            "screen-sharing app to 'help', then uses it to see your OTPs and move money.",
            "सर्च में नकली हेल्पलाइन नंबर दिखते हैं। 'एजेंट' मदद के नाम पर AnyDesk जैसा स्क्रीन-शेयर ऐप डलवाता है, फिर OTP देखकर "
            "पैसे निकाल लेता है।",
        ),
        signs=(T("Asked to install AnyDesk, TeamViewer or similar", "AnyDesk, TeamViewer जैसा ऐप डालने को कहा जाए"),),
        todo=(T("Get helpline numbers only from the company's official app or website", "हेल्पलाइन नंबर सिर्फ़ कंपनी के ऐप या वेबसाइट से लें"),),
        rules=("remote_access_app", "tech_support"),
    ),
    ScamType(
        id="lottery",
        name=ByCountry(
            T("Lottery, prize and KBC scams", "लॉटरी, इनाम और KBC ठगी"),
            T("Lottery and prize scams", "लॉटरी और इनाम ठगी"),
        ),
        how=ByCountry(
            T(
                "You're told you won a lottery, KBC prize, car or gift you never entered for. To claim it you must pay "
                "tax or a fee first.",
                "बताया जाता है कि आपने ऐसी लॉटरी, KBC इनाम, कार या गिफ़्ट जीता है जिसमें हिस्सा ही नहीं लिया। लेने के लिए पहले टैक्स या "
                "फ़ीस भरनी होती है।",
            ),
            T(
                "You're told you won a lottery, a phone, a car or a gift card you never entered for. To claim it "
                "you must pay a tax or fee first, or share your bank details.",
                "बताया जाता है कि आपने ऐसी लॉटरी, फ़ोन, कार या गिफ़्ट कार्ड जीता है जिसमें हिस्सा ही नहीं लिया। लेने के लिए पहले टैक्स "
                "या फ़ीस भरनी होती है, या बैंक की जानकारी देनी होती है।",
            ),
        ),
        signs=(T("Prize you never entered for", "बिना हिस्सा लिए इनाम"),),
        todo=(T("Real prizes never ask you to pay first", "असली इनाम में पहले पैसे नहीं माँगे जाते"),),
        rules=("lottery_prize", "points_expiry"),
    ),
    ScamType(
        id="toll",
        name=T("Unpaid toll and delivery-fee texts", "बकाया टोल और डिलीवरी फ़ीस वाले SMS"),
        how=T(
            "A text says you owe a small road toll, or a delivery fee for a parcel, and links to a payment page. "
            "The page steals your card details; the small amount is only bait. Very common in the US, UK, "
            "Canada and Australia.",
            "SMS में लिखा होता है कि आपका छोटा-सा टोल या पार्सल की डिलीवरी फ़ीस बकाया है, साथ में भुगतान का लिंक। वह पेज आपके "
            "कार्ड की जानकारी चुरा लेता है; छोटी रकम सिर्फ़ चारा है।",
        ),
        signs=(
            T("Small amount, a 'late fee' threat and a link", "छोटी रकम, 'लेट फ़ीस' की धमकी और एक लिंक"),
            T("Link that isn't the toll agency's or courier's real website", "लिंक जो टोल एजेंसी या कूरियर की असली वेबसाइट नहीं है"),
        ),
        todo=(
            T("Check your account only on the official website or app you already use", "अपना खाता सिर्फ़ उसी आधिकारिक वेबसाइट या ऐप पर देखें जो आप पहले से इस्तेमाल करते हैं"),
            T("Entered card details? Call your bank and block the card", "कार्ड की जानकारी डाल दी? बैंक को कॉल करके कार्ड ब्लॉक करवाएँ"),
        ),
        rules=("toll_unpaid", "missed_delivery"),
    ),
]

# Golden rules: scope "IN" only for India, "global" only elsewhere, "all" for everyone.
GOLDEN_RULES: list[tuple[str, Text]] = [
    ("IN", T("Never share an OTP, UPI PIN, CVV or password. Not even with 'bank staff' or 'police'.",
             "OTP, UPI PIN, CVV या पासवर्ड कभी न बताएं। 'बैंक वाले' या 'पुलिस' को भी नहीं।")),
    ("global", T("Never share a verification code, PIN, CVV or password. Not even with 'your bank' or 'the police'.",
                 "वेरिफ़िकेशन कोड, PIN, CVV या पासवर्ड कभी न बताएं। 'बैंक' या 'पुलिस' को भी नहीं।")),
    ("IN", T("A UPI PIN is only for sending money. You never need it to receive money.",
             "UPI PIN सिर्फ़ पैसे भेजने के लिए है। पैसे पाने के लिए कभी नहीं।")),
    ("all", T("Don't install apps from links or .apk files. Use only the official app store.",
              "लिंक या .apk फ़ाइल से ऐप न डालें। सिर्फ़ आधिकारिक ऐप स्टोर से।")),
    ("IN", T("Police never arrest anyone on a video call. 'Digital arrest' doesn't exist.",
             "पुलिस वीडियो कॉल पर गिरफ्तार नहीं करती। 'डिजिटल अरेस्ट' जैसा कुछ नहीं होता।")),
    ("global", T("No real agency asks you to pay with gift cards, crypto or a wire transfer.",
                 "कोई असली सरकारी विभाग गिफ़्ट कार्ड, क्रिप्टो या वायर ट्रांसफ़र से भुगतान नहीं माँगता।")),
    ("all", T("Hurry and secrecy are warning signs. Stop and talk to someone you trust.",
              "जल्दबाज़ी और 'किसी को मत बताना' खतरे के संकेत हैं। रुकें और किसी भरोसेमंद से बात करें।")),
    ("IN", T("Lost money? Call 1930 as soon as possible. The first hour matters most.",
             "पैसे चले गए? जितनी जल्दी हो सके 1930 पर कॉल करें। पहला घंटा सबसे ज़रूरी है।")),
    ("global", T("Lost money? Call your bank right away. The sooner you call, the better the chance to stop it.",
                 "पैसे चले गए? तुरंत अपने बैंक को कॉल करें। जितनी जल्दी, पैसा रुकने की उतनी उम्मीद।")),
]

_BY_RULE = {rule: entry.id for entry in GUIDE for rule in entry.rules}


def guide_ids_for(signal_ids: list[str]) -> list[str]:
    """Guide entries for the given signal ids (in order, without duplicates)."""
    out: list[str] = []
    for sid in signal_ids:
        gid = _BY_RULE.get(sid.split(":")[0])
        if gid and gid not in out:
            out.append(gid)
    return out


def guide_payload(lang: Lang, country: str = "IN") -> dict:
    """All scam types, and the golden rules that fit the user's country."""
    scope = "IN" if country.upper() == "IN" else "global"
    return {
        "scams": [entry.to_dict(lang, country) for entry in GUIDE],
        "rules": [r.get(lang) for s, r in GOLDEN_RULES if s in (scope, "all")],
    }
