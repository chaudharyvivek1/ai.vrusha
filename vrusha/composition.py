"""The composition metric: four outcomes per question, one instrument on both sides.

**Why this exists.** Wave 176 measured a retrieval-to-answer gap by hand -- a 0.806
"ceiling" against a 0.408 answer rate -- and the script that produced it was never
committed, so the number cannot be re-run from this tree. Worse, the two halves were
measured with *different* instruments: `vrusha/evaluate.py` counts "found" as
`all(word in chunk_text for word in keywords)` over **eight concatenated chunks**, and
"says" the same keyword test over a two-sentence answer. A bag of gold words is far
likelier to appear somewhere in eight concatenated chunks than in an answer, so the gap
was partly an artefact of the instrument.

**The instrument here is symmetric.** Both halves ask the same question of a string:

    does this item's verified ``fact`` occur, after SQuAD normalisation, as a
    contiguous run of tokens?

- *found* -- inside the context the composer was actually handed (``top_k`` chunks,
  exactly as `build_context` renders them), not inside the retrieved set as a bag.
- *said* -- inside the answer body the composer returned.

Each question therefore lands in exactly one of four buckets, and only two of them are
composer losses:

===================  ==========================================================
found_and_said       retrieval delivered it and the composer used it
found_and_dropped    **the composer's loss** -- it had the fact and did not say it
missed_and_said       right answer without the evidence: a lucky or leaked answer
missed_and_dropped   retrieval's loss -- the fact was never in the context
===================  ==========================================================

**Aliases.** ``fact`` is one string, so a legitimate paraphrase scores 0 on the *said*
side and the composer looks worse than it is. An item may carry an optional
``aliases`` tuple (at most two accepted renderings, each verified present in its own
document by the same rule that guards ``fact``). Every run reports **both** columns --
``strict`` (``fact`` only) and ``tolerant`` (``fact`` or an alias) -- because "dropped"
and "paraphrased" are two different fixes and one number cannot tell them apart.

Nothing here calls a model, a network or a judge: it is string arithmetic over strings
the pipeline already produced, which is what lets it run in the hourly loop.
"""
from __future__ import annotations

from typing import Callable, Dict, List, Sequence, Tuple

__all__ = ["BUCKETS", "normalise", "contains", "classify", "wilson", "score",
           "both", "both_texts"]

#: The four outcomes, in the order a reader wants them: evidence used, evidence
#: dropped, answer without evidence, and neither.
BUCKETS: Tuple[str, ...] = (
    "found_and_said",
    "found_and_dropped",
    "missed_and_said",
    "missed_and_dropped",
)

#: SQuAD's normalisation drops these before comparing (Rajpurkar et al., 2016, §6.1).
_ARTICLES = frozenset(("a", "an", "the"))

#: Characters removed outright. Punctuation carries no answer content and a fact that
#: is correct should not be failed for a trailing full stop.
_PUNCTUATION = str.maketrans({character: " "
                              for character in "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"})


def normalise(text: str) -> str:
    """Lower-case, strip punctuation, drop ``a``/``an``/``the``, collapse whitespace.

    The same function is applied to the fact, to the context and to the answer, which is
    the whole point: two strings compared under one normalisation cannot disagree about
    what counts as the same words.
    """
    lowered = (text or "").lower().translate(_PUNCTUATION)
    words = [word for word in lowered.split() if word not in _ARTICLES]
    return " ".join(words)


def contains(haystack: str, needle: str) -> bool:
    """Does ``needle`` occur in ``haystack`` as a **contiguous run of whole tokens**?

    Both sides are normalised first. The padding spaces are what make it a token test
    rather than a substring test: ``rate`` must not be satisfied by ``pirate``, and a
    fact whose words sit in two different chunks -- the bag-of-words failure wave 176's
    instrument could not see -- does not count as found.
    """
    wanted = normalise(needle)
    if not wanted:
        return False
    return f" {wanted} " in f" {normalise(haystack)} "


def classify(found: bool, said: bool) -> str:
    """The bucket for one question. Every (found, said) pair has exactly one home."""
    if found and said:
        return "found_and_said"
    if found:
        return "found_and_dropped"
    if said:
        return "missed_and_said"
    return "missed_and_dropped"


def wilson(successes: float, count: float, z: float = 1.96) -> Dict[str, float]:
    """The Wilson score interval for a proportion -- **every rate here carries one**.

    Same formula as ``bench/registry.py:wilson``, re-stated here because ``vrusha`` is the
    product package and does not import the measurement layer. Wilson rather than the
    normal approximation because these proportions sit near 1, where the normal interval
    runs past 1 and understates the lower bound.
    """
    if count <= 0:
        return {}
    proportion = max(0.0, min(1.0, successes / count))
    denominator = 1 + z * z / count
    centre = (proportion + z * z / (2 * count)) / denominator
    spread = (z * ((proportion * (1 - proportion) / count
                    + z * z / (4 * count * count)) ** 0.5) / denominator)
    return {"low": round(max(0.0, centre - spread), 4),
            "high": round(min(1.0, centre + spread), 4)}


def _rate(successes: int, count: int) -> Dict[str, float]:
    """A rate that cannot exist without its denominator."""
    if count <= 0:
        return {"value": 0.0, "n": 0}
    block = {"value": round(successes / count, 4), "n": count}
    block.update(wilson(successes, count))
    return block


def _facts(item, tolerant: bool) -> Tuple[str, ...]:
    """The strings that count as this item's answer, strict or alias-tolerant."""
    fact = getattr(item, "fact", None)
    if fact is None and isinstance(item, dict):
        fact = item.get("fact", "")
    facts: List[str] = [str(fact or "")]
    if tolerant:
        aliases = getattr(item, "aliases", None)
        if aliases is None and isinstance(item, dict):
            aliases = item.get("aliases", ())
        facts.extend(str(alias) for alias in (aliases or ()))
    return tuple(one for one in facts if normalise(one))


def _count(items: Sequence, contexts: Sequence[str], bodies: Sequence[str],
           tolerant: bool, top_k: int) -> dict:
    """The arithmetic, over materialised texts. One pass, no side effects."""
    counts = {bucket: 0 for bucket in BUCKETS}
    outcomes: List[dict] = []
    for item, context, body in zip(items, contexts, bodies):
        question = getattr(item, "question", None)
        if question is None and isinstance(item, dict):
            question = item.get("question", "")
        facts = _facts(item, tolerant)
        found = any(contains(context, fact) for fact in facts)
        said = any(contains(body, fact) for fact in facts)
        bucket = classify(found, said)
        counts[bucket] += 1
        outcomes.append({"question": question, "bucket": bucket,
                         "found": found, "said": said})

    total = len(outcomes)
    found_total = counts["found_and_said"] + counts["found_and_dropped"]
    said_total = counts["found_and_said"] + counts["missed_and_said"]
    return {
        "questions": total,
        "top_k": top_k,
        "instrument": "tolerant" if tolerant else "strict",
        # **the two halves of the gap, one instrument on both sides**
        "ceiling": _rate(found_total, total),
        "answer_rate": _rate(said_total, total),
        # the composer's loss: it was handed the fact and did not say it
        "dropped": _rate(counts["found_and_dropped"], total),
        # the composer's loss as a share of what it was handed, which is the number a
        # selection fix must move
        "selection_loss": _rate(counts["found_and_dropped"], found_total),
        "counts": counts,
        "outcomes": outcomes,
    }


def score(items: Sequence,
          *,
          context_of: Callable[[object], str],
          answer_of: Callable[[object], str],
          tolerant: bool = False,
          top_k: int = 8) -> dict:
    """Count the four outcomes over ``items``.

    ``context_of(item)`` must return the **context the composer was handed** for that
    question -- for this pipeline, ``build_context(retrieval.hits)`` at the same ``top_k``
    ``ask`` used. ``answer_of(item)`` returns the answer body (``Answer.text``, or ``""``
    for a refusal, which is "said nothing" and therefore honest).

    The two callables are injected so the metric can be scored without a store, and so a
    stored run and a fixture go through identical arithmetic.
    """
    items = list(items)
    contexts = [context_of(item) or "" for item in items]
    bodies = [answer_of(item) or "" for item in items]
    return _count(items, contexts, bodies, tolerant, top_k)


def both_texts(items: Sequence, contexts: Sequence[str], bodies: Sequence[str],
               *, top_k: int = 8) -> dict:
    """Score two already-materialised text lists, strict and alias-tolerant.

    This is the form a runner uses: it retrieves and composes once, keeps the context it
    handed the composer and the answer it got back, and scores those exact strings. The
    callable form below is a thin wrapper over it, so a fixture and a stored run cannot
    take different arithmetic.
    """
    items = list(items)
    contexts = list(contexts)
    bodies = list(bodies)
    if not (len(items) == len(contexts) == len(bodies)):
        raise ValueError("items, contexts and bodies must be the same length: "
                         f"{len(items)}, {len(contexts)}, {len(bodies)}")
    strict = _count(items, contexts, bodies, False, top_k)
    tolerant = _count(items, contexts, bodies, True, top_k)
    aliased = sum(1 for item in items if _facts(item, tolerant=True)[1:])
    return {"strict": strict, "tolerant": tolerant,
            "items_with_aliases": aliased,
            "paraphrase_share": round(
                tolerant["answer_rate"]["value"] - strict["answer_rate"]["value"], 4)}


def both(items: Sequence, *, context_of: Callable[[object], str],
         answer_of: Callable[[object], str], top_k: int = 8) -> dict:
    """Strict and alias-tolerant side by side, from **one** pass over the answers.

    The answers and contexts are materialised once and scored twice, so the two columns
    differ only in the strings accepted, never in what the pipeline did. The difference
    between the ``said`` columns is the paraphrase share -- a metric fix. The ``found``
    columns move only when an alias is in the context and the strict fact is not, which is
    the check that an alias is a real rendering and not a licence to pass.
    """
    items = list(items)
    return both_texts(items,
                      [context_of(item) or "" for item in items],
                      [answer_of(item) or "" for item in items],
                      top_k=top_k)
