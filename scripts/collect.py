"""Collect real messages for the Hindi / Hinglish / Indian English test set.

Every message is cleaned before it is saved: phone numbers, Aadhaar, card numbers, emails and
UPI IDs are replaced with [PHONE], [AADHAAR], ... (names you must remove yourself). Each
message is put in a fixed half by a hash of its text: "tune" (you may look at Kavach's
mistakes on it and fix rules) or "test" (only for final numbers). See data/real/README.md.

    python scripts/collect.py add --label scam --source "https://x.com/Cyberdost/status/..." "message text"
    python scripts/collect.py add --label genuine --source "my phone" --file pasted.txt
    python scripts/collect.py stats

With --file, messages are separated by a blank line.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from kavach import privacy  # noqa: E402

STORE = ROOT / "data" / "real" / "messages.jsonl"
LABELS = ("scam", "genuine", "spam")

_DEVANAGARI = re.compile(r"[ऀ-ॿ]")
# Common Hindi words written in Latin letters. Two or more of them means Hinglish.
_HINGLISH = re.compile(
    r"\b(hai|hain|ho|aap|aapka|aapke|aapki|apna|apne|kya|kare|karo|karein|kijiye|nahi|nahin|mat|abhi"
    r"|jaldi|turant|paise|paisa|rupaye|bhej|bhejo|bhejein|batao|bataye|bataiye|milega|milenge|aaj|kal"
    r"|band|ho jayega|jayega|wala|wali|liye|sath|saath|agar|toh|bhi|mein|se|ko|ka|ki|ke)\b",
    re.IGNORECASE,
)


def clean(text: str) -> str:
    text = " ".join(text.split())
    return privacy.mask(text)


def language(text: str) -> str:
    if _DEVANAGARI.search(text):
        return "hi"
    return "hinglish" if len(_HINGLISH.findall(text)) >= 2 else "en"


def half(text: str) -> str:
    """Fixed tune/test assignment, so a message never moves between halves."""
    return "tune" if hashlib.sha1(text.lower().encode("utf-8")).digest()[0] % 2 == 0 else "test"


def load(path: Path = STORE) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def add(texts: list[str], label: str, source: str, path: Path = STORE) -> tuple[int, int]:
    if label not in LABELS:
        raise ValueError(f"label must be one of {LABELS}")
    if not source.strip():
        raise ValueError("say where the message came from (a URL, 'my phone', 'family WhatsApp', ...)")
    existing = {r["text"].lower() for r in load(path)}
    added = skipped = 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        for raw in texts:
            text = clean(raw)
            if len(text) < 8 or text.lower() in existing:
                skipped += 1
                continue
            existing.add(text.lower())
            row = {"text": text, "label": label, "lang": language(text), "split": half(text),
                   "source": source.strip(), "added": date.today().isoformat()}
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            added += 1
    return added, skipped


def stats(rows: list[dict]) -> str:
    lines = [f"{len(rows)} messages", "", "| | scam | genuine | spam |", "|---|---|---|---|"]
    for lang in ("hi", "hinglish", "en"):
        counts = [sum(r["lang"] == lang and r["label"] == lbl for r in rows) for lbl in LABELS]
        lines.append(f"| {lang} | " + " | ".join(map(str, counts)) + " |")
    tune = sum(r["split"] == "tune" for r in rows)
    lines += ["", f"tune: {tune}, test: {len(rows) - tune}"]
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="add one message, or several from a file")
    a.add_argument("--label", required=True, choices=LABELS)
    a.add_argument("--source", required=True)
    a.add_argument("--file", help="text file, messages separated by a blank line")
    a.add_argument("text", nargs="?", help="the message (quote it)")
    sub.add_parser("stats", help="how many messages per language and label")
    args = ap.parse_args()

    if args.cmd == "stats":
        print(stats(load()))
        return
    if args.file:
        content = Path(args.file).read_text(encoding="utf-8")
        texts = [block.strip() for block in re.split(r"\n\s*\n", content) if block.strip()]
    elif args.text:
        texts = [args.text]
    else:
        sys.exit("give the message text or --file")
    added, skipped = add(texts, args.label, args.source)
    print(f"added {added}, skipped {skipped} (duplicates or too short)")
    print(stats(load()))


if __name__ == "__main__":
    main()
