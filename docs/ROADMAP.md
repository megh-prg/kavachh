# Roadmap

Goal: anyone in India, including people who aren't comfortable typing or reading English,
can check a suspicious message without leaving WhatsApp, hear the answer in their language,
and know what to do next.

Constraints: free for users, cheap to run, no message storage by default.

## Done (v0.1)

- Rule engine (en / hi / Hinglish) and offline link checks
- Optional LLM explanation (Groq free tier or Claude), masked input, can only make the verdict stricter
- Telegram bot, FastAPI `/check`
- Deployed on Render (webhook mode), CI on GitHub Actions

## Phase 1: usable by normal people

- [x] Web app (PWA), mobile-first, large text, Hindi/English
- [x] Voice input: record a question or read the message out loud (Groq Whisper)
- [x] Spoken answers (browser text-to-speech), replay button
- [x] Appears in the Android share menu, so text can be shared straight from WhatsApp
- [ ] Screenshot input (share an image, text is read from it)
- [x] "What to do now" actions: call 1930, cybercrime.gov.in, Chakshu, copy a ready-made complaint
- [ ] Landing section and privacy notice
- [x] Basic rate limiting
- [x] Scam guide: 17 common scam types (en/hi) with warning signs and what to do, golden rules, FAQ
- [x] Next steps that match the risk (money, OTP/PIN, Aadhaar/PAN, app install)

## Phase 2: smarter checks

- [ ] Domain age (WHOIS/RDAP), follow short links, Safe Browsing lookup
- [ ] Voice notes shared from WhatsApp
- [ ] More languages: Marathi, Bengali, Tamil, Telugu, Gujarati
- [ ] Phone number reputation from user reports

## Phase 3: community

- [ ] Anonymous scam reports in PostgreSQL (opt-in)
- [ ] Public "scam alerts" page with weekly trends
- [ ] Family mode: set it up for parents, send alerts about trending scams
- [ ] 👍 / 👎 feedback on each answer

## Phase 4: production

- [ ] Labelled dataset of real messages; compare rules, LLM and a small trained classifier
- [ ] Admin dashboard (checks per day, false alarms, top scam types)
- [ ] Error monitoring, always-on hosting
- [ ] Privacy policy, automatic data deletion (DPDP Act)
- [ ] Android app with a floating "check my screen" button (screenshot + spoken answer)
- [ ] WhatsApp bot (Cloud API) once there are regular users

## Outreach (after real usage)

1. Hackathons / challenges (Smart India Hackathon, college innovation cells)
2. Pilot with a senior-citizen group, RWA or college
3. Local police cyber cell awareness drives
4. Incubators (Startup India, MeitY programmes), bank fraud-awareness teams

Rule: no government names or logos in the product's branding.
