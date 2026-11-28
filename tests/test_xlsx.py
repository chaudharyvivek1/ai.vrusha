"""`.xlsx` read and write: types intact, and a formula stays a formula."""
import os
import sys
import zipfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import xlsx


def _sample():
    return xlsx.Workbook(sheets=[xlsx.Sheet(name="Costs", rows=[
        [xlsx.Cell("item", "string"), xlsx.Cell("cost", "string")],
        [xlsx.Cell("steel", "string"), xlsx.Cell(1200, "number")],
        [xlsx.Cell("labour", "string"), xlsx.Cell(800.5, "number")],
        [xlsx.Cell(None, "blank"), xlsx.Cell(type="formula", formula="=SUM(B2:B3)")],
    ])])


# ---------------------------------------------------------------------------
# round trip
# ---------------------------------------------------------------------------


def test_a_sheet_round_trips(tmp_path):
    back = xlsx.read(xlsx.write(_sample(), str(tmp_path / "a.xlsx")))
    assert back.summary()["sheets"] == 1
    assert back.sheet("Costs").row(1)[0].value == "steel"


def test_a_formula_is_preserved_as_a_formula(tmp_path):
    back = xlsx.read(xlsx.write(_sample(), str(tmp_path / "b.xlsx")))
    assert back.sheet("Costs").formulas() == ["=SUM(B2:B3)"]
    cell = back.sheet("Costs").cell(3, 1)
    assert cell.type == "formula"
    assert cell.value is None, "a formula must not be evaluated on read"


def test_types_survive(tmp_path):
    back = xlsx.read(xlsx.write(_sample(), str(tmp_path / "c.xlsx")))
    assert [cell.type for cell in back.sheet("Costs").row(0)] == ["string", "string"]
    assert [cell.type for cell in back.sheet("Costs").row(1)] == ["string", "number"]
    assert back.sheet("Costs").cell(1, 1).value == 1200


def test_a_float_stays_a_float(tmp_path):
    back = xlsx.read(xlsx.write(_sample(), str(tmp_path / "d.xlsx")))
    assert back.sheet("Costs").cell(2, 1).value == 800.5


def test_a_blank_is_blank_not_empty_string(tmp_path):
    back = xlsx.read(xlsx.write(_sample(), str(tmp_path / "e.xlsx")))
    assert back.sheet("Costs").cell(3, 0).type == "blank"
    assert back.sheet("Costs").cell(3, 0).value is None


def test_booleans_survive(tmp_path):
    workbook = xlsx.Workbook(sheets=[xlsx.Sheet(name="S", rows=[
        [xlsx.Cell(True, "bool"), xlsx.Cell(False, "bool")]])])
    back = xlsx.read(xlsx.write(workbook, str(tmp_path / "f.xlsx")))
    assert [cell.value for cell in back.sheet("S").row(0)] == [True, False]


def test_two_sheets_survive(tmp_path):
    workbook = xlsx.Workbook(sheets=[
        xlsx.Sheet(name="One", rows=[[xlsx.Cell("a", "string")]]),
        xlsx.Sheet(name="Two", rows=[[xlsx.Cell("b", "string")]])])
    back = xlsx.read(xlsx.write(workbook, str(tmp_path / "g.xlsx")))
    assert [sheet.name for sheet in back.sheets] == ["One", "Two"]
    assert back.sheet("Two").row(0)[0].value == "b"


def test_unicode_survives(tmp_path):
    workbook = xlsx.Workbook(sheets=[xlsx.Sheet(name="S", rows=[
        [xlsx.Cell("₹1,00,000 — नमस्ते", "string")]])])
    back = xlsx.read(xlsx.write(workbook, str(tmp_path / "h.xlsx")))
    assert back.sheet("S").row(0)[0].value == "₹1,00,000 — नमस्ते"


# ---------------------------------------------------------------------------
# the rule: a formula is data
# ---------------------------------------------------------------------------


def test_a_formula_is_never_evaluated():
    """The project rule since wave 1, in its strongest form."""
    cell = xlsx.Cell(type="formula", formula="=SUM(B2:B9)")
    assert cell.value is None
    assert cell.type == "formula"


def test_a_formula_is_written_as_text_not_a_result():
    import io
    import zipfile as _zip

    buffer = io.BytesIO()
    workbook = xlsx.Workbook(sheets=[xlsx.Sheet(name="S", rows=[
        [xlsx.Cell(type="formula", formula="=1+1")]])])
    path = "/tmp/formula-check.xlsx"
    xlsx.write(workbook, path)
    with _zip.ZipFile(path) as archive:
        xml = archive.read("xl/worksheets/sheet1.xml").decode()
    os.unlink(path)
    assert "<f>1+1</f>" in xml
    assert "<v>2</v>" not in xml, "the formula was evaluated and stored as a value"


def test_a_non_xlsx_is_refused_by_name(tmp_path):
    path = tmp_path / "x.xlsx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("hello.txt", "nope")
    with pytest.raises(ValueError) as error:
        xlsx.read(str(path))
    assert "xl/workbook.xml" in str(error.value)


def test_column_letters_round_trip():
    assert xlsx.column_letters(1) == "A"
    assert xlsx.column_letters(26) == "Z"
    assert xlsx.column_letters(27) == "AA"
    assert xlsx.column_index("AA") == 27
