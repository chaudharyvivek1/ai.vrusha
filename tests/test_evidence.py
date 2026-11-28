"""Merging what the stages found: identical facts collapse, provenance survives."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.store import evidence as ev


def _board(tmp_path):
    from vrusha.store.blackboard import Blackboard
    from vrusha.store.db import Store

    store = Store(str(tmp_path / "board.db"))
    return store, Blackboard(store)


# ---------------------------------------------------------------------------
# merging
# ---------------------------------------------------------------------------


def test_identical_findings_collapse_to_one():
    merged = ev.merge([{"seq": 1, "text": "Infosys is in IT services."},
                       {"seq": 2, "text": "infosys is in it services"}])
    assert len(merged) == 1
    assert merged[0].confirmed == 2
    assert [source["seq"] for source in merged[0].sources] == [1, 2]


def test_different_findings_stay_apart():
    merged = ev.merge([{"seq": 1, "text": "Infosys is in IT services."},
                       {"seq": 2, "text": "Wipro is in IT services."}])
    assert len(merged) == 2


def test_a_near_miss_is_not_merged():
    """The rule is identity, not similarity: two companies must not collapse."""
    merged = ev.merge([{"seq": 1, "text": "Infosys reported revenue of 100."},
                       {"seq": 2, "text": "Infosys reported revenue of 200."}])
    assert len(merged) == 2


def test_empty_findings_are_dropped():
    merged = ev.merge([{"seq": 1, "text": ""}, {"seq": 2, "text": "   "},
                       {"seq": 3, "text": "a fact"}])
    assert len(merged) == 1


def test_the_first_spelling_is_kept():
    merged = ev.merge([{"seq": 1, "text": "Infosys Ltd"},
                       {"seq": 2, "text": "INFOSYS LTD"}])
    assert merged[0].text == "Infosys Ltd"


def test_order_is_first_seen():
    merged = ev.merge([{"seq": 5, "text": "second"}, {"seq": 2, "text": "first"},
                       {"seq": 9, "text": "second"}])
    assert [item.text for item in merged] == ["second", "first"]


def test_provenance_survives_the_merge():
    merged = ev.merge([{"seq": 1, "task": "research a", "agent": "w0", "text": "x"},
                       {"seq": 2, "task": "research b", "agent": "w1", "text": "x"}])
    tasks = {source["task"] for source in merged[0].sources}
    assert tasks == {"research a", "research b"}


# ---------------------------------------------------------------------------
# gathering from a board
# ---------------------------------------------------------------------------


def test_gather_reads_findings_for_one_run(tmp_path):
    store, board = _board(tmp_path)
    board.append("r1", task="t", kind="finding", summary="a fact")
    board.append("r1", task="t", kind="decision", summary="a decision")
    board.append("r2", task="t", kind="finding", summary="another run")
    rows = ev.gather(board, "r1")
    assert len(rows) == 1 and rows[0]["text"] == "a fact"
    store.close()


def test_aggregate_is_gather_then_merge(tmp_path):
    store, board = _board(tmp_path)
    board.append("r1", task="a", kind="finding", summary="same fact")
    board.append("r1", task="b", kind="finding", summary="same fact")
    merged = ev.aggregate(board, "r1")
    assert len(merged) == 1 and merged[0].confirmed == 2
    store.close()


def test_an_empty_run_aggregates_to_nothing(tmp_path):
    store, board = _board(tmp_path)
    assert ev.aggregate(board, "nobody") == []
    store.close()


# ---------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------


def test_render_shows_the_sources():
    merged = ev.merge([{"seq": 1, "text": "a fact"}, {"seq": 2, "text": "a fact"}])
    text = ev.render(merged)
    assert "a fact" in text and "[x2]" in text and "seq 1,2" in text


def test_render_is_empty_for_nothing():
    assert ev.render([]) == ""


def test_summary_counts_what_the_merge_saved():
    merged = ev.merge([{"seq": 1, "text": "a"}, {"seq": 2, "text": "a"},
                       {"seq": 3, "text": "b"}])
    counts = ev.summary(merged)
    assert counts["findings"] == 3 and counts["facts"] == 2
    assert counts["merged"] == 1 and counts["confirmed_twice_or_more"] == 1


def test_a_single_finding_needs_no_merge():
    counts = ev.summary(ev.merge([{"seq": 1, "text": "only"}]))
    assert counts["merged"] == 0 and counts["confirmed_twice_or_more"] == 0


# ---------------------------------------------------------------------------
# conflicts: the evidence disagreeing with itself
# ---------------------------------------------------------------------------


def test_different_numbers_for_one_subject_conflict():
    merged = ev.merge([{"seq": 1, "text": "Infosys reported revenue of 100."},
                       {"seq": 2, "text": "Infosys reported revenue of 200."}])
    found = ev.conflicts(merged)
    assert len(found) == 1
    assert found[0].reason == "different numbers"
    assert found[0].subject.startswith("infosys reported revenue")


def test_a_negation_on_one_side_conflicts():
    merged = ev.merge([{"seq": 1, "text": "Wipro is a subsidiary of Tata."},
                       {"seq": 2, "text": "Wipro is not a subsidiary of Tata."}])
    found = ev.conflicts(merged)
    assert len(found) == 1
    assert found[0].reason == "one side is negated"


def test_the_same_number_does_not_conflict():
    merged = ev.merge([{"seq": 1, "text": "Infosys reported revenue of 100."},
                       {"seq": 2, "text": "Infosys reported revenue of 100 in 2020."}])
    assert ev.conflicts(merged) == []


def test_different_subjects_do_not_conflict():
    merged = ev.merge([{"seq": 1, "text": "Infosys reported revenue of 100."},
                       {"seq": 2, "text": "Wipro reported revenue of 200."}])
    assert ev.conflicts(merged) == []


def test_a_single_fact_cannot_conflict():
    assert ev.conflicts(ev.merge([{"seq": 1, "text": "only one"}])) == []
    assert ev.conflicts([]) == []


def test_a_conflict_keeps_both_sources():
    merged = ev.merge([{"seq": 1, "task": "a", "text": "X is 1 unit."},
                       {"seq": 2, "task": "b", "text": "X is 2 unit."}])
    found = ev.conflicts(merged)
    assert {source["task"] for source in found[0].sources} == {"a", "b"}


def test_a_conflict_is_reported_not_resolved():
    """It reports; it does not choose. Both facts survive the merge."""
    merged = ev.merge([{"seq": 1, "text": "X is 1 unit."},
                       {"seq": 2, "text": "X is 2 unit."}])
    assert len(merged) == 2, "a conflict must not drop a fact"
    assert len(ev.conflicts(merged)) == 1


def test_the_brief_warns_about_a_conflict():
    merged = ev.merge([{"seq": 1, "text": "X is 1 unit."},
                       {"seq": 2, "text": "X is 2 unit."}])
    text = ev.brief(merged)
    assert "conflicts (1)" in text and "different numbers" in text


def test_the_brief_is_plain_when_evidence_agrees():
    merged = ev.merge([{"seq": 1, "text": "a fact"}])
    assert "conflicts" not in ev.brief(merged)
