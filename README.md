# Kavach

[![CI](https://github.com/megh-prg/kavachh/actions/workflows/ci.yml/badge.svg)](https://github.com/megh-prg/kavachh/actions/workflows/ci.yml)

**Is this message a scam?** Kavach checks a suspicious message and explains why, in Hindi or English.
You can type it, paste it, share it from WhatsApp, or just say it out loud, and the answer is read back to you.

**Live:** [kavach-ofnj.onrender.com](https://kavach-ofnj.onrender.com) · **Telegram:** [@kavacchh_bot](https://t.me/kavacchh_bot) · **Scam guide:** [/guide](https://kavach-ofnj.onrender.com/guide)

> Hosted on a free tier, so the first request after a quiet period can take up to a minute.

## Why

Indians lose thousands of crores a year to cyber fraud: fake KYC and electricity-bill messages, "digital
arrest" calls, UPI QR tricks, trading-app groups, fake loan offers. Government portals let you *report* a
scam, but nothing tells you, in your own language and right away, whether the message in front of you is one.
Kavach is built for the people most often targeted: parents, grandparents and first-time smartphone users.

## Features

- **Voice-first:** tap the mic and read the message out loud; the verdict is spoken back in Hindi or English
- **Works from WhatsApp:** install the web app on Android and it appears in the share menu
- **Clear verdict:** `SCAM`, `SUSPICIOUS` or `NO_RED_FLAGS` (never "safe"), with reasons in plain words
- **Next steps that fit the situation:** call 1930 if money is involved, block your card if an OTP was shared,
  lock Aadhaar biometrics if Aadhaar/PAN was shared, plus links to cybercrime.gov.in and Chakshu
- **Scam guide:** 17 common scams in India with warning signs and what to do
- **Telegram bot** and a JSON API

## How it works

```
message ──► rules (en / hi / Hinglish) + link checks ──► score ──► verdict
                                                           │
                         masked text + red flags ──► LLM (optional) ──► explanation
```

1. **Rules first.** 36 pattern rules and offline link checks (lookalike bank domains, fake `.gov` sites,
   `.apk` files, raw IPs, URL shorteners) score the message. Some, like asking for an OTP, mark it as a
   scam on their own.
2. **LLM second.** If configured, an LLM (Groq free tier or Claude) gets the message with phone, Aadhaar,
   card numbers and emails masked, plus the red flags found, and writes a short explanation. It can make
   the verdict stricter, never more lenient.
3. **Fails safe.** If the LLM is down or not configured, the rule-based answer is returned.

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)

## Scams covered

OTP / PIN requests · digital arrest · QR or PIN to "receive" money · UPI collect requests · fake KYC /
account block · electricity and gas disconnection · parcel / customs · trading apps, crypto and "pay tax to
withdraw" · task jobs and renting out bank accounts · fake loans · Aadhaar / PAN requests · sextortion ·
"new number" family and boss impersonation · fake government schemes and e-challans · "sent by mistake"
refunds · lottery / KBC · remote-access apps · malicious `.apk` files

## Tech stack

Python 3.12 · FastAPI · Pydantic · python-telegram-bot · Groq (LLM + Whisper speech-to-text) ·
optional Anthropic Claude · vanilla JS PWA · pytest · ruff · GitHub Actions · Docker · Render

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env            # add TELEGRAM_BOT_TOKEN and, optionally, GROQ_API_KEY
uvicorn kavach.api:app --reload # web app at http://127.0.0.1:8000, API docs at /docs
python -m kavach.bot            # or: Telegram bot with long polling
```

Without `GROQ_API_KEY` everything still works, using rules only (no voice input, no LLM explanation).

## Tests

```bash
pytest
ruff check .
python scripts/evaluate.py --verbose
```

`evaluate.py` reports recall and false-alarm rate on `tests/data/samples.jsonl`. The samples are synthetic
for now; collecting real messages is the next step for an honest accuracy number.

## Deploy

`render.yaml` deploys the API on Render's free tier. Set `TELEGRAM_BOT_TOKEN` and `GROQ_API_KEY`; on startup
the app registers a Telegram webhook at `/telegram`. See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Privacy

Messages are not stored. Logs contain only the verdict, score and which rules fired. Personal numbers are
masked before anything reaches the LLM.

## Roadmap

Screenshot input, domain-age and redirect checks, more Indian languages, anonymous scam-trend stats and
user feedback. Full list: [docs/ROADMAP.md](docs/ROADMAP.md) · Sources: [docs/sources.txt](docs/sources.txt)

---

Kavach gives guidance, not a guarantee. If in doubt, don't pay, never share an OTP, and call **1930** if
you've lost money.
