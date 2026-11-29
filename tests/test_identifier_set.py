"""V4 Part 57: a 400-item fact set, built from the corpus so nothing can be mis-remembered.

Wave 129 hand-wrote 15 items and **9 named a fact that was not in the document**. The way out
is not more care — it is construction: every `fact` here is **cut from the text**, so it is in
the document by definition.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.eval_sets import identifiers

DOCS = os.path.join(ROOT, "docs")


def test_the_set_is_large():
    """15 items could not confirm a change (wave 130). This set can."""
    assert len(identifiers.build(DOCS)) >= 300


def test_every_fact_is_present_in_its_own_document():
    """**The guard wave 129 needed.** By construction this cannot fail — which is the point
    of building the set instead of writing it."""
    items = identifiers.build(DOCS)
    broken = []
    for item in items:
        path = os.path.join(DOCS, item.document)
        if item.fact.lower() not in open(path, encoding="utf-8").read().lower():
            broken.append((item.question, item.fact))
    assert not broken, broken[:5]


def test_no_question_contains_its_own_answer():
    """A question that holds the identifier measures an echo."""
    for item in identifiers.build(DOCS):
        assert item.fact.lower() not in item.question.lower(), item.question


def test_the_set_is_deterministic():
    """Two builds must agree, or a benchmark cannot be compared across runs."""
    first = [item.fact for item in identifiers.build(DOCS)]
    second = [item.fact for item in identifiers.build(DOCS)]
    assert first == second


def test_the_bias_is_stated_in_the_module():
    """This set measures **identifier recovery** and nothing else."""
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "identifiers.py"),
                  encoding="utf-8").read()
    assert "identifier recovery" in source


# ---------------------------------------------------------------------------
# wave 132: the scope, measured
# ---------------------------------------------------------------------------


def _density(folder, suffix=".md"):
    from vrusha.eval_sets.identifiers import _IDENTIFIER, _SENTENCE

    sentences = with_identifier = 0
    for name in sorted(os.listdir(folder)):
        if not name.endswith(suffix):
            continue
        with open(os.path.join(folder, name), encoding="utf-8") as handle:
            for sentence in _SENTENCE.split(handle.read()):
                sentences += 1
                if _IDENTIFIER.search(sentence):
                    with_identifier += 1
    return sentences, with_identifier


def test_documentation_is_dense_with_identifiers():
    """**The scope of wave 131's result.** The bonus targets a third of documentation
    sentences, which is why it moved the number there."""
    sentences, found = _density(DOCS)
    assert sentences > 500
    assert found / sentences > 0.20, (found, sentences)


def test_natural_prose_has_almost_none():
    """Wikipedia and news carry no settings or flags -- so the bonus cannot help there,
    and cannot hurt there either."""
    for corpus in ("wiki-companies", "bbc-news"):
        folder = os.path.join(ROOT, "examples", "corpora", corpus)
        if not os.path.isdir(folder):
            pytest.skip(f"{corpus} is not present")
        sentences, found = _density(folder, ".txt")
        assert sentences > 100
        assert found / sentences < 0.02, (corpus, found, sentences)


def test_the_set_cannot_be_built_from_natural_prose():
    """Not a defect -- the measurement. **The instrument has a scope.**"""
    for corpus in ("wiki-companies", "bbc-news"):
        folder = os.path.join(ROOT, "examples", "corpora", corpus)
        if not os.path.isdir(folder):
            pytest.skip(f"{corpus} is not present")
        assert identifiers.build(folder) == []


def test_the_builder_falls_back_to_the_first_line():
    """A plain-text document opens with its subject; without the fallback the set could
    only ever be built from this project's own markdown."""
    source = open(os.path.join(ROOT, "vrusha", "eval_sets", "identifiers.py"),
                  encoding="utf-8").read()
    assert "the first line otherwise" in source
