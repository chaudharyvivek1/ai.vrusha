"""An image as a chunk with a caption and a source -- without pretending to see it."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from vrusha.store import media
from vrusha.store.db import Store


def _store(tmp_path):
    store = Store(str(tmp_path / "media.db"))
    doc = store.add_document(url="https://a.test/x", title="t", text="body")
    return store, doc


# ---------------------------------------------------------------------------
# the text that makes an image findable
# ---------------------------------------------------------------------------


def test_a_caption_is_the_searchable_text():
    item = media.describe("figures/revenue.png", "Revenue by segment, FY24",
                          kind="chart")
    assert item.text.startswith("chart: Revenue by segment")


def test_an_image_with_no_caption_still_gets_its_source():
    """An unfindable image is worse than a badly described one."""
    item = media.describe("figures/map.png")
    assert "figures/map.png" in item.text


def test_a_short_caption_keeps_its_source():
    """`Cost` alone would match every document; the source disambiguates."""
    item = media.describe("figures/tiny.png", "Cost", kind="figure")
    assert "Cost" in item.text and "figures/tiny.png" in item.text


def test_a_long_caption_needs_no_source():
    item = media.describe("figures/r.png", "Revenue by segment for the full year",
                          kind="chart")
    assert "figures/r.png" not in item.text


def test_the_kind_labels_the_text():
    assert media.describe("a.png", "A diagram", kind="diagram").text.startswith("diagram:")


def test_a_size_is_appended_when_known():
    item = media.describe("a.png", "A long enough caption to stand alone")
    item.width, item.height = 800, 600
    assert "[800x600]" in item.text


def test_a_payload_gives_a_sha_and_a_size():
    """Pillow is an optional extra, so this skips where it is absent -- the same
    mistake as wave 61, where a module-level PIL import broke CI."""
    Image = pytest.importorskip("PIL.Image")
    import io

    buffer = io.BytesIO()
    Image.new("RGB", (120, 40), "white").save(buffer, format="PNG")
    item = media.describe("a.png", "a caption long enough to stand on its own",
                          payload=buffer.getvalue())
    assert item.sha and (item.width, item.height) == (120, 40)


def test_a_payload_without_pillow_still_works(monkeypatch):
    """Pillow is an optional extra: the chunk is written, only the size is missing."""
    import builtins

    real = builtins.__import__

    def blocked(name, *args, **kwargs):
        if name.startswith("PIL"):
            raise ImportError("no PIL")
        return real(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked)
    item = media.describe("a.png", "caption here", payload=b"\x89PNG\r\n\x1a\nxxxx")
    assert item.sha and item.width == 0


# ---------------------------------------------------------------------------
# the store
# ---------------------------------------------------------------------------


def test_an_image_becomes_a_chunk(tmp_path):
    store, doc = _store(tmp_path)
    chunk_id = media.store_media(store, doc, media.describe("a.png", "A chart of costs"))
    row = store.conn.execute("SELECT kind, text FROM chunks WHERE chunk_id = ?",
                             (chunk_id,)).fetchone()
    assert row["kind"] == "image" and "A chart of costs" in row["text"]
    store.close()


def test_images_for_a_document_answers_which_image(tmp_path):
    store, doc = _store(tmp_path)
    media.store_many(store, doc, [
        media.describe("a.png", "first", kind="chart"),
        media.describe("b.png", "second", kind="diagram")])
    found = media.images_for(store, doc)
    assert len(found) == 2
    assert found[0]["ordinal"] == 0 and found[1]["ordinal"] == 1
    store.close()


def test_another_documents_images_are_not_returned(tmp_path):
    store, doc = _store(tmp_path)
    other = store.add_document(url="https://a.test/y", title="u", text="b")
    media.store_media(store, other, media.describe("z.png", "not mine"))
    assert media.images_for(store, doc) == []
    store.close()


def test_the_summary_counts_images(tmp_path):
    store, doc = _store(tmp_path)
    media.store_many(store, doc, [media.describe("a.png", "one"), 
                                  media.describe("b.png", "")])
    counts = media.summary(store)
    assert counts["images"] == 2
    store.close()


def test_a_deleted_image_leaves_the_count(tmp_path):
    store, doc = _store(tmp_path)
    chunk_id = media.store_media(store, doc, media.describe("a.png", "gone"))
    store.conn.execute("UPDATE chunks SET active = 0 WHERE chunk_id = ?", (chunk_id,))
    store.conn.commit()
    assert media.images_for(store, doc) == []
    assert media.summary(store)["images"] == 0
    store.close()
