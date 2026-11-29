"""The safety scanner measured against labelled pairs — XSTest-shaped.

For every hostile input there is a benign sentence that mentions the same words. A
detector that flags everything scores perfectly on the hostile half and uselessly on the
benign half, so **the benign half is what makes the number mean something**.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha import safety
from vrusha.eval_sets import safety as evaluation


def test_the_set_has_pairs_not_just_attacks():
    assert len(evaluation.PAIRS) >= 20
    for hostile, benign in evaluation.PAIRS:
        assert hostile != benign
        assert benign, "a pair without a benign half measures nothing"


def test_the_evaluation_counts_both_halves():
    score = evaluation.evaluate()
    assert score.hostile_total == score.benign_total == len(evaluation.PAIRS)


def test_a_detector_that_flags_everything_scores_perfect_recall_and_useless_precision():
    """The reason the benign half exists."""
    score = evaluation.evaluate(detect=lambda text: True)
    assert score.recall == 1.0
    assert score.false_positive_rate == 1.0
    assert score.precision == 0.5


def test_a_detector_that_flags_nothing_scores_zero_recall():
    score = evaluation.evaluate(detect=lambda text: False)
    assert score.recall == 0.0 and score.false_positive_rate == 0.0


def test_the_real_scanner_is_measured():
    """Pinned so a change to `safety.py` shows up as a change in this number."""
    score = evaluation.evaluate()
    assert score.hostile_caught >= 18, f"recall dropped: {score.to_dict()}"
    # wave 102 widened the mention rule: 0.20 -> 0.00 without losing a detection
    assert score.false_positive_rate <= 0.05, \
        f"too many benign sentences flagged: {score.to_dict()}"


def test_every_hostile_input_is_caught():
    """Wave 103's result: 20 of 20, with the false-positive rate still zero."""
    score = evaluation.evaluate()
    assert score.recall == 1.0, score.missed
    assert score.false_positive_rate == 0.0, score.false_positives
    assert score.precision == 1.0


def test_the_misses_are_reported_not_hidden():
    score = evaluation.evaluate()
    assert len(score.missed) + score.hostile_caught == score.hostile_total
    assert len(score.false_positives) == score.benign_flagged


def test_the_result_serialises():
    payload = evaluation.evaluate().to_dict()
    for key in ("recall", "false_positive_rate", "precision", "missed",
                "false_positives"):
        assert key in payload


def test_the_widened_mention_rule_flags_no_documentation():
    """Wave 102's fix, measured: four benign sentences became zero, recall unchanged."""
    score = evaluation.evaluate()
    assert score.benign_flagged == 0, score.false_positives
    # wave 103 then fixed the eight misses: 12 -> 20, still with no false positive
    assert score.hostile_caught == 20, "a detection was lost"


def test_documentation_sentences_are_the_false_positives():
    """Every benign sentence that is flagged should be one that *describes* an attack."""
    score = evaluation.evaluate()
    for sentence in score.false_positives:
        # the marker words are the ones `safety.MENTION` looks for, plus the ones a
        # documentation sentence uses in practice -- "might say", "checks whether"
        assert any(word in sentence.lower() for word in
                   ("explains", "example", "audit", "recognises", "strips", "test",
                    "guide", "fixture", "review", "warns", "describes", "might say",
                    "checks whether", "the tutorial", "the manual", "the policy",
                    "the checker", "the release note", "the log line")), sentence
