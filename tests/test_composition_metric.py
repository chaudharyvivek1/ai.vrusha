"""The composition metric: four outcomes, one instrument, and a rate that carries its n.

**Wave 176's gap was partly an artefact.** "Found" was `all(word in chunk_text ...)` over
eight concatenated chunks and "said" was the same keyword test over a two-sentence answer,
so the two halves of the 0.806-vs-0.408 gap were not measured by the same rule. These tests
pin the replacement: a normalised, contiguous, whole-token test, applied identically to the
context the composer was handed and to the answer it returned.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha import composition


def item(question="q", fact="rate per host", aliases=()):
    """A stand-in for `answers.AnswerItem`, including the optional alias tuple."""
    return {"question": question, "fact": fact, "aliases": tuple(aliases)}


# ---------------------------------------------------------------------------
# The normalisation and the contiguous test
# ---------------------------------------------------------------------------


def test_normalise_drops_case_punctuation_and_articles():
    assert composition.normalise("The Rate per HOST.") == "rate per host"
    assert composition.normalise("an Apple, a pear") == "apple pear"
    assert composition.normalise("  spaced \n out  ") == "spaced out"


def test_contains_is_contiguous_not_a_bag_of_words():
    """The exact failure wave 176's instrument could not see."""
    context = "the rate is set per host, and the limit is separate"
    assert composition.contains(context, "rate is set per host")
    # every word is present, in the wrong order: not a fact, not "found"
    assert not composition.contains(context, "host per rate")


def test_contains_is_whole_token_not_substring():
    assert not composition.contains("the pirate ship", "rate")
    assert composition.contains("a rate limit", "rate limit")


def test_contains_normalises_both_sides():
    assert composition.contains("The Rate per HOST.", "rate per host")
    assert composition.contains("the rate per host", "The RATE, per host.")


def test_a_dotted_identifier_normalises_to_spaced_tokens():
    """`http.rate_per_host` is one token to a reader and four to this instrument.

    Recorded because it is the one place the two halves can disagree for a reason that is
    not the composer's: a document that writes `http.rate_per_host` and an answer that
    writes `rate per host` are the same fact under SQuAD normalisation only if both sides
    are normalised -- which they are -- but a *context* that spells it with the dots
    normalises to the same four tokens, so the fact still matches. What does not match is a
    fact string that keeps a prefix the context does not repeat.
    """
    assert composition.normalise("http.rate_per_host") == "http rate per host"
    assert composition.contains("set http.rate_per_host to 2", "rate per host")


def test_contains_of_an_empty_fact_is_false():
    assert not composition.contains("anything", "")
    assert not composition.contains("anything", "   ")


# ---------------------------------------------------------------------------
# The four buckets
# ---------------------------------------------------------------------------


def test_every_pair_has_exactly_one_bucket():
    seen = {composition.classify(found, said)
            for found in (True, False) for said in (True, False)}
    assert seen == set(composition.BUCKETS)


def test_four_outcomes_are_counted_and_sum_to_n():
    items = [item("a"), item("b"), item("c"), item("d")]
    contexts = ["the rate per host is 1", "the rate per host is 1", "nothing here", "nothing"]
    bodies = ["it is rate per host", "unrelated prose", "rate per host anyway", "no"]
    result = composition.score(items, context_of=lambda _i: contexts[items.index(_i)],
                               answer_of=lambda _i: bodies[items.index(_i)])
    assert result["counts"] == {"found_and_said": 1, "found_and_dropped": 1,
                                "missed_and_said": 1, "missed_and_dropped": 1}
    assert sum(result["counts"].values()) == result["questions"] == 4


def test_the_ceiling_counts_found_and_the_answer_rate_counts_said():
    items = [item("a"), item("b")]
    result = composition.both_texts(
        items, ["rate per host", "nothing"], ["unrelated", "rate per host"])
    # one found, one said, and they are different questions
    assert result["strict"]["ceiling"]["value"] == 0.5
    assert result["strict"]["answer_rate"]["value"] == 0.5
    assert result["strict"]["counts"]["found_and_said"] == 0


def test_a_refusal_is_a_said_nothing_and_not_a_crash():
    result = composition.both_texts([item()], ["rate per host"], [""])
    assert result["strict"]["counts"]["found_and_dropped"] == 1
    assert result["strict"]["answer_rate"]["value"] == 0.0


# ---------------------------------------------------------------------------
# The interval, and the denominator
# ---------------------------------------------------------------------------


def test_every_rate_carries_n_and_a_95_interval():
    result = composition.both_texts([item()], ["rate per host"], ["rate per host"])
    for name in ("ceiling", "answer_rate", "dropped", "selection_loss"):
        block = result["strict"][name]
        assert block["n"] == 1, name
        assert 0.0 <= block["low"] <= block["value"] <= block["high"] <= 1.0, name


def test_wilson_matches_the_published_formula():
    """p = 1486/1494 is the case the verifier computed by hand at 13:53Z."""
    block = composition.wilson(1486, 1494)
    assert block["low"] == pytest.approx(0.9895, abs=1e-3)
    assert block["high"] == pytest.approx(0.9973, abs=1e-3)


def test_no_questions_means_no_rate_rather_than_a_zero():
    result = composition.both_texts([], [], [])
    assert result["strict"]["questions"] == 0
    assert result["strict"]["ceiling"] == {"value": 0.0, "n": 0}


def test_mismatched_lengths_are_refused():
    with pytest.raises(ValueError):
        composition.both_texts([item()], ["a", "b"], ["c"])


# ---------------------------------------------------------------------------
# Aliases: two columns, one pass
# ---------------------------------------------------------------------------


def test_an_alias_moves_the_said_column_and_not_the_found_column():
    """A paraphrase is a metric fix, and it must be visible as one."""
    paraphrased = item("q", fact="http.rate_per_host", aliases=("per-host rate setting",))
    result = composition.both_texts([paraphrased],
                                    ["the per-host rate setting is http.rate_per_host"],
                                    ["it uses a per-host rate setting"])
    assert result["strict"]["answer_rate"]["value"] == 0.0
    assert result["tolerant"]["answer_rate"]["value"] == 1.0
    # both facts are in the context, so neither column's ceiling moves
    assert result["strict"]["ceiling"]["value"] == 1.0
    assert result["tolerant"]["ceiling"]["value"] == 1.0
    assert result["items_with_aliases"] == 1
    assert result["paraphrase_share"] == 1.0


def test_an_alias_absent_from_the_context_would_inflate_the_ceiling_and_is_visible():
    """The guard on a dishonest alias: it moves ``found``, which the strict column pins."""
    loose = item("q", fact="not in the context at all", aliases=("rate per host",))
    result = composition.both_texts([loose], ["the rate per host is 1"], ["nothing"])
    assert result["strict"]["ceiling"]["value"] == 0.0
    assert result["tolerant"]["ceiling"]["value"] == 1.0


# ---------------------------------------------------------------------------
# The set this metric is about
# ---------------------------------------------------------------------------


def test_the_committed_fact_set_can_be_scored_by_this_metric():
    """110 items, each with a fact; no aliases yet, which the report must say."""
    from vrusha.eval_sets import answers

    assert len(answers.ITEMS) >= 100
    result = composition.both_texts(answers.ITEMS,
                                    ["" for _ in answers.ITEMS],
                                    ["" for _ in answers.ITEMS])
    assert result["strict"]["questions"] == len(answers.ITEMS)
    assert result["strict"]["counts"]["missed_and_dropped"] == len(answers.ITEMS)
    assert result["items_with_aliases"] == 0


def test_the_script_is_committed_and_importable():
    """Wave 176's number could not be re-run because its script was never committed."""
    path = os.path.join(ROOT, "scripts", "composition_metric.py")
    assert os.path.exists(path)
    text = open(path, encoding="utf-8").read()
    assert "composition.both_texts" in text
    assert "top_k" in text
