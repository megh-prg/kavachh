"use strict";

// Language and country, shared by every page. Chosen values are kept in localStorage.
const KavachPrefs = (() => {
  const LANGS = [
    ["en", "English"],
    ["hi", "हिंदी"],
    ["es", "Español"],
    ["pt", "Português"],
    ["fr", "Français"],
  ];
  // Same codes as regions.py. OTHER = general advice (call your bank, report to police).
  const COUNTRIES = [
    ["IN", "🇮🇳 India"],
    ["US", "🇺🇸 United States"],
    ["GB", "🇬🇧 United Kingdom"],
    ["CA", "🇨🇦 Canada"],
    ["AU", "🇦🇺 Australia"],
    ["SG", "🇸🇬 Singapore"],
    ["OTHER", "🌍 Other country"],
  ];
  const CODES = COUNTRIES.map(([c]) => c);
  const TZ = {
    "Asia/Kolkata": "IN", "Asia/Calcutta": "IN", "Europe/London": "GB", "Asia/Singapore": "SG",
  };
  const TZ_PREFIX = [
    ["Australia/", "AU"],
    ["America/Toronto", "CA"], ["America/Vancouver", "CA"], ["America/Edmonton", "CA"],
    ["America/Winnipeg", "CA"], ["America/Halifax", "CA"], ["America/St_Johns", "CA"], ["America/Regina", "CA"],
    ["America/New_York", "US"], ["America/Chicago", "US"], ["America/Denver", "US"], ["America/Los_Angeles", "US"],
    ["America/Phoenix", "US"], ["America/Anchorage", "US"], ["America/Detroit", "US"], ["Pacific/Honolulu", "US"],
  ];

  function detectCountry() {
    let tz = "";
    try {
      tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
    } catch {}
    if (TZ[tz]) return TZ[tz];
    const hit = TZ_PREFIX.find(([p]) => tz.startsWith(p));
    if (hit) return hit[1];
    const region = (navigator.language || "").split("-")[1]?.toUpperCase();
    if (region && CODES.includes(region)) return region;
    return tz ? "OTHER" : "IN";
  }

  function detectLang() {
    const nav = (navigator.language || "en").toLowerCase();
    const base = nav.split("-")[0];
    if (LANGS.some(([c]) => c === base) && base !== "en") return base;
    // Hindi by default on Indian phones.
    return nav.endsWith("-in") || detectCountry() === "IN" ? "hi" : "en";
  }

  let lang = localStorage.getItem("lang") || detectLang();
  if (!LANGS.some(([c]) => c === lang)) lang = "en";
  let country = localStorage.getItem("country") || detectCountry();
  if (!CODES.includes(country)) country = "OTHER";

  function fill(select, options, value, onChange) {
    if (!select) return;
    select.replaceChildren(
      ...options.map(([code, name]) => {
        const o = document.createElement("option");
        o.value = code;
        o.textContent = name;
        return o;
      })
    );
    select.value = value;
    select.addEventListener("change", () => onChange(select.value));
  }

  return {
    get lang() { return lang; },
    get country() { return country; },
    setLang(v) { lang = v; localStorage.setItem("lang", v); },
    setCountry(v) { country = v; localStorage.setItem("country", v); },
    // Wire up the header pickers; onChange re-renders the page.
    bind(onChange) {
      fill(document.getElementById("lang-select"), LANGS, lang, (v) => { this.setLang(v); onChange(); });
      fill(document.getElementById("country-select"), COUNTRIES, country, (v) => { this.setCountry(v); onChange(); });
    },
  };
})();

// Scam guide rendering, shared by the home page and /guide.
const KavachGuide = (() => {
  const cache = {};
  const LABELS = {
    hi: { signs: "पहचान कैसे करें", todo: "क्या करें", title: "ठगी के आम तरीके", rules: "सुनहरे नियम", back: "← जाँच पर वापस", intro: "अभी चल रही आम ठगी, आसान भाषा में। किसी पर टैप करके पूरी जानकारी देखें।", error: "जानकारी लोड नहीं हो पाई।" },
    en: { signs: "Warning signs", todo: "What to do", title: "Common scams", rules: "Golden rules", back: "← Back to checker", intro: "Common scams right now, in plain words. Tap one to read more.", error: "Couldn't load the guide." },
    es: { signs: "Señales de alerta", todo: "Qué hacer", title: "Estafas comunes", rules: "Reglas de oro", back: "← Volver al verificador", intro: "Estafas comunes ahora mismo, en palabras sencillas (en inglés). Toca una para leer más.", error: "No se pudo cargar la guía." },
    pt: { signs: "Sinais de alerta", todo: "O que fazer", title: "Golpes comuns", rules: "Regras de ouro", back: "← Voltar ao verificador", intro: "Golpes comuns agora, em palavras simples (em inglês). Toque em um para ler mais.", error: "Não foi possível carregar o guia." },
    fr: { signs: "Signes d'alerte", todo: "Que faire", title: "Arnaques courantes", rules: "Règles d'or", back: "← Retour au vérificateur", intro: "Les arnaques courantes en ce moment, en mots simples (en anglais). Touchez-en une pour en savoir plus.", error: "Impossible de charger le guide." },
  };

  async function load(lang, country) {
    const key = `${lang}:${country === "IN" ? "IN" : "global"}`;
    if (!cache[key]) {
      const res = await fetch(`/api/guide?lang=${lang}&country=${country}`);
      if (!res.ok) throw new Error(res.status);
      cache[key] = await res.json();
    }
    return cache[key];
  }

  // Outside India, show the scams that happen everywhere (not UPI, Aadhaar, ...).
  function forCountry(scams, country) {
    return country === "IN" ? scams : scams.filter((s) => s.everywhere);
  }

  function el(tag, text, cls) {
    const node = document.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }

  function list(items, cls) {
    const ul = el("ul", "", cls);
    items.forEach((item) => ul.append(el("li", item)));
    return ul;
  }

  function renderRules(container, rules) {
    container.replaceChildren(list(rules, "golden"));
  }

  function renderScams(container, scams, lang) {
    const L = LABELS[lang] || LABELS.en;
    container.replaceChildren(
      ...scams.map((s) => {
        const d = el("details", "", "scam");
        d.id = `scam-${s.id}`;
        d.append(el("summary", s.name), el("p", s.how), el("h4", L.signs), list(s.signs), el("h4", L.todo), list(s.todo));
        return d;
      })
    );
  }

  return { load, forCountry, renderRules, renderScams, LABELS };
})();

// Stand-alone /guide page.
if (document.getElementById("guide-page")) {
  async function show() {
    const { lang, country } = KavachPrefs;
    const L = KavachGuide.LABELS[lang] || KavachGuide.LABELS.en;
    document.documentElement.lang = lang;
    document.getElementById("g-title").textContent = L.title;
    document.getElementById("g-intro").textContent = L.intro;
    document.getElementById("g-rules-title").textContent = L.rules;
    document.getElementById("g-back").textContent = L.back;
    try {
      const data = await KavachGuide.load(lang, country);
      KavachGuide.renderRules(document.getElementById("g-rules"), data.rules);
      // A result can link to any entry, so keep it even if it's India-only.
      const wanted = location.hash.replace("#scam-", "");
      const scams = data.scams.filter((s) => KavachGuide.forCountry([s], country).length || s.id === wanted);
      KavachGuide.renderScams(document.getElementById("g-scams"), scams, lang);
      // Open the entry linked from a result, e.g. /guide#scam-kyc
      const target = location.hash && document.querySelector(location.hash);
      if (target && target.tagName === "DETAILS") {
        target.open = true;
        target.scrollIntoView({ block: "start" });
      }
    } catch {
      document.getElementById("g-scams").textContent = L.error;
    }
  }

  KavachPrefs.bind(show);
  show();
}
