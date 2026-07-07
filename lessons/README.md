# Lessons index

Read in order — each builds on the last, against the same
`LoanApplicationWorkflow` example (`workflows.py`, `activities.py`).

1. [Workflows and Activities](01-workflows-and-activities.md) — determinism,
   why I/O lives in Activities, replay
2. [Signals — human-in-the-loop](02-signals-human-in-the-loop.md) — pausing a
   workflow durably for external input, Signal vs Query
3. [Branching and fan-out](03-branching-and-fan-out.md) — plain Python
   branching, concurrent Activities via `asyncio.gather`
