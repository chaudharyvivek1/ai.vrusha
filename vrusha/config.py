"""Every tunable in one place, with the defaults that the tests run against.

The config is a plain dict so it round-trips through JSON without a schema
migration. `load_config` merges, in order: the defaults below, then
`config/vrusha.json` if it exists, then the file you name, then environment
variables of the form ``VRUSHA_<SECTION>_<KEY>``.

Nothing in this file reads the network or touches the store.
"""
from __future__ import annotations

import copy
import json
import os
from typing import Any, Dict

DEFAULTS: Dict[str, Any] = {
    "paths": {
        # Everything the pipeline writes lives under here. Override with
        # `--root` on any command, or by setting VRUSHA_PATHS_ROOT.
        "root": "data",
        "raw": "raw",
        "manifests": "manifests",
        "db": "vrusha.db",
        "vectors": "vectors",
        "tokens": "tokens",
        "models": "models",
        "logs": "logs",
        #: The ANN index. A rebuildable cache, never a source of truth.
        "index": "index",
    },
    "http": {
        "timeout": 20.0,
        "max_bytes": 3_000_000,
        #: Ceiling on the compressed body, and a separate ceiling on what it is
        #: allowed to expand to. Both are enforced while reading/decompressing.
        "max_compressed_bytes": 3_000_000,
        "max_decompressed_bytes": 20_000_000,
        "user_agent": "vrusha/0.1 (+https://github.com/chaudharyvivek1/ai.vrusha)",
        "rate_per_host": 1.0,          # seconds between requests to one host
        "respect_robots": True,
        "max_redirects": 5,
        #: Loopback and private destinations are refused. Only tests set this;
        #: nothing in the CLI does, and no rule can turn it on.
        "allow_private": False,
    },
    "extract": {
        #: `none` keeps the core dependency-free; `tesseract` needs a system binary
        "ocr": {"backend": "none"},
    },
    "harvest": {
        #: `none` keeps the core dependency-free. `playwright` needs a 300 MB
        #: browser; see docs/work/part-36-render.md for why it is not the default.
        "render": {"backend": "none"},
        "max_pages": 40,               # per crawl run
        "max_depth": 2,
        "same_domain": True,
        "min_words": 120,              # below this a page is boilerplate
        "search_results": 10,
        #: simple | trafilatura | auto. The default is `simple` on purpose: a
        #: corpus must not change character because an optional package happens
        #: to be installed on one machine. Set `trafilatura` to opt in, or `auto`
        #: to use it when present. It removes boilerplate the tag stripper cannot
        #: identify -- cookie banners, sidebars, "related articles" -- on pages
        #: with enough structure for it to tell boilerplate from content. On a
        #: thin page it keeps everything, which is the safe direction.
        "extractor": "simple",
        "backend": "auto",             # auto | fixtures | ddg | searxng | tavily | brave
    },
    "store": {
        #: model2vec by default: 8 MB, numpy-only, and real semantics. Falls
        #: back to `hash` (and says so) when the package is absent, which keeps
        #: a machine with no network working.
        "embed_backend": "model2vec",  # model2vec | hash | ollama | sentence-transformers
        "embed_model": "qwen3-embedding:0.6b",
        #: model2vec's static model. ~8 MB, numpy-only inference, no torch: the
        #: right default for a laptop, and a real step up from `hash`.
        "embed_model_static": "minishlab/potion-base-8M",
        "embed_dim": 256,
        "max_chunk_lines": 60,
        "overlap_lines": 3,
        "min_chunk_chars": 80,
        "max_chunk_chars": 4000,
    },
    "address": {
        # Weights for the five segments, coarse to fine. A difference in the
        # first segment costs 16x a difference in the last, which is what
        # "far apart means different" means in practice.
        "weights": [8.0, 4.0, 2.0, 1.0, 0.5],
        "segments": 5,
    },
    "passes": {
        # Run in this order. Remove an id to skip it; the pipeline tolerates
        # a missing pass but not an unknown one.
        "order": [
            "filter.policy",
            "filter.quality",
            "filter.stale",
            "merge.exact",
            "merge.near_duplicate",
            "analyse.cluster",
            "analyse.centroid",
            "sort.stability",
            "assign.address",
            "reflow.address",
            "analyse.graph",
            "link.parent",
        ],
        "near_duplicate_threshold": 0.97,
        "stale_days": 180,
        "cluster_max": 24,
        "cluster_iters": 12,
        "graph_neighbours": 5,
        "seed": 1234,
    },
    "query": {
        "top_k": 8,
        "candidates": 60,
        # The address signal is a tiebreaker. At 0.35 it could outvote both
        # primary signals together, which let a region hint replace a correct
        # lexical hit.
        "fusion": {"bm25": 1.0, "vector": 1.0, "address": 0.15},
        "min_score": 0.0,
        # below this cosine a vector hit is noise, not a near miss
        "min_vector_similarity": 0.05,
        "refuse_below": 0.02,
        #: score answer sentences by cosine against the question instead of by shared
        #: words. Wave 124 measured the cost of the word path: **selection lost 63% of
        #: the answers retrieval delivered**, because the question and the answer rarely
        #: share a term. Wave 125 measured what this buys and what it costs.
        "semantic_selection": False,
        #: how many consecutive sentences form one candidate answer unit. **1 is the
        #: default**; waves 124-125 showed that two different scorers fail identically at
        #: 0.250, so wave 126 tested the unit instead of the scorer.
        "answer_window": 1,
        #: added to a sentence's score when it names a setting, a flag or a literal.
        #: **On by default since wave 131, and this is the first default in this series that
        #: was earned by evidence.** On a 400-item set built from the corpus:
        #:
        #:     0.0  accuracy 0.117
        #:     0.5  accuracy 0.195    b=3  c=34  p<0.0001
        #:
        #: 34 questions fixed, 3 broken, on paired data. Wave 130 could not confirm it on 15
        #: items; wave 53 said the set was too small to see anything; **this is what the
        #: bigger set bought.**
        "identifier_bonus": 0.5,
        #: added when a sentence names a **quantity or a proper noun** -- what natural prose
        #: names. Wave 132 measured the identifier bonus at 0.1% of Wikipedia sentences, so
        #: it is inert there; wave 133 measured this one.
        "prose_bonus": 0.0,
        #: added when a sentence contains a four-digit year. Wave 60 measured it at **49.9%** of
        #: Wikipedia sentences and predicted it would work; **wave 61 could not confirm it on 400
        #: items (p = 0.16); wave 62 confirmed it on 1,259** (p < 0.0001). **On by default.**
        #:
        #:     prose (wiki, 49.9% density)   0.110 -> 0.149   b=40  c=89  p<0.0001
        #:     docs  (1.1% density)          0.193 -> 0.193   b=0   c=0   inert
        #:
        #: **Both directions confirm wave 59's density rule.** Where the signal fires on half the
        #: sentences it ranks; where it fires on 1% it changes nothing.
        "year_bonus": 1.0,
        #: added when a sentence contains a capitalised name. Wave 60 measured it at **34.5%** of
        #: documentation sentences -- the last untested entry in its density table. **Wave 63 is
        #: the test**, and wave 62's lesson applies: a null here is only evidence if the set is
        #: big enough to see the effect.
        "proper_bonus": 0.0,
        #: added to a sentence with a number, **only when the question asks for one**. This is
        #: the first signal that satisfies all three conditions of the rule by construction:
        #: it fires on a minority (numbers are ~half of prose), it is what the question asks for
        #: (checked, not hoped), and it cannot compete with the identifier bonus (it is switched
        #: off for questions that do not ask for a quantity).
        "quantity_bonus": 0.0,
        #: `none` or `cross-encoder`. **Off by default, and it must stay off.**
        #:
        #: Wave 142 measured it on the verified fact set:
        #:
        #:     none            accuracy 0.733    90 ms/answer
        #:     cross-encoder   accuracy 0.333  4563 ms/answer   b=6  c=0  p=0.041
        #:
        #: **A significant regression at 50x the latency.** The model is
        #: `ms-marco-MiniLM-L-6-v2`, trained on web search passages; on technical documentation
        #: about this project it has no signal, while the identifier bonus knows that a question
        #: about a setting wants `http.rate_per_host`.
        "answer_scorer": "none",
    },
    "graph": {
        #: Off by default: a graph boost that has not been measured against its
        #: absence is a preference, not an improvement.
        "boost": False,
        "weight": 0.15,
        "max_hits": 5,
    },
    "rerank": {
        #: **Measured, and it does not earn the default.**
        #:
        #: Wave 153 measured both rerankers against `none` on the 40 questions:
        #:
        #:     none      recall@5 0.700    11.5 ms
        #:     lexical   recall@5 0.725    24.5 ms   b=1  c=2  p=1.00
        #:
        #: **Two questions fixed, one broken, at 2.1x the latency, and p = 1.00.**
        #: The cross-encoder was not measured here: it did not finish 40 questions inside a
        #: 290-second budget, and wave 142 already showed it losing badly for answer
        #: selection (0.733 -> 0.333).
        #:
        #: **The condition that held this back is now satisfied:** a reranker has been measured
        #: against the absence of one, and the absence won. `none` stays.
        "backend": "none",
    },
    "evaluate": {
        #: Currency per 1,000 tokens. Zero by default because the default answerer
        #: is local and extractive: reporting a price for a model nobody called
        #: would be the worst kind of number.
        "price_per_1k_in": 0.0,
        "price_per_1k_out": 0.0,
    },
    "research": {
        #: How many pages to fetch and how many chunks to answer from. The gates
        #: themselves are not configurable here: a short page is still refused.
        "limit": 5,
        "top_k": 8,
    },
    "ann": {
        # auto    use the index when one exists, is fresh, and is big enough
        # force   use it even on a small corpus (for measuring it)
        # off     always scan exactly, which is the reference the index is
        #         judged against and the fallback when anything looks wrong
        "mode": "auto",
        #: Below this many vectors a full scan is faster than the routing
        #: overhead, and simpler to be sure about.
        "min_vectors": 20_000,
        "target_cell_size": 512,
        "train_sample": 100_000,
        "iters": 10,
        "seed": 13,
        #: 0 opens max(8, 10% of the cells, at most 128): the scored-row count
        #: stays roughly constant as the corpus grows, which is the point of
        #: an index. Raise it for recall, lower it for latency; the measured
        #: curve is in docs/ANN.md.
        "nprobe": 0,
        "rescore": 128,
        "ram_limit_mb": 512,
        # int8 4x smaller with a conversion per scored row; float32 needs no
        # conversion and is faster when it fits; auto picks by ram_limit_mb.
        "dtype": "auto",
    },
    "backends": {
        # auto    pick per query from what is available and measured (router)
        # exact   force the full scan, for measuring
        # off     do not use the router at all: query uses the native index
        "mode": "auto",
        #: Set a URL to bring RagForge into the rotation. Empty means the
        #: second engine is not configured, and nothing tries to reach it.
        "ragforge": {
            "url": "",
            "timeout": 2.0,
            "token_env": "RAGFORGE_TOKEN",
        },
        "cooldown_s": 30.0,      # how long a failed backend stays demoted
        "hysteresis": 0.20,      # a switch needs a 20% margin, not a tie
        "min_free_mb": 256.0,    # below this, prefer the out-of-process engine
        "shadow_every": 0,       # >0 probes the runner-up every N queries
    },
    "tokens": {
        "vocab_size": 8192,
        "min_frequency": 2,
        "backend": "auto",             # auto | hf | pure
        "shard_tokens": 2_000_000,
        "val_fraction": 0.02,
        "dtype": "uint16",
    },
    "train": {
        "preset": "tiny",
        "batch_size": 8,
        "seq_len": 256,
        "steps": 200,
        "lr": 3e-4,
        "warmup": 20,
        "weight_decay": 0.1,
        "grad_clip": 1.0,
        "eval_every": 50,
        "seed": 1234,
    },
    "rules": {
        # Level 1 is the strictest. Nothing may loosen a level-1 rule.
        "strict_level": 1,
        "warn_level": 6,
    },
}


def _env_overrides(cfg: Dict[str, Any], prefix: str = "VRUSHA_") -> None:
    """Apply VRUSHA_<SECTION>_<KEY>=value. Values are JSON if they parse."""
    for name, raw in os.environ.items():
        if not name.startswith(prefix):
            continue
        parts = name[len(prefix):].lower().split("_", 1)
        if len(parts) != 2:
            continue
        section, key = parts
        if section not in cfg or not isinstance(cfg[section], dict):
            continue
        if key not in cfg[section]:
            continue
        try:
            cfg[section][key] = json.loads(raw)
        except json.JSONDecodeError:
            cfg[section][key] = raw


def _deep_merge(base: Dict[str, Any], override: Dict[str, Any]) -> Dict[str, Any]:
    for key, value in (override or {}).items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value
    return base


class ConfigError(ValueError):
    """A config file that cannot be read or parsed, named clearly."""


def _read_config_file(path: str) -> Dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as fh:
            loaded = json.load(fh)
    except FileNotFoundError as exc:
        raise ConfigError(f"config file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ConfigError(
            f"{path} is not valid JSON (line {exc.lineno}, column {exc.colno}: "
            f"{exc.msg})") from exc
    except OSError as exc:
        raise ConfigError(f"cannot read {path}: {exc}") from exc
    if not isinstance(loaded, dict):
        raise ConfigError(f"{path} must contain a JSON object, not {type(loaded).__name__}")
    return loaded


def load_config(path: str | os.PathLike | None = None) -> Dict[str, Any]:
    """Defaults, then ./config/vrusha.json, then `path`, then the environment."""
    cfg = copy.deepcopy(DEFAULTS)
    local = os.path.join("config", "vrusha.json")
    if os.path.exists(local):
        _deep_merge(cfg, _read_config_file(local))
    if path:
        _deep_merge(cfg, _read_config_file(str(path)))
    _env_overrides(cfg)
    return cfg


def resolve(cfg: Dict[str, Any], key: str) -> str:
    """Absolute path for a `paths` entry. `root` resolves to itself."""
    paths = cfg["paths"]
    root = paths["root"]
    if key == "root":
        return os.path.abspath(root)
    value = paths.get(key, key)
    full = value if os.path.isabs(value) else os.path.join(root, value)
    return os.path.abspath(full)


def ensure_dirs(cfg: Dict[str, Any]) -> None:
    """Create every directory the pipeline writes to. Safe to call twice."""
    for key in ("root", "raw", "manifests", "vectors", "tokens", "models", "logs", "index"):
        os.makedirs(resolve(cfg, key), exist_ok=True)


def save_config(cfg: Dict[str, Any], path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(cfg, fh, indent=2, sort_keys=True)
        fh.write("\n")
