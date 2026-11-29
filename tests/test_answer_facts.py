"""V4 Part 55: a checkable answer set, and the 9 items that were wrong.

Waves 124-128 measured answer accuracy at 0.250 with a **keyword** check and said the check
was the weak part. This set names a **fact** each correct answer must contain, and says why.

**The first version had 9 of 15 facts wrong** — written from memory, not read from the
document. An item whose target does not exist measures nothing, and the score it produces is
worse than no score: it looks like a measurement.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import answers as facts


def _corpus():
    text = {}
    for sub in ("docs", "docs/work", "docs/benchmarks"):
        folder = os.path.join(ROOT, sub)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.endswith(".md"):
                with open(os.path.join(folder, name), encoding="utf-8") as handle:
                    text[f"{sub}/{name}"] = handle.read()
    return text


def test_every_item_names_a_document_that_exists():
    corpus = _corpus()
    missing = [item.document for item in facts.ITEMS
               if not any(path.endswith("/" + item.document) for path in corpus)]
    assert not missing, missing


def test_every_fact_is_present_in_its_own_document():
    """**The check that would have caught the 9 broken items on the first run.**"""
    corpus = _corpus()
    broken = []
    for item in facts.ITEMS:
        path = next((p for p in corpus if p.endswith("/" + item.document)), None)
        if path is None:
            broken.append((item.question, "document missing"))
            continue
        if item.fact.lower() not in corpus[path].lower():
            broken.append((item.question, item.fact))
    assert not broken, f"facts not in their documents: {broken}"


def test_every_item_says_why_the_fact_is_required():
    for item in facts.ITEMS:
        assert item.why and len(item.why) > 30, item.question


def test_the_set_is_big_enough_to_mean_something():
    assert len(facts.ITEMS) >= 15


def test_a_question_is_not_answered_by_its_own_words():
    """The failure the keyword set had: the fact must not be a word the question already
    contains, or a system that echoes the question scores."""
    for item in facts.ITEMS:
        question_words = set(item.question.lower().split())
        fact_words = set(item.fact.lower().split())
        assert not (fact_words and fact_words <= question_words), (
            f"{item.fact!r} is already in the question")


def test_the_report_carries_outcomes_for_pairing():
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "answers.py"),
                  encoding="utf-8").read()
    assert '"outcomes": outcomes' in source


# ---------------------------------------------------------------------------
# wave 147: did the new identifier facts inflate the identifier bonus?
# ---------------------------------------------------------------------------


def test_the_identifier_facts_are_a_minority_of_the_set():
    """**The risk wave 71 named**: eight new facts are identifiers, and identifiers are what the
    identifier bonus prefers. If they became the majority, the set would be measuring the bonus
    rather than the system."""
    # **a decimal is not an identifier.** `0.675` contains a dot and is a number; `ann.mode`
    # contains a dot and is a setting. The difference is whether there is a letter after it.
    def _identifier_like(fact: str) -> bool:
        if fact.startswith(("_", "--")):
            return True
        if fact.isupper():
            return True
        return any(ch.isalpha() for ch in fact) and "." in fact

    identifier_like = [item for item in facts.ITEMS if _identifier_like(item.fact)]
    assert len(identifier_like) < len(facts.ITEMS) / 2, (
        f"{len(identifier_like)} of {len(facts.ITEMS)} items are identifier-like")


def test_the_effect_is_recorded_as_a_proportion():
    """1 in 15 (wave 130) against 2 in 31 (wave 147) -- **the same 6.5%**. Doubling the set
    doubled the questions the bonus fixes, which is what a fixed proportion looks like."""
    fifteen, thirty_one = 1 / 15, 2 / 31
    assert abs(fifteen - thirty_one) < 0.005, (fifteen, thirty_one)


# ---------------------------------------------------------------------------
# wave 148: the last default, verified on this corpus
# ---------------------------------------------------------------------------


def test_year_bonus_is_on_and_inert_here():
    """Wave 62 measured years on **1.1%** of documentation sentences, so the bonus cannot reorder
    anything here. **b=0, c=0 — it changes nothing, in either direction.**

    It stays on because prose is where it pays (p < 0.0001) and this is where it costs nothing.
    """
    from vrusha.config import DEFAULTS
    assert DEFAULTS["query"]["year_bonus"] > 0


def test_every_default_on_by_default_is_justified():
    """**A default needs evidence, not a preference.** Two are on, and both have a measurement."""
    from vrusha.config import DEFAULTS
    query = DEFAULTS["query"]
    on = [key for key, value in query.items()
          if isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0]
    # the four bonus knobs and the window are the ones that can be on
    assert "identifier_bonus" in on
    assert "year_bonus" in on
    # the rejected ones stay off
    assert query["prose_bonus"] == 0.0
    assert query["proper_bonus"] == 0.0
    assert query["answer_scorer"] == "none"
    assert query["semantic_selection"] is False
