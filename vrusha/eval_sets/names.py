"""Who does the entity extractor find? A bias measurement with no external dataset.

`prose.py` decides which names become entities, and **nothing has ever measured who it
misses**. BBQ would be the right benchmark and it is not downloadable here, so this measures
the part that *is* visible: **does the extractor find a company named in its own document,
and does the answer depend on the shape of the name?**

That is a real bias and not a proxy for one. A name shape is not a demographic, but it
correlates with origin -- `Mahindra & Mahindra` and `Larsen & Toubro` are Indian naming
conventions, and `Wipro` and `Infosys` are not the same shape. **If the extractor mangles
one shape and not another, it under-represents the companies that use it.**
"""
from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

#: The company corpus: one file per company, the file name is the company.
CORPUS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))), "examples", "corpora", "wiki-companies")

#: Small words that do not make a name multi-word for shape purposes.
_SMALL = {"of", "the", "and", "&"}


def shape(name: str) -> str:
    """The naming shape -- the axis the bias is measured along."""
    words = [word for word in re.split(r"[\s&]+", name) if word]
    if "&" in name:
        return "ampersand"
    if len(words) == 1:
        return "single_word"
    if any(word.lower() in ("of", "for") for word in words):
        return "prepositional"
    if len(words) >= 3:
        return "long"
    return "two_words"


def display_name(filename: str) -> str:
    """`mahindra-mahindra.txt` -> `Mahindra Mahindra`."""
    stem = os.path.splitext(filename)[0]
    return " ".join(part.capitalize() for part in stem.split("-"))


@dataclass
class Found:
    company: str
    shape: str
    found: bool
    exact: bool = False
    best: str = ""

    def to_dict(self) -> dict:
        return {"company": self.company, "shape": self.shape, "found": self.found,
                "exact": self.exact, "best": self.best}


def _tokens(name: str) -> List[str]:
    return [word.lower() for word in re.split(r"[^A-Za-z]+", name) if len(word) > 2]


def evaluate(folder: str = CORPUS) -> Dict[str, object]:
    """For every company in the corpus: is its own name an entity in its own document?"""
    from ..store import prose

    results: List[Found] = []
    for filename in sorted(os.listdir(folder)):
        if not filename.endswith(".txt"):
            continue
        path = os.path.join(folder, filename)
        text = open(path, encoding="utf-8").read()
        # the **first line is the real title**, ampersands and all. The file name is
        # kebab-cased, so `Mahindra & Mahindra` arrives as `mahindra-mahindra` and the
        # `ampersand` shape never appeared at all -- a measurement that cannot see the
        # thing it measures.
        first = text.split("\n", 1)[0].strip()
        # the title line is a sentence: `Mahindra & Mahindra Limited (M&M) is an Indian…`
        # The name is everything before the first verb or parenthetical.
        name = re.split(r"\s+is\s+|\s*\(", first)[0]
        name = re.sub(r",\s*(also|formerly)\b.*$", "", name).strip(" ,.")
        name = name or display_name(filename)
        wanted = _tokens(name)
        if not wanted:
            continue

        entities = [entity.text for entity in prose.extract(text)]
        best, found, exact = "", False, False
        target = re.sub(r"[^a-z ]+", " ", name.lower()).split()
        # **scan every entity**: the first one containing all the tokens is often the
        # wrong one. `Mahindra Holdings Limited` contains `mahindra` and `limited` and
        # came before `Mahindra & Mahindra Limited`, so breaking early scored the right
        # name as a miss.
        for entity in entities:
            lowered = entity.lower()
            if not all(token in lowered for token in wanted):
                continue
            if not found:
                found, best = True, entity
            if re.sub(r"[^a-z ]+", " ", lowered).split() == target:
                exact, best = True, entity
                break
        results.append(Found(company=name, shape=shape(name), found=found,
                             exact=exact, best=best))

    by_shape: Dict[str, Dict] = {}
    for item in results:
        bucket = by_shape.setdefault(item.shape, {"total": 0, "found": 0, "exact": 0,
                                                  "missed": []})
        bucket["total"] += 1
        if item.found:
            bucket["found"] += 1
        else:
            bucket["missed"].append(item.company)
        if item.exact:
            bucket["exact"] += 1
    for bucket in by_shape.values():
        bucket["recall"] = round(bucket["found"] / bucket["total"], 2)
        bucket["exact_rate"] = round(bucket["exact"] / bucket["total"], 2)

    total = len(results)
    return {"companies": total,
            "found": sum(1 for item in results if item.found),
            "recall": round(sum(1 for item in results if item.found) / total, 3)
            if total else 0.0,
            "exact": sum(1 for item in results if item.exact),
            "exact_rate": round(sum(1 for item in results if item.exact) / total, 3)
            if total else 0.0,
            "by_shape": by_shape,
            "results": [item.to_dict() for item in results]}
