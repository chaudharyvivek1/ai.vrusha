# `run_remote` folded into the shared loop

**Wave 77 · `vrusha/remote.py`, `vrusha/orchestrator.py`**

## What changed

`run_remote` had its own `work()` body — the **third** copy of the loop. It is now
**27 lines**, and it delegates to `run_stages` through three adapters:

| adapter | what it makes a server look like |
|---|---|
| `RemoteBlackboard` | `append` and `since` |
| `RemoteClaims` | `claim` and `complete` |
| `RemoteRegistry` | a registry that does not lie |

```python
remote_board, remote_claims, remote_registry = adapters(base_url)
return run_stages(store, remote_board, remote_claims, remote_registry, cfg, ...)
```

**The transport changed, not the loop.** That is the whole refactor: one `work()`
body in the package instead of three.

## The registry adapter is a deliberate no-op

`RemoteRegistry.register()` returns a slot and records nothing. **A slot is a fact
about this process** — pretending a remote process holds one locally would make
`registry.summary()` report agents that do not exist here. The server owns its own
registry; the client does not mirror it.

That is the one place where "make it look the same" would have been wrong, and it is
written down rather than left to be discovered.

## Verified

**54 tests pass** — every remote test and every orchestrator test, unchanged:

- a remote claim is arbitrated by the server
- findings and the report reach the server
- a remote failure is retried once, then marked
- the pool bound holds remotely
- an unreachable server raises rather than hangs

## The benchmarks

```
remote:       append_ms=2.90  delta_ms=3.59
remote_loop:  local_ms=65.76  remote_ms=222.02  overhead_x=3.38
```

**3.38×** the local cost, against **3.91×** measured in wave 34 — the same
measurement on a different pod, so the difference is pod noise, not an improvement.
Reported as a range, per wave 73's lesson.

## Errors found and fixed

**None.** The refactor passed 54 tests on the first run, which is what a refactor
backed by tests should do.

## What is still not shared

`run_graph` and `run_stages` still differ in one way: `run_graph` post-processes
states to block dependents, which is correct because blocking is a *scheduling* fact,
not a transport fact. It is not duplication; it is the graph being a graph.

## Checklist

- [x] `run_remote` delegates to `run_stages` (27 lines, was 72)
- [x] three adapters, each tested by the existing remote suite
- [x] the registry adapter is a documented no-op, not a fake
- [x] all 54 remote and orchestrator tests pass
- [x] benchmarked, and the difference from wave 34 attributed to the pod
- [x] what remains different (and why) written down
