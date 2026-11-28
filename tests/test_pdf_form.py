"""PDF form fill: a filled field is readable by the reader that wrote it -- and visible.

Two separate claims, and the second is the one that breaks in practice. A field's
`/V` is what a program reads; its `/AP` is what a person sees. Set the value alone and
the field looks **empty** in most readers while reporting its value correctly to code.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import pdf

fitz = pytest.importorskip("fitz", reason="PyMuPDF is the reader for this test")


def _form(tmp_path, name="form.pdf"):
    document = pdf.Document()
    document.page().text("Application form", size=16, bold=True)
    fields = [pdf.Field("name", "Vivek Chaudhary", x=56, y=700),
              pdf.Field("city", "Bengaluru", x=56, y=670),
              pdf.Field("amount", "1,00,000", x=56, y=640)]
    return pdf.write_form(document, str(tmp_path / name), fields=fields)


# ---------------------------------------------------------------------------
# the value, read by a reader this module did not write
# ---------------------------------------------------------------------------


def test_the_fields_are_readable(tmp_path):
    found = pdf.read_fields(_form(tmp_path))
    assert [item["name"] for item in found] == ["name", "city", "amount"]


def test_the_values_are_readable(tmp_path):
    found = {item["name"]: item["value"] for item in pdf.read_fields(_form(tmp_path))}
    assert found == {"name": "Vivek Chaudhary", "city": "Bengaluru",
                     "amount": "1,00,000"}


def test_the_field_type_is_text(tmp_path):
    assert all(item["type"] == "Text" for item in pdf.read_fields(_form(tmp_path)))


def test_the_page_still_has_its_text(tmp_path):
    with fitz.open(_form(tmp_path)) as document:
        assert "Application form" in document[0].get_text()


# ---------------------------------------------------------------------------
# the appearance: the claim that actually breaks
# ---------------------------------------------------------------------------


def test_the_filled_value_is_visible_on_the_page(tmp_path):
    """The bug this part exists to avoid: a value that is present and invisible."""
    with fitz.open(_form(tmp_path)) as document:
        text = document[0].get_text()
    for value in ("Vivek Chaudhary", "Bengaluru", "1,00,000"):
        assert value in text, f"{value!r} is in the field but not on the page"


def test_the_appearance_stream_is_written(tmp_path):
    import zipfile

    path = _form(tmp_path)
    with open(path, "rb") as handle:
        raw = handle.read()
    assert b"/AP" in raw, "no appearance stream"
    assert b"/AcroForm" in raw, "no AcroForm"
    assert b"/NeedAppearances false" in raw, \
        "a reader told to build appearances may draw something else"


def test_an_empty_value_is_still_a_field(tmp_path):
    document = pdf.Document()
    document.page().text("blank form")
    path = pdf.write_form(document, str(tmp_path / "blank.pdf"),
                          fields=[pdf.Field("name", "")])
    found = pdf.read_fields(path)
    assert len(found) == 1 and found[0]["value"] == ""


def test_a_field_with_no_fields_writes_a_plain_page(tmp_path):
    document = pdf.Document()
    document.page().text("no fields")
    path = pdf.write_form(document, str(tmp_path / "none.pdf"))
    assert pdf.read_fields(path) == []


def test_special_characters_in_a_value_survive(tmp_path):
    document = pdf.Document()
    document.page().text("form")
    path = pdf.write_form(document, str(tmp_path / "special.pdf"),
                          fields=[pdf.Field("note", "a (b) c \\ d")])
    found = pdf.read_fields(path)
    assert found[0]["value"] == "a (b) c \\ d"


def test_the_form_opens_with_the_right_page_count(tmp_path):
    with fitz.open(_form(tmp_path)) as document:
        assert document.page_count == 1


def test_a_field_reports_its_rectangle():
    field = pdf.Field("name", "x", x=10, y=20, width=100, height=18)
    assert field.rect == (10, 20, 110, 38)
