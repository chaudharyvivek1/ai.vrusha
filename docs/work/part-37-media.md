# Part 37 — an image as a chunk with a caption and a source

**Wave 94 · `vrusha/store/media.py`, `bench/registry.py`, `tests/test_media.py`**
**The last unbuilt part of `PLAN-V3.md`**

## The clause that is the whole design

> *"the store can answer 'which image' **without pretending to see it**"*

So this module does **not** read the picture. It stores what is *known about* it — where
it came from, what kind it is, what it was captioned — as a `kind='image'` chunk, so the
existing retrieval path finds it:

```
"the chart showing revenue"  ->  a chunk whose text is
                                 "chart: Revenue by segment, FY24"
```

**The caption is the searchable text**, and that is honest: a caption is what a human
wrote about the image, so retrieval over captions is retrieval over descriptions. The
pixels are not read; `store/ocr.py` is the seam for that, and it declines by default.

## An image with no caption still becomes a chunk

```
chart: Revenue by segment, FY24
diagram: figures/map.png              <- no caption, so the source is the text
figure: Cost (figures/tiny.png)       <- a short caption keeps its source
```

**An unfindable image is worse than a badly described one**, because a caller cannot
even learn that it exists. A short caption gets the source appended, because `Cost`
alone would match every document in the store.

## The benchmark

```
images=250  write_ms=33.15  per_image_us=662.99  captioned=250
```

**663 µs per image**, 250 written in 33 ms. That is slower than a prose chunk because
each write is its own commit — and it is still far below any fetch, so an ingest path can
afford it.

## The heuristic I had to fix

`summary()['captioned']` first counted a chunk as captioned if its text after the label
was longer than 24 characters. That **miscounted a short caption that had its source
appended** — `figure: Cost (figures/tiny.png)` read as uncaptioned, because the source
pushed it over the threshold.

Replaced with a rule about *shape* rather than length: a chunk is captioned when its text
is more than `<kind>: <source>`. Verified: three images, two with real captions, reports
`captioned=2`.

## What this does not do

| limitation | why |
|---|---|
| read the pixels | OCR is a seam with no binary here; this stores metadata |
| generate a caption from the image | that needs a vision model, and this project runs on CPU |
| serve the image bytes | the store keeps the text; the file stays where it is |
| deduplicate by `sha` | the hash is stored, not enforced |

## Checklist

- [x] an image becomes a chunk with its caption as text (tested)
- [x] an uncaptioned image still gets its source (tested)
- [x] a short caption keeps its source (tested)
- [x] the kind labels the text (tested)
- [x] a size is appended when known (tested)
- [x] **a payload without Pillow still works** — only the size is missing (tested)
- [x] "which image" is answerable per document (tested)
- [x] another document's images are not returned (tested)
- [x] an inactive image disappears from both views (tested)
- [x] benchmarked: 663 µs per image
- [x] the summary heuristic's bug recorded
