import pytest

from kavach.checker import Checker
from kavach.classifier import MODEL_PATH, TextModel, load_model
from kavach.models import Verdict

from .test_checker import SETTINGS

pytestmark = pytest.mark.skipif(not MODEL_PATH.exists(), reason="model.json not trained yet")


def test_model_loads_and_ranks_scams_above_normal_messages():
    model = load_model()
    assert model is not None
    scam = model.probability("URGENT! You have won a 1 week FREE holiday. To claim call 09061701461 now")
    normal = model.probability("Ok, see you at the station at 6. Bring the umbrella")
    assert scam > 0.9 > 0.1 > normal
    assert 0.5 <= model.thresholds["weak"] <= model.thresholds["strong"] < 1


def test_model_alone_can_never_flag_a_message():
    model = load_model()
    sig = model.signal("WINNER!! You have been selected to receive a £900 prize reward! Call 09061701461")
    assert sig is not None and sig.weight <= 2 < SETTINGS.suspicious_threshold
    # The kind of genuine message the model over-scores (see docs/EVALUATION.md).
    alert = "Rs 500.00 debited from A/c XX1234 to VPA shop@okaxis. Not you? Call 1800 1234 (toll free)."
    result = Checker(SETTINGS, model=model).check(alert, "en")
    assert result.verdict == Verdict.NO_RED_FLAGS
    assert not any("trained model" in r for r in result.reasons)


def test_hindi_message_gets_no_model_signal():
    # Trained on English SMS; it shouldn't guess about other scripts.
    assert load_model().signal("कल शाम को मिलते हैं, खाना साथ में खाएँगे") is None


def test_checker_uses_the_model_as_one_more_signal():
    text = (
        "Congratulations ur awarded 500 of CD vouchers or 125gift guaranteed & Free entry 2 100 wkly draw "
        "txt MUSIC to 87066"
    )
    with_model = Checker(SETTINGS, model=load_model()).check(text, "en")
    assert "ml_model" in {s.id for s in with_model.signals}
    assert with_model.verdict >= Verdict.SUSPICIOUS


def test_matches_scikit_learn():
    sklearn = pytest.importorskip("sklearn")  # noqa: F841
    from sklearn.feature_extraction.text import TfidfVectorizer

    model = load_model()
    vocab = sorted(model.terms)
    vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, vocabulary={t: i for i, t in enumerate(vocab)})
    vec.fit(["x"])  # vocabulary is fixed; set idf from the model
    import numpy as np

    vec.idf_ = np.array([model.terms[t][0] for t in vocab])
    text = "Free entry! Claim your prize now, call 08712300220. T&Cs apply"
    row = vec.transform([text]).toarray()[0]
    z = model.bias + sum(row[i] * model.terms[t][1] for i, t in enumerate(vocab))
    import math

    assert abs(1 / (1 + math.exp(-z)) - model.probability(text)) < 1e-9
    assert isinstance(TextModel.features(text), list)
