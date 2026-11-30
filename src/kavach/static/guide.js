"use strict";

// Scam guide rendering, shared by the home page and /guide.
const KavachGuide = (() => {
  const cache = {};
  const LABELS = {
    hi: { signs: "पहचान कैसे करें", todo: "क्या करें", title: "ठगी के आम तरीके", rules: "6 सुनहरे नियम", back: "← जाँच पर वापस", intro: "भारत में अभी चल रही आम ठगी, आसान भाषा में। किसी पर टैप करके पूरी जानकारी देखें।" },
    en: { signs: "Warning signs", todo: "What to do", title: "Common scams", rules: "6 golden rules", back: "← Back to checker", intro: "Common scams in India right now, in plain words. Tap one to read more." },
  };

  async function load(lang) {
    if (!cache[lang]) {
      const res = await fetch(`/api/guide?lang=${lang}`);
      if (!res.ok) throw new Error(res.status);
      cache[lang] = await res.json();
    }
    return cache[lang];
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
    const L = LABELS[lang];
    container.replaceChildren(
      ...scams.map((s) => {
        const d = el("details", "", "scam");
        d.id = `scam-${s.id}`;
        d.append(el("summary", s.name), el("p", s.how), el("h4", L.signs), list(s.signs), el("h4", L.todo), list(s.todo));
        return d;
      })
    );
  }

  return { load, renderRules, renderScams, LABELS };
})();

// Stand-alone /guide page.
if (document.getElementById("guide-page")) {
  let lang = localStorage.getItem("lang") || ((navigator.language || "").startsWith("hi") || (navigator.language || "").endsWith("-IN") ? "hi" : "en");

  async function show() {
    document.documentElement.lang = lang;
    const L = KavachGuide.LABELS[lang];
    document.getElementById("g-title").textContent = L.title;
    document.getElementById("g-intro").textContent = L.intro;
    document.getElementById("g-rules-title").textContent = L.rules;
    document.getElementById("g-back").textContent = L.back;
    document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === lang)));
    try {
      const data = await KavachGuide.load(lang);
      KavachGuide.renderRules(document.getElementById("g-rules"), data.rules);
      KavachGuide.renderScams(document.getElementById("g-scams"), data.scams, lang);
      // Open the entry linked from a result, e.g. /guide#scam-kyc
      const target = location.hash && document.querySelector(location.hash);
      if (target && target.tagName === "DETAILS") {
        target.open = true;
        target.scrollIntoView({ block: "start" });
      }
    } catch {
      document.getElementById("g-scams").textContent = lang === "hi" ? "जानकारी लोड नहीं हो पाई।" : "Couldn't load the guide.";
    }
  }

  document.querySelectorAll("[data-lang]").forEach((b) =>
    b.addEventListener("click", () => {
      lang = b.dataset.lang;
      localStorage.setItem("lang", lang);
      show();
    })
  );
  show();
}
