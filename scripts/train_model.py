"""Train the text classifier and export it to src/kavach/model.json.

    pip install -e ".[ml]"
    python scripts/train_model.py

Trains on data/sms/train.jsonl (scam vs ham; spam is left out because its labels mix
marketing with prize scams), picks the regularisation strength and the two thresholds on
data/sms/dev.jsonl, and never looks at the test split.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kavach.classifier import MODEL_PATH, TextModel  # noqa: E402

DATA = ROOT / "data" / "sms"
# Keep false alarms rare: the model may only flag a normal message this often on dev.
MAX_FALSE_ALARM_WEAK = 0.01
MAX_FALSE_ALARM_STRONG = 0.002


def load(split: str) -> tuple[list[str], list[int]]:
    rows = [json.loads(line) for line in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if r["label"] in ("scam", "ham")]
    return [r["text"] for r in rows], [int(r["label"] == "scam") for r in rows]


def threshold_for(probs: list[float], labels: list[int], max_fa: float) -> float:
    """Lowest threshold whose false-alarm rate on normal messages stays under max_fa."""
    ham = sorted((p for p, y in zip(probs, labels, strict=True) if y == 0), reverse=True)
    allowed = int(len(ham) * max_fa)
    return round(min(0.99, max(0.5, ham[allowed] + 1e-6)), 4)


def main() -> None:
    x_train, y_train = load("train")
    x_dev, y_dev = load("dev")

    best = None
    for c in (0.5, 1, 2, 4, 8, 16):
        vec = TfidfVectorizer(lowercase=True, ngram_range=(1, 2), min_df=2, max_features=6000, sublinear_tf=True)
        xt = vec.fit_transform(x_train)
        clf = LogisticRegression(C=c, class_weight="balanced", max_iter=2000).fit(xt, y_train)
        f1 = f1_score(y_dev, clf.predict(vec.transform(x_dev)))
        print(f"C={c:<4} dev F1={f1:.3f}")
        if best is None or f1 > best[0]:
            best = (f1, c, vec, clf)
    f1, c, vec, clf = best

    terms = [
        [term, round(float(vec.idf_[i]), 5), round(float(clf.coef_[0][i]), 5)]
        for term, i in sorted(vec.vocabulary_.items())
        if abs(clf.coef_[0][i]) > 1e-4
    ]
    data = {"terms": terms, "bias": round(float(clf.intercept_[0]), 5), "thresholds": {}}

    # Thresholds come from the exported model itself, so they match what the server computes.
    model = TextModel({**data, "thresholds": {"weak": 0.5, "strong": 0.5}})
    probs = [model.probability(t) for t in x_dev]
    data["thresholds"] = {
        "weak": threshold_for(probs, y_dev, MAX_FALSE_ALARM_WEAK),
        "strong": threshold_for(probs, y_dev, MAX_FALSE_ALARM_STRONG),
    }
    data["info"] = {
        "trained_on": "data/sms/train.jsonl (scam vs ham)",
        "source": "Mishra & Soni 2022, doi:10.17632/f45bkkt8pr.1, CC BY 4.0",
        "C": c,
        "dev_f1": round(f1, 4),
        "terms": len(terms),
    }
    MODEL_PATH.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"best C={c}, dev F1={f1:.3f}, {len(terms)} terms, thresholds {data['thresholds']}")
    print(f"wrote {MODEL_PATH} ({MODEL_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
