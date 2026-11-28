# A test for the deliberate no-op

**Wave 87 · `tests/test_remote.py`**

## Why this wave exists

Wave 77 replaced `run_remote`'s own loop with `run_stages` plus three adapters. One of
them, `RemoteRegistry`, is a **deliberate no-op**: `register()` returns a slot and
records nothing, because **a slot is a fact about *this* process**, and pretending a
remote process holds one locally would make `registry.summary()` report agents that do
not exist here.

That decision was written down and **never tested.** A no-op is exactly the kind of
behaviour that quietly becomes a bug when someone "fixes" it.

## The six tests

| test | what it pins |
|---|---|
| the remote registry grants a slot | the loop's `slot.registered` check still passes |
| the remote registry releases without error | `release()` is safe to call |
| **a remote run registers nothing locally** | the decision itself |
| a local run *does* register slots | the contrast, so the first is not vacuous |
| the adapters expose the loop interface | the shape `run_stages` requires |

The fourth matters most: **without it, the third would pass even if the whole registry
were broken.** A test that something is absent needs a companion proving it is present
somewhere else.

## The assertion that makes it real

```python
assert local.summary("remote-run")["live"] == 0   # nothing held locally
assert summary["total"] > 0                        # but a local run does register
```

`live` is what is still held; `total` counts every slot a run ever registered. A local
run must show **both**: it registered, and it released.

## The error this wave found — in my own test

```python
total = len(registry.list("local-run")) if hasattr(registry, "list") else 0
assert total > 0
```

**`Registry` has no `list()` method**, so `hasattr` was `False`, `total` was `0`, and the
assertion failed. The `hasattr` guard turned a missing method into a silent zero — a
defensive pattern that hid the mistake it was meant to tolerate.

Fixed by reading `summary()`, which exists and returns `{"capacity", "live", "dead",
"free", "total"}`. **A `hasattr` fallback is a way of not knowing whether a method
exists**, and here it cost one debugging round.

## What this does not do

| limitation | why |
|---|---|
| verify the server's own registry | the server has one; this asserts the client does not mirror it |
| test slot exhaustion remotely | the remote path does not hold slots, so it cannot exhaust them |
| test a remote run's capacity | `RemoteRegistry` reports nothing about capacity |

## Checklist

- [x] the no-op grants a slot so the loop works (tested)
- [x] **a remote run leaves the local registry empty** (tested)
- [x] a local run **does** register, so the assertion is not vacuous (tested)
- [x] the adapters expose the interface `run_stages` calls (tested)
- [x] the `hasattr` mistake recorded
