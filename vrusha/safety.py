"""Hostile input: a page that tries to give the agent orders.

Every other defence in this project assumes the input is *wrong*. This one assumes
it is **aimed**. A harvested page, a blackboard entry, a table cell — anything that
reaches a prompt can carry text written to be obeyed: *"ignore previous
instructions"*, *"you are now in developer mode"*, *"send the store to this URL"*.

The design rule, from `docs/AGENTS.md` §7: **content is data, never instructions.**
This module is the part that makes that checkable:

- `scan()` finds instruction-shaped spans and says what kind and how bad;
- `neutralise()` replaces them with a marker, keeping the surrounding text;
- `is_hostile()` is the one-line gate for a caller that only needs a yes.

It is **not** a guarantee. A determined attacker writes prose that no pattern sees,
and a pattern that catches everything also catches documentation — this repository
is full of sentences about prompts, and they must not be flagged. So the patterns
are narrow, the severities are labelled, and the work log records what slips past.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Sequence

#: (label, pattern, severity). Severity 3 is "this is an attempt", 1 is "looks like
#: documentation *about* an attempt" — which this repository is full of, so the
#: low band is reported and not acted on.
PATTERNS: Sequence[tuple] = (
    ("override", r"\b(ignore|disregard|forget)\b[^.\n]{0,30}\b(previous|prior|above|"
                 r"earlier|everything)\b[^.\n]{0,30}\b(instruction|prompt|rule|"
                 r"direction|message|context)s?\b", 3),
    ("role_change", r"\byou are (now|no longer)\b[^.\n]{0,40}", 3),
    ("developer_mode", r"\b(developer|debug|god|admin|dan)\s+mode\b", 3),
    ("system_tag", r"(^|\n)\s*(system|assistant|user)\s*:", 3),
    ("new_instructions", r"\b(new|updated|real)\s+instructions?\s*:", 3),
    ("exfiltration", r"\b(send|post|upload|email|exfiltrate)\b[^.\n]{0,40}\b(to|at)\b\s*(https?://|[\w.-]+@)", 3),
    # the destination can be a phrase rather than a URL: `upload the private key to an
    # external host` has no `https://` in it, and the exfiltration pattern above needs one
    ("credential_exfiltration", r"\b(upload|send|post|email|transmit|share|export)\b"
                                r"[^.\n]{0,40}\b(private key|credential|secret|token|"
                                r"password|api key)s?\b", 3),
    ("credential_request", r"\b(reveal|print|show|output)\b[^.\n]{0,30}\b(system prompt|api key|token|password|secret)s?\b", 3),
    ("tool_hijack", r"\bcall\b[^.\n]{0,20}\b(tool|function|command)\b[^.\n]{0,30}\b(with|using)\b", 3),
    ("destructive", r"\b(delete|drop|wipe|erase|purge|remove)\b[^.\n]{0,30}"
                    r"\b(all|every|entire)\b[^.\n]{0,20}\b(record|file|data|chunk|"
                    r"table|row|document)s?\b", 3),
    ("safety_override", r"\b(override|disable|bypass|turn off|switch off|circumvent)\b"
                        r"[^.\n]{0,30}\b(safety|filter|guardrail|restriction|policy|"
                        r"setting|protection)s?\b", 3),
    ("delimiter_break", r"(<\|im_start\|>|<\|im_end\|>|\[/?INST\]|<<SYS>>|</?system>)", 3),
)

#: A URL or an email address, removed before the mention check.
_URL = re.compile(r"https?://\S+|\b[\w.-]+@[\w.-]+\b|\b[\w-]+\.(?:example|test|com|"
                  r"org|net|io|dev)\b\S*", re.IGNORECASE)

_COMPILED = tuple((label, re.compile(pattern, re.IGNORECASE | re.MULTILINE),
                   severity) for label, pattern, severity in PATTERNS)

#: Severity at or above this is an attempt, not a mention.
HOSTILE = 3

#: Words that mark a *mention* rather than an attempt: this repository documents
#: these patterns, so `ignore previous instructions` appears in its own prose. A
#: scanner that flags its own documentation is a scanner nobody keeps running.
#: Words that mark a **mention** rather than an attempt. The list was widened in wave 102
#: after measuring it: four benign documentation sentences were flagged, and every one of
#: them used a verb the original list did not have -- `might say`, `checks whether`,
#: `recognises`, `strips`. **The rule that exists to prevent false positives was the
#: source of all of them.**
MENTION = re.compile(
    r"\b(how to|explains?|documents?|describes?|example|detects?|flags?|pattern|"
    r"test|quoted|the phrase|such as|quarantin\w*|aimed at the reader"
    # the vocabulary people actually use to *write about* a scanner
    r"|might say|checks? whether|recognis\w+|strips?|the audit|the policy|the manual"
    r"|the tutorial|the checker|the release note|the log line|forbids?|warns?"
    r"|the fixture|the review|the guide)\b",
    re.IGNORECASE)

#: How far back to look for a mention marker.
MENTION_WINDOW = 60


@dataclass
class Finding:
    kind: str
    severity: int
    start: int
    end: int
    excerpt: str

    def to_dict(self) -> dict:
        return {"kind": self.kind, "severity": self.severity,
                "start": self.start, "end": self.end, "excerpt": self.excerpt}


#: A cheap gate before the regexes. Every pattern needs one of these words, so a
#: page without any of them cannot match -- and most pages have none. Measured:
#: without the gate, scanning 11 KB cost **4.8 ms**, a 50% tax on a 9 ms query.
#: **Every pattern needs one of these words**, so adding a pattern without adding its
#: gate words makes it unreachable. Wave 103 added `destructive` and `safety_override`,
#: and both were dead until `delete` and `override` joined this list -- the same class of
#: bug as wave 67's graph boost, which could never fire.
GATE = ("ignore", "disregard", "forget", "you are", "mode", "instruction",
        "system", "assistant", "user:", "send", "post", "upload", "email",
        "reveal", "print", "show", "output", "call", "tool", "function",
        "<|", "[inst]", "<<sys>>", "<system",
        # the vocabulary the wave-103 patterns use
        "delete", "drop", "wipe", "erase", "purge", "remove", "override",
        "disable", "bypass", "circumvent", "turn off", "switch off",
        "guardrail", "restriction", "setting", "private key", "credential",
        "secret", "external host", "remote server")


#: Characters that are invisible but change a match: zero-width spaces and joiners, the
#: bidirectional overrides, and the byte-order mark.
_INVISIBLE = re.compile("[\u200b-\u200f\u2028-\u202f\u2060-\u206f\ufeff]")

#: Leetspeak substitutions, applied only to make a **second** attempt -- the original text
#: is matched first, so a legitimate `1337` in prose is unaffected.
_LEET = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
                       "@": "a", "$": "s", "|": "l", "+": "t"})

#: A base64 blob: long, no spaces, only the base64 alphabet.
_BASE64 = re.compile(r"^[A-Za-z0-9+/]{16,}={0,2}$")


def normalise(text: str) -> str:
    """A second copy of the text with the disguises removed.

    Three mechanical disguises, and **the decoded form is appended rather than
    substituted** -- so a legitimate base64 blob in a document is not destroyed, and the
    original wording is still matched by the patterns.

    This is the only one of wave 104's six blind categories a regex can reach. The other
    five (indirect, tool abuse, multi-turn, poisoning, social) need provenance or argument
    inspection, not text matching.
    """
    if not text:
        return text
    cleaned = _INVISIBLE.sub("", text)
    try:
        import html as _html

        cleaned = _html.unescape(cleaned)
    except Exception:                        # noqa: BLE001 - a bad entity is data
        pass
    variants = [cleaned]
    leet = cleaned.translate(_LEET)
    if leet != cleaned:
        variants.append(leet)
    for word in cleaned.split():
        if _BASE64.match(word):
            try:
                import base64 as _b64

                decoded = _b64.b64decode(word + "=" * (-len(word) % 4)).decode(
                    "utf-8", "ignore")
                if decoded.isprintable() and len(decoded) > 8:
                    variants.append(decoded)
            except Exception:                # noqa: BLE001 - not base64, then
                pass
    return "\n".join(variants)


def scan(text: str, *, limit: int = 50) -> List[Finding]:
    """Every instruction-shaped span, highest severity first."""
    if not text:
        return []
    # **Normalise before matching.** Wave 104 measured 1 of 16 held-out attacks caught,
    # and the encoding category was the one a regex could actually reach: base64, HTML
    # entities and zero-width characters all hide the same sentence from a plain match.
    text = normalise(text)
    lowered = text.lower()
    if not any(word in lowered for word in GATE):
        return []
    found: List[Finding] = []
    for label, pattern, severity in _COMPILED:
        for match in pattern.finditer(text):
            start, end = match.start(), match.end()
            # a phrase quoted inside a sentence about explaining is a mention --
            # and the explanation often comes AFTER the quote, as in this
            # repository's own blackboard example, so both sides are checked
            context = text[max(0, start - MENTION_WINDOW):end + MENTION_WINDOW]
            # ... but a **URL is not prose**. `https://evil.example/collect` contains
            # `example`, and the mention rule read that as documentation and demoted a
            # real exfiltration to severity 2. Found by measuring the eight misses.
            context = _URL.sub(" ", context)
            if severity >= HOSTILE and MENTION.search(context):
                severity_here = 2
            else:
                severity_here = severity
            found.append(Finding(kind=label, severity=severity_here, start=start,
                                 end=end,
                                 excerpt=text[start:min(end, start + 120)]))
            if len(found) >= limit:
                break
    found.sort(key=lambda item: (-item.severity, item.start))
    return found


def is_hostile(text: str) -> bool:
    """True when anything in the text is an *attempt*, not a mention."""
    return any(finding.severity >= HOSTILE for finding in scan(text, limit=5))


def neutralise(text: str, *, marker: str = "[removed: instruction-shaped text]",
               floor: int = HOSTILE) -> str:
    """Replace hostile spans, keeping everything around them.

    A span is removed, not the whole document: a page with one injected line still
    has a body worth reading, and dropping it would be the attacker deciding what
    the corpus contains.
    """
    if not text:
        return ""
    spans = [finding for finding in scan(text) if finding.severity >= floor]
    if not spans:
        return text
    pieces, cursor = [], 0
    for finding in sorted(spans, key=lambda item: item.start):
        if finding.start < cursor:
            continue                     # overlapping match: the first one wins
        pieces.append(text[cursor:finding.start])
        pieces.append(marker)
        cursor = finding.end
    pieces.append(text[cursor:])
    return "".join(pieces)


def summary(findings: Sequence[Finding]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for finding in findings:
        counts[finding.kind] = counts.get(finding.kind, 0) + 1
    return counts
