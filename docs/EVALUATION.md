# Evaluation

How well Kavach catches scams, measured on messages I didn't write, with the limits stated
up front. Everything here can be rerun with the scripts named in each section.

## Data

[SMS Phishing Dataset](https://data.mendeley.com/datasets/f45bkkt8pr/1) by Mishra & Soni
(Jaypee Institute of Information Technology, 2022, CC BY 4.0): 5,971 real SMS labelled
ham / spam / smishing. After removing 140 duplicates: 5,831 messages, split 60/20/20 per
label with a fixed seed (`scripts/prepare_data.py`, details in [data/README.md](../data/README.md)).

| Split | Normal (ham) | Scam (smishing) | Spam | Used for |
|---|---|---|---|---|
| train | 2,900 | 326 | 272 | training the model, writing rules |
| dev | 967 | 109 | 91 | choosing settings and thresholds, looking at mistakes |
| test | 967 | 108 | 91 | **only** the final numbers below |

`benchmark.py --misses` refuses to show mistakes on the test split, so the test messages
can't leak into the rules.

**Know what this data is.** It's English SMS, mostly from the UK around 2005–2015: "You have
won £1000, call 0906…", premium-rate chat lines, phone-upgrade offers. Kavach was built for
modern Indian scams (KYC, UPI, digital arrest, electricity bills), so this is a fair but
harsh, out-of-domain test for the rules. There is no Hindi in it. About a third of the
"smishing" messages the rules miss are premium-rate services (adult chat, ringtone
subscriptions) that are arguably spam rather than scams.

## Results on the test split

`python scripts/benchmark.py --split test` (raw output: `data/sms/results_test.json`).
"Flagged" means SUSPICIOUS or SCAM. Precision, recall and F1 are for scam vs normal;
spam is reported separately.

| System | Precision | Recall | F1 | False alarms on normal messages | Spam flagged | Time / message |
|---|---|---|---|---|---|---|
| Rules + link checks | 94.3% | 46.3% | 0.621 | 0.31% (3 of 967) | 2% | 0.4 ms |
| Trained model alone | 94.4% | 94.4% | 0.944 | 0.62% (6 of 967) | 71% | < 0.1 ms |
| **Rules + model (as deployed without an LLM)** | 93.8% | 55.6% | 0.698 | 0.41% (4 of 967) | 8% | 0.4 ms |

### With the LLM (Groq, `openai/gpt-oss-120b`)

The LLM can't run on all 1,166 messages within the free tier, so it was run on samples of
the test split. Two runs:

| Run | Sample | Result |
|---|---|---|
| A | 150 random scam/normal messages (13 scams, 137 normal) + 15 spam; 1 call failed | 13/13 scams caught; **2 of 137 normal messages flagged (1.5%)**; 73% of spam flagged; rules alone caught 5/13 on the same sample |
| B | 60 scams + 60 normal + 12 spam | **59 of 60 scams caught (98%)**; the free daily limit ran out after about 76 calls, so the normal and spam part of this run is not usable |

Taken together: **the LLM catches about 98% of scams (72 of 73) with about 1.5% false
alarms, at about 1.3 seconds per message**, roughly 3,000 times slower than the rules. In
the app the final verdict is the stricter of rules+model and the LLM, so with the LLM on,
recall is the LLM's.

## What this means

1. **The rules are precise but narrow.** When they fire they are almost always right (94%
   precision, 0.3% false alarms), but on this older UK data they catch fewer than half the
   scams. Rules only know the tricks someone wrote down.
2. **The model looks great and isn't trustworthy alone.** 94% / 94% on this test split,
   because test messages come from the same source and era as training. But it flags 71% of
   spam, and on modern genuine messages it is badly overconfident: it gave a normal Indian
   bank debit alert ("Rs 500 debited ... Not you? Call 1800 ...") a 95% scam score, and a
   gov.uk link 92%. In the dataset nearly every message about an account, a link and a number
   is a scam, because the normal messages are mostly chat between friends. So in Kavach the
   model is a supporting signal (weight 1–2, below the SUSPICIOUS threshold): it raised recall
   from 46% to 56% while adding one false alarm in 967, and it can never flag a message alone.
3. **The LLM catches almost everything but has a cost.** About 98% recall, but more false
   alarms (1.5%), 1.3 s per message, a daily free limit (the benchmark itself used it up), and
   it needs the message to leave the server (masked). This is why the design is rules first:
   if the LLM is slow, rate-limited or down, every user still gets an answer in milliseconds.
4. **Which mistake matters more?** Missing a scam costs a user money; a false alarm costs a
   moment of doubt. Kavach never says "safe", so it leans towards flagging, but a checker that
   cries wolf on bank alerts would be ignored, which is why the model isn't trusted alone.

## Disguised words

`python scripts/robustness.py`: the scams the rules already catch (hand-written samples and
the dev split), disguised the way scammers do, with and without `rules.normalize()`.

| Disguise | Caught without clean-up | Caught with clean-up |
|---|---|---|
| look-alike digits and symbols (`0TP`, `bl0cked`, `PA$$WORD`), 80 messages | 52% | 98% |
| spaced letters (`O.T.P`, `K Y C`), 10 messages | 70% | 90% |
| Cyrillic look-alike letters, 81 messages | 54% | 100% |
| invisible zero-width characters, 73 messages | 77% | 100% |

## Hand-written examples

`python scripts/evaluate.py`: 52 short examples (Indian scams in English, Hindi and Hinglish,
plus international ones) that the rules were written against. All pass, with the model on
too. That's a regression check, not an accuracy claim.

## Limits and next steps

- No Hindi or Hinglish evaluation data exists yet; the Indian part of Kavach is only checked
  against the hand-written examples above. I looked for an open dataset (December 2026): the
  Hinglish ones on Hugging Face are mostly written by people or LLMs, and the one real
  collection of reported Indian smishing (Agarwal et al., IMC 2025) isn't publicly downloadable.
  So a real set is being collected by hand in [data/real](../data/real/README.md): messages
  from phones and public reports, cleaned of personal details by `scripts/collect.py`, split
  into fixed tune/test halves, and measured with `benchmark.py --set real`.
- The LLM numbers come from small samples (73 scams, 137 normal messages); treat them as
  rough.
- The dataset labels are noisy: 34 texts had conflicting labels, and some "smishing" is
  premium-rate spam.
- Rules were improved on train/dev (3 new rules: "unusual activity, log in via link",
  "missed delivery, call/click/pay", "reward points expiring"). The test split was not
  looked at until these numbers were produced.
