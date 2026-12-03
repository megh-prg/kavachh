# Data

`sms/train.jsonl`, `sms/dev.jsonl`, `sms/test.jsonl` are built from:

> Sandhya Mishra and Devpriya Soni, *SMS Phishing Dataset for Machine Learning and Pattern
> Recognition*, Mendeley Data, v1, 2022. doi:[10.17632/f45bkkt8pr.1](https://doi.org/10.17632/f45bkkt8pr.1).
> Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Changes made: labels mapped to `scam` (their "smishing"), `spam` and `ham`; whitespace
collapsed; 140 duplicate texts removed (34 of them had conflicting labels; the first label was
kept); split 60/20/20 per label with a fixed seed. Most of the "ham" messages come from the
[UCI SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
(Almeida & Gómez Hidalgo), which the authors reused.

To rebuild: download the zip from the Mendeley page, unzip `Dataset_5971.csv` into
`data/raw/mendeley/extracted/`, then run `python scripts/prepare_data.py`.

Rules: the rules and the model may be tuned on `train` and `dev`. `test` is only used for the
final numbers in [docs/EVALUATION.md](../docs/EVALUATION.md). `results_test.json` is the raw
output of that run.
