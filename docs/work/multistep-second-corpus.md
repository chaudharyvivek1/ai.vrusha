# Does the orchestration win generalise?

**Wave 88 · five sectors, same measurement**

## The question

Wave 70 measured the company comparison once: **3/3 facts orchestrated against 2/3 for
one agent**, with 921 characters of context against 22,970. One result is an anecdote.

## The measurement, five sets

| set | single agent | orchestrated | context: single | context: orch |
|---|---|---|---|---|
| IT (wave 70's set) | **2/3** | **3/3** | 28,268 | **632** |
| banks/insurance | 3/3 | 3/3 | 28,547 | **632** |
| pharma | 3/3 | 3/3 | 27,972 | **632** |
| cement/steel | 3/3 | 3/3 | 28,890 | **632** |
| energy | 3/3 | 3/3 | 26,731 | **632** |

## What generalises, and what does not

**The context win is universal.** ~28,000 characters of raw retrieved text become a
**632-character brief** in every set — a **45× reduction**, because the compare step
reads merged findings rather than raw chunks.

**The fact-coverage win is conditional.** Orchestration **never loses** (3/3 in all five
sets), and the single agent lost a company **once in five** — on the IT set, where the
three companies' retrieved text is most redundant and one name fell out of the crowd.

So the honest claim is not "orchestration finds more facts". It is:

> **Orchestration guarantees the compare step sees every company, at 1/45th of the
> context. The single agent usually matches it on facts and always costs 45× more
> context.**

The second sentence is the one that holds in five sets out of five. The first holds in
one of five, and the reason it holds there is the reason it should: the brief is
**structured per company**, so a name cannot be crowded out.

## Why the numbers differ from wave 70

Wave 70 reported 921 characters of context and 22,970 for one agent. This wave reports
**632** and **~28,000** — same code, different corpus. Between the two waves the corpus
grew from 15 to 38 articles (wave 69), so the single agent now retrieves more, and
`evidence.render()` (wave 74) trims each line, so the brief is shorter.

**Neither difference is a change in behaviour.** Both are worth stating because a
number that moves without a code change is exactly what wave 73 taught to check.

## Errors found and fixed

**None.** The measurement is five calls to existing code with fresh `run_id`s — the
freshness being the wave 72 lesson.

## What this does not settle

| question | why it is open |
|---|---|
| a corpus that is not Wikipedia | still one source |
| a goal with a real dependency chain | this goal is one stage deep |
| whether the single agent's 2/3 is *stable* | one loss in five is a small sample |
| cost in wall clock | the hierarchy is ~8× slower (wave 70); not re-measured here |

## Checklist

- [x] five sectors, not one (tested by running them)
- [x] **the context win generalises: 45× in all five**
- [x] orchestration never loses on facts (5/5)
- [x] the single agent loses once in five, and the reason is named
- [x] the difference from wave 70's numbers explained, not hidden
- [x] what remains open written down
