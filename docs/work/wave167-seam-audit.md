# Wave 167 — re-testing the five blocked seams, and one wall moved

**`docs/PLAN-V5.md` Phase 1 said five seams were blocked on material. Assumptions age. This wave
re-tested all five.**

## The results

| seam | was | **now** |
|---|---|---|
| **`ocr`** (Tesseract) | no binary | **still blocked** — no binary, and no root to install one |
| **`render`** (Playwright) | not installed | **the wall moved — and is now precisely located** |
| **search** (DuckDuckGo) | blocked | **still blocked** — a challenge page |
| **`scifact`** download | reachable | **reachable (200)** |
| **torch** | not installed | **importable** |

## The wall that moved: `render`

**Playwright installs, and Chromium downloads — 125.7 MB, to a writable path:**

```
python -m playwright install chromium     # PLAYWRIGHT_BROWSERS_PATH=/scratch/work/pw
Chrome Headless Shell 159.0.8154.6 downloaded to /scratch/work/pw/chromium_headless_shell-1255
```

**And then the browser cannot start:**

```
playwright._impl._errors.TargetClosedError: BrowserType.launch:
  <process did exit: exitCode=null, signal=SIGTRAP>
```

**`--no-sandbox` is already passed.** The process is killed by **SIGTRAP** on launch, which is the
signature of a seccomp filter refusing a syscall the browser needs.

**So the blocker is not the install and not the download.** It is that **a Chromium process cannot
run in this sandbox at all**, and no amount of `pip install` changes that.

## Why that is an improvement even though the seam is still blocked

**"Playwright is not installed" is a note.** **"Playwright installs, Chromium downloads 125.7 MB, and
the browser is killed by SIGTRAP on launch"** is a diagnosis — it tells the next person that installing
is wasted effort here, and that a different environment (with a looser seccomp profile) is what the
seam needs.

**A blocked seam that says *why* is worth more than one that says *what*.**

## The other four

| seam | the exact wall |
|---|---|
| `ocr` | `shutil.which("tesseract")` is `None`, and `apt` needs root |
| search | a challenge page — 67 `anomaly` markers, zero result links (wave 154) |
| `scifact` | **none** — the corpus downloads; only the *official BEIR host* is 502 |
| torch | **none** — 2.15.0+cpu imports; the blocker is the 300-second call limit, not availability |

## What this changes in the plan

**PLAN-V5 Phase 1 assumed five parts of work. Re-tested, it is:**

| part | status |
|---|---|
| **74 · `ocr`** | **close as unmeasurable** — no binary, no root, stated |
| **75 · `render`** | **close as unmeasurable** — Chromium is SIGTRAPped, stated |
| **76 · search** | **close as unmeasurable** — needs an API key, stated |
| **77 · real PowerPoint** | **still open** — needs a file from the user |
| **78 · 7 languages** | **still open** — needs text in those languages |

**Three of the five are now closable with a reason instead of waiting for material that will never
arrive here.** That is what PLAN-V5's own bar asks for: *"a seam that cannot be measured here is
closed as unmeasurable with the reason, not left open."*

## Checklist

- [x] **all five seams re-tested**, not assumed
- [x] **the `render` wall moved and is now diagnosed**: install and download succeed, launch is SIGTRAP
- [x] **`--no-sandbox` already passed**, so this is not the usual sandbox flag
- [x] **torch is importable** — the blocker is time, not availability
- [x] **`scifact` is reachable** — only the official BEIR host is not
- [x] **three seams closable with a reason**, two still needing user material
