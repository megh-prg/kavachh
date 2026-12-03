"""Measure how well the rules do on the labelled samples.

    python scripts/evaluate.py            # rules only (free, offline)
    python scripts/evaluate.py --verbose  # also list every mistake

A message counts as "flagged" if the verdict is SCAM or SUSPICIOUS.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kavach.checker import Checker  # noqa: E402
from kavach.classifier import load_model  # noqa: E402
from kavach.config import load_settings  # noqa: E402
from kavach.models import Verdict  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--file", default=str(ROOT / "tests" / "data" / "samples.jsonl"))
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    checker = Checker(settings=load_settings(), explainer=None, model=load_model())  # rules + model, no LLM
    rows = [json.loads(line) for line in Path(args.file).read_text(encoding="utf-8").splitlines()
            if line.strip()]

    tp = fp = tn = fn = 0
    mistakes = []
    for row in rows:
        result = checker.check(row["text"])
        flagged = result.verdict != Verdict.NO_RED_FLAGS
        is_scam = row["label"] == "scam"
        if is_scam and flagged:
            tp += 1
        elif is_scam:
            fn += 1
            mistakes.append(("MISSED SCAM", row["text"], result))
        elif flagged:
            fp += 1
            mistakes.append(("FALSE ALARM", row["text"], result))
        else:
            tn += 1

    scams, legit = tp + fn, tn + fp
    print(f"samples: {len(rows)}   scam: {scams}   genuine: {legit}")
    print(f"caught scams (recall):  {tp}/{scams} = {tp / scams:.1%}" if scams else "no scam rows")
    print(f"false alarms:           {fp}/{legit} = {fp / legit:.1%}" if legit else "no legit rows")
    print(f"accuracy:               {(tp + tn) / len(rows):.1%}")

    if args.verbose and mistakes:
        print("\nMistakes:")
        for kind, text, result in mistakes:
            ids = [s.id for s in result.signals]
            print(f"- {kind} [{result.verdict.label}, score {result.score}, {ids}]\n    {text}")


if __name__ == "__main__":
    main()
