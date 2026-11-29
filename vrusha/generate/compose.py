"""The composer: an answer built from retrieved text, with no model at all.

This exists because a trained model is the last thing you get, not the first.
The store is useful on day one; the composer makes it answer on day one. It is
extractive and deterministic: it picks the sentences from the retrieved chunks
that best cover the question, orders them, and cites every one.

It will not write prose. It will not generalise. What it does do is prove that
retrieval is returning the right material — which is the actual bug 90% of the
time — before a model is in the loop confusing the diagnosis.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

from ..store.query import Hit

_STOP = {
    "the", "a", "an", "of", "to", "in", "is", "are", "was", "were", "and", "or",
    "for", "on", "at", "by", "with", "from", "that", "this", "it", "as", "be",
    "what", "which", "how", "why", "when", "who", "does", "do", "did", "can",
    "could", "should", "would", "i", "you", "we", "they", "my", "your",
}

_SENTENCE = re.compile(r"(?<=[.!?।])\s+")


@dataclass
class ComposedAnswer:
    question: str
    answer: str
    citations: List[dict] = field(default_factory=list)
    method: str = "extractive"
    refused: bool = False
    reason: str = ""

    def to_dict(self) -> dict:
        return {
            "question": self.question,
            "answer": self.answer,
            "method": self.method,
            "refused": self.refused,
            "reason": self.reason,
            "citations": self.citations,
        }


def _terms(text: str) -> Dict[str, int]:
    words = [w for w in re.findall(r"[a-zA-Z0-9_]+", text.lower()) if len(w) > 2 and w not in _STOP]
    out: Dict[str, int] = {}
    for word in words:
        out[word] = out.get(word, 0) + 1
    return out


CODE_KINDS = ("module", "class", "function", "block")


def _sentences(text: str) -> List[str]:
    """Split prose into sentences. Code never reaches this function."""
    parts = [p.strip() for p in _SENTENCE.split(text) if p.strip()]
    out: List[str] = []
    for part in parts:
        if len(part) > 400:
            out.extend(part[i:i + 400] for i in range(0, len(part), 400))
        else:
            out.append(part)
    return out


def _code_excerpt(text: str, limit: int = 700) -> str:
    """A whole code unit, trimmed at a line boundary. Never cut mid-token."""
    body = text.strip()
    if len(body) <= limit:
        return body
    cut = body.rfind("\n", 0, limit)
    if cut < limit // 2:
        cut = limit
    return body[:cut].rstrip() + "\n    ..."


def _score(sentence: str, question_terms: Dict[str, int]) -> float:
    words = _terms(sentence)
    if not words:
        return 0.0
    overlap = sum(min(question_terms[w], words[w]) for w in question_terms if w in words)
    if not overlap:
        return 0.0
    # length-normalised, so a long paragraph does not win on volume alone
    return overlap / math.sqrt(len(words))


def _score_with_facts(sentence: str, question_terms: Dict[str, int],
                      identifier_bonus: float, prose_bonus: float,
                      year_bonus: float = 0.0, proper_bonus: float = 0.0,
                      quantity_bonus: float = 0.0) -> float:
    """`_score` plus a bonus for naming something a reader could carry away.

    Two bonuses, because two corpora name different things: **documentation names settings**
    (wave 130), **prose names quantities and proper nouns** (wave 133). Wave 132 measured the
    first at 38.8% of documentation sentences and 0.1% of Wikipedia's, so the second exists
    for the corpus the first cannot reach.
    """
    base = _score(sentence, question_terms)
    if base <= 0:
        return 0.0
    total = base
    if identifier_bonus and has_identifier(sentence):
        total += identifier_bonus
    if prose_bonus and has_fact_like(sentence):
        total += prose_bonus
    if year_bonus and has_year(sentence):
        total += year_bonus
    if proper_bonus and has_proper_noun(sentence):
        total += proper_bonus
    if quantity_bonus and _QUANTITY.search(sentence):
        total += quantity_bonus
    return total


def _score_with_identifier(sentence: str, question_terms: Dict[str, int],
                           bonus: float) -> float:
    """`_score` plus a bonus for naming something concrete.

    Wave 129 measured the failures: the answer found the passage that explains the concept
    and left out the identifier a reader would need. **A reader asking "how do I stop the
    crawler" wants `http.rate_per_host`, not a paragraph about pacing.**
    """
    base = _score(sentence, question_terms)
    if base <= 0:
        return 0.0
    return base + (bonus if has_identifier(sentence) else 0.0)


#: A setting, a flag or a backticked name -- the things wave 129's fact set found missing.
#: **The answer layer explained the concept and omitted the identifier**, so every miss was
#: `http.rate_per_host`, `http.max_redirects` or `allow-scripts`.
_IDENTIFIER = re.compile(r"`[^`]{2,60}`|--[a-z][a-z0-9-]{1,30}|\b[a-z][a-z0-9_]*\.[a-z][a-z0-9_]+\b")


def has_identifier(text: str) -> bool:
    """Does this sentence name a setting, a flag, or a literal?"""
    return bool(_IDENTIFIER.search(text))


#: A quantity or a proper name -- what natural prose actually names. The identifier pattern
#: (wave 130) fires on 0.1% of Wikipedia; **this one fires on most of it**.
_QUANTITY = re.compile(r"\b\d[\d,.]{1,12}\b")
_PROPER_NOUN = re.compile(r"(?<!^)(?<![.!?]\s)\b[A-Z][a-z]{2,}")


#: A four-digit year. Wave 60 measured it at **49.9% of Wikipedia sentences** -- almost exactly
#: the identifier signal's 45% on documentation, which worked -- and predicted this one would
#: work too. **Wave 61 falsified that prediction: 0.100 -> 0.125, b=16, c=26, p=0.16.**
#:
#: **Wave 61 read that null as a falsification of the density rule. Wave 62 showed the null was
#: the sample size:** on 1,259 items the year bonus is significant (0.110 -> 0.149, b=40, c=89,
#: p < 0.0001), and on documentation -- where years are 1.1% of sentences -- it is **completely
#: inert** (b = 0, c = 0).
#:
#: **So the density rule holds, and it was nearly thrown away by a test too small to see the
#: effect. A null result needs a power calculation before it counts as evidence.**
_YEAR = re.compile(r"\b(?:1[89]|20)\d{2}\b")


def has_year(text: str) -> bool:
    return bool(_YEAR.search(text))


#: A capitalised name that is **not the sentence's first word**. Wave 60 measured this at
#: **34.5% of documentation sentences** -- inside the band -- and wave 63 tested it.
#:
#: **It is a significant regression: 0.193 -> 0.138, b = 32, c = 10, p = 0.0012.**
#:
#: The reason: a capitalised name fires on the **same sentences** as the identifier bonus, and
#: the two compete. The identifier answers the question ("what setting controls X"); a proper
#: noun only says "this sentence names something". **A signal in the density band can actively
#: hurt** -- it can outrank the signal that was working.
_PROPER = re.compile(r"(?<!^)(?<![.!?]\s)\b[A-Z][a-z]{2,}")


def has_proper_noun(text: str) -> bool:
    return bool(_PROPER.search(text))


#: Markers that make a question ask for a number. **The signal fires only where the question
#: asks**, which satisfies condition 2 by construction, and it cannot compete with the identifier
#: bonus because it is switched off for questions that do not ask -- condition 3 by construction.
#:
#: **Wave 65 measured it: 0.220 -> 0.225, b = 0, c = 3, p = 0.25.** It never hurts and it does not
#: help, because **condition 1 fails: numbers are on 63.4% of Wikipedia sentences.**
#:
#: **Conditions 2 and 3 can be engineered. Condition 1 cannot be engineered -- it is a property of
#: the corpus, and it can only be measured.**
_ASKS_QUANTITY = ("how many", "how much", "what percentage", "what share", "what year")


def asks_for_quantity(question: str) -> bool:
    lowered = question.lower()
    return any(marker in lowered for marker in _ASKS_QUANTITY)


def has_fact_like(text: str) -> bool:
    """Does this sentence name a quantity or a proper noun?"""
    return bool(_QUANTITY.search(text) or _PROPER_NOUN.search(text))


def _windows(sentences: List[str], size: int) -> List[str]:
    """Consecutive groups of `size` sentences, overlapping by one.

    **The unit hypothesis (wave 126).** Waves 124 and 125 showed that two different
    *scorers* -- word overlap and cosine -- fail identically at 0.250, which means the
    problem is not how a candidate is scored but **what the candidate is**. For these
    questions the answer is often a fact spread across two sentences, and a single
    sentence cannot hold it.
    """
    if size <= 1:
        return sentences
    out: List[str] = []
    for index in range(len(sentences)):
        group = sentences[index:index + size]
        if len(group) == size:
            out.append(" ".join(group))
    return out or sentences


def compose_answer(question: str, hits: Sequence[Hit], cfg: Optional[dict] = None,
                   max_chars: int = 1200, embedder=None,
                   window: int = 1, identifier_bonus: float = 0.0,
                   prose_bonus: float = 0.0, year_bonus: float = 0.0,
                   proper_bonus: float = 0.0, quantity_bonus: float = 0.0,
                   scorer=None) -> ComposedAnswer:
    """Compose an extractive answer from the retrieved hits.

    **`embedder` switches sentence selection from words to meaning.** Wave 124 measured the
    problem: selection scores sentences by term overlap with the question, and the question
    and the answer rarely share terms -- *"how do I stop the crawler from hammering a site"*
    expects **rate, limit**, and the word *hammering* appears nowhere in the answer passage.
    So the sentence holding the answer scored zero and was never selected, while a sentence
    repeating "crawler" won. **Selection lost 63% of the answers retrieval delivered.**

    With an embedder the sentences are scored by cosine against the question, which does not
    need a shared word. **It costs latency** -- one encode of every candidate sentence per
    question -- and wave 125 measured that cost.
    """
    cfg = cfg or {}
    refuse_below = float(cfg.get("query", {}).get("refuse_below", 0.02))
    if not hits:
        return ComposedAnswer(
            question=question, answer="",
            refused=True, reason="nothing retrieved above the refusal threshold",
        )

    # **the cross-encoder path (wave 142).** Every candidate sentence is collected first and
    # scored in one batch, because a cross-encoder costs a forward pass per pair -- one at a
    # time over sixty sentences is the difference between 200 ms and 6 s.
    #
    # This is the mechanism waves 49-66 kept concluding was needed: the bonuses were all
    # proxies for "a sentence of the right kind", and none of them can see whether a sentence
    # **answers this question**. A cross-encoder reads the pair, so it can.
    #
    # **Wave 142 measured it, and it is significantly worse: 0.733 -> 0.333, b=6, c=0, p=0.041,
    # at 50x the latency.** The model is trained on web search passages; on technical
    # documentation about this project it has no signal, while the identifier bonus knows that a
    # question about a setting wants `http.rate_per_host`.
    #
    # **So the proxies were not merely proxies -- they encoded domain knowledge the model does
    # not have.** The path stays, off by default, because a different corpus could reverse this.
    candidates: List[tuple] = []
    if scorer is not None:
        for index, hit in enumerate(hits, start=1):
            for sentence in _windows(_sentences(hit.text), window):
                if len(sentence) >= 30:
                    candidates.append((index, sentence))
        if candidates:
            scores = list(scorer.score(question, [text for _index, text in candidates]))
            if len(scores) == len(candidates):
                ranked_by_model = sorted(
                    ((float(score), index, text, False)
                     for (index, text), score in zip(candidates, scores)),
                    key=lambda row: (-row[0], row[1]))
                chosen_by_model: List[tuple] = []
                seen_by_model: set = set()
                total_by_model = 0
                for score, index, text, is_code in ranked_by_model:
                    key = text[:80].lower()
                    if key in seen_by_model:
                        continue
                    if total_by_model + len(text) > max_chars:
                        break
                    seen_by_model.add(key)
                    chosen_by_model.append((index, text, is_code))
                    total_by_model += len(text)
                if chosen_by_model:
                    chosen_by_model.sort(key=lambda item: item[0])
                    parts_by_model: List[str] = []
                    for index, text, is_code in chosen_by_model:
                        if is_code:
                            language = next((h.lang for h in hits[index - 1:index]
                                             if h.lang), "")
                            parts_by_model.append(f"```{language}\n{text}\n``` [{index}]")
                        else:
                            parts_by_model.append(f"{text} [{index}]")
                    used_by_model = sorted({index for index, _t, _c in chosen_by_model})
                    citations_by_model = [
                        {"index": index, "url": hits[index - 1].url,
                         "title": hits[index - 1].title,
                         "address": str(hits[index - 1].address)
                         if hits[index - 1].address else None,
                         "licence": hits[index - 1].licence}
                        for index in used_by_model]
                    return ComposedAnswer(
                        question=question,
                        answer="\n\n".join(parts_by_model),
                        citations=citations_by_model,
                        method="extractive-cross-encoder")
            # a scorer that returns the wrong number of scores is a bug, not a result:
            # fall through to the word path rather than silently returning nothing

    question_terms = _terms(question)
    # **the semantic path**: cosine against the question instead of shared words
    query_vector = None
    if embedder is not None:
        try:
            query_vector = embedder.encode_one(question)
        except Exception:                     # noqa: BLE001 - an embedder is optional
            query_vector = None
    ranked: List[tuple[float, int, str, bool]] = []
    for index, hit in enumerate(hits, start=1):
        if hit.kind in CODE_KINDS:
            # one candidate per code unit: the unit itself
            excerpt = _code_excerpt(hit.text)
            if len(excerpt) < 20:
                continue
            score = _score(excerpt, question_terms)
            if score > 0:
                ranked.append((score, index, excerpt, True))
            continue
        for sentence in _windows(_sentences(hit.text), window):
            if len(sentence) < 30:
                continue
            if query_vector is not None:
                # no `> 0` filter: a cosine is a ranking, not a gate. The word path needs
                # one because zero means "shares nothing"; a cosine is never zero by
                # accident and gating it would drop the sentences nearest the question.
                score = float(embedder.encode_one(sentence) @ query_vector)
                ranked.append((score, index, sentence, False))
                continue
            score = _score_with_facts(sentence, question_terms, identifier_bonus,
                                      prose_bonus, year_bonus, proper_bonus,
                                      quantity_bonus)
            if score > 0:
                ranked.append((score, index, sentence, False))

    if not ranked:
        # Nothing covers the question. Say so, and offer the nearest material as
        # a pointer rather than dressing it up as an answer.
        top = hits[0]
        preview = re.sub(r"\s+", " ", top.text)[:300]
        return ComposedAnswer(
            question=question,
            answer=(f"Nothing in the store answers this. The closest material is "
                    f"[1] {top.title or top.url}: {preview} [1]"),
            citations=[{"index": 1, "url": top.url, "address": str(top.address) if top.address else None,
                        "title": top.title}],
            method="refusal-nearest",
            refused=True,
            reason="no retrieved sentence covers the question",
        )

    ranked.sort(key=lambda item: (-item[0], item[1]))
    chosen: List[tuple[int, str, bool]] = []
    seen: set[str] = set()
    total = 0
    for score, index, text, is_code in ranked:
        key = text[:80].lower()
        if key in seen:
            continue
        if total + len(text) > max_chars:
            break
        seen.add(key)
        chosen.append((index, text, is_code))
        total += len(text)
        if len(chosen) >= 6:
            break

    # order the answer by source order, which reads better than score order
    chosen.sort(key=lambda item: item[0])
    parts: List[str] = []
    for index, text, is_code in chosen:
        if is_code:
            language = next((h.lang for h in hits[index - 1:index] if h.lang), "")
            parts.append(f"```{language}\n{text}\n``` [{index}]")
        else:
            parts.append(f"{text} [{index}]")
    body = "\n\n".join(parts)

    citations = []
    used = sorted({index for index, _t, _c in chosen})
    for index in used:
        hit = hits[index - 1]
        citations.append({
            "index": index,
            "url": hit.url,
            "title": hit.title,
            "address": str(hit.address) if hit.address else None,
            "licence": hit.licence,
        })

    if hits[0].score < refuse_below:
        return ComposedAnswer(
            question=question, answer="", refused=True,
            reason=f"top score {hits[0].score:.4f} is below the refusal threshold {refuse_below}",
        )

    return ComposedAnswer(question=question, answer=body, citations=citations)


def format_citations(citations: Sequence[dict]) -> str:
    lines = []
    for citation in citations:
        address = citation.get("address") or "unaddressed"
        title = citation.get("title") or citation.get("url")
        lines.append(f"[{citation['index']}] {title} — {citation['url']}  ({address})")
    return "\n".join(lines)
