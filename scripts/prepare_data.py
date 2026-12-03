"""Build the train / dev / test split from the public SMS phishing dataset.

Source: Mishra & Soni, "SMS Phishing Dataset for Machine Learning and Pattern Recognition",
Mendeley Data, v1, 2022, doi:10.17632/f45bkkt8pr.1, licence CC BY 4.0.
Download the zip from https://data.mendeley.com/datasets/f45bkkt8pr/1 and unzip
Dataset_5971.csv into data/raw/mendeley/extracted/ (data/raw is git-ignored).

Labels become: scam (the dataset's "smishing"), spam (marketing / premium-rate spam) and ham.
Duplicates are removed before splitting so the same text can't be in two splits.

    python scripts/prepare_data.py

The split is made once with a fixed seed and committed. Rules and the model may be tuned on
train and dev; test is only for the final numbers in docs/EVALUATION.md.
"""

from __future__ import annotations

import csv
import io
import json
import random
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "mendeley" / "extracted" / "Dataset_5971.csv"
OUT = ROOT / "data" / "sms"
SEED = 2026
SPLITS = {"train": 0.6, "dev": 0.2, "test": 0.2}
LABELS = {"ham": "ham", "spam": "spam", "smishing": "scam"}


def read_rows(path: Path) -> list[tuple[str, str]]:
    # The file is mostly UTF-8 with some Windows-1252 lines (e.g. the £ sign); decode line by line.
    lines = []
    for raw in path.read_bytes().splitlines(keepends=True):
        try:
            lines.append(raw.decode("utf-8"))
        except UnicodeDecodeError:
            lines.append(raw.decode("cp1252", errors="replace"))
    reader = csv.DictReader(io.StringIO("".join(lines)))
    return [(LABELS[r["LABEL"].strip().lower()], " ".join(r["TEXT"].split())) for r in reader]


def main() -> None:
    rows = read_rows(RAW)
    seen: dict[str, tuple[str, str]] = {}
    conflicts = 0
    for label, text in rows:
        key = text.lower()
        if not text:
            continue
        if key in seen and seen[key][0] != label:
            conflicts += 1  # same text, different label: keep the first one
        seen.setdefault(key, (label, text))
    unique = list(seen.values())

    rng = random.Random(SEED)
    out: dict[str, list[dict]] = {name: [] for name in SPLITS}
    for label in sorted({lbl for lbl, _ in unique}):
        group = [t for lbl, t in unique if lbl == label]
        rng.shuffle(group)
        n_train = round(len(group) * SPLITS["train"])
        n_dev = round(len(group) * SPLITS["dev"])
        parts = {"train": group[:n_train], "dev": group[n_train:n_train + n_dev], "test": group[n_train + n_dev:]}
        for name, texts in parts.items():
            out[name] += [{"text": t, "label": label} for t in texts]

    OUT.mkdir(parents=True, exist_ok=True)
    for name, items in out.items():
        rng.shuffle(items)
        with open(OUT / f"{name}.jsonl", "w", encoding="utf-8", newline="\n") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(f"{name:5} {len(items):5}  {dict(Counter(i['label'] for i in items))}")
    print(f"read {len(rows)}, unique {len(unique)}, label conflicts {conflicts}")


if __name__ == "__main__":
    main()
