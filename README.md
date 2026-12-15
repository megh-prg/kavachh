# Kavach

[![CI](https://github.com/megh-prg/kavachh/actions/workflows/ci.yml/badge.svg)](https://github.com/megh-prg/kavachh/actions/workflows/ci.yml)

**Is this message a scam?** Kavach checks a suspicious message and explains why, in plain words, in
English, Hindi, Spanish, Portuguese or French. You can type it, paste it, upload a screenshot, share it from
WhatsApp, or just say it out loud, and the answer is read back to you. It was built for India first and now
gives the right helplines for the US, UK, Canada, Australia and Singapore too.

**Live:** [kavach-ofnj.onrender.com](https://kavach-ofnj.onrender.com) · **Telegram:** [@kavacchh_bot](https://t.me/kavacchh_bot) · **Scam guide:** [/guide](https://kavach-ofnj.onrender.com/guide) · **Stats:** [/stats](https://kavach-ofnj.onrender.com/stats)

> Hosted on a free tier, so the first request after a quiet period can take up to a minute.

| Check a message | The answer, with why and what to do |
| --- | --- |
| ![Home: paste, speak or share a screenshot](docs/screenshots/home.png) | ![A fake SBI KYC message marked as a scam](docs/screenshots/verdict-en.png) |
| **Same check in Hindi** | **Scam guide** |
| ![The same verdict in Hindi](docs/screenshots/verdict-hi.png) | ![Common scams and golden rules](docs/screenshots/guide.png) |

## Why

Indians lose thousands of crores a year to cyber fraud: fake KYC and electricity-bill messages, "digital
arrest" calls, UPI QR tricks, trading-app groups, fake loan offers. Government portals let you *report* a
scam, but nothing tells you, in your own language and right away, whether the message in front of you is one.
Kavach is built for the people most often targeted: parents, grandparents and first-time smartphone users.

The same tricks run everywhere (unpaid-toll texts in the US, "Hi Mum" messages in the UK, fake delivery fees,
tech-support calls), so the checks work for any country, and the help it shows depends on where you are.

## Features

- **Five languages:** English, Hindi, Spanish, Portuguese and French, picked from the phone's settings
- **Help for your country:** 1930 and cybercrime.gov.in in India; ReportFraud.ftc.gov and 7726 in the US;
  Report Fraud and 7726 in the UK; the Anti-Fraud Centre in Canada; Scamwatch and IDCARE in Australia;
  ScamShield 1799 in Singapore; general bank-first advice anywhere else
- **Voice-first:** tap the mic and read the message out loud; the verdict is spoken back in your language
- **Screenshots:** upload or share a screenshot; the text is read with a vision model and checked
- **Works from WhatsApp:** install the web app on Android and it appears in the share menu (text or images)
- **Clear verdict:** `SCAM`, `SUSPICIOUS` or `NO_RED_FLAGS` (never "safe"), with reasons in plain words
- **Next steps that fit the situation:** the money helpline only when money is involved, block your card if a
  code was shared, lock Aadhaar biometrics (India) or watch for new accounts if ID was shared
- **Live link checks:** flags websites registered in the last few weeks and follows short links
  (bit.ly, tinyurl) to check where they really go
- **Scam guide:** 18 common scams with warning signs and what to do; outside India it shows the ones that
  happen everywhere
- **👍 / 👎 feedback and a public stats page:** counts only, no message text is stored
- **Telegram bot** (text, forwarded messages, photos, voice notes) in the same five languages, with `/language`
  and `/country` buttons and helplines for your country, plus a JSON API

## How it works

```
voice ──► Whisper ─┐
screenshot ──► vision model ─┤
text / share ────────────────┴─► rules + link checks (offline + domain age) ──► score ──► verdict
                                                                                  │
                                     masked text + red flags ──► LLM (optional) ──► explanation
```

1. **Everything becomes text.** Voice goes through Whisper, screenshots through a vision model.
   After that every input takes the same path.
2. **Rules first.** 44 pattern rules and link checks (lookalike bank domains, fake `.gov` sites, `.apk`
   files, raw IPs, brand-new domains via RDAP, where a short link really goes) score the message. Some,
   like asking for an OTP, mark it as a scam on their own.
3. **A small trained model** (TF-IDF + logistic regression, trained on a public SMS phishing dataset)
   adds a supporting signal. It can push a message with a red flag over the line but never flags one alone.
4. **LLM last.** If configured, an LLM (Groq free tier or Claude) gets the message with phone, Aadhaar,
   card numbers and emails masked, plus the red flags found, and writes a short explanation. It can make
   the verdict stricter, never more lenient.
5. **Fails safe.** If the LLM, the vision model or a link lookup is down, the rule-based answer is
   returned.

Walkthrough with a real example: [docs/HOW_IT_WORKS.md](docs/HOW_IT_WORKS.md) ·
Reference: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
Performance and scaling: [docs/SCALING.md](docs/SCALING.md)

## Scams covered

OTP / PIN requests · digital arrest · QR or PIN to "receive" money · UPI collect requests · fake KYC /
account block · electricity and gas disconnection · parcel / customs · trading apps, crypto and "pay tax to
withdraw" · task jobs and renting out bank accounts · fake loans · Aadhaar / PAN requests · sextortion ·
"new number" family and boss impersonation · fake government schemes and e-challans · "sent by mistake"
refunds · lottery / KBC · remote-access apps · malicious `.apk` files

Outside India: unpaid tolls (E-ZPass, FasTrak, ...) · delivery fees (USPS, Royal Mail, Canada Post, Correios)
· "Hi Mum, new number" · tech support / virus alerts · gift-card payments · IRS / HMRC / CRA threats ·
"send me the code I sent you" account takeovers · verification-code requests in Spanish, Portuguese and
French · lookalike PayPal, Apple, Microsoft, Netflix, bank and courier domains

## Tech stack

Python 3.12 · FastAPI · Pydantic · scikit-learn (training only) · SQLAlchemy (SQLite / PostgreSQL) · httpx · python-telegram-bot ·
Groq (LLM, Whisper speech-to-text, vision) · optional Anthropic Claude · RDAP · vanilla JS PWA with a
service worker · pytest · locust · ruff · GitHub Actions · Docker · Render

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env            # add TELEGRAM_BOT_TOKEN and, optionally, GROQ_API_KEY
uvicorn kavach.api:app --reload # web app at http://127.0.0.1:8000, API docs at /docs
python -m kavach.bot            # or: Telegram bot with long polling
```

Without `GROQ_API_KEY` everything still works, using rules only (no voice, no screenshots, no LLM
explanation). Set `DATABASE_URL=sqlite:///kavach.db` to try stats and feedback locally. All settings
are listed in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#configuration).

## Accuracy

Measured on the test split of a public dataset of 5,971 real SMS ([Mishra & Soni 2022](https://data.mendeley.com/datasets/f45bkkt8pr/1)),
which was never used for tuning. Full method, LLM runs and limits: [docs/EVALUATION.md](docs/EVALUATION.md).

| | Scams caught | False alarms on normal messages | Time |
|---|---|---|---|
| Rules + link checks | 46% | 0.3% | 0.4 ms |
| Rules + trained model | 56% | 0.4% | 0.4 ms |
| LLM (sample of the test split) | ~98% | ~1.5% | 1.3 s |

The data is older UK English SMS, an out-of-domain test for rules written for modern Indian scams, and
there's no Hindi in it. The trained model alone scores 94% but over-scores genuine modern messages (a normal
bank debit alert got 95%), so Kavach only uses it as a supporting signal. Disguised words (`0TP`, `O.T.P`,
Cyrillic look-alikes) are cleaned up before the rules run: catch rate on disguised scams went from 52–77% to
90–100%.

## Tests

```bash
pytest
ruff check .
python scripts/evaluate.py --verbose      # 52 hand-written examples (regression check)
python scripts/benchmark.py               # rules / model / LLM on the public test split
python scripts/robustness.py              # disguised words
python scripts/benchmark.py --set real    # real Indian messages (being collected, see data/real/README.md)
```

## Performance

Load-tested with locust on one worker (LLM off): **0 failures in 14k requests**, `/check` p95 of 42 ms
at ~150 requests/s, and queueing starts around 300 requests/s. The rules themselves take 0.4 ms per
message; the LLM (1.3–2 s) is the real bottleneck. Numbers, how to run it, and a plan for ~1M checks/day
(Redis, LLM answer cache, queue): [docs/SCALING.md](docs/SCALING.md).

## Deploy

`render.yaml` deploys the API on Render's free tier. Set `TELEGRAM_BOT_TOKEN` and `GROQ_API_KEY`; on startup
the app registers a Telegram webhook at `/telegram`. For stats that survive restarts, create a free
PostgreSQL database (for example on Neon) and set `DATABASE_URL`. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#deployment).

## Privacy

Messages are not stored. Logs and stats contain only the verdict, score, which rules fired and the scam type,
never the text, links, phone numbers or IP addresses. Personal numbers are masked before anything reaches
the LLM. Screenshots are sent to the vision model to be read (they can't be masked before that) and are
not stored.

## Roadmap

Next: a real labelled dataset and a trained classifier compared against the rules and the LLM, more
countries and Indian languages, Safe Browsing lookups, weekly scam alerts. Full list: [docs/ROADMAP.md](docs/ROADMAP.md) ·
Sources: [docs/sources.txt](docs/sources.txt)

---

Kavach gives guidance, not a guarantee. If in doubt, don't pay, never share a code or PIN, and if you've
lost money call your bank right away (in India, **1930**).
