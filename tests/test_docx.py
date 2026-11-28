"""`.docx` read and write on the standard library: a document round-trips."""
import os
import sys
import zipfile

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.docs import docx


def _sample():
    document = docx.Document()
    document.paragraphs.append(docx.heading("Quarterly report", 1))
    document.paragraphs.append(docx.paragraph("Revenue ", ("grew 12%", True)))
    document.paragraphs.append(docx.heading("Detail", 2))
    document.paragraphs.append(docx.paragraph("plain body"))
    document.tables.append(docx.Table(rows=[["a", "b"], ["1", "2"]]))
    return document


# ---------------------------------------------------------------------------
# round trip
# ---------------------------------------------------------------------------


def test_a_document_round_trips(tmp_path):
    path = docx.write(_sample(), str(tmp_path / "a.docx"))
    back = docx.read(path)
    assert back.text.startswith("Quarterly report")
    assert back.summary()["paragraphs"] == 4
    assert back.summary()["headings"] == 2


def test_headings_keep_their_level(tmp_path):
    back = docx.read(docx.write(_sample(), str(tmp_path / "b.docx")))
    assert [(item.heading, item.text) for item in back.headings()] == \
        [(1, "Quarterly report"), (2, "Detail")]


def test_bold_survives(tmp_path):
    back = docx.read(docx.write(_sample(), str(tmp_path / "c.docx")))
    bold = back.paragraphs[1]
    assert bold.bold is True
    assert [run.text for run in bold.runs] == ["Revenue ", "grew 12%"]
    assert [run.bold for run in bold.runs] == [False, True]


def test_tables_survive(tmp_path):
    back = docx.read(docx.write(_sample(), str(tmp_path / "d.docx")))
    assert back.tables[0].rows == [["a", "b"], ["1", "2"]]


def test_text_is_readable_from_bytes(tmp_path):
    path = docx.write(_sample(), str(tmp_path / "e.docx"))
    with open(path, "rb") as handle:
        back = docx.read(handle.read())
    assert back.summary()["paragraphs"] == 4


def test_unicode_survives(tmp_path):
    document = docx.Document()
    document.paragraphs.append(docx.paragraph("₹1,00,000 — नमस्ते"))
    back = docx.read(docx.write(document, str(tmp_path / "f.docx")))
    assert back.text == "₹1,00,000 — नमस्ते"


def test_angle_brackets_are_escaped_not_injected(tmp_path):
    document = docx.Document()
    document.paragraphs.append(docx.paragraph("a < b & c > d"))
    back = docx.read(docx.write(document, str(tmp_path / "g.docx")))
    assert back.text == "a < b & c > d"


# ---------------------------------------------------------------------------
# refusals and what is dropped
# ---------------------------------------------------------------------------


def test_a_non_docx_is_refused_by_name(tmp_path):
    path = tmp_path / "x.docx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("hello.txt", "not a docx")
    with pytest.raises(ValueError) as error:
        docx.read(str(path))
    assert "word/document.xml" in str(error.value)


def test_media_is_reported_as_dropped(tmp_path):
    document = docx.Document()
    document.paragraphs.append(docx.paragraph("text"))
    path = docx.write(document, str(tmp_path / "h.docx"))
    with zipfile.ZipFile(path, "a") as archive:
        archive.writestr("word/media/image1.png", b"\x89PNG")
    back = docx.read(path)
    assert any("media" in name for name in back.dropped)


def test_an_empty_document_round_trips(tmp_path):
    back = docx.read(docx.write(docx.Document(), str(tmp_path / "i.docx")))
    assert back.paragraphs == [] and back.tables == []


def test_a_real_world_heading_style_is_recognised():
    """Word writes `Heading1`; some locales write other names."""
    assert docx.Paragraph(style="Heading1").heading == 1
    assert docx.Paragraph(style="heading 3").heading == 3
    assert docx.Paragraph(style="Titre2").heading == 2
    assert docx.Paragraph(style="Normal").heading == 0
    assert docx.Paragraph(style="").heading == 0
