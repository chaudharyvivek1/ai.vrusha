"""DocVQA-shaped: a question whose answer is in a document **this project wrote**.

The document writers (Phase 1) and the retriever (Phase 0) were never connected — a
`.docx` in a folder was invisible to the pipeline that was supposed to read it. This is
the test that proves they compose, across three formats.

The question is not "can it read a docx" — the readers are tested elsewhere. It is "can a
fact that only exists inside a generated document be retrieved", which is the only version
of the question that matters.
"""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.docs import docx, pdf, read, xlsx
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.db import Store
from vrusha.store.embed import HashEmbedder
from vrusha.store.query import retrieve

#: Reading a PDF needs PyMuPDF, an **optional** reader. CI installs only numpy, pytest and
#: charset-normalizer, so the PDF half of this file skips there -- the same pattern as
#: Pillow in wave 61 and wave 94, in a third place.
HAS_PDF = True
try:
    import fitz  # noqa: F401
except ImportError:                          # pragma: no cover - depends on the machine
    HAS_PDF = False

needs_pdf = pytest.mark.skipif(not HAS_PDF, reason="reading a PDF needs PyMuPDF")

#: (format, the fact, the question that should find it)
FACTS = [
    ("docx", "Revenue for the quarter was 1,00,000 rupees.",
     "what was the revenue for the quarter"),
    ("xlsx", "steel | 1200", "what does steel cost"),
    ("pdf", "The licence gate refuses a page with no licence.",
     "what happens to a page with no licence"),
]

#: **Ingest rejects a document under 120 words.** A one-line fact in a `.docx` is
#: therefore invisible -- found by writing exactly that and getting zero chunks. The
#: fixtures below pad each document to a realistic length, and a separate test pins
#: the floor so the limitation is deliberate rather than surprising.
FILLER = ("This paragraph exists to bring the document above the ingest floor. " * 20)


def _write_folder(folder):
    document = docx.Document()
    document.paragraphs.append(docx.heading("Quarterly report", 1))
    document.paragraphs.append(docx.paragraph(FACTS[0][1]))
    document.paragraphs.append(docx.paragraph(FILLER))
    docx.write(document, os.path.join(folder, "report.docx"))

    workbook = xlsx.Workbook(sheets=[xlsx.Sheet(name="Costs", rows=[
        [xlsx.Cell("item", "string"), xlsx.Cell("cost", "string")],
        [xlsx.Cell("steel", "string"), xlsx.Cell(1200, "number")],
        [xlsx.Cell(FILLER, "string"), xlsx.Cell(0, "number")],
        [xlsx.Cell(FILLER, "string"), xlsx.Cell(0, "number")],
        [xlsx.Cell(FILLER, "string"), xlsx.Cell(0, "number")]])])
    xlsx.write(workbook, os.path.join(folder, "costs.xlsx"))

    page = pdf.Document()
    page.page().text(FACTS[2][1])
    page.page().text(FILLER)
    pdf.write(page, os.path.join(folder, "policy.pdf"))


@pytest.fixture()
def pipeline(tmp_path):
    folder = tmp_path / "docs"
    folder.mkdir()
    _write_folder(str(folder))
    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(tmp_path / "store")
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    readings = read.read_folder(str(folder))
    documents = [Document(url=f"file://{os.path.basename(item.path)}",
                          title=os.path.basename(item.path), status=200,
                          text=item.text)
                 for item in readings if item.ok]
    ingest_documents(documents, store, cfg, load_rules(), load_registry(),
                     HashEmbedder(64), licence="MIT", verbose=False)
    yield store, cfg, readings
    store.close()


def test_every_format_is_read(pipeline):
    _store, _cfg, readings = pipeline
    counts = read.summary(readings)
    assert counts["files"] == 3
    expected = 3 if HAS_PDF else 2
    assert counts["read"] == expected, \
        f"{counts['read']} of 3 read; reasons: {counts['reasons']}"
    kinds = {item.kind for item in readings}
    assert {"docx", "xlsx"} <= kinds
    if HAS_PDF:
        assert "pdf" in kinds


def test_a_fact_in_a_docx_is_retrieved(pipeline):
    store, cfg, _readings = pipeline
    found = retrieve(store, HashEmbedder(64), FACTS[0][2], cfg, top_k=3)
    text = " ".join(hit.text for hit in found.hits)
    assert "1,00,000" in text, text[:200]


def test_a_fact_in_an_xlsx_is_retrieved(pipeline):
    store, cfg, _readings = pipeline
    found = retrieve(store, HashEmbedder(64), FACTS[1][2], cfg, top_k=3)
    text = " ".join(hit.text for hit in found.hits)
    assert "steel" in text.lower() and "1200" in text


@needs_pdf
def test_a_fact_in_a_pdf_is_retrieved(pipeline):
    store, cfg, _readings = pipeline
    found = retrieve(store, HashEmbedder(64), FACTS[2][2], cfg, top_k=3)
    text = " ".join(hit.text for hit in found.hits)
    assert "licence" in text.lower()


def test_all_facts_are_retrievable_from_one_store(pipeline):
    """The real question: can a pipeline see several formats at once."""
    store, cfg, _readings = pipeline
    facts = FACTS if HAS_PDF else [item for item in FACTS if item[0] != "pdf"]
    hits = 0
    for _kind, _fact, question in facts:
        if retrieve(store, HashEmbedder(64), question, cfg, top_k=3).hits:
            hits += 1
    assert hits == len(facts)


def test_an_unreadable_file_says_why(tmp_path):
    path = tmp_path / "mystery.bin"
    path.write_bytes(b"\x00\x01\x02")
    result = read.read_file(str(path))
    assert result.ok is False
    assert "not a format" in result.reason


def test_a_corrupt_docx_says_why(tmp_path):
    path = tmp_path / "broken.docx"
    path.write_bytes(b"not a zip")
    result = read.read_file(str(path))
    assert result.ok is False and result.reason


def test_a_short_document_is_rejected_by_the_ingest_floor(tmp_path):
    """The limitation, pinned: a one-line `.docx` never reaches the retriever.

    This is why the fixtures above are padded. It is a **real limit for document QA** —
    a form with one field, a receipt with one line — and it belongs in the work log
    rather than being discovered by a user.
    """
    folder = tmp_path / "short"
    folder.mkdir()
    document = docx.Document()
    document.paragraphs.append(docx.paragraph("Revenue was 1,00,000 rupees."))
    docx.write(document, str(folder / "tiny.docx"))
    reading = read.read_file(str(folder / "tiny.docx"))
    assert reading.ok is True, "the reader is fine; the ingest floor is the problem"

    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    cfg["paths"]["root"] = str(tmp_path / "short-store")
    ensure_dirs(cfg)
    store = Store(resolve(cfg, "db"))
    report = ingest_documents(
        [Document(url="file://tiny.docx", title="tiny.docx", status=200,
                  text=reading.text)],
        store, cfg, load_rules(), load_registry(), HashEmbedder(64),
        licence="MIT", verbose=False)
    assert report.stored == 0
    assert "minimum" in str(report.by_reason)
    store.close()


def test_read_folder_returns_only_document_formats(tmp_path):
    """A `.bin` is not enumerated at all -- `SUFFIXES` decides what a document is."""
    (tmp_path / "a.txt").write_text("hello")
    (tmp_path / "b.bin").write_bytes(b"\x00")
    readings = read.read_folder(str(tmp_path))
    assert [os.path.basename(item.path) for item in readings] == ["a.txt"]
    assert read.summary(readings)["read"] == 1


def test_an_unknown_format_is_refused_when_asked_for_by_name(tmp_path):
    path = tmp_path / "b.bin"
    path.write_bytes(b"\x00")
    result = read.read_file(str(path))
    assert result.ok is False and "not a format" in result.reason


def test_the_summary_counts_a_refusal(tmp_path):
    path = tmp_path / "broken.docx"
    path.write_bytes(b"not a zip")
    counts = read.summary([read.read_file(str(path))])
    assert counts["files"] == 1 and counts["refused"] == 1
    assert counts["reasons"]
