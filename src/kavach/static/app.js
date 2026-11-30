"use strict";

const T = {
  hi: {
    tagline: "क्या यह मैसेज ठगी है? पूछिए।",
    micIdle: "बोलकर पूछें",
    micRecording: "सुन रहे हैं… रोकने के लिए दबाएँ",
    micWorking: "समझ रहे हैं…",
    micHint: "मैसेज पढ़कर सुनाइए, या बताइए कि उसमें क्या लिखा है।",
    or: "या",
    pasteLabel: "मैसेज यहाँ चिपकाएँ या लिखें",
    checkBtn: "जाँच करें",
    checking: "जाँच हो रही है…",
    why: "क्यों:",
    whatToDo: "क्या करें:",
    listen: "सुनें",
    responded: "अगर आप जवाब दे चुके हैं:",
    call1930: "पैसे गए? 1930 पर कॉल करें",
    reportOnline: "cybercrime.gov.in पर शिकायत",
    reportChakshu: "फ़्रॉड मैसेज/कॉल की रिपोर्ट (Chakshu)",
    copyComplaint: "शिकायत का टेक्स्ट कॉपी करें",
    copied: "कॉपी हो गया",
    installText: "Kavach को फ़ोन में जोड़ें, फिर WhatsApp में मैसेज पर लंबा दबाकर Share → Kavach से सीधे जाँचें।",
    installBtn: "होम स्क्रीन पर जोड़ें",
    howTitle: "कैसे इस्तेमाल करें",
    how1: "🎤 दबाकर मैसेज बोलें, या मैसेज यहाँ चिपकाएँ।",
    how2: "Kavach बताएगा कि यह ठगी है या नहीं, और जवाब बोलकर सुनाएगा।",
    how3: "WhatsApp से: मैसेज पर लंबा दबाएँ → Share → Kavach।",
    privacy: "आपके मैसेज सेव नहीं किए जाते।",
    howItWorks: "यह ठगी कैसे होती है, पढ़ें",
    rulesTitle: "6 सुनहरे नियम",
    commonTitle: "अभी चल रही आम ठगी",
    allScams: "सभी तरह की ठगी देखें →",
    faqTitle: "अक्सर पूछे जाने वाले सवाल",
    faq1q: "क्या Kavach मुफ़्त है?",
    faq1a: "हाँ, पूरी तरह मुफ़्त। कोई साइन-अप नहीं।",
    faq2q: "क्या मेरे मैसेज सेव होते हैं?",
    faq2a: "नहीं। मैसेज सिर्फ़ जाँच के लिए इस्तेमाल होता है और सेव नहीं किया जाता। AI को भेजने से पहले फ़ोन नंबर, आधार और कार्ड नंबर छुपा दिए जाते हैं।",
    faq3q: "Kavach कितना सही है?",
    faq3a: "Kavach आम ठगी के तरीके पहचानता है, लेकिन हर नई ठगी पकड़ना मुमकिन नहीं। इसलिए हम कभी 'सुरक्षित' नहीं कहते। शक हो तो पैसे न भेजें और किसी भरोसेमंद से पूछें।",
    faq4q: "क्या यह सरकारी ऐप है?",
    faq4a: "नहीं। Kavach एक स्वतंत्र, मुफ़्त टूल है। शिकायत के लिए यह आपको सरकारी हेल्पलाइन 1930, cybercrime.gov.in और Chakshu तक पहुँचाता है।",
    faq5q: "WhatsApp से सीधे कैसे जाँचें?",
    faq5a: "Android पर Chrome में Kavach खोलें → ⋮ → 'होम स्क्रीन पर जोड़ें'। फिर WhatsApp में मैसेज पर लंबा दबाएँ → Share → Kavach।",
    disclaimer: "Kavach सलाह देता है, गारंटी नहीं। शक हो तो पैसे न भेजें और OTP किसी को न बताएं।",
    verdict: { SCAM: "🔴 यह ठगी (स्कैम) है", SUSPICIOUS: "🟠 यह संदिग्ध है", NO_RED_FLAGS: "🟢 ठगी के आम संकेत नहीं मिले" },
    speakVerdict: { SCAM: "यह ठगी है।", SUSPICIOUS: "यह मैसेज संदिग्ध है।", NO_RED_FLAGS: "ठगी के आम संकेत नहीं मिले, फिर भी सावधान रहें।" },
    speakWhy: "क्योंकि",
    speakDo: "आप क्या करें:",
    errEmpty: "पहले मैसेज लिखें या बोलें।",
    errNetwork: "सर्वर से जुड़ नहीं पाए। थोड़ी देर बाद फिर कोशिश करें।",
    errBusy: "बहुत ज़्यादा जाँचें हो गईं, एक मिनट रुककर फिर कोशिश करें।",
    errMic: "माइक नहीं चल रहा। ब्राउज़र में माइक की अनुमति दें, या मैसेज लिखकर भेजें।",
    errVoice: "आवाज़ समझ नहीं आई। फिर से बोलें या मैसेज लिखें।",
    slow: "सर्वर जाग रहा है, पहली बार में एक मिनट तक लग सकता है…",
    complaint: (msg, verdict) =>
      `मुझे ${new Date().toLocaleDateString("hi-IN")} को यह संदिग्ध मैसेज मिला:\n\n"${msg}"\n\nKavach के अनुसार: ${verdict}`,
  },
  en: {
    tagline: "Is this message a scam? Ask.",
    micIdle: "Tap and speak",
    micRecording: "Listening… tap to stop",
    micWorking: "Understanding…",
    micHint: "Read the message out loud, or describe what it says.",
    or: "or",
    pasteLabel: "Paste or type the message here",
    checkBtn: "Check",
    checking: "Checking…",
    why: "Why:",
    whatToDo: "What to do:",
    listen: "Listen",
    responded: "If you already responded:",
    call1930: "Lost money? Call 1930",
    reportOnline: "Report at cybercrime.gov.in",
    reportChakshu: "Report fraud SMS/calls (Chakshu)",
    copyComplaint: "Copy complaint text",
    copied: "Copied",
    installText: "Add Kavach to your phone. Then in WhatsApp, long-press a message → Share → Kavach to check it.",
    installBtn: "Add to home screen",
    howTitle: "How to use",
    how1: "Tap 🎤 and speak the message, or paste it here.",
    how2: "Kavach tells you if it's a scam and reads the answer out loud.",
    how3: "From WhatsApp: long-press the message → Share → Kavach.",
    privacy: "Your messages are not stored.",
    howItWorks: "Read how this scam works",
    rulesTitle: "6 golden rules",
    commonTitle: "Common scams right now",
    allScams: "See all scam types →",
    faqTitle: "Questions",
    faq1q: "Is Kavach free?",
    faq1a: "Yes, completely free. No sign-up.",
    faq2q: "Are my messages stored?",
    faq2a: "No. The message is only used for the check and isn't saved. Phone, Aadhaar and card numbers are hidden before anything is sent to the AI.",
    faq3q: "How accurate is it?",
    faq3a: "Kavach recognises common scam patterns, but no tool catches every new trick. That's why it never says 'safe'. If in doubt, don't pay and ask someone you trust.",
    faq4q: "Is this a government app?",
    faq4a: "No. Kavach is an independent, free tool. For complaints it points you to the official 1930 helpline, cybercrime.gov.in and Chakshu.",
    faq5q: "How do I check straight from WhatsApp?",
    faq5a: "On Android, open Kavach in Chrome → ⋮ → 'Add to home screen'. Then in WhatsApp, long-press a message → Share → Kavach.",
    disclaimer: "Kavach gives guidance, not a guarantee. If in doubt, don't pay and never share your OTP.",
    verdict: { SCAM: "🔴 This is a SCAM", SUSPICIOUS: "🟠 This looks suspicious", NO_RED_FLAGS: "🟢 No common scam signs found" },
    speakVerdict: { SCAM: "This is a scam.", SUSPICIOUS: "This message looks suspicious.", NO_RED_FLAGS: "No common scam signs found, but stay careful." },
    speakWhy: "Because",
    speakDo: "What you should do:",
    errEmpty: "Type or speak the message first.",
    errNetwork: "Couldn't reach the server. Please try again shortly.",
    errBusy: "Too many checks right now. Wait a minute and try again.",
    errMic: "Microphone isn't working. Allow microphone access, or type the message.",
    errVoice: "Couldn't understand the audio. Try again or type the message.",
    slow: "The server is waking up, the first check can take up to a minute…",
    complaint: (msg, verdict) =>
      `On ${new Date().toLocaleDateString("en-IN")} I received this suspicious message:\n\n"${msg}"\n\nKavach result: ${verdict}`,
  },
};

const $ = (id) => document.getElementById(id);
// Hindi by default on Indian phones, unless the user picked a language before.
const browserLang = navigator.language || "";
let lang = localStorage.getItem("lang") || (browserLang.startsWith("hi") || browserLang.endsWith("-IN") ? "hi" : "en");
let lastResult = null;
let lastText = "";

function t(key) {
  return T[lang][key];
}

function applyLanguage() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-lang]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === lang)));
  $("text").placeholder = lang === "hi" ? "जैसे: आपका बिजली कनेक्शन आज रात कट जाएगा…" : "e.g. Your electricity will be disconnected tonight…";
  if (lastResult) render(lastResult);
  loadGuide();
}

async function loadGuide() {
  try {
    const data = await KavachGuide.load(lang);
    KavachGuide.renderRules($("home-rules"), data.rules);
    KavachGuide.renderScams($("home-scams"), data.scams.filter((s) => s.common), lang);
  } catch {
    // The checker still works without the guide.
  }
}

function showError(message) {
  const el = $("error");
  el.textContent = message;
  el.hidden = !message;
}

// ---- checking ----

async function check(text) {
  text = (text || "").trim();
  if (!text) return showError(t("errEmpty"));
  showError("");
  lastText = text;
  const btn = $("check");
  btn.disabled = true;
  btn.textContent = t("checking");
  const slowTimer = setTimeout(() => showError(t("slow")), 6000);
  try {
    const res = await fetch("/check", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, lang }),
    });
    if (res.status === 429) return showError(t("errBusy"));
    if (!res.ok) throw new Error(res.status);
    const data = await res.json();
    showError("");
    lastResult = data;
    render(data);
    speak(data);
  } catch (e) {
    showError(t("errNetwork"));
  } finally {
    clearTimeout(slowTimer);
    btn.disabled = false;
    btn.textContent = t("checkBtn");
  }
}

function render(data) {
  const box = $("result");
  const cls = { SCAM: "scam", SUSPICIOUS: "suspicious", NO_RED_FLAGS: "clear" }[data.verdict_label];
  box.className = `result ${cls}`;
  $("verdict").textContent = t("verdict")[data.verdict_label];
  $("scam-type").textContent = data.scam_type && data.verdict_label !== "NO_RED_FLAGS" ? data.scam_type : "";
  fillList($("reasons"), data.reasons);
  fillList($("advice"), data.advice);
  const flagged = data.verdict_label !== "NO_RED_FLAGS";
  const topics = data.risk_topics || [];
  fillList($("responded"), data.if_responded);
  $("responded-box").hidden = !(data.if_responded || []).length;
  // The 1930 helpline is for financial fraud, so only offer it when money or bank details are involved.
  $("call-1930").hidden = !(topics.includes("money") || topics.includes("credentials"));
  $("report").hidden = !flagged;
  const gid = (data.guide_ids || [])[0];
  $("guide-link").hidden = !gid;
  if (gid) $("guide-link").href = `/guide#scam-${gid}`;
  box.hidden = false;
  box.scrollIntoView({ behavior: "smooth", block: "start" });
}

function fillList(ul, items) {
  ul.replaceChildren(
    ...(items || []).map((text) => {
      const li = document.createElement("li");
      li.textContent = text;
      return li;
    })
  );
}

// ---- speaking the answer (browser text-to-speech) ----

function speechText(data) {
  const parts = [t("speakVerdict")[data.verdict_label]];
  if (data.reasons?.length) parts.push(t("speakWhy"), ...data.reasons);
  if (data.advice?.length) parts.push(t("speakDo"), ...data.advice);
  if (data.if_responded?.length) parts.push(t("responded"), ...data.if_responded);
  // Drop emojis and symbols so the voice doesn't read them out.
  return parts.join(". ").replace(/[\p{Extended_Pictographic}‍️]/gu, "").replace(/\.\s*\./g, ".");
}

function pickVoice(code) {
  const voices = speechSynthesis.getVoices();
  return voices.find((v) => v.lang === code) || voices.find((v) => v.lang.startsWith(code.slice(0, 2)));
}

function speak(data) {
  if (!("speechSynthesis" in window)) return;
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(speechText(data));
  const code = lang === "hi" ? "hi-IN" : "en-IN";
  u.lang = code;
  const voice = pickVoice(code);
  if (voice) u.voice = voice;
  u.rate = 0.9;
  speechSynthesis.speak(u);
}

// ---- voice input (recorded in the browser, transcribed on the server) ----

let recorder = null;
let chunks = [];

async function toggleRecording() {
  if (recorder && recorder.state === "recording") {
    recorder.stop();
    return;
  }
  if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) return showError(t("errMic"));
  let stream;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ audio: true });
  } catch {
    return showError(t("errMic"));
  }
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  showError("");
  chunks = [];
  recorder = new MediaRecorder(stream);
  recorder.ondataavailable = (e) => e.data.size && chunks.push(e.data);
  recorder.onstop = async () => {
    stream.getTracks().forEach((tr) => tr.stop());
    setMic("working");
    await sendAudio(new Blob(chunks, { type: recorder.mimeType || "audio/webm" }));
    setMic("idle");
  };
  recorder.start();
  setMic("recording");
  // Stop automatically after 60 seconds.
  setTimeout(() => recorder && recorder.state === "recording" && recorder.stop(), 60000);
}

function setMic(state) {
  const mic = $("mic");
  mic.classList.toggle("recording", state === "recording");
  mic.disabled = state === "working";
  $("mic-label").textContent = t({ idle: "micIdle", recording: "micRecording", working: "micWorking" }[state]);
}

async function sendAudio(blob) {
  const ext = (blob.type.split("/")[1] || "webm").split(";")[0];
  const form = new FormData();
  form.append("audio", blob, `voice.${ext}`);
  form.append("lang", lang);
  try {
    const res = await fetch("/transcribe", { method: "POST", body: form });
    if (res.status === 429) return showError(t("errBusy"));
    if (!res.ok) return showError(t("errVoice"));
    const { text } = await res.json();
    if (!text) return showError(t("errVoice"));
    $("text").value = text;
    await check(text);
  } catch {
    showError(t("errNetwork"));
  }
}

// ---- report helpers ----

async function copyComplaint() {
  if (!lastResult) return;
  const text = t("complaint")(lastText, t("verdict")[lastResult.verdict_label].replace(/^\S+\s/, ""));
  try {
    await navigator.clipboard.writeText(text);
    const label = $("copy").querySelector("span");
    label.textContent = t("copied");
    setTimeout(() => (label.textContent = t("copyComplaint")), 2000);
  } catch {
    showError(text);
  }
}

// ---- install (PWA) ----

let installEvent = null;
window.addEventListener("beforeinstallprompt", (e) => {
  e.preventDefault();
  installEvent = e;
  $("install").hidden = false;
});

// ---- startup ----

document.querySelectorAll("[data-lang]").forEach((b) =>
  b.addEventListener("click", () => {
    lang = b.dataset.lang;
    localStorage.setItem("lang", lang);
    applyLanguage();
  })
);
$("check").addEventListener("click", () => check($("text").value));
$("mic").addEventListener("click", toggleRecording);
$("listen").addEventListener("click", () => lastResult && speak(lastResult));
$("copy").addEventListener("click", copyComplaint);
$("install-btn").addEventListener("click", async () => {
  if (!installEvent) return;
  installEvent.prompt();
  await installEvent.userChoice;
  installEvent = null;
  $("install").hidden = true;
});
if ("speechSynthesis" in window) speechSynthesis.onvoiceschanged = () => {};

applyLanguage();

// Text shared from another app (e.g. WhatsApp → Share → Kavach) arrives as ?text=...
const params = new URLSearchParams(location.search);
const shared = [params.get("title"), params.get("text"), params.get("url")].filter(Boolean).join("\n");
if (shared) {
  $("text").value = shared;
  history.replaceState(null, "", "/");
  check(shared);
}

if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
