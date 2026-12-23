"""Every change this programme made, and what it did to the benchmark.

**The question this file answers: for each change, did the benchmark go up, down, or nowhere?**

Four outcomes, and the distinctions matter:

- `UP` / `DOWN` — the measured number moved, with the evidence in the row
- `FLAT` — measured, and it did not move
- `NEW` — this change *added* a measurement rather than moving one
- `NONE` — a change with no benchmark effect (a fix, a document, a guard)

**`FLAT` is not a failure.** Five of the twenty-nine rows are `FLAT`, and two of those are the
reason the rule in `docs/ANSWER-SELECTION.md` exists at all.
"""
from __future__ import annotations

from typing import List, NamedTuple, Optional

#: What a row says when the configuration it was measured in is not on the record.
#: A word, not a blank: an unrecorded configuration is a fact about the ledger, and
#: a blank is indistinguishable from a row nobody filled in.
UNRECORDED = "unrecorded"


class Row(NamedTuple):
    wave: int
    change: str
    benchmark: str
    before: str
    after: str
    direction: str          # UP | DOWN | FLAT | NEW | NONE
    note: str = ""
    #: The configuration the before/after numbers were measured in — embedder,
    #: model, corpus, top_k, whatever moved. `UNRECORDED` when nobody wrote it down.
    config: str = UNRECORDED
    #: The sample size behind the row. None when nobody wrote it down.
    n: Optional[int] = None


ROWS: List[Row] = [
    Row(106, "planted facts through compaction", "planted", "—", "5/5 kept, 5/5 caught",
        "NEW", "a verifier that never fails is not a verifier"),
    Row(107, "who the extractor finds, by name shape", "names", "—", "recall 0.921, exact 0.763",
        "NEW", "the gap between the two numbers is the bias"),
    Row(109, "the `&` fix", "names", "exact 0.763", "exact 0.895", "UP",
        "ampersand names 0.00 -> 1.00"),
    Row(110, "the hybrid (FTS5 then vector rerank)", "baseline", "vector 0.725 / 7.8 ms",
        "hybrid 0.725 / 61.9 ms", "FLAT", "matches at 6x the cost: strictly dominated"),
    Row(111, "two CI workflows", "—", "—", "—", "NONE",
        "found LibreOffice missing in CI, so the .pptx tests never ran"),
    Row(112, "a .pptx reader", "docvqa", "2 files, 2 read", "3 files, 3 read", "UP",
        "the suffix was advertised and the format was refused"),
    Row(113, "the reader against LibreOffice", "—", "—", "—", "NONE",
        "a round-trip through its own writer proves nothing"),
    Row(114, "QUICKSTART and the review schedule", "—", "—", "—", "NONE", ""),
    Row(115, "the CLI end to end", "—", "—", "—", "NONE",
        "found `doctor` exiting 1 on a healthy machine"),
    Row(116, "the 120-word floor", "—", "—", "—", "NONE",
        "harvest keeps 120; `ingest --dir` uses 5"),
    Row(117, "the README, refreshed", "—", "—", "—", "NONE",
        "claimed 249 tests when the suite had 1048"),
    Row(118, "the work register, generated", "—", "—", "—", "NONE",
        "79 work logs, zero linked"),
    Row(119, "a third corpus: news", "news_corpus", "—", "0 entities on lowercase text", "NEW",
        "the extractor needs case; 9 entities when cased"),
    Row(120, "`&` segmentation", "names", "exact 0.895", "exact 0.895", "FLAT",
        "a narrow rule; no regression, no gain on this corpus"),
    Row(121, "gap 1 was never a gap", "—", "—", "—", "NONE", "a false gap costs a wave"),
    Row(122, "the bug hunt", "—", "—", "—", "NONE",
        "found DEFAULTS with two dead blocks: harvest had only `render`"),
    Row(123, "what `ask` says", "answers", "—", "accuracy 0.250, citation 0.650", "NEW",
        "the answer layer had never been measured"),
    Row(124, "where the answer is lost", "answers", "—", "ceiling 0.675, selection loss 0.63",
        "NEW", "the material is there and is not used"),
    Row(125, "semantic selection (cosine)", "answers", "0.250", "0.250", "FLAT",
        "changes 8 answers, nets zero: p = 0.72, uninformative not inert"),
    Row(126, "a window of 3 sentences", "answers", "0.250", "0.275", "UP",
        "one question in forty: p = 1.00, not significant"),
    Row(127, "the noise floor", "answers", "—", "95% interval 0.275 wide", "NEW",
        "waves 51 and 52 measured inside the noise"),
    Row(128, "the paired test", "answers", "—", "semantic p=0.72, window p=1.00", "NEW",
        "neither change is significant"),
    Row(129, "a verified fact set", "answer_facts", "0.250 (keyword)", "0.667 (fact)", "UP",
        "the keyword check was understating the system"),
    Row(130, "the identifier bonus", "answer_facts", "0.667", "0.733", "UP",
        "b=0, c=1, p=1.00: the first change with no downside, and not yet proven"),
    Row(131, "a 400-item set", "identifier_set", "0.117", "0.195", "UP",
        "b=3, c=34, p<0.0001: the first significant result"),
    Row(132, "the scope of the bonus", "identifier_set", "—",
        "density 38.8% docs vs 0.1% Wikipedia", "NEW",
        "a benchmark's result is only as wide as its corpus"),
    Row(133, "the prose signal", "prose_facts", "0.100", "0.102", "FLAT",
        "fires on 92.7% of sentences: p = 1.00"),
    Row(134, "signal density, measured first", "density", "—", "has_year 49.9% in band", "NEW",
        "the prediction written before the test"),
    Row(135, "the year bonus at 400 items", "prose_facts", "0.100", "0.125", "FLAT",
        "p = 0.16: read as a falsification, and that reading was wrong"),
    Row(136, "the year bonus at 1,259 items", "prose_facts", "0.110", "0.149", "UP",
        "b=40, c=89, p<0.0001; inert on docs at b=0, c=0"),
    Row(137, "the proper-noun bonus", "identifier_set", "0.193", "0.138", "DOWN",
        "b=32, c=10, p=0.0012: the one change that actively hurts"),
    Row(138, "the synthesis", "—", "—", "—", "NONE",
        "the three-condition rule, and every limit on one page"),
    Row(139, "the benchmark ledger", "—", "—", "32 changes, 7 up / 1 down / 5 flat", "NEW",
        "found tools/data/ was git-ignored, so the file was never committed"),
    Row(140, "a question-dependent signal", "quantity", "0.220", "0.225", "FLAT",
        "b=0, c=3, p=0.25; condition 3 solved by design, condition 1 fails at 63.4% density"),
    Row(141, "the shape of a right answer", "—", "—",
        "cites 3-6 chunks; 982 vs 1024 chars", "NEW",
        "two hypotheses eliminated: not single-chunk, not dilution"),
    Row(142, "the cross-encoder for selection", "answer_facts", "0.733", "0.333", "DOWN",
        "b=6, c=0, p=0.041 at 50x the latency; the proxies encoded domain knowledge"),
    Row(143, "the union hybrid for retrieval", "baseline", "0.700", "0.650", "DOWN",
        "8x the latency, and bigger pools make it worse: a fixed ranker gains nothing from more candidates"),
    Row(144, "intervals on every rate", "—", "—",
        "answer_facts 0.73 [0.48,0.89]; identifier_set 0.17 [0.13,0.20]", "NEW",
        "the 15-question number has a 0.41-wide interval and was quoted as precise"),
    Row(145, "the headline is the most precise number", "—", "—",
        "README ordered by precision, not by size", "NONE",
        "0.733 on 15 questions led the page over 0.149 on 1,259"),
    Row(146, "the fact set, doubled", "answer_facts", "0.733 [0.48,0.89]",
        "0.645 [0.47,0.79]", "FLAT",
        "the number fell because the measurement improved: 0.645 was always inside the old interval"),
    Row(147, "did the new facts inflate the bonus?", "answer_facts", "c=1 of 15", "c=2 of 31",
        "NONE",
        "the same 6.5% proportion: doubling the set doubled the fix, and b=0 again"),
    Row(148, "the last default, verified", "answer_facts", "0.613", "0.613", "NONE",
        "year_bonus is b=0, c=0 on documentation: 1.1% density, inert as predicted"),
    Row(149, "seven more language profiles", "—", "20 profiles", "27 profiles", "NEW",
        "added from linguistic knowledge, and wave 151 validated them"),
    Row(150, "the export builds the database", "—", "two procedures", "one command", "NONE",
        "a refresh that needs two procedures gets half done"),
    Row(151, "the new profiles, validated", "—", "untested hypothesis", "8 of 8 detected", "NEW",
        "hi/mr and bn/as separate, which is the claim that matters"),
    Row(153, "the rerankers, measured", "retrieval", "0.700", "0.725", "FLAT",
        "b=1, c=2, p=1.00 at 2.1x the latency; none stays the default"),
    Row(154, "blocked vs empty search", "—", "one message", "two messages", "NONE",
        "DDG returns a challenge page: 67 anomaly markers, zero result links"),
    Row(155, "the audit and PLAN-V5", "—", "no plan", "210-line plan", "NEW",
        "V3 40/40 verified; 5 blocked on material, 3 on effort, 2 on a decision, 0 bugs"),
    Row(156, "the training folder", "—", "no training data", "9 files, 2 machine-readable", "NEW",
        "every measurement, corpus and plan in one place; target stated before training"),
    Row(157, "the tokenizer backend", "—", "silent fallback to pure", "raises on a bad name", "UP",
        "fertility 1.407-1.745 on 4 genres; hf 0.3 s against a 280 s timeout"),
    Row(158, "the training pairs", "—", "no pairs", "3,800 hard rows", "NEW",
        "ceiling 0.998 prose / 0.500 identifiers; the high ceiling is a warning, not a win"),
    Row(159, "a trained reranker", "answer recall@5", "0.225", "0.235", "FLAT",
        "4 features, split by question: +2 of 200, noise; cosine weight 0.051"),
    Row(160, "IDF overlap", "answer recall@5", "0.225", "0.290", "UP",
        "but a leaked feature produced 0.620 first; weight 4.177 on the label"),
    Row(161, "IDF through the five gates", "answer recall@5", "0.370", "0.444", "DOWN",
        "p=0.076, b=42: a trade, rejected by the gates"),
    Row(162, "IDF as a tiebreak", "answer recall@5", "0.370", "0.366", "FLAT",
        "b 42 -> 5, gain +0.074 -> -0.004: safe and useless"),
    Row(163, "gating on confidence", "answer recall@5", "—", "0.376/0.274/0.460", "NONE",
        "errors in every band; no gate can put a signal where they are"),
    Row(164, "the training record", "—", "7 unrecorded stages", "one page", "NEW",
        "4 findings, 0 improvements, one next step that needs more CPU"),
    Row(165, "the synthesis reflects the arc", "—", "stale since wave 138", "linked and tested", "NONE",
        "a fourth condition: a second lexical signal has nowhere to fire"),
]

ARROW = {"UP": "**UP**", "DOWN": "**DOWN**", "FLAT": "flat", "NEW": "new", "NONE": "—"}


def validate(rows: List[Row]) -> None:
    """The one rule the split exists to enforce: a number travels with its conditions.

    A row may say "not recorded" — the ledger has 165 waves of history and most of
    them were written before anyone thought to record the configuration. What a row
    may not do is state a sample size while leaving the configuration blank, or name
    a configuration while leaving the sample size blank. Those two are the same
    claim made twice, and a ledger that makes one of them is the ledger the external
    audit found: measurements from different configurations, side by side, as if
    they were comparable.
    """
    for row in rows:
        if not row.config or not row.config.strip():
            raise ValueError(f"wave {row.wave}: config is blank; write {UNRECORDED!r} instead")
        if row.n is not None and (not isinstance(row.n, int) or isinstance(row.n, bool)
                                  or row.n <= 0):
            raise ValueError(f"wave {row.wave}: n must be a positive int or None, got {row.n!r}")
        if row.n is not None and row.config == UNRECORDED:
            raise ValueError(
                f"wave {row.wave}: n={row.n} with config {UNRECORDED!r} — a number without "
                "its configuration is not comparable"
            )
        if row.n is None and row.config != UNRECORDED:
            raise ValueError(
                f"wave {row.wave}: config {row.config!r} with no n — the configuration is "
                "only useful next to the sample size it was measured on"
            )
