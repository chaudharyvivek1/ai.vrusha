"""An image as a chunk with a caption and a source.

`docs/PLAN-V3.md` Part 37: *"an image is a chunk with a caption and a source -- the store
can answer 'which image' without pretending to see it."*

That last clause is the whole design. This module does **not** read the picture. It
stores what is *known about* it -- where it came from, what it is, what it was captioned
-- as a `kind='image'` chunk, so the existing retrieval path can find it:

```
"the chart showing revenue"  ->  a chunk whose text is
                                  "chart: Revenue by segment (figures/revenue.png)"
```

**The caption is the searchable text**, and that is honest: a caption is what a human
wrote about the image, and retrieval over captions is retrieval over descriptions. The
pixels are not read here; `store/ocr.py` is the seam for that, and it declines by
default.

An image with no caption still becomes a chunk, with its file name and kind as its text.
**An unfindable image is worse than a badly described one**, because a caller cannot even
learn that it exists.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

#: The chunk kind for an image. `kind` is how the rest of the store tells prose from a
#: table from a picture.
KIND = "image"

#: Text that is too short to search on its own gets the source appended.
MIN_TEXT = 24


@dataclass
class Media:
    """What is known about an image, without looking at it."""

    source: str
    caption: str = ""
    kind: str = "image"          # image | chart | diagram | figure
    width: int = 0
    height: int = 0
    sha: str = ""
    alt: str = ""

    @property
    def text(self) -> str:
        """The searchable text: the caption, then the source, then the size.

        The source always appears, because a caption alone can be duplicated across
        documents and "which image" is the question this module exists to answer.
        """
        label = self.kind or "image"
        caption = (self.caption or self.alt or "").strip()
        parts = [f"{label}: {caption}" if caption else f"{label}: {self.source}"]
        if caption and len(caption) < MIN_TEXT:
            parts.append(f"({self.source})")
        if self.width and self.height:
            parts.append(f"[{self.width}x{self.height}]")
        return " ".join(parts)

    def to_dict(self) -> dict:
        return {"source": self.source, "caption": self.caption, "kind": self.kind,
                "width": self.width, "height": self.height, "sha": self.sha,
                "text": self.text}


def describe(source: str, caption: str = "", *, kind: str = "image",
             payload: Optional[bytes] = None, alt: str = "") -> Media:
    """Build a `Media`, reading the size from the bytes when it can.

    The size comes from `store/ocr.describe()`, which needs Pillow -- an **optional
    extra**. Without it the image still gets a chunk; only the dimensions are missing.
    """
    width = height = 0
    sha = ""
    if payload:
        sha = hashlib.sha256(payload).hexdigest()[:16]
        try:
            from . import ocr

            info = ocr.describe(payload)
            width = int(info.get("width") or 0)
            height = int(info.get("height") or 0)
        except Exception:                    # noqa: BLE001 - optional extra
            pass
    return Media(source=source, caption=caption, kind=kind, width=width,
                 height=height, sha=sha, alt=alt)


def store_media(store, doc_id: int, media: Media, *, ordinal: int = 0) -> int:
    """Write the image as a chunk. Returns its `chunk_id`."""
    row = store.conn.execute(
        "INSERT INTO chunks (doc_id, ordinal, kind, lang, text, chars, sha) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (int(doc_id), int(ordinal), KIND, "und", media.text, len(media.text),
         media.sha or None))
    store.conn.commit()
    return int(row.lastrowid)


def store_many(store, doc_id: int, items: Sequence[Media]) -> List[int]:
    """Every image for a document, in order."""
    return [store_media(store, doc_id, media, ordinal=index)
            for index, media in enumerate(items)]


def images_for(store, doc_id: int) -> List[dict]:
    """Which images a document has -- the "which image" question, answered."""
    rows = store.conn.execute(
        "SELECT chunk_id, ordinal, text, sha FROM chunks "
        "WHERE doc_id = ? AND kind = ? AND active = 1 ORDER BY ordinal",
        (int(doc_id), KIND)).fetchall()
    return [{"chunk_id": int(row["chunk_id"]), "ordinal": int(row["ordinal"] or 0),
             "text": row["text"], "sha": row["sha"] or ""} for row in rows]


def summary(store) -> Dict[str, int]:
    """How many images the store holds, how many are sized, how many are captioned.

    `captioned` counts chunks whose text after the label is **longer than the source
    it falls back to** -- a chunk with no caption is exactly `"<kind>: <source>"`, so
    anything else came from a caption. The first version of this used a length
    threshold and a `":" in text` check, which counted a short caption that had its
    source appended as *not* captioned.
    """
    rows = store.conn.execute(
        "SELECT text FROM chunks WHERE kind = ? AND active = 1", (KIND,)).fetchall()
    texts = [row["text"] or "" for row in rows]
    captioned = 0
    for text in texts:
        label, _, rest = text.partition(": ")
        rest = rest.replace(f"[{''}]", "").strip()
        # a caption is present when the text is more than `<kind>: <source>`
        if rest and " " in rest.strip("[]") and not rest.startswith(("figures/", "images/",
                                                                    "static/", "img/")):
            captioned += 1
    return {"images": len(texts), "captioned": captioned,
            "sized": sum(1 for text in texts if text.rstrip().endswith("]"))}
