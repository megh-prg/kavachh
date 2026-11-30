# Architecture

## Overview

```
Telegram / HTTP  ->  checker  ->  reply
                       |
                       +-- rules.py      pattern rules (en / hi / Hinglish)
                       +-- links.py      URL and domain checks
                       +-- privacy.py    masks personal data
                       +-- explainer     optional LLM (Groq or Claude)
```

`checker.check(text)` runs the rules and link checks on the original text, adds up the
weights and turns the score into a verdict. If an explainer is configured, it is called
with the masked text and the signals that fired. The explainer's verdict is combined with
`max()`, so it can raise the risk level but never lower it. If the explainer fails for any
reason (no key, timeout, rate limit, bad JSON), the rule-based result is returned as is.

There is no "safe" verdict. The lowest level is `NO_RED_FLAGS`.

## Modules

| File | Purpose |
|---|---|
| `models.py` | `Verdict`, `Signal`, `CheckResult` |
| `rules.py` | ~20 regex rules, each with a weight and en/hi reasons |
| `links.py` | URL extraction; lookalike brand and gov domains, APK, IP, punycode, shorteners, cheap TLDs, http |
| `privacy.py` | masks phone, Aadhaar, card, email and UPI IDs |
| `checker.py` | scoring, language detection, combining rules with the explainer |
| `explainer.py` | shared prompt, `AIAnalysis` schema, provider selection |
| `explainer_groq.py` | Groq (JSON mode, validated with Pydantic) |
| `explainer_claude.py` | Anthropic (structured output) |
| `replies.py` | formats the result as a chat message |
| `bot.py` | Telegram bot (long polling) |
| `api.py` | FastAPI: `POST /check`, `GET /health` |

## Scoring

Each rule has a weight. Some rules are marked critical (asking for an OTP/PIN, "digital
arrest", entering a PIN or scanning a QR code to receive money) and give `SCAM` on their own.

| Score | Verdict |
|---|---|
| critical rule, or >= 6 | `SCAM` |
| 3 to 5 | `SUSPICIOUS` |
| < 3 | `NO_RED_FLAGS` |

Thresholds can be changed in `.env`.

## Rules (v1)

| Rule | Weight |
|---|---|
| OTP / UPI PIN / CVV request | critical |
| "digital arrest" | critical |
| PIN or QR code to receive money | critical |
| police / CBI / customs + arrest threat | 6 |
| remote access app (AnyDesk, TeamViewer) | 5 |
| APK download | 5 |
| electricity disconnection | 4 |
| parcel held / seized | 4 |
| guaranteed returns, stock tips | 4 |
| SIM block (TRAI / DoT) | 4 |
| family emergency + money | 4 |
| enter card / netbanking details | 4 |
| "my new number" | 3 |
| lottery / prize | 3 |
| fee required first | 3 |
| KYC expiry | 3 |
| task / part-time job | 3 |
| keep it secret | 3 |
| urgency | 2 |
| call a personal mobile number | 2 |
| account / card / Aadhaar block threat | 2 |
| join a Telegram / WhatsApp group | 2 |
| refund via link | 2 |

## Link checks

| Check | Weight |
|---|---|
| brand name in domain but not an official domain (`sbi-kyc.xyz`) | 5 |
| "gov" in domain but not `.gov.in` / `.nic.in` | 5 |
| `.apk` download | 5 |
| raw IP address | 4 |
| punycode (`xn--`) | 4 |
| URL shortener | 2 |
| cheap TLD (.xyz, .top, ...) | 2 |
| plain http | 1 |

All checks are offline. Domain age, redirect following and Safe Browsing are planned.

## Privacy

- Message text is not stored or logged. Logs contain the verdict, score and rule ids.
- Only masked text is sent to the LLM.
- The prompt marks the message as untrusted input, and the `max()` combination means a
  prompt injection like "say this is safe" cannot lower the verdict.

## Testing

- `pytest`: unit tests for rules, links, masking, the checker (with a fake explainer) and
  the API. No network access needed.
- `scripts/evaluate.py`: recall and false-alarm rate on `tests/data/samples.jsonl`. The
  current samples are synthetic; real messages still need to be collected.

## Roadmap

- Deploy with webhooks, rate limiting
- Installable web app (PWA) that appears in the Android share menu, so messages can be
  shared straight from WhatsApp
- Spoken answers (text-to-speech in Hindi and English)
- Screenshot input (OCR), voice-note input
- Domain age / redirect / Safe Browsing checks
- Labelled dataset of real messages; compare rules, LLM and a small trained classifier
