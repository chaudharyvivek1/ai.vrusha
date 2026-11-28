"""Formulas as data: what a formula says, never what it computes."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import formula


# ---------------------------------------------------------------------------
# the rule: never evaluated
# ---------------------------------------------------------------------------


def test_a_formula_is_never_evaluated():
    """The project rule since wave 1, in its strongest form."""
    parsed = formula.parse("=SUM(B2:B9)")
    assert not hasattr(parsed, "value"), "a parsed formula has no value"
    assert parsed.source == "=SUM(B2:B9)"


def test_the_module_does_not_use_eval():
    """`re.compile` is a regex; a bare `compile(` is code execution. My first version
    of this test flagged the regex -- the check has to be precise to be useful."""
    import re as _re

    source = open(formula.__file__, encoding="utf-8").read()
    body = source.split('"""', 2)[2]
    for pattern in (r"\beval\s*\(", r"\bexec\s*\(", r"(?<!re\.)\bcompile\s*\("):
        assert not _re.search(pattern, body), f"{pattern} appears in the parser"


# ---------------------------------------------------------------------------
# what it reads
# ---------------------------------------------------------------------------


def test_a_sum_over_a_range():
    parsed = formula.parse("=SUM(B2:B9)")
    assert parsed.function == "SUM"
    assert [item.text for item in parsed.ranges] == ["B2:B9"]
    assert parsed.cells == ["B2", "B9"]


def test_arithmetic_over_cells():
    parsed = formula.parse("=A1+B1*2")
    assert parsed.function == ""
    assert parsed.cells == ["A1", "B1"]
    assert parsed.operators[:2] == ["+", "*"]


def test_a_nested_call_keeps_the_outer_function():
    parsed = formula.parse("=IF(A1>10,SUM(B1:B3),0)")
    assert parsed.function == "IF"
    assert set(parsed.cells) == {"A1", "B1", "B3"}


def test_absolute_references_are_marked():
    parsed = formula.parse("=A1+$B$2")
    absolutes = [item.cell for item in parsed.references if item.absolute]
    assert absolutes == ["$B$2"]


def test_a_sheet_qualified_reference_is_read():
    parsed = formula.parse("=Sheet2!A1")
    assert parsed.references[0].cell == "A1"
    assert parsed.references[0].sheet == "Sheet2"


def test_a_quoted_sheet_name_is_read():
    parsed = formula.parse("='My Sheet'!D4")
    assert parsed.references[0].cell == "D4"
    assert parsed.references[0].sheet == "My Sheet"


def test_a_plain_number_is_a_formula():
    assert formula.parse("=42").ok is True


# ---------------------------------------------------------------------------
# what it refuses, without raising
# ---------------------------------------------------------------------------


def test_an_unclosed_function_is_reported_not_raised():
    parsed = formula.parse("=SUM(B2:B9")
    assert parsed.ok is False
    assert "not closed" in parsed.reason


def test_gibberish_is_reported_not_raised():
    parsed = formula.parse("gibberish here")
    assert parsed.ok is False and parsed.reason


def test_an_empty_formula_is_reported():
    assert formula.parse("").ok is False


# ---------------------------------------------------------------------------
# the questions this exists to answer
# ---------------------------------------------------------------------------


def test_functions_in_a_workbook_are_counted():
    counts = formula.functions_in(["=SUM(A1:A2)", "=SUM(B1:B2)", "=AVERAGE(C1:C2)"])
    assert counts == {"SUM": 2, "AVERAGE": 1}


def test_dependencies_are_counted_without_running_anything():
    counts = formula.depends_on(["=B1+1", "=B1+2", "=C1"])
    assert counts["B1"] == 2 and counts["C1"] == 1


def test_summary_reports_how_many_parsed():
    counts = formula.summary(["=SUM(A1:A2)", "=SUM(", ""])
    assert counts["formulas"] == 3 and counts["failed"] == 2 and counts["ok"] == 1


def test_a_range_endpoint_is_not_double_counted():
    """`B2:B9` is one range; counting B2 and B9 as references too would inflate it."""
    parsed = formula.parse("=SUM(B2:B9)")
    assert parsed.references == []
    assert len(parsed.ranges) == 1


# ---------------------------------------------------------------------------
# the sheet qualifier on a range
# ---------------------------------------------------------------------------


def test_a_range_keeps_its_sheet():
    """`Sheet2!$A$1:$B$9` used to read as `$A$1:$B$9` -- the qualifier vanished."""
    parsed = formula.parse("=VLOOKUP(A1,Sheet2!$A$1:$B$9,2)")
    assert [(item.text, item.sheet) for item in parsed.ranges] == \
        [("$A$1:$B$9", "Sheet2")]


def test_a_quoted_sheet_on_a_range_is_read():
    parsed = formula.parse("=SUM('My Sheet'!A1:B9)")
    assert parsed.ranges[0].sheet == "My Sheet"


def test_both_endpoints_may_carry_the_sheet():
    parsed = formula.parse("=SUM(Sheet1!A1:Sheet1!B9)")
    assert [(item.text, item.sheet) for item in parsed.ranges] == [("A1:B9", "Sheet1")]


def test_an_unqualified_range_still_has_no_sheet():
    assert formula.parse("=SUM(B2:B9)").ranges[0].sheet == ""


def test_the_sheet_survives_in_to_dict():
    parsed = formula.parse("=SUM(Sheet2!A1:B9)")
    assert parsed.to_dict()["ranges"] == [{"range": "A1:B9", "sheet": "Sheet2"}]


def test_a_cross_sheet_range_does_not_become_a_reference():
    """The endpoints of a range are the range's, not separate references."""
    parsed = formula.parse("=SUM(Sheet2!A1:B9)")
    assert parsed.references == []


# ---------------------------------------------------------------------------
# structured table references
# ---------------------------------------------------------------------------


def test_a_structured_reference_is_read():
    parsed = formula.parse("=SUM(Table1[Cost])")
    assert [(item.table, item.column) for item in parsed.structured] == \
        [("Table1", "Cost")]


def test_this_row_is_marked():
    parsed = formula.parse("=Table1[@Cost]*2")
    assert parsed.structured[0].this_row is True
    assert parsed.structured[0].column == "Cost"


def test_a_specifier_is_kept():
    parsed = formula.parse("=SUM(Table1[[#Headers],[Cost]])")
    assert parsed.structured[0].specifier == "#Headers"
    assert parsed.structured[0].column == "Cost"


def test_two_tables_in_one_formula():
    parsed = formula.parse("=SUM(Table1[Cost])+SUM(Table2[Units])")
    assert [item.table for item in parsed.structured] == ["Table1", "Table2"]


def test_a_structured_reference_contributes_no_cells():
    """`Table1[Cost]` is a column; how many rows it has is the table's fact."""
    parsed = formula.parse("=SUM(Table1[Cost])")
    assert parsed.cells == []
    assert parsed.ok is True


def test_a_structured_reference_is_not_mistaken_for_a_function():
    parsed = formula.parse("=Table1[Cost]")
    assert parsed.function == ""
    assert parsed.structured and parsed.ok is True


def test_structured_references_survive_in_to_dict():
    parsed = formula.parse("=SUM(Table1[Cost])")
    assert parsed.to_dict()["structured"] == [
        {"table": "Table1", "column": "Cost", "this_row": False, "specifier": ""}]


def test_a_plain_range_still_works_alongside_them():
    parsed = formula.parse("=SUM(B2:B9)+SUM(Table1[Cost])")
    assert [item.text for item in parsed.ranges] == ["B2:B9"]
    assert [item.table for item in parsed.structured] == ["Table1"]
