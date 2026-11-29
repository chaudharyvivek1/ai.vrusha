# A static check for optional dependencies

**Wave 100 · `tests/test_optional_deps.py`**

## Four waves, one mistake

| wave | the package | the cost |
|---|---|---|
| 61 | Pillow | a merge on a failing CI run |
| 94 | Pillow | a refused merge, a re-push |
| 99 | PyMuPDF | a refused merge, a re-push |
| 99 | PyMuPDF | (the fix, after the second failure) |

Each time the lesson was written into a work log. **Writing it down did not stop it
happening**, because a note is not a check.

## The check

Two rules, enforced by walking the AST of every file:

1. **In `tests/`**: an import of an optional package must be inside a function, and the file
   must name it in `pytest.importorskip(...)` or guard it with `try/except ImportError`.
2. **In `vrusha/`**: an optional import must not be at module level — the lazy-import rule
   that keeps `import vrusha` dependency-free.

It runs in the same `pytest` call as everything else, so the mistake fails **in the
developer's own run**, not after a push and a CI round trip.

## What it found on the first run — five real problems

```
tests/test_pptx.py:42   imports PyMuPDF without importorskip or try/except
tests/test_scan.py:25   imports Pillow without importorskip or try/except
tests/test_scan.py:55   imports Pillow without importorskip or try/except
vrusha/generate/model.py:31  imports torch at module level
vrusha/generate/sample.py:13 imports torch at module level
vrusha/generate/train.py:21  imports torch at module level
```

**The two test files were latent CI failures that had not fired yet.** `test_pptx.py`
guards its test with `skipif(SOFFICE is None)` — LibreOffice — and then imports PyMuPDF
inside. In CI both are absent, so the test skipped for the *wrong reason* and the missing
guard was invisible. `test_scan.py` guards PyMuPDF at module level and imports Pillow
inside. **Two optional dependencies in one test, one guard** — twice.

## The exemption, and why it is honest

`vrusha/generate/*` imports torch at module level because `model.py` defines
`nn.Module` subclasses — **there is no version of that file that exists without torch**.
Forcing a lazy import would mean conditional class definitions, which is worse than the
problem.

So the three modules are exempted, and a **test guards the exemption**: the package root
must not import `generate`. That is the difference between an exception and a hole.

## The error in my own check

The guard test failed on `vrusha/__init__.py` because it searched the file's **text** for
`generate`, and the docstring says *"harvest → store → passes → tokens → generate"*.

**The same mistake as wave 96** — a test that forbids a word instead of an import. Fixed
with `ast`, and the fix is commented with a reference to wave 96 so the next person sees
the pattern.

**Two waves, the same error, in the code that exists to catch that class of error.** That
is worth sitting with: the habit of checking text instead of structure is deeper than the
specific bug.

## What this does not do

| limitation | why |
|---|---|
| run the suite without the extras | a CI matrix entry would catch *runtime* skips; this catches *imports* |
| detect a lazily-imported package used at module scope | the import is legal; using it before the function runs is not caught |
| check the `OPTIONAL` list is complete | a package not in the list is unchecked — a test asserts the known set is covered |

## Checklist

- [x] unguarded optional imports in `tests/` are refused (tested)
- [x] module-level optional imports in `vrusha/` are refused (tested)
- [x] **five real problems found and fixed on the first run**
- [x] the checker is tested against a bad case and two good cases (tested)
- [x] the torch-bound exemption is documented **and guarded by a test**
- [x] the "word instead of import" mistake recorded, with the wave it repeats
