# Kavach

Kavach checks whether a message is a scam and explains why, in Hindi or English.
It is aimed at the kind of messages that reach people in India over SMS and WhatsApp:
fake KYC and electricity-bill messages, "digital arrest" calls, UPI collect/QR tricks,
parcel and customs scams, task jobs and investment groups.

It runs as a mobile web app you can install on your phone, a Telegram bot, and an HTTP API.

Live: https://kavach-ofnj.onrender.com · Telegram: [@kavacchh_bot](https://t.me/kavacchh_bot)

## Web app

- Speak the message (or describe it) instead of typing; it is transcribed with Whisper
- The answer is read out loud in Hindi or English
- Install it on Android and it shows up in the share menu: long-press a WhatsApp message → Share → Kavach
- Buttons to call 1930, report on cybercrime.gov.in / Chakshu, and copy a ready-made complaint
- A scam guide (`/guide`) covering 17 common scams in India, with warning signs and what to do, in Hindi and English

## Example

Input:

> Dear customer your electricity connection will be disconnected tonight 9:30pm. Call officer 9876543210 immediately.

Reply:

```
🔴 This is a SCAM

Why:
• Threatens to cut your electricity. Electricity boards don't send such messages asking you to call a personal number.
• Creates panic and hurry, so you act before thinking.
• Asks you to call or message a personal mobile number. Official services use toll-free or official numbers.

What to do:
✅ Do not reply, call, click the link or pay anything.
✅ Block and report the sender.

⚠️ Never share your OTP or UPI PIN with anyone.
💸 Lost money? Call 1930 right away or report at cybercrime.gov.in
```

## How it works

1. A set of regex rules (English, Hindi and Hinglish) and link checks run on the message.
   Each match has a weight; the total decides the verdict (`SCAM`, `SUSPICIOUS` or
   `NO_RED_FLAGS`). A few rules, like asking for an OTP, are treated as a scam on their own.
2. Optionally, an LLM writes a short explanation. It only sees the message with phone
   numbers, Aadhaar, card numbers and emails masked out. Its verdict can make the result
   stricter but never more lenient.
3. If the LLM is not configured or fails, the rule-based answer is used.

The LLM provider is set in `.env`: `none`, `groq` (free tier) or `claude`.

More detail in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env            # then fill in the values
```

- `TELEGRAM_BOT_TOKEN`: create a bot with @BotFather
- `GROQ_API_KEY` (optional): from console.groq.com

Run the bot:

```bash
python -m kavach.bot
```

Or the API (docs at http://127.0.0.1:8000/docs):

```bash
uvicorn kavach.api:app --reload
```

## Deploy (Render, free tier)

`render.yaml` describes the service. On render.com: New → Blueprint → pick this repo, then
fill in `TELEGRAM_BOT_TOKEN` and `GROQ_API_KEY`. On startup the app registers a Telegram
webhook at `<service url>/telegram`, so the bot runs inside the API process.

The free tier sleeps after 15 minutes without traffic; the next Telegram message wakes it,
so the first reply after a quiet period can take up to a minute.

Note: running `python -m kavach.bot` locally (polling) removes the webhook. Redeploy or
restart the Render service afterwards to register it again.

## Tests

```bash
pytest
ruff check .
python scripts/evaluate.py --verbose
```

`evaluate.py` reports recall and false-alarm rate on `tests/data/samples.jsonl`. The samples
in the repo are synthetic for now, so the numbers it prints are not a real accuracy measure.

## Privacy

Messages are not stored. Logs only contain the verdict, the score and which rules fired.

## Status

Early version. See [docs/ROADMAP.md](docs/ROADMAP.md).

## Sources

Figures and background on Indian cyber fraud: [docs/sources.txt](docs/sources.txt)
