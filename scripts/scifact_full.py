"""p0-scifact-full: nDCG@10 on the full judged set, with n, sd and a 95% interval."""
import json
import math
import os
import statistics
import tempfile
import time

from vrusha.config import DEFAULTS, ensure_dirs, resolve
from vrusha.eval_sets import beir
from vrusha.store.db import Store
from vrusha.store.embed import get_embedder
from vrusha.harvest.fetch import Document
from vrusha.ingest import ingest_documents
from vrusha.languages import load_registry
from vrusha.rules import load_rules
from vrusha.store.query import retrieve

FOLDER = os.environ.get("VRUSHA_BEIR", "/tmp/scifact")
K = 10

cfg = {key: (dict(value) if isinstance(value, dict) else value)
       for key, value in DEFAULTS.items()}
cfg["paths"] = dict(DEFAULTS["paths"])
cfg["paths"]["root"] = tempfile.mkdtemp()
ensure_dirs(cfg)
store = Store(resolve(cfg, "db"))

dataset = beir.load(FOLDER, name="scifact")
print(json.dumps({"documents": dataset.documents,
                  "queries": len(dataset.queries),
                  "qrel_rows": dataset.judgements,
                  "judged_queries": len(dataset.qrels)}), flush=True)

started = time.perf_counter()
documents = []
for row in dataset.corpus:
    text = ((row.get("title") or "") + "\n\n" + (row.get("text") or "")).strip()
    documents.append(Document(url=f"beir://{row['_id']}",
                              title=row.get("title") or row["_id"],
                              status=200, text=text))
ingest_documents(documents, store, cfg, load_rules(), load_registry(),
                 get_embedder(cfg), licence="BEIR", verbose=False)
print(json.dumps({"ingest_seconds": round(time.perf_counter() - started, 2)}), flush=True)

chunk_doc = {int(row["chunk_id"]): str(row["url"]).removeprefix("beir://")
             for row in store.conn.execute(
                 "SELECT c.chunk_id, d.url FROM chunks c "
                 "JOIN documents d ON d.doc_id = c.doc_id WHERE c.active = 1")}
print(json.dumps({"chunks": len(chunk_doc)}), flush=True)

judged = [q for q in dataset.queries if q["_id"] in dataset.qrels]
assert len(judged) == 300, f"judged queries {len(judged)} != 300"

per_query = []
shallow = 0
t0 = time.perf_counter()
for query in judged:
    found = retrieve(store, get_embedder(cfg), query["text"], cfg, top_k=K)
    ranked, seen = [], set()
    for hit in found.hits:
        document = chunk_doc.get(hit.chunk_id)
        if document and document not in seen:
            seen.add(document)
            ranked.append(document)
    if len(ranked) < K:
        shallow += 1
    per_query.append(beir.score(ranked, dataset.qrels[query["_id"]], K)["ndcg"])
elapsed = time.perf_counter() - t0

n = len(per_query)
mean = statistics.fmean(per_query)
sd = statistics.stdev(per_query)          # sample sd, n-1
half = 1.959964 * sd / math.sqrt(n)
result = {"dataset": "scifact (mteb/scifact, full judged set)",
          "documents": dataset.documents, "chunks": len(chunk_doc),
          "n": n, "k": K,
          "ndcg10": round(mean, 6),
          "sd": round(sd, 6),
          "ci95_low": round(mean - half, 6),
          "ci95_high": round(mean + half, 6),
          "half_width": round(half, 6),
          "queries_with_fewer_than_k_ranked": shallow,
          "retrieval_seconds": round(elapsed, 1),
          "per_query_seconds": round(elapsed / n, 4),
          "bm25_target_2field": 0.665,
          "gap_to_target": round(0.665 - mean, 6)}
json.dump(per_query, open("/scratch/work/scifact_per_query.json","w"))
first100 = per_query[:100]
import statistics as st
sub = {"n": 100, "ndcg10": round(st.fmean(first100), 6),
       "sd": round(st.stdev(first100), 6),
       "ci95_low": round(st.fmean(first100) - 1.959964*st.stdev(first100)/10, 6),
       "ci95_high": round(st.fmean(first100) + 1.959964*st.stdev(first100)/10, 6)}
result["first_100_judged"] = sub
print(json.dumps(result, indent=2), flush=True)
store.close()
