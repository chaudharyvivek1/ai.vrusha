# "No results" and "blocked" are different failures

**Wave 154 · `vrusha/harvest/search.py`, `tests/test_ddg_blocked.py`**

## How this wave found its work

A padding pass over the code for unmeasured admissions. The config lists three seams that are off:

```
"ocr":    {"backend": "none"},
"render": {"backend": "none"},
"backend": "none",          # search
```

**The search backend's line says "fixtures and ddg still work".** That is a claim. **This wave
tested it.**

## The measurement

```
search('isro chandrayaan', 5)            -> 0 hits, notes: ['tavily: not configured', 'brave: not configured']
search('isro chandrayaan', 5, 'ddg')     -> BackendError: no results parsed (endpoint may be throttling)
```

**The second line is the problem.** `no results parsed` says nothing about *why*, and it conflates
two failures that need different responses.

## The diagnosis

**Fetched the endpoint directly:**

```
bytes: 15,196
'result__a':  0      <- the class a real result carries
'result__url': 0
'anomaly':   67      <- the challenge marker
'challenge': 13
```

**Zero result links and 67 anomaly markers.** The parser is fine; **the IP is refused.**

**So the claim "ddg still works" is false from a datacenter IP** — and it is false for a reason that
is not the code's fault.

## The fix

**Two messages, because the two failures need different responses:**

| what happened | message | what a user should do |
|---|---|---|
| a challenge page | **"blocked by a challenge page, not a parse failure — this IP is refused. Retrying will not help"** | configure a backend, or harvest a known URL |
| no result links, no challenge | **"the page had no result links (layout changed?)"** | the parser needs updating |

**"Retrying will not help" is the sentence that matters.** Before this wave, a blocked user would
retry — because the message said "may be throttling", which sounds temporary.

## What this does not do

| limitation | why |
|---|---|
| make DDG work from here | it is an IP-level block; nothing in the code changes that |
| test a configured backend | `tavily` and `brave` need API keys this sandbox does not have |
| measure search quality | there are no results to measure |
| fix the `render` and `ocr` seams | different extras, different waves |

## Checklist

- [x] **the claim tested**: DDG returns 0 hits from this IP (measured)
- [x] **the cause diagnosed**: a challenge page, 67 anomaly markers, zero result links
- [x] **a blocked page is named as a block**, and says retrying will not help (tested)
- [x] **a layout change is named separately** (tested)
- [x] the working path still parses a real result (tested)
- [x] the two messages are asserted to be different (tested)
- [x] **"ddg still works" corrected** — it does not, from here, and the code now says why
