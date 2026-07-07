# 2. Signals — human-in-the-loop

*New to this project? Read [01 — Workflows and Activities](01-workflows-and-activities.md) first.*

**Jargon buster — new terms this lesson's code uses:**

- **Signal** — a one-way, async message sent into an *already-running*
  Workflow from outside (`submit_decision` in `workflows.py`). The Workflow
  only reacts to it the next time its code awaits something and checks state.
- **Query** — a synchronous, read-only peek at a Workflow's current in-memory
  state (`status` in `workflows.py`). Unlike a Signal, a Query never gets
  recorded in Workflow history and can never change anything.
- **`workflow.wait_condition(...)`** — parks the Workflow coroutine until a
  given lambda over its own instance state returns `True`. Here:
  `lambda: self._decision is not None`.

## Concept

After fetching the profile and credit score (lesson 1), `run()` calls
`await workflow.wait_condition(lambda: self._decision is not None)`
(`workflows.py:60-63`) and simply stops there — durably. Nothing is polling,
no timer is running, no worker CPU is spent. The Workflow only wakes up again
when a `submit_decision` Signal arrives and sets `self._decision`.

In our test run, applicant 1's workflow parked with `credit_score=621`
already fetched, and `decide.py` queried that exact state, then sent the
`"approve"` Signal about 3 seconds later — but it could have been 3 hours or
3 days later with no code changes; there's no default timeout on
`wait_condition` waiting for a Signal.

## Analogy

Signal is dropping a letter in a mailbox — the Workflow processes it the next
time it checks the box (the next await). Query is looking through a window at
what's inside right now, without opening the door or disturbing anything.

## How it works

- `submit_decision` (`workflows.py`, `@workflow.signal`) just sets
  `self._decision`. That's the entire handler — the actual reaction happens
  in `run()`'s `wait_condition`.
- `status` (`workflows.py`, `@workflow.query`) returns a `LoanStatus` snapshot
  — profile, credit score, decision so far.
- `decide.py` does three client-side things in order: `handle.query(...)` to
  print current state, `handle.signal(...)` to send the decision, then
  `handle.result()` to block until the Workflow finishes.

## Run this

```bash
uv run python starter.py --applicant-id 4 --loan-amount 8000
uv run python decide.py loan-application-4   # no decision arg -> prints status, then prompts you
```

Then try this to see the durability guarantee itself: start a workflow, stop
the worker (Ctrl+C the `worker.py` process) *before* signaling it, restart
`uv run python worker.py`, then run `decide.py` anyway. It still completes —
the parked state lives in Temporal server's history, not in the worker
process's memory.

## You'll know it clicked when

You can explain why a Query never shows up in a Workflow's Event History in
the UI, but a Signal does.
