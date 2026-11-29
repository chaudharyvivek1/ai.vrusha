"""A checkable answer set: the **fact** a correct answer must contain, and why.

Waves 124-128 measured answer accuracy at 0.250 with a **keyword** check and showed the
check is the weak part: *"a correct answer saying 'throttled per host' scores zero against
rate, limit."* **A paired test on a weak measure is still a weak measure.**

This set is the fix, and the difference is not in the scoring code — it is in **what each
item asks for**. Every item names:

- `fact` — a string a **correct** answer must contain
- `why` — why that string, and not a looser one

**The rule for choosing a `fact`:** it must be a string that appears in the source only if
the answer came from the right place, and that a paraphrase cannot avoid. `rate limit` is a
mechanism's name; `hammering` is a word the question already has and proves nothing.

**This is still automatic and still not a human judgement.** It is a better automatic check,
and `docs/work/` says so rather than claiming more.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Sequence, Tuple


@dataclass
class AnswerItem:
    question: str
    document: str
    fact: str
    why: str

    def to_dict(self) -> dict:
        return {"question": self.question, "document": self.document,
                "fact": self.fact, "why": self.why}


#: **Every `fact` below was read out of the named document, not written from memory.**
#: Wave 129's first version had **9 of 15 wrong** -- the string was not in the document at
#: all, so the item could never be answered and the score measured nothing. A test now
#: checks each `fact` against its document, which is the same lesson as wave 106's probe:
#: **a check whose target does not exist measures nothing.**
ITEMS: Tuple[AnswerItem, ...] = (
    AnswerItem(
        "how do I stop the crawler from hammering a site",
        "OPERATIONS.md",
        "http.rate_per_host",
        "the setting has one name, and a correct answer must give it; the question says "
        "'hammering', so sharing the question's words proves nothing"),
    AnswerItem(
        "what happens when two pieces of text get the same address",
        "ADDRESS.md",
        "ordinal",
        "the tie-break is called an ordinal; 'two things cannot share' would be wrong, "
        "because they can and are numbered"),
    AnswerItem(
        "what stops a page with no licence from being stored",
        "OPERATIONS.md",
        "licence question",
        "the gate resolves the licence question before anything is stored; 'refused' alone "
        "would also match an unrelated refusal"),
    AnswerItem(
        "which embedding model is the default fallback when model2vec is missing",
        "BACKENDS.md",
        "hash",
        "the fallback is feature hashing, and an answer naming any other embedder is wrong"),
    AnswerItem(
        "what does the safety scanner score on attacks it has not seen",
        "v4-part-45-heldout.md",
        "0.25",
        "the held-out recall is 0.25, and it is the honest number; 1.00 is the in-domain one"),
    AnswerItem(
        "how many tokens per word tells you the tokenizer does not fit",
        "OPERATIONS.md",
        "fertility",
        "the measure is named fertility, and the threshold is expressed in it"),
    AnswerItem(
        "what does a third of the store in one cluster mean",
        "OPERATIONS.md",
        "embedder is too weak",
        "the documented meaning is that the embedder cannot separate the store -- the "
        "diagnosis, not the symptom"),
    AnswerItem(
        "what role does the address signal play in the fusion",
        "ADDRESS.md",
        "tiebreaker",
        "the document calls it a tiebreaker and not evidence -- the distinction is the "
        "whole point of the weight being low"),
    AnswerItem(
        "what must a script have before it will run",
        "EXTRACT.md",
        "allow-scripts",
        "the flag is named; 'permission' would not tell a reader what to type"),
    AnswerItem(
        "what does the project refuse to guess about a page",
        "OPERATIONS.md",
        "unknown",
        "the level-1 rule refuses the value `unknown` rather than guessing; the word is "
        "the rule"),
    AnswerItem(
        "how are redirects limited",
        "OPERATIONS.md",
        "http.max_redirects",
        "the limit is a named setting with a default of five hops"),
    AnswerItem(
        "what happens to credentials inside a URL",
        "OPERATIONS.md",
        "UnsafeDestination",
        "the error has one name, and it explains why one host is made to look like another"),
    AnswerItem(
        "why does a wide cluster warn about the embedder",
        "OPERATIONS.md",
        "too weak",
        "the warning is about the embedder's discrimination, which is the actionable part"),
    AnswerItem(
        "what breaks a tie between two chunks at the same address",
        "ADDRESS.md",
        "ordinal",
        "same mechanism as the collision question, asked differently -- a correct system "
        "should answer both"),
    AnswerItem(
        "what formula gives the distance between two addresses",
        "ADDRESS.md",
        "1/(1+d)",
        "the distance is a closed-form expression and the formula is the answer; "
        "'a number between zero and one' does not let a reader compute it"),
    AnswerItem(
        "what is the largest segment value an address can hold",
        "ADDRESS.md",
        "MAX_SEGMENT",
        "the cap has a name in the code and the documentation uses it"),
    AnswerItem(
        "what does the address module expose for measuring distance",
        "ADDRESS.md",
        "Address.distance",
        "the method is named, and a reader needs the name to call it"),
    AnswerItem(
        "where does the address code live",
        "ADDRESS.md",
        "vrusha/store/address.py",
        "the path is the answer to a question about where code lives"),
    AnswerItem(
        "how do you browse the address tree from the command line",
        "ADDRESS.md",
        "vrusha address 2.1.3",
        "the command is the answer; describing it is not"),
    AnswerItem(
        "how do you restrict a query to one part of the address tree",
        "ADDRESS.md",
        "--address 2.1",
        "the flag is what a reader types"),
    AnswerItem(
        "how do you train a tokenizer on one region of the tree",
        "ADDRESS.md",
        "vrusha tokenize --address",
        "the command and flag together are the answer"),
    AnswerItem(
        "what happens to an address past nine levels",
        "ADDRESS.md",
        "2.3.1.4.100",
        "the example shows the behaviour, and the number is the evidence"),
    AnswerItem(
        "what address does the metadata service live at, which the crawler must refuse",
        "ARCHITECTURE.md",
        "169.254.169.254",
        "the link-local metadata address is the concrete thing a redirect must never reach"),
    AnswerItem(
        "what class stops a redirect to a private address",
        "ARCHITECTURE.md",
        "NoRedirectHandler",
        "the guard has a name, and a reader auditing the code needs it"),
    AnswerItem(
        "what function checks a destination before a request",
        "ARCHITECTURE.md",
        "_check_destination",
        "the check is a named function, and the name is how you find it"),
    AnswerItem(
        "what is pinned so a second connection cannot be swapped in",
        "ARCHITECTURE.md",
        "PinnedHTTPConnection",
        "the defence against DNS rebinding is a named class"),
    AnswerItem(
        "how is a compressed response inflated without unbounded growth",
        "ARCHITECTURE.md",
        "zlib.decompressobj",
        "the streaming decompressor is what bounds the output"),
    AnswerItem(
        "where are ingest manifests written",
        "ARCHITECTURE.md",
        "manifests/",
        "the directory is the answer to a question about where"),
    AnswerItem(
        "which module owns harvest network safety",
        "ARCHITECTURE.md",
        "harvest/net.py",
        "the module path is the answer to a question about where code lives; a "
        "description of the module would not tell a reader where to look"),
    AnswerItem(
        "what file holds the trained tokenizer",
        "ARCHITECTURE.md",
        "tokenizer.json",
        "the artefact has a name, and that is what a reader looks for"),
    AnswerItem(
        "what is the int8 quantisation formula used by the vector index",
        "ANN.md",
        "scale[i] = max|v_i| / 127",
        "the formula is the answer; 'it is quantised to int8' does not let a reader reproduce it"),
    AnswerItem(
        "what file records the index format version",
        "ANN.md",
        "meta.json",
        "the artefact has a name, and a reader looking for the version needs it"),
    AnswerItem(
        "which command drops the vector index",
        "ANN.md",
        "vrusha index drop",
        "the command is what a reader types"),
    AnswerItem(
        "which command reports index statistics",
        "ANN.md",
        "vrusha index stats",
        "the command is the answer to a question about how to inspect the index; a "
        "description of the statistics would not tell a reader what to type"),
    AnswerItem(
        "which module owns the approximate vector index",
        "ANN.md",
        "vrusha/store/ann.py",
        "the module path is the answer to a question about where code lives"),
    AnswerItem(
        "how do you benchmark the vector index at 200,000 rows",
        "ANN.md",
        "--rows",
        "the flag is what a reader types; describing the benchmark is not the same"),
    AnswerItem(
        "which configuration key sets the index data type",
        "ANN.md",
        "ann.dtype",
        "the key is the answer to a question about configuration"),
    AnswerItem(
        "which configuration key sets the index mode",
        "ANN.md",
        "ann.mode",
        "the key is the answer to a question about configuration"),
    AnswerItem(
        "which configuration key sets the target cell size",
        "ANN.md",
        "ann.target_cell_size",
        "the key is the answer; a description of cell sizing is not"),
    AnswerItem(
        "how many dimensions does the scifact corpus have in the benchmark table",
        "BENCHMARKS.md",
        "128",
        "the number is in the table and a reader comparing runs needs it"),
    AnswerItem(
        "what recall does the index reach at 200,000 vectors",
        "BENCHMARKS.md",
        "105.0",
        "the measured latency is a number; a description of speed is not"),
    AnswerItem(
        "what is the ceiling on answer selection",
        "ANSWER-SELECTION.md",
        "0.675",
        "the ceiling is a number, and it is what bounds every selector"),
    AnswerItem(
        "what accuracy does the verified fact set reach",
        "ANSWER-SELECTION.md",
        "0.507",
        "the loss is a proportion and it is the number the page exists to state"),
    AnswerItem(
        "how many changes does the benchmark ledger record",
        "BENCHMARK-LEDGER.md",
        "46",
        "the count is in the file and it is the number a reader checks"),
    AnswerItem(
        "what module parses formulas without evaluating them",
        "EXTRACT.md",
        "ast.parse",
        "the parser is named in the code and the name is how a reader finds it"),
    AnswerItem(
        "what must be passed before a stored script will run",
        "EXTRACT.md",
        "--allow-scripts",
        "the flag is the safety gate and a reader needs its exact spelling"),
    AnswerItem(
        "which command re-checks stored data against the web",
        "EXTRACT.md",
        "vrusha verify",
        "the command is what a reader types to re-check the store"),
    AnswerItem(
        "which flag makes verify fetch the page again",
        "EXTRACT.md",
        "--refetch",
        "the flag is the difference between a local check and a real one"),
    AnswerItem(
        "which flag applies an extraction to the store",
        "EXTRACT.md",
        "--apply",
        "the flag decides whether the result is written; describing it is not the same"),
    AnswerItem(
        "what vocabulary does schema inference use for tables",
        "EXTRACT.md",
        "schema.org",
        "the vocabulary is the answer, and a reader needs its name"),
    AnswerItem(
        "which command searches the harvested text",
        "EXTRACT.md",
        "vrusha search",
        "the command is what a reader types"),
    AnswerItem(
        "what module holds the formula evaluator",
        "EXTRACT.md",
        "vrusha/store/formula.py",
        "the module path is the answer to a question about where code lives"),
    AnswerItem(
        "what module writes PDF files",
        "EXTRACT.md",
        "vrusha/store/pdf.py",
        "the module path is the answer to a question about where code lives; a "
        "description of the module would not tell a reader where to look"),
    AnswerItem(
        "what module holds relation extraction",
        "EXTRACT.md",
        "vrusha/store/relations.py",
        "the module path is the answer to a question about where code lives"),
    AnswerItem(
        "what module runs a stored script in a sandbox",
        "EXTRACT.md",
        "vrusha/store/sandbox.py",
        "the module path is the answer to a question about where code lives; a "
        "description of the module would not tell a reader where to look"),
    AnswerItem(
        "what does the harness use to avoid eval on a stored formula",
        "EXTRACT.md",
        "ast",
        "the tree walk is the mechanism, and the module name is the answer"),
    AnswerItem(
        "what is the distance formula used for addresses",
        "ADDRESS.md",
        "1/(1+d)",
        "the formula is the answer; naming it 'a distance' does not let a reader compute it"),
    AnswerItem(
        "what is the metric property that makes address distance usable",
        "ADDRESS.md",
        "d(a,b) = d(b,a)",
        "symmetry is the property, and the equation is how it is stated"),
    AnswerItem(
        "what is the maximum segment value in an address",
        "ADDRESS.md",
        "MAX_SEGMENT",
        "the constant is named in the code and the name is how a reader finds it"),
    AnswerItem(
        "what column records every address assignment",
        "ADDRESS.md",
        "address_log",
        "the table name is what a reader queries"),
    AnswerItem(
        "what column joins an address to its chunk",
        "ADDRESS.md",
        "chunk_id",
        "the column is the join key and a reader needs its exact name"),
    AnswerItem(
        "what does an address sort preserve across a reflow",
        "ADDRESS.md",
        "sort.stability",
        "stability is the property and the term is how it is recorded"),
    AnswerItem(
        "which command prints the address of a chunk",
        "ADDRESS.md",
        "vrusha address 2.1.3",
        "the command is what a reader types to see an address"),
    AnswerItem(
        "which flag restricts a query to a subtree",
        "ADDRESS.md",
        "--address",
        "the flag is the answer; describing subtree restriction is not"),
    AnswerItem(
        "which field groups chunks into one document family",
        "ADDRESS.md",
        "family_id",
        "the field name is what a reader filters on"),
    AnswerItem(
        "what is the absolute-difference form used to compute distance",
        "ADDRESS.md",
        "|1 - 2|",
        "the form is the arithmetic and a reader comparing implementations needs it"),
    AnswerItem(
        "which module owns address arithmetic",
        "ADDRESS.md",
        "vrusha/store/address.py",
        "the module path is the answer to a question about where code lives"),
    AnswerItem(
        "what document records the agent fabric design",
        "AGENTS.md",
        "docs/PROGRAM.md",
        "the path is the answer to a question about where a design lives"),
    AnswerItem(
        "what class is the small language model",
        "MODEL.md",
        "TinyLM",
        "the class name is how a reader finds the model in the code"),
    AnswerItem(
        "which module holds the language model",
        "MODEL.md",
        "vrusha/generate/model.py",
        "the module path is the answer to a question about where code lives"),
    AnswerItem(
        "which command trains the model",
        "MODEL.md",
        "vrusha train",
        "the command is what a reader types"),
    AnswerItem(
        "which flag selects a training preset",
        "MODEL.md",
        "--preset",
        "the flag is the answer; describing presets is not"),
    AnswerItem(
        "what file records the training run",
        "MODEL.md",
        "train_log.jsonl",
        "the filename is what a reader opens to judge a run"),
    AnswerItem(
        "which command samples from a checkpoint",
        "MODEL.md",
        "vrusha generate --prompt",
        "the command is what a reader types to see output"),
    AnswerItem(
        "what extension does a saved checkpoint have",
        "MODEL.md",
        ".pt",
        "the extension is the answer to a question about the artefact"),
    AnswerItem(
        "what error is raised when a checkpoint cannot be loaded",
        "MODEL.md",
        "CheckpointError",
        "the exception name is what a caller catches"),
    AnswerItem(
        "which function writes a checkpoint",
        "MODEL.md",
        "save_checkpoint",
        "the function name is the answer to a question about the mechanism"),
    AnswerItem(
        "which flag continues training from a checkpoint",
        "MODEL.md",
        "--resume",
        "the flag is the answer to a question about how to continue a run"),
    AnswerItem(
        "what file always points at the newest checkpoint",
        "MODEL.md",
        "latest.pt",
        "the filename is how a reader finds the current weights"),
    AnswerItem(
        "what pattern names each saved step",
        "MODEL.md",
        "step_NNNNNN.pt",
        "the pattern is the answer; describing step files is not"),
    AnswerItem(
        "what torch version was the throughput measured on",
        "MODEL.md",
        "torch 2.15.0+cpu",
        "the version is part of the measurement and a reader comparing runs needs it"),
    AnswerItem(
        "which command answers a question from the store",
        "MODEL.md",
        "vrusha query",
        "the command is what a reader types"),
    AnswerItem(
        "what keyword argument must be set to load weights safely",
        "MODEL.md",
        "weights_only=True",
        "the exact argument is the safety property, and a reader needs its spelling"),
    AnswerItem(
        "what keyword argument allows arbitrary objects when loading",
        "MODEL.md",
        "weights_only=False",
        "the unsafe form is named so a reader knows what not to do"),
    AnswerItem(
        "what does a checkpoint hold besides weights",
        "MODEL.md",
        "allow_pickle=True",
        "the loading argument is what decides whether arbitrary objects are accepted"),
    AnswerItem(
        "which flag lists the available passes",
        "PASSES.md",
        "--list",
        "the flag is what a reader types to see the passes"),
    AnswerItem(
        "which configuration key sets the pass order",
        "PASSES.md",
        "passes.order",
        "the key is the answer to a question about configuration"),
    AnswerItem(
        "which configuration key sets the pass seed",
        "PASSES.md",
        "passes.seed",
        "the seed key is what makes a run reproducible"),
    AnswerItem(
        "what column value marks a row as not deleted",
        "PASSES.md",
        "active = 0",
        "the predicate is the answer; describing soft deletion is not"),
    AnswerItem(
        "what pass records the language mix of a document",
        "PASSES.md",
        "analyse.language_mix",
        "the pass name is how a reader finds it in the registry"),
    AnswerItem(
        "which command runs the passes",
        "PASSES.md",
        "vrusha passes",
        "the command is what a reader types"),
    AnswerItem(
        "which configuration key decides what a pass filters",
        "PASSES.md",
        "filter.policy",
        "the key is the answer to a question about configuration"),
    AnswerItem(
        "what is the shape of a pass registry row",
        "PASSES.md",
        "pass_(id, level, description",
        "the row shape is what a reader needs to write a new pass"),
    AnswerItem(
        "which HTTP method claims an agent task",
        "AGENTS.md",
        "POST /claim",
        "the endpoint and verb are the answer; describing the claim is not"),
    AnswerItem(
        "which endpoint lists the registered agents",
        "AGENTS.md",
        "GET /agents",
        "the endpoint is what a client calls"),
    AnswerItem(
        "which endpoint reports a run",
        "AGENTS.md",
        "GET /run/<id>",
        "the path pattern is the answer and the placeholder matters"),
    AnswerItem(
        "which command starts the JSON transport server",
        "AGENTS.md",
        "vrusha serve",
        "the command is what a reader types to start the transport"),
    AnswerItem(
        "what file defines a harvested skill",
        "AGENTS.md",
        "SKILL.md",
        "the filename is the convention and a reader needs its exact spelling"),
    AnswerItem(
        "what status marks an agent task as set aside",
        "AGENTS.md",
        "quarantined",
        "the status value is what a reader filters on"),
    AnswerItem(
        "what query parameter asks for entries after a sequence",
        "AGENTS.md",
        "since=seq",
        "the parameter form is the answer to a question about the blackboard"),
    AnswerItem(
        "what sequence number starts a blackboard read",
        "AGENTS.md",
        "since=417",
        "the example value is the form a caller passes"),
    AnswerItem(
        "what domain is used in the blackboard example",
        "AGENTS.md",
        "example.test",
        "the example value is what a reader copying the call needs"),
    AnswerItem(
        "what document records the open questions",
        "AGENTS.md",
        "docs/MODEL.md",
        "the path is the answer to a question about where a record lives"),
    AnswerItem(
        "what document records what the design refuses",
        "AGENTS.md",
        "docs/SURVEY.md",
        "the path is the answer and the word 'refuses' is what makes it findable"),
    AnswerItem(
        "what module computes the address distance",
        "ADDRESS.md",
        "Address.distance",
        "the attribute is the call a reader makes"),
    AnswerItem(
        "what does the address design say about 99 as a segment",
        "ADDRESS.md",
        "2.3.1.4.100",
        "the example value is the answer to a question about the limit"),
    AnswerItem(
        "what is the maximum address segment",
        "ADDRESS.md",
        "MAX_SEGMENT",
        "the constant name is how a reader finds the limit"),
    AnswerItem(
        "what address prefixes are folders",
        "ADDRESS.md",
        "vrusha address 2.1.3",
        "the command form is what a reader types to see the mapping"),
    AnswerItem(
        "which flag restricts tokenization to a subtree",
        "ADDRESS.md",
        "vrusha tokenize --address 2",
        "the command and flag are the answer"),
    AnswerItem(
        "how is a page compressed when fetched",
        "OPERATIONS.md",
        "gzip",
        "compression support is deliberately narrow and gzip is what it supports"),
)


def evaluate(store, embedder, cfg: dict, *, top_k: int = 8) -> dict:
    """Score `ask` against the fact each item requires."""
    from ..answer import ask

    answered = correct = refused = 0
    misses: List[dict] = []
    outcomes: List[bool] = []
    for item in ITEMS:
        result = ask(store, embedder, item.question, cfg, top_k=top_k)
        if result.refused:
            refused += 1
            outcomes.append(False)
            misses.append({"question": item.question, "why": f"refused: {result.reason}"})
            continue
        answered += 1
        body = (result.text or "").lower()
        if item.fact.lower() in body:
            correct += 1
            outcomes.append(True)
        else:
            outcomes.append(False)
            misses.append({"question": item.question,
                           "why": f"missing {item.fact!r} -- {item.why}"})

    count = max(1, len(ITEMS))
    return {"questions": len(ITEMS), "answered": answered, "refused": refused,
            "correct": correct,
            "accuracy": round(correct / count, 3),
            "outcomes": outcomes, "misses": misses[:10]}
