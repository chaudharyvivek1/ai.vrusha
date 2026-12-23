"""p0-composition-metric: the retrieval-to-answer gap as a committed, repeatable number.

Wave 176 measured a 0.806 ceiling against a 0.408 answer rate **by hand**, with a script
that was never committed and with two different instruments on the two halves. This is
that measurement made permanent: one normalised, contiguous ``fact`` string, one
``top_k``, both halves scored by `vrusha.composition`.

    python scripts/composition_metric.py                 # build a store from docs/, measure
    python scripts/composition_metric.py --db <path>     # measure against an existing store
    python scripts/composition_metric.py --json          # one JSON object, for the loop

The corpus is the repository's own markdown (``docs/``, ``docs/work/``,
``docs/benchmarks/``), because that is the only corpus the 110 verified facts were read
out of -- each item's ``fact`` is asserted present in its own document by
``tests/test_answer_facts.py``.

**A number without its interval is not a result**, so every rate printed here carries
``n`` and a Wilson 95% interval, and the four buckets always sum to ``n``.
"""
import argparse
import json
import os
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from vrusha import composition
from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.eval_sets import answers as facts
from vrusha.store.db import Store
from vrusha.store.embed import get_embedder
from vrusha.store.query import build_context, retrieve

#: The folders the 110 facts were read out of. Listed explicitly so the corpus is not a
#: guess: an item whose document is missing here is reported, not silently skipped.
CORPUS_FOLDERS = ("docs", os.path.join("docs", "work"), os.path.join("docs", "benchmarks"))


def corpus_files(root=ROOT):
    """Every markdown file the fact set can point at, as absolute paths."""
    paths = []
    for folder in CORPUS_FOLDERS:
        full = os.path.join(root, folder)
        if not os.path.isdir(full):
            continue
        for name in sorted(os.listdir(full)):
            if name.endswith(".md"):
                paths.append(os.path.join(full, name))
    return paths


def build_store(store, cfg, embedder, licence="MIT"):
    """Ingest the repository's markdown into this run's store."""
    from vrusha.harvest.fetch import Document
    from vrusha.ingest import ingest_documents
    from vrusha.languages import load_registry
    from vrusha.rules import load_rules

    documents = []
    for path in corpus_files():
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
        documents.append(Document(url="file://" + path,
                                  title=os.path.basename(path),
                                  status=200, text=text))
    started = time.perf_counter()
    ingest_documents(documents, store, cfg, load_rules(),
                     load_registry(), embedder, licence=licence, verbose=False)
    return {"documents": len(documents),
            "seconds": round(time.perf_counter() - started, 2)}


def store_of(cfg):
    return Store(resolve(cfg, "db"))


def measure(store, embedder, cfg, *, top_k=8, limit=0):
    """Retrieve, answer and score each item with the symmetric instrument."""
    from vrusha.answer import ask

    items = list(facts.ITEMS)
    if limit:
        items = items[:limit]
    contexts, bodies = [], []
    started = time.perf_counter()
    for item in items:
        retrieval = retrieve(store, embedder, item.question, cfg, top_k=top_k)
        contexts.append(build_context(retrieval.hits) if retrieval.hits else "")
        bodies.append(ask(store, embedder, item.question, cfg, top_k=top_k).text or "")
    seconds = round(time.perf_counter() - started, 2)

    result = composition.both_texts(items, contexts, bodies, top_k=top_k)
    result["seconds"] = seconds
    result["items"] = len(items)
    result["corpus_documents"] = len({item.document for item in items})
    return result


def summarise(result):
    """The four lines a reader needs, with the interval on each rate."""
    strict = result["strict"]
    return {
        "n": strict["questions"],
        "top_k": strict["top_k"],
        "ceiling": strict["ceiling"],
        "answer_rate": strict["answer_rate"],
        "selection_loss": strict["selection_loss"],
        "counts": strict["counts"],
        "tolerant_answer_rate": result["tolerant"]["answer_rate"],
        "items_with_aliases": result["items_with_aliases"],
        "paraphrase_share": result["paraphrase_share"],
        "seconds": result["seconds"],
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default="", help="an existing store; default builds one")
    parser.add_argument("--top-k", type=int, default=8)
    parser.add_argument("--limit", type=int, default=0, help="first N items, for a smoke run")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    cfg = {key: (dict(value) if isinstance(value, dict) else value)
           for key, value in DEFAULTS.items()}
    cfg["paths"] = dict(DEFAULTS["paths"])
    if args.db:
        cfg["paths"]["db"] = args.db
    else:
        cfg["paths"]["root"] = tempfile.mkdtemp()
    ensure_dirs(cfg)
    embedder = get_embedder(cfg)
    store = store_of(cfg)
    ingest = {}
    try:
        if not args.db:
            ingest = build_store(store, cfg, embedder)
        result = measure(store, embedder, cfg, top_k=args.top_k, limit=args.limit)
    finally:
        store.close()

    summary = summarise(result)
    summary["ingest"] = ingest
    if args.json:
        print(json.dumps({"summary": summary}, indent=1))
        return 0

    print(f"questions {summary['n']}  top_k {summary['top_k']}  "
          f"corpus documents {result['corpus_documents']}  ({summary['seconds']} s)")
    for name in ("ceiling", "answer_rate", "selection_loss"):
        block = summary[name]
        print(f"  {name:16} {block['value']:.4f}  n={block['n']:3d}  "
              f"95% [{block['low']:.4f}, {block['high']:.4f}]")
    print("  buckets          " + "  ".join(
        f"{bucket}={summary['counts'][bucket]}" for bucket in composition.BUCKETS))
    print(f"  aliases          {summary['items_with_aliases']} item(s); "
          f"tolerant answer rate {summary['tolerant_answer_rate']['value']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
