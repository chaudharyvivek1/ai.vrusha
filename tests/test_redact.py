"""Redaction: the name is gone, the count is right, and the bytes prove it."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import docx, pdf, redact, xlsx

NAMES = ["Tata", "Tata Consultancy Services", "Infosys"]


# ---------------------------------------------------------------------------
# the three rules
# ---------------------------------------------------------------------------


def test_a_name_is_replaced():
    clean, report = redact.redact("Infosys reported results", NAMES)
    assert clean == "[REDACTED] reported results"
    assert report.counts["Infosys"] == 1


def test_the_longest_name_wins():
    """`Tata` first would leave `[REDACTED] Consultancy Services`, still identifying."""
    clean, _report = redact.redact("Tata Consultancy Services", NAMES)
    assert clean == "[REDACTED]"
    assert "Consultancy" not in clean


def test_a_name_inside_another_word_is_not_replaced():
    clean, report = redact.redact("Tatasky is unrelated", NAMES)
    assert clean == "Tatasky is unrelated"
    assert report.total == 0


def test_matching_is_case_insensitive():
    clean, _report = redact.redact("INFOSYS and infosys", NAMES)
    assert clean == "[REDACTED] and [REDACTED]"


def test_every_occurrence_is_counted():
    _clean, report = redact.redact("Infosys, Infosys and Infosys again", NAMES)
    assert report.counts["Infosys"] == 3 and report.total == 3


def test_the_report_names_each_entity():
    _clean, report = redact.redact("Infosys beat Tata Steel", NAMES)
    assert report.counts == {"Infosys": 1, "Tata": 1}


def test_an_empty_name_list_changes_nothing():
    clean, report = redact.redact("Infosys", [])
    assert clean == "Infosys" and report.total == 0


def test_an_empty_text_is_fine():
    clean, report = redact.redact("", NAMES)
    assert clean == "" and report.total == 0


def test_the_marker_can_be_chosen():
    clean, _report = redact.redact("Infosys", NAMES, marker="***")
    assert clean == "***"


def test_names_in_previews_without_changing_anything():
    assert redact.names_in("Infosys and Tata", NAMES) == ["Tata", "Infosys"]
    assert redact.names_in("nothing here", NAMES) == []


def test_the_report_renders_a_line():
    _clean, report = redact.redact("Infosys", NAMES)
    assert "1 replacement" in report.line()
    assert redact.Report().line() == "nothing redacted"


# ---------------------------------------------------------------------------
# the bytes: the test that makes it redaction
# ---------------------------------------------------------------------------


def test_a_pdf_written_after_redaction_does_not_contain_the_name(tmp_path):
    document = pdf.Document()
    document.page().text("Tata Consultancy Services reported results")
    report = redact.redact_pdf(document, NAMES)
    path = pdf.write(document, str(tmp_path / "a.pdf"))
    with open(path, "rb") as handle:
        raw = handle.read()
    assert b"Tata" not in raw, "the name survives in the file"
    assert b"REDACTED" in raw
    assert report.total == 1


def test_a_docx_written_after_redaction_does_not_contain_the_name(tmp_path):
    document = docx.Document()
    document.paragraphs.append(docx.paragraph("Infosys ", ("grew", True)))
    document.tables.append(docx.Table(rows=[["Infosys", "1200"]]))
    report = redact.redact_docx(document, NAMES)
    path = docx.write(document, str(tmp_path / "a.docx"))
    import zipfile

    with zipfile.ZipFile(path) as archive:
        body = archive.read("word/document.xml").decode()
    assert "Infosys" not in body
    assert report.total == 2, "the paragraph run and the table cell"


def test_an_xlsx_formula_is_not_rewritten(tmp_path):
    """A name in a neighbouring cell must not break the sheet."""
    workbook = xlsx.Workbook(sheets=[xlsx.Sheet(name="S", rows=[
        [xlsx.Cell("Infosys", "string"),
         xlsx.Cell(type="formula", formula="=LEN(A1)")]])])
    redact.redact_xlsx(workbook, NAMES)
    assert workbook.sheets[0].rows[0][0].value == "[REDACTED]"
    assert workbook.sheets[0].rows[0][1].formula == "=LEN(A1)"


def test_redacting_a_document_twice_does_not_double_count(tmp_path):
    document = pdf.Document()
    document.page().text("Infosys")
    first = redact.redact_pdf(document, NAMES)
    second = redact.redact_pdf(document, NAMES)
    assert first.total == 1 and second.total == 0


def test_redact_many_reports_one_total():
    cleaned, report = redact.redact_many(["Infosys", "Tata Steel"], NAMES)
    assert cleaned == ["[REDACTED]", "[REDACTED] Steel"]
    assert report.total == 2
