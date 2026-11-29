# Two CI workflows, and why the pair is the check

**Wave 111 · `.github/workflows/extras.yml`, `tests/test_ci_workflows.py`**

## What was wrong

`tests.yml` installs only `requirements.txt` + pytest — **deliberately**, because that is the
minimum a user has. So a test that assumes Pillow or PyMuPDF fails there.

**That part worked.** It caught the failure each time. The cost was that it caught it **after
the push**, four times:

| wave | the extra | the cost |
|---|---|---|
| 61 | Pillow | a merge on a failing CI run |
| 94 | Pillow | a refused merge, a re-push |
| 99 | PyMuPDF | a refused merge, a re-push |

Wave 100 added a **static check** that catches the mistake in the developer's own run. This
wave adds the other half.

## What was missing is the opposite direction

```
tests.yml   installs no extras   ->  4 tests SKIP everywhere, always
```

**Nothing ever ran the suite *with* the extras**, so the four skipped tests were **never
executed in CI at all**:

```
SKIPPED  test_model.py:111                torch
SKIPPED  test_regressions_wave23.py:176   torch
SKIPPED  test_vec0.py:20                  sqlite-vec
SKIPPED  test_harvest_search.py:130       trafilatura
```

**A skip is not a pass.** Four code paths — the model checkpoint loader, the sqlite-vec
backend, the trafilatura extractor — have never run in continuous integration.

## `extras.yml`

Installs every optional extra and runs the whole suite, plus a step that **reports the skips
as a failure signal**: a skip in this workflow means an extra did not install, which is
exactly the thing to notice.

**`torch` is scheduled, not per-PR.** It is 2 GB and covers two tests about a checkpoint
loader; putting it on every push would slow every push. The weekly run installs it, so an
upstream break in torch is caught within seven days without costing every PR.

## The pair, and the test that keeps it a pair

```python
def test_the_minimal_workflow_installs_no_extras():
    for extra in ("Pillow", "pymupdf", "model2vec", "torch", "sqlite-vec"):
        assert extra not in body
```

**If `tests.yml` ever gained an extra, the failure it exists to catch would vanish** — and
nothing would notice, because the suite would simply pass. That is the specific regression
this test guards, and it is the kind that looks like an improvement when it happens.

Six tests in `tests/test_ci_workflows.py` assert the pair: both exist, the minimal one stays
minimal, the extras one installs what the suite skips on, torch is scheduled, both run on
pull requests.

## What this does not do

| limitation | why |
|---|---|
| run the minimal workflow locally | the static check (wave 100) is the local half |
| prove the extras workflow passes | it has not run yet; the first CI run is the proof |
| pin the extras' versions | an upstream release can break one; the weekly run is the detector |
| cover Windows or macOS | one Linux runner, as before |

## Checklist

- [x] a workflow that installs **every** extra and runs the whole suite
- [x] the skips are **reported as a signal**, not swallowed
- [x] `torch` scheduled rather than per-PR, with the reason
- [x] **the minimal workflow is asserted to stay minimal** (tested)
- [x] both workflows run on pull requests (tested)
- [x] the four never-executed tests named
- [ ] the first run of `extras.yml` — the proof, and it has not happened yet
