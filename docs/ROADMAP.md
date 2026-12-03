# Roadmap

Goal: anyone, starting with people in India who aren't comfortable typing or reading English,
can check a suspicious message without leaving WhatsApp, hear the answer in their language,
and know what to do next, with the right helplines for where they live.

Constraints: free for users, cheap to run, no message storage by default.

## Done

- Rule engine (en / hi / Hinglish) and offline link checks
- Optional LLM explanation (Groq free tier or Claude), masked input, can only make the verdict stricter
- Telegram bot, FastAPI `/check`
- Deployed on Render (webhook mode), CI on GitHub Actions
- v0.2: screenshots, domain age and short links, stats and feedback, Telegram photos and voice notes
- v0.4: evaluation on a public dataset, trained model, disguised-word clean-up
- v0.3: five languages (en, hi, es, pt, fr), help for India, US, UK, Canada, Australia and Singapore,
  rules for scams outside India, redesigned page with dark mode

## Phase 1: usable by normal people

- [x] Web app (PWA), mobile-first, large text, Hindi/English
- [x] Voice input: record a question or read the message out loud (Groq Whisper)
- [x] Spoken answers (browser text-to-speech), replay button
- [x] Appears in the Android share menu, so text can be shared straight from WhatsApp
- [x] Screenshot input: upload or share an image, text is read with a vision model
- [x] "What to do now" actions: call 1930, cybercrime.gov.in, Chakshu, copy a ready-made complaint
- [x] Landing section, FAQ and privacy notice
- [x] Basic rate limiting
- [x] Scam guide: 17 common scam types (en/hi) with warning signs and what to do, golden rules, FAQ
- [x] Next steps that match the risk (money, OTP/PIN, Aadhaar/PAN, app install)

## Phase 2: smarter checks

- [x] Domain age (RDAP) and short-link expansion
- [ ] Google Safe Browsing / PhishTank lookup (needs an API key)
- [x] Voice notes and photos in the Telegram bot
- [x] Telegram bot in five languages (default: the user's Telegram app language) with a country picker
- [ ] Voice notes shared from WhatsApp into the web app (share target for audio)
- [x] Spanish, Portuguese and French (page, advice, help, LLM explanation)
- [ ] More Indian languages: Marathi, Bengali, Tamil, Telugu, Gujarati
- [ ] More countries: Philippines, Nigeria, Brazil, UAE, Germany (official helplines first)
- [ ] Translate the scam guide and rule reasons beyond English and Hindi
- [ ] Phone number reputation from user reports

## Phase 3: community

- [x] Anonymous stats in SQLite / PostgreSQL (verdict and rule ids only, no message text)
- [ ] Opt-in: let users donate the message text to build a labelled dataset
- [x] Public stats page (`/stats`): checks per day, verdicts, top scam types
- [ ] Weekly "scam alerts" written from the trends
- [ ] Family mode: set it up for parents, send alerts about trending scams
- [x] 👍 / 👎 feedback on each answer

## Phase 4: production

- [ ] Hosted PostgreSQL (Neon free tier) so stats survive restarts
- [x] Public dataset evaluation with a locked test split; rules vs trained model vs LLM
      ([EVALUATION.md](EVALUATION.md))
- [x] TF-IDF + logistic regression model as a supporting signal; disguised-word clean-up
- [ ] Hindi / Hinglish test set of real messages (tooling done: `scripts/collect.py`,
      `data/real/README.md`; collecting ~150 scams + ~150 genuine); then try IndicBERT / MuRIL
- [ ] Admin dashboard (checks per day, false alarms, top scam types)
- [x] Load test (locust) and a scaling plan: [SCALING.md](SCALING.md)
- [ ] Redis for rate limits and caches, so several instances can run behind a load balancer
- [x] Cache LLM answers by message hash; fall back to a second Groq model when rate-limited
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
