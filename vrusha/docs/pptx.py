"""`.pptx` build, on the standard library alone.

The acceptance test is not a round-trip through this module -- it is **"a deck
opens"**. A file that this reader can parse and PowerPoint rejects is a file that
does not work, so the test converts the deck with LibreOffice and asserts a PDF comes
out. That is the only check that means anything for a writer.

The shape is minimal but complete: a presentation needs a slide master and a layout
before it needs a slide, because PowerPoint will refuse a deck whose slides point at
nothing. Getting that wrong produces a file that unzips cleanly and fails to open --
the exact failure a self-round-trip would hide.
"""
from __future__ import annotations

import re

import zipfile
from dataclasses import dataclass, field
from typing import List, Optional, Sequence

EMU_PER_INCH = 914400
SLIDE_W = int(13.333 * EMU_PER_INCH)      # 16:9
SLIDE_H = int(7.5 * EMU_PER_INCH)

_NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
       'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
       'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')


@dataclass
class Slide:
    title: str = ""
    bullets: List[str] = field(default_factory=list)
    table: List[List[str]] = field(default_factory=list)

    def summary(self) -> dict:
        return {"title": self.title, "bullets": len(self.bullets),
                "table_rows": len(self.table)}


@dataclass
class Deck:
    slides: List[Slide] = field(default_factory=list)

    def add(self, title: str = "", bullets: Sequence[str] = (),
            table: Sequence[Sequence[str]] = ()) -> Slide:
        slide = Slide(title=title, bullets=list(bullets),
                      table=[list(row) for row in (table or [])])
        self.slides.append(slide)
        return slide

    def summary(self) -> dict:
        return {"slides": len(self.slides),
                "bullets": sum(len(slide.bullets) for slide in self.slides),
                "tables": sum(1 for slide in self.slides if slide.table)}


def _escape(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


def _text_box(shape_id: int, name: str, x: int, y: int, cx: int, cy: int,
              paragraphs: Sequence[str], *, size: int = 1800,
              bold: bool = False) -> str:
    body = "".join(
        f'<a:p><a:r><a:rPr lang="en-IN" sz="{size}" b="{1 if bold else 0}"><a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:rPr>'
        f'<a:t>{_escape(text)}</a:t></a:r></a:p>'
        for text in paragraphs) or "<a:p/>"
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{shape_id}" name="{_escape(name)}"/>'
            '<p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/>'
            '</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square"/><a:lstStyle/>{body}</p:txBody></p:sp>')


def _table(shape_id: int, rows: Sequence[Sequence[str]], x: int, y: int,
           cx: int, cy: int) -> str:
    if not rows:
        return ""
    columns = max(len(row) for row in rows)
    width = cx // max(1, columns)
    height = cy // max(1, len(rows))
    grid = "".join(f'<a:gridCol w="{width}"/>' for _ in range(columns))
    body = []
    for row in rows:
        cells = []
        for index in range(columns):
            text = row[index] if index < len(row) else ""
            cells.append(
                f'<a:tc><a:txBody><a:bodyPr/><a:p><a:r><a:rPr lang="en-IN" sz="1200">'
                '<a:solidFill><a:srgbClr val="000000"/></a:solidFill></a:rPr>'
                f'<a:t>{_escape(text)}</a:t></a:r></a:p></a:txBody>'
                '<a:tcPr/></a:tc>')
        body.append(f'<a:tr h="{height}">{"".join(cells)}</a:tr>')
    return (f'<p:graphicFrame><p:nvGraphicFramePr>'
            f'<p:cNvPr id="{shape_id}" name="Table {shape_id}"/>'
            '<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/>'
            '</p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></p:xfrm>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/'
            'drawingml/2006/table"><a:tbl><a:tblPr firstRow="1" bandRow="1"/>'
            f'<a:tblGrid>{grid}</a:tblGrid>{"".join(body)}</a:tbl></a:graphicData>'
            '</a:graphic></p:graphicFrame>')


def _slide_xml(slide: Slide, index: int) -> str:
    shapes = []
    shape_id = 2
    if slide.title:
        shapes.append(_text_box(shape_id, f"Title {index}", int(0.6 * EMU_PER_INCH),
                                int(0.4 * EMU_PER_INCH),
                                SLIDE_W - int(1.2 * EMU_PER_INCH),
                                int(1.2 * EMU_PER_INCH), [slide.title],
                                size=3200, bold=True))
        shape_id += 1
    if slide.bullets:
        shapes.append(_text_box(shape_id, f"Body {index}",
                                int(0.6 * EMU_PER_INCH),
                                int(1.8 * EMU_PER_INCH),
                                SLIDE_W - int(1.2 * EMU_PER_INCH),
                                int(2.4 * EMU_PER_INCH),
                                [f"• {bullet}" for bullet in slide.bullets]))
        shape_id += 1
    if slide.table:
        shapes.append(_table(shape_id, slide.table, int(0.6 * EMU_PER_INCH),
                             int(4.2 * EMU_PER_INCH),
                             SLIDE_W - int(1.2 * EMU_PER_INCH),
                             min(int(3.0 * EMU_PER_INCH),
                                 int(0.4 * EMU_PER_INCH) * len(slide.table))))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<p:sld {_NS}><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/>'
            '<p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" '
            'y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/>'
            '<a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'{"".join(shapes)}</p:spTree></p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


_SLIDE_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
               'relationships"><Relationship Id="rId1" Type="http://schemas.'
               'openxmlformats.org/officeDocument/2006/relationships/slideLayout" '
               'Target="../slideLayouts/slideLayout1.xml"/></Relationships>')

_LAYOUT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f'<p:sldLayout {_NS} type="blank" preserve="1"><p:cSld name="Blank">'
           '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/>'
           '<p:nvPr/></p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>'
           '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')

_LAYOUT_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                'relationships"><Relationship Id="rId1" Type="http://schemas.'
                'openxmlformats.org/officeDocument/2006/relationships/slideMaster" '
                'Target="../slideMasters/slideMaster1.xml"/></Relationships>')

_MASTER = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f'<p:sldMaster {_NS}><p:cSld><p:bg><p:bgRef idx="1001">'
           '<a:schemeClr val="bg1"/></p:bgRef></p:bg><p:spTree>'
           '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/>'
           '</p:nvGrpSpPr><p:grpSpPr/></p:spTree></p:cSld>'
           '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" '
           'accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" '
           'accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
           '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/>'
           '</p:sldLayoutIdLst></p:sldMaster>')

_MASTER_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
                'relationships"><Relationship Id="rId1" Type="http://schemas.'
                'openxmlformats.org/officeDocument/2006/relationships/slideLayout" '
                'Target="../slideLayouts/slideLayout1.xml"/></Relationships>')

_THEME = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
          'name="Vrusha"><a:themeElements><a:clrScheme name="Vrusha">'
          '<a:dk1><a:sysClr val="windowText" lastClr="000000"/></a:dk1>'
          '<a:lt1><a:sysClr val="window" lastClr="FFFFFF"/></a:lt1>'
          '<a:dk2><a:srgbClr val="1F3864"/></a:dk2>'
          '<a:lt2><a:srgbClr val="E7E6E6"/></a:lt2>'
          '<a:accent1><a:srgbClr val="2E74B5"/></a:accent1>'
          '<a:accent2><a:srgbClr val="ED7D31"/></a:accent2>'
          '<a:accent3><a:srgbClr val="A5A5A5"/></a:accent3>'
          '<a:accent4><a:srgbClr val="FFC000"/></a:accent4>'
          '<a:accent5><a:srgbClr val="5B9BD5"/></a:accent5>'
          '<a:accent6><a:srgbClr val="70AD47"/></a:accent6>'
          '<a:hlink><a:srgbClr val="0563C1"/></a:hlink>'
          '<a:folHlink><a:srgbClr val="954F72"/></a:folHlink></a:clrScheme>'
          '<a:fontScheme name="Vrusha"><a:majorFont><a:latin typeface="Calibri"/>'
          '</a:majorFont><a:minorFont><a:latin typeface="Calibri"/></a:minorFont>'
          '</a:fontScheme><a:fmtScheme name="Vrusha"><a:fillStyleLst>'
          '<a:solidFill><a:schemeClr val="accent1"/></a:solidFill>'
          '<a:solidFill><a:schemeClr val="accent2"/></a:solidFill>'
          '<a:solidFill><a:schemeClr val="accent3"/></a:solidFill></a:fillStyleLst>'
          '<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="accent1"/>'
          '</a:solidFill></a:ln><a:ln w="12700"><a:solidFill><a:schemeClr '
          'val="accent2"/></a:solidFill></a:ln><a:ln w="19050"><a:solidFill>'
          '<a:schemeClr val="accent3"/></a:solidFill></a:ln></a:lnStyleLst>'
          '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle>'
          '<a:effectStyle><a:effectLst/></a:effectStyle><a:effectStyle><a:effectLst/>'
          '</a:effectStyle></a:effectStyleLst><a:bgFillStyleLst>'
          '<a:solidFill><a:schemeClr val="lt1"/></a:solidFill>'
          '<a:solidFill><a:schemeClr val="lt2"/></a:solidFill>'
          '<a:solidFill><a:schemeClr val="lt3"/></a:solidFill></a:bgFillStyleLst>'
          '</a:fmtScheme></a:themeElements></a:theme>')


def _presentation_xml(count: int) -> str:
    # rId1 is the master, so the slides start at rId2. `index + 2` pointed slide 1
    # at rId3 (slide 2) and slide 2 at rId4, which does not exist -- the deck opened
    # and showed one slide twice, with the other blank. Found by converting it and
    # reading the pages, not by reading the code.
    slides = "".join(f'<p:sldId id="{255 + index}" r:id="rId{index + 1}"/>'
                     for index in range(1, count + 1))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<p:presentation {_NS}><p:sldMasterIdLst>'
            '<p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
            f'<p:sldIdLst>{slides}</p:sldIdLst>'
            f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/><p:notesSz cx="6858000" '
            'cy="9144000"/></p:presentation>')


def _presentation_rels(count: int) -> str:
    entries = ['<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
               'officeDocument/2006/relationships/slideMaster" '
               'Target="slideMasters/slideMaster1.xml"/>']
    for index in range(1, count + 1):
        entries.append(f'<Relationship Id="rId{index + 1}" Type="http://schemas.'
                       'openxmlformats.org/officeDocument/2006/relationships/slide" '
                       f'Target="slides/slide{index}.xml"/>')
    entries.append('<Relationship Id="rId99" Type="http://schemas.openxmlformats.org/'
                   'officeDocument/2006/relationships/theme" '
                   'Target="theme/theme1.xml"/>')
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
            f'relationships">{"".join(entries)}</Relationships>')


_CONTENT = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.'
    'relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.'
    'openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
    '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/'
    'vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
    '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/'
    'vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
    '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.'
    'openxmlformats-officedocument.theme+xml"/>'
    + "".join(f'<Override PartName="/ppt/slides/slide{index}.xml" '
              'ContentType="application/vnd.openxmlformats-officedocument.'
              f'presentationml.slide+xml"/>' for index in range(1, 65))
    + '</Types>')

_ROOT_RELS = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/'
    'relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
    'officeDocument/2006/relationships/officeDocument" '
    'Target="ppt/presentation.xml"/></Relationships>')


def write(deck: Deck, path: str) -> str:
    """Write a `.pptx`. The master, layout and theme come first: a slide that points
    at nothing is a deck PowerPoint refuses."""
    slides = list(deck.slides) or [Slide(title="Untitled")]
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", _CONTENT)
        archive.writestr("_rels/.rels", _ROOT_RELS)
        archive.writestr("ppt/presentation.xml", _presentation_xml(len(slides)))
        archive.writestr("ppt/_rels/presentation.xml.rels",
                         _presentation_rels(len(slides)))
        archive.writestr("ppt/theme/theme1.xml", _THEME)
        archive.writestr("ppt/slideMasters/slideMaster1.xml", _MASTER)
        archive.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", _MASTER_RELS)
        archive.writestr("ppt/slideLayouts/slideLayout1.xml", _LAYOUT)
        archive.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", _LAYOUT_RELS)
        for index, slide in enumerate(slides, start=1):
            archive.writestr(f"ppt/slides/slide{index}.xml", _slide_xml(slide, index))
            archive.writestr(f"ppt/slides/_rels/slide{index}.xml.rels", _SLIDE_RELS)
    return path


# ---------------------------------------------------------------------------
# Reading a .pptx back
# ---------------------------------------------------------------------------

_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
#: **The shape is in the *presentation* namespace; only its text runs are in
#: *drawingml*.** Iterating `a:sp` found nothing, so every title and bullet was missed and
#: only the tables came back -- a reader that silently returns a third of the file.
_P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
_SLIDE = re.compile(r"ppt/slides/slide(\d+)\.xml$")


def read(path: str) -> "Deck":
    """Read a `.pptx` into the same `Deck` this module writes.

    **The writer shipped in wave 80 without a reader**, so a `.pptx` in a folder was
    invisible to `docs/read.py` — which listed the suffix and then reported "not a
    format this project reads". Wave 112 closes that.

    What comes back: each slide's title, its bullet text and its table rows. **What
    does not: formatting, images, speaker notes and animations** -- the same parts the
    writer cannot produce.
    """
    import zipfile
    from xml.etree import ElementTree

    deck = Deck()
    with zipfile.ZipFile(path) as archive:
        names = [name for name in archive.namelist() if _SLIDE.match(name)]
        names.sort(key=lambda name: int(_SLIDE.match(name).group(1)))
        for name in names:
            root = ElementTree.fromstring(archive.read(name))
            bullets: List[str] = []
            table: List[List[str]] = []
            for shape in root.iter(f"{_P}sp"):
                for paragraph in shape.iter(f"{_A}p"):
                    text = "".join(run.text or "" for run in paragraph.iter(f"{_A}t"))
                    # the writer prefixes a bullet with `• ` for the slide; that is
                    # presentation, not content, so the reader takes it off
                    text = text.strip().lstrip("•").strip()
                    if text:
                        bullets.append(text)
            for block in root.iter(f"{_A}tbl"):
                for row in block.iter(f"{_A}tr"):
                    cells = []
                    for cell in row.iter(f"{_A}tc"):
                        cells.append("".join(
                            run.text or "" for run in cell.iter(f"{_A}t")).strip())
                    if cells:
                        table.append(cells)
            title = bullets[0] if bullets else ""
            deck.add(title, bullets[1:] if len(bullets) > 1 else [], table)
    return deck
