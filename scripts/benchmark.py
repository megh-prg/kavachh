"""Compare the detection approaches on the public SMS dataset or the real Indian set.

    python scripts/benchmark.py                      # rules, model, rules+model on the test split
    python scripts/benchmark.py --llm 60             # also the LLM, on 60 scams + 60 normal + 12 spam
    python scripts/benchmark.py --split dev --misses # look at mistakes while tuning (never on test)
    python scripts/benchmark.py --set real --split test           # real Hindi/Hinglish/English set
    python scripts/benchmark.py --set real --split tune --misses  # its mistakes, tune half only

A message counts as flagged when the verdict is SUSPICIOUS or SCAM. Scam vs ham gives the main
numbers; spam (marketing, premium-rate offers) is reported separately because flagging it is
neither clearly right nor wrong. Online link checks are off so results are repeatable.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import statistics
import sys
import time
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ.setdefault("KAVACH_ONLINE_LINK_CHECKS", "0")

from kavach import privacy  # noqa: E402
from kavach.checker import Checker  # noqa: E402
from kavach.classifier import load_model  # noqa: E402
from kavach.config import load_settings  # noqa: E402
from kavach.explainer import build_explainer  # noqa: E402
from kavach.models import Verdict  # noqa: E402

DATA = ROOT / "data" / "sms"
REAL = ROOT / "data" / "real" / "messages.jsonl"
SPLITS = {"sms": ("train", "dev", "test"), "real": ("tune", "test")}
MISSES_ALLOWED = {("sms", "train"), ("sms", "dev"), ("real", "tune")}


def load(split: str, dataset: str = "sms") -> list[dict]:
    if dataset == "real":
        rows = [json.loads(line) for line in REAL.read_text(encoding="utf-8").splitlines() if line.strip()]
        # Same label names as the SMS set; these messages are from India.
        return [{**r, "label": "ham" if r["label"] == "genuine" else r["label"], "country": "IN"}
                for r in rows if r["split"] == split]
    return [json.loads(line) for line in (DATA / f"{split}.jsonl").read_text(encoding="utf-8").splitlines()]


def score(rows: list[dict], flagged: list[bool], seconds: list[float], name: str) -> dict:
    pairs = list(zip(rows, flagged, strict=True))
    tp = sum(f for r, f in pairs if r["label"] == "scam")
    fn = sum(not f for r, f in pairs if r["label"] == "scam")
    fp = sum(f for r, f in pairs if r["label"] == "ham")
    tn = sum(not f for r, f in pairs if r["label"] == "ham")
    spam = [f for r, f in pairs if r["label"] == "spam"]
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "system": name,
        "n": len(rows),
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "false_alarm_rate": fp / (fp + tn) if fp + tn else 0.0,
        "spam_flagged": sum(spam) / len(spam) if spam else 0.0,
        "ms_per_message": 1000 * statistics.mean(seconds) if seconds else 0.0,
        "counts": {"tp": tp, "fn": fn, "fp": fp, "tn": tn},
    }


def run_checker(checker: Checker, rows: list[dict]) -> tuple[list[bool], list[float]]:
    flagged, seconds = [], []
    for r in rows:
        start = time.perf_counter()
        lang = "hi" if r.get("lang") in ("hi", "hinglish") else "en"
        verdict = checker.check(r["text"], lang, r.get("country", "OTHER")).verdict
        seconds.append(time.perf_counter() - start)
        flagged.append(verdict != Verdict.NO_RED_FLAGS)
    return flagged, seconds


def table(results: list[dict]) -> str:
    lines = [
        "| System | Messages | Precision | Recall | F1 | False alarms (normal msgs) | Spam flagged | Time / message |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(
            f"| {r['system']} | {r['n']} | {r['precision']:.1%} | {r['recall']:.1%} | {r['f1']:.3f} "
            f"| {r['false_alarm_rate']:.2%} | {r['spam_flagged']:.0%} | {r['ms_per_message']:.1f} ms |"
        )
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", dest="dataset", default="sms", choices=list(SPLITS))
    ap.add_argument("--split", default="test", choices=["train", "dev", "test", "tune"])
    ap.add_argument("--llm", type=int, default=0, help="also evaluate the LLM on N scams + N normal + N/5 spam")
    ap.add_argument("--misses", action="store_true", help="print mistakes of rules+model (not allowed on test)")
    ap.add_argument("--out", help="write results as JSON")
    args = ap.parse_args()
    if args.split not in SPLITS[args.dataset]:
        sys.exit(f"--set {args.dataset} has splits {', '.join(SPLITS[args.dataset])}")
    if args.misses and (args.dataset, args.split) not in MISSES_ALLOWED:
        sys.exit("Mistakes can only be shown on train/dev (sms) or tune (real); test is for final numbers.")
    if args.dataset == "real" and not REAL.exists():
        sys.exit("No real messages yet: see data/real/README.md and scripts/collect.py.")

    rows = load(args.split, args.dataset)
    if not rows:
        sys.exit("No messages in that split yet.")
    settings = replace(load_settings(), ai_provider="none", online_link_checks=False)
    model = load_model()
    rules_only = Checker(settings)
    with_model = Checker(settings, model=model)

    results = []
    flagged, secs = run_checker(rules_only, rows)
    results.append(score(rows, flagged, secs, "Rules + link checks"))
    if model:
        start = time.perf_counter()
        probs = [model.probability(r["text"]) for r in rows]
        per = (time.perf_counter() - start) / len(rows)
        results.append(score(rows, [p >= model.thresholds["weak"] for p in probs], [per] * len(rows),
                             "Trained model alone"))
        flagged_m, secs_m = run_checker(with_model, rows)
        results.append(score(rows, flagged_m, secs_m, "Rules + model"))

    if args.llm:
        full = load_settings()
        explainer = build_explainer(full)
        if explainer is None:
            sys.exit("--llm needs GROQ_API_KEY or ANTHROPIC_API_KEY in .env")
        # Same number of scams and normal messages, plus a few spam, so recall means something.
        rng = random.Random(7)
        def take(label: str, n: int) -> list[dict]:
            group = [r for r in rows if r["label"] == label]
            return rng.sample(group, min(n, len(group)))

        sample = take("scam", args.llm) + take("ham", args.llm) + take("spam", max(1, args.llm // 5))
        base_flags, base_secs = run_checker(with_model, sample)
        llm_flags, llm_secs, llm_ok, failures = [], [], [], 0
        for i, r in enumerate(sample, 1):
            start = time.perf_counter()
            lang = "hi" if r.get("lang") in ("hi", "hinglish") else "en"
            ai = explainer.explain(privacy.mask(r["text"]), [], lang, r.get("country", "OTHER"))
            llm_secs.append(time.perf_counter() - start)
            failures += ai is None
            llm_ok.append(ai is not None)
            llm_flags.append(ai is not None and ai.verdict_enum != Verdict.NO_RED_FLAGS)
            time.sleep(2.2)  # stay under the free tier's requests per minute
            if i % 25 == 0:
                print(f"  LLM progress {i}/{len(sample)}", file=sys.stderr)
        # Leave out messages whose LLM call failed (rate limit, timeout), so they don't count as "not flagged".
        ok = [i for i, good in enumerate(llm_ok) if good]
        pick = lambda xs: [xs[i] for i in ok]  # noqa: E731
        sub = pick(sample)
        sub_rules, s1 = run_checker(rules_only, sub)
        results.append(score(sub, sub_rules, s1, "Rules alone (LLM sample)"))
        results.append(score(sub, pick(base_flags), pick(base_secs), "Rules + model (LLM sample)"))
        results.append(score(sub, pick(llm_flags), pick(llm_secs), f"LLM alone, {full.ai_provider} (LLM sample)"))
        # The app keeps the stricter verdict, so combined = flagged by either side.
        combined = [a or b for a, b in zip(pick(base_flags), pick(llm_flags), strict=True)]
        results.append(score(sub, combined, [a + b for a, b in zip(pick(base_secs), pick(llm_secs), strict=True)],
                             "Rules + model + LLM (LLM sample)"))
        if failures:
            print(f"LLM calls that failed and were left out: {failures}", file=sys.stderr)

    print(f"Set: {args.dataset}, split: {args.split}, {len(rows)} messages\n")
    print(table(results))
    if args.dataset == "real":
        # The real set mixes languages; show rules + model per language.
        print("\nRules + model by language:\n")
        by_lang = []
        for lang in ("hi", "hinglish", "en"):
            part = [r for r in rows if r["lang"] == lang]
            if part:
                f, s = run_checker(with_model, part)
                by_lang.append(score(part, f, s, {"hi": "Hindi", "hinglish": "Hinglish", "en": "English"}[lang]))
        print(table(by_lang))
    if args.misses:
        print("\nMissed scams:")
        for r, f in zip(rows, flagged_m, strict=True):
            if r["label"] == "scam" and not f:
                print(" -", r["text"][:150])
        print("\nFalse alarms:")
        for r, f in zip(rows, flagged_m, strict=True):
            if r["label"] == "ham" and f:
                print(" -", r["text"][:150])
    if args.out:
        out = {"set": args.dataset, "split": args.split, "results": results}
        Path(args.out).write_text(json.dumps(out, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
