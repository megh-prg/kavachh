# Real Indian messages (Hindi, Hinglish, Indian English)

The public dataset in `data/sms` is old UK English. This folder is for real messages people
in India actually receive, so Kavach can be measured on what it was built for. There is no
trustworthy open dataset of this yet (most Hinglish "scam datasets" online are written by
people or LLMs), so it's collected by hand.

## Goal

About **150 scams and 150 genuine messages**, roughly a third each in Hindi (Devanagari),
Hinglish (Hindi in English letters) and Indian English. Genuine messages matter as much as
scams: they are how false alarms get measured.

## Where to find them

**Your own phone (fastest, and the best genuine messages).** Scroll through SMS and
WhatsApp:
- scams and suspicious messages you or your family got
- genuine ones that look a bit like scams: bank debit/credit alerts, OTP messages, card
  statements, delivery updates (Amazon, Flipkart, India Post), electricity and gas bill
  reminders, recharge and data-pack messages, IRCTC tickets, EMI reminders, office or
  college notices, normal family chat about money ("bhaiya 500 bhej do")

**Public reports (scams only).**
- official awareness posts: I4C / Cyber Dost (@Cyberdost on X), PIB Fact Check, state and city
  police cyber cells, Sanchar Saathi (Chakshu), RBI's BE(A)WARE booklet, bank fraud-awareness
  pages (SBI, HDFC, ICICI, Axis)
- news stories that quote the scam message
- Reddit: r/IndiaTech, r/india, r/developersIndia, r/Scams (search "India", "KYC", "UPI")

Copy the message text only, not the article around it, and keep the link as the source.

## How to add them

```bash
python scripts/collect.py add --label scam --source "my phone" "Dear customer your SBI YONO account will be blocked today..."
python scripts/collect.py add --label genuine --source "my phone" --file genuine.txt
python scripts/collect.py stats
```

`--file` takes a text file with one message per block, separated by a blank line. Labels:
`scam`, `genuine`, or `spam` (unwanted promotions that aren't trying to cheat you).

## Privacy

`collect.py` replaces phone numbers, Aadhaar, card numbers, emails and UPI IDs with
`[PHONE]`, `[AADHAAR]`, `[CARD]`, `[EMAIL]`, `[UPI_ID]`. **Names, addresses and account
details in plain words are not detected**: replace them yourself before adding
("Dear Ramesh" → "Dear Name"). Don't add anything from someone else's chat without asking
them. Scam links can stay; they're evidence, not personal data.

## Tune and test halves

Each message is assigned to `tune` or `test` by a hash of its text, so it never moves:

- `python scripts/benchmark.py --set real --split tune --misses` shows Kavach's mistakes on
  the tune half. Fix rules using these.
- `python scripts/benchmark.py --set real --split test` gives the numbers for
  [docs/EVALUATION.md](../../docs/EVALUATION.md). Its mistakes are never shown, so the test
  half stays a fair test.

If you change rules or the prompt *because of* a message in the test half, move it to tune
(set `"split": "tune"` and say why in `"note"`). The first 11 messages, promotional SMS from
a phone, are tune-only for that reason: they exposed a fee-rule bug ("बिना किसी अतिरिक्त
शुल्क के" means *no* extra charge) and an over-cautious LLM prompt for ads with short links.
