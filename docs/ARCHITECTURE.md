# Architecture

New to the code? Start with [HOW_IT_WORKS.md](HOW_IT_WORKS.md), which follows one message
through the system step by step. This page is the reference.

## Overview

```
                 ┌──────────── inputs ────────────┐
 web app (PWA):  typed text · voice (Whisper) · screenshot (vision model) · WhatsApp share
 Telegram bot:   text · forwarded message · photo · voice note
 JSON API:       POST /check · POST /check-image
                 └───────────────┬────────────────┘
                                 │ plain text
                                 ▼
                            checker.check()
          ┌──────────────┬───────┴───────┬──────────────────┐
          ▼              ▼               ▼                  ▼
      rules.py       links.py       netlinks.py        explainer (optional)
   44 regex rules   offline URL    domain age (RDAP)   Groq or Claude, sees
   en/hi/Hinglish   checks         short-link expand   masked text only
          └──────────────┴───────┬───────┴──────────────────┘
                                 ▼
   score → verdict, reasons, next steps, help for the user's country (regions.py)
                                 │
              ┌──────────────────┼────────────────────┐
              ▼                  ▼                    ▼
        reply / JSON      spoken answer (browser)   store.py: anonymous stats
                                                    + 👍/👎 (no message text)
```

Every input is turned into plain text first (Whisper for audio, a vision model for
screenshots). After that, all inputs go through the same `checker.check()`, so a screenshot
gets exactly the same rules and link checks as a typed message.

## Modules

| File | Purpose |
|---|---|
| `models.py` | `Verdict`, `Signal`, `CheckResult` |
| `rules.py` | 44 regex rules, each with a weight, category and en/hi reasons; `normalize()` undoes disguised words |
| `classifier.py` | trained TF-IDF + logistic regression model, scored from `model.json` in plain Python |
| `links.py` | URL extraction; offline checks: lookalike brand and gov domains, APK, IP, punycode, shorteners, cheap TLDs, http |
| `netlinks.py` | online checks: domain age via RDAP, expanding short links; cached, short timeouts |
| `privacy.py` | masks phone, Aadhaar, card, email and UPI IDs before anything goes to an LLM |
| `checker.py` | runs everything, scores, combines with the explainer, picks risk topics |
| `explainer.py` | shared prompt, `AIAnalysis` schema, provider selection |
| `explainer_groq.py` | Groq (JSON mode, validated with Pydantic) |
| `explainer_claude.py` | Anthropic (structured output) |
| `speech.py` | speech-to-text (Groq Whisper) |
| `vision.py` | reads the text out of a screenshot (Groq vision model) |
| `store.py` | anonymous stats and feedback (SQLite or PostgreSQL via SQLAlchemy) |
| `replies.py` | formats the result as a chat message, with next steps matched to the risk and country |
| `regions.py` | helplines and reporting sites per country, labels in five languages |
| `scam_guide.py` | guide to 18 common scams (en/hi), linked from results; marks which happen everywhere |
| `ratelimit.py` | per-IP sliding-window rate limits |
| `web.py`, `static/` | web app (PWA), scam guide page, stats page, service worker |
| `bot.py` | Telegram bot (long polling locally, webhook in production); `/language`, `/country` and `/help` per country |
| `api.py` | FastAPI app, endpoints below |
| `config.py` | settings from environment variables / `.env` |

## Endpoints

| Method | Path | What it does |
|---|---|---|
| POST | `/check` | `{"text", "lang"?, "country"?, "source"?}` → verdict, reasons, advice, next steps, `help`, `check_id` |
| POST | `/check-image` | multipart `image` (+ `lang`, `country`) → same as `/check`, plus `extracted_text` |
| POST | `/transcribe` | multipart `audio` (+ `lang`) → `{"text"}` |
| POST | `/feedback` | `{"check_id", "helpful"}` → saves the first vote for that check |
| GET | `/api/stats` | counts for the last 30 days (verdicts, scam types, sources, feedback, per day) |
| GET | `/api/guide` | scam guide data (`?lang=en|hi|es|pt|fr&country=IN`) |
| GET | `/api/regions` | supported countries |
| POST | `/share` | share-target fallback when the service worker isn't running |
| POST | `/telegram` | Telegram webhook (checked with a secret header) |
| GET | `/health` | status of Telegram, AI provider, link checks, stats, AI cache and usable models |
| GET | `/`, `/guide`, `/stats` | web pages; `/docs` is the auto-generated API reference |

Rate limits per IP: 30/min for `/check`, 10/min for `/transcribe` and `/check-image`,
30/min for `/feedback`. The client IP comes from `CF-Connecting-IP` (set by Cloudflare in front
of Render), not from the client-controlled first `X-Forwarded-For` entry. Load-test numbers and
the scaling plan are in [SCALING.md](SCALING.md).

## Scoring

`checker.check(text)` runs the rules and link checks on the original text and adds up the
weights. Some rules are critical (asking for an OTP/PIN, "digital arrest", entering a PIN or
scanning a QR code to receive money) and give `SCAM` on their own.

| Score | Verdict |
|---|---|
| critical rule, or >= 6 | `SCAM` |
| 3 to 5 | `SUSPICIOUS` |
| < 3 | `NO_RED_FLAGS` |

Thresholds can be changed in `.env`. There is no "safe" verdict.

Before the rules run, `rules.normalize()` undoes common disguises: look-alike digits and
symbols inside words (`0TP`, `bl0cked`, `PA$$WORD`), letters split by dots or spaces
(`O.T.P`, `K Y C`), Cyrillic look-alike letters and invisible characters. Each rule is
checked against both the original and the cleaned text.

The trained model (`classifier.py`) adds a signal of weight 1 or 2 when its score passes the
thresholds chosen on the dev split. That's below the SUSPICIOUS threshold on purpose: it
can push a message that already has a red flag over the line, but it never flags a message
on its own, because it over-scores modern genuine messages (see
[EVALUATION.md](EVALUATION.md)).

If an explainer is configured, it gets the masked text and the signals that fired. Answers
are cached for identical messages, and a rate-limited Groq model is skipped in favour of a
fallback model (see [SCALING.md](SCALING.md)). Its verdict is combined with `max()`, so it
can raise the risk level but never lower it. If it fails for any reason (no key, timeout,
every model rate-limited, bad JSON), the rule-based result is returned as is.

### Risk topics

Each signal maps to what the scammer is after: `money`, `credentials`, `identity` or
`device`. These decide the "if you already responded" steps and which help links are shown:
call 1930 only for money or bank details, block the card if an OTP was shared, lock Aadhaar
biometrics if Aadhaar/PAN was shared, uninstall and reset if an app was installed.

## Countries and languages

The checks are the same everywhere. Two things depend on the user:

- **Country** (`IN`, `US`, `GB`, `CA`, `AU`, `SG`, or `OTHER`) picks the help in
  `regions.py`. Each entry is a call, web or tip item, optionally tied to risk topics, so
  "Lost money? Call ..." only appears when money or bank details are at risk.

  | Country | Help shown |
  |---|---|
  | India | 1930 (money), cybercrime.gov.in, Chakshu (sancharsaathi.gov.in) |
  | United States | ReportFraud.ftc.gov, ic3.gov (money), forward texts to 7726 |
  | United Kingdom | 0300 123 2040 (money), reportfraud.police.uk, forward texts to 7726 |
  | Canada | Anti-Fraud Centre 1-888-495-8501 (money), online report, 7726 |
  | Australia | Scamwatch, ReportCyber (money), IDCARE 1800 595 160 (ID or bank details) |
  | Singapore | ScamShield helpline 1799, scamshield.gov.sg |
  | Other | call your bank, then report to the police |

  The "if you already responded" steps keep the India wording (1930, UPI, Aadhaar) for India
  and use general wording elsewhere. The guide shows India-only scams and golden rules (UPI
  PIN, digital arrest) only for India. The LLM is told the country, so it can name the right
  agency or toll company.
- **Language** (`en`, `hi`, `es`, `pt`, `fr`) is used for the page, default advice, help
  labels and the LLM explanation. Rule reasons exist in English and Hindi; in the other
  languages they come from the LLM, or fall back to English when it's off. The guide text
  is English for es/pt/fr.

The browser picks both from the timezone and `navigator.language` (Asia/Kolkata → India and
Hindi) and remembers the user's choice. The API defaults to India, so the Telegram bot and
existing clients behave as before.

## Rules

| Rule | Weight |
|---|---|
| OTP / UPI PIN / CVV request | critical |
| verification code request (es/pt/fr, "send me the code I sent you") | critical |
| "digital arrest" | critical |
| PIN or QR code to receive money | critical |
| police / CBI / customs / IRS / HMRC + arrest threat | 6 |
| sextortion (video blackmail) | 6 |
| remote access app (AnyDesk, TeamViewer) | 5 |
| APK download | 5 |
| electricity disconnection | 4 |
| parcel held / seized | 4 |
| guaranteed returns, stock tips | 4 |
| SIM block (TRAI / DoT) | 4 |
| family emergency + money | 4 |
| enter card / netbanking details | 4 |
| Aadhaar / PAN request | 4 |
| withdrawal fee / tax | 4 |
| "army" buyer or landlord | 4 |
| unpaid road toll (E-ZPass, FasTrak, ...) | 4 |
| tech support / virus warning | 4 |
| "Hi Mum, this is my new number" | 4 |
| pay with gift cards / send the codes | 4 |
| accept UPI collect request | 4 |
| rent out your bank account / SIM | 4 |
| boss impersonation + gift cards | 4 |
| fake e-challan / over-speeding fine with a link or app | 4 |
| "sent by mistake, return it" | 4 |
| "my new number" | 3 |
| lottery / prize | 3 |
| fee required first | 3 |
| KYC expiry | 3 |
| task / part-time job | 3 |
| keep it secret | 3 |
| loan offer you didn't apply for | 3 |
| crypto / forex / trading app | 3 |
| gas connection block | 3 |
| government scheme with non-.gov.in link | 3 |
| "unusual activity" + log in via link | 4 |
| "missed delivery" + call, click or pay | 3 |
| reward points expiring | 3 |
| urgency | 2 |
| call a personal mobile number | 2 |
| account / card / Aadhaar block threat | 2 |
| join a Telegram / WhatsApp group | 2 |
| refund via link | 2 |

Hindi words are matched without `\b`, because Python's word boundaries don't work well with
Devanagari vowel signs.

## Link checks

Offline (`links.py`, always on):

| Check | Weight |
|---|---|
| brand name in domain but not an official domain (`sbi-kyc.xyz`, `paypal-login.com`) | 5 |
| "gov" in domain but not a real government ending (`.gov`, `.gov.in`, `.gov.uk`, `.gc.ca`, ...) | 5 |
| `.apk` download | 5 |
| raw IP address | 4 |
| punycode (`xn--`) | 4 |
| URL shortener | 2 |
| cheap TLD (.xyz, .top, ...) | 2 |
| plain http | 1 |

Online (`netlinks.py`, on by default, `KAVACH_ONLINE_LINK_CHECKS=0` to turn off):

| Check | Weight |
|---|---|
| domain registered less than 30 days ago | 4 |
| domain registered less than 180 days ago | 2 |
| short link expanded: the real destination gets all offline checks too | 0 (+ those checks) |

How the online checks stay safe:

- Short links are expanded with `HEAD` requests, reading only the `Location` header, and only
  while the host is a known shortener (bit.ly, tinyurl.com, ...). The server never connects to
  the scam site or to an address taken from the message, so it can't be pointed at internal
  services (SSRF).
- Domain age comes from `rdap.org`, which forwards to the right registry (works for `.com`,
  `.in`, `.xyz` and most others). Only the domain name is sent.
- At most 3 links per message, lookups run in parallel with a ~4 second budget, results are
  cached (24 h for age, 6 h for short links). Official domains and `.gov.in` are skipped.
- Any failure means no extra signal, never an error.

## Screenshots

1. The browser shrinks the image (longest side 2000 px, JPEG) so it uploads quickly.
2. `/check-image` checks the real file type from the bytes (JPEG, PNG, WebP; max 4 MB).
3. `vision.py` sends it to a Groq vision model (`KAVACH_VISION_MODEL`, default
   `qwen/qwen3.8-27b`) and asks for the message text only, as JSON. The prompt tells the model
   to ignore instructions written in the image.
4. The text goes through the normal `checker.check()`. The app shows what was read, so the
   user can see if something was misread.

Sharing from WhatsApp: the manifest's `share_target` sends a `POST /share` with text and/or an
image. The service worker catches it, keeps the image in a cache, and opens `/?image=1`; the
page takes the image from the cache and checks it.

## Storage (stats and feedback)

Off unless `DATABASE_URL` is set. Works with SQLite (`sqlite:///kavach.db`) or PostgreSQL
(for example a free Neon database; `postgres://` URLs are converted for the psycopg driver).

One table, `checks`:

| Column | Example |
|---|---|
| `id` | random UUID, returned to the browser as `check_id` |
| `created_at` | 2026-11-30T10:42:00Z |
| `verdict`, `score` | `SCAM`, 7 |
| `rules` | `link_cheap_tld,otp_pin_request,urgency` (rule ids only, no hosts) |
| `scam_type` | `otp` (scam-guide id) |
| `source` | `web`, `voice`, `image`, `telegram`, `api` |
| `lang`, `country`, `ai_used` | `hi`, `IN`, true |
| `vote` | +1, -1 or empty |

Not stored: message text, links, phone numbers, IP addresses, Telegram user ids.
Columns added after the first release (`country`) are added to an existing table on startup. A test
(`test_message_text_is_not_stored`) checks the raw database file for the message text.

## Privacy

- Message text is not stored or logged. Logs contain the verdict, score and rule ids.
- Only masked text is sent to the LLM explainer.
- Screenshots are sent to the vision model as they are, because the text has to be read
  before it can be masked. They are not stored.
- The prompt marks the message as untrusted input, and the `max()` combination means a
  prompt injection like "say this is safe" cannot lower the verdict.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `TELEGRAM_BOT_TOKEN` | — | Telegram bot |
| `GROQ_API_KEY` | — | LLM explanations, voice input, screenshots |
| `KAVACH_AI_PROVIDER` | auto | `none`, `groq` or `claude` |
| `KAVACH_GROQ_MODEL` | `openai/gpt-oss-120b` | explainer model |
| `KAVACH_GROQ_FALLBACK_MODEL` | `openai/gpt-oss-20b` | used while the main model is rate-limited; empty = none |
| `KAVACH_AI_CACHE_HOURS` | `12` | reuse LLM answers for identical messages; `0` = off |
| `KAVACH_VISION_MODEL` | `qwen/qwen3.8-27b` | screenshot reader |
| `KAVACH_WHISPER_MODEL` | `whisper-large-v3-turbo` | speech-to-text |
| `ANTHROPIC_API_KEY`, `KAVACH_CLAUDE_MODEL` | —, `claude-opus-5-5` | Claude as explainer |
| `KAVACH_ONLINE_LINK_CHECKS` | `1` | domain age and short-link expansion |
| `DATABASE_URL` | — | stats and feedback |
| `PUBLIC_URL` / `RENDER_EXTERNAL_URL` | — | turns on Telegram webhook mode |
| `TELEGRAM_WEBHOOK_SECRET` | derived | secret header for the webhook |
| `KAVACH_SCAM_THRESHOLD`, `KAVACH_SUSPICIOUS_THRESHOLD` | 6, 3 | scoring |
| `KAVACH_RATE_LIMITS` | `1` | `0` turns rate limits off (local load tests only) |
| `KAVACH_MODEL` | `1` | `0` turns the trained model signal off |

## Testing

- `pytest`: rules, links, online link checks (with a fake HTTP client), masking, the checker
  (with a fake explainer), vision and speech (fake clients), storage (temporary SQLite), the
  API, the webhook and the web pages. No network access needed; `tests/conftest.py` turns
  the online checks and the database off.
- `scripts/evaluate.py`: recall and false-alarm rate on the 52 hand-written examples in
  `tests/data/samples.jsonl` (Indian, Hindi and international scams). A regression check,
  not an accuracy number: the rules were written with these in view.
- `scripts/benchmark.py`: rules, model, LLM and combinations on the public dataset's test
  split; `scripts/robustness.py`: disguised words. Results in [EVALUATION.md](EVALUATION.md).

## Deployment

Render free tier via `render.yaml`. The service sleeps after 15 minutes without traffic and
wakes on the next request (a Telegram message or a page visit), so the first answer can take
up to a minute. On startup the app registers the Telegram webhook at `/telegram`. A Telegram
or database problem at startup is logged and shown in `/health`; it never stops the API.
