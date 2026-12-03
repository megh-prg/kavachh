"""How well do the rules hold up when scammers disguise words?

Takes the scam messages the rules already catch (the hand-written samples and the dev split),
disguises them the way scammers do, and compares the catch rate with and without
rules.normalize().

    python scripts/robustness.py
"""

from __future__ import annotations

import json
import random
import re
import sys
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kavach import rules  # noqa: E402

LEET = {"o": "0", "i": "1", "e": "3", "a": "@", "s": "$"}
CYRILLIC = {"a": "а", "e": "е", "o": "о", "p": "р", "c": "с"}
ACRONYMS = re.compile(r"\b(OTP|KYC|PIN|CVV|UPI|SIM|PAN)\b", re.IGNORECASE)


def leet(text: str, rng: random.Random) -> str:
    # Change a few letters inside the longer words, like "bl0cked" or "acc0unt".
    def word(m: re.Match) -> str:
        w = m.group(0)
        if len(w) < 4 or rng.random() > 0.5:
            return w
        return "".join(LEET.get(ch, ch) if ch in LEET and rng.random() < 0.5 else ch for ch in w)

    return re.sub(r"[A-Za-z]+", word, text)


def spaced(text: str, rng: random.Random) -> str:
    sep = rng.choice([".", " ", "-"])
    return ACRONYMS.sub(lambda m: sep.join(m.group(0)), text)


def lookalike(text: str, rng: random.Random) -> str:
    return "".join(CYRILLIC.get(ch, ch) if ch in CYRILLIC and rng.random() < 0.3 else ch for ch in text)


def invisible(text: str, rng: random.Random) -> str:
    # Zero-width spaces inside acronyms and some longer words.
    def word(m: re.Match) -> str:
        return m.group(1) + "\u200b" + m.group(2) if rng.random() < 0.2 else m.group(0)

    text = re.sub(r"(\w{4})(\w)", word, text)
    return ACRONYMS.sub(lambda m: "\u200b".join(m.group(0)), text)


TRICKS = {"look-alike digits (0TP, bl0cked)": leet, "spaced letters (O.T.P, K Y C)": spaced,
          "Cyrillic look-alike letters": lookalike, "invisible characters": invisible}


def load() -> list[str]:
    texts = []
    samples = ROOT / "tests" / "data" / "samples.jsonl"
    for line in samples.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["label"] == "scam":
            texts.append(row["text"])
    for line in (ROOT / "data" / "sms" / "dev.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        if row["label"] == "scam":
            texts.append(row["text"])
    return texts


def caught(text: str) -> bool:
    return sum(s.weight for s in rules.run(text)) >= 3 or any(s.critical for s in rules.run(text))


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    base = [t for t in load() if caught(t)]
    print(f"{len(base)} scam messages the rules catch as written\n")
    print("| Disguise | Caught without clean-up | Caught with clean-up |")
    print("|---|---|---|")
    for name, trick in TRICKS.items():
        rng = random.Random(11)
        disguised = [trick(t, rng) for t in base]
        changed = [d for d, t in zip(disguised, base, strict=True) if d != t]
        with mock.patch.object(rules, "normalize", lambda s: s):
            before = sum(caught(d) for d in changed)
        after = sum(caught(d) for d in changed)
        n = len(changed) or 1
        print(f"| {name} ({len(changed)} messages) | {before / n:.0%} | {after / n:.0%} |")


if __name__ == "__main__":
    main()
