"use strict";

const S = {
  hi: {
    back: "← जाँच पर वापस",
    title: "Kavach के आँकड़े",
    intro: "पिछले 30 दिनों में Kavach पर जाँचे गए मैसेज। कोई मैसेज या नंबर सेव नहीं होता, सिर्फ़ गिनती।",
    off: "इस सर्वर पर आँकड़े अभी चालू नहीं हैं।",
    total: "जाँचे गए मैसेज",
    verdicts: "नतीजे",
    types: "सबसे ज़्यादा दिखी ठगी",
    sources: "कैसे जाँचे गए",
    countries: "देश",
    feedback: "लोगों की राय",
    feedbackText: (h, w) => `👍 ${h} लोगों ने जवाब सही बताया · 👎 ${w} ने गलत`,
    none: "अभी कोई डेटा नहीं।",
    privacy: "हम मैसेज का टेक्स्ट, लिंक, फ़ोन नंबर या IP पता सेव नहीं करते।",
    verdict: { SCAM: "ठगी", SUSPICIOUS: "संदिग्ध", NO_RED_FLAGS: "संकेत नहीं मिले" },
    source: { web: "लिखकर", voice: "बोलकर", image: "स्क्रीनशॉट", telegram: "Telegram", api: "API" },
  },
  en: {
    back: "← Back to checker",
    title: "Kavach stats",
    intro: "Messages checked with Kavach in the last 30 days. No message or number is stored, only counts.",
    off: "Stats are not turned on for this server yet.",
    total: "Messages checked",
    verdicts: "Verdicts",
    types: "Most seen scam types",
    sources: "How people checked",
    countries: "Countries",
    feedback: "Feedback",
    feedbackText: (h, w) => `👍 ${h} said the answer was right · 👎 ${w} said it was wrong`,
    none: "No data yet.",
    privacy: "We don't store message text, links, phone numbers or IP addresses.",
    verdict: { SCAM: "Scam", SUSPICIOUS: "Suspicious", NO_RED_FLAGS: "No red flags" },
    source: { web: "Typed", voice: "Voice", image: "Screenshot", telegram: "Telegram", api: "API" },
  },
};

// Stats labels exist in English and Hindi; other languages use English.
const lang = () => (KavachPrefs.lang === "hi" ? "hi" : "en");
const COUNTRY_NAMES = { IN: "🇮🇳 India", US: "🇺🇸 US", GB: "🇬🇧 UK", CA: "🇨🇦 Canada", AU: "🇦🇺 Australia", SG: "🇸🇬 Singapore", OTHER: "🌍 Other" };
const $ = (id) => document.getElementById(id);

function bars(ul, counts, label, cls) {
  const entries = Object.entries(counts || {});
  if (!entries.length) {
    const li = document.createElement("li");
    li.textContent = S[lang()].none;
    return ul.replaceChildren(li);
  }
  const max = Math.max(...entries.map(([, n]) => n));
  ul.replaceChildren(
    ...entries.map(([key, n]) => {
      const li = document.createElement("li");
      const name = document.createElement("span");
      name.textContent = label(key);
      const bar = document.createElement("span");
      bar.className = "bar " + (cls ? cls(key) : "");
      bar.style.width = `${Math.max(2, (n / max) * 100)}%`;
      const count = document.createElement("span");
      count.textContent = n;
      li.append(name, bar, count);
      return li;
    })
  );
}

async function show() {
  const L = S[lang()];
  document.documentElement.lang = lang();
  $("s-back").textContent = L.back;
  $("s-title").textContent = L.title;
  $("s-intro").textContent = L.intro;
  $("s-privacy").textContent = L.privacy;
  $("s-total-label").textContent = L.total;
  $("s-verdicts-label").textContent = L.verdicts;
  $("s-types-label").textContent = L.types;
  $("s-sources-label").textContent = L.sources;
  $("s-countries-label").textContent = L.countries;
  $("s-feedback-label").textContent = L.feedback;

  const [stats, guide] = await Promise.all([
    fetch("/api/stats").then((r) => r.json()),
    KavachGuide.load(lang(), "IN").catch(() => ({ scams: [] })),
  ]);
  if (!stats.enabled) {
    $("s-off").textContent = L.off;
    $("s-off").hidden = false;
    return;
  }
  const names = Object.fromEntries(guide.scams.map((s) => [s.id, s.name]));
  $("s-data").hidden = false;
  $("s-total").textContent = stats.total;

  const days = Object.values(stats.per_day || {});
  const maxDay = Math.max(1, ...days);
  $("s-days").replaceChildren(
    ...days.map((n) => {
      const bar = document.createElement("span");
      bar.style.height = `${(n / maxDay) * 100}%`;
      return bar;
    })
  );

  const verdictCls = { SCAM: "scam", SUSPICIOUS: "suspicious", NO_RED_FLAGS: "clear" };
  bars($("s-verdicts"), stats.by_verdict, (k) => L.verdict[k] || k, (k) => verdictCls[k]);
  bars($("s-types"), stats.by_scam_type, (k) => names[k] || k);
  bars($("s-sources"), stats.by_source, (k) => L.source[k] || k);
  bars($("s-countries"), stats.by_country || {}, (k) => COUNTRY_NAMES[k] || k);
  $("s-feedback").textContent = L.feedbackText(stats.feedback.helpful, stats.feedback.wrong);
}

KavachPrefs.bind(() => show());
show().catch(() => {
  $("s-off").textContent = S[lang()].off;
  $("s-off").hidden = false;
});
