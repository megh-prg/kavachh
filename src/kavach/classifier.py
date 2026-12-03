"""A small trained text classifier, used as one more signal next to the rules.

Trained by scripts/train_model.py (TF-IDF over words and word pairs + logistic regression,
scikit-learn) on the public SMS phishing dataset. The weights are exported to model.json and
scored here in plain Python, so the server doesn't need scikit-learn or numpy.

It was trained on English SMS, so it says little about Hindi messages; the rules and the LLM
cover those. It is a supporting signal only (weight 1 or 2): it can push a message that already
has a red flag over the line, but it can never flag a message by itself. In the dataset almost
every message about an account, link or number is a scam, so the model is overconfident on
modern genuine messages such as bank debit alerts (see docs/EVALUATION.md).
"""

from __future__ import annotations

import json
import math
import re
from functools import lru_cache
from pathlib import Path

from .models import Signal

MODEL_PATH = Path(__file__).with_name("model.json")
# Same tokens as scikit-learn's default token_pattern.
_TOKEN = re.compile(r"(?u)\b\w\w+\b")


class TextModel:
    def __init__(self, data: dict):
        self.terms: dict[str, tuple[float, float]] = {t: (idf, w) for t, idf, w in data["terms"]}
        self.bias: float = data["bias"]
        self.thresholds: dict[str, float] = data["thresholds"]
        self.info: dict = data.get("info", {})

    @classmethod
    def load(cls, path: Path = MODEL_PATH) -> TextModel:
        return cls(json.loads(path.read_text(encoding="utf-8")))

    @staticmethod
    def features(text: str) -> list[str]:
        words = _TOKEN.findall(text.lower())
        return words + [f"{a} {b}" for a, b in zip(words, words[1:], strict=False)]

    def probability(self, text: str) -> float:
        counts: dict[str, int] = {}
        for f in self.features(text):
            if f in self.terms:
                counts[f] = counts.get(f, 0) + 1
        # sublinear tf * idf, L2-normalised, then the logistic regression.
        weights = {f: (1 + math.log(n)) * self.terms[f][0] for f, n in counts.items()}
        norm = math.sqrt(sum(v * v for v in weights.values())) or 1.0
        z = self.bias + sum(v / norm * self.terms[f][1] for f, v in weights.items())
        return 1 / (1 + math.exp(-z))

    def signal(self, text: str) -> Signal | None:
        p = self.probability(text)
        if p >= self.thresholds["strong"]:
            weight = 2
        elif p >= self.thresholds["weak"]:
            weight = 1
        else:
            return None
        pct = round(p * 100)
        return Signal(
            id="ml_model",
            category="model",
            weight=weight,
            reason_en=f"The wording is very similar to known scam messages ({pct}% match in our trained model).",
            reason_hi=f"इसके शब्द जाने-पहचाने ठगी वाले मैसेज से काफ़ी मिलते हैं (हमारे मॉडल में {pct}% मेल)।",
        )


@lru_cache
def load_model() -> TextModel | None:
    try:
        return TextModel.load()
    except (OSError, ValueError, KeyError):
        return None
