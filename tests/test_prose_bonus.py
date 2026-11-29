"""V4 Part 59: a prose signal, and why a bonus that fires on everything ranks nothing.

Wave 130's identifier bonus works on documentation (p < 0.0001). Wave 132 measured why it is
inert on prose: 0.1% of Wikipedia sentences carry an identifier.

This wave built the prose-shaped equivalent -- a bonus for quantities and proper nouns -- and
**it does not work either**. The reason is the opposite of wave 132's, and it is the general
principle both results share.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS
from vrusha.eval_sets import prose_facts
from vrusha.generate.compose import has_fact_like


def test_a_quantity_is_fact_like():
    assert has_fact_like("Revenue rose to 1,234 crore in 2019.")


def test_a_proper_noun_is_fact_like():
    assert has_fact_like("The company was bought by Adani Group last year.")


def test_the_bonus_is_off_by_default():
    """It measured **0.100 -> 0.102, b=0, c=1, p=1.00** -- no effect, so it stays off."""
    assert DEFAULTS["query"]["prose_bonus"] == 0.0


def test_the_signal_fires_on_almost_every_prose_sentence():
    """**The mechanism.** A bonus that fires on 92.7% of sentences cannot rank them: it moves
    every candidate by the same amount. Compare the identifier signal at 45% of documentation,
    which does split the field."""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    from vrusha.eval_sets.identifiers import _SENTENCE

    total = fired = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".txt"):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            for sentence in _SENTENCE.split(handle.read()):
                if len(sentence) < 30:
                    continue
                total += 1
                fired += 1 if has_fact_like(sentence) else 0
    assert total > 500
    assert fired / total > 0.85, (fired, total)


def test_the_set_is_built_from_the_corpus_and_verified():
    """Every fact is cut from the text, so it is present by construction -- wave 129's fix."""
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    items = prose_facts.build(folder)
    assert len(items) >= 300
    for item in items[:50]:
        body = open(os.path.join(folder, item.document), encoding="utf-8").read().lower()
        assert item.fact.lower() in body, item.fact


def test_no_question_holds_its_own_answer():
    folder = os.path.join(ROOT, "examples", "corpora", "wiki-companies")
    if not os.path.isdir(folder):
        pytest.skip("the wiki corpus is not present")
    for item in prose_facts.build(folder)[:100]:
        assert item.fact.lower() not in item.question.lower(), item.question
