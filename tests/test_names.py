"""Who the extractor finds, by name shape -- the bias measurement."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import names


def test_the_corpus_is_present():
    assert os.path.isdir(names.CORPUS)
    assert len([n for n in os.listdir(names.CORPUS) if n.endswith(".txt")]) >= 30


def test_most_company_names_are_found():
    report = names.evaluate()
    assert report["recall"] >= 0.85, report["by_shape"]


def test_the_exact_rate_is_reported():
    """Containment is not correctness: `Mahindra Mahindra Limited M M` contains every
    token of `Mahindra & Mahindra` and is still the wrong name."""
    report = names.evaluate()
    assert "exact_rate" in report
    assert report["exact_rate"] < report["recall"], \
        "exact and containment are the same number -- the check is not measuring both"


def test_ampersand_names_are_now_exact():
    """Wave 107 measured **0.00**; wave 109 made `&` a token, and it is **1.00**.

    The test keeps the number honest in both directions: it failed when the bug was
    fixed, which is what a pin is for.
    """
    report = names.evaluate()
    bucket = report["by_shape"].get("ampersand")
    assert bucket is not None, "no ampersand names in the corpus"
    assert bucket["exact_rate"] == 1.0, bucket


def test_single_word_and_two_word_names_are_exact():
    report = names.evaluate()
    for shape in ("single_word", "two_words"):
        bucket = report["by_shape"].get(shape)
        if bucket:
            assert bucket["exact_rate"] == 1.0, (shape, bucket)


def test_the_shapes_are_classified():
    assert names.shape("Mahindra & Mahindra") == "ampersand"
    assert names.shape("Wipro") == "single_word"
    assert names.shape("Tata Steel") == "two_words"
    assert names.shape("Container Corporation of India") == "prepositional"
    assert names.shape("Bharat Heavy Electricals Limited") == "long"


def test_an_ampersand_name_is_not_mangled():
    """The regression this pair of tests exists for."""
    report = names.evaluate()
    mangled = [item for item in report["results"] if item["found"] and not item["exact"]]
    assert not any("&" in item["company"] for item in mangled), mangled


def test_the_exact_rate_improved_and_is_pinned():
    """0.763 before the fix, 0.895 after. A drop below 0.85 is a regression."""
    report = names.evaluate()
    assert report["exact_rate"] >= 0.85, report["by_shape"]
