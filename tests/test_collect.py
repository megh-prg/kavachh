"""scripts/collect.py: cleaning, language, fixed halves, duplicates."""

import importlib.util
from pathlib import Path

import pytest

from kavach import rules

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "collect.py"
_spec = importlib.util.spec_from_file_location("collect", SCRIPT)
collect = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(collect)


def test_personal_details_are_removed():
    text = collect.clean("Call  9876543210 or mail ramesh.k@gmail.com, pay to ramesh@okicici, Aadhaar 1234 5678 9012")
    assert "9876543210" not in text and "gmail" not in text and "okicici" not in text and "1234 5678" not in text
    assert "[PHONE]" in text and "[EMAIL]" in text and "[UPI_ID]" in text and "[AADHAAR]" in text


def test_masked_phone_still_counts_for_the_rules():
    cleaned = collect.clean("Bijli kat jayegi, turant sampark karein 9876543210")
    assert "call_personal_number" in {s.id for s in rules.run(cleaned)}


@pytest.mark.parametrize(
    ("text", "lang"),
    [
        ("आपका बिजली कनेक्शन आज रात काट दिया जाएगा", "hi"),
        ("Aapka KYC pending hai, turant update karo warna account band ho jayega", "hinglish"),
        ("Your KYC is pending, update now or your account will be blocked", "en"),
    ],
)
def test_language(text, lang):
    assert collect.language(text) == lang


def test_halves_are_fixed_and_roughly_even():
    texts = [f"message number {i}" for i in range(400)]
    halves = [collect.half(t) for t in texts]
    assert halves == [collect.half(t) for t in texts]
    assert 150 < halves.count("tune") < 250


def test_add_skips_duplicates_and_needs_a_source(tmp_path):
    store = tmp_path / "messages.jsonl"
    twice = ["Aapka KYC pending hai, link pe click karo", "aapka kyc pending hai, link pe click karo"]
    added, skipped = collect.add(twice, "scam", "my phone", store)
    assert (added, skipped) == (1, 1)
    (row,) = collect.load(store)
    assert row["label"] == "scam" and row["source"] == "my phone" and row["split"] in ("tune", "test")
    with pytest.raises(ValueError):
        collect.add(["another message here"], "scam", " ", store)
    with pytest.raises(ValueError):
        collect.add(["another message here"], "maybe", "my phone", store)
